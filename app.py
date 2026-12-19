#!/usr/bin/env python3
"""EchoSmith — Video ses düzeltme stüdyosu (başlatıcı)."""
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


def resource_path(*parts: str) -> str:
    bases = []
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            bases.append(meipass)
            bases.append(os.path.join(meipass, "..", "Resources"))
        bases.append(os.path.dirname(os.path.abspath(sys.executable)))
    bases.append(BASE_DIR)
    for base in bases:
        cand = os.path.normpath(os.path.join(base, *parts))
        if os.path.exists(cand):
            return cand
    return os.path.join(BASE_DIR, *parts)


def main() -> int:
    try:
        from PyQt5.QtCore import Qt
        from PyQt5.QtGui import QIcon
        from PyQt5.QtWidgets import QApplication, QMessageBox
    except ImportError:
        print("PyQt5 bulunamadı. Kurulum: sudo apt install python3-pyqt5", file=sys.stderr)
        return 1

    from enhancer import core
    from enhancer.version import APP_NAME, APP_TAGLINE, APP_ID, __version__
    from enhancer.window import MainWindow, APP_TITLE

    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setDesktopFileName(APP_ID)

    icon = None
    for name in ("icon.ico", "icon.icns", "icon.png", "icon.svg"):
        path = resource_path("assets", name)
        if os.path.exists(path):
            icon = QIcon(path)
            break
    if icon is not None and not icon.isNull():
        app.setWindowIcon(icon)

    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"io.github.{APP_ID}")
        except Exception:
            pass

    missing = core.require_tools()
    if missing:
        QMessageBox.critical(
            None, APP_TITLE,
            "Gerekli araçlar bulunamadı: " + ", ".join(missing) + "\n\n"
            "Kurulum için:\n"
            "• Linux: sudo apt install ffmpeg\n"
            "• macOS: brew install ffmpeg\n"
            "• Windows: paketi (zip) eksiksiz çıkardığınızdan emin olun veya "
            "winget install Gyan.FFmpeg çalıştırın.\n\n"
            "Ayrıntılı rehber: docs/KURULUM.md")
        return 1

    window = MainWindow()
    window.show()
    if len(sys.argv) > 1:
        first = sys.argv[1]
        if os.path.isfile(first):
            window.load_file(first)
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
