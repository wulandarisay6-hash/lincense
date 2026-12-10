#!/bin/bash
# Aktifkan virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

PORT=${SERVER_PORT:-8000}

echo "Memulai Backend..."
# Jalankan Uvicorn di background
uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT &

echo "Memulai Telegram Bot..."
# Jalankan Bot di foreground
python -m telegram.bot
