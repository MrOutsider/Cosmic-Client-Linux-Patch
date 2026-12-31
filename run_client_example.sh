#!/bin/sh
# Example launcher for a game directory containing the patched client and WZ files.
set -e
BASE="$(cd "$(dirname "$0")" && pwd)"
GAME="${GAME_DIR:-$BASE/game}"
export WINEPREFIX="${WINEPREFIX:-$BASE/prefix}"
export WINEDEBUG="${WINEDEBUG:--all}"
cd "$GAME"
exec wine HeavenMS-localhost-WINDOW.exe "$@"
