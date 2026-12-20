#!/usr/bin/env python3
"""Statik ffmpeg / ffprobe / ffplay ikililerini indirir ve packaging/vendor/bin altına koyar.

Kullanım:
    python packaging/fetch_ffmpeg.py [--dest packaging/vendor/bin] [--target auto|linux|windows|macos]

İndirilen kaynaklar (hepsi statik, ek kütüphane gerektirmez):
  • Linux   : BtbN/FFmpeg-Builds (linux64, GPL, n8.1)
  • Windows : BtbN/FFmpeg-Builds (win64, GPL, n8.1)
  • macOS   : ffmpeg.martin-riedl.de (amd64 / arm64 anlık statik derlemeler)
"""
from __future__ import annotations

import argparse
import io
import os
import platform
import re
import stat
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

def _utf8_console() -> None:
    """Windows konsolu cp1252 olsa bile Türkçe karakterli log satırları hata vermesin."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


_utf8_console()

REPO_ROOT = Path(__file__).resolve().parent.parent
BTBN_LATEST = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/"
BTBN_LINUX = BTBN_LATEST + "ffmpeg-n8.1-latest-linux64-gpl-8.1.tar.xz"
BTBN_WIN = BTBN_LATEST + "ffmpeg-n8.1-latest-win64-gpl-8.1.zip"
MAC_INDEX = "https://ffmpeg.martin-riedl.de/"
TOOLS = ("ffmpeg", "ffprobe", "ffplay")
UA = {"User-Agent": "EchoSmith-build/1.0 (+https://github.com/)"}


def log(msg: str) -> None:
    print(f"[fetch-ffmpeg] {msg}", flush=True)


def detect_target() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def mac_arch() -> str:
    m = platform.machine().lower()
    return "arm64" if m in ("arm64", "aarch64") else "amd64"


def download(url: str, dest: Path | None = None) -> bytes | Path:
    log(f"indiriliyor: {url}")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        if dest is None:
            chunks, got = [], 0
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                chunks.append(chunk)
                got += len(chunk)
                if total:
                    print(f"\r  {got / 1048576:5.1f} / {total / 1048576:.1f} MB", end="", flush=True)
            print(flush=True)
            return b"".join(chunks)
        tmp = dest.with_suffix(dest.suffix + ".part")
        got = 0
        with open(tmp, "wb") as fh:
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                fh.write(chunk)
                got += len(chunk)
                if total:
                    print(f"\r  {got / 1048576:5.1f} / {total / 1048576:.1f} MB", end="", flush=True)
        print(flush=True)
        os.replace(tmp, dest)
        return dest


def write_exec(dest: Path, name: str, data: bytes) -> None:
    out = dest / name
    out.write_bytes(data)
    out.chmod(out.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    log(f"  + {out.name} ({len(data) / 1048576:.1f} MB)")


def fetch_linux(dest: Path) -> None:
    import lzma  # noqa: F401  (tar.xz desteği için)
    raw = download(BTBN_LINUX)
    assert isinstance(raw, bytes)
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as tf:
        for tool in TOOLS:
            member = None
            for m in tf.getmembers():
                if m.isfile() and m.name.endswith(f"/bin/{tool}"):
                    member = m
                    break
            if member is None:
                raise RuntimeError(f"{tool} arşivde bulunamadı")
            fh = tf.extractfile(member)
            write_exec(dest, tool, fh.read())


def fetch_windows(dest: Path) -> None:
    raw = download(BTBN_WIN)
    assert isinstance(raw, bytes)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        for tool in TOOLS:
            name = tool + ".exe"
            member = next((n for n in zf.namelist() if n.endswith(f"/bin/{name}")), None)
            if member is None:
                raise RuntimeError(f"{name} arşivde bulunamadı")
            write_exec(dest, name, zf.read(member))


def fetch_macos(dest: Path) -> None:
    arch = mac_arch()
    html = download(MAC_INDEX).decode("utf-8", "replace")
    for tool in TOOLS:
        pattern = rf"/download/macos/{arch}/[0-9]+_[^/\"']+/{tool}\.zip"
        m = re.search(pattern, html)
        if not m:
            raise RuntimeError(f"{tool} için macOS {arch} indirme bağlantısı bulunamadı")
        url = "https://ffmpeg.martin-riedl.de" + m.group(0)
        raw = download(url)
        assert isinstance(raw, bytes)
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            member = next((n for n in zf.namelist() if Path(n).name == tool), None)
            if member is None:
                raise RuntimeError(f"{tool} zip içinde bulunamadı")
            write_exec(dest, tool, zf.read(member))


def fetch(dest: Path, target: str) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    {("linux"): fetch_linux, ("windows"): fetch_windows, ("macos"): fetch_macos}[target](dest)
    log(f"hazır: {dest}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dest", default=str(REPO_ROOT / "packaging" / "vendor" / "bin"))
    ap.add_argument("--target", default="auto", choices=["auto", "linux", "windows", "macos"])
    args = ap.parse_args()
    target = detect_target() if args.target == "auto" else args.target
    log(f"hedef platform: {target} ({platform.machine()})")
    try:
        fetch(Path(args.dest), target)
    except Exception as exc:  # noqa: BLE001
        log(f"HATA: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
