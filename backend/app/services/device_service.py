import secrets
import hashlib
from datetime import datetime, UTC, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.device import Device, PairingCode
from backend.app.models.session import DeviceSession


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


async def create_pairing_code(db: AsyncSession, user_id: int) -> PairingCode:
    code = secrets.token_hex(4).upper()
    pc = PairingCode(
        user_id=user_id,
        code=code,
        expires_at=datetime.now(UTC) + timedelta(minutes=10),
    )
    db.add(pc)
    await db.flush()
    return pc


async def pair_device(
    db: AsyncSession,
    user_id: int,
    pairing_code: str,
    name: str,
    model: str | None,
    android_version: str | None,
) -> tuple[Device, str, str]:
    result = await db.execute(
        select(PairingCode).where(
            PairingCode.code == pairing_code.upper(),
            PairingCode.user_id == user_id,
            PairingCode.used.is_(False),
        )
    )
    pc = result.scalar_one_or_none()
    if pc is None or pc.expires_at < datetime.now(UTC):
        raise ValueError("Pairing code tidak valid atau kedaluwarsa")

    raw_device_token = secrets.token_urlsafe(48)
    raw_session_token = secrets.token_urlsafe(48)

    device = Device(
        owner_id=user_id,
        name=name,
        model=model,
        android_version=android_version,
        device_token_hash=_hash_token(raw_device_token),
        is_online=True,
        last_seen=datetime.now(UTC),
    )
    db.add(device)
    await db.flush()

    session = DeviceSession(
        device_id=device.id,
        session_token=_hash_token(raw_session_token),
        is_active=True,
    )
    db.add(session)
    pc.used = True
    await db.flush()

    return device, raw_device_token, raw_session_token


async def list_devices(db: AsyncSession, user_id: int) -> list[Device]:
    result = await db.execute(
        select(Device).where(Device.owner_id == user_id).order_by(Device.created_at.desc())
    )
    return list(result.scalars().all())


async def mark_offline(db: AsyncSession, device_id: int) -> None:
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    if device:
        device.is_online = False
        device.last_seen = datetime.now(UTC)
