// OCR Forge - Web interface for PaddleOCR API
const API_ENDPOINT = window.API_ENDPOINT || '/api/v1/ocr';
const BASE_PATH = window.BASE_PATH || '';

// Storage keys
const STORAGE_PREFIX = 'ocr_forge_';
const SESSIONS_KEY = STORAGE_PREFIX + 'sessions';
const CURRENT_SESSION_KEY = STORAGE_PREFIX + 'current_session';
const SETTINGS_KEY = STORAGE_PREFIX + 'settings';

// i18n translations
const translations = {
    en: {
        'ocr_forge': 'OCR Forge',
        'new_session': 'New Session',
        'search_sessions': 'Search sessions...',
        'ocr_user': 'OCR User',
        'upload_text': 'Upload images or PDFs to extract text with AI-powered OCR',
        'choose_files': 'Choose files or drag here',
        'supports': 'Supports: JPG, PNG, PDF, TIFF, BMP, WebP',
        'processing': 'Processing',
        'upload_files': 'Upload Files',
        'download_all': 'Download All Text',
        'clear_session': 'Clear Session',
        'general_settings': 'General Settings',
        'advanced_settings': 'Advanced Settings',
        'api_key': 'API Key',
        'ocr_language': 'OCR Language',
        'include_boxes': 'Include bounding boxes',
        'extract_pdf': 'Extract text from searchable PDFs',
        'force_ocr_searchable': 'Force OCR on searchable PDFs (for tables)',
        'pdf_dpi': 'PDF DPI',
        'save_settings': 'Save Settings',
        'ocr_text': 'OCR Text',
        'pdf_text': 'PDF Text',
        'download_text': 'Download Text',
        'download_boxes': 'Download with Boxes',
        'session_cleared': 'Session cleared',
        'settings_saved': 'Settings saved successfully!',
        'file_downloaded': 'Text file downloaded!',
        'pdf_downloaded': 'Annotated PDF downloaded!',
        'no_results': 'No results to download',
        'no_pdf': 'No annotated PDF available',
        'processed': 'Successfully processed',
        'confirm_clear': 'Clear all results from this session?'
    },
    es: {
        'ocr_forge': 'OCR Forge',
        'new_session': 'Nueva Sesión',
        'search_sessions': 'Buscar sesiones...',
        'ocr_user': 'Usuario OCR',
        'upload_text': 'Sube imágenes o PDFs para extraer texto con OCR potenciado por IA',
        'choose_files': 'Elige archivos o arrástralos aquí',
        'supports': 'Soporta: JPG, PNG, PDF, TIFF, BMP, WebP',
        'processing': 'Procesando',
        'upload_files': 'Subir Archivos',
        'download_all': 'Descargar Todo el Texto',
        'clear_session': 'Limpiar Sesión',
        'general_settings': 'Configuración General',
        'advanced_settings': 'Configuración Avanzada',
        'api_key': 'Clave API',
        'ocr_language': 'Idioma OCR',
        'include_boxes': 'Incluir cuadros delimitadores',
        'extract_pdf': 'Extraer texto de PDFs con búsqueda',
        'force_ocr_searchable': 'Forzar OCR en PDFs con texto (para tablas)',
        'pdf_dpi': 'DPI del PDF',
        'save_settings': 'Guardar Configuración',
        'ocr_text': 'Texto OCR',
        'pdf_text': 'Texto PDF',
        'download_text': 'Descargar Texto',
        'download_boxes': 'Descargar con Cuadros',
        'session_cleared': 'Sesión limpiada',
        'settings_saved': '¡Configuración guardada correctamente!',
        'file_downloaded': '¡Archivo de texto descargado!',
        'pdf_downloaded': '¡PDF anotado descargado!',
        'no_results': 'No hay resultados para descargar',
        'no_pdf': 'No hay PDF anotado disponible',
        'processed': 'Procesado correctamente',
        'confirm_clear': '¿Limpiar todos los resultados de esta sesión?'
    }
};

// Detect browser language
const browserLang = navigator.language.split('-')[0]; // e.g., 'en-US' -> 'en'
const currentLang = translations[browserLang] ? browserLang : 'en';

// Translation function
function t(key) {
    return translations[currentLang][key] || translations['en'][key] || key;
}

// Global state
let currentSession = null;
let sessions = [];
let settings = {
    apiKey: '',
    language: browserLang === 'es' ? 'es' : 'en',
    returnBoxes: true,
    pdfTextExtraction: true,
    forceOcrOnSearchablePdf: false,  // Skip OCR if PDF text available (faster)
    dpi: 300
};

// Apply i18n to all DOM elements
function applyI18nToDOM() {
    // Set HTML lang attribute
    document.getElementById('html-root').lang = currentLang;

    // Translate all elements with data-i18n attribute
    document.querySelectorAll('[data-i18n]').forEach(element => {
        const key = element.getAttribute('data-i18n');
        element.textContent = t(key);
    });

    // Translate placeholders
    document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
        const key = element.getAttribute('data-i18n-placeholder');
        element.placeholder = t(key);
    });

    // Translate titles
    document.querySelectorAll('[data-i18n-title]').forEach(element => {
        const key = element.getAttribute('data-i18n-title');
        element.title = t(key);
    });
}

// Initialize application
function init() {
    loadSettings();
    loadSessions();
    applyI18nToDOM();
    setupEventListeners();
    setupDragAndDrop();

    // Fix mobile viewport height (100vh doesn't account for address bar)
    function setVH() {
        const vh = window.innerHeight * 0.01;
        document.documentElement.style.setProperty('--vh', `${vh}px`);
    }
    setVH();
    window.addEventListener('resize', setVH);
    window.addEventListener('orientationchange', () => {
        setTimeout(setVH, 100);
    });

    // Ensure sidebar starts collapsed
    const sidebar = document.getElementById('sidebar');
    if (sidebar && !sidebar.classList.contains('collapsed')) {
        sidebar.classList.add('collapsed');
    }

    // Create new session if none exists
    if (!currentSession) {
        newSession();
    } else {
        loadCurrentSession();
    }

    updateSessionsList();
}

// Clean PDF text from Unicode artifacts and special characters
function cleanPDFText(text) {
    if (!text) return '';

    return text
        // Remove private use area Unicode characters (U+E000 to U+F8FF)
        .replace(/[\uE000-\uF8FF]/g, '')
        // Remove replacement characters
        .replace(/\uFFFD/g, '')
        // Replace common PDF artifacts
        .replace(/\(cid:\d+\)/g, '')
        // Clean up bullet point artifacts - replace with bullet
        .replace(/[\uF0B7]/g, '• ')
        // Remove multiple spaces
        .replace(/\s+/g, ' ')
        // Clean up multiple bullet points
        .replace(/•\s*•/g, '•')
        .trim();
}

// Draw bounding boxes on canvas
function drawBoundingBoxes(canvas, textLines) {
    if (!canvas || !textLines || textLines.length === 0) return;

    const ctx = canvas.getContext('2d');

    // Find canvas dimensions from bounding boxes
    let maxX = 0, maxY = 0;
    textLines.forEach(line => {
        if (line.box && line.box.length === 4) {
            line.box.forEach(point => {
                maxX = Math.max(maxX, point[0]);
                maxY = Math.max(maxY, point[1]);
            });
        }
    });

    // Set canvas size
    canvas.width = maxX + 20;
    canvas.height = maxY + 20;

    // Draw white background
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Draw bounding boxes
    ctx.strokeStyle = '#10b981';
    ctx.lineWidth = 2;
    ctx.font = '12px monospace';
    ctx.fillStyle = 'rgba(16, 185, 129, 0.1)';

    textLines.forEach((line, index) => {
        if (line.box && line.box.length === 4) {
            const box = line.box;

            // Draw filled polygon
            ctx.beginPath();
            ctx.moveTo(box[0][0], box[0][1]);
            ctx.lineTo(box[1][0], box[1][1]);
            ctx.lineTo(box[2][0], box[2][1]);
            ctx.lineTo(box[3][0], box[3][1]);
            ctx.closePath();
            ctx.fill();

            // Draw border
            ctx.stroke();

            // Draw text if available
            if (line.text) {
                ctx.fillStyle = '#059669';
                const textX = box[0][0];
                const textY = box[0][1] - 5;
                ctx.fillText(line.text.substring(0, 30), textX, textY);
            }
        }
    });
}

// Load settings from localStorage
function loadSettings() {
    const saved = localStorage.getItem(SETTINGS_KEY);
    if (saved) {
        try {
            const loaded = JSON.parse(saved);
            // Merge with defaults to handle new settings
            settings = {
                apiKey: loaded.apiKey || '',
                language: loaded.language || (browserLang === 'es' ? 'es' : 'en'),
                returnBoxes: loaded.returnBoxes !== undefined ? loaded.returnBoxes : true,
                pdfTextExtraction: loaded.pdfTextExtraction !== undefined ? loaded.pdfTextExtraction : true,
                forceOcrOnSearchablePdf: loaded.forceOcrOnSearchablePdf === true,
                dpi: loaded.dpi || 300
            };
        } catch (e) {
            console.error('Failed to parse settings:', e);
        }
    }
    applySettings();
}

// Apply settings to UI
function applySettings() {
    document.getElementById('apiKeyInput').value = settings.apiKey || '';
    document.getElementById('languageSelect').value = settings.language || 'es';
    document.getElementById('returnBoxesCheck').checked = settings.returnBoxes !== false;
    document.getElementById('pdfTextExtractionCheck').checked = settings.pdfTextExtraction !== false;
    document.getElementById('forceOcrSearchableCheck').checked = settings.forceOcrOnSearchablePdf === true;
    document.getElementById('dpiSelect').value = settings.dpi || 300;
}

// Save settings
function saveSettings() {
    settings.apiKey = document.getElementById('apiKeyInput').value;
    settings.language = document.getElementById('languageSelect').value;
    settings.returnBoxes = document.getElementById('returnBoxesCheck').checked;
    settings.pdfTextExtraction = document.getElementById('pdfTextExtractionCheck').checked;
    settings.forceOcrOnSearchablePdf = document.getElementById('forceOcrSearchableCheck').checked;
    settings.dpi = parseInt(document.getElementById('dpiSelect').value);

    localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
    showToast(t('settings_saved'));
    closeSettings();
}

// Load sessions from localStorage
function loadSessions() {
    const saved = localStorage.getItem(SESSIONS_KEY);
    if (saved) {
        try {
            sessions = JSON.parse(saved);
        } catch (e) {
            console.error('Failed to parse sessions:', e);
            sessions = [];
        }
    }
    
    const currentSessionId = localStorage.getItem(CURRENT_SESSION_KEY);
    if (currentSessionId) {
        currentSession = sessions.find(s => s.id === currentSessionId);
    }
}

// Save sessions to localStorage (excluding large base64 data)
function saveSessions() {
    // Create a copy of sessions without pdf_result_base64 to avoid quota errors
    const sessionsToSave = sessions.map(session => ({
        ...session,
        results: session.results.map(result => {
            const { pdf_result_base64, ...resultWithoutPdf } = result;
            return resultWithoutPdf;
        })
    }));

    try {
        localStorage.setItem(SESSIONS_KEY, JSON.stringify(sessionsToSave));
        if (currentSession) {
            localStorage.setItem(CURRENT_SESSION_KEY, currentSession.id);
        }
    } catch (e) {
        console.error('Failed to save sessions to localStorage:', e);
        // If quota exceeded, try to save without any results
        try {
            const minimalSessions = sessions.map(s => ({
                id: s.id,
                name: s.name,
                createdAt: s.createdAt,
                results: []
            }));
            localStorage.setItem(SESSIONS_KEY, JSON.stringify(minimalSessions));
        } catch (e2) {
            console.error('Failed to save even minimal sessions:', e2);
        }
    }
}

// Create new session
function newSession() {
    const session = {
        id: generateId(),
        name: `Session ${new Date().toLocaleString()}`,
        created: Date.now(),
        results: []
    };
    
    sessions.unshift(session);
    currentSession = session;
    saveSessions();
    updateSessionsList();
    clearOCRArea();
}

// Load current session
function loadCurrentSession() {
    if (!currentSession) return;
    
    clearOCRArea();
    
    // Display all results from current session
    currentSession.results.forEach(result => {
        displayOCRResult(result);
    });
}

// Switch to a different session
function switchSession(sessionId) {
    currentSession = sessions.find(s => s.id === sessionId);
    if (currentSession) {
        localStorage.setItem(CURRENT_SESSION_KEY, currentSession.id);
        loadCurrentSession();
        updateSessionsList();
    }
}

// Delete a session
function deleteSession(sessionId, event) {
    if (event) {
        event.stopPropagation();
    }
    
    const index = sessions.findIndex(s => s.id === sessionId);
    if (index !== -1) {
        sessions.splice(index, 1);
        saveSessions();
        
        // If deleted current session, create new one
        if (currentSession && currentSession.id === sessionId) {
            newSession();
        } else {
            updateSessionsList();
        }
    }
}

// Update sessions list in sidebar
function updateSessionsList() {
    const list = document.getElementById('sessionsList');
    if (!list) return;
    
    list.innerHTML = '';
    
    sessions.forEach(session => {
        const item = document.createElement('div');
        item.className = 'session-item' + (currentSession && session.id === currentSession.id ? ' active' : '');
        item.onclick = () => switchSession(session.id);
        
        const info = document.createElement('div');
        info.className = 'session-info';
        
        const name = document.createElement('div');
        name.className = 'session-name';
        name.textContent = session.name;
        
        const meta = document.createElement('div');
        meta.className = 'session-meta';
        meta.textContent = `${session.results.length} files`;
        
        info.appendChild(name);
        info.appendChild(meta);
        
        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'session-delete';
        deleteBtn.innerHTML = '<i class="bi bi-trash"></i>';
        deleteBtn.onclick = (e) => deleteSession(session.id, e);
        
        item.appendChild(info);
        item.appendChild(deleteBtn);
        list.appendChild(item);
    });
}

// Clear OCR display area
function clearOCRArea() {
    const area = document.getElementById('ocrArea');
    if (!area) return;
    
    area.innerHTML = `
        <div class="welcome-message">
            <h1><i class="bi bi-file-text"></i> OCR Forge</h1>
            <p>Upload images or PDFs to extract text with AI-powered OCR</p>
        </div>
    `;
}

// Show confirmation modal
function showConfirmModal(title, message, onConfirm) {
    const modal = document.getElementById('confirmModal');
    const titleEl = document.getElementById('confirmModalTitle');
    const bodyEl = document.getElementById('confirmModalBody');
    const confirmBtn = document.getElementById('confirmModalButton');

    titleEl.textContent = title;
    bodyEl.textContent = message;

    // Remove old event listeners
    const newConfirmBtn = confirmBtn.cloneNode(true);
    confirmBtn.parentNode.replaceChild(newConfirmBtn, confirmBtn);

    // Add new event listener
    newConfirmBtn.addEventListener('click', () => {
        onConfirm();
        const bsModal = bootstrap.Modal.getInstance(modal);
        if (bsModal) bsModal.hide();
    });

    // Show modal
    const bsModal = new bootstrap.Modal(modal);
    bsModal.show();
}

// Clear current session
function clearSession() {
    if (!currentSession) return;

    showConfirmModal(
        t('clear_session'),
        t('confirm_clear'),
        () => {
            currentSession.results = [];
            saveSessions();
            clearOCRArea();
            showToast(t('session_cleared'));
        }
    );
}

// Handle file selection
function handleFileSelect(event) {
    const files = event.target.files;
    if (files && files.length > 0) {
        processFiles(Array.from(files));
    }
    // Reset input to allow re-uploading same file
    event.target.value = '';
}

// Setup drag and drop
function setupDragAndDrop() {
    const uploadArea = document.getElementById('uploadArea');
    if (!uploadArea) return;
    
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
    });
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, () => {
            uploadArea.classList.add('drag-over');
        });
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, () => {
            uploadArea.classList.remove('drag-over');
        });
    });
    
    uploadArea.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files && files.length > 0) {
            processFiles(Array.from(files));
        }
    });
}

// Process multiple files
async function processFiles(files) {
    for (const file of files) {
        await processFile(file);
    }
}

// Process single file
async function processFile(file) {
    if (!currentSession) {
        newSession();
    }
    
    // Remove welcome message if present
    const welcome = document.querySelector('.welcome-message');
    if (welcome) {
        welcome.remove();
    }
    
    // Show processing status
    showProcessingStatus(`Processing ${file.name}...`);
    
    // Create form data
    const formData = new FormData();
    formData.append('file', file);
    formData.append('language', settings.language);
    formData.append('return_boxes', settings.returnBoxes);
    formData.append('enable_pdf_text_extraction', settings.pdfTextExtraction);
    formData.append('force_ocr_on_searchable', settings.forceOcrOnSearchablePdf);
    formData.append('dpi', settings.dpi);
    
    try {
        const response = await fetch(API_ENDPOINT, {
            method: 'POST',
            headers: {
                'X-API-Key': settings.apiKey
            },
            body: formData
        });
        
        if (!response.ok) {
            let errorMsg = 'OCR processing failed';
            try {
                const error = await response.json();
                if (error.detail) {
                    if (Array.isArray(error.detail)) {
                        // Validation errors from FastAPI
                        errorMsg = error.detail.map(e => `${e.loc.join('.')}: ${e.msg}`).join(', ');
                    } else if (typeof error.detail === 'string') {
                        errorMsg = error.detail;
                    } else {
                        errorMsg = JSON.stringify(error.detail);
                    }
                } else if (error.error) {
                    errorMsg = error.error;
                }
            } catch (e) {
                errorMsg = `HTTP ${response.status}: ${response.statusText}`;
            }
            throw new Error(errorMsg);
        }
        
        const result = await response.json();

        // Add to current session
        currentSession.results.push(result);
        saveSessions();
        updateSessionsList();

        // Display result
        displayOCRResult(result);

        showToast(`${t('processed')} ${file.name}`);
        
    } catch (error) {
        console.error('OCR error:', error);
        showToast(`Error: ${error.message}`, 'error');
    } finally {
        hideProcessingStatus();
    }
}

// Display OCR result
function displayOCRResult(result) {
    const area = document.getElementById('ocrArea');
    if (!area) return;
    
    const resultCard = document.createElement('div');
    resultCard.className = 'ocr-result-card';
    
    // Header
    const header = document.createElement('div');
    header.className = 'result-header';
    header.innerHTML = `
        <h3><i class="bi bi-file-earmark-text"></i> ${result.filename}</h3>
        <div class="result-meta">
            <span><i class="bi bi-files"></i> ${result.total_pages} page(s)</span>
            <span><i class="bi bi-clock"></i> ${result.processing_time.toFixed(2)}s</span>
            <span><i class="bi bi-translate"></i> ${result.language_detected || 'Auto'}</span>
        </div>
    `;
    
    // Tabs for different content types
    const tabs = document.createElement('div');
    tabs.className = 'result-tabs';
    
    const tabButtons = document.createElement('div');
    tabButtons.className = 'tab-buttons';
    
    const tabOCR = document.createElement('button');
    tabOCR.className = 'tab-btn active';
    tabOCR.textContent = t('ocr_text');
    tabOCR.onclick = () => switchTab(resultCard, 'ocr');

    const tabPDF = document.createElement('button');
    tabPDF.className = 'tab-btn';
    tabPDF.textContent = t('pdf_text');
    tabPDF.onclick = () => switchTab(resultCard, 'pdf');

    const tabDownload = document.createElement('button');
    tabDownload.className = 'tab-btn';
    tabDownload.innerHTML = `<i class="bi bi-download"></i> ${t('download_text')}`;
    tabDownload.onclick = () => downloadResult(result);

    const tabDownloadAnnotated = document.createElement('button');
    tabDownloadAnnotated.className = 'tab-btn';
    tabDownloadAnnotated.innerHTML = `<i class="bi bi-file-earmark-pdf"></i> ${t('download_boxes')}`;
    tabDownloadAnnotated.onclick = () => downloadAnnotatedPDF(result);

    tabButtons.appendChild(tabOCR);
    if (result.pdf_text_content && result.pdf_text_content.length > 0) {
        tabButtons.appendChild(tabPDF);
    }
    tabButtons.appendChild(tabDownload);
    // Only show annotated PDF download if bounding boxes data is available
    if (result.pdf_result_base64) {
        tabButtons.appendChild(tabDownloadAnnotated);
    }
    
    tabs.appendChild(tabButtons);
    
    // Content areas
    const content = document.createElement('div');
    content.className = 'result-content';
    
    // OCR content
    const ocrContent = document.createElement('div');
    ocrContent.className = 'tab-content active';
    ocrContent.setAttribute('data-tab', 'ocr');
    
    result.ocr_results.forEach(page => {
        const pageDiv = document.createElement('div');
        pageDiv.className = 'ocr-page';

        const pageHeader = document.createElement('div');
        pageHeader.className = 'page-header';
        pageHeader.innerHTML = `<strong>Page ${page.page}</strong> (${page.text_lines.length} lines)`;

        // Create preview container if bounding boxes exist
        if (page.text_lines && page.text_lines.length > 0 && page.text_lines[0].box) {
            const previewContainer = document.createElement('div');
            previewContainer.className = 'result-preview-container';

            // Canvas for bounding boxes
            const canvasBox = document.createElement('div');
            canvasBox.className = 'preview-image-box';
            const canvas = document.createElement('canvas');
            canvas.id = `canvas-page-${page.page}`;
            canvasBox.appendChild(canvas);

            // Text box
            const textBox = document.createElement('div');
            textBox.className = 'preview-image-box';
            const pageText = document.createElement('div');
            pageText.className = 'page-text';
            pageText.textContent = page.full_text;
            textBox.appendChild(pageText);

            previewContainer.appendChild(canvasBox);
            previewContainer.appendChild(textBox);

            pageDiv.appendChild(pageHeader);
            pageDiv.appendChild(previewContainer);

            // Draw bounding boxes after DOM is updated
            setTimeout(() => drawBoundingBoxes(canvas, page.text_lines), 100);
        } else {
            const pageText = document.createElement('div');
            pageText.className = 'page-text';
            pageText.textContent = page.full_text;

            pageDiv.appendChild(pageHeader);
            pageDiv.appendChild(pageText);
        }

        ocrContent.appendChild(pageDiv);
    });
    
    content.appendChild(ocrContent);
    
    // PDF text content (if available)
    if (result.pdf_text_content && result.pdf_text_content.length > 0) {
        const pdfContent = document.createElement('div');
        pdfContent.className = 'tab-content';
        pdfContent.setAttribute('data-tab', 'pdf');
        
        result.pdf_text_content.forEach(page => {
            const pageDiv = document.createElement('div');
            pageDiv.className = 'pdf-page';

            const pageHeader = document.createElement('div');
            pageHeader.className = 'page-header';
            pageHeader.innerHTML = `<strong>Page ${page.page}</strong> (Direct Text)`;

            const pageText = document.createElement('div');
            pageText.className = 'page-text';
            pageText.textContent = cleanPDFText(page.text);

            pageDiv.appendChild(pageHeader);
            pageDiv.appendChild(pageText);
            pdfContent.appendChild(pageDiv);
        });
        
        content.appendChild(pdfContent);
    }
    
    resultCard.appendChild(header);
    resultCard.appendChild(tabs);
    resultCard.appendChild(content);
    
    area.appendChild(resultCard);
    
    // Scroll to new result
    resultCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Switch tabs in result card
function switchTab(card, tabName) {
    const buttons = card.querySelectorAll('.tab-btn');
    const contents = card.querySelectorAll('.tab-content');
    
    buttons.forEach(btn => btn.classList.remove('active'));
    contents.forEach(content => content.classList.remove('active'));
    
    const activeBtn = Array.from(buttons).find(btn => 
        btn.textContent.toLowerCase().includes(tabName)
    );
    const activeContent = card.querySelector(`[data-tab="${tabName}"]`);
    
    if (activeBtn) activeBtn.classList.add('active');
    if (activeContent) activeContent.classList.add('active');
}

// Download annotated PDF with bounding boxes
function downloadAnnotatedPDF(result) {
    if (!result.pdf_result_base64) {
        showToast(t('no_pdf'), 'error');
        return;
    }

    try {
        // Convert base64 to blob
        const base64Data = result.pdf_result_base64;
        const byteCharacters = atob(base64Data);
        const byteNumbers = new Array(byteCharacters.length);
        for (let i = 0; i < byteCharacters.length; i++) {
            byteNumbers[i] = byteCharacters.charCodeAt(i);
        }
        const byteArray = new Uint8Array(byteNumbers);
        const blob = new Blob([byteArray], { type: 'application/pdf' });

        // Create download link
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${result.filename}_annotated.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        showToast(t('pdf_downloaded'));
    } catch (error) {
        console.error('Download error:', error);
        showToast(t('no_pdf'), 'error');
    }
}

// Download result as text file
function downloadResult(result) {
    let text = `OCR Results - ${result.filename}\n`;
    text += `Processed: ${new Date().toLocaleString()}\n`;
    text += `Pages: ${result.total_pages}\n`;
    text += `Processing time: ${result.processing_time.toFixed(2)}s\n`;
    text += '='.repeat(80) + '\n\n';

    // Check if OCR results exist and have content
    if (result.ocr_results && result.ocr_results.length > 0) {
        result.ocr_results.forEach(page => {
            text += `--- Page ${page.page} ---\n`;
            text += (page.full_text || '') + '\n\n';
        });
    }

    // Also include PDF text if available
    if (result.pdf_text_content && result.pdf_text_content.length > 0) {
        text += '\n--- Direct PDF Text Extraction ---\n\n';
        result.pdf_text_content.forEach(page => {
            text += `--- Page ${page.page} (Direct Text) ---\n`;
            text += cleanPDFText(page.text || '') + '\n\n';
        });
    }

    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${result.filename}_ocr.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    showToast('Text file downloaded!');
}

// Download all text from current session
function downloadAllText() {
    if (!currentSession || currentSession.results.length === 0) {
        showToast('No results to download', 'error');
        return;
    }

    let text = `OCR Forge Session - ${currentSession.name}\n`;
    text += `Generated: ${new Date().toLocaleString()}\n`;
    text += `Total files: ${currentSession.results.length}\n`;
    text += '='.repeat(80) + '\n\n';

    currentSession.results.forEach((result, index) => {
        text += `\n${'='.repeat(80)}\n`;
        text += `File ${index + 1}: ${result.filename}\n`;
        text += `${'='.repeat(80)}\n\n`;

        // Check if OCR results exist and have content
        if (result.ocr_results && result.ocr_results.length > 0) {
            result.ocr_results.forEach(page => {
                text += `--- Page ${page.page} ---\n`;
                text += (page.full_text || '') + '\n\n';
            });
        }

        // Also include PDF text if available
        if (result.pdf_text_content && result.pdf_text_content.length > 0) {
            text += '\n--- Direct PDF Text Extraction ---\n\n';
            result.pdf_text_content.forEach(page => {
                text += `--- Page ${page.page} (Direct Text) ---\n`;
                text += cleanPDFText(page.text || '') + '\n\n';
            });
        }
    });
    
    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ocr_session_${Date.now()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    showToast('Session text downloaded!');
}

// Show processing status
function showProcessingStatus(message) {
    const status = document.getElementById('processingStatus');
    const info = document.getElementById('processingInfo');
    if (status && info) {
        info.textContent = message;
        status.classList.add('active');
    }
}

// Hide processing status
function hideProcessingStatus() {
    const status = document.getElementById('processingStatus');
    if (status) {
        status.classList.remove('active');
    }
}

// Show toast notification
function showToast(message, type = 'success') {
    const toast = document.getElementById('toastNotification');
    const messageEl = document.getElementById('toastMessage');
    const icon = toast?.querySelector('i');

    if (!toast || !messageEl) return;

    messageEl.textContent = message;

    // Update icon based on type
    if (icon) {
        if (type === 'error') {
            icon.className = 'bi bi-exclamation-circle';
            toast.style.background = 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)';
        } else if (type === 'info') {
            icon.className = 'bi bi-info-circle';
            toast.style.background = 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)';
        } else {
            icon.className = 'bi bi-check-circle';
            toast.style.background = 'linear-gradient(135deg, #10b981 0%, #059669 100%)';
        }
    }

    toast.classList.add('show');

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Sidebar toggle
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('mobileOverlay');
    const appContainer = document.getElementById('appContainer');
    const sidebarIcon = document.getElementById('sidebarIcon');
    const topbarIcon = document.getElementById('topbarIcon');
    const isCollapsed = sidebar.classList.toggle('collapsed');

    // Update icons
    if (isCollapsed) {
        // Sidebar collapsed: show right arrow (to open)
        if (sidebarIcon) sidebarIcon.className = 'bi bi-chevron-right';
        if (topbarIcon) topbarIcon.className = 'bi bi-chevron-right';
    } else {
        // Sidebar open: show left arrow (to close)
        if (sidebarIcon) sidebarIcon.className = 'bi bi-chevron-left';
        if (topbarIcon) topbarIcon.className = 'bi bi-chevron-left';
    }

    // Desktop: toggle app-container class to push content
    if (window.innerWidth > 1024) {
        if (!isCollapsed) {
            appContainer.classList.add('sidebar-open');
        } else {
            appContainer.classList.remove('sidebar-open');
        }
    }
    // Mobile: show/hide overlay
    else {
        if (!isCollapsed) {
            overlay.classList.add('active');
        } else {
            overlay.classList.remove('active');
        }
    }
}

// Close sidebar (for mobile overlay)
function closeSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('mobileOverlay');
    const appContainer = document.getElementById('appContainer');
    const sidebarIcon = document.getElementById('sidebarIcon');
    const topbarIcon = document.getElementById('topbarIcon');

    sidebar.classList.add('collapsed');
    overlay.classList.remove('active');
    appContainer.classList.remove('sidebar-open');

    // Update icons to show right arrow (sidebar closed)
    if (sidebarIcon) sidebarIcon.className = 'bi bi-chevron-right';
    if (topbarIcon) topbarIcon.className = 'bi bi-chevron-right';
}

// Filter sessions
function filterSessions() {
    const search = document.getElementById('searchInput');
    const items = document.querySelectorAll('.session-item');
    
    if (!search) return;
    
    const query = search.value.toLowerCase();
    
    items.forEach(item => {
        const name = item.querySelector('.session-name').textContent.toLowerCase();
        item.style.display = name.includes(query) ? '' : 'none';
    });
}

// Settings modal
function openSettings() {
    const modal = document.getElementById('settingsModal');
    if (modal) {
        applySettings();
        modal.classList.add('active');
    }
}

function closeSettings() {
    const modal = document.getElementById('settingsModal');
    if (modal) {
        modal.classList.remove('active');
    }
}

function closeModalOnOverlay(event) {
    if (event.target.id === 'settingsModal') {
        closeSettings();
    }
}

function showSettingsSection(section) {
    const buttons = document.querySelectorAll('.modal-section-btn');
    const sections = document.querySelectorAll('.settings-section');
    
    buttons.forEach(btn => btn.classList.remove('active'));
    sections.forEach(sec => sec.classList.remove('active'));
    
    const activeBtn = Array.from(buttons).find(btn => 
        btn.textContent.toLowerCase().includes(section)
    );
    const activeSection = document.getElementById(`${section}Settings`);
    
    if (activeBtn) activeBtn.classList.add('active');
    if (activeSection) activeSection.classList.add('active');
}

// Setup event listeners
function setupEventListeners() {
    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        // Ctrl/Cmd + N - New session
        if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
            e.preventDefault();
            newSession();
        }
        
        // Ctrl/Cmd + O - Open file
        if ((e.ctrlKey || e.metaKey) && e.key === 'o') {
            e.preventDefault();
            document.getElementById('fileInput').click();
        }
        
        // Escape - Close modals
        if (e.key === 'Escape') {
            closeSettings();
        }
    });
}

// Generate unique ID
function generateId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}
