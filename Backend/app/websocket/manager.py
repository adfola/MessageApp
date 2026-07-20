"""
WebSocket connection manager — handles all active WS connections.

Connections are keyed by user_id (str UUID).
A single user can have multiple connections (multiple browser tabs).
"""
from __future__ import annotations

import json
import logging
from typing import Dict, List, Optional, Set

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages active WebSocket connections, keyed by user_id (str)."""

    def __init__(self) -> None:
        # user_id -> set of WebSocket connections
        self._connections: Dict[str, Set[WebSocket]] = {}

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def connect(self, websocket: WebSocket, user_id: str) -> None:
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self._connections.setdefault(user_id, set()).add(websocket)
        logger.info("WS connect  user=%s  total_connections=%d", user_id, self.total)

    def disconnect(self, websocket: WebSocket, user_id: str) -> None:
        """Remove a WebSocket connection on disconnect."""
        bucket = self._connections.get(user_id)
        if bucket:
            bucket.discard(websocket)
            if not bucket:
                del self._connections[user_id]
        logger.info("WS disconnect  user=%s  total_connections=%d", user_id, self.total)

    # ── Presence ──────────────────────────────────────────────────────────────

    def is_online(self, user_id: str) -> bool:
        """Return True if user has at least one active connection."""
        return bool(self._connections.get(str(user_id)))

    def online_users(self) -> List[str]:
        """Return a list of currently connected user_ids."""
        return list(self._connections.keys())

    @property
    def total(self) -> int:
        """Total number of open connections across all users."""
        return sum(len(v) for v in self._connections.values())

    # ── Sending ───────────────────────────────────────────────────────────────

    async def send_to_user(self, user_id: str, event: str, data: dict) -> None:
        """Send a typed event to ALL connections of a specific user."""
        bucket = self._connections.get(str(user_id))
        if not bucket:
            return

        payload = json.dumps({"event": event, "data": data}, default=str)
        dead: Set[WebSocket] = set()

        for ws in list(bucket):
            try:
                await ws.send_text(payload)
            except Exception:
                dead.add(ws)

        # Clean up dead connections
        for ws in dead:
            bucket.discard(ws)
        if not bucket:
            self._connections.pop(str(user_id), None)

    async def broadcast_to_chat(
        self,
        participant_ids: list[str],
        event: str,
        data: dict,
    ) -> None:
        """Send a typed event to every participant of a chat."""
        for uid in participant_ids:
            await self.send_to_user(uid, event, data)

    async def broadcast_to_friends(
        self,
        friend_ids: List[str],
        event: str,
        data: dict,
        exclude_user_id: Optional[str] = None,
    ) -> None:
        """Broadcast an event to all online friends (optionally excluding one user)."""
        for uid in friend_ids:
            if uid == exclude_user_id:
                continue
            await self.send_to_user(uid, event, data)


# Singleton — imported everywhere that needs to push WS events
manager = ConnectionManager()
