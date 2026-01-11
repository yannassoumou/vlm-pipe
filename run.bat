@echo off
REM VLM Image Sender - Windows Batch Launcher Script

echo Starting VLM Image Sender...

REM Check if virtual environment exists
if not exist ".venv\" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Install/update requirements
echo Installing dependencies...
pip install -q -r requirements.txt

REM Run the application
echo Launching application...
python vlm_image_sender.py

REM Deactivate virtual environment on exit
deactivate

pause
