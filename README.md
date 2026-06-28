# Persian TTS REST API

A lightweight, high-performance FastAPI/Flask-based REST API for Persian Text-to-Speech using the `chatterbox-tts` model. This project is optimized to run in WSL environments where backgrounding processes can be unstable.

## 🚀 Quick Start

### 1. Prerequisites
Ensure you have your HuggingFace token ready. It should be stored in a `.env` file in this directory:
```bash
HF_TOKEN=your_token_here
```

### 2. Installation
If you are setting this up for the first time, run:
```bash
# Create and activate venv
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Running the API
Because of environment-specific stability constraints, **do not run this in the background**. Instead, run it in a dedicated terminal session using the provided helper script:

```bash
chmod +x run_api.sh
./run_api.sh
```

The server will start on `http://localhost:8000`.

---

## 🛠 API Documentation

### **1. Generate Speech (TTS)**
Converts Persian text into a WAV audio file, optionally using a voice sample for cloning.

**Endpoint:** `POST /tts`  
**Content-Type:** `application/json` OR `multipart/form-data`

#### **Option A: Standard TTS (JSON)**
**Request Body Example:**
```json
{
  "text": "سلام، خوش آمدید به دنیای هوش مصنوعی."
}
```
**Example via cURL:**
```bash
curl -X POST http://localhost:8000/tts \
     -H "Content-Type: application/json" \
     -d '{"text": "سلام، خوش آمدید."}' \
     --output output.wav
```

#### **Option B: Voice Cloning (Multipart)**
Upload a `.wav` sample to make the speech sound like that specific voice. The API follows this priority: 1. Uploaded file $\rightarrow$ 2. `voice_samples/default.wav` $\rightarrow$ 3. Standard TTS.

**Example via cURL:**
```bash
curl -X POST http://localhost:8000/tts \
     -F "text=سلام، من دارم با صدای شما صحبت می‌کنم." \
     -F "voice_sample=@path/to/your_voice_sample.wav" \
     --output cloned_output.wav
```

**Response:**
*   **Status**: `200 OK`
*   **Body**: Raw binary audio data (`audio/wav`).

### **2. Health Check**
Check if the server and model are ready.

**Endpoint:** `GET /health`  
**Response Example:**
```json
{
  "status": "ok",
  "model_loaded": true
}
```

---

## 📂 Project Structure
- `app.py`: The main API implementation (includes a built-in monkeypatch for library stability).
- `chatterbox_fa_bundle/`: Local directory containing the model weights (`t3_mtl23ls_v2.safetensors`).
- `run_api.sh`: Helper script to launch the server.
- `.env`: Environment variables (Secrets).
- `requirements.txt`: Python dependencies.
- `voice_samples/`: Directory for default or stored voice samples.

## ⚠️ Troubleshooting
- **Model Loading**: The first startup takes time as it loads ~2GB of weights into memory.
- **Error 503**: If you get a "Model not loaded" error, wait a few seconds and retry; the model is still initializing.
- **Memory Issues**: Ensure your WSL instance has sufficient RAM allocated to handle the 2GB+ weight load.
