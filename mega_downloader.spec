# -*- mode: python ; coding: utf-8 -*-
# Build standalone (PyInstaller) di Mega Downloader X.
# Uso: .venv/bin/python -m PyInstaller mega_downloader.spec --noconfirm --clean
#
# Output:
#   macOS:   dist/MegaDownloaderX.app
#   Windows/Linux: dist/MegaDownloaderX/ (cartella onedir)
#
# I dati scrivibili (downloads, logs, cache, preferenze) NON vanno nel bundle:
# quando frozen finiscono in DATA_DIR (vedi src/core/config.py), la cartella
# utente del OS. Nel bundle vanno solo le risorse lette (assets/).

import os
import sys

ROOT = os.path.dirname(os.path.abspath(SPEC))
NAME = "MegaDownloaderX"

ICON = os.path.join(ROOT, "assets", "icon.ico")

# Nel bundle vanno solo le risorse che l'app legge a runtime (icona, logo).
# banner.jpeg serve ai README, icon.icns/icon.iconset solo a questo build.
_BUNDLE_EXCLUDE = {"banner.jpeg", "icon.icns", "icon.iconset"}

ASSETS_DIR = os.path.join(ROOT, "assets")
_datas = []
for _entry in sorted(os.listdir(ASSETS_DIR)):
    if _entry in _BUNDLE_EXCLUDE or _entry.startswith("."):
        continue
    _path = os.path.join(ASSETS_DIR, _entry)
    if os.path.isdir(_path):
        _datas.append((_path, os.path.join("assets", _entry)))
    else:
        _datas.append((_path, "assets"))


a = Analysis(
    [os.path.join(ROOT, "src", "main.py")],
    pathex=[ROOT],
    binaries=[],
    datas=_datas,
    hiddenimports=[
        "socks",
        "urllib3.contrib.socks",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=ICON if sys.platform == "win32" else None,
)

if sys.platform == "darwin":
    BUNDLE(
        exe,
        a.binaries,
        a.datas,
        name="MegaDownloaderX.app",
        icon=os.path.join(ROOT, "assets", "icon.icns"),
        bundle_identifier="com.huchukato.megadownloaderx",
    )
else:
    COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        name=NAME,
    )
