#!/usr/bin/env bash
# Launch Omarchy Hangman in a terminal.
# Usage: scripts/launch.sh [--category animals] [--difficulty easy] [--seed 42]
set -euo pipefail

cd "$(dirname "$0")/.."

# Already in a terminal: play in place.
if [ -t 0 ] && [ -t 1 ]; then
    exec python3 -m omarchy_hangman "$@"
fi

# Headless modes need no terminal emulator.
for arg in "$@"; do
    case "$arg" in
        --demo|--selftest|--list-categories|--stats|-h|--help|--version)
            exec python3 -m omarchy_hangman "$@"
            ;;
    esac
done

# Build safely quoted argument string (handles zero args cleanly).
quoted_args=""
if [ $# -gt 0 ]; then
    printf -v quoted_args '%q ' "$@"
fi
cmd="python3 -m omarchy_hangman ${quoted_args}; echo; read -r -p 'Press Enter to close…' _"

for term in "${TERMINAL:-}" alacritty ghostty kitty foot wezterm konsole gnome-terminal xterm; do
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
