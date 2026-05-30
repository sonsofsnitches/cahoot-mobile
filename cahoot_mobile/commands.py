"""Mobile client command parser."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Send:
    target: str
    text: str


@dataclass(frozen=True)
class OperatorInput:
    text: str


@dataclass(frozen=True)
class SetTarget:
    target: str


@dataclass(frozen=True)
class LocalCommand:
    name: str
    arg: str = ""


Parsed = Send | OperatorInput | SetTarget | LocalCommand


def parse_line(line: str, *, current_target: str = "all") -> Parsed | None:
    text = line.strip()
    if not text:
        return None
    if text.startswith("@") and " " in text:
        target, body = text[1:].split(maxsplit=1)
        return Send(target=target, text=body)
    if not text.startswith("/"):
        return Send(target=current_target, text=text)
    head, *rest = text.split(maxsplit=1)
    verb = head[1:].lower()
    arg = rest[0] if rest else ""
    if verb in {"q", "quit", "exit"}:
        return LocalCommand("quit")
    if verb in {"h", "help", "?"}:
        return LocalCommand("help")
    if verb in {"reconnect"}:
        return LocalCommand("reconnect")
    if verb in {"server"}:
        return LocalCommand("server", arg)
    if verb in {"t", "target"}:
        return SetTarget(arg.strip() or current_target)
    if verb in {"r", "roster"}:
        return OperatorInput("/roster")
    if verb == "dm":
        parts = arg.split(maxsplit=1)
        if len(parts) != 2:
            return LocalCommand("error", "/dm <agent> <message>")
        return Send(target=parts[0], text=parts[1])
    if verb == "all":
        return Send(target="all", text=arg)
    return OperatorInput(text)


HELP_TEXT = "\n".join(
    [
        "/h help   /r roster   /t AGENT set target",
        "@agent msg   /dm agent msg   /all msg",
        "/server URL   /reconnect   /q quit",
    ]
)
