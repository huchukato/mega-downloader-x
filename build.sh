#!/usr/bin/env bash
# Build standalone dell'app con PyInstaller (usa mega_downloader.spec).
# Richiede un venv con requirements.txt + pyinstaller gia' installati.
set -euo pipefail
cd "$(dirname "$0")"

VENV="${VENV:-.venv}"
PYINSTALLER="$VENV/bin/pyinstaller"
if [ ! -x "$PYINSTALLER" ]; then
    PYINSTALLER="pyinstaller"
fi

"$PYINSTALLER" mega_downloader.spec --noconfirm --clean

echo ""
echo "Output:"
if [ "$(uname -s)" = "Darwin" ]; then
    echo "  dist/MegaDownloaderX.app"
else
    echo "  dist/MegaDownloaderX/"
fi
