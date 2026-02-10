#!/usr/bin/env python3
"""
Forge web interface for OCR processing.
"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from logzero import logger

from app.core.config import settings

router = APIRouter()


@router.get("/forge", response_class=HTMLResponse, tags=["Web Interface"])
async def forge_interface(request: Request):
    """
    Serve Forge web interface for OCR processing.
    """
    # Use ROOT_PATH from settings for proxy compatibility
    base_path = settings.ROOT_PATH if settings.ROOT_PATH else ''
    api_endpoint = f"{base_path}{settings.API_V1_STR}/ocr"

    logger.info(f"Serving Forge interface - base: {base_path}")

    html_content = f"""
<!DOCTYPE html>
<html lang="en" id="html-root">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <meta name="theme-color" content="#10b981">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="default">
    <meta name="apple-mobile-web-app-title" content="OCR Forge">
    <meta name="description" content="Extract text from images and PDFs with AI-powered OCR">
    <title>OCR Forge</title>

    <!-- PWA Manifest -->
    <link rel="manifest" href="{base_path}/static/manifest.json">

    <!-- Icons -->
    <link rel="icon" type="image/png" sizes="192x192" href="{base_path}/static/icon-192.png">
    <link rel="icon" type="image/png" sizes="512x512" href="{base_path}/static/icon-512.png">
    <link rel="apple-touch-icon" href="{base_path}/static/icon-192.png">

    <link rel="stylesheet" href="{base_path}/static/css/bootstrap.min.css">
    <link rel="stylesheet" href="{base_path}/static/css/bootstrap-icons.min.css">
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@300;400;500;600;700&family=Raleway:wght@300;400;500;600;700&display=swap">
    <link rel="stylesheet" href="{base_path}/static/css/forge.css">
</head>
<body>
    <div class="app-container" id="appContainer">
        <!-- Mobile Overlay -->
        <div class="mobile-overlay" id="mobileOverlay" onclick="closeSidebar()"></div>

        <!-- Sidebar -->
        <div class="sidebar" id="sidebar">
            <div class="sidebar-header">
                <button class="sidebar-toggle" onclick="toggleSidebar()">
                    <i class="bi bi-chevron-right" id="sidebarIcon"></i>
                </button>
                <div class="sidebar-title">OCR Forge</div>
            </div>
            <button class="new-session-btn btn btn-outline-light" onclick="newSession()">
                <i class="bi bi-plus-circle"></i> New Session
            </button>
            <div class="search-box">
                <span>🔍</span>
                <input type="text" placeholder="Search sessions..." id="searchInput" oninput="filterSessions()">
            </div>
            <div class="sessions-list" id="sessionsList"></div>
            <div class="sidebar-footer">
                <button class="sidebar-user-btn" onclick="openSettings()">
                    <span class="user-avatar">O</span>
                    <div class="user-info">
                        <div class="user-name">OCR User</div>
                    </div>
                    <span class="settings-icon">⚙️</span>
                </button>
            </div>
        </div>

        <!-- Main Content -->
        <div class="main-content">
            <div class="top-bar">
                <button class="sidebar-toggle" onclick="toggleSidebar()">
                    <i class="bi bi-chevron-right" id="topbarIcon"></i>
                </button>
            </div>
            <div class="ocr-area" id="ocrArea">
                <div class="welcome-message">
                    <h1><i class="bi bi-file-text"></i> OCR Forge</h1>
                    <p>Upload images or PDFs to extract text with AI-powered OCR</p>
                </div>
            </div>
            <div class="controls">
                <div class="processing-status" id="processingStatus">
                    <div class="processing-spinner"></div>
                    <span>Processing</span>
                    <span class="processing-info" id="processingInfo"></span>
                </div>
                <div class="upload-area" id="uploadArea">
                    <input type="file" id="fileInput" accept=".jpg,.jpeg,.png,.bmp,.tiff,.pdf,.webp" multiple onchange="handleFileSelect(event)">
                    <label for="fileInput" class="upload-label">
                        <i class="bi bi-cloud-upload"></i>
                        <span>Choose files or drag here</span>
                        <small>Supports: JPG, PNG, PDF, TIFF, BMP, WebP</small>
                    </label>
                </div>
                <div class="controls-buttons">
                    <button class="control-btn btn btn-primary" onclick="document.getElementById('fileInput').click()" title="Upload Files">
                        <i class="bi bi-upload"></i>
                    </button>
                    <button class="control-btn btn btn-success" onclick="downloadAllText()" title="Download All Text">
                        <i class="bi bi-download"></i>
                    </button>
                    <button class="control-btn btn btn-secondary" onclick="clearSession()" title="Clear Session">
                        <i class="bi bi-trash"></i>
                    </button>
                </div>
            </div>
        </div>
    </div>

    <!-- Settings Modal -->
    <div class="modal-overlay" id="settingsModal" onclick="closeModalOnOverlay(event)">
        <div class="modal-content" onclick="event.stopPropagation()">
            <button class="modal-close" onclick="closeSettings()">×</button>
            <div class="modal-layout">
                <div class="modal-sidebar">
                    <button class="modal-section-btn active" onclick="showSettingsSection('general')">
                        ⚙️ General
                    </button>
                    <button class="modal-section-btn" onclick="showSettingsSection('advanced')">
                        🔧 Advanced
                    </button>
                </div>
                <div class="modal-main">
                    <div class="settings-section active" id="generalSettings">
                        <h2 class="modal-title">General Settings</h2>
                        <div class="setting-group">
                            <label>API Key</label>
                            <input type="password" id="apiKeyInput" placeholder="Enter your API Key">
                        </div>
                    </div>
                    <div class="settings-section" id="advancedSettings">
                        <h2 class="modal-title">OCR Settings</h2>
                        <div class="setting-group">
                            <label>OCR Language</label>
                            <select id="languageSelect">
                                <option value="es">Spanish</option>
                                <option value="en">English</option>
                                <option value="fr">French</option>
                                <option value="de">German</option>
                                <option value="it">Italian</option>
                                <option value="pt">Portuguese</option>
                                <option value="zh">Chinese</option>
                                <option value="ja">Japanese</option>
                                <option value="ko">Korean</option>
                            </select>
                        </div>
                        <div class="setting-group">
                            <label>
                                <input type="checkbox" id="returnBoxesCheck" checked>
                                Include bounding boxes
                            </label>
                        </div>
                        <div class="setting-group">
                            <label>
                                <input type="checkbox" id="pdfTextExtractionCheck" checked>
                                Extract text from searchable PDFs
                            </label>
                        </div>
                        <div class="setting-group">
                            <label>
                                <input type="checkbox" id="forceOcrSearchableCheck">
                                Force OCR on searchable PDFs (for tables)
                            </label>
                            <small style="color: #6b7280; display: block; margin-top: 4px;">
                                Enable to get bounding boxes even when PDF has text. Slower but useful for table extraction.
                            </small>
                        </div>
                        <div class="setting-group">
                            <label>PDF DPI</label>
                            <select id="dpiSelect">
                                <option value="200">200 DPI (Fast)</option>
                                <option value="300" selected>300 DPI (Balanced)</option>
                                <option value="400">400 DPI (High Quality)</option>
                            </select>
                        </div>
                        <button class="save-settings-btn btn btn-primary" onclick="saveSettings()">
                            <i class="bi bi-check-circle"></i> Save Settings
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Confirmation Modal -->
    <div class="modal fade" id="confirmModal" tabindex="-1" aria-hidden="true">
        <div class="modal-dialog modal-dialog-centered">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="confirmModalTitle">Confirm Action</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                </div>
                <div class="modal-body" id="confirmModalBody">
                    Are you sure?
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                    <button type="button" class="btn btn-primary" id="confirmModalButton">Confirm</button>
                </div>
            </div>
        </div>
    </div>

    <!-- Toast Notification -->
    <div class="toast-notification" id="toastNotification">
        <i class="bi bi-check-circle"></i>
        <span id="toastMessage">Success!</span>
    </div>

    <script src="{base_path}/static/js/bootstrap.bundle.min.js"></script>
    <script>
        // API configuration injected from server
        window.API_ENDPOINT = '{api_endpoint}';
        window.BASE_PATH = '{base_path}';
    </script>
    <script src="{base_path}/static/js/forge.js"></script>
    <script>init();</script>
</body>
</html>
    """

    return HTMLResponse(content=html_content)
