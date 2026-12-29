#!/bin/sh
# Also used by start-macos.command
cd "$(dirname "$0")" || exit 1

if ! .venv/bin/python -c "import flask" 2>/dev/null; then
    if ! python3 -c "import sys; sys.exit(sys.version_info < (3, 9))" 2>/dev/null; then
        echo "Python 3.9 or newer is needed. Install it from https://www.python.org/downloads/"
        echo "or with your system's package manager, then start this file again."
        exit 1
    fi
    echo "First start: installing what the game needs..."
    if ! python3 -m venv --clear .venv; then
        echo "On Debian and Ubuntu, run this first: sudo apt install python3-venv"
        exit 1
    fi
    if ! .venv/bin/python -m pip install -r requirements.txt; then
        echo "The installation failed. Check your internet connection, then start this file again."
        exit 1
    fi
fi

echo "Close this window to stop the game."
exec .venv/bin/python -m happyaquarium --host 127.0.0.1 --open
