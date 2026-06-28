import os
import io
import torch
import soundfile as sf
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from huggingface_hub import snapshot_download, hf_hub_download
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

# Configuration
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
CACHE_DIR = "./chatterbox_fa_bundle"

app = FastAPI(title="Persian TTS API")

class TTSRequest(BaseModel):
    text: str

# Global model variable to be populated on startup
model = None

@app.on_event("startup")
async def load_model():
    global model
    print(f"[BOOT] Starting model loading on device: {DEVICE}")
    
    # The weights are already downloaded via the manual curl command, 
    # but we call snapshot_download to ensure consistency/integrity check.
    try:
        snapshot_download(
            repo_id="ResembleAI/chatterbox",
            repo_type="model",
            local_dir=CACHE_DIR,
            allow_patterns=[
                "ve.pt", 
                "s3gen.pt", 
                "grapheme_mtl_merged_expanded_v1.json",
                "conds.pt", 
                "Cangjie5_TC.json"
            ],
            token=os.getenv("HF_TOKEN"),
        )
        hf_hub_download(
            repo_id="Thomcles/Chatterbox-TTS-Persian-Farsi",
            filename="t3_fa.safetensors",
            local_dir=CACHE_DIR,
            token=os.getenv("HF_TOKEN"),
        )
    except Exception as e:
        print(f"[ERROR] Pre-load download failed: {e}")
        # We don't exit here so the server can still try to use existing local files

    try:
        # Based on our investigation, we must use the renamed file 
        # and pass it via the internal mechanism if possible.
        # However, since from_local was failing with 't3_model', 
        # we'll use the direct path logic if the library allows or stick to the standard call.
        # The user's original code used: t3_model="t3_fa.safetensors"
        # Our fix renamed it to "t3_mtl23ls_v2.safetensors" to match what the lib expects.
        
        print(f"[BOOT] Loading ChatterboxMultilingualTTS from {CACHE_DIR}...")
        model = ChatterboxMultilingualTTS.from_local(CACHE_DIR, device=DEVICE)
        print("[BOOT] Model loaded successfully.")
    except Exception as e:
        print(f"[FATAL] Failed to load model: {e}")
        print("Check if weights are in the correct format/name inside CACHE_DIR")

@app.post("/tts")
async def tts_endpoint(req: TTSRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded yet.")
    
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    try:
        print(f"[FLOW] Generating audio for: {req.text}")
        # Generate audio (Note: language_id=None as per Persian fine-tune instructions)
        wav = model.generate(req.text, language_id=None, cfg_weight=0.5, exaggeration=0.5)

        # Convert to WAV in memory
        buf = io.BytesIO()
        sf.write(buf, wav.squeeze().cpu().numpy(), model.sr, format="WAV")
        buf.seek(0)
        
        print("[FLOW] Audio generation successful.")
        return Response(content=buf.read(), media_type="audio/wav")

    except Exception as e:
        print(f"[ERROR] Generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok", "model_loaded": model is not None}
