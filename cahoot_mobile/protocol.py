"""Cahoot operator WebSocket protocol client."""

from __future__ import annotations

import asyncio
import json
import random
from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import websockets

from . import __version__


@dataclass(frozen=True)
class Event:
    source: str
    target: str
    kind: str
    text: str
    ts: str | None = None


class CahootClient:
    def __init__(self, server_url: str, token: str, client_id: str, replay: int = 200) -> None:
        self.server_url = server_url
        self.token = token
        self.client_id = client_id
        self.replay = replay
        self._ws: Any | None = None

    async def connect(self) -> None:
        self._ws = await websockets.connect(self.server_url)
        await self._ws.send(
            json.dumps(
                {
                    "type": "operator_hello",
                    "version": 1,
                    "client_id": self.client_id,
                    "token": self.token,
                    "want_replay": self.replay,
                    "client_version": __version__,
                }
            )
        )
        raw = await asyncio.wait_for(self._ws.recv(), timeout=10)
        frame = json.loads(raw)
        if frame.get("type") != "operator_welcome" or not frame.get("ok"):
            reason = frame.get("reason") or frame
            raise ConnectionError(f"operator connection rejected: {reason}")

    async def close(self) -> None:
        if self._ws is not None:
            await self._ws.close()
            self._ws = None

    async def send_chat(self, target: str, text: str) -> None:
        await self._send({"type": "chat", "target": target, "text": text})

    async def send_operator_input(self, text: str) -> None:
        await self._send({"type": "operator_input", "text": text})

    async def ping(self) -> None:
        await self._send({"type": "ping", "ts": datetime.now(UTC).isoformat()})

    async def events(self) -> AsyncIterator[Event]:
        if self._ws is None:
            raise RuntimeError("client is not connected")
        async for raw in self._ws:
            frame = json.loads(raw if isinstance(raw, str) else raw.decode())
            if frame.get("type") != "envelope":
                continue
            data = frame.get("data") or {}
            payload = data.get("payload") or {}
            yield Event(
                source=str(data.get("source") or "?"),
                target=str(data.get("target") or "?"),
                kind=str(data.get("kind") or payload.get("kind") or "?"),
                text=str(payload.get("text") or payload.get("message") or payload),
                ts=data.get("ts"),
            )

    async def _send(self, frame: dict[str, Any]) -> None:
        if self._ws is None:
            raise RuntimeError("client is not connected")
        await self._ws.send(json.dumps(frame))


async def reconnecting_events(factory: Any) -> AsyncIterator[Event]:
    delay = 1.0
    while True:
        client = factory()
        try:
            await client.connect()
            delay = 1.0
            async for event in client.events():
                yield event
        except Exception as exc:
            yield Event(source="client", target="operator", kind="status", text=f"offline: {exc!r}")
            await asyncio.sleep(delay + random.random())
            delay = min(delay * 2, 30.0)
        finally:
            await client.close()
