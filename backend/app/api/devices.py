from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, UTC
from backend.app.database.session import get_db
from backend.app.schemas.device import (
    PairingCodeOut, PairDeviceRequest, PairClientRequest, DeviceOut, DeviceTokenOut,
)
from backend.app.services import device_service
from backend.app.security.deps import get_current_user
from backend.app.models.user import User
from backend.app.models.device import Device
from backend.app.api.ws import manager
from pydantic import BaseModel

router = APIRouter(prefix="/api/devices", tags=["devices"])

class CommandRequest(BaseModel):
    action: str
    payload: dict = {}

@router.post("/pairing-code", response_model=PairingCodeOut)
async def create_pairing_code(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    pc = await device_service.create_pairing_code(db, user.id)
    return PairingCodeOut(code=pc.code, expires_at=pc.expires_at)

@router.post("/pair", response_model=DeviceTokenOut)
async def pair(
    payload: PairDeviceRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        device, device_token, session_token = await device_service.pair_device(
            db, user.id, payload.pairing_code, payload.name,
            payload.model, payload.android_version,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return DeviceTokenOut(
        device_id=device.id, device_token=device_token, session_token=session_token,
    )

@router.post("/pair-client", response_model=DeviceTokenOut)
async def pair_client(
    payload: PairClientRequest,
    db: AsyncSession = Depends(get_db),
):
    from backend.app.models.device import PairingCode
    result = await db.execute(
        select(PairingCode).where(
            PairingCode.code == payload.pairing_code.upper(),
            PairingCode.used.is_(False)
        )
    )
    pc = result.scalar_one_or_none()
    if pc is None or pc.expires_at < datetime.now(UTC):
        raise HTTPException(status_code=400, detail="Pairing code tidak valid atau kedaluwarsa")

    try:
        device, device_token, session_token = await device_service.pair_device(
            db, pc.user_id, payload.pairing_code, payload.name,
            payload.model, payload.android_version,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return DeviceTokenOut(
        device_id=device.id, device_token=device_token, session_token=session_token,
    )

@router.get("", response_model=list[DeviceOut])
async def list_devices(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await device_service.list_devices(db, user.id)

@router.post("/{device_id}/disconnect", status_code=204)
async def disconnect(
    device_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    devices = await device_service.list_devices(db, user.id)
    if not any(d.id == device_id for d in devices):
        raise HTTPException(status_code=404, detail="Device tidak ditemukan")
    await device_service.mark_offline(db, device_id)

# --- ENDPOINT BARU: KIRIM PERINTAH KE ANDROID ---
@router.post("/{device_id}/command")
async def send_command(
    device_id: int,
    cmd: CommandRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Validasi kepemilikan device
    devices = await device_service.list_devices(db, user.id)
    if not any(d.id == device_id for d in devices):
        raise HTTPException(status_code=403, detail="Akses ditolak ke perangkat ini")
    
    # Cek apakah perangkat online di WebSocket Manager
    success = await manager.send_to(device_id, {
        "type": "command",
        "action": cmd.action,
        "payload": cmd.payload
    })
    
    if not success:
        raise HTTPException(status_code=400, detail="Perangkat sedang offline atau tidak terhubung")
        
    return {"status": "sent", "action": cmd.action}
