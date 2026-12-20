#!/usr/bin/env python3
"""EchoSmith paket derleyicisi.

PyInstaller ile platformun için tek klasörlük paket üretir, içine statik ffmpeg
ikililerini gömer ve sıkıştırılmış arşivi release/ klasörüne bırakır.

Kullanım:
    python packaging/build.py [--skip-fetch] [--no-archive]

Gereksinimler: pip install -r requirements.txt pyinstaller
"""
from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tarfile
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
DIST = REPO_ROOT / "dist"
RELEASE = REPO_ROOT / "release"
VENDOR = REPO_ROOT / "packaging" / "vendor" / "bin"

QUICKSTART_TR = """EchoSmith — Video ses düzeltme stüdyosu
==========================================

Bu klasör taşınabilir (portable) sürümdür: Python veya ffmpeg kurmanıza gerek yoktur.

BAŞLATMA
--------
{start}

KULLANIM
--------
1. Video dosyanızı pencereye sürükleyip bırakın (veya tıklayıp seçin).
2. Dalga formunu sürükleyerek bir bölge seçin; ayarları orada deneyin, Boşlukla dinleyin.
3. "Geliştirilmiş videoyu kaydet" ile aynı klasöre xxx-enhanced.mp4 olarak kaydedin.

İLK AÇILIŞTA UYARI ÇIKARSA
--------------------------
{firstrun}

Daha ayrıntılı rehber: README.md / docs/KURULUM.md
"""


def log(msg: str) -> None:
    print(f"[build] {msg}", flush=True)


def asset_label() -> str:
    sysname = platform.system()
    arch = platform.machine().lower()
    if sysname == "Windows":
        return "Windows-x64"
    if sysname == "Darwin":
        return "macOS-" + ("arm64" if arch in ("arm64", "aarch64") else "x64")
    return "Linux-x64"


def run(cmd: list[str], **kw) -> None:
    log("çalıştırılıyor: " + " ".join(cmd))
    res = subprocess.run(cmd, **kw)
    if res.returncode != 0:
        raise SystemExit(f"komut başarısız oldu: {' '.join(cmd)}")


def pyinstaller() -> None:
    spec = REPO_ROOT / "packaging" / "echosmith.spec"
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
         "--distpath", str(DIST), "--workpath", str(REPO_ROOT / "build"), str(spec)],
        cwd=str(REPO_ROOT))


def _make_zip(src: Path, dst: Path, arc_root: str) -> None:
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        if src.is_dir():
            for p in sorted(src.rglob("*")):
                rel = p.relative_to(src)
                arc = str(Path(arc_root) / rel)
                if p.is_dir():
                    continue
                zi = zipfile.ZipInfo.from_file(p, arc)
                zi.compress_type = zipfile.ZIP_DEFLATED
                with open(p, "rb") as fh:
                    zf.writestr(zi, fh.read(), compresslevel=6)
        else:
            zf.write(src, arc_root)


def make_archive(version: str) -> Path | None:
    label = asset_label()
    RELEASE.mkdir(exist_ok=True)
    quick = QUICKSTART_TR
    if sys.platform.startswith("win"):
        quick = quick.format(start="  EchoSmith\\EchoSmith.exe dosyasına çift tıklayın.",
                             firstrun="Windows SmartScreen 'Windows korumalı bilgisayarınızı korudu' derse:\n"
                                      "  'Ek bilgi' > 'Yine de çalıştır' seçin. (Uygulama imzasız açık kaynak bir projedir.)")
        src = DIST / "EchoSmith"
        if not src.is_dir():
            log("dist/EchoSmith bulunamadı")
            return None
        (src / "OKUBENI.txt").write_text(quick, encoding="utf-8")
        dst = RELEASE / f"EchoSmith-{version}-{label}.zip"
        _make_zip(src, dst, "EchoSmith")
        return dst
    if sys.platform == "darwin":
        quick = quick.format(start="  EchoSmith.app dosyasını Uygulamalar (Applications) klasörüne sürükleyip çift tıklayın.",
                             firstrun="macOS 'geliştirici doğrulanamadı' derse:\n"
                                      "  Uygulamaya sağ tıklayıp 'Aç' deyin, sonra tekrar 'Aç'ı seçin.\n"
                                      "  Ya da Terminalde: xattr -dr com.apple.quarantine /Applications/EchoSmith.app")
        src = DIST / "EchoSmith.app"
        if not src.is_dir():
            log("dist/EchoSmith.app bulunamadı")
            return None
        (src / "Contents" / "Resources" / "OKUBENI.txt").write_text(quick, encoding="utf-8")
        dst = RELEASE / f"EchoSmith-{version}-{label}.zip"
        # ditto sembolik bağlantıları ve izinleri koruyarak zip'ler
        run(["ditto", "-c", "-k", "--keepParent", str(src), str(dst)])
        return dst
    quick = quick.format(
        start="  Terminalde klasöre girin ve çalıştırın:\n    cd EchoSmith\n    ./EchoSmith\n"
              "  Masaüstü/menü kısayolu isterseniz bir kez: ./install-desktop.sh",
        firstrun="  'Çalıştırılabilir' izni yoksa: chmod +x EchoSmith && ./EchoSmith\n"
                 "  (Arşivi çıkarırken izinler korunur; dosya yöneticisiyle çıkardıysanız bu komut yeterlidir.)")
    src = DIST / "EchoSmith"
    if not src.is_dir():
        log("dist/EchoSmith bulunamadı")
        return None
    (src / "OKUBENI.txt").write_text(quick, encoding="utf-8")
    helper = REPO_ROOT / "packaging" / "portable-install-linux.sh"
    if helper.exists():
        shutil.copy2(helper, src / "install-desktop.sh")
        (src / "install-desktop.sh").chmod(0o755)
    dst = RELEASE / f"EchoSmith-{version}-{label}.tar.gz"
    with tarfile.open(dst, "w:gz", compresslevel=6) as tf:
        tf.add(src, arcname="EchoSmith")
    return dst


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skip-fetch", action="store_true", help="ffmpeg indirmeyi atla (vendor/bin zaten dolu)")
    ap.add_argument("--no-archive", action="store_true", help="sadece dist/ üret, arşivleme")
    args = ap.parse_args()

    version_ns = {}
    exec((REPO_ROOT / "enhancer" / "version.py").read_text(encoding="utf-8"), version_ns)
    version = version_ns["__version__"]

    if not args.skip_fetch:
        run([sys.executable, str(REPO_ROOT / "packaging" / "fetch_ffmpeg.py")])
    else:
        log(f"ffmpeg indirme atlandı; vendor: {VENDOR}")

    missing = [t + (".exe" if os.name == "nt" else "") for t in ("ffmpeg", "ffprobe", "ffplay")
               if not (VENDOR / (t + (".exe" if os.name == "nt" else ""))).is_file()]
    if missing:
        log(f"UYARI: vendor/bin içinde eksik: {', '.join(missing)} — uygulama sistemdeki ffmpeg'i kullanmayı dener")

    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        log("PyInstaller yok. Kurulum: python3 -m pip install pyinstaller")
        return 1

    for d in (DIST, REPO_ROOT / "build"):
        shutil.rmtree(d, ignore_errors=True)

    pyinstaller()

    if args.no_archive:
        log(f"hazır: {DIST}")
        return 0
    out = make_archive(version)
    if out is None:
        return 1
    log(f"arşiv hazır: {out} ({out.stat().st_size / 1048576:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
