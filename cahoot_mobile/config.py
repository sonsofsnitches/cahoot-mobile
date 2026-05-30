"""Config and token storage for Cahoot mobile."""

from __future__ import annotations

import getpass
import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .url import normalize_server_url

CONFIG_DIR = Path.home() / ".config" / "cahoot-client"
CONFIG_PATH = CONFIG_DIR / "config.toml"
TOKEN_DIR = CONFIG_DIR / "tokens"


@dataclass(frozen=True)
class Profile:
    name: str
    server: str
    token: str
    default_target: str = "all"


def load_profile(name: str | None = None) -> Profile | None:
    if not CONFIG_PATH.is_file():
        return None
    raw = tomllib.loads(CONFIG_PATH.read_text())
    profile_name = name or str(raw.get("profile", "default"))
    data = (raw.get("profiles") or {}).get(profile_name)
    if not isinstance(data, dict):
        return None
    server = normalize_server_url(str(data.get("server", "")))
    token = _load_token(data)
    target = str(data.get("default_target", "all"))
    return Profile(profile_name, server, token, target)


def resolve_token(cli_token: str | None, profile: Profile | None = None) -> str:
    if cli_token:
        return cli_token
    env = os.environ.get("CAHOOT_OPERATOR_TOKEN")
    if env:
        return env
    if profile is not None and profile.token:
        return profile.token
    return getpass.getpass("Operator token: ")


def save_profile(name: str, server: str, token: str, default_target: str = "all") -> Profile:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    TOKEN_DIR.mkdir(parents=True, exist_ok=True)
    normalized = normalize_server_url(server)
    token_path = TOKEN_DIR / f"{name}.token"
    token_path.write_text(token.strip() + "\n")
    token_path.chmod(0o600)
    CONFIG_PATH.write_text(
        "\n".join(
            [
                f'profile = "{name}"',
                "",
                f"[profiles.{name}]",
                f'server = "{normalized}"',
                f'default_target = "{default_target}"',
                f'token_file = "{token_path}"',
                "",
            ]
        )
    )
    CONFIG_PATH.chmod(0o600)
    return Profile(name, normalized, token.strip(), default_target)


def _load_token(data: dict[str, object]) -> str:
    token = data.get("token")
    if isinstance(token, str):
        return token
    token_file = data.get("token_file")
    if isinstance(token_file, str):
        return Path(token_file).expanduser().read_text().strip()
    return ""
