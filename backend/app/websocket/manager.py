import asyncio
from collections import defaultdict
from typing import Dict, Optional, Set

from fastapi import WebSocket


class RoomConnectionManager:
    """Manages room-isolated WebSocket connections for hosts and players."""

    def __init__(self) -> None:
        self._lock = asyncio.Lock()
        # room_code -> set of host websockets
        self.host_connections: Dict[str, Set[WebSocket]] = defaultdict(set)
        # room_code -> {player_id: WebSocket}
        self.player_connections: Dict[str, Dict[int, WebSocket]] = defaultdict(dict)

    async def connect_host(self, room_code: str, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self.host_connections[room_code].add(websocket)

    async def connect_player(self, room_code: str, player_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self.player_connections[room_code][player_id] = websocket

    async def disconnect_host(self, room_code: str, websocket: WebSocket) -> None:
        async with self._lock:
            self.host_connections[room_code].discard(websocket)
            if not self.host_connections[room_code]:
                self.host_connections.pop(room_code, None)

    async def disconnect_player(
        self, room_code: str, player_id: int, websocket: Optional[WebSocket] = None
    ) -> None:
        async with self._lock:
            room_players = self.player_connections.get(room_code)
            if not room_players:
                return
            current = room_players.get(player_id)
            if websocket is None or current is websocket:
                room_players.pop(player_id, None)
            if not room_players:
                self.player_connections.pop(room_code, None)

    async def send_to_player(self, room_code: str, player_id: int, payload: dict) -> None:
        async with self._lock:
            ws = self.player_connections.get(room_code, {}).get(player_id)
        if ws is None:
            return
        try:
            await ws.send_json(payload)
        except Exception:
            await self.disconnect_player(room_code, player_id, ws)

    async def broadcast_room(self, room_code: str, payload: dict) -> None:
        async with self._lock:
            hosts = list(self.host_connections.get(room_code, set()))
            players = list(self.player_connections.get(room_code, {}).items())

        async def _safe_send_host(ws: WebSocket):
            try:
                await ws.send_json(payload)
            except Exception:
                await self.disconnect_host(room_code, ws)

        async def _safe_send_player(pid: int, ws: WebSocket):
            try:
                await ws.send_json(payload)
            except Exception:
                await self.disconnect_player(room_code, pid, ws)

        tasks = [_safe_send_host(ws) for ws in hosts] + [
            _safe_send_player(pid, ws) for pid, ws in players
        ]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    def connected_count(self, room_code: str) -> int:
        return len(self.player_connections.get(room_code, {}))


manager = RoomConnectionManager()
