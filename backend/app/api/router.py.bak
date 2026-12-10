from fastapi import APIRouter
from backend.app.api import auth, devices, licenses, telemetry, ws

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(devices.router)
api_router.include_router(licenses.router)
api_router.include_router(telemetry.router)
api_router.include_router(ws.router)
