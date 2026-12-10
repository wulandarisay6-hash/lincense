from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TelemetryIn(BaseModel):
    battery_level: int | None = None
    battery_charging: bool | None = None
    storage_free_mb: int | None = None
    storage_total_mb: int | None = None
    network_type: str | None = None
    ip_address: str | None = None
    uptime_seconds: int | None = None


class TelemetryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: int
    battery_level: int | None
    battery_charging: bool | None
    storage_free_mb: int | None
    storage_total_mb: int | None
    network_type: str | None
    ip_address: str | None
    uptime_seconds: int | None
    recorded_at: datetime
