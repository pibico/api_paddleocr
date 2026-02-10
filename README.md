# PaddleOCR API Service

A production-ready FastAPI microservice for GPU-accelerated OCR (Optical Character Recognition) processing using PaddleOCR.

## Features

- **GPU-Accelerated OCR**: Leverages CUDA for fast text extraction
- **Multi-Format Support**: Processes images (JPG, PNG, TIFF, BMP, WebP) and PDFs
- **Intelligent PDF Handling**: Automatically extracts text from searchable PDFs before OCR
- **Web Interface ("Forge")**: User-friendly web UI for direct OCR processing
- **API Key Authentication**: Secure endpoint access
- **Bounding Box Detection**: Optional text location coordinates
- **Multi-Page Support**: Handles multi-page PDF documents
- **Session Management**: Track and organize OCR results
- **Async Processing**: Non-blocking I/O for better performance
- **Comprehensive Logging**: Structured logging with rotation
- **Result Export**: Download OCR results as text files or annotated PDFs

## Architecture

### Directory Structure

```
api_paddleocr/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── api.py          # API router aggregation
│   │       ├── dependencies/
│   │       │   ├── __init__.py
│   │       │   └── auth.py     # API key authentication
│   │       └── endpoints/
│   │           ├── __init__.py
│   │           ├── health.py   # Health check endpoint
│   │           ├── ocr.py      # OCR processing endpoint
│   │           └── forge.py    # Web interface endpoint
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py           # Pydantic settings
│   │   └── config_loader.py    # INI config loader
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── logging.py          # Request/response logging
│   │   └── error_handler.py    # Exception handlers
│   ├── models/
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── ocr.py              # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   └── ocr_service.py      # PaddleOCR integration
│   └── utils/
│       └── __init__.py
├── static/
│   ├── css/
│   │   ├── bootstrap.min.css
│   │   ├── bootstrap-icons.min.css
│   │   ├── forge.css           # Forge UI styles
│   │   └── fonts/
│   └── js/
│       ├── bootstrap.bundle.min.js
│       └── forge.js            # Forge UI logic
├── logs/                       # Application logs
├── ocr_uploads/                # Temporary upload storage
├── ocr_temp/                   # Temporary processing files
├── ocr_results/                # Generated result PDFs
├── .config/
│   └── .config.ini             # Configuration file
├── .env.example                # Environment variables template
├── requirements.txt            # Python dependencies
├── supervisor.conf             # Supervisor configuration
└── README.md                   # This file
```

## Installation

### Prerequisites

- Python 3.8 to 3.12 (officially supported by PaddleOCR)
- CUDA-capable GPU (optional but recommended)
- System packages:
  ```bash
  sudo apt-get install poppler-utils tesseract-ocr
  ```

### Step 1: Create Virtual Environment

The virtual environment is located at `/home/pi/api_paddleocr_env`:

```bash
# Virtual environment already created at /home/pi/api_paddleocr_env
source /home/pi/api_paddleocr_env/bin/activate
```

### Step 2: Install PaddlePaddle (GPU version)

**Important**: Install PaddlePaddle before installing other dependencies.

Official installation from PaddleOCR repository (https://github.com/PaddlePaddle/PaddleOCR):

```bash
# For GPU (CUDA) support:
python -m pip install paddlepaddle-gpu -i https://pypi.tuna.tsinghua.edu.cn/simple

# OR for CPU only:
# python -m pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
```

For specific CUDA versions, refer to: https://www.paddlepaddle.org.cn/install/quick

### Step 3: Install Dependencies

```bash
cd /home/pi/.services/api_paddleocr
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- `paddleocr[all]` - Full PaddleOCR with document parsing, IE, and translation features
- FastAPI and web dependencies
- Image processing libraries (Pillow, OpenCV, pdf2image, PyMuPDF)

### Step 3: Configure API Keys

Edit the configuration file at `.config/.config.ini`:

```ini
[paddleocr]
api_keys = your-secret-api-key-here,mi-paddleocr

# OCR settings
language = es
device = cuda
use_gpu = true
use_angle_cls = true
ocr_dpi = 300
```

### Step 4: Verify Installation

```bash
# Test PaddleOCR installation
python -c "from paddleocr import PaddleOCR; print('PaddleOCR installed successfully')"

# Check GPU availability
python -c "import paddle; print(f'GPU Available: {paddle.device.is_compiled_with_cuda()}')"
```

### Step 5: Run the Service

#### Development Mode

```bash
cd /home/pi/.services/api_paddleocr
/home/pi/api_paddleocr_env/bin/uvicorn app.main:app --host 0.0.0.0 --port 6951 --reload
```

#### Production Mode with Supervisor

The service runs behind nginx reverse proxy at `api.pibico.es/aiocr`

```bash
# Copy supervisor config (includes ROOT_PATH=/aiocr)
sudo cp supervisor.conf /etc/supervisor/conf.d/api_paddleocr.conf

# Reload supervisor
sudo supervisorctl reread
sudo supervisorctl update

# Start service
sudo supervisorctl start api_paddleocr

# Check status
sudo supervisorctl status api_paddleocr
```

The supervisor configuration sets `ROOT_PATH=/aiocr` for proxy compatibility.

## API Endpoints

### Health Check

**Local:**
```bash
curl http://localhost:6951/api/v1/health
```

**Production (via proxy):**
```bash
curl https://api.pibico.es/aiocr/api/v1/health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "gpu_available": true,
  "ocr_ready": true,
  "language": "es"
}
```

### OCR Processing

**Local:**
```bash
curl -X POST "http://localhost:6951/api/v1/ocr" \
  -H "X-API-Key: mi-paddleocr" \
  -F "file=@document.pdf" \
  -F "language=es" \
  -F "return_boxes=true" \
  -F "enable_pdf_text_extraction=true" \
  -F "dpi=300"
```

**Production (via proxy):**
```bash
curl -X POST "https://api.pibico.es/aiocr/api/v1/ocr" \
  -H "X-API-Key: mi-paddleocr" \
  -F "file=@document.pdf" \
  -F "language=es" \
  -F "return_boxes=true" \
  -F "enable_pdf_text_extraction=true" \
  -F "dpi=300"
```

Response:
```json
{
  "success": true,
  "filename": "document.pdf",
  "file_type": "pdf",
  "total_pages": 3,
  "ocr_results": [
    {
      "page": 1,
      "text_lines": [
        {
          "text": "Sample text from OCR",
          "confidence": 0.98,
          "box": {
            "coordinates": [[10, 20], [100, 20], [100, 40], [10, 40]]
          }
        }
      ],
      "full_text": "Sample text from OCR"
    }
  ],
  "pdf_text_content": [...],
  "pdf_result_base64": "...",
  "processing_time": 2.45,
  "language_detected": "es"
}
```

### Web Interface (Forge)

**Local:**
```
http://localhost:6951/api/v1/forge
```

**Production (via proxy):**
```
https://api.pibico.es/aiocr/api/v1/forge
```

Features:
- Drag-and-drop file upload
- Multi-file batch processing
- Session management
- Text export and download
- Real-time processing status
- Configurable OCR settings

## Configuration

### Port Assignment

- **Service**: api_paddleocr
- **Port**: 6951
- **Virtual Environment**: /home/pi/api_paddleocr_env
- **Host Binding**: 0.0.0.0 (allows external access)

### API Authentication

API keys are configured in `.config/.config.ini`:

```ini
[paddleocr]
api_keys = key1,key2,key3
```

Include the API key in requests:
- Header: `X-API-Key: your-api-key`
- Query parameter: `?api_key=your-api-key`

### OCR Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `language` | OCR language code | es |
| `device` | Processing device (cuda/cpu) | cuda |
| `use_gpu` | Enable GPU acceleration | true |
| `use_angle_cls` | Text orientation detection | true |
| `ocr_dpi` | PDF conversion DPI | 300 |
| `enable_pdf_text_extraction` | Extract searchable PDF text | true |

## Usage Examples

### Python Client

```python
import requests

url = "http://localhost:6951/api/v1/ocr"
headers = {"X-API-Key": "mi-paddleocr"}

with open("document.pdf", "rb") as f:
    files = {"file": f}
    data = {
        "language": "es",
        "return_boxes": True,
        "dpi": 300
    }
    response = requests.post(url, headers=headers, files=files, data=data)

result = response.json()
print(f"Extracted text: {result['ocr_results'][0]['full_text']}")
```

### JavaScript (Web)

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('language', 'es');
formData.append('return_boxes', true);

fetch('/api/v1/ocr', {
    method: 'POST',
    headers: {
        'X-API-Key': 'mi-paddleocr'
    },
    body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

## Monitoring and Logs

### Application Logs

```bash
# View logs
tail -f /home/pi/.services/api_paddleocr/logs/paddleocr_api.log

# Supervisor logs
sudo tail -f /var/log/api_paddleocr.out.log
sudo tail -f /var/log/api_paddleocr.err.log
```

### Service Management

```bash
# Start service
sudo supervisorctl start api_paddleocr

# Stop service
sudo supervisorctl stop api_paddleocr

# Restart service
sudo supervisorctl restart api_paddleocr

# View status
sudo supervisorctl status api_paddleocr
```

## Performance Optimization

### GPU Memory Management

The service automatically manages GPU memory:
- Cleans up after each request
- Handles CUDA out-of-memory gracefully
- Supports concurrent requests with worker management

### File Processing Tips

- **Images**: Use 300 DPI for best quality/speed balance
- **PDFs**: Enable text extraction first for searchable PDFs
- **Batch Processing**: Process multiple files sequentially to avoid GPU overload
- **Large Files**: Consider splitting large PDFs into smaller chunks

## Troubleshooting

### Common Issues

1. **GPU Not Available**
   ```bash
   # Check CUDA installation
   nvidia-smi
   
   # Verify PyTorch CUDA
   python -c "import torch; print(torch.cuda.is_available())"
   ```

2. **Import Errors**
   ```bash
   # Ensure virtual environment is activated
   source /home/pi/api_paddleocr_env/bin/activate
   
   # Reinstall dependencies
   pip install -r requirements.txt
   ```

3. **Port Already in Use**
   ```bash
   # Check port usage
   sudo lsof -i :6951
   
   # Change port in .config/.config.ini and supervisor.conf
   ```

4. **Permission Issues**
   ```bash
   # Fix directory permissions
   chmod -R 755 /home/pi/.services/api_paddleocr
   chown -R pi:pi /home/pi/.services/api_paddleocr
   ```

## Security Considerations

- **API Keys**: Change default API keys in production
- **HTTPS**: Use reverse proxy (nginx) with SSL in production
- **File Validation**: Service validates file types and sizes
- **Rate Limiting**: Implement rate limiting for production
- **CORS**: Configure CORS origins appropriately

## Integration with Other Services

### Reverse Proxy (nginx)

The service is configured to run behind a reverse proxy at `api.pibico.es/aiocr`

```nginx
location /aiocr {
    proxy_pass http://localhost:6951;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;

    # Handle large file uploads
    client_max_body_size 50M;

    # WebSocket support (if needed)
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}
```

**Access URLs**:
- API: `https://api.pibico.es/aiocr/api/v1/ocr`
- Forge UI: `https://api.pibico.es/aiocr/api/v1/forge`
- Docs: `https://api.pibico.es/aiocr/api/v1/docs`

## API Documentation

Interactive API documentation available at:
- **Swagger UI**: http://localhost:6951/api/v1/docs
- **ReDoc**: http://localhost:6951/api/v1/redoc

## Support and Contribution

For issues, questions, or contributions, please refer to the project repository or contact the development team.

## License

Copyright (c) 2024 PibiCo. All rights reserved.

---

**Version**: 1.0.0  
**Last Updated**: 2025-10-06  
**Service Port**: 6951  
**Virtual Environment**: /home/pi/api_paddleocr_env
