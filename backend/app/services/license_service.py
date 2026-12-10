import secrets
from datetime import datetime, UTC, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.license import License, LicenseActivation

def generate_key() -> str:
    return "NEXUS-" + "-".join(secrets.token_hex(4).upper() for _ in range(3))

async def create_license(db: AsyncSession, plan: str, device_limit: int, expires_days: int | None) -> License:
    lic = License(
        key=generate_key(),
        plan=plan,
        device_limit=device_limit,
        is_active=True,
        expires_at=(datetime.now(UTC) + timedelta(days=expires_days)) if expires_days else None,
    )
    db.add(lic)
    await db.flush()
    return lic

async def activate_license(db: AsyncSession, user_id: int, key: str) -> License:
    result = await db.execute(
        select(License).where(License.key == key.upper(), License.is_active.is_(True))
    )
    lic = result.scalar_one_or_none()
    if lic is None:
        raise ValueError("License key tidak valid")
    if lic.expires_at and lic.expires_at < datetime.now(UTC):
        raise ValueError("License sudah kedaluwarsa")
    if lic.user_id and lic.user_id != user_id:
        raise ValueError("License sudah digunakan pengguna lain")

    lic.user_id = user_id
    lic.activated_at = lic.activated_at or datetime.now(UTC)
    await db.flush()
    return lic
