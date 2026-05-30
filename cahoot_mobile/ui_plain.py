"""Plain mobile-tmux UI helpers."""

from __future__ import annotations

import shutil
import textwrap
import time
from dataclasses import dataclass, field

from .protocol import Event


def short_name(name: str) -> str:
    cleaned = "".join(ch for ch in name if ch.isalnum()) or name
    return cleaned[:4].upper().ljust(4)


def format_event(event: Event, *, width: int | None = None, verbose: bool = False) -> str:
    width = width or shutil.get_terminal_size((80, 24)).columns
    text = event.text.replace("\n", " ").strip()
    if not verbose and (text.startswith("💭") or event.kind == "task"):
        return ""
    prefix = f"{_hhmm(event.ts)} {short_name(event.source)} "
    available = max(10, width - len(prefix))
    wrapped = textwrap.wrap(text, width=available, replace_whitespace=False) or [""]
    lines = [prefix + wrapped[0]]
    pad = " " * len(prefix)
    lines.extend(pad + line for line in wrapped[1:])
    return "\n".join(line[:width] for line in lines)


def header(server: str, target: str, connected: bool, *, width: int | None = None) -> str:
    width = width or shutil.get_terminal_size((80, 24)).columns
    status = "online" if connected else "offline"
    text = f"cahoot · {status} · {target} · /h help"
    return text[:width]


@dataclass
class ChunkCoalescer:
    window_s: float = 0.2
    _buf: dict[str, tuple[float, str]] = field(default_factory=dict)

    def push(self, source: str, text: str) -> str | None:
        now = time.monotonic()
        prev = self._buf.get(source)
        if prev is None:
            self._buf[source] = (now, text)
            return None
        started, old = prev
        combined = old + text
        if now - started >= self.window_s or text.endswith(("\n", ".", "!", "?")):
            self._buf.pop(source, None)
            return combined
        self._buf[source] = (started, combined)
        return None

    def flush(self, source: str) -> str | None:
        item = self._buf.pop(source, None)
        return item[1] if item else None


def _hhmm(ts: str | None) -> str:
    if not ts:
        return time.strftime("%H:%M")
    try:
        return ts[11:16]
    except Exception:
        return time.strftime("%H:%M")
