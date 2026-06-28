# Persian TTS REST API

A FastAPI server that provides an endpoint to convert Persian text into speech (WAV) using the locally cached Chatterbox weights.

## Tech Stack
- Python 3.11+
- FastAPI
- Uvicorn
- Chatterbox-TTS
- Pydantic
- Soundfile

## Installation & Setup

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server:**
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000
   ```
