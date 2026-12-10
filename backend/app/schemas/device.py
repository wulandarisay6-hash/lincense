from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class PairingCodeOut(BaseModel):
    code: str
    expires_at: datetime


class PairDeviceRequest(BaseModel):
    pairing_code: str = Field(min_length=6, max_length=8)
    name: str = Field(min_length=1, max_length=120)
    model: str | None = Field(default=None, max_length=120)
    android_version: str | None = Field(default=None, max_length=40)


class PairClientRequest(BaseModel):
    pairing_code: str = Field(min_length=6, max_length=8)
    name: str = Field(min_length=1, max_length=120)
    model: str | None = Field(default=None, max_length=120)
    android_version: str | None = Field(default=None, max_length=40)


class DeviceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    model: str | None
    android_version: str | None
    is_online: bool
    last_seen: datetime | None
    created_at: datetime


class DeviceTokenOut(BaseModel):
    device_id: int
    device_token: str
    session_token: str


class DisconnectRequest(BaseModel):
    device_id: int
