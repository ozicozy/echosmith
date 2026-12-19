#!/usr/bin/env bash
# EchoSmith taşınabilir paket için isteğe bağlı masaüstü kısayolu oluşturucu (Linux).
# Paketi çıkardığınız klasördeki install-desktop.sh dosyasını çalıştırın.
set -u
DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
APP_ID="echosmith"
APP_NAME="EchoSmith"
DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
APPS_DIR="$HOME/.local/share/applications"

if [ ! -x "$DIR/EchoSmith" ]; then
    echo "EchoSmith çalıştırılabilir dosyası bu klasörde bulunamadı: $DIR"
    exit 1
fi

CONTENT="[Desktop Entry]
Type=Application
Version=1.0
Name=$APP_NAME
GenericName=Video Ses Düzenleyici
Comment=Video sesini iyileştir: seviye, pitch, ton, gürültü ve yankı azaltma
Exec=\"$DIR/EchoSmith\" %F
Icon=$DIR/_internal/assets/icon.png
Terminal=false
StartupNotify=true
Categories=AudioVideo;Audio;Video;
MimeType=video/mp4;video/quicktime;video/x-matroska;video/webm;video/avi;audio/mpeg;audio/x-wav;audio/mp4;
"

mkdir -p "$APPS_DIR"
printf '%s' "$CONTENT" > "$APPS_DIR/$APP_ID.desktop"
chmod +x "$APPS_DIR/$APP_ID.desktop"
if [ -d "$DESKTOP_DIR" ]; then
    printf '%s' "$CONTENT" > "$DESKTOP_DIR/$APP_NAME.desktop"
    chmod +x "$DESKTOP_DIR/$APP_NAME.desktop"
    command -v gio >/dev/null 2>&1 && gio set "$DESKTOP_DIR/$APP_NAME.desktop" metadata::trusted true 2>/dev/null || true
fi
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true

echo "Kısayollar oluşturuldu: $DESKTOP_DIR/$APP_NAME.desktop ve uygulama menüsü."
echo "Not: Paketi başka bir klasöre taşırsanız bu betiği yeniden çalıştırın."
