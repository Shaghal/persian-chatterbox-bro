# Dockerfile

# Use a PyTorch base image that matches the user's environment requirements.
# We use NVIDIA CUDA images to support GPU acceleration if available.
FROM pytorch/pytorch:2.4.0-cuda12.1-cudnn9-runtime

# Set working directory
WORKDIR /app

# Install system dependencies (ffmpeg for audio processing, build tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Ensure the chatterbox bundle and voice samples directories exist
RUN mkdir -p chatterbox_fa_bundle voice_samples

# Expose the Flask port
EXPOSE 8000

# Start the application
CMD ["python", "app.py"]
