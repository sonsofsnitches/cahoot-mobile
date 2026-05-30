"""Server URL normalization for Cahoot mobile."""

from __future__ import annotations

import ipaddress
from urllib.parse import urlparse, urlunparse

DEFAULT_PORT = 9876
DEFAULT_PATH = "/ws/operator"


def normalize_server_url(value: str) -> str:
    """Normalize a human-entered server string to a ws(s) operator URL."""
    raw = value.strip()
    if not raw:
        raise ValueError("server URL is required")
    if "://" not in raw:
        host = raw.split("/", 1)[0].split(":", 1)[0]
        scheme = "ws" if _is_local_or_ip(host) else "wss"
        raw = f"{scheme}://{raw}"
    parsed = urlparse(raw)
    scheme = parsed.scheme.lower()
    if scheme == "http":
        scheme = "ws"
    elif scheme == "https":
        scheme = "wss"
    if scheme not in {"ws", "wss"}:
        raise ValueError(f"unsupported server URL scheme: {parsed.scheme}")
    netloc = parsed.netloc
    if not netloc:
        raise ValueError(f"server URL missing host: {value!r}")
    if ":" not in netloc and scheme == "ws":
        netloc = f"{netloc}:{DEFAULT_PORT}"
    path = parsed.path or DEFAULT_PATH
    if path == "/":
        path = DEFAULT_PATH
    if path != DEFAULT_PATH and not path.endswith("/operator"):
        path = path.rstrip("/") + DEFAULT_PATH
    return urlunparse((scheme, netloc, path, "", parsed.query, ""))


def _is_local_or_ip(host: str) -> bool:
    if host in {"localhost", "127.0.0.1", "::1"}:
        return True
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        return False
