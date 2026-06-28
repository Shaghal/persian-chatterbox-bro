import os
import io
import torch
import soundfile as sf
from flask import Flask, request, send_file, jsonify
from typing import Optional
from flasgger import Swagger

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
DEFAULT_VOICE_PATH = "./voice_samples/default.m4a"

app = Flask(__name__)
swagger = Swagger(app)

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

def get_speaker_params(voice_sample_path: Optional[str] = None) -> dict:
    """
    Determines the speaker parameters based on priority.
    1. Provided voice_sample_path
    2. DEFAULT_VOICE_PATH
    3. None (Standard TTS)
    """
    target_path = None
    
    if voice_sample_path:
        target_path = voice_sample_path
        print(f"[INFO] Using provided voice sample: {target_path}")
    elif os.path.exists(DEFAULT_VOICE_PATH):
        target_path = DEFAULT_VOICE_PATH
        print(f"[INFO] No sample provided. Using default voice: {target_path}")
    else:
        print("[INFO] No voice sample found. Using standard TTS.")
        return {}
    
    return {"audio_prompt_path": target_path}

@app.route('/tts', methods=['POST'])
def tts_endpoint():
    """
    Generate Persian TTS audio.

    ---
    description: Generates speech from text using the Chatterbox model. Supports voice cloning via uploaded WAV files and fine-grained audio parameter tuning.
    parameters:
      - name: text
        in: formData
        description: The Persian text to convert to speech.
        required: true
        type: string
      - name: voice_sample
        in: formData
        description: Optional WAV file for voice cloning.
        type: file
      - name: temperature
        in: formData
        description: Controls randomness (default 0.8).
        type: number
      - name: exaggeration
        in: formData
        description: Adjusts prosody intensity (default 0.5).
        type: number
      - name: cfg_weight
        in: formData
        description: Classifier-Free Guidance scale (default 0.5).
        type: number
      - name: repetition_penalty
        in: formData
        description: Penalizes repeated patterns (default 2.0).
        type: number
      - name: top_p
        in: formData
        description: Nucleus sampling threshold (default 1.0).
        type: number
      - name: min_p
        in: formData
        description: Minimum probability threshold (default 0.05).
        type: number
    responses:
      200:
        description: Successful audio generation.
        schema:
          type: string
          format: binary
      400:
        description: Invalid input (e.g., empty text or invalid numbers).
      503:
        description: Model not loaded.
    """
    if model is None:
        return jsonify({"error": "Model not loaded"}), 503
    
    text = None
    voice_sample_path = None
    
    # Defaults
    temperature = 0.8
    exaggeration = 0.5
    cfg_weight = 0.5
    repetition_penalty = 2.0
    top_p = 1.0
    min_p = 0.05

    # Handle Multipart (Form Data) or JSON
    if request.content_type and 'multipart/form-data' in request.content_type:
        text = request.form.get('text')
        voice_file = request.files.get('voice_sample')
        if voice_file:
            temp_path = f"/tmp/tts_voice_{os.urandom(4).hex()}.wav"
            voice_file.save(temp_path)
            voice_sample_path = temp_path
        
        try:
            if 'temperature' in request.form: temperature = float(request.form['temperature'])
            if 'exaggeration' in request.form: exaggeration = float(request.form['exaggeration'])
            if 'cfg_weight' in request.form: cfg_weight = float(request.form['cfg_weight'])
            if 'repetition_penalty' in request.form: repetition_penalty = float(request.form['repetition_penalty'])
            if 'top_p' in request.form: top_p = float(request.form['top_p'])
            if 'min_p' in request.form: min_p = float(request.form['min_p'])
        except ValueError:
            return jsonify({"error": "Invalid numeric parameter provided"}), 400

    else:
        data = request.get_json()
        if data:
            text = data.get('text')
            try:
                temperature = float(data.get('temperature', 0.8))
                exaggeration = float(data.get('exaggeration', 0.5))
                cfg_weight = float(data.get('cfg_weight', 0.5))
                repetition_penalty = float(data.get('repetition_penalty', 2.0))
                top_p = float(data.get('top_p', 1.0))
                min_p = float(data.get('min_p', 0.05))
            except ValueError:
                 return jsonify({"error": "Invalid numeric parameter provided"}), 400
        else:
            pass # already set to defaults

    if not text or not text.strip():
        return jsonify({"error": "Text cannot be empty"}), 400

    try:
        print(f"[FLOW] Generating for: {text}")
        speaker_kwargs = get_speaker_params(voice_sample_path)
        
        gen_kwargs = {
            "text": text,
            "language_id": None,
            "temperature": temperature,
            "exaggeration": exaggeration,
            "cfg_weight": cfg_weight,
            "repetition_penalty": repetition_penalty,
            "top_p": top_p,
            "min_p": min_p,
            **speaker_kwargs
        }

        wav = model.generate(**gen_kwargs)
        
        buf = io.BytesIO()
        sf.write(buf, wav.squeeze().cpu().numpy(), model.sr, format="WAV")
        buf.seek(0)
        
        if voice_sample_path and voice_sample_path.startswith("/tmp/"):
            try: os.remove(voice_sample_path)
            except: pass

        return send_file(buf, mimetype='audio/wav')
    except Exception as e:
        print(f"[ERROR] Generation failed: {e}")
        if voice_sample_path and voice_sample_path.startswith("/tmp/"):
            try: os.remove(voice_sample_path)
            except: pass
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """
    Check API health status.

    ---
    description: Returns the current status of the API and whether the model is loaded.
    responses:
      200:
        description: Health check successful.
        content:
          application/json:
            schema:
              type: object
              properties:
                status:
                  type: string
                model_loaded:
                  type: boolean
    """
    return jsonify({"status": "ok", "model_loaded": model is not None})

if __name__ == '__main__':
    load_model()
    print("Starting Flask server on port 8000...")
    app.run(host='0.0.0.0', port=8000)
