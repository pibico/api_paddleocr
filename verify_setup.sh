#!/bin/bash
# Verification script for api_paddleocr setup

echo "========================================="
echo "API PaddleOCR - Setup Verification"
echo "========================================="
echo ""

# Check virtual environment
echo "1. Checking virtual environment..."
if [ -d "/home/pi/api_paddleocr_env" ]; then
    echo "   ✓ Virtual environment exists at /home/pi/api_paddleocr_env"
else
    echo "   ✗ Virtual environment NOT found"
fi
echo ""

# Check directory structure
echo "2. Checking directory structure..."
REQUIRED_DIRS=(
    "app"
    "app/api/v1/endpoints"
    "app/api/v1/dependencies"
    "app/core"
    "app/middleware"
    "app/services"
    "app/schemas"
    "static/css"
    "static/js"
    ".config"
    "logs"
    "ocr_uploads"
    "ocr_temp"
    "ocr_results"
)

for dir in "${REQUIRED_DIRS[@]}"; do
    if [ -d "/home/pi/.services/api_paddleocr/$dir" ]; then
        echo "   ✓ $dir"
    else
        echo "   ✗ $dir MISSING"
    fi
done
echo ""

# Check key files
echo "3. Checking key Python files..."
KEY_FILES=(
    "app/main.py"
    "app/core/config.py"
    "app/services/ocr_service.py"
    "app/api/v1/endpoints/ocr.py"
    "app/api/v1/endpoints/forge.py"
    "app/api/v1/endpoints/health.py"
)

for file in "${KEY_FILES[@]}"; do
    if [ -f "/home/pi/.services/api_paddleocr/$file" ]; then
        echo "   ✓ $file"
    else
        echo "   ✗ $file MISSING"
    fi
done
echo ""

# Check configuration files
echo "4. Checking configuration files..."
CONFIG_FILES=(
    "requirements.txt"
    "supervisor.conf"
    ".config/.config.ini"
    ".env"
    "README.md"
)

for file in "${CONFIG_FILES[@]}"; do
    if [ -f "/home/pi/.services/api_paddleocr/$file" ]; then
        echo "   ✓ $file"
    else
        echo "   ✗ $file MISSING"
    fi
done
echo ""

# Check static files
echo "5. Checking static files..."
if [ -f "/home/pi/.services/api_paddleocr/static/js/forge.js" ]; then
    echo "   ✓ forge.js"
else
    echo "   ✗ forge.js MISSING"
fi

if [ -f "/home/pi/.services/api_paddleocr/static/css/forge.css" ]; then
    echo "   ✓ forge.css"
else
    echo "   ✗ forge.css MISSING"
fi
echo ""

# Check system dependencies
echo "6. Checking system dependencies..."
if command -v pdftoppm &> /dev/null; then
    echo "   ✓ poppler-utils (pdftoppm) installed"
else
    echo "   ✗ poppler-utils NOT installed (run: sudo apt-get install poppler-utils)"
fi
echo ""

# Summary
echo "========================================="
echo "Verification Complete"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Activate venv: source /home/pi/api_paddleocr_env/bin/activate"
echo "2. Install deps: pip install -r /home/pi/.services/api_paddleocr/requirements.txt"
echo "3. Configure keys: Edit /home/pi/.services/api_paddleocr/.config/.config.ini"
echo "4. Test service: See SETUP.md for instructions"
echo ""
