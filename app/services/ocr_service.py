#!/usr/bin/env python3
"""
PaddleOCR service for OCR processing.
"""
import os
import base64
import time
from typing import List, Optional, Dict, Any, Tuple
from pathlib import Path
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR, draw_ocr
from pdf2image import convert_from_path
import fitz  # PyMuPDF
from fpdf import FPDF
from logzero import logger
import torch

from app.core.config import settings
from app.core.config_loader import config_loader
from app.schemas.ocr import OCRPageResult, OCRLine, OCRBox, PDFTextPage


class OCRService:
    """Service for handling OCR operations with PaddleOCR."""

    def __init__(self):
        """Initialize OCR service."""
        self.ocr = None
        self.is_initialized = False
        self.gpu_available = False

    async def initialize(self):
        """Initialize PaddleOCR model."""
        if self.is_initialized:
            logger.info("OCR service already initialized")
            return

        try:
            logger.info("Initializing PaddleOCR service...")

            # Check GPU availability
            self.gpu_available = torch.cuda.is_available() and config_loader.use_gpu
            device = 'cuda' if self.gpu_available else 'cpu'

            logger.info(f"GPU available: {self.gpu_available}")
            logger.info(f"Using device: {device}")
            logger.info(f"OCR language: {config_loader.ocr_language}")

            # Initialize PaddleOCR (version 2.7.3)
            self.ocr = PaddleOCR(
                use_angle_cls=config_loader.use_angle_cls,
                lang=config_loader.ocr_language,
                use_gpu=self.gpu_available,
                show_log=False
            )

            self.is_initialized = True
            logger.info("PaddleOCR service initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize OCR service: {e}", exc_info=True)
            raise

    def cleanup(self):
        """Cleanup GPU resources."""
        try:
            if self.gpu_available and torch.cuda.is_available():
                torch.cuda.empty_cache()
                logger.info("GPU memory cleared")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

    def is_gpu_available(self) -> bool:
        """Check if GPU is available."""
        return self.gpu_available

    def is_ready(self) -> bool:
        """Check if service is ready."""
        return self.is_initialized and self.ocr is not None

    async def extract_text_from_pdf(self, pdf_path: str) -> List[PDFTextPage]:
        """
        Extract text directly from searchable PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of PDFTextPage with extracted text per page
        """
        try:
            document = fitz.open(pdf_path)
            text_results = []

            for page_num in range(len(document)):
                page = document.load_page(page_num)
                text = page.get_text("text")

                if text.strip():
                    text_results.append(PDFTextPage(
                        page=page_num + 1,
                        text=text.strip()
                    ))

            document.close()
            return text_results

        except Exception as e:
            logger.warning(f"Failed to extract text from PDF: {e}")
            return []

    async def process_image(
        self,
        image: Image.Image,
        return_boxes: bool = True
    ) -> Tuple[OCRPageResult, Optional[Image.Image]]:
        """
        Process a single image with OCR.
        
        Args:
            image: PIL Image object
            return_boxes: Whether to include bounding boxes
            
        Returns:
            Tuple of (OCRPageResult, annotated_image)
        """
        if not self.is_ready():
            raise RuntimeError("OCR service not initialized")

        try:
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # Convert to numpy array
            image_np = np.array(image)

            # Perform OCR
            logger.info(f"Running PaddleOCR on image of size {image_np.shape}")
            result = self.ocr.ocr(image_np, cls=True)
            logger.info(f"OCR result type: {type(result)}, length: {len(result) if result else 0}")

            if not result or not result[0]:
                logger.warning(f"No text detected in image - result: {result}")
                return OCRPageResult(
                    page=1,
                    text_lines=[],
                    full_text=""
                ), None

            logger.info(f"OCR detected {len(result[0])} text lines")

            # Extract text lines with confidence scores
            text_lines = []
            boxes = []
            txts = []
            scores = []

            for line in result[0]:
                box_coords = line[0]
                text = line[1][0]
                confidence = float(line[1][1])

                boxes.append(box_coords)
                txts.append(text)
                scores.append(confidence)

                ocr_line = OCRLine(
                    text=text,
                    confidence=confidence,
                    box=OCRBox(coordinates=box_coords) if return_boxes else None
                )
                text_lines.append(ocr_line)

            # Combine all text
            full_text = '\n'.join([line.text for line in text_lines])

            # Create annotated image
            annotated_image = None
            logger.info(f"return_boxes={return_boxes}, boxes_count={len(boxes)}")
            if return_boxes and boxes:
                try:
                    logger.info(f"Drawing {len(boxes)} OCR boxes on image")
                    # Draw OCR results on image
                    im_show = draw_ocr(
                        image,
                        boxes,
                        txts=None,
                        scores=None,
                        font_path=None  # Will use default font
                    )
                    annotated_image = Image.fromarray(im_show)
                    logger.info(f"Successfully created annotated image")
                except Exception as e:
                    logger.error(f"Failed to draw OCR boxes: {e}", exc_info=True)

            return OCRPageResult(
                page=1,
                text_lines=text_lines,
                full_text=full_text
            ), annotated_image

        except Exception as e:
            logger.error(f"Error processing image: {e}", exc_info=True)
            raise

    async def process_pdf(
        self,
        pdf_path: str,
        return_boxes: bool = True,
        extract_text_first: bool = True,
        force_ocr_on_searchable: bool = False,
        dpi: int = 300
    ) -> Tuple[List[OCRPageResult], List[PDFTextPage], List[Image.Image]]:
        """
        Process a PDF file with OCR.

        Args:
            pdf_path: Path to PDF file
            return_boxes: Whether to include bounding boxes
            extract_text_first: Try to extract text directly first
            force_ocr_on_searchable: Force OCR even when PDF has searchable text (for table extraction)
            dpi: DPI for PDF to image conversion

        Returns:
            Tuple of (ocr_results, pdf_text_content, annotated_images)
        """
        if not self.is_ready():
            raise RuntimeError("OCR service not initialized")

        try:
            ocr_results = []
            pdf_text_content = []
            annotated_images = []

            # Try to extract text directly from PDF first
            skip_ocr = False
            if extract_text_first:
                pdf_text_content = await self.extract_text_from_pdf(pdf_path)
                if pdf_text_content:
                    logger.info(f"Extracted text from {len(pdf_text_content)} searchable pages")
                    # Skip OCR if we have text and not forcing OCR
                    if not force_ocr_on_searchable:
                        skip_ocr = True
                        logger.info("Skipping OCR processing - PDF has searchable text and force_ocr_on_searchable=False")

            # Skip OCR entirely if we have searchable text and not forcing OCR
            if skip_ocr:
                logger.info("Returning PDF text only, no OCR performed")
                return ocr_results, pdf_text_content, annotated_images

            # Get page count first
            from pdf2image import pdfinfo_from_path
            info = pdfinfo_from_path(pdf_path)
            total_pages = info.get("Pages", 0)
            logger.info(f"PDF has {total_pages} pages, converting at {dpi} DPI...")

            # Process pages in batches to avoid memory issues
            batch_size = 10  # Process 10 pages at a time
            for batch_start in range(0, total_pages, batch_size):
                batch_end = min(batch_start + batch_size, total_pages)
                logger.info(f"Converting pages {batch_start + 1}-{batch_end}...")

                # Convert batch of pages
                pages = convert_from_path(
                    pdf_path,
                    dpi=dpi,
                    first_page=batch_start + 1,
                    last_page=batch_end
                )

                # Process each page in batch
                for idx, image in enumerate(pages):
                    page_number = batch_start + idx
                    try:
                        logger.info(f"Processing page {page_number + 1}/{total_pages} with return_boxes={return_boxes}")

                        # Process with OCR
                        page_result, annotated_image = await self.process_image(
                            image,
                            return_boxes=return_boxes
                        )

                        # Update page number
                        page_result.page = page_number + 1

                        ocr_results.append(page_result)
                        logger.info(f"Page {page_number + 1}: OCR found {len(page_result.text_lines)} lines, annotated_image={'exists' if annotated_image else 'None'}")

                        if annotated_image:
                            annotated_images.append(annotated_image)
                            logger.info(f"Added annotated image for page {page_number + 1}, total annotated: {len(annotated_images)}")

                    except Exception as e:
                        logger.error(f"Error processing page {page_number + 1}: {e}", exc_info=True)
                        # Continue with next page
                        continue

            return ocr_results, pdf_text_content, annotated_images

        except Exception as e:
            logger.error(f"Error processing PDF: {e}", exc_info=True)
            raise

    async def create_result_pdf(
        self,
        annotated_images: List[Image.Image],
        output_path: str
    ) -> str:
        """
        Create a PDF from annotated images.
        
        Args:
            annotated_images: List of annotated PIL Images
            output_path: Path to save the result PDF
            
        Returns:
            Base64-encoded PDF content
        """
        try:
            if not annotated_images:
                return ""

            # Save images temporarily
            temp_image_paths = []
            for i, img in enumerate(annotated_images):
                temp_path = settings.OCR_TEMP_DIR / f"temp_page_{i}.jpg"
                img.save(temp_path, 'JPEG')
                temp_image_paths.append(temp_path)

            # Create PDF
            pdf = FPDF()
            for image_path in temp_image_paths:
                pdf.add_page()
                # A4 size: 210mm x 297mm
                pdf.image(str(image_path), x=0, y=0, w=210, h=297)

            # Save PDF
            pdf.output(str(output_path))

            # Read and encode PDF
            with open(output_path, "rb") as pdf_file:
                encoded_pdf = base64.b64encode(pdf_file.read()).decode('utf-8')

            # Cleanup temporary images
            for temp_path in temp_image_paths:
                try:
                    os.remove(temp_path)
                except Exception as e:
                    logger.warning(f"Failed to remove temp file {temp_path}: {e}")

            return encoded_pdf

        except Exception as e:
            logger.error(f"Error creating result PDF: {e}", exc_info=True)
            raise


# Create global OCR service instance
ocr_service = OCRService()
