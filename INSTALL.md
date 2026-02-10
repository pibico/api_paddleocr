# PaddleOCR API Installation Guide

Official installation following https://github.com/PaddlePaddle/PaddleOCR

## Quick Setup

```bash
# 1. Activate virtual environment
source /home/pi/api_paddleocr_env/bin/activate

# 2. Install PaddlePaddle GPU version (REQUIRED FIRST)
python -m pip install paddlepaddle-gpu -i https://pypi.tuna.tsinghua.edu.cn/simple

# 3. Install all dependencies
cd /home/pi/.services/api_paddleocr
pip install --upgrade pip
pip install -r requirements.txt

# 4. Verify installation
python -c "from paddleocr import PaddleOCR; print('✓ PaddleOCR installed')"
python -c "import paddle; print(f'✓ GPU Available: {paddle.device.is_compiled_with_cuda()}')"

# 5. Configure API keys (edit .config/.config.ini)

# 6. Run the service
uvicorn app.main:app --host 0.0.0.0 --port 6951
```

## Detailed Installation

### 1. Python Requirements

PaddleOCR officially supports **Python 3.8 to 3.12**

### 2. PaddlePaddle Installation

**IMPORTANT**: Install PaddlePaddle BEFORE installing other dependencies.

#### GPU Version (Recommended)
```bash
python -m pip install paddlepaddle-gpu -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### CPU Only Version
```bash
python -m pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### Specific CUDA Version
For specific CUDA versions (10.2, 11.2, 11.6, etc.), visit:
- https://www.paddlepaddle.org.cn/install/quick
- Select your platform, CUDA version, and Python version

### 3. PaddleOCR Installation

The `requirements.txt` installs PaddleOCR with all features:

```bash
pip install "paddleocr[all]"
```

This includes:
- **Basic OCR**: Text detection and recognition
- **doc-parser**: Document parsing models
- **ie**: Information extraction models
- **trans**: Document translation models

### 4. System Dependencies

```bash
sudo apt-get update
sudo apt-get install -y poppler-utils tesseract-ocr
```

### 5. Verify Installation

```bash
# Test PaddleOCR
python << EOF
from paddleocr import PaddleOCR
import paddle

print("=" * 50)
print("PaddleOCR Installation Verification")
print("=" * 50)

# Check PaddlePaddle
print(f"PaddlePaddle Version: {paddle.__version__}")
print(f"CUDA Compiled: {paddle.device.is_compiled_with_cuda()}")

if paddle.device.is_compiled_with_cuda():
    print(f"CUDA Device Count: {paddle.device.cuda.device_count()}")
    if paddle.device.cuda.device_count() > 0:
        print(f"GPU Name: {paddle.device.cuda.get_device_name(0)}")

# Initialize PaddleOCR
try:
    ocr = PaddleOCR(use_angle_cls=True, lang='es', use_gpu=True)
    print("✓ PaddleOCR initialized successfully")
except Exception as e:
    print(f"✗ PaddleOCR initialization failed: {e}")

print("=" * 50)
EOF
```

## Troubleshooting

### GPU Not Available

```bash
# Check NVIDIA driver
nvidia-smi

# Check CUDA installation
nvcc --version

# Verify PaddlePaddle CUDA
python -c "import paddle; print(paddle.device.is_compiled_with_cuda())"
```

### Import Errors

```bash
# Ensure virtual environment is active
which python
# Should output: /home/pi/api_paddleocr_env/bin/python

# Reinstall dependencies
pip uninstall paddleocr paddlepaddle-gpu -y
python -m pip install paddlepaddle-gpu -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install "paddleocr[all]"
```

### Model Download Issues

PaddleOCR downloads models on first use. If you have network issues:

```bash
# Models are cached in ~/.paddleocr/
ls -la ~/.paddleocr/

# For offline installation, manually download models from:
# https://github.com/PaddlePaddle/PaddleOCR/blob/main/doc/doc_en/models_list_en.md
```

## Configuration

Edit `.config/.config.ini`:

```ini
[paddleocr]
api_keys = your-secret-key,mi-paddleocr

# OCR Settings
language = es          # Language: es, en, fr, de, ch (Chinese), etc.
device = cuda          # cuda or cpu
use_gpu = true         # Enable GPU acceleration
use_angle_cls = true   # Enable text orientation detection
ocr_dpi = 300          # DPI for PDF conversion

# Server Settings
host = 0.0.0.0
port = 6951
```

## Running the Service

### Development
```bash
cd /home/pi/.services/api_paddleocr
/home/pi/api_paddleocr_env/bin/uvicorn app.main:app --host 0.0.0.0 --port 6951 --reload
```

### Production (Supervisor)
```bash
sudo cp supervisor.conf /etc/supervisor/conf.d/api_paddleocr.conf
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start api_paddleocr
```

## Testing

```bash
# Health check
curl http://localhost:6951/api/v1/health

# OCR test
curl -X POST http://localhost:6951/api/v1/ocr \
  -H "X-API-Key: mi-paddleocr" \
  -F "file=@test.pdf"

# Web interface
# Visit: http://localhost:6951/api/v1/forge
```

## Resources

- **PaddleOCR GitHub**: https://github.com/PaddlePaddle/PaddleOCR
- **PaddlePaddle Docs**: https://www.paddlepaddle.org.cn
- **Model Zoo**: https://github.com/PaddlePaddle/PaddleOCR/blob/main/doc/doc_en/models_list_en.md
- **Language Support**: 80+ languages supported

## Supported Languages

- Chinese (`ch`)
- English (`en`)
- Spanish (`es`)
- French (`fr`)
- German (`de`)
- Korean (`korean`)
- Japanese (`japan`)
- And 70+ more...

Full list: https://github.com/PaddlePaddle/PaddleOCR/blob/main/doc/doc_en/multi_languages_en.md
