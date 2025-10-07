#!/bin/bash
# UniqGuru STT Launch Script

cd "$(dirname "$0")"

echo "=========================================="
echo "  UniqGuru AI ToolBox - Voice-to-Text"
echo "=========================================="
echo

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Launch application
python main.py

# Deactivate on exit
deactivate
