from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class LicenseCreateRequest(BaseModel):
    plan: str = Field(pattern="^(PREMIUM_1M|LIFETIME)$")
    device_limit: int = Field(default=3, ge=1, le=100)
    expires_days: int | None = Field(default=None, ge=1)


class LicenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    key: str
    plan: str
    device_limit: int
    is_active: bool
    activated_at: datetime | None
    expires_at: datetime | None
    created_at: datetime


class ActivateLicenseRequest(BaseModel):
    key: str = Field(min_length=8, max_length=64)
