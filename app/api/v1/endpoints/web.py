#!/usr/bin/env python3
"""
PaddleOCR web interface following pibiCo guidelines.
"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from logzero import logger

from app.core.config import settings

router = APIRouter()


@router.get("/", response_class=HTMLResponse, tags=["Web Interface"])
async def web_interface(request: Request):
    """
    Serve pibiCo-branded OCR web interface at root path.
    """
    # Use ROOT_PATH from settings for proxy compatibility
    base_path = settings.ROOT_PATH if settings.ROOT_PATH else ''
    api_endpoint = f"{base_path}{settings.API_V1_STR}/ocr"
    api_docs = f"{base_path}{settings.API_V1_STR}/docs"

    logger.info(f"Serving web interface - base: {base_path}")

    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="theme-color" content="#4682B4">
    <meta name="description" content="AI-powered OCR service by pibiCo">
    <title>PaddleOCR - pibiCo AI Services</title>

    <!-- Favicon -->
    <link rel="icon" type="image/svg+xml" href="{base_path}/static/pibico_icon.svg">

    <!-- Styles -->
    <link rel="stylesheet" href="{base_path}/static/css/bootstrap.min.css">
    <link rel="stylesheet" href="{base_path}/static/css/bootstrap-icons.min.css">
    <link rel="stylesheet" href="{base_path}/static/css/pibico.css">

    <!-- PDF.js Library -->
    <script src="{base_path}/static/js/pdf.min.js"></script>

    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica', Arial, sans-serif;
            background: linear-gradient(135deg, #2c5171 0%, #4682b4 50%, #6a9bc3 100%);
            min-height: 100vh;
            color: #1A1A2E;
        }}

        /* Navbar Card */
        .navbar {{
            position: fixed;
            top: 8px;
            left: 12px;
            right: 12px;
            z-index: 100;
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.6rem 1.5rem;
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            background: rgba(255, 255, 255, 0.85);
            border-radius: 12px;
            box-shadow: 0 0 12px rgba(70, 130, 180, 0.15),
                        0 0 4px rgba(70, 130, 180, 0.08);
            line-height: 1.1;
        }}

        .navbar-title {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica', Arial, sans-serif;
            font-size: 1.2rem;
            font-weight: 700;
            background: linear-gradient(135deg, #4682B4 0%, #B33A2B 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .navbar-nav {{
            display: flex;
            flex-direction: row;
            gap: 0.5rem;
            align-items: center;
            list-style: none;
            margin: 0;
            padding: 0;
        }}

        .navbar-nav li {{
            display: inline-block;
            margin: 0;
            padding: 0;
        }}

        .nav-link {{
            color: #4682B4;
            text-decoration: none;
            font-weight: 500;
            font-size: 0.8rem;
            padding: 0.35rem 0.75rem;
            border-radius: 8px;
            transition: all 0.2s ease;
        }}

        .nav-link:hover {{
            background: #D6E8F5;
            color: #365F8A;
        }}

        .btn-icon {{
            width: 34px;
            height: 34px;
            border: none;
            border-radius: 8px;
            background: #E8E8EA;
            color: #4682B4;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s ease;
        }}

        .btn-icon:hover {{
            background: #D6E8F5;
            color: #365F8A;
        }}

        /* Main Content */
        .app-main {{
            margin-top: 60px;
            margin-bottom: 44px;
            padding: 12px;
            max-width: 1200px;
            margin-left: auto;
            margin-right: auto;
        }}

        /* Floating Action Bar */
        .action-bar {{
            position: fixed;
            left: 12px;
            top: calc(50% - 48px);
            z-index: 100;
            display: flex;
            flex-direction: column;
            gap: 8px;
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            background: rgba(255, 255, 255, 0.85);
            border-radius: 12px;
            box-shadow: 0 0 12px rgba(70, 130, 180, 0.15),
                        0 0 4px rgba(70, 130, 180, 0.08);
            padding: 8px;
            cursor: grab;
            touch-action: none;
            user-select: none;
        }}

        .action-bar.dragging {{
            cursor: grabbing;
            box-shadow: 0 0 20px rgba(70, 130, 180, 0.25),
                        0 0 8px rgba(70, 130, 180, 0.12);
        }}

        .action-btn {{
            width: 40px;
            height: 40px;
            border: none;
            border-radius: 8px;
            cursor: pointer !important;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s ease;
        }}

        .action-btn-convert {{
            background: #B33A2B;
            color: #FFFFFF;
            box-shadow: 0 2px 8px rgba(179, 58, 43, 0.3);
        }}

        .action-btn-convert:hover {{
            background: #8A2A1F;
            transform: translateY(-1px);
        }}

        .action-btn-convert:disabled {{
            opacity: 0.5;
            cursor: not-allowed !important;
            transform: none;
        }}

        .action-btn-clear {{
            background: #E8E8EA;
            color: #6E6E76;
        }}

        .action-btn-clear:hover {{
            background: #D6E8F5;
            color: #365F8A;
        }}

        /* Cards */
        .pibico-card {{
            background: #FFFFFF;
            border: none;
            border-radius: 12px;
            padding: 24px;
            line-height: 1.2;
            box-shadow: 0 0 12px rgba(70, 130, 180, 0.15),
                        0 0 4px rgba(70, 130, 180, 0.08);
            transition: box-shadow 0.2s ease;
            margin-bottom: 20px;
        }}

        .pibico-card:hover {{
            box-shadow: 0 0 20px rgba(70, 130, 180, 0.25),
                        0 0 8px rgba(70, 130, 180, 0.12);
        }}

        .card-title {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica', Arial, sans-serif;
            font-size: 1.4rem;
            font-weight: 600;
            color: #1A1A2E;
            margin-bottom: 12px;
        }}

        .upload-area {{
            border: 2px dashed #4682B4;
            border-radius: 12px;
            padding: 40px;
            text-align: center;
            background: rgba(70, 130, 180, 0.05);
            cursor: pointer;
            transition: all 0.3s;
        }}

        .upload-area:hover {{
            background: rgba(70, 130, 180, 0.1);
            border-color: #365F8A;
        }}

        .upload-area.has-file {{
            background: rgba(70, 130, 180, 0.1);
            border-color: #4682B4;
            border-style: solid;
        }}

        .upload-area input[type="file"] {{
            display: none;
        }}

        .pibico-input {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica', Arial, sans-serif;
            font-size: 0.9rem;
            padding: 10px 12px;
            border: none;
            border-radius: 8px;
            background: #E8E8EA;
            color: #1A1A2E;
            width: 100%;
            outline: none;
            transition: box-shadow 0.2s ease;
        }}

        .pibico-input:focus {{
            box-shadow: 0 0 0 2px #4682B4;
            background: #FFFFFF;
        }}

        .form-group {{
            margin-bottom: 16px;
        }}

        .form-label {{
            display: block;
            font-weight: 500;
            margin-bottom: 6px;
            color: #1A1A2E;
        }}

        .result-container {{
            margin-top: 20px;
            padding: 16px;
            background: #F8F9FA;
            border-radius: 8px;
            display: none;
        }}

        .result-container.show {{
            display: block;
        }}

        .spinner {{
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(70, 130, 180, 0.3);
            border-radius: 50%;
            border-top-color: #4682B4;
            animation: spin 1s linear infinite;
        }}

        @keyframes spin {{
            to {{ transform: rotate(360deg); }}
        }}

        /* Toast Notifications */
        .toast-container {{
            position: fixed;
            top: 70px;
            right: 20px;
            z-index: 9999;
            display: flex;
            flex-direction: column;
            gap: 10px;
            max-width: 400px;
        }}

        .toast {{
            background: #FFFFFF;
            border-radius: 8px;
            padding: 12px 16px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            display: flex;
            align-items: center;
            gap: 12px;
            animation: slideIn 0.3s ease;
            border-left: 4px solid #4682B4;
        }}

        .toast.success {{
            border-left-color: #28a745;
        }}

        .toast.error {{
            border-left-color: #B33A2B;
        }}

        .toast.warning {{
            border-left-color: #FFC107;
        }}

        .toast.info {{
            border-left-color: #4682B4;
        }}

        .toast-icon {{
            font-size: 1.5rem;
            flex-shrink: 0;
        }}

        .toast.success .toast-icon {{
            color: #28a745;
        }}

        .toast.error .toast-icon {{
            color: #B33A2B;
        }}

        .toast.warning .toast-icon {{
            color: #FFC107;
        }}

        .toast.info .toast-icon {{
            color: #4682B4;
        }}

        .toast-content {{
            flex: 1;
            font-size: 0.9rem;
            color: #1A1A2E;
        }}

        .toast-close {{
            background: none;
            border: none;
            color: #6E6E76;
            cursor: pointer;
            font-size: 1.2rem;
            padding: 0;
            line-height: 1;
        }}

        .toast-close:hover {{
            color: #1A1A2E;
        }}

        @keyframes slideIn {{
            from {{
                transform: translateX(400px);
                opacity: 0;
            }}
            to {{
                transform: translateX(0);
                opacity: 1;
            }}
        }}

        @keyframes slideOut {{
            from {{
                transform: translateX(0);
                opacity: 1;
            }}
            to {{
                transform: translateX(400px);
                opacity: 0;
            }}
        }}

        /* Footer Card */
        .app-footer {{
            position: fixed;
            bottom: 8px;
            left: 12px;
            right: 12px;
            z-index: 100;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            padding: 0.4rem 1.5rem;
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            background: rgba(255, 255, 255, 0.85);
            border-radius: 12px;
            box-shadow: 0 0 12px rgba(70, 130, 180, 0.15),
                        0 0 4px rgba(70, 130, 180, 0.08);
            font-size: 0.75rem;
            color: #6E6E76;
        }}

        .footer-separator {{
            color: #C8C8CC;
        }}

        .footer-link {{
            color: #4682B4;
            text-decoration: none;
        }}

        .footer-link:hover {{
            text-decoration: underline;
        }}

        /* Slide Panel */
        .pibico-panel-backdrop {{
            position: fixed;
            inset: 0;
            background: rgba(26, 26, 46, 0.4);
            z-index: 999;
            opacity: 0;
            visibility: hidden;
            transition: opacity 0.3s ease, visibility 0.3s ease;
        }}

        .pibico-panel-backdrop.active {{
            opacity: 1;
            visibility: visible;
        }}

        .pibico-panel {{
            position: fixed;
            top: 0;
            right: 0;
            width: 45%;
            height: 100vh;
            background: #FFFFFF;
            z-index: 1000;
            transform: translateX(100%);
            transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            overflow-y: auto;
            box-shadow: -4px 0 24px rgba(26, 26, 46, 0.15);
        }}

        .pibico-panel.active {{
            transform: translateX(0);
        }}

        .pibico-panel-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 12px 16px;
            background: linear-gradient(135deg, #4682B4 0%, #365F8A 100%);
            color: #FFFFFF;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica', Arial, sans-serif;
            font-weight: 600;
            position: sticky;
            top: 0;
            z-index: 1;
        }}

        .pibico-panel-close {{
            background: none;
            border: none;
            color: #FFFFFF;
            font-size: 1.5rem;
            cursor: pointer;
            padding: 4px 8px;
            border-radius: 6px;
            line-height: 1;
        }}

        .pibico-panel-close:hover {{
            background: rgba(255, 255, 255, 0.15);
        }}

        .pibico-panel-body {{
            padding: 20px;
        }}

        @media (max-width: 768px) {{
            .pibico-panel {{ width: 100%; }}
            .navbar {{
                left: 6px;
                right: 6px;
                top: 6px;
                padding: 3px 12px;
            }}
            .navbar-title {{ font-size: 1.2rem; }}
            .app-footer {{
                left: 6px;
                right: 6px;
                bottom: 6px;
                padding: 3px 12px;
            }}
        }}
    </style>
</head>
<body>
    <!-- Navbar -->
    <nav class="navbar">
        <span class="navbar-title">AI OCR</span>
        <ul class="navbar-nav">
            <li><a href="{api_docs}" class="nav-link" target="_blank">API Docs</a></li>
            <li><button class="btn-icon" onclick="openSettings()" title="Settings">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="3"/>
                    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
                </svg>
            </button></li>
        </ul>
    </nav>

    <!-- Main Content -->
    <main class="app-main">
        <div class="pibico-card">
            <h2 class="card-title">
                <i class="bi bi-file-earmark-text"></i> OCR Document Processing
            </h2>
            <p style="margin-bottom: 20px; color: #6E6E76;">
                Upload images or PDF files to extract text using AI-powered OCR
            </p>

            <div class="upload-area" id="uploadArea" onclick="document.getElementById('fileInput').click()">
                <input type="file" id="fileInput" accept=".jpg,.jpeg,.png,.bmp,.tiff,.pdf,.webp" onchange="handleFileSelect(event)">
                <div id="uploadPrompt">
                    <i class="bi bi-cloud-upload" style="font-size: 3rem; color: #4682B4;"></i>
                    <p style="margin-top: 12px; font-size: 1.1rem; color: #1A1A2E;">
                        Click to upload or drag & drop
                    </p>
                    <p style="color: #6E6E76; font-size: 0.85rem;">
                        Supports: JPG, PNG, PDF, TIFF, BMP, WebP
                    </p>
                </div>
                <div id="fileInfo" style="display: none; text-align: center;">
                    <i class="bi bi-file-earmark-check" style="font-size: 2.5rem; color: #4682B4;"></i>
                    <p style="margin-top: 8px; font-weight: 600; color: #1A1A2E;">
                        <span id="fileNameText"></span>
                    </p>
                    <p style="color: #6E6E76; font-size: 0.85rem;">
                        <span id="fileSizeText"></span>
                    </p>
                </div>
            </div>

            <!-- Preview Section -->
            <div id="previewSection" style="display: none; margin-top: 20px; background: white; padding: 16px; border-radius: 8px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                    <h3 style="margin: 0; font-weight: 600; color: #1A1A2E;">Preview</h3>

                    <!-- PDF Controls -->
                    <div id="pdfControls" style="display: none; gap: 6px;">
                        <button onclick="openPDFInBrowser()" class="btn-icon" title="Open in browser PDF viewer" style="width: 32px; height: 32px;">
                            <i class="bi bi-box-arrow-up-right"></i>
                        </button>
                        <button onclick="zoomPDF('fit')" class="btn-icon" title="Fit to width" style="width: 32px; height: 32px;">
                            <i class="bi bi-arrows-angle-contract"></i>
                        </button>
                        <button onclick="zoomPDF('out')" class="btn-icon" title="Zoom out" style="width: 32px; height: 32px;">
                            <i class="bi bi-zoom-out"></i>
                        </button>
                        <button onclick="zoomPDF('in')" class="btn-icon" title="Zoom in" style="width: 32px; height: 32px;">
                            <i class="bi bi-zoom-in"></i>
                        </button>
                    </div>
                </div>

                <div style="border: 1px solid #E8E8EA; border-radius: 8px; padding: 16px; background: #F8F9FA; text-align: center; max-height: 600px; overflow: auto;">
                    <!-- Image preview -->
                    <img id="previewImage" alt="Image preview" style="max-width: 100%; height: auto; border-radius: 4px; display: none;" />

                    <!-- PDF preview -->
                    <div id="previewPdf" style="display: none;">
                        <div style="margin-bottom: 12px; color: #4682B4; font-weight: 500;">
                            <i class="bi bi-file-pdf"></i> <span id="pdfPageInfo">PDF Document - Page 1</span>
                        </div>
                        <canvas id="pdfCanvas" style="max-width: 100%; height: auto; border: 1px solid #E8E8EA; border-radius: 4px; background: white;"></canvas>
                        <div id="pdfLoading" style="padding: 40px; color: #6E6E76;">
                            <div class="spinner" style="margin: 0 auto 12px;"></div>
                            <p>Loading PDF preview...</p>
                        </div>
                    </div>
                </div>
            </div>

            <div id="resultContainer" class="result-container">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                    <h3 style="margin: 0;">Results</h3>
                    <button class="btn-icon" onclick="downloadResults()" title="Download as TXT" id="downloadBtn">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                            <polyline points="7 10 12 15 17 10"></polyline>
                            <line x1="12" y1="15" x2="12" y2="3"></line>
                        </svg>
                    </button>
                </div>
                <div id="resultContent"></div>
            </div>
        </div>
    </main>

    <!-- Floating Action Bar -->
    <div class="action-bar" id="actionBar">
        <button class="action-btn action-btn-convert" id="convertBtn" onclick="processOCR()" title="Process OCR" disabled>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="16 3 21 3 21 8"></polyline>
                <line x1="4" y1="20" x2="21" y2="3"></line>
                <polyline points="21 16 21 21 16 21"></polyline>
                <line x1="15" y1="15" x2="21" y2="21"></line>
                <line x1="4" y1="4" x2="9" y2="9"></line>
            </svg>
        </button>
        <button class="action-btn action-btn-clear" onclick="clearAll()" title="Clear">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
            </svg>
        </button>
    </div>

    <!-- Toast Container -->
    <div class="toast-container" id="toastContainer"></div>

    <!-- Footer -->
    <footer class="app-footer">
        <span>&copy; 2025 pibiCo</span>
        <span class="footer-separator">|</span>
        <a href="{api_docs}" target="_blank" class="footer-link">API Documentation</a>
        <span class="footer-separator">|</span>
        <span>Version 1.0</span>
    </footer>

    <!-- Settings Panel -->
    <div class="pibico-panel-backdrop" id="settingsBackdrop" onclick="closeSettings()"></div>
    <div class="pibico-panel" id="settingsPanel">
        <div class="pibico-panel-header">
            <span><i class="bi bi-gear"></i> Settings</span>
            <button class="pibico-panel-close" onclick="closeSettings()">&times;</button>
        </div>
        <div class="pibico-panel-body">
            <h3 style="margin-bottom: 16px; font-weight: 600;">Authentication</h3>
            <div class="form-group">
                <label class="form-label">API Key</label>
                <input type="password" id="settingsApiKey" class="pibico-input" placeholder="Enter your API Key">
            </div>

            <h3 style="margin: 24px 0 16px 0; font-weight: 600;">OCR Options</h3>
            <div class="form-group">
                <label class="form-label">Language</label>
                <select id="language" class="pibico-input">
                    <option value="es">Spanish</option>
                    <option value="en">English</option>
                    <option value="fr">French</option>
                    <option value="de">German</option>
                </select>
            </div>
            <div class="form-group">
                <label class="form-label">
                    <input type="checkbox" id="returnBoxes" checked> Include bounding boxes
                </label>
            </div>
            <div class="form-group">
                <label class="form-label">
                    <input type="checkbox" id="pdfTextExtraction" checked> Extract text from searchable PDFs
                </label>
            </div>
            <div class="form-group">
                <label class="form-label">PDF DPI</label>
                <select id="dpi" class="pibico-input">
                    <option value="200">200 DPI (Fast)</option>
                    <option value="300" selected>300 DPI (Balanced)</option>
                    <option value="400">400 DPI (High Quality)</option>
                </select>
            </div>

            <button class="pibico-btn pibico-btn-primary" onclick="saveSettings()">
                <i class="bi bi-check-circle"></i> Save Settings
            </button>
        </div>
    </div>

    <script>
        const API_ENDPOINT = '{api_endpoint}';
        const BASE_PATH = '{base_path}';

        // Configure PDF.js worker
        if (typeof pdfjsLib !== 'undefined') {{
            pdfjsLib.GlobalWorkerOptions.workerSrc = BASE_PATH + '/static/js/pdf.worker.min.js';
        }}

        let selectedFile = null;
        let apiKey = localStorage.getItem('paddleocr_api_key') || '';
        let currentResult = null;
        let currentPDF = null;
        let currentPage = null;
        let currentScale = 1.5;
        let pdfBlobURL = null;

        // Create a DOM element with text content (safe from XSS)
        function createElement(tag, textContent = '', className = '') {{
            const el = document.createElement(tag);
            if (textContent) el.textContent = textContent;
            if (className) el.className = className;
            return el;
        }}

        // Create element with HTML content
        function createHTMLElement(tag, htmlContent = '', className = '') {{
            const el = document.createElement(tag);
            if (htmlContent) el.innerHTML = htmlContent;
            if (className) el.className = className;
            return el;
        }}

        // Toast notification system
        function showToast(message, type = 'info', duration = 4000) {{
            const container = document.getElementById('toastContainer');
            const toast = document.createElement('div');
            toast.className = 'toast ' + type;

            const icons = {{
                success: '<i class="bi bi-check-circle-fill"></i>',
                error: '<i class="bi bi-x-circle-fill"></i>',
                warning: '<i class="bi bi-exclamation-triangle-fill"></i>',
                info: '<i class="bi bi-info-circle-fill"></i>'
            }};

            // Create icon
            const iconDiv = createHTMLElement('div', icons[type] || icons.info, 'toast-icon');

            // Create content with safe text
            const contentDiv = createElement('div', message, 'toast-content');

            // Create close button
            const closeBtn = createHTMLElement('button', '&times;', 'toast-close');
            closeBtn.onclick = function() {{ this.parentElement.remove(); }};

            toast.appendChild(iconDiv);
            toast.appendChild(contentDiv);
            toast.appendChild(closeBtn);
            container.appendChild(toast);

            // Auto remove after duration
            setTimeout(() => {{
                toast.style.animation = 'slideOut 0.3s ease';
                setTimeout(() => toast.remove(), 300);
            }}, duration);
        }}

        // Render PDF preview using PDF.js
        async function renderPDFPreview(file, scale) {{
            const canvas = document.getElementById('pdfCanvas');
            const loadingDiv = document.getElementById('pdfLoading');
            const pdfPageInfo = document.getElementById('pdfPageInfo');
            const pdfControls = document.getElementById('pdfControls');

            // Use provided scale or current scale
            if (scale !== undefined) {{
                currentScale = scale;
            }}

            // Show loading, hide canvas
            canvas.style.display = 'none';
            loadingDiv.style.display = 'block';

            try {{
                // If we don't have the PDF loaded yet, load it
                if (!currentPDF) {{
                    // Read file as ArrayBuffer
                    const arrayBuffer = await file.arrayBuffer();

                    // Create blob URL for browser viewer
                    const blob = new Blob([arrayBuffer], {{ type: 'application/pdf' }});
                    if (pdfBlobURL) {{
                        URL.revokeObjectURL(pdfBlobURL);
                    }}
                    pdfBlobURL = URL.createObjectURL(blob);

                    // Load PDF document
                    const loadingTask = pdfjsLib.getDocument({{data: arrayBuffer}});
                    currentPDF = await loadingTask.promise;
                }}

                // Get first page
                currentPage = await currentPDF.getPage(1);

                // Calculate scale to fit width if scale is 'fit'
                let renderScale = currentScale;
                if (scale === 'fit') {{
                    const containerWidth = canvas.parentElement.clientWidth - 40;
                    const viewport = currentPage.getViewport({{scale: 1}});
                    renderScale = containerWidth / viewport.width;
                    currentScale = renderScale;
                }}

                // Set canvas dimensions
                const viewport = currentPage.getViewport({{scale: renderScale}});
                canvas.height = viewport.height;
                canvas.width = viewport.width;

                // Render PDF page
                const renderContext = {{
                    canvasContext: canvas.getContext('2d'),
                    viewport: viewport
                }};

                await currentPage.render(renderContext).promise;

                // Update page info
                pdfPageInfo.textContent = 'PDF Document - Page 1 of ' + currentPDF.numPages + ' (Scale: ' + Math.round(renderScale * 100) + '%)';

                // Show canvas, hide loading, show controls
                canvas.style.display = 'block';
                loadingDiv.style.display = 'none';
                pdfControls.style.display = 'flex';
            }} catch (error) {{
                console.error('Error rendering PDF:', error);
                loadingDiv.innerHTML = '<p style="color: #B33A2B;"><i class="bi bi-exclamation-circle"></i> Error loading PDF preview</p>';
                showToast('Failed to render PDF preview', 'error');
            }}
        }}

        // Zoom PDF
        function zoomPDF(action) {{
            if (!selectedFile || !currentPDF) return;

            if (action === 'in') {{
                currentScale = Math.min(currentScale + 0.25, 5);
                renderPDFPreview(selectedFile, currentScale);
            }} else if (action === 'out') {{
                currentScale = Math.max(currentScale - 0.25, 0.5);
                renderPDFPreview(selectedFile, currentScale);
            }} else if (action === 'fit') {{
                renderPDFPreview(selectedFile, 'fit');
            }}
        }}

        // Open PDF in browser viewer
        function openPDFInBrowser() {{
            if (pdfBlobURL) {{
                window.open(pdfBlobURL, '_blank');
            }} else {{
                showToast('PDF not loaded yet', 'warning');
            }}
        }}

        function handleFileSelect(event) {{
            selectedFile = event.target.files[0];
            if (selectedFile) {{
                // Reset PDF state for new file
                currentPDF = null;
                currentPage = null;
                currentScale = 1.5;
                if (pdfBlobURL) {{
                    URL.revokeObjectURL(pdfBlobURL);
                    pdfBlobURL = null;
                }}

                // Enable convert button
                document.getElementById('convertBtn').disabled = false;

                // Update upload area UI
                const uploadArea = document.getElementById('uploadArea');
                uploadArea.classList.add('has-file');
                document.getElementById('uploadPrompt').style.display = 'none';
                document.getElementById('fileInfo').style.display = 'block';

                // Show file details
                document.getElementById('fileNameText').textContent = selectedFile.name;
                const fileSizeMB = (selectedFile.size / 1024 / 1024).toFixed(2);
                document.getElementById('fileSizeText').textContent = fileSizeMB + ' MB';

                // Show preview
                const ext = selectedFile.name.split('.').pop().toLowerCase();

                const previewSection = document.getElementById('previewSection');
                const previewImage = document.getElementById('previewImage');
                const previewPdf = document.getElementById('previewPdf');
                const pdfControls = document.getElementById('pdfControls');

                if (['jpg', 'jpeg', 'png', 'bmp', 'webp', 'tiff'].includes(ext)) {{
                    // Image preview
                    const reader = new FileReader();
                    reader.onload = function(e) {{
                        previewImage.src = e.target.result;
                        previewImage.style.display = 'block';
                        previewPdf.style.display = 'none';
                        pdfControls.style.display = 'none';
                        previewSection.style.display = 'block';
                    }};
                    reader.onerror = function(e) {{
                        console.error('FileReader error:', e);
                        showToast('Failed to load image preview', 'error');
                    }};
                    reader.readAsDataURL(selectedFile);
                }} else if (ext === 'pdf') {{
                    // PDF preview with rendering
                    previewImage.style.display = 'none';
                    previewPdf.style.display = 'block';
                    previewSection.style.display = 'block';

                    // Render PDF preview
                    renderPDFPreview(selectedFile);
                }} else {{
                    // Unsupported file type
                    previewSection.style.display = 'none';
                    pdfControls.style.display = 'none';
                }}
            }}
        }}

        function clearAll() {{
            selectedFile = null;
            currentResult = null;
            document.getElementById('fileInput').value = '';
            document.getElementById('convertBtn').disabled = true;
            document.getElementById('resultContainer').classList.remove('show');
            document.getElementById('resultContent').innerHTML = '';

            // Reset upload area UI
            const uploadArea = document.getElementById('uploadArea');
            uploadArea.classList.remove('has-file');
            document.getElementById('uploadPrompt').style.display = 'block';
            document.getElementById('fileInfo').style.display = 'none';
            document.getElementById('previewSection').style.display = 'none';

            // Reset preview elements
            document.getElementById('previewImage').style.display = 'none';
            document.getElementById('previewPdf').style.display = 'none';
            document.getElementById('pdfControls').style.display = 'none';

            // Reset PDF state
            currentPDF = null;
            currentPage = null;
            currentScale = 1.5;
            if (pdfBlobURL) {{
                URL.revokeObjectURL(pdfBlobURL);
                pdfBlobURL = null;
            }}
        }}

        async function processOCR() {{
            if (!apiKey) {{
                showToast('Please configure your API key in Settings first', 'warning');
                openSettings();
                return;
            }}

            if (!selectedFile) {{
                showToast('Please select a file first', 'warning');
                return;
            }}

            const btn = document.getElementById('convertBtn');
            const originalHTML = btn.innerHTML;
            btn.disabled = true;
            btn.innerHTML = '<span class="spinner"></span>';

            const formData = new FormData();
            formData.append('file', selectedFile);
            formData.append('language', document.getElementById('language').value);
            formData.append('return_boxes', document.getElementById('returnBoxes').checked);
            formData.append('enable_pdf_text_extraction', document.getElementById('pdfTextExtraction').checked);
            formData.append('dpi', document.getElementById('dpi').value);

            try {{
                const response = await fetch(API_ENDPOINT, {{
                    method: 'POST',
                    headers: {{
                        'X-API-Key': apiKey
                    }},
                    body: formData
                }});

                if (response.ok) {{
                    const result = await response.json();
                    displayResults(result);
                    showToast('OCR processing completed successfully', 'success');
                }} else {{
                    const error = await response.json();
                    showToast('Error: ' + (error.detail || 'OCR processing failed'), 'error');
                }}
            }} catch (error) {{
                showToast('Error: ' + error.message, 'error');
            }} finally {{
                btn.innerHTML = originalHTML;
                if (selectedFile) {{
                    btn.disabled = false;
                }}
            }}
        }}

        function displayResults(result) {{
            const container = document.getElementById('resultContainer');
            const content = document.getElementById('resultContent');
            currentResult = result;  // Store for download

            // Clear previous content
            content.innerHTML = '';

            // File info
            const fileP = createElement('p');
            fileP.innerHTML = '<strong>File:</strong> ';
            fileP.appendChild(document.createTextNode(result.filename));
            content.appendChild(fileP);

            // Processing time
            const timeP = createElement('p');
            timeP.innerHTML = '<strong>Processing Time:</strong> ' + result.processing_time.toFixed(2) + 's';
            content.appendChild(timeP);

            // Check if we have OCR results
            if (result.ocr_results && result.ocr_results.length > 0) {{
                const pagesP = createElement('p');
                pagesP.innerHTML = '<strong>Pages Processed:</strong> ' + result.ocr_results.length;
                content.appendChild(pagesP);

                const h4 = createElement('h4', 'OCR Results:');
                h4.style.marginTop = '16px';
                content.appendChild(h4);

                result.ocr_results.forEach((page, idx) => {{
                    const pageDiv = createElement('div');
                    pageDiv.style.cssText = 'margin: 12px 0; padding: 12px; background: white; border-radius: 8px;';

                    const pageTitle = createHTMLElement('strong', 'Page ' + (idx + 1) + ':');
                    pageDiv.appendChild(pageTitle);
                    pageDiv.appendChild(document.createElement('br'));

                    let text = '(no text detected)';
                    if (page.text_lines && Array.isArray(page.text_lines) && page.text_lines.length > 0) {{
                        text = page.text_lines.map(line => line.text || '').filter(t => t).join(' ');
                    }}

                    const textP = createElement('p', text);
                    textP.style.marginTop = '8px';
                    pageDiv.appendChild(textP);

                    content.appendChild(pageDiv);
                }});
            }}

            // Check if we have PDF extracted text
            if (result.pdf_text_content && result.pdf_text_content.pages && result.pdf_text_content.pages.length > 0) {{
                const noteDiv = createElement('div');
                noteDiv.style.cssText = 'margin: 16px 0; padding: 12px; background: #E8F4FC; border-left: 4px solid #4682B4; border-radius: 4px;';

                const noteP1 = createHTMLElement('p', '<strong><i class="bi bi-info-circle"></i> Note:</strong> This PDF contains searchable text. Showing extracted text without OCR.');
                noteP1.style.marginBottom = '8px';
                noteDiv.appendChild(noteP1);

                const noteP2 = createElement('p', 'To process images in this PDF, disable "Extract text from searchable PDFs" in Settings.');
                noteP2.style.cssText = 'font-size: 0.85rem; color: #6E6E76;';
                noteDiv.appendChild(noteP2);

                content.appendChild(noteDiv);

                const h4 = createElement('h4', 'Extracted PDF Text:');
                h4.style.marginTop = '16px';
                content.appendChild(h4);

                result.pdf_text_content.pages.forEach((page) => {{
                    const pageDiv = createElement('div');
                    pageDiv.style.cssText = 'margin: 12px 0; padding: 12px; background: white; border-radius: 8px;';

                    const pageTitle = createHTMLElement('strong', 'Page ' + page.page_number + ':');
                    pageDiv.appendChild(pageTitle);
                    pageDiv.appendChild(document.createElement('br'));

                    const textP = createElement('p', page.text || '(no text found)');
                    textP.style.cssText = 'margin-top: 8px; white-space: pre-wrap;';
                    pageDiv.appendChild(textP);

                    content.appendChild(pageDiv);
                }});
            }}

            // If no results at all
            if ((!result.ocr_results || result.ocr_results.length === 0) &&
                (!result.pdf_text_content || !result.pdf_text_content.pages || result.pdf_text_content.pages.length === 0)) {{
                const noResultDiv = createElement('div');
                noResultDiv.style.cssText = 'margin: 16px 0; padding: 12px; background: #FFF3CD; border-left: 4px solid #FFC107; border-radius: 4px;';

                const titleP = createHTMLElement('p', '<strong><i class="bi bi-exclamation-triangle"></i> No text found</strong>');
                noResultDiv.appendChild(titleP);

                const msgP = createElement('p', 'The document may be empty or contain only images. Try disabling "Extract text from searchable PDFs" in Settings to force OCR processing.');
                msgP.style.cssText = 'margin-top: 8px; font-size: 0.9rem;';
                noResultDiv.appendChild(msgP);

                content.appendChild(noResultDiv);
            }}

            container.classList.add('show');
        }}

        function downloadResults() {{
            if (!currentResult) {{
                showToast('No results to download', 'warning');
                return;
            }}

            let textContent = '';
            const nl = String.fromCharCode(10);  // newline character
            textContent += 'File: ' + currentResult.filename + nl;
            textContent += 'Processing Time: ' + currentResult.processing_time.toFixed(2) + 's' + nl;
            textContent += 'Generated: ' + new Date().toLocaleString() + nl;
            textContent += '='.repeat(60) + nl + nl;

            // Extract OCR results
            if (currentResult.ocr_results && currentResult.ocr_results.length > 0) {{
                textContent += 'OCR RESULTS:' + nl;
                textContent += '='.repeat(60) + nl + nl;
                currentResult.ocr_results.forEach((page, idx) => {{
                    textContent += 'Page ' + (idx + 1) + ':' + nl;
                    textContent += '-'.repeat(40) + nl;
                    if (page.text_lines && Array.isArray(page.text_lines) && page.text_lines.length > 0) {{
                        page.text_lines.forEach(line => {{
                            if (line.text) {{
                                textContent += line.text + nl;
                            }}
                        }});
                    }} else {{
                        textContent += '(no text detected)' + nl;
                    }}
                    textContent += nl;
                }});
            }}

            // Extract PDF text content
            if (currentResult.pdf_text_content && currentResult.pdf_text_content.pages && currentResult.pdf_text_content.pages.length > 0) {{
                textContent += 'EXTRACTED PDF TEXT:' + nl;
                textContent += '='.repeat(60) + nl + nl;
                currentResult.pdf_text_content.pages.forEach((page) => {{
                    textContent += 'Page ' + page.page_number + ':' + nl;
                    textContent += '-'.repeat(40) + nl;
                    textContent += (page.text || '(no text found)') + nl + nl;
                }});
            }}

            // Create and download file
            const blob = new Blob([textContent], {{ type: 'text/plain;charset=utf-8' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            const originalName = currentResult.filename.replace(/\\.[^/.]+$/, '');
            a.download = originalName + '_ocr.txt';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);

            showToast('Results downloaded successfully', 'success');
        }}

        function openSettings() {{
            document.getElementById('settingsPanel').classList.add('active');
            document.getElementById('settingsBackdrop').classList.add('active');
            document.getElementById('settingsApiKey').value = apiKey;
        }}

        function closeSettings() {{
            document.getElementById('settingsPanel').classList.remove('active');
            document.getElementById('settingsBackdrop').classList.remove('active');
        }}

        function saveSettings() {{
            apiKey = document.getElementById('settingsApiKey').value.trim();
            if (apiKey) {{
                localStorage.setItem('paddleocr_api_key', apiKey);
                closeSettings();
                showToast('Settings saved successfully!', 'success');
            }} else {{
                showToast('Please enter an API key', 'warning');
            }}
        }}

        // Close panels on Escape key
        document.addEventListener('keydown', (e) => {{
            if (e.key === 'Escape') {{
                closeSettings();
            }}
        }});

        // Initialize draggable action bar
        function initDraggableActionBar() {{
            const bar = document.querySelector('.action-bar');
            if (!bar) return;

            let isDragging = false;
            let offsetX = 0;
            let offsetY = 0;

            bar.addEventListener('pointerdown', (e) => {{
                if (e.target.closest('.action-btn')) return;
                isDragging = true;
                offsetX = e.clientX - bar.getBoundingClientRect().left;
                offsetY = e.clientY - bar.getBoundingClientRect().top;
                bar.setPointerCapture(e.pointerId);
                bar.classList.add('dragging');
            }});

            bar.addEventListener('pointermove', (e) => {{
                if (!isDragging) return;
                const x = Math.max(0, Math.min(e.clientX - offsetX, window.innerWidth - bar.offsetWidth));
                const y = Math.max(0, Math.min(e.clientY - offsetY, window.innerHeight - bar.offsetHeight));
                bar.style.left = x + 'px';
                bar.style.top = y + 'px';
            }});

            bar.addEventListener('pointerup', () => {{
                isDragging = false;
                bar.classList.remove('dragging');
            }});
        }}

        // Initialize on load
        window.addEventListener('DOMContentLoaded', initDraggableActionBar);
    </script>
</body>
</html>
    """

    return HTMLResponse(content=html_content)
