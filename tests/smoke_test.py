#!/usr/bin/env python3
"""Başsız (offscreen) arayüz duman testi: yükle -> ön ayar -> bölge -> yankı -> kaydet."""
import os
import sys
import tempfile
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PyQt5.QtCore import Qt, QPointF, QEvent, QPoint  # noqa: E402
from PyQt5.QtGui import QMouseEvent  # noqa: E402
from PyQt5.QtWidgets import (QApplication, QFileDialog, QMessageBox,  # noqa: E402
                             QWidget, QLabel)

from enhancer import core  # noqa: E402
from enhancer.window import MainWindow, SECTION_KEYS  # noqa: E402


def wait_until(app, cond, timeout=30.0):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        app.processEvents()
        if cond():
            return True
        time.sleep(0.02)
    return False


def wait_render(app, w, n, timeout=40.0):
    return wait_until(app, lambda: w._render_count > n and not w.waveform.rendering, timeout)


def send_mouse(widget, etype, x, y, button=Qt.LeftButton, buttons=Qt.LeftButton):
    pos = QPointF(x, y)
    ev = QMouseEvent(etype, pos, button, buttons if etype != QEvent.MouseButtonRelease else Qt.NoButton,
                     Qt.NoModifier)
    QApplication.sendEvent(widget, ev)
    QApplication.processEvents()


def main():
    sample = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kilo/sestest/input.mp4"
    out_path = os.path.join(tempfile.mkdtemp(prefix="ses-test-"), "cikti-enhanced.mp4")
    app = QApplication(sys.argv)
    w = MainWindow()
    w.resize(1300, 860)
    w.show()
    w.activateWindow()
    app.processEvents()

    # ---------------- yükleme
    w.load_file(sample)
    assert wait_until(app, lambda: w.loaded and w._render_count >= 1 and not w.waveform.rendering, 40), \
        "yükleme/önizleme zaman aşımı"
    print("yüklendi:", w.info.width, "x", w.info.height, "süre", w.duration)
    print("orijinal:", w.orig_stat.text())
    print("işlenmiş:", w.proc_stat.text())
    assert w.waveform._proc_peaks is not None
    assert w.spec_label.pixmap() is not None and not w.spec_label.pixmap().isNull(), "spektrum yok"
    assert w.region is None and not w.btn_clear_region.isVisible()

    # ---------------- tek tıklama (duraklatılmışken konum)
    w._on_wave_click(0.5)
    assert abs(w.position - w.duration * 0.5) < 0.05, "tıklama konumu"
    print("konum:", w.time_label.text())

    # ---------------- dalga formu sürükleme ile bölge seçimi (gerçek fare olayları)
    wave = w.waveform
    plot = wave._plot_rect()
    y = int(plot.center().y())
    x1 = int(plot.left() + plot.width() * (1.0 / w.duration))
    x2 = int(plot.left() + plot.width() * (3.0 / w.duration))
    n = w._render_count
    send_mouse(wave, QEvent.MouseButtonPress, x1, y)
    send_mouse(wave, QEvent.MouseMove, (x1 + x2) // 2, y)
    send_mouse(wave, QEvent.MouseMove, x2, y)
    send_mouse(wave, QEvent.MouseButtonRelease, x2, y)
    assert w.region is not None and abs(w.region[0] - 1.0) < 0.1 and abs(w.region[1] - 3.0) < 0.1, f"bölge: {w.region}"
    assert wait_render(app, w, n), "bölge render zaman aşımı"
    print("bölge:", tuple(round(x, 2) for x in w.region), "| proc:", w.proc_stat.text())
    assert w.preview_region == w.region
    assert abs(core.probe(w.preview_wav).duration - (w.region[1] - w.region[0])) < 0.15, "bölge önizlemesi yanlış uzunlukta"
    assert "bölge" in w.proc_stat.text().lower()
    assert w.btn_clear_region.isVisible() and w.cb_loop.isEnabled()
    assert w.waveform._proc_peaks is not None

    # bölge aktifken ayar değişikliği -> yine bölge önizlemesi
    n = w._render_count
    w._sliders["pitch"].setValue(2.0)
    w._sliders["gain_db"].setValue(1.5)
    assert wait_render(app, w, n), "pitch render zaman aşımı"
    assert abs(core.probe(w.preview_wav).duration - (w.region[1] - w.region[0])) < 0.15
    print("pitch sonrası (bölge):", w.proc_stat.text())

    # ---------------- yankı azaltma ve tüm dosya normalizasyonu bölgede de tutarlı mı
    n = w._render_count
    w._checks["dereverb"].setChecked(True)
    w._checks["normalize"].setChecked(True)
    assert wait_render(app, w, n), "dereverb render zaman aşımı"
    assert w.params.dereverb and w.params.dereverb_amount == 50.0 and w.params.normalize
    chain = core.build_full_chain(w.params, 48000, -20.0)
    assert "agate=" in chain and "volume=4.000dB" in chain and "threshold=0.19953" in chain, chain
    print("zincir:", chain)
    print("dereverb sonrası (bölge):", w.proc_stat.text())

    # ---------------- bölüm sıfırlama (sadece gürültü/yankı)
    n = w._render_count
    w._sliders["denoise_nf"].setValue(-30)
    w._checks["denoise"].setChecked(True)
    w._reset_section(SECTION_KEYS["noise"])
    assert wait_render(app, w, n), "sıfırlama render zaman aşımı"
    assert not w._checks["dereverb"].isChecked() and not w._checks["denoise"].isChecked()
    assert w._sliders["dereverb_amount"].value() == 50.0 and w._sliders["denoise_nf"].value() == -40.0
    assert w.params.pitch == 2.0 and w.params.gain_db == 1.5, "diğer bölümler etkilenmemeli"
    print("bölüm sıfırlama sonrası:", w.proc_stat.text())

    # ---------------- seçimi temizleme (Esc) -> tüm sese dönüş
    n = w._render_count
    w._on_escape_shortcut()
    assert w.region is None and not w.btn_clear_region.isVisible()
    assert wait_render(app, w, n), "temizleme render zaman aşımı"
    assert w.preview_region is None
    assert abs(core.probe(w.preview_wav).duration - w.duration) < 0.2, "tüm ses önizlemesine dönülmedi"
    print("temizlendikten sonra:", w.proc_stat.text())

    # ---------------- çift tıklama: oynat başlatır; tek tıklama: duraklatır
    xc = int(plot.left() + plot.width() * 0.25)
    # önce tek tık (duraklatılmışken konum), sonra double click olayı, sonra final release (yoksayılmalı)
    send_mouse(wave, QEvent.MouseButtonPress, xc, y)
    send_mouse(wave, QEvent.MouseButtonRelease, xc, y)
    send_mouse(wave, QEvent.MouseButtonDblClick, xc, y)
    send_mouse(wave, QEvent.MouseButtonRelease, xc, y)
    app.processEvents()
    assert w.playing, "çift tıklama oynatmayı başlatmadı"
    print("çift tık sonrası playing:", w.playing, "konum:", round(w.position, 2))
    time.sleep(0.3)
    app.processEvents()
    send_mouse(wave, QEvent.MouseButtonPress, xc, y)
    send_mouse(wave, QEvent.MouseButtonRelease, xc, y)
    app.processEvents()
    assert not w.playing, "tek tıklama duraklatmadı"
    print("tek tık sonrası playing:", w.playing)

    # ---------------- boşluk tuşu oynat/duraklat
    w._on_space_shortcut()
    app.processEvents()
    assert w.playing, "boşluk oynatmadı"
    w._on_space_shortcut()
    app.processEvents()
    assert not w.playing, "boşluk duraklatmadı"
    print("boşluk tuşu oynat/duraklat çalışıyor")

    # ---------------- mesaj kutusu okunabilirliği (koyu arkaplan + açık metin)
    box = QMessageBox(w)
    box.setIcon(QMessageBox.Information)
    box.setWindowTitle("Kayıt tamamlandı")
    box.setText("Geliştirilmiş dosya kaydedildi.")
    box.setInformativeText("/tmp/ornek-cikti-enhanced.mp4")
    ok = box.addButton("Tamam", QMessageBox.AcceptRole)
    box.setDefaultButton(ok)
    box.show()
    app.processEvents()
    img = box.grab().toImage()
    px = img.pixelColor(4, 4)
    lum_bg = (px.red() + px.green() + px.blue()) / 3.0
    light = dark = 0
    for yy in range(0, img.height(), 2):
        for xx in range(0, img.width(), 2):
            c = img.pixelColor(xx, yy)
            lum = (c.red() + c.green() + c.blue()) / 3.0
            if lum > 180:
                light += 1
            elif lum < 60:
                dark += 1
    print("mesaj kutusu arkaplan parlaklığı:", round(lum_bg, 1), "açık piksel:", light, "koyu piksel:", dark)
    assert lum_bg < 70, "mesaj kutusu arkaplanı koyu değil"
    assert light > 0.01 * (img.width() * img.height() / 4), "mesaj kutusunda açık renk metin yok"
    box.close()
    app.processEvents()

    # ---------------- bölge seçiliyken kayıt: ayarlar tüm sese uygulanmalı
    w._on_region_selected(2.0, 4.0)
    n = w._render_count
    assert wait_render(app, w, n), "bölge render zaman aşımı"
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (out_path, ""))
    QMessageBox.exec_ = lambda self: 0
    w.save()
    assert wait_until(app, lambda: not w._saving and os.path.exists(out_path), 60), "kayıt zaman aşımı"
    info = core.probe(out_path)
    print("çıktı:", out_path, info.width, info.height, info.video_codec, info.audio_codec,
          info.sample_rate, info.channels, round(info.duration, 2))
    assert info.has_video and info.has_audio and abs(info.duration - w.duration) < 0.35
    assert info.audio_codec == "aac"
    saved = core.analyze_loudness(out_path)
    print("kayıtlı ses:", saved.lufs, "LUFS", saved.true_peak, "dBTP")
    expected = w.params.target_lufs + w.params.gain_db
    assert saved.lufs is not None and abs(saved.lufs - expected) < 1.5, \
        f"tüm ses hedefe normalize edilmedi: {saved.lufs} vs {expected}"
    assert wait_render(app, w, n + 1, 40), "kayıt sonrası önizleme yenilenmedi"

    w._render_timer.stop()
    w.close()
    app.processEvents()
    print("SMOKE TEST OK")


if __name__ == "__main__":
    main()
