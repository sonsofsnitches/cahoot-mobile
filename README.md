# Cahoot Mobile

Mobile tmux chat client for a remote Cahoot mission-control server.

This package installs only the phone/operator client. It does not install the Cahoot server, agent adapters, Textual UI, or ACP runtime dependencies.

## Android Termux install

```bash
curl -fsSL https://raw.githubusercontent.com/sonsofsnitches/cahoot-mobile/main/scripts/install.sh | sh
```

Then configure:

```bash
cahoot-client setup
cahoot-client
```

Direct examples:

```bash
cahoot-client --server ws://100.87.237.28:9876 --once /roster
cahoot-client --server https://cahoot.example.com --once '@hermes say HERMES_OK'
```

## iPhone / iOS terminal apps

The App Store app named "Termux" / "TermuxUS" is not the official Android Termux project. Treat it as a generic iOS terminal runtime until proven otherwise. Before attempting local install, run:

```bash
command -v sh curl python3 pip tmux ssh
python3 --version
```

If those commands are unavailable, paywalled, or unstable, use the SSH/tmux path below. The client itself deliberately does not require mouse, Ctrl/Alt/Esc, function keys, or fullscreen terminal support.

## iPhone recommended use

iOS does not have a true official Termux equivalent. Use Blink, Termius, Secure ShellFish, or the iOS terminal app above to SSH/Mosh into a Mac/Linux box and run the client inside tmux:

```bash
ssh mac-mini 'curl -fsSL https://raw.githubusercontent.com/sonsofsnitches/cahoot-mobile/main/scripts/install.sh | sh'
ssh mac-mini -t 'tmux new-session -A -s cahoot-phone cahoot-client'
```

## Connection modes

```bash
# Tailscale / LAN
cahoot-client --server ws://100.x.y.z:9876
cahoot-client --server ws://host.tailnet.ts.net:9876

# Cloudflare Tunnel / domain
cahoot-client --server https://cahoot.example.com

# SSH-forwarded local
ssh -L 9876:localhost:9876 mac-mini
cahoot-client --server ws://localhost:9876
```

Bare domains become `wss://domain/ws/operator`; IPs and localhost become `ws://host:9876/ws/operator`.

## UI

The default UI is a plain line-mode chat shell designed for mobile tmux, small screens, and soft keyboards. It avoids mouse, function keys, Escape, Ctrl, and full-screen alternate buffers.

Commands:

```text
@agent msg       direct message an agent
/dm agent msg    direct message an agent
/all msg         broadcast
/t agent         set sticky target
/r               roster
/h               help
/q               quit
```

## Server requirement

The Cahoot server must have remote operator support enabled:

```toml
[cahoot.listener]
enabled = true
bind = "0.0.0.0"
port = 9876

[cahoot.operator]
enabled = true
tokens = ["OP7-change-this"]
```

Do not expose plain `ws://` to the public internet. Use Tailscale, SSH forwarding, or Cloudflare Tunnel (`https://...` → WSS) plus the Cahoot operator token.
