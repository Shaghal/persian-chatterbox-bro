import os
import io
import torch
import soundfile as sf
from flask import Flask, request, send_file, jsonify

# --- HARD-CODED MONKEYPATCH TO BYPASS LIBRARY BUG ---
try:
    import chatterbox.mtl_tts
    from types import ModuleType
    mock_perth = ModuleType('perth')
    class MockWatermarker:
        def __call__(self, *args, **kwargs): return None
        def apply_watermark(self, audio, *args, **kwargs): return audio
    mock_perth.PerthImplicitWatermarker = MockWatermarker
    chatterbox.mtl_tts.perth = mock_perth
    print("[PATCH] Successfully bypassed PerthImplicitWatermarker bug.")
except Exception as e:
    print(f"[WARNING] Monkeypatch failed: {e}")

# Now we can safely import the model
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

# Configuration
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
CACHE_DIR = "./chatterbox_fa_bundle"

app = Flask(__name__)

# Global model variable
model = None

def load_model():
    global model
    print(f"[BOOT] Starting model loading on device: {DEVICE}")
    try:
        print(f"[BOOT] Loading ChatterboxMultilingualTTS from {CACHE_DIR}...")
        model = ChatterboxMultilingualTTS.from_local(CACHE_DIR, device=DEVICE)
        print("[BOOT] Model loaded successfully.")
    except Exception as e:
        print(f"[FATAL] Failed to load model: {e}")

@app.route('/tts', methods=['POST'])
def tts_endpoint():
    if model is None:
        return jsonify({"error": "Model not loaded"}), 503
    
    data = request.get_json()
    if not data or 'text' not in data or not data['text'].strip():
        return jsonify({"error": "Text cannot be empty"}), 400

    try:
        print(f"[FLOW] Generating for: {data['text']}")
        wav = model.generate(data['text'], language_id=None, cfg_weight=0.5, exaggeration=0.5)
        
        buf = io.BytesIO()
        sf.write(buf, wav.squeeze().cpu().numpy(), model.sr, format="WAV")
        buf.seek(0)
        
        return send_file(buf, mimetype='audio/wav')
    except Exception as e:
        print(f"[ERROR] Generation failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "model_loaded": model is not None})

if __name__ == '__main__':
    load_model()
    print("Starting Flask server on port 8000...")
    app.run(host='0.0.0.0', port=8000)
