#!/bin/bash
# run_api.sh - Simple script to launch the Persian TTS API

# Ensure we are in the correct directory
cd "$(dirname "$0")"

# Load environment variables and activate virtual environment
if [ -f .env ]; then
    export $(cat .env | xargs)
fi

if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment 'venv' not found. Please create it first."
    exit 1
fi

# Start the Flask server
echo "--------------------------------------------------"
echo "🚀 Starting Persian TTS API (Flask)"
echo "🔗 URL: http://localhost:8000"
echo "🛑 Press CTRL+C to stop the server"
echo "--------------------------------------------------"

python app.py
