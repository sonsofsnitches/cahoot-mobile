"""Diagnostics for phone installs."""

from __future__ import annotations

import shutil
import sys

from .url import normalize_server_url


def run_doctor(server: str | None = None) -> int:
    print(f"python: {sys.version.split()[0]}")
    print(f"tmux: {'yes' if shutil.which('tmux') else 'missing'}")
    print(f"terminal: {shutil.get_terminal_size((80, 24)).columns}x{shutil.get_terminal_size((80, 24)).lines}")
    if server:
        try:
            print(f"server: {normalize_server_url(server)}")
        except Exception as exc:
            print(f"server: invalid ({exc})")
            return 1
    return 0
