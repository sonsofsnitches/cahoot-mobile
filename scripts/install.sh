#!/data/data/com.termux/files/usr/bin/sh
set -eu

if command -v pkg >/dev/null 2>&1; then
  pkg update -y
  pkg install -y python tmux openssh ca-certificates
fi

python -m ensurepip --upgrade 2>/dev/null || true
python -m pip install --upgrade pip pipx
python -m pipx ensurepath || true
python -m pipx install --force 'git+https://github.com/sonsofsnitches/cahoot-mobile.git'

mkdir -p "$HOME/.config/cahoot-client"
printf '%s\n' 'Installed Cahoot Mobile.'
printf '%s\n' 'Start with: cahoot-client setup'
