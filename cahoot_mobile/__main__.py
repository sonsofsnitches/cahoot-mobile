"""CLI entrypoint for cahoot-client."""

from __future__ import annotations

import argparse
import asyncio
import getpass
import os
import socket
import subprocess

from .commands import HELP_TEXT, LocalCommand, OperatorInput, Send, SetTarget, parse_line
from .config import load_profile, resolve_token, save_profile
from .doctor import run_doctor
from .protocol import CahootClient
from .ui_plain import format_event, header
from .url import normalize_server_url


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="cahoot-client")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("setup")
    sub.add_parser("tmux")
    doctor = sub.add_parser("doctor")
    doctor.add_argument("--server")
    p.add_argument("--server")
    p.add_argument("--token")
    p.add_argument("--profile")
    p.add_argument("--target", default=None)
    p.add_argument("--client-id", default=socket.gethostname())
    p.add_argument("--once")
    p.add_argument("--replay", type=int, default=200)
    return p


def main() -> None:
    args = build_parser().parse_args()
    if args.cmd == "setup":
        setup()
        return
    if args.cmd == "doctor":
        raise SystemExit(run_doctor(args.server))
    if args.cmd == "tmux":
        run_tmux()
        return
    profile = load_profile(args.profile)
    server = normalize_server_url(args.server or os.environ.get("CAHOOT_SERVER") or (profile.server if profile else input("Server URL: ")))
    token = resolve_token(args.token, profile)
    target = args.target or (profile.default_target if profile else "all")
    client = CahootClient(server, token, args.client_id, replay=args.replay)
    if args.once:
        raise SystemExit(asyncio.run(run_once(client, args.once, target)))
    asyncio.run(run_chat(client, server, target))


def setup() -> None:
    server = input("Server URL: ").strip()
    token = getpass.getpass("Operator token: ").strip()
    target = input("Default target [all]: ").strip() or "all"
    name = input("Profile name [default]: ").strip() or "default"
    profile = save_profile(name, server, token, target)
    print(f"saved {profile.name}: {profile.server}")


def run_tmux() -> None:
    if os.environ.get("TMUX"):
        os.execvp("cahoot-client", ["cahoot-client"])
    subprocess.run(["tmux", "new-session", "-A", "-s", "cahoot-phone", "cahoot-client"], check=True)


async def run_once(client: CahootClient, text: str, target: str) -> int:
    await client.connect()
    parsed = parse_line(text, current_target=target)
    if isinstance(parsed, Send):
        await client.send_chat(parsed.target, parsed.text)
    elif isinstance(parsed, OperatorInput):
        await client.send_operator_input(parsed.text)
    else:
        await client.send_operator_input(text)
    try:
        async with asyncio.timeout(15):
            async for event in client.events():
                line = format_event(event)
                if line:
                    print(line)
                if event.source != "operator":
                    return 0
    finally:
        await client.close()
    return 0


async def run_chat(client: CahootClient, server: str, target: str) -> None:
    await client.connect()
    print(header(server, target, True))
    print(HELP_TEXT)

    async def reader() -> None:
        async for event in client.events():
            line = format_event(event)
            if line:
                print("\r" + line)
                print(f"@{target} > ", end="", flush=True)

    task = asyncio.create_task(reader())
    try:
        while True:
            line = await asyncio.to_thread(input, f"@{target} > ")
            parsed = parse_line(line, current_target=target)
            if parsed is None:
                continue
            if isinstance(parsed, LocalCommand):
                if parsed.name == "quit":
                    return
                if parsed.name == "help":
                    print(HELP_TEXT)
                elif parsed.name == "error":
                    print(parsed.arg)
                elif parsed.name == "server":
                    print("restart with --server for now")
                continue
            if isinstance(parsed, SetTarget):
                target = parsed.target
                print(header(server, target, True))
                continue
            if isinstance(parsed, Send):
                await client.send_chat(parsed.target, parsed.text)
            elif isinstance(parsed, OperatorInput):
                await client.send_operator_input(parsed.text)
    finally:
        task.cancel()
        await client.close()


if __name__ == "__main__":
    main()
