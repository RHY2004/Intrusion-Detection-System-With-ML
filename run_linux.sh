#!/bin/bash

# ========================================
# IDS Dashboard Startup Script for Linux/Mac
# Run with sudo for packet capture
# ========================================

echo ""
echo "==================================="
echo "IDS Dashboard - Linux/Mac Launcher"
echo "==================================="
echo ""

# Check if running as root/sudo
if [[ $EUID -ne 0 ]]; then
    echo "ERROR: This script must be run with sudo!"
    echo ""
    echo "Please run:"
    echo "  sudo bash run_linux.sh"
    echo ""
    exit 1
fi

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo ""
    echo "Please install Python 3.7+:"
    echo "  Ubuntu/Debian: sudo apt-get install python3 python3-pip"
    echo "  macOS: brew install python3"
    echo ""
    exit 1
fi

echo "[*] Python found: $(python3 --version)"
echo ""

# Check for libpcap
echo "[*] Checking for libpcap..."
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    if ! pkg-config --exists libpcap; then
        echo "WARNING: libpcap might not be installed"
        echo "Install it with:"
        echo "  Ubuntu/Debian: sudo apt-get install libpcap-dev"
        echo "  Fedora/RHEL: sudo dnf install libpcap-devel"
    fi
elif [[ "$OSTYPE" == "darwin"* ]]; then
    if ! pkg-config --exists libpcap; then
        echo "WARNING: libpcap might not be installed"
        echo "Install it with: brew install libpcap"
    fi
fi

echo ""
echo "[*] Creating uploads directory if needed..."
mkdir -p uploads

echo "[*] Installing/Updating Python dependencies..."
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo "[+] Dependencies installed!"
echo ""
echo "==================================="
echo "Starting IDS Dashboard..."
echo "==================================="
echo ""
echo "[*] Server will start on: http://localhost:5000"
echo "[*] Press Ctrl+C to stop the server"
echo ""

# Run Flask app as sudo
python3 app.py
