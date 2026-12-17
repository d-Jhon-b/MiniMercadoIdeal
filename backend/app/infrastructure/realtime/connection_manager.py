import logging
from typing import Any

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class RealtimeConnectionManager:
    """Manages authenticated WebSocket rooms (dashboard & notifications)."""

    def __init__(self) -> None:
        self._rooms: dict[str, list[WebSocket]] = {
            "dashboard": [],
            "notifications": [],
        }

    async def connect(self, room: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms.setdefault(room, []).append(websocket)

    def disconnect(self, room: str, websocket: WebSocket) -> None:
        connections = self._rooms.get(room, [])
        if websocket in connections:
            connections.remove(websocket)

    async def broadcast_json(self, room: str, payload: dict[str, Any]) -> None:
        dead: list[WebSocket] = []
        for connection in list(self._rooms.get(room, [])):
            try:
                await connection.send_json(payload)
            except Exception as exc:
                logger.debug("Removendo conexão WebSocket encerrada na sala %s: %s", room, exc)
                dead.append(connection)
        for conn in dead:
            self.disconnect(room, conn)


realtime_manager = RealtimeConnectionManager()
