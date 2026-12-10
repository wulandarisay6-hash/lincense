import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from backend.app.security.tokens import decode_token

router = APIRouter()


class ConnectionManager:
    def __init__(self) -> None:
        self.active: dict[int, WebSocket] = {}
        self.lock = asyncio.Lock()

    async def connect(self, device_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self.lock:
            self.active[device_id] = websocket

    async def disconnect(self, device_id: int) -> None:
        async with self.lock:
            self.active.pop(device_id, None)

    async def send_to(self, device_id: int, message: dict) -> bool:
        ws = self.active.get(device_id)
        if ws is None:
            return False
        try:
            await ws.send_json(message)
            return True
        except Exception:
            await self.disconnect(device_id)
            return False


manager = ConnectionManager()


@router.websocket("/ws/device")
async def device_ws(websocket: WebSocket, token: str | None = Query(default=None)):
    if not token:
        await websocket.close(code=1008)
        return
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise ValueError("wrong type")
        device_id = int(payload["sub"])
    except (ValueError, KeyError):
        await websocket.close(code=1008)
        return

    await manager.connect(device_id, websocket)
    try:
        while True:
            try:
                msg = await asyncio.wait_for(websocket.receive_json(), timeout=90)
            except asyncio.TimeoutError:
                await websocket.close(code=1001)
                break
            if msg.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            elif msg.get("type") == "telemetry":
                await websocket.send_json({"type": "ack", "for": "telemetry"})
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(device_id)
