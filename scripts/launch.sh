#!/usr/bin/env bash
# Launch Omarchy Hangman in a terminal.
# Usage: scripts/launch.sh [--category animals] [--difficulty easy] [--seed 42]
set -euo pipefail

cd "$(dirname "$0")/.."

# Already in a terminal (or no graphical session): just play here.
if [ -t 0 ] && [ -t 1 ]; then
    exec python3 -m omarchy_hangman "$@"
fi

# Otherwise open the first terminal we find. Arguments are passed through
# as separate words; quote them for the shell inside the terminal.
printf -v quoted_args '%q ' "$@"
cmd="python3 -m omarchy_hangman $quoted_args; echo; read -r -p 'Press Enter to close…' _"

for term in "${TERMINAL:-}" alacritty kitty foot wezterm gnome-terminal xterm; do
    [ -n "$term" ] || continue
    if command -v "$term" >/dev/null 2>&1; then
        case "$term" in
            gnome-terminal) exec "$term" -- bash -c "$cmd" ;;
            *) exec "$term" -e bash -c "$cmd" ;;
        esac
    fi
done

echo "No terminal emulator found; run: python3 -m omarchy_hangman" >&2
exit 1
