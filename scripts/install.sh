#!/data/data/com.termux/files/usr/bin/bash
# ==========================================
# NEXUS CONTROL ULTIMATE - TERMUX INSTALLER
# ==========================================

set -e
echo "=========================================="
echo "  NEXUS CONTROL - AUTO INSTALLER"
echo "=========================================="

# 1. Update & Install System Dependencies
echo "[1/5] Menginstal dependensi sistem (Python, Git, dll)..."
pkg update -y
pkg install -y python git clang libjpeg-turbo libpng rust binutils

# 2. Setup Virtual Environment
echo "[2/5] Membuat Virtual Environment..."
if [ ! -d ".venv" ]; then
    python -m venv .venv
fi
source .venv/bin/activate

# 3. Install Python Packages
echo "[3/5] Menginstal library Python (FastAPI, SQLAlchemy, dll)..."
pip install --upgrade pip
pip install -r requirements.txt

# 4. Setup Environment Variables
echo "[4/5] Menyiapkan file .env..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "File .env dibuat. SILAKAN EDIT .env UNTUK MENGISI TOKEN TELEGRAM."
else
    echo "File .env sudah ada."
fi

# 5. Inisialisasi Database
echo "[5/5] Inisialisasi Database..."
mkdir -p database storage/uploads storage/gallery
python -c "
import asyncio
from backend.app.database.session import init_db
asyncio.run(init_db())
print('Database berhasil diinisialisasi!')
"

echo "=========================================="
echo "  INSTALASI SELESAI!"
echo "  Jalankan server dengan perintah:"
echo "  uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"
echo "=========================================="
