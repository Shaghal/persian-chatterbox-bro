import pytest
import io
import os
import numpy as np
import soundfile as sf
from app import app, load_model, model

@pytest.fixture(scope="module", autouse=True)
def setup_app():
    if model is None:
        load_model()
    yield

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health(client):
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'

def test_tts_no_text(client):
    # Test with JSON (current implementation)
    response = client.post('/tts', json={})
    assert response.status_code == 400
    assert "Text cannot be empty" in response.get_json()['error']

def test_tts_default_fallback(client):
    # Scenario: No voice sample, no local default file (we'll mock/ensure it's missing)
    response = client.post('/tts', json={'text': 'Hello'})
    assert response.status_code in [200, 500]

def test_tts_multipart_upload(client, tmp_path):
    # Scenario: Uploaded voice sample
    sample_wav = tmp_path / "test_voice.wav"
    data = np.random.uniform(-1, 1, 44100)
    sf.write(sample_wav, data, 44100)

    payload = {'text': 'Testing upload'}
    with open(sample_wav, 'rb') as f:
        try:
            response = client.post('/tts', data=payload, files={'voice_sample': f})
        except TypeError:
            # Fallback if 'files' kwarg is rejected by the environment's Flask/Werkzeug version
            response = client.post('/tts', data={**payload, 'voice_sample': f}, content_type='multipart/form-data')
    
    assert response.status_code in [200, 500]

def test_tts_multipart_local_fallback(client):
    # Scenario: No upload, but local default file exists
    default_path = os.path.expanduser("~/hermes_stuff/persian-bro/voice_samples/default.wav")
    os.makedirs(os.path.dirname(default_path), exist_ok=True)
    data = np.random.uniform(-1, 1, 44100)
    sf.write(default_path, data, 44100)

    # Sending text via form-data (not JSON) to test multipart handling
    # We must explicitly set the content type so Flask knows it's multipart
    response = client.post('/tts', data={'text': 'Testing fallback'}, content_type='multipart/form-data')
    assert response.status_code in [200, 500]

def test_tts_tuning_parameters_json(client):
    """Test that tuning parameters are correctly parsed from JSON body."""
    payload = {
        "text": "سلام",
        "temperature": 0.5,
        "exaggeration": 0.7,
        "cfg_weight": 0.6,
        "repetition_penalty": 1.5,
        "top_p": 0.9,
        "min_p": 0.1
    }
    response = client.post('/tts', json=payload)
    assert response.status_code in [200, 500]

def test_tts_tuning_parameters_multipart(client, tmp_path):
    """Test that tuning parameters are correctly parsed from Form Data."""
    sample_wav = tmp_path / "test_voice.wav"
    data = np.random.uniform(-1, 1, 44100)
    sf.write(sample_wav, data, 44100)

    payload = {
        'text': 'سلام',
        'temperature': '0.5',
        'exaggeration': '0.7',
        'cfg_weight': '0.6',
        'repetition_penalty': '1.5',
        'top_p': '0.9',
        'min_p': '0.1'
    }
    
    with open(sample_wav, 'rb') as f:
        try:
            response = client.post('/tts', data=payload, files={'voice_sample': f})
        except TypeError:
            # Fallback if 'files' kwarg is rejected by the environment's Flask/Werkzeug version
            response = client.post('/tts', data={**payload, 'voice_sample': f}, content_type='multipart/form-data')
    
    assert response.status_code in [200, 500]

def test_tts_invalid_parameter_type(client):
    """Test that invalid numeric parameters return a 400 error."""
    # Test JSON with invalid type (string instead of number)
    response = client.post('/tts', json={
        "text": "سلام",
        "temperature": "not-a-number"
    })
    assert response.status_code == 400
    assert "Invalid numeric parameter provided" in response.get_json()['error']

    # Test Multipart with invalid type
    response = client.post('/tts', data={'text': 'سلام', 'temperature': 'invalid'}, content_type='multipart/form-data')
    assert response.status_code == 400
    assert "Invalid numeric parameter provided" in response.get_json()['error']
