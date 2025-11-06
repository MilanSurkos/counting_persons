#!/bin/bash

# Person Counter Installation Script for Raspberry Pi 4
# This script installs all necessary dependencies and sets up the environment

set -e  # Exit on error

echo "=========================================="
echo "Person Counter - Installation Script"
echo "For Raspberry Pi 4"
echo "=========================================="
echo ""

# Check if running on Raspberry Pi
if [ ! -f /proc/device-tree/model ]; then
    echo "Warning: This doesn't appear to be a Raspberry Pi"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "Step 1: Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

echo ""
echo "Step 2: Installing system dependencies..."

# Install Python 3 and pip if not present
sudo apt-get install -y python3 python3-pip python3-venv

# Install OpenCV dependencies
sudo apt-get install -y \
    libopencv-dev \
    python3-opencv \
    libatlas-base-dev \
    libjasper-dev \
    libqtgui4 \
    libqt4-test \
    libhdf5-dev \
    libhdf5-serial-dev \
    libilmbase-dev \
    libopenexr-dev \
    libgstreamer1.0-dev \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev

# Install camera libraries
sudo apt-get install -y \
    libcamera-dev \
    libcamera-apps

# For USB cameras
sudo apt-get install -y v4l-utils

echo ""
echo "Step 3: Creating Python virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Removing old one..."
    rm -rf venv
fi

python3 -m venv venv
source venv/bin/activate

echo ""
echo "Step 4: Upgrading pip..."
pip install --upgrade pip

echo ""
echo "Step 5: Installing Python packages..."
pip install -r requirements.txt

# Download YOLO model (will be done on first run, but we can pre-download)
echo ""
echo "Step 6: Downloading YOLO model..."
python3 -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt')" || echo "Model will be downloaded on first run"

echo ""
echo "Step 7: Setting up configuration..."

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit the .env file with your settings!"
    echo "   nano .env"
    echo ""
else
    echo ".env file already exists, skipping..."
fi

echo ""
echo "Step 8: Setting up camera permissions..."
# Add user to video group for camera access
sudo usermod -a -G video $USER

echo ""
echo "Step 9: Testing camera..."
if v4l2-ctl --list-devices 2>/dev/null; then
    echo "✓ Camera devices found"
else
    echo "⚠️  No camera devices detected. Make sure camera is connected."
fi

echo ""
echo "=========================================="
echo "Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Edit configuration file:"
echo "   nano .env"
echo ""
echo "2. Set your VPS server URL and API key"
echo ""
echo "3. Test camera:"
echo "   v4l2-ctl --list-devices"
echo ""
echo "4. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "5. Test VPS connection:"
echo "   python test_connection.py"
echo ""
echo "6. Run person counter:"
echo "   python person_counter.py"
echo ""
echo "=========================================="
echo ""
echo "⚠️  You may need to log out and back in for camera permissions to take effect."
echo ""
