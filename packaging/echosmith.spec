# -*- mode: python ; coding: utf-8 -*-
"""EchoSmith PyInstaller spec: Windows/Linux onedir, macOS .app üretir.

Gömülecek ffmpeg ikilileri: packaging/vendor/bin (packaging/fetch_ffmpeg.py indirir).
"""
import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent
VENDOR = ROOT / "packaging" / "vendor" / "bin"
IS_WIN = sys.platform.startswith("win")
IS_MAC = sys.platform == "darwin"
EXT = ".exe" if IS_WIN else ""
ICON = ROOT / "assets" / ("icon.ico" if IS_WIN else "icon.icns" if IS_MAC else "icon.png")

version_ns = {}
exec((ROOT / "enhancer" / "version.py").read_text(encoding="utf-8"), version_ns)
VERSION = version_ns.get("__version__", "1.0.0")

binaries = []
if VENDOR.is_dir():
    for tool in ("ffmpeg", "ffprobe", "ffplay"):
        p = VENDOR / (tool + EXT)
        if p.is_file():
            binaries.append((str(p), "bin"))
        else:
            print(f"[spec] UYARI: gömülü {p.name} bulunamadı (fetch_ffmpeg.py çalıştırıldı mı?)")

datas = []
for name in ("icon.png", "icon.svg"):
    p = ROOT / "assets" / name
    if p.exists():
        datas.append((str(p), "assets"))

a = Analysis(
    [str(ROOT / "app.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter", "unittest", "pydoc", "doctest", "matplotlib", "scipy", "pandas",
        "PyQt6", "PySide2", "PySide6", "PIL", "IPython", "sqlite3", "test",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="EchoSmith",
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
    icon=str(ICON) if ICON.exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="EchoSmith",
)

if IS_MAC:
    app = BUNDLE(
        coll,
        name="EchoSmith.app",
        icon=str(ICON) if ICON.exists() else None,
        bundle_identifier="io.github.echosmith.app",
        info_plist={
            "CFBundleName": "EchoSmith",
            "CFBundleDisplayName": "EchoSmith",
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "NSHighResolutionCapable": True,
            "NSPrincipalClass": "NSApplication",
            "LSMinimumSystemVersion": "11.0",
            "CFBundleDocumentTypes": [
                {
                    "CFBundleTypeName": "Video",
                    "CFBundleTypeRole": "Editor",
                    "LSHandlerRank": "Alternate",
                    "LSItemContentTypes": ["public.movie", "public.audio"],
                }
            ],
        },
    )
