from typing import Dict, Set
from fastapi import WebSocket
import asyncio

class WSManager:
    def __init__(self):
        self.rooms: Dict[str, Set[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, room: str, websocket: WebSocket):
        await websocket.accept()
        async with self._lock:
            self.rooms.setdefault(room, set()).add(websocket)

    async def disconnect(self, room: str, websocket: WebSocket):
        async with self._lock:
            conns = self.rooms.get(room)
            if conns and websocket in conns:
                conns.remove(websocket)
                if not conns:
                    self.rooms.pop(room, None)

    async def broadcast(self, room: str, message: dict):
        to_remove = []
        async with self._lock:
            conns = list(self.rooms.get(room, []))
        for ws in conns:
            try:
                await ws.send_json(message)
            except Exception:
                to_remove.append(ws)
        if to_remove:
            async with self._lock:
                for r in to_remove:
                    if r in self.rooms.get(room, set()):
                        self.rooms[room].remove(r)
