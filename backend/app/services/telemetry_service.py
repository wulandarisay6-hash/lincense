from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.telemetry import Telemetry
from backend.app.schemas.telemetry import TelemetryIn


async def record_telemetry(
    db: AsyncSession,
    device_id: int,
    payload: TelemetryIn,
) -> Telemetry:
    data = payload.model_dump()
    data.setdefault("device_id", device_id)
    record = Telemetry(**data)
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record
