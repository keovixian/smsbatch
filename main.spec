# -*- mode: python ; coding: utf-8 -*-
import os
import certifi
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# ==========================================================
# Collect cryptography (required for secure connections)
# ==========================================================
crypto_datas = collect_data_files("cryptography")
crypto_hidden = collect_submodules("cryptography")

# ==========================================================
# Hidden imports (important for requests + dotenv)
# ==========================================================
hidden_imports = crypto_hidden + [
    "requests",
    "dotenv",
    "concurrent.futures",
    "urllib3",
    "charset_normalizer",
]

# ==========================================================
# Datas (files to include in EXE)
# ==========================================================
datas = crypto_datas + [
    (".env", "."),                  # ✅ include .env (simple & reliable)
    (certifi.where(), "certifi"),  # ✅ SSL certificate bundle (VERY IMPORTANT)
]

# ==========================================================
# Analysis
# ==========================================================
a = Analysis(
    ["main.py"],
    pathex=[os.getcwd()],   # ✅ ensure current project path is included
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=True,         # ✅ faster startup
    optimize=0,
)

pyz = PYZ(a.pure)

# ==========================================================
# Build EXE (one-folder mode)
# ==========================================================
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="sms_banking",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,   # change to False if you want background app
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="sms.ico",
)