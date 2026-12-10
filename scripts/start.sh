#!/bin/bash
# ==========================================
# NEXUS CONTROL ULTIMATE - STARTUP SCRIPT
# ==========================================

# Aktifkan virtual environment jika ada (khusus lokal/Termux)
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Baca PORT dari environment variable (wajib untuk Bot-Hosting.net)
# Jika tidak ada, gunakan port 8000 (default lokal)
PORT=${SERVER_PORT:-8000}

echo "Memulai NEXUS Backend di port $PORT..."

# Jalankan Uvicorn (Gunakan 0.0.0.0 agar bisa diakses jaringan luar)
exec uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT
