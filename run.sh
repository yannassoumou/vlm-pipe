#!/bin/bash

# VLM Image Sender - Linux/Mac Launcher Script

echo "Starting VLM Image Sender..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install/update requirements
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Run the application
echo "Launching application..."
python vlm_image_sender.py

# Deactivate virtual environment on exit
deactivate
