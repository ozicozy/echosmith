#!/usr/bin/env python3
"""Yayınlamadan önce belgelerdeki GitHub kullanıcı adı yer tutucusunu (OWNER) düzenler.

Kullanım:
    python3 packaging/set_owner.py <github-kullanici-adiniz>

README.md, README.tr.md, docs/*.md dosyalarındaki
https://github.com/OWNER/echosmith adreslerini gerçek adresle değiştirir.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = [ROOT / "README.md", ROOT / "README.tr.md", *sorted((ROOT / "docs").glob("*.md"))]


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].strip():
        print(__doc__)
        return 1
    owner = sys.argv[1].strip().strip("/")
    changed = 0
    for path in TARGETS:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        new = text.replace("github.com/OWNER/echosmith", f"github.com/{owner}/echosmith")
        new = new.replace("KULLANICI_ADINIZ", owner)
        if new != text:
            path.write_text(new, encoding="utf-8")
            print(f"güncellendi: {path.relative_to(ROOT)}")
            changed += 1
    if changed == 0:
        print("Değişiklik yok (OWNER yer tutucusu bulunamadı ya da zaten değiştirilmiş).")
    else:
        print(f"\nHazır. Depo adresiniz: https://github.com/{owner}/echosmith")
        print("Bu değişikliği de commit'lemeyi unutmayın: git add -A && git commit -m 'Set repo owner'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
