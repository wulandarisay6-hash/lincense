import sys
import os
import asyncio
from sqlalchemy import select

# Trik: Tambahkan folder utama proyek ke sys.path agar bisa import 'backend'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.database.session import AsyncSessionLocal
from backend.app.models.user import User

async def make_admin(email: str):
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user:
            user.is_admin = True
            await db.commit()
            print(f"✅ Akun {email} sekarang menjadi Admin!")
        else:
            print(f"❌ Akun {email} tidak ditemukan.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Gunakan: python scripts/make_admin.py <email>")
    else:
        asyncio.run(make_admin(sys.argv[1]))
