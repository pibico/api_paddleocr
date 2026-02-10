# API PaddleOCR - Quick Setup Guide

## Installation Steps

### 1. Activate Virtual Environment

```bash
source /home/pi/api_paddleocr_env/bin/activate
```

### 2. Install System Dependencies

```bash
sudo apt-get update
sudo apt-get install -y poppler-utils tesseract-ocr
```

### 3. Install Python Dependencies

```bash
cd /home/pi/.services/api_paddleocr
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure API Keys

Edit `/home/pi/.services/api_paddleocr/.config/.config.ini` and set your API keys:

```ini
[paddleocr]
api_keys = your-key-here,mi-paddleocr
```

### 5. Test the Service

```bash
cd /home/pi/.services/api_paddleocr
/home/pi/api_paddleocr_env/bin/uvicorn app.main:app --host 0.0.0.0 --port 6951
```

Visit: http://localhost:6951/api/v1/docs

### 6. Deploy with Supervisor

```bash
# Copy supervisor config
sudo cp /home/pi/.services/api_paddleocr/supervisor.conf /etc/supervisor/conf.d/api_paddleocr.conf

# Reload and start
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start api_paddleocr

# Check status
sudo supervisorctl status api_paddleocr
```

## Quick Test

### Health Check

```bash
curl http://localhost:6951/api/v1/health
```

### OCR Processing

```bash
curl -X POST "http://localhost:6951/api/v1/ocr" \
  -H "X-API-Key: mi-paddleocr" \
  -F "file=@test.jpg"
```

### Web Interface

Open in browser: http://localhost:6951/api/v1/forge

## Service Information

- **Service Name**: api_paddleocr
- **Port**: 6951
- **Virtual Environment**: /home/pi/api_paddleocr_env
- **Location**: /home/pi/.services/api_paddleocr
- **Host Binding**: 0.0.0.0 (external access enabled)
- **Web Interface**: /api/v1/forge ("Forge" UI)

## Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Service information |
| `/api/v1/health` | GET | Health check |
| `/api/v1/ocr` | POST | OCR processing |
| `/api/v1/forge` | GET | Web interface |
| `/api/v1/docs` | GET | API documentation |

## Troubleshooting

### GPU Not Working
```bash
python -c "import torch; print(torch.cuda.is_available())"
nvidia-smi
```

### Import Errors
```bash
source /home/pi/api_paddleocr_env/bin/activate
pip install -r requirements.txt
```

### Port Conflict
```bash
sudo lsof -i :6951
# Change port in .config/.config.ini and supervisor.conf
```

## Logs

```bash
# Application logs
tail -f /home/pi/.services/api_paddleocr/logs/paddleocr_api.log

# Supervisor logs
sudo tail -f /var/log/api_paddleocr.out.log
sudo tail -f /var/log/api_paddleocr.err.log
```
