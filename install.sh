#!/usr/bin/env bash
# EchoSmith — Linux (Linux Mint / Ubuntu / Debian) kurulum betiği
# Kaynaktan çalıştırma içindir: gerekli paketleri kurar ve masaüstü + menü kısayolu oluşturur.
set -u

DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
APP_ID="echosmith"
APP_NAME="EchoSmith"
DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
APPS_DIR="$HOME/.local/share/applications"

echo "== $APP_NAME kurulumu =="
echo "Proje klasörü: $DIR"

if ! command -v apt-get >/dev/null 2>&1; then
    echo "! Bu betik apt tabanlı dağıtımlar (Linux Mint, Ubuntu, Debian) içindir."
    echo "  Diğer dağıtımlar için README'deki 'Kaynaktan çalıştırma' adımlarına bakın."
    exit 1
fi

SUDO=""
if [ "$(id -u)" -ne 0 ]; then
    SUDO="sudo"
fi

# 1) ffmpeg / ffprobe / ffplay
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffplay >/dev/null 2>&1; then
    echo "- ffmpeg/ffplay bulunamadı, kuruluyor (parola gerekebilir)..."
    $SUDO apt-get update -qq && $SUDO apt-get install -y ffmpeg
else
    echo "- ffmpeg hazır: $(ffmpeg -version 2>/dev/null | head -n1)"
fi

# 2) Python paketleri (PyQt5, numpy). pip gerekmez, dağıtım paketleri kullanılır.
NEED_PKGS=""
python3 -c "import PyQt5.QtWidgets" 2>/dev/null || NEED_PKGS="$NEED_PKGS python3-pyqt5"
python3 -c "import numpy" 2>/dev/null || NEED_PKGS="$NEED_PKGS python3-numpy"
if [ -n "$NEED_PKGS" ]; then
    echo "- Eksik Python paketleri kuruluyor:$NEED_PKGS"
    $SUDO apt-get update -qq && $SUDO apt-get install -y $NEED_PKGS
else
    echo "- Python paketleri hazır (PyQt5, numpy)"
fi

chmod +x "$DIR/run.sh" "$DIR/app.py" 2>/dev/null || true

# 3) .desktop dosyası
DESKTOP_CONTENT="[Desktop Entry]
Type=Application
Version=1.0
Name=$APP_NAME
GenericName=Video Ses Düzenleyici
Comment=Video sesini iyileştir: seviye, pitch, ton, gürültü ve yankı azaltma
Exec=\"$DIR/run.sh\" %F
Icon=$DIR/assets/icon.png
Terminal=false
StartupNotify=true
Categories=AudioVideo;Audio;Video;
MimeType=video/mp4;video/quicktime;video/x-matroska;video/webm;video/avi;audio/mpeg;audio/x-wav;audio/mp4;
"

mkdir -p "$APPS_DIR"
printf '%s' "$DESKTOP_CONTENT" > "$APPS_DIR/$APP_ID.desktop"
chmod +x "$APPS_DIR/$APP_ID.desktop"
echo "- Uygulama menüsü kısayolu: $APPS_DIR/$APP_ID.desktop"

if [ -d "$DESKTOP_DIR" ]; then
    printf '%s' "$DESKTOP_CONTENT" > "$DESKTOP_DIR/$APP_NAME.desktop"
    chmod +x "$DESKTOP_DIR/$APP_NAME.desktop"
    command -v gio >/dev/null 2>&1 && gio set "$DESKTOP_DIR/$APP_NAME.desktop" metadata::trusted true 2>/dev/null || true
    echo "- Masaüstü kısayolu: $DESKTOP_DIR/$APP_NAME.desktop"
fi

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
fi

# Eski "Ses Duzeltme" kısayollarını temizle (önceki isimlendirmeden kalmışsa)
rm -f "$DESKTOP_DIR/Ses Duzeltme.desktop" "$APPS_DIR/ses-duzeltme.desktop" 2>/dev/null || true

echo
echo "Kurulum tamam. Masaüstündeki '$APP_NAME' simgesine tıklayarak açabilirsiniz."
echo "Terminalden çalıştırmak için: \"$DIR/run.sh\""
