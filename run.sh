#!/usr/bin/env bash
# EchoSmith başlatıcı (kaynaktan çalıştırma)
DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
exec python3 "$DIR/app.py" "$@"
