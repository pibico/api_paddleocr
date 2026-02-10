#!/usr/bin/env python3
"""
OCR endpoint handlers.
"""
import os
import time
import uuid
import aiofiles
from typing import Optional
from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException, status
from logzero import logger

from app.api.v1.dependencies import get_api_key
from app.schemas import OCRResponse, ErrorResponse, OCRPageResult, PDFTextPage, LegacyOCRResponse, LegacyOCRResult, LegacyTextResult
from app.services import ocr_service
from app.core.config import settings
from app.core.config_loader import config_loader

router = APIRouter()


@router.post(
    "/ocr",
    response_model=OCRResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        401: {"description": "Unauthorized"},
        413: {"model": ErrorResponse, "description": "File too large"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Process image or PDF with OCR",
    description="Upload an image or PDF file and extract text using PaddleOCR"
)
async def process_ocr(
    file: UploadFile = File(..., description="Image or PDF file to process"),
    language: Optional[str] = Form(None, description="OCR language code (e.g., 'es', 'en'). Uses config default if not provided"),
    return_boxes: bool = Form(True, description="Whether to return bounding box coordinates"),
    enable_pdf_text_extraction: bool = Form(True, description="Extract text from searchable PDFs first"),
    force_ocr_on_searchable: bool = Form(False, description="Force OCR even on searchable PDFs (for table extraction)"),
    dpi: Optional[int] = Form(None, description="DPI for PDF conversion (default from config)"),
    api_key: str = Depends(get_api_key)
):
    """
    Process an image or PDF file with OCR.
    
    The endpoint accepts various image formats (jpg, png, bmp, tiff, webp) and PDF files.
    Returns the extracted text along with optional bounding box information.
    
    For PDFs with embedded text, the service first attempts to extract text directly
    before falling back to OCR processing of rendered pages.
    """
    if not file:
        logger.warning("No file provided")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided"
        )

    # Validate file extension
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in settings.ALLOWED_UPLOAD_EXTENSIONS:
        logger.warning(f"Invalid file extension: {file_extension}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File extension '{file_extension}' not supported. Allowed: {settings.ALLOWED_UPLOAD_EXTENSIONS}"
        )

    # Check if OCR service is ready
    if not ocr_service.is_ready():
        logger.error("OCR service not ready")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OCR service is not ready. Please try again later."
        )

    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = settings.OCR_UPLOADS_DIR / unique_filename

    start_time = time.time()

    try:
        # Read and save file
        logger.info(f"Receiving file: {file.filename}")
        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()

            # Check file size
            file_size = len(content)
            if file_size > settings.MAX_UPLOAD_SIZE:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / (1024**2):.0f}MB"
                )

            await f.write(content)

        logger.info(f"File saved: {file_path} ({file_size / (1024**2):.2f}MB)")

        # Determine file type
        is_pdf = file_extension == '.pdf'
        file_type = "pdf" if is_pdf else "image"

        ocr_results = []
        pdf_text_content = None
        pdf_result_base64 = None

        if is_pdf:
            # Process PDF
            logger.info(f"Processing PDF file: {file.filename}")
            
            processing_dpi = dpi or config_loader.ocr_dpi
            
            ocr_pages, pdf_text, annotated_images = await ocr_service.process_pdf(
                str(file_path),
                return_boxes=return_boxes,
                extract_text_first=enable_pdf_text_extraction,
                force_ocr_on_searchable=force_ocr_on_searchable,
                dpi=processing_dpi
            )

            ocr_results = ocr_pages
            pdf_text_content = pdf_text if pdf_text else None

            # Create result PDF with annotations
            logger.info(f"Annotated images count: {len(annotated_images) if annotated_images else 0}")
            logger.info(f"return_boxes setting: {return_boxes}")
            if annotated_images:
                result_pdf_path = settings.OCR_RESULTS_DIR / f"{uuid.uuid4()}_result.pdf"
                pdf_result_base64 = await ocr_service.create_result_pdf(
                    annotated_images,
                    str(result_pdf_path)
                )
                logger.info(f"Created annotated PDF with {len(annotated_images)} pages")
            else:
                logger.warning("No annotated images created - pdf_result_base64 will be None")

        else:
            # Process image
            logger.info(f"Processing image file: {file.filename}")
            
            from PIL import Image
            image = Image.open(file_path)
            
            page_result, annotated_image = await ocr_service.process_image(
                image,
                return_boxes=return_boxes
            )

            ocr_results = [page_result]

            # Create single-page PDF if annotated image exists
            if annotated_image:
                result_pdf_path = settings.OCR_RESULTS_DIR / f"{uuid.uuid4()}_result.pdf"
                pdf_result_base64 = await ocr_service.create_result_pdf(
                    [annotated_image],
                    str(result_pdf_path)
                )

        processing_time = time.time() - start_time
        logger.info(f"OCR processing completed in {processing_time:.2f}s")

        # Prepare response
        response = OCRResponse(
            success=True,
            filename=file.filename,
            file_type=file_type,
            total_pages=len(ocr_results),
            ocr_results=ocr_results,
            pdf_text_content=pdf_text_content,
            pdf_result_base64=pdf_result_base64,
            processing_time=processing_time,
            language_detected=language or config_loader.ocr_language
        )

        return response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise

    except Exception as e:
        logger.error(f"OCR processing error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OCR processing failed: {str(e)}"
        )

    finally:
        # Cleanup: delete uploaded file after processing
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.debug(f"Deleted uploaded file: {file_path}")
        except Exception as e:
            logger.error(f"Error deleting uploaded file: {e}")


@router.post(
    "/ocr/legacy",
    response_model=LegacyOCRResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        413: {"model": ErrorResponse, "description": "File too large"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Process image or PDF with OCR (Legacy Format)",
    description="Legacy endpoint for backward compatibility with old api_paddleocr_test.py script. No authentication required."
)
async def process_ocr_legacy(
    file: UploadFile = File(..., description="Image or PDF file to process")
):
    """
    Legacy OCR endpoint for backward compatibility.

    This endpoint maintains compatibility with the old api_paddleocr_test.py script:
    - No API key authentication required
    - Returns response in old format with ocr_results, text_results, pdf_result_base64, pdf_content
    - Allows direct URL swap: http://pibiconet.sytes.net:7001/api/v1/ocr -> https://api.pibico.es/aiocr/api/v1/ocr/legacy
    """
    if not file:
        logger.warning("No file provided")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided"
        )

    # Validate file extension
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in settings.ALLOWED_UPLOAD_EXTENSIONS:
        logger.warning(f"Invalid file extension: {file_extension}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File extension '{file_extension}' not supported. Allowed: {settings.ALLOWED_UPLOAD_EXTENSIONS}"
        )

    # Check if OCR service is ready
    if not ocr_service.is_ready():
        logger.error("OCR service not ready")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OCR service is not ready. Please try again later."
        )

    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = settings.OCR_UPLOADS_DIR / unique_filename

    try:
        # Read and save file
        logger.info(f"[LEGACY] Receiving file: {file.filename}")
        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()

            # Check file size
            file_size = len(content)
            if file_size > settings.MAX_UPLOAD_SIZE:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / (1024**2):.0f}MB"
                )

            await f.write(content)

        logger.info(f"[LEGACY] File saved: {file_path}")

        # Determine file type
        is_pdf = file_extension == '.pdf'

        legacy_ocr_results = []
        legacy_text_results = []
        pdf_result_base64 = None
        pdf_content = None

        if is_pdf:
            # Process PDF
            logger.info(f"[LEGACY] Processing PDF file: {file.filename}")

            # Extract text from searchable PDF first
            pdf_text_content = await ocr_service.extract_text_from_pdf(str(file_path))
            if pdf_text_content:
                pdf_content = pdf_text_content

            # Convert PDF to images and process with OCR
            from pdf2image import convert_from_path
            pages = convert_from_path(str(file_path), dpi=300)

            from PIL import Image
            import numpy as np
            annotated_images = []

            for page_number, image in enumerate(pages):
                try:
                    # Convert to RGB
                    image = image.convert('RGB')
                    image_np = np.array(image)

                    # Perform OCR - get raw result
                    result = ocr_service.ocr.ocr(image_np, cls=True)

                    if not result or not result[0]:
                        logger.info(f"[LEGACY] Skipping empty page {page_number + 1}")
                        continue

                    # Store raw OCR result (legacy format)
                    legacy_ocr_results.append(LegacyOCRResult(
                        page=page_number + 1,
                        text=result
                    ))

                    # Extract text lines (legacy text_results format)
                    page_text = [line[1][0] for line in result[0]]
                    legacy_text_results.append(LegacyTextResult(
                        page=page_number + 1,
                        text=page_text
                    ))

                    # Create annotated image with bounding boxes
                    boxes = [line[0] for line in result[0]]
                    from paddleocr import draw_ocr
                    im_show = draw_ocr(image, boxes, txts=None, scores=None, font_path=None)
                    annotated_image = Image.fromarray(im_show)
                    annotated_images.append(annotated_image)

                except Exception as e:
                    logger.error(f"[LEGACY] Error processing page {page_number + 1}: {e}")
                    continue

            # Create result PDF with annotated images
            if annotated_images:
                result_pdf_path = settings.OCR_RESULTS_DIR / f"{uuid.uuid4()}_result.pdf"
                pdf_result_base64 = await ocr_service.create_result_pdf(
                    annotated_images,
                    str(result_pdf_path)
                )

        else:
            # Process image
            logger.info(f"[LEGACY] Processing image file: {file.filename}")

            from PIL import Image
            import numpy as np
            image = Image.open(file_path).convert('RGB')
            image_np = np.array(image)

            # Perform OCR - get raw result
            result = ocr_service.ocr.ocr(image_np, cls=True)

            if not result or not result[0]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Empty image file"
                )

            # Store raw OCR result (legacy format)
            legacy_ocr_results.append(LegacyOCRResult(
                page=1,
                text=result
            ))

            # Extract text lines (legacy text_results format)
            page_text = [line[1][0] for line in result[0]]
            legacy_text_results.append(LegacyTextResult(
                page=1,
                text=page_text
            ))

            # Create annotated image with bounding boxes
            boxes = [line[0] for line in result[0]]
            from paddleocr import draw_ocr
            im_show = draw_ocr(image, boxes, txts=None, scores=None, font_path=None)
            annotated_image = Image.fromarray(im_show)

            # Create single-page PDF
            result_pdf_path = settings.OCR_RESULTS_DIR / f"{uuid.uuid4()}_result.pdf"
            pdf_result_base64 = await ocr_service.create_result_pdf(
                [annotated_image],
                str(result_pdf_path)
            )

        logger.info(f"[LEGACY] OCR processing completed")

        # Return legacy format response
        return LegacyOCRResponse(
            ocr_results=legacy_ocr_results,
            text_results=legacy_text_results,
            pdf_result_base64=pdf_result_base64,
            pdf_content=pdf_content
        )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise

    except Exception as e:
        logger.error(f"[LEGACY] OCR processing error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OCR processing failed: {str(e)}"
        )

    finally:
        # Cleanup: delete uploaded file after processing
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.debug(f"[LEGACY] Deleted uploaded file: {file_path}")
        except Exception as e:
            logger.error(f"[LEGACY] Error deleting uploaded file: {e}")
