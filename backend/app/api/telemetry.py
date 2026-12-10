from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database.session import get_db
from backend.app.schemas.telemetry import TelemetryIn, TelemetryOut
from backend.app.services import telemetry_service
from backend.app.security.deps import get_current_user
from backend.app.models.user import User

router = APIRouter(prefix="/api/telemetry", tags=["telemetry"])


@router.post("/{device_id}", response_model=TelemetryOut)
async def push(
    device_id: int,
    payload: TelemetryIn,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await telemetry_service.record_telemetry(db, device_id, payload)


@router.get("/{device_id}/latest", response_model=TelemetryOut | None)
async def latest(
    device_id: int,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await telemetry_service.latest_telemetry(db, device_id)
