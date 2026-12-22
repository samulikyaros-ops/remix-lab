#!/bin/bash
# Double-click in Finder to start remix-lab in your browser.
# Close this Terminal window (or press Ctrl+C) to stop it.
set -u
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
URL="http://localhost:8501"

if curl -s -o /dev/null "$URL"; then
  echo "remix-lab is already running. Opening it..."
  open "$URL"
  exit 0
fi

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is missing. Run this in Terminal first:  brew install uv ffmpeg"
  read -r -p "Press Enter to close."
  exit 1
fi

echo "Checking for updates..."
git pull -q --ff-only 2>/dev/null || echo "(no update, continuing)"
[ -d .venv ] || uv venv -q --python 3.12
uv pip install -q -e ".[dev]" || { read -r -p "Install failed. Press Enter to close."; exit 1; }

echo "Starting remix-lab at $URL (keep this window open)..."
(sleep 3; open "$URL") &
exec .venv/bin/streamlit run src/remixlab/app.py
