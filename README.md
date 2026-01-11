# VLM Image Sender

A simple desktop application for sending images to a Vision Language Model (VLM) API endpoint.

## Features

- 🖼️ Browse and select image files (JPG, PNG, GIF, BMP, WEBP)
- 🔀 **Dual image format support**: vLLM simple format and OpenAI format
- 🤖 System prompt configuration for defining AI behavior
- 📝 Custom user prompts for image analysis
- 🎚️ Adjustable temperature parameter
- 🔧 Configurable API endpoint
- 💾 Automatic config saving after each successful request
- 📊 Real-time response display
- 🎨 Clean, user-friendly GUI built with tkinter
- 🔄 Persistent settings across sessions

## Requirements

- Python 3.7+
- Virtual environment (automatically created by launch scripts)

## Installation & Usage

### Windows (Batch Script)
```cmd
run.bat
```

### Windows (PowerShell)
```powershell
.\run.ps1
```

Note: If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Linux/Mac
```bash
chmod +x run.sh
./run.sh
```

## How to Use

1. Launch the application using one of the scripts above
2. Configure the API URL (default: `http://localhost:8080/v1/chat/completions`)
3. **Select image format**: Choose between Simple (vLLM) or OpenAI format
4. Set your system prompt (defines the AI's role and behavior)
5. Click "Browse Image" to select an image file
6. Enter your user prompt (e.g., "Convert this page to markdown")
7. Adjust the temperature slider if needed (default: 0.2)
8. Click "Send Image to VLM" to process
9. View the response in the output area
10. Your settings are automatically saved in `vlm_config.json` after each successful request

## API Formats

The application supports two image formats:

### Simple Format (vLLM)
**Recommended for vLLM endpoints** like Granite Docling, llama.cpp with vLLM-compatible APIs:

```json
{
  "messages": [
    {
      "role": "system",
      "content": "Your system prompt here"
    },
    {
      "role": "user",
      "content": [
        {"type": "image", "image": "data:image/jpeg;base64,..."},
        {"type": "text", "text": "Your user prompt here"}
      ]
    }
  ],
  "temperature": 0.2
}
```

### OpenAI Format
**Recommended for OpenAI-compatible endpoints** like LM Studio, OpenAI API:

```json
{
  "messages": [
    {
      "role": "system",
      "content": "Your system prompt here"
    },
    {
      "role": "user",
      "content": [
        {"type": "text", "text": "Your user prompt here"},
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,..."}}
      ]
    }
  ],
  "temperature": 0.2
}
```

## Configuration File

Settings are automatically saved to `vlm_config.json` after each successful API request. The config includes:
- API URL
- **Image format** (simple or openai)
- System prompt
- User prompt
- Temperature setting

This file is loaded automatically when you start the application, preserving your settings between sessions.

## Compatibility

### Works with:
- ✅ **vLLM** servers (use Simple format)
- ✅ **llama.cpp** with vision models (try Simple format first)
- ✅ **LM Studio** (use OpenAI format)
- ✅ **OpenAI API** (use OpenAI format)
- ✅ **Ollama** vision models (use OpenAI format)
- ✅ Any OpenAI-compatible vision API endpoint

## Manual Installation

If you prefer to set up manually:

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python vlm_image_sender.py
```

## Project Structure

```
vlm-pipe/
├── vlm_image_sender.py  # Main application
├── requirements.txt     # Python dependencies
├── vlm_config.json     # Config file (auto-generated)
├── run.sh              # Linux/Mac launcher
├── run.bat             # Windows batch launcher
├── run.ps1             # Windows PowerShell launcher
├── .gitignore          # Git ignore file
└── README.md           # This file
```

## Dependencies

- `requests` - For HTTP API calls
- `tkinter` - For GUI (included with Python)

## Troubleshooting

### API Connection Issues
- Ensure your VLM API server is running on the specified endpoint
- Check that the API URL is correct
- Verify network connectivity

### Image Loading Issues
- Ensure the image file exists and is readable
- Check that the image format is supported
- Try with a smaller image file

### Virtual Environment Issues
- Delete the `.venv` folder and run the launch script again
- Ensure Python 3.7+ is installed and in your PATH

## License

MIT License - feel free to use and modify as needed.
