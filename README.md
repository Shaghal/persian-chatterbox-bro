# Persian-Bro TTS API

**Persian-Bro** is a high-fidelity, production-ready Text-to-Speech (TTS) API specializing in Persian language synthesis. It leverages the advanced **Chatterbox Multilingual TTS** architecture to provide natural-sounding speech with support for voice cloning and fine-grained prosody control.

This project is designed for low-latency inference, ideally running on NVIDIA GPU hardware via CUDA.

---

## 🚀 Key Features

-   **High-Fidelity Persian Synthesis**: Optimized specifically for the nuances of the Persian language.
-   **Voice Cloning (Zero-Shot)**: Upload a short audio sample (`.wav`) to clone a speaker's voice instantly.
-   **Fine-Grained Control**: Adjust prosody and randomness using parameters like `temperature`, `exaggeration`, and `cfg_weight`.
-   **Production Ready**: Containerized with Docker, supporting GPU acceleration and persistent storage for models and voice samples.
-   **Swagger/OpenAPI Documentation**: Built-in interactive documentation via `flasgger`.

---

## 🛠️ Tech Stack

-   **Core Engine**: [Chatterbox Multilingual TTS](https://github.com/path-to-chatterbox) (Placeholder)
-   **Backend**: Python, Flask
-   **Inference**: PyTorch, CUDA
-   **Audio Processing**: SoundFile, Librosa, FFmpeg
-   **Deployment**: Docker, Docker Compose

---

## 📦 Installation & Setup

### Prerequisites

-   [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/)
-   [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) (Required for GPU acceleration)

### Local Development Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd persian-bro
    ```

2.  **Create a virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

3.  **Run the server locally**:
    ```bash
    python app.py
    ```
    The API will be available at `http://localhost:8000`.

### Production Deployment (Docker)

The recommended way to run Persian-Bro is via Docker Compose, which handles model persistence and GPU mapping automatically.

1.  **Build and start the container**:
    ```bash
    docker compose up -d --build
    ```

2.  **Verify the service**:
    ```bash
    curl http://localhost:8000/health
    ```

---

## 📖 API Documentation & Usage

### Interactive Swagger UI
Once the server is running, access the interactive documentation at:
👉 `http://localhost:8000/apidocs/`

### Endpoint Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Check API and model status. |
| `POST` | `/tts` | Generate audio from text. Supports voice cloning and tuning parameters. |

#### Example Request: JSON (Text Only)
```bash
curl -X POST http://localhost:8000/tts \
     -H "Content-Type: application/json" \
     -d '{"text": "سلام دنیا", "temperature": 0.7}' \
     --output output.wav
```

#### Example Request: Multipart (Voice Cloning + Tuning)
```bash
curl -X POST http://localhost:8000/tts \
     -F "text=این یک تست است" \
     -F "voice_sample=@/path/to/your/voice.wav" \
     -F "exaggeration=0.8" \
     --output cloned_voice.wav
```

### Tuning Parameters Reference

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `temperature` | float | `0.8` | Controls randomness/creativity. Lower is more stable. |
| `exaggeration` | float | `0.5` | Adjusts prosody and emotional intensity. |
| `cfg_weight` | float | `0.5` | Classifier-Free Guidance scale. Higher follows prompt more strictly. |
| `repetition_penalty` | float | `2.0` | Penalizes repeated patterns/loops in speech. |
| `top_p` | float | `1.0` | Nucleus sampling threshold. |
| `min_p` | float | `0.05` | Minimum probability threshold for nucleus sampling. |

---

## 📂 Project Structure

```text
persian-bro/
├── app.py                  # Flask application entry point
├── Dockerfile              # Container definition
├── docker-compose.yml      # Orchestration and GPU config
├── requirements.txt        # Python dependencies
├── chatterbox_fa_bundle/   # Pre-downloaded model weights (Persistent)
├── voice_samples/          # User-provided or default voice profiles (Persistent)
├── tests/                  # Pytest suite
│   └── test_app.py         # API and parameter validation tests
└── README.md               # Project documentation
```

## ⚖️ License
[Specify License, e.g., MIT]
