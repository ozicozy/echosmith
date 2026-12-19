"""Ana pencere: sürükle-bırak, canlı önizleme, dalga formu, bölge seçimi, spektrum ve kayıt akışı."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import replace

from PyQt5.QtCore import Qt, QThread, QTimer, QProcess, QUrl, pyqtSignal
from PyQt5.QtGui import QPixmap, QDesktopServices, QFontMetrics, QKeySequence
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
                             QPushButton, QLabel, QFrame, QFileDialog, QMessageBox, QCheckBox,
                             QComboBox, QScrollArea, QApplication, QSizePolicy, QShortcut)

from . import core
from .core import Params, PRESETS
from .widgets import WaveformWidget, LoudnessBar, DropZone, SliderControl, fmt_time
from .version import APP_NAME, APP_TAGLINE

APP_TITLE = f"{APP_NAME} — {APP_TAGLINE}"

SECTION_KEYS = {
    "level": ("normalize", "target_lufs", "gain_db", "compressor", "comp_ratio", "limiter"),
    "noise": ("denoise", "denoise_nr", "denoise_nf", "dereverb", "dereverb_amount",
              "dereverb_threshold"),
    "tone": ("bass", "mid", "treble", "highpass", "lowpass"),
    "pitch": ("pitch", "sample_rate"),
}

STYLE = """
QMainWindow, QWidget#pageEditor, QWidget#pageDrop { background: #0e1117; }
QWidget { color: #e5e9f0; }
QWidget#sectionRow { background: transparent; }
QLabel#fileTitle { font-size: 16px; font-weight: 700; color: #f1f5f9; }
QLabel#metaText { font-size: 12px; color: #8b95a9; }
QLabel#sectionTitle { font-size: 10px; font-weight: 700; color: #7f8ba1; letter-spacing: 1px; }
QLabel#infoText { font-size: 12px; color: #9aa5b8; }
QLabel#statOrig { font-size: 12px; color: #9aa5b8; }
QLabel#statProc { font-size: 12px; color: #6ee7b7; font-weight: 600; }
QLabel#warnText { font-size: 11px; color: #fbbf24; }
QLabel#hintText { font-size: 11px; color: #667189; }
QLabel#paramName { font-size: 12px; color: #c3cad8; }
QLabel#paramValue { font-size: 12px; color: #e5e9f0; font-weight: 600; }
QLabel#paramName:disabled, QLabel#paramValue:disabled { color: #556074; }
QLabel#timeText { font-family: "DejaVu Sans Mono", monospace; font-size: 13px; color: #dbe2ee; padding: 0 6px; }
QLabel#thumb { background: #0a0d12; border: 1px solid #232b39; border-radius: 10px; color: #667189; font-size: 12px; }
QLabel#spectrum { background: #0a0d12; border: 1px solid #1c2533; border-radius: 8px; color: #5b667c; font-size: 11px; }
QFrame#card { background: #151a23; border: 1px solid #222b3a; border-radius: 12px; }
QFrame#vsep { background: #222b3a; max-width: 1px; min-width: 1px; border: none; }
QPushButton { background: #1c2431; border: 1px solid #2c3749; border-radius: 8px; padding: 7px 14px; color: #e5e9f0; font-size: 13px; }
QPushButton:hover { background: #243043; border-color: #3b4a61; }
QPushButton:pressed { background: #18202c; }
QPushButton:disabled { color: #5a6477; background: #171d27; border-color: #222b38; }
QPushButton#playBtn { background: #14352c; border-color: #1f6b55; color: #a7f3d0; font-weight: 700; padding: 7px 16px; min-width: 84px; }
QPushButton#playBtn:hover { background: #18463a; border-color: #34d399; }
QPushButton#playBtn:disabled { color: #4b6b60; background: #14201c; border-color: #1e332c; }
QPushButton#saveBtn { background: #059669; border: 1px solid #10b981; color: #ffffff; font-weight: 700; padding: 9px 22px; font-size: 13px; }
QPushButton#saveBtn:hover { background: #10b981; }
QPushButton#saveBtn:pressed { background: #047857; }
QPushButton#saveBtn:disabled { background: #1c3a33; border-color: #244a41; color: #7fa89c; }
QPushButton#clearBtn { padding: 6px 10px; font-size: 12px; color: #fbbf24; border-color: #4a3d1f; background: #241f12; }
QPushButton#clearBtn:hover { background: #2e2716; border-color: #b45309; color: #fde68a; }
QPushButton#resetBtn { padding: 0px; margin: 0px; font-size: 14px; font-weight: 700; color: #7f8ba1; background: transparent; border: 1px solid transparent; border-radius: 5px; min-width: 0; min-height: 0; }
QPushButton#resetBtn:hover { color: #34d399; background: #1c2a26; border-color: #2a4a40; }
QPushButton#resetBtn:pressed { background: #18202c; }
QCheckBox { font-size: 12px; color: #d5dbe6; spacing: 8px; }
QCheckBox:disabled { color: #5a6477; }
QCheckBox::indicator { width: 15px; height: 15px; border-radius: 4px; border: 1px solid #3a465c; background: #1a2130; }
QCheckBox::indicator:hover { border-color: #34d399; }
QCheckBox::indicator:checked { background: #34d399; border: 1px solid #34d399; }
QCheckBox::indicator:disabled { background: #141a24; border-color: #263041; }
QCheckBox::indicator:checked:disabled { background: #1e4d40; border-color: #1e4d40; }
QSlider::groove:horizontal { height: 4px; background: #273142; border-radius: 2px; }
QSlider::sub-page:horizontal { background: #34d399; border-radius: 2px; height: 4px; }
QSlider::handle:horizontal { background: #e2e8f0; width: 13px; height: 13px; margin: -5px 0; border-radius: 7px; border: 1px solid #0e1117; }
QSlider::handle:horizontal:hover { background: #ffffff; border: 1px solid #34d399; }
QSlider::handle:horizontal:disabled { background: #4a5568; }
QSlider::sub-page:horizontal:disabled { background: #2b3647; }
QComboBox { background: #1a2130; border: 1px solid #2c3749; border-radius: 7px; padding: 5px 10px; color: #e5e9f0; font-size: 12px; min-height: 18px; }
QComboBox:hover { border-color: #3b4a61; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView { background: #1a2130; color: #e5e9f0; selection-background-color: #2a3b55; border: 1px solid #2c3749; outline: none; }
QStatusBar { background: #0b0e14; color: #8b95a9; font-size: 12px; border-top: 1px solid #1a2130; }
QStatusBar::item { border: none; }
QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #2a3444; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: #3a465c; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QToolTip { background: #1a2130; color: #e5e9f0; border: 1px solid #2c3749; padding: 5px 8px; }
QMessageBox { background-color: #151a23; }
QMessageBox QLabel { color: #e5e9f0; background: transparent; font-size: 13px; }
QMessageBox QPushButton { min-width: 84px; padding: 7px 14px; font-size: 13px; }
QMessageBox QPushButton:default { background-color: #059669; border: 1px solid #10b981; color: #ffffff; font-weight: 700; }
QMessageBox QPushButton:default:hover { background-color: #10b981; }
"""


# --------------------------------------------------------------------------- işçi iş parçacıkları
class LoadWorker(QThread):
    loaded = pyqtSignal(int, object)
    failed = pyqtSignal(int, str)

    def __init__(self, seq: int, path: str, session_dir: str, downmix: bool):
        super().__init__()
        self.seq = seq
        self.path = path
        self.session_dir = session_dir
        self.downmix = downmix

    def run(self):
        try:
            orig_wav = os.path.join(self.session_dir, "original.wav")
            core.extract_audio(self.path, orig_wav, downmix_stereo=self.downmix)
            env = core.compute_envelope(orig_wav)
            stats = core.analyze_loudness(orig_wav)
            self.loaded.emit(self.seq, {"orig_wav": orig_wav, "env": env, "stats": stats})
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(self.seq, str(exc))


class RenderWorker(QThread):
    """Tam dosya ya da seçili bölge için önizleme sesi + zarf + istatistik + spektrum üretir."""
    done = pyqtSignal(int, object)
    failed = pyqtSignal(int, str)

    def __init__(self, gen: int, orig_wav: str, params: Params, orig_sr: int,
                 out_wav: str, spec_png: str | None,
                 region: tuple[float, float] | None = None, cache_path: str | None = None):
        super().__init__()
        self.gen = gen
        self.orig_wav = orig_wav
        self.params = replace(params)
        self.orig_sr = orig_sr
        self.out_wav = out_wav
        self.spec_png = spec_png
        self.region = tuple(region) if region is not None else None
        self.cache_path = cache_path
        self._proc: subprocess.Popen | None = None
        self._cancelled = False

    def cancel(self):
        self._cancelled = True
        proc = self._proc
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
            except Exception:
                pass

    # ---- ölçüm önbelleği (pre-chain -> tüm dosyanın LUFS değeri) ----
    def _cache_load(self) -> dict:
        if not self.cache_path or not os.path.exists(self.cache_path):
            return {}
        try:
            with open(self.cache_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _cache_save(self, cache: dict):
        if not self.cache_path:
            return
        try:
            tmp = self.cache_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(cache, fh)
            os.replace(tmp, self.cache_path)
        except OSError:
            pass

    def _measure_pre(self, pre_chain: list[str]):
        cmd = core.build_measure_cmd(self.orig_wav, pre_chain)
        self._proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                      **core._no_window_kwargs())
        _, err = self._proc.communicate()
        if self._cancelled or self._proc.returncode != 0:
            return None
        return core.parse_lufs_text(err.decode("utf-8", "replace"))

    def run(self):
        try:
            pre_lufs = None
            if self.params.normalize or self.params.dereverb:
                pre_chain = core.build_pre_chain(self.params)
                key = ",".join(pre_chain)
                cache = self._cache_load()
                if key in cache:
                    pre_lufs = cache[key]
                else:
                    pre_lufs = self._measure_pre(pre_chain)
                    if self._cancelled:
                        self._remove_outputs()
                        return
                    cache[key] = pre_lufs
                    self._cache_save(cache)

            cmd = core.build_render_cmd(self.orig_wav, self.params, self.out_wav, self.orig_sr,
                                        pre_lufs, self.region)
            self._proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                          **core._no_window_kwargs())
            _, err = self._proc.communicate()
            if self._cancelled:
                self._remove_outputs()
                return
            if self._proc.returncode != 0:
                raise RuntimeError(err.decode("utf-8", "replace").strip() or "Ses işlenemedi.")

            env = core.compute_envelope(self.out_wav)
            stats = core.analyze_loudness(self.out_wav)
            spec = None
            if self.spec_png:
                core.make_spectrogram(self.out_wav, self.spec_png)
                spec = self.spec_png
            if self._cancelled:
                self._remove_outputs()
                return
            self.done.emit(self.gen, {
                "wav": self.out_wav, "env": env, "stats": stats, "spec": spec,
                "region": self.region,
                "target_sr": core.target_sample_rate(self.params, self.orig_sr),
            })
        except Exception as exc:  # noqa: BLE001
            if not self._cancelled:
                self.failed.emit(self.gen, str(exc))

    def _remove_outputs(self):
        for p in (self.out_wav, self.spec_png):
            if p and os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass


class SaveWorker(QThread):
    status = pyqtSignal(str)
    done = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, src: str, orig_wav: str, params: Params, orig_sr: int,
                 session_dir: str, out_path: str, has_video: bool):
        super().__init__()
        self.src = src
        self.orig_wav = orig_wav
        self.params = replace(params)
        self.orig_sr = orig_sr
        self.session_dir = session_dir
        self.out_path = out_path
        self.has_video = has_video

    def run(self):
        try:
            pre_lufs = None
            if self.params.normalize or self.params.dereverb:
                self.status.emit("Ses yüksekliği ölçülüyor...")
                pre_lufs = core.measure_pre_lufs(self.orig_wav, core.build_pre_chain(self.params))
            self.status.emit("Ses işleniyor...")
            final_wav = os.path.join(self.session_dir, "final.wav")
            core.render_audio(self.orig_wav, self.params, final_wav, self.orig_sr, pre_lufs)
            self.status.emit("Video kaydediliyor...")
            core.save_video(self.src, final_wav, self.out_path, has_video=self.has_video)
            self.done.emit(self.out_path)
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(str(exc))


# --------------------------------------------------------------------------- ana pencere
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.setAcceptDrops(True)
        self.setStyleSheet(STYLE)

        self._workroot = tempfile.mkdtemp(prefix="ses-duzeltme-")
        self.session_dir: str | None = None
        self.source_path: str | None = None
        self.info: core.VideoInfo | None = None
        self.loaded = False
        self.duration = 0.0
        self.orig_wav: str | None = None
        self.orig_env: dict | None = None
        self.orig_stats = core.LoudnessStats(None, None, None, None)
        self.proc_stats = core.LoudnessStats(None, None, None, None)
        self.preview_wav: str | None = None
        self.preview_region: tuple[float, float] | None = None
        self.region: tuple[float, float] | None = None
        self._spec_path: str | None = None
        self.params = Params()

        self._load_seq = 0
        self._gen = 0
        self._render_count = 0
        self.load_worker: LoadWorker | None = None
        self._stale_threads: list[QThread] = []
        self.render_worker: RenderWorker | None = None
        self.save_worker: SaveWorker | None = None
        self._saving = False
        self._loading_ui = False
        self._play_when_ready = False

        self.player_proc: subprocess.Popen | None = None
        self.playing = False
        self.position = 0.0
        self.play_start_pos = 0.0
        self.play_end = 0.0
        self.play_t0 = 0.0
        self._thumb_seq = 0
        self._thumb_sec = -1
        self._thumb_proc: QProcess | None = None
        self._thumb_file: str | None = None
        self._last_dir = os.path.expanduser("~")

        self._build_ui()

        self._render_timer = QTimer(self)
        self._render_timer.setSingleShot(True)
        self._render_timer.setInterval(280)
        self._render_timer.timeout.connect(self._start_render)

        self._play_timer = QTimer(self)
        self._play_timer.setInterval(50)
        self._play_timer.timeout.connect(self._on_play_tick)

        self._sc_space = QShortcut(QKeySequence(Qt.Key_Space), self)
        self._sc_space.setContext(Qt.WindowShortcut)
        self._sc_space.activated.connect(self._on_space_shortcut)
        self._sc_esc = QShortcut(QKeySequence(Qt.Key_Escape), self)
        self._sc_esc.setContext(Qt.WindowShortcut)
        self._sc_esc.activated.connect(self._on_escape_shortcut)

        scr = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1340, scr.width() - 32), min(900, scr.height() - 32))
        self.setMinimumSize(1040, 640)
        self.move(scr.center().x() - self.width() // 2, scr.center().y() - self.height() // 2)

    # ------------------------------------------------------------------ arayüz kurulumu
    def _build_ui(self):
        central = QWidget(self)
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(14, 12, 14, 4)
        root.setSpacing(0)

        self.stack = QStackedWidget()
        root.addWidget(self.stack)

        # --- sürükle bırak sayfası
        self.page_drop = QWidget()
        self.page_drop.setObjectName("pageDrop")
        dl = QVBoxLayout(self.page_drop)
        dl.setContentsMargins(6, 6, 6, 10)
        self.drop_zone = DropZone()
        self.drop_zone.clicked.connect(self.open_dialog)
        dl.addWidget(self.drop_zone)
        self.stack.addWidget(self.page_drop)

        # --- düzenleyici sayfası
        self.page_editor = QWidget()
        self.page_editor.setObjectName("pageEditor")

        self.scroll = QScrollArea()
        self.scroll.setObjectName("editorScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setWidget(self.page_editor)
        self.stack.addWidget(self.scroll)

        ed = QVBoxLayout(self.page_editor)
        ed.setContentsMargins(0, 0, 4, 8)
        ed.setSpacing(10)

        # başlık
        header = QHBoxLayout()
        header.setSpacing(10)
        self.title_label = QLabel("")
        self.title_label.setObjectName("fileTitle")
        self.meta_label = QLabel("")
        self.meta_label.setObjectName("metaText")
        self.btn_open = QPushButton("Başka video aç")
        self.btn_open.setCursor(Qt.PointingHandCursor)
        self.btn_open.setFocusPolicy(Qt.NoFocus)
        self.btn_open.clicked.connect(self.open_dialog)
        header.addWidget(self.title_label)
        header.addWidget(self.meta_label)
        header.addStretch(1)
        header.addWidget(self.btn_open)
        ed.addLayout(header)

        # ana satır: sol bilgi kartı + sağ görselleştirme
        main_row = QHBoxLayout()
        main_row.setSpacing(10)

        left_card = QFrame()
        left_card.setObjectName("card")
        left_card.setFixedWidth(310)
        lc = QVBoxLayout(left_card)
        lc.setContentsMargins(12, 12, 12, 12)
        lc.setSpacing(8)

        self.thumb_label = QLabel("Önizleme")
        self.thumb_label.setObjectName("thumb")
        self.thumb_label.setFixedSize(284, 160)
        self.thumb_label.setAlignment(Qt.AlignCenter)
        lc.addWidget(self.thumb_label, 0, Qt.AlignHCenter)

        self.info_label = QLabel("")
        self.info_label.setObjectName("infoText")
        self.info_label.setWordWrap(True)
        lc.addWidget(self.info_label)

        loud_title = QLabel("SES YÜKSEKLİĞİ (LUFS)")
        loud_title.setObjectName("sectionTitle")
        lc.addWidget(loud_title)

        self.orig_stat = QLabel("Orijinal: —")
        self.orig_stat.setObjectName("statOrig")
        self.proc_stat = QLabel("İşlenmiş: —")
        self.proc_stat.setObjectName("statProc")
        lc.addWidget(self.orig_stat)
        lc.addWidget(self.proc_stat)

        self.loud_bar = LoudnessBar()
        lc.addWidget(self.loud_bar)

        self.clip_label = QLabel("")
        self.clip_label.setObjectName("warnText")
        self.clip_label.setWordWrap(True)
        lc.addWidget(self.clip_label)
        lc.addStretch(1)

        main_row.addWidget(left_card)

        right_col = QVBoxLayout()
        right_col.setSpacing(10)
        self.waveform = WaveformWidget()
        self.waveform.clicked.connect(self._on_wave_click)
        self.waveform.doubleClicked.connect(self._on_wave_double_click)
        self.waveform.regionSelected.connect(self._on_region_selected)
        right_col.addWidget(self.waveform, 1)

        self.spec_card = QFrame()
        self.spec_card.setObjectName("card")
        sc = QVBoxLayout(self.spec_card)
        sc.setContentsMargins(10, 8, 10, 10)
        sc.setSpacing(6)
        spec_head = QHBoxLayout()
        spec_title = QLabel("SPEKTRUM (İŞLENMİŞ SES)")
        spec_title.setObjectName("sectionTitle")
        self.cb_spec = QCheckBox("Göster")
        self.cb_spec.setChecked(True)
        self.cb_spec.setFocusPolicy(Qt.NoFocus)
        self.cb_spec.setToolTip("İşlenmiş sesin frekans spektrumunu gösterir "
                                "(bölge seçiliyken yalnızca bölgenin spektrumu)")
        self.cb_spec.toggled.connect(self._on_spec_toggled)
        spec_head.addWidget(spec_title)
        spec_head.addStretch(1)
        spec_head.addWidget(self.cb_spec)
        sc.addLayout(spec_head)
        self.spec_label = QLabel("Spektrum hazır değil")
        self.spec_label.setObjectName("spectrum")
        self.spec_label.setFixedHeight(122)
        self.spec_label.setAlignment(Qt.AlignCenter)
        self.spec_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.spec_label.setScaledContents(True)
        sc.addWidget(self.spec_label)
        right_col.addWidget(self.spec_card)

        main_row.addLayout(right_col, 1)
        ed.addLayout(main_row, 1)

        # --- kontroller
        self.controls_card = QFrame()
        self.controls_card.setObjectName("card")
        cc = QHBoxLayout(self.controls_card)
        cc.setContentsMargins(14, 10, 14, 12)
        cc.setSpacing(16)

        self._sliders: dict[str, SliderControl] = {}
        self._checks: dict[str, QCheckBox] = {}

        # sütun 1: seviye
        col1 = QVBoxLayout()
        col1.setSpacing(4)
        col1.addWidget(self._section_header("SEVİYE", SECTION_KEYS["level"]))
        self.cb_norm = self._check("normalize", "Otomatik normalizasyon (LUFS)",
                                   "EBU R128 ses yüksekliğini hedefe normalize eder")
        col1.addWidget(self.cb_norm)
        self._add_slider(col1, "target_lufs", "Hedef (LUFS)", -24, -9, 0.5, -16,
                         lambda v: f"{v:.1f}", "Hedef entegre ses yüksekliği (LUFS). Konuşma için -16, müzik için -14 iyidir.")
        self._add_slider(col1, "gain_db", "Kazanç", -12, 18, 0.5, 0,
                         lambda v: f"{v:+.1f} dB", "Genel ses kazancı (dB)")
        self.cb_comp = self._check("compressor", "Kompresör",
                                   "Sessiz ve yüksek kısımlar arasındaki farkı azaltır")
        col1.addWidget(self.cb_comp)
        self._add_slider(col1, "comp_ratio", "Oran", 1.5, 8, 0.5, 3,
                         lambda v: f"{v:.1f}:1", "Kompresör sıkıştırma oranı")
        self.cb_lim = self._check("limiter", "Pik limiter (kırpılmayı önler)",
                                  "Tepe seviyesini -1 dBFS altında tutar")
        col1.addWidget(self.cb_lim)
        col1.addStretch(1)
        cc.addLayout(col1)

        cc.addWidget(self._vsep())

        # sütun 2: gürültü + yankı
        col2 = QVBoxLayout()
        col2.setSpacing(4)
        col2.addWidget(self._section_header("GÜRÜLTÜ VE YANKI", SECTION_KEYS["noise"]))
        self.cb_dn = self._check("denoise", "Arkaplan gürültüsü azaltma",
                                 "ffmpeg afftdn: sabit arkaplan gürültüsünü (vınlama, rüzgar, oda sesi) azaltır")
        col2.addWidget(self.cb_dn)
        self._add_slider(col2, "denoise_nr", "Azaltma", 3, 30, 1, 12,
                         lambda v: f"{v:.0f} dB", "Gürültü azaltma miktarı (dB). Yüksek değerler sesi boğabilir.")
        self._add_slider(col2, "denoise_nf", "Gürültü tab.", -70, -20, 1, -40,
                         lambda v: f"{v:.0f} dB", "Arkaplan gürültüsünün yaklaşık seviyesi (dB). Gürültü belirginse yükseltin (-35 gibi).")
        self.cb_drv = self._check(
            "dereverb", "Yankı / eko azaltma",
            "Konuşma aralarındaki yankı ve eko kuyruklarını kısar (aşağı doğru genişletici). "
            "Eko/net konuşma için miktarı artırın; konuşma kesiliyorsa eşiği düşürün.")
        col2.addWidget(self.cb_drv)
        self._add_slider(col2, "dereverb_amount", "Miktar", 0, 100, 5, 50,
                         lambda v: f"{v:.0f} %", "Yankı kuyruklarının ne kadar kısılacağı (dB cinsinden derinlik ve genişletme oranı).")
        self._add_slider(col2, "dereverb_threshold", "Yankı eşiği", 0, 12, 0.5, 2,
                         lambda v: f"+{v:g} dB", "Yankının kesilmeye başladığı seviye; program ses yüksekliğinin (hedef LUFS) üzerinde dB olarak. "
                                                 "Küçük değer = az müdahale; büyük değer = agresif yankı kesme (konuşmanın sonlarını kısabilir).")
        col2.addStretch(1)
        cc.addLayout(col2)

        cc.addWidget(self._vsep())

        # sütun 3: ton
        col3 = QVBoxLayout()
        col3.setSpacing(4)
        col3.addWidget(self._section_header("TON (EQUALIZER)", SECTION_KEYS["tone"]))
        self._add_slider(col3, "bass", "Bas (120 Hz)", -12, 12, 0.5, 0,
                         lambda v: f"{v:+.1f} dB", "Düşük frekanslar: kalınlık / boomy ses")
        self._add_slider(col3, "mid", "Orta (1 kHz)", -12, 12, 0.5, 0,
                         lambda v: f"{v:+.1f} dB", "Orta frekanslar: konuşma netliği")
        self._add_slider(col3, "treble", "Tiz (6 kHz)", -12, 12, 0.5, 0,
                         lambda v: f"{v:+.1f} dB", "Yüksek frekanslar: parlaklık / anlaşılırlık")
        self._add_slider(col3, "highpass", "High-pass", 0, 300, 5, 0,
                         lambda v: "Kapalı" if v < 20 else f"{v:.0f} Hz",
                         "Alt frekans gürültüsünü (uğultu, rüzgar, masa sesi) keser. 80 Hz konuşma için iyi başlangıçtır.")
        self._add_slider(col3, "lowpass", "Low-pass", 2000, 20000, 500, 20000,
                         lambda v: "Kapalı" if v >= 20000 else f"{v / 1000:g} kHz",
                         "Üst frekans gürültüsünü (cızırtı, tıslama) keser.")
        col3.addStretch(1)
        cc.addLayout(col3)

        cc.addWidget(self._vsep())

        # sütun 4: pitch + format
        col4 = QVBoxLayout()
        col4.setSpacing(4)
        col4.addWidget(self._section_header("PITCH VE FORMAT", SECTION_KEYS["pitch"]))
        self._add_slider(col4, "pitch", "Pitch", -12, 12, 0.1, 0,
                         lambda v: "0" if abs(v) < 0.05 else f"{v:+.1f} st",
                         "Pitch kaydırma (yarım ton). +12 = bir oktav tiz, -12 = bir oktav pes. Videonun hızı ve süresi değişmez.")
        sr_row = QHBoxLayout()
        sr_row.setSpacing(6)
        sr_lbl = QLabel("Örnekleme")
        sr_lbl.setObjectName("paramName")
        sr_lbl.setFixedWidth(80)
        sr_lbl.setToolTip("Çıktı örnekleme frekansı")
        self.cb_sr = QComboBox()
        self.cb_sr.setToolTip("Çıktı sesinin örnekleme frekansı")
        self.cb_sr.setFocusPolicy(Qt.NoFocus)
        self.cb_sr.currentIndexChanged.connect(self._on_ui_changed)
        sr_row.addWidget(sr_lbl)
        sr_row.addWidget(self.cb_sr, 1)
        col4.addSpacing(2)
        col4.addLayout(sr_row)
        hint4 = QLabel("Örnekleme değişimi sesin süresini etkilemez.\n"
                       "Pitch, videonun hızını/süresini değiştirmez.")
        hint4.setObjectName("hintText")
        hint4.setWordWrap(True)
        col4.addSpacing(4)
        col4.addWidget(hint4)
        col4.addStretch(1)
        cc.addLayout(col4)

        ed.addWidget(self.controls_card)

        # --- oynatma + kaydet satırı
        transport = QHBoxLayout()
        transport.setSpacing(8)
        self.btn_play = QPushButton("Oynat")
        self.btn_play.setObjectName("playBtn")
        self.btn_play.setCursor(Qt.PointingHandCursor)
        self.btn_play.setFocusPolicy(Qt.NoFocus)
        self.btn_play.setToolTip("İşlenmiş sesi başlat / duraklat (Boşluk tuşu)")
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_restart = QPushButton("Baştan")
        self.btn_restart.setCursor(Qt.PointingHandCursor)
        self.btn_restart.setFocusPolicy(Qt.NoFocus)
        self.btn_restart.setToolTip("Baştan dinle")
        self.btn_restart.clicked.connect(self._restart_from_start)
        self.cb_live = QCheckBox("Canlı önizleme")
        self.cb_live.setChecked(True)
        self.cb_live.setFocusPolicy(Qt.NoFocus)
        self.cb_live.setToolTip("Çalarken bir ayarı değiştirdiğinizde sesi anında yeniden uygular")
        self.cb_loop = QCheckBox("Döngü")
        self.cb_loop.setChecked(True)
        self.cb_loop.setFocusPolicy(Qt.NoFocus)
        self.cb_loop.setEnabled(False)
        self.cb_loop.setToolTip("Bölge seçiliyken yalnızca seçilen bölümü baştan sona tekrar oynatır")
        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setObjectName("timeText")
        self.btn_clear_region = QPushButton("Seçimi temizle")
        self.btn_clear_region.setObjectName("clearBtn")
        self.btn_clear_region.setCursor(Qt.PointingHandCursor)
        self.btn_clear_region.setFocusPolicy(Qt.NoFocus)
        self.btn_clear_region.setToolTip("Bölge seçimini kaldır, tüm sese dön (Esc)")
        self.btn_clear_region.clicked.connect(self._clear_region)
        self.btn_clear_region.setVisible(False)
        self.btn_save = QPushButton("Geliştirilmiş videoyu kaydet")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.setCursor(Qt.PointingHandCursor)
        self.btn_save.setFocusPolicy(Qt.NoFocus)
        self.btn_save.setToolTip("İşlenmiş sesi videonun kopyasına yeni ses parçası olarak ekler")
        self.btn_save.clicked.connect(self.save)

        transport.addWidget(self.btn_play)
        transport.addWidget(self.btn_restart)
        transport.addWidget(self.cb_live)
        transport.addWidget(self.cb_loop)
        transport.addWidget(self.time_label)
        transport.addWidget(self.btn_clear_region)
        transport.addStretch(1)
        transport.addWidget(self.btn_save)
        ed.addLayout(transport)

        # status bar
        self.statusBar().showMessage("Hazır")
        self.setAcceptDrops(True)

    def _section_header(self, text: str, keys: tuple[str, ...]) -> QWidget:
        row = QWidget()
        row.setObjectName("sectionRow")
        row.setFixedHeight(22)
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        lbl = QLabel(text)
        lbl.setObjectName("sectionTitle")
        btn = QPushButton("↺")
        btn.setObjectName("resetBtn")
        btn.setFixedSize(22, 20)
        btn.setFocusPolicy(Qt.NoFocus)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setToolTip("Bu bölümü varsayılan ayarlara döndür")
        btn.clicked.connect(lambda _=False, k=keys: self._reset_section(k))
        lay.addWidget(lbl)
        lay.addStretch(1)
        lay.addWidget(btn)
        return row

    def _check(self, key: str, text: str, tip: str = "") -> QCheckBox:
        cb = QCheckBox(text)
        cb.setFocusPolicy(Qt.NoFocus)
        if tip:
            cb.setToolTip(tip)
        cb.toggled.connect(self._on_ui_changed)
        self._checks[key] = cb
        return cb

    def _add_slider(self, layout: QVBoxLayout, key: str, label: str, mn: float, mx: float,
                    step: float, value: float, fmt, tip: str = "") -> SliderControl:
        sc = SliderControl(label, mn, mx, step, value, fmt, tip)
        sc.valueChanged.connect(self._on_ui_changed)
        layout.addWidget(sc)
        self._sliders[key] = sc
        return sc

    @staticmethod
    def _vsep() -> QFrame:
        sep = QFrame()
        sep.setObjectName("vsep")
        sep.setFrameShape(QFrame.NoFrame)
        return sep

    # ------------------------------------------------------------------ dosya yükleme
    def dragEnterEvent(self, event):
        md = event.mimeData()
        if md.hasUrls() and any(u.isLocalFile() for u in md.urls()):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            if url.isLocalFile():
                path = url.toLocalFile()
                if os.path.isfile(path):
                    self.load_file(path)
                    event.acceptProposedAction()
                    return
        event.ignore()

    def open_dialog(self):
        exts = ("*.mp4", "*.mov", "*.mkv", "*.webm", "*.avi", "*.m4v", "*.ts", "*.mpg", "*.mpeg",
                "*.mp3", "*.wav", "*.m4a", "*.flac", "*.ogg", "*.opus", "*.aac")
        path, _ = QFileDialog.getOpenFileName(
            self, "Video veya ses dosyası seç", self._last_dir,
            "Video ve ses dosyaları (" + " ".join(exts) + ");;Tüm dosyalar (*)")
        if path:
            self.load_file(path)

    def load_file(self, path: str):
        if self._saving:
            self.statusBar().showMessage("Kayıt sürerken başka dosya açılamaz, lütfen bekleyin...")
            return
        path = os.path.abspath(path)
        if not os.path.isfile(path):
            self.statusBar().showMessage("Dosya bulunamadı: " + path)
            return
        try:
            info = core.probe(path)
        except Exception as exc:  # noqa: BLE001
            self.drop_zone.set_loading(None)
            self.statusBar().showMessage("Dosya okunamadı")
            QMessageBox.warning(self, "Dosya açılamadı", f"{os.path.basename(path)} okunamadı.\n\n{exc}")
            return
        if not info.has_audio:
            self.drop_zone.set_loading(None)
            self.statusBar().showMessage("Ses akışı yok")
            QMessageBox.warning(self, "Ses akışı bulunamadı",
                                "Bu dosyada işlenebilecek bir ses akışı yok.")
            return

        self._last_dir = os.path.dirname(path)
        self._stop_playback_internal()
        self._cancel_render()
        self._render_timer.stop()
        self._play_when_ready = False
        self.loaded = False
        self.preview_wav = None
        self.preview_region = None
        self.region = None
        self._spec_path = None
        self.orig_env = None
        self.orig_stats = core.LoudnessStats(None, None, None, None)
        self.proc_stats = core.LoudnessStats(None, None, None, None)
        self._thumb_sec = -1
        self._thumb_file = None
        self.btn_clear_region.setVisible(False)
        self.cb_loop.setEnabled(False)

        self._stale_threads = [t for t in self._stale_threads if t.isRunning()]
        if self.load_worker is not None and self.load_worker.isRunning():
            self._stale_threads.append(self.load_worker)

        self._load_seq += 1
        seq = self._load_seq
        self.source_path = path
        self.info = info
        if self.session_dir and os.path.isdir(self.session_dir):
            shutil.rmtree(self.session_dir, ignore_errors=True)
        self.session_dir = os.path.join(self._workroot, f"session_{seq}")
        os.makedirs(self.session_dir, exist_ok=True)

        self.stack.setCurrentWidget(self.page_drop)
        self.drop_zone.set_loading(f"{os.path.basename(path)} yükleniyor...")
        self.statusBar().showMessage("Yükleniyor...")

        worker = LoadWorker(seq, path, self.session_dir, downmix=info.channels > 2)
        worker.loaded.connect(self._on_loaded)
        worker.failed.connect(self._on_load_failed)
        self.load_worker = worker
        worker.start()

    def _on_load_failed(self, seq: int, msg: str):
        if seq != self._load_seq:
            shutil.rmtree(os.path.join(self._workroot, f"session_{seq}"), ignore_errors=True)
            return
        self.drop_zone.set_loading(None)
        self.statusBar().showMessage("Yüklenemedi")
        QMessageBox.warning(self, "Yüklenemedi", msg or "Dosya işlenemedi.")

    def _on_loaded(self, seq: int, res: dict):
        if seq != self._load_seq or self.info is None:
            shutil.rmtree(os.path.join(self._workroot, f"session_{seq}"), ignore_errors=True)
            return
        self.orig_wav = res["orig_wav"]
        self.orig_env = res["env"]
        self.orig_stats = res["stats"]
        info = self.info
        self.duration = info.duration if info.duration > 0 else 0.0

        self.params = Params()
        self.region = None
        self.preview_region = None
        self.preview_wav = None
        self._loading_ui = True
        self._push_params_to_ui(self.params)
        self._loading_ui = False
        self._sync_dependent()

        self.position = 0.0
        self.waveform.set_original(self.orig_env, self.duration)
        self.waveform.set_processed(None)
        self.waveform.set_region(None)
        self.waveform.set_rendering(False)
        self._spec_path = None
        self._set_spec_pixmap(None)
        self._update_header()
        self._update_stats_labels()
        self._update_time_label()
        self.btn_clear_region.setVisible(False)
        self.cb_loop.setEnabled(False)
        self.thumb_label.setPixmap(QPixmap())
        self.thumb_label.setText("Önizleme hazırlanıyor...")
        self.drop_zone.set_loading(None)

        self.loaded = True
        self.stack.setCurrentWidget(self.scroll)
        self.scroll.verticalScrollBar().setValue(0)
        self._cleanup_old_sessions(seq)

        if info.has_video:
            self._request_thumb(0.0)
        else:
            self.thumb_label.setText("Ses dosyası\n(video akışı yok)")

        self.statusBar().showMessage("Hazır — ayarları değiştirdikçe önizleme güncellenir")
        self._schedule_render(immediate=True)

    def _cleanup_old_sessions(self, keep: int):
        try:
            for name in os.listdir(self._workroot):
                if name.startswith("session_") and name != f"session_{keep}":
                    shutil.rmtree(os.path.join(self._workroot, name), ignore_errors=True)
        except OSError:
            pass

    # ------------------------------------------------------------------ başlık / bilgi
    def _update_header(self):
        if not self.info:
            return
        name = os.path.basename(self.info.path)
        fm = QFontMetrics(self.title_label.font())
        self.title_label.setText(fm.elidedText(name, Qt.ElideMiddle, 420))
        self.title_label.setToolTip(self.info.path)
        i = self.info
        if i.has_video:
            res = f"{i.width}×{i.height}"
            fps = f"{i.fps:.0f} fps" if i.fps > 0 else ""
            meta = " · ".join(x for x in (res, fps, fmt_time(i.duration), i.audio_channels_text()) if x)
            detail = (f"Süre: {fmt_time(i.duration)}   Görüntü: {i.width}×{i.height}, {fps}\n"
                      f"Video: {i.video_codec.upper() or '—'}   Ses: {i.audio_codec.upper() or '—'}, "
                      f"{i.sample_rate / 1000:g} kHz, {i.audio_channels_text()}")
        else:
            meta = f"Ses dosyası · {fmt_time(i.duration)} · {i.audio_channels_text()}"
            detail = (f"Süre: {fmt_time(i.duration)}\n"
                      f"Ses: {i.audio_codec.upper() or '—'}, {i.sample_rate / 1000:g} kHz, "
                      f"{i.audio_channels_text()}")
        self.meta_label.setText(meta)
        self.info_label.setText(detail)
        self._populate_sr_combo(i.sample_rate)

    def _populate_sr_combo(self, orig_sr: int):
        self.cb_sr.blockSignals(True)
        self.cb_sr.clear()
        orig_txt = f"Orijinal ({orig_sr / 1000:g} kHz)" if orig_sr else "Orijinal"
        self.cb_sr.addItem(orig_txt, 0)
        for sr in (22050, 32000, 44100, 48000, 96000):
            self.cb_sr.addItem(f"{sr / 1000:g} kHz", sr)
        self.cb_sr.setCurrentIndex(0)
        self.cb_sr.blockSignals(False)

    # ------------------------------------------------------------------ parametreler
    def _read_params(self) -> Params:
        p = Params()
        p.normalize = self._checks["normalize"].isChecked()
        p.compressor = self._checks["compressor"].isChecked()
        p.limiter = self._checks["limiter"].isChecked()
        p.denoise = self._checks["denoise"].isChecked()
        p.dereverb = self._checks["dereverb"].isChecked()
        p.target_lufs = self._sliders["target_lufs"].value()
        p.gain_db = self._sliders["gain_db"].value()
        p.comp_ratio = self._sliders["comp_ratio"].value()
        p.denoise_nr = self._sliders["denoise_nr"].value()
        p.denoise_nf = self._sliders["denoise_nf"].value()
        p.dereverb_amount = self._sliders["dereverb_amount"].value()
        p.dereverb_threshold = self._sliders["dereverb_threshold"].value()
        p.bass = self._sliders["bass"].value()
        p.mid = self._sliders["mid"].value()
        p.treble = self._sliders["treble"].value()
        p.highpass = self._sliders["highpass"].value()
        p.lowpass = self._sliders["lowpass"].value()
        p.pitch = round(self._sliders["pitch"].value(), 1)
        data = self.cb_sr.currentData()
        p.sample_rate = int(data) if data else 0
        return p

    def _push_keys_to_ui(self, keys, p: Params):
        for key in keys:
            if key in self._checks:
                cb = self._checks[key]
                cb.blockSignals(True)
                cb.setChecked(bool(getattr(p, key)))
                cb.blockSignals(False)
            elif key in self._sliders:
                sc = self._sliders[key]
                sc.slider.blockSignals(True)
                sc.setValue(float(getattr(p, key)))
                sc.slider.blockSignals(False)
            elif key == "sample_rate":
                self.cb_sr.blockSignals(True)
                idx = self.cb_sr.findData(int(p.sample_rate))
                self.cb_sr.setCurrentIndex(idx if idx >= 0 else 0)
                self.cb_sr.blockSignals(False)

    def _push_params_to_ui(self, p: Params):
        self._push_keys_to_ui([k for k in self._checks] + [k for k in self._sliders],
                              p)
        self._push_keys_to_ui(["sample_rate"], p)

    def _sync_dependent(self):
        self._sliders["target_lufs"].setEnabled(self._checks["normalize"].isChecked())
        self._sliders["comp_ratio"].setEnabled(self._checks["compressor"].isChecked())
        dn = self._checks["denoise"].isChecked()
        self._sliders["denoise_nr"].setEnabled(dn)
        self._sliders["denoise_nf"].setEnabled(dn)
        drv = self._checks["dereverb"].isChecked()
        self._sliders["dereverb_amount"].setEnabled(drv)
        self._sliders["dereverb_threshold"].setEnabled(drv)

    def _on_ui_changed(self, *_args):
        if self._loading_ui:
            return
        self.params = self._read_params()
        self._sync_dependent()
        self._refresh_loudness_bar()
        if self.loaded:
            self._schedule_render()

    def _refresh_loudness_bar(self):
        target = self.params.target_lufs if self.params.normalize else None
        self.loud_bar.set_values(self.orig_stats.lufs, self.proc_stats.lufs, target)

    def _reset_section(self, keys) -> None:
        defaults = Params()
        p = self.params
        for key in keys:
            setattr(p, key, getattr(defaults, key))
        self._loading_ui = True
        self._push_keys_to_ui(keys, p)
        self._loading_ui = False
        self.params = self._read_params()
        self._sync_dependent()
        self._refresh_loudness_bar()
        if self.loaded:
            self._schedule_render()
        self.statusBar().showMessage("Bölüm varsayılan ayarlara sıfırlandı")

    def apply_preset(self, name: str | None):
        if not self.loaded:
            return
        base = Params().to_dict()
        if name:
            base.update(PRESETS[name])
        p = Params.from_dict(base)
        self._loading_ui = True
        self._push_params_to_ui(p)
        self._loading_ui = False
        self.params = p
        self._sync_dependent()
        self._refresh_loudness_bar()
        self._schedule_render()
        self.statusBar().showMessage(f"Ön ayar uygulandı: {name}" if name else "Ayarlar sıfırlandı")

    # ------------------------------------------------------------------ render / önizleme
    def _schedule_render(self, immediate: bool = False):
        if not self.loaded or self._saving:
            return
        if immediate:
            self._render_timer.stop()
            self._start_render()
        else:
            self._render_timer.start()

    def _cancel_render(self):
        worker = self.render_worker
        self.render_worker = None
        if worker is not None and worker.isRunning():
            worker.cancel()
            if not worker.wait(1500):
                self._stale_threads.append(worker)
        self.waveform.set_rendering(False)

    def _start_render(self):
        if not self.loaded or self._saving or not self.session_dir or not self.orig_wav:
            return
        self._cancel_render()
        self._gen += 1
        gen = self._gen
        want_spec = self.cb_spec.isChecked()
        out = os.path.join(self.session_dir, f"preview_{gen}.wav")
        spec = os.path.join(self.session_dir, f"spec_{gen}.png") if want_spec else None
        cache_path = os.path.join(self.session_dir, "precache.json")
        self.waveform.set_rendering(True)
        self.proc_stat.setText("İşlenmiş: hesaplanıyor...")
        if not self.playing:
            self.statusBar().showMessage("Önizleme güncelleniyor...")

        worker = RenderWorker(gen, self.orig_wav, self.params, self.info.sample_rate,
                              out, spec, region=self.region, cache_path=cache_path)
        worker.done.connect(self._on_render_done)
        worker.failed.connect(self._on_render_failed)
        self.render_worker = worker
        worker.start()

    @staticmethod
    def _safe_remove(path: str | None):
        if path and os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass

    def _invalidate_preview(self):
        old_wav, old_spec = self.preview_wav, self._spec_path
        self.preview_wav = None
        self.preview_region = None
        self.proc_stats = core.LoudnessStats(None, None, None, None)
        self._spec_path = None
        self.waveform.set_processed(None)
        self.waveform.set_rendering(False)
        self._set_spec_pixmap(None)
        self._update_stats_labels()
        self._refresh_loudness_bar()
        self._safe_remove(old_wav)
        self._safe_remove(old_spec)

    def _on_render_done(self, gen: int, res: dict):
        if self.sender() is not self.render_worker:
            self._safe_remove(res.get("wav"))
            self._safe_remove(res.get("spec"))
            return

        self.waveform.set_rendering(False)
        self._render_count += 1
        old_wav = self.preview_wav
        old_spec = self._spec_path

        self.preview_wav = res["wav"]
        self.preview_region = res.get("region")
        self.proc_stats = res["stats"]
        self._spec_path = res.get("spec")
        self.waveform.set_processed(res["env"])
        self._update_stats_labels()
        self._refresh_loudness_bar()

        if self._spec_path:
            self._set_spec_pixmap(self._spec_path)
        elif not self.cb_spec.isChecked():
            self._set_spec_pixmap(None)

        if old_wav and old_wav != self.preview_wav:
            self._safe_remove(old_wav)
        if old_spec and old_spec != self._spec_path:
            self._safe_remove(old_spec)

        if self.playing and self.cb_live.isChecked():
            self.start_playback(self._current_play_pos())
        elif self._play_when_ready:
            self._play_when_ready = False
            self.start_playback(self.position)
        elif not self.playing:
            self.statusBar().showMessage("Önizleme hazır")

    def _on_render_failed(self, gen: int, msg: str):
        if self.sender() is not self.render_worker:
            return
        self.waveform.set_rendering(False)
        self._play_when_ready = False
        self._update_stats_labels()
        self.statusBar().showMessage("İşleme hatası: " + (msg or "bilinmeyen hata")[:180].replace("\n", " "))

    def _on_spec_toggled(self, checked: bool):
        self.spec_label.setVisible(checked)
        if not self.loaded:
            return
        if checked and not self._spec_path:
            self._schedule_render()
        elif not checked:
            self._safe_remove(self._spec_path)
            self._spec_path = None

    def _set_spec_pixmap(self, path: str | None):
        if path and os.path.exists(path):
            pix = QPixmap(path)
            if not pix.isNull():
                self.spec_label.setPixmap(pix)
                return
        self.spec_label.setPixmap(QPixmap())
        self.spec_label.setText("Spektrum hazır değil" if self.cb_spec.isChecked() else "")

    def _update_stats_labels(self):
        def fmt_stats(label: str, st: core.LoudnessStats) -> str:
            if st.lufs is None:
                return f"{label}: ölçülemedi (sessiz olabilir)"
            tp = f" · tepe {st.true_peak:.1f} dBTP" if st.true_peak is not None else ""
            return f"{label}: {st.lufs:.1f} LUFS{tp}"

        in_region = self.region is not None
        self.orig_stat.setText(fmt_stats("Orijinal (tüm ses)" if in_region else "Orijinal",
                                         self.orig_stats))
        if self.preview_wav is None:
            self.proc_stat.setText("İşlenmiş (bölge): —" if in_region else "İşlenmiş: —")
        else:
            self.proc_stat.setText(fmt_stats("İşlenmiş (bölge)" if in_region else "İşlenmiş",
                                             self.proc_stats))
        self.orig_stat.setToolTip(
            f"Entegre yükseklik: {self.orig_stats.lufs} LUFS\nTrue peak: {self.orig_stats.true_peak} dBTP\n"
            f"Loudness range: {self.orig_stats.lra} LU")
        self.proc_stat.setToolTip(
            f"Entegre yükseklik: {self.proc_stats.lufs} LUFS\nTrue peak: {self.proc_stats.true_peak} dBTP\n"
            f"Loudness range: {self.proc_stats.lra} LU")

        warn = ""
        if self.preview_wav is not None and self.proc_stats.true_peak is not None and self.proc_stats.true_peak > -0.05:
            warn = (f"Kırpılma riski: işlenmiş tepe {self.proc_stats.true_peak:+.1f} dBTP. "
                    "Limiter'ı açın veya kazancı düşürün.")
        elif self.orig_stats.true_peak is not None and self.orig_stats.true_peak > 0.0:
            warn = (f"Kaynak sesin kendisi kırpılmış görünüyor ({self.orig_stats.true_peak:+.1f} dBTP); "
                    "kırpılan kısım geri getirilemez.")
        self.clip_label.setText(warn)
        self.clip_label.setVisible(bool(warn))

    # ------------------------------------------------------------------ konum / bölge
    def _set_position(self, t: float, request_thumb: bool = True):
        if self.duration <= 0:
            return
        t = max(0.0, min(self.duration, float(t)))
        self.position = t
        self.waveform.set_position(t)
        self._update_time_label()
        if request_thumb and self.loaded and self.info and self.info.has_video:
            if int(t) != self._thumb_sec:
                self._thumb_sec = int(t)
                self._request_thumb(t)

    def _set_region(self, region: tuple[float, float] | None, schedule: bool = True):
        if not self.loaded:
            return
        was_playing = self.playing
        if was_playing:
            self.pause_playback()
        self._render_timer.stop()
        self._cancel_render()
        self.region = region
        self.waveform.set_region(region)
        self._invalidate_preview()
        self.btn_clear_region.setVisible(region is not None)
        self.cb_loop.setEnabled(region is not None)
        if region is not None:
            self._set_position(region[0])
            self.statusBar().showMessage(
                f"Bölge seçildi: {fmt_time(region[0])} – {fmt_time(region[1])} "
                f"({region[1] - region[0]:.1f} sn) — ayarlar bu bölge için önizleniyor, "
                "kayıtta tüm sese uygulanır")
            if was_playing:
                self._play_when_ready = True
        else:
            self._play_when_ready = False
            if schedule:
                self.statusBar().showMessage("Bölge seçimi temizlendi — tüm ses için önizleme güncelleniyor")
        if schedule and not self._saving:
            self._schedule_render(immediate=True)

    def _clear_region(self):
        if not self.loaded or self.region is None:
            return
        self._set_region(None, schedule=True)

    def _on_space_shortcut(self):
        if not self.loaded or self._saving:
            return
        self.toggle_play()

    def _on_escape_shortcut(self):
        if self.loaded and self.region is not None and not self._saving:
            self._clear_region()

    def _on_wave_click(self, frac: float):
        if not self.loaded or self._saving:
            return
        if self.playing:
            self.pause_playback()
            return
        t = max(0.0, min(self.duration, frac * self.duration))
        if self.region is not None and not (self.region[0] - 1e-6 <= t <= self.region[1] + 1e-6):
            self._set_region(None, schedule=True)
        self._set_position(t)

    def _on_wave_double_click(self, frac: float):
        if not self.loaded or self._saving:
            return
        t = max(0.0, min(self.duration, frac * self.duration))
        if self.region is not None and not (self.region[0] - 1e-6 <= t <= self.region[1] + 1e-6):
            self._set_region(None, schedule=True)
        self._set_position(t)
        self.start_playback(t)

    def _on_region_selected(self, t0: float, t1: float):
        if not self.loaded or self._saving:
            return
        a = max(0.0, min(self.duration, min(t0, t1)))
        b = max(0.0, min(self.duration, max(t0, t1)))
        if b - a < 0.05:
            return
        self._set_region((a, b), schedule=True)

    # ------------------------------------------------------------------ oynatma
    def _update_time_label(self):
        self.time_label.setText(f"{fmt_time(self.position)} / {fmt_time(self.duration)}")

    def _preview_range(self) -> tuple[float, float]:
        if self.preview_region is not None:
            return self.preview_region
        return (0.0, self.duration)

    def _current_play_pos(self) -> float:
        if self.playing and self.player_proc is not None:
            return min(self.play_end, self.play_start_pos + (time.monotonic() - self.play_t0))
        return self.position

    def _terminate_player(self):
        proc = self.player_proc
        self.player_proc = None
        if proc is not None:
            if proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=0.5)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
            if proc.stderr is not None:
                try:
                    proc.stderr.close()
                except Exception:
                    pass

    def _stop_playback_internal(self):
        self._terminate_player()
        self.playing = False
        self._play_timer.stop()
        self.btn_play.setText("Oynat")

    def toggle_play(self):
        if not self.loaded:
            return
        if self.playing:
            self.pause_playback()
        else:
            self.start_playback(self.position)

    def _restart_from_start(self):
        if not self.loaded:
            return
        r0 = self._preview_range()[0]
        self.start_playback(r0)

    def start_playback(self, pos: float | None = None):
        if not self.loaded:
            return
        if not self.preview_wav or not os.path.exists(self.preview_wav):
            self._play_when_ready = True
            self.statusBar().showMessage("Ses hazırlanıyor, hazır olunca oynatılacak...")
            return
        if not core.has_tool(core.FFPLAY):
            self.statusBar().showMessage("ffplay bulunamadı. Kurulum: sudo apt install ffmpeg")
            return
        r0, r1 = self._preview_range()
        if r1 <= r0:
            r1 = max(self.duration, r0 + 0.01)
        if pos is None:
            pos = self.position
        pos = max(r0, min(r1, float(pos)))
        if pos >= r1 - 0.02:
            pos = r0
        local = pos - r0

        self._terminate_player()
        self.play_start_pos = pos
        self.play_end = r1
        self.play_t0 = time.monotonic()
        try:
            self.player_proc = subprocess.Popen(
                [core.binary_path(core.FFPLAY), "-nodisp", "-autoexit", "-loglevel", "error",
                 "-ss", f"{local:.3f}", self.preview_wav],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                **core._no_window_kwargs())
        except OSError as exc:
            self.playing = False
            self.statusBar().showMessage(f"Oynatma başlatılamadı: {exc}")
            return

        self.playing = True
        self.position = pos
        self._play_timer.start(50)
        self.btn_play.setText("Duraklat")
        self.waveform.set_position(pos)
        self._update_time_label()
        if self.region is not None:
            self.statusBar().showMessage("Bölge dinleniyor — tıklama/Boşluk duraklatır, sürükleme yeni bölge seçer")
        else:
            self.statusBar().showMessage("Dinleniyor — dalga formuna tıklayarak konum değiştirebilirsiniz")

    def pause_playback(self):
        if not self.playing:
            return
        pos = self._current_play_pos()
        self._terminate_player()
        self.playing = False
        self._play_timer.stop()
        self.btn_play.setText("Oynat")
        self.position = max(0.0, min(self.duration, pos))
        self.waveform.set_position(self.position)
        self._update_time_label()
        self.statusBar().showMessage("Duraklatıldı")

    def _on_play_tick(self):
        if not self.playing:
            return
        proc = self.player_proc
        elapsed = time.monotonic() - self.play_t0
        pos = self.play_start_pos + elapsed
        loop = bool(self.region is not None and self.cb_loop.isChecked())
        reached_end = pos >= self.play_end
        proc_ended = proc is None or proc.poll() is not None

        if reached_end or proc_ended:
            if loop and self.region is not None:
                self.start_playback(self.region[0])
                return
            rc = proc.returncode if proc is not None else 0
            err = ""
            if rc != 0 and proc is not None and proc.stderr is not None:
                try:
                    err = proc.stderr.read().decode("utf-8", "replace").strip()
                except Exception:
                    err = ""
            self._terminate_player()
            self.playing = False
            self._play_timer.stop()
            self.btn_play.setText("Oynat")
            if reached_end or rc == 0:
                self.position = max(0.0, min(self.duration, self.play_end))
            else:
                self.position = max(0.0, min(self.duration, pos))
            self.waveform.set_position(self.position)
            self._update_time_label()
            if err:
                self.statusBar().showMessage("Oynatma hatası: " + err.replace("\n", " ")[:160])
            else:
                self.statusBar().showMessage("Önizleme hazır")
            return

        self.position = max(0.0, min(self.duration, pos))
        self.waveform.set_position(self.position)
        self._update_time_label()
        if self.info and self.info.has_video:
            sec = int(self.position)
            if sec != self._thumb_sec:
                self._thumb_sec = sec
                self._request_thumb(self.position)

    # ------------------------------------------------------------------ küçük görüntü önizlemesi
    def _request_thumb(self, t: float):
        if not self.loaded or not self.info or not self.info.has_video or not self.session_dir:
            return
        prev = self._thumb_proc
        if prev is not None and prev.state() != QProcess.NotRunning:
            prev.kill()
            prev.waitForFinished(150)
        self._thumb_seq += 1
        seq = self._thumb_seq
        out = os.path.join(self.session_dir, f"thumb_{seq}.jpg")
        proc = QProcess(self)
        self._thumb_proc = proc
        if os.name == "nt":
            def _hide_console(proc_args):
                proc_args.flags |= core.CREATE_NO_WINDOW
            proc.setCreateProcessArgumentsModifier(_hide_console)
        proc.finished.connect(lambda code, status, s=seq, o=out: self._on_thumb_finished(s, o))
        proc.start(core.binary_path(core.FFMPEG),
                   ["-y", "-hide_banner", "-nostdin", "-loglevel", "error",
                    "-ss", f"{max(0.0, t):.3f}", "-i", self.source_path,
                    "-frames:v", "1", "-vf", "scale=640:-2:flags=lanczos",
                    "-q:v", "3", out])

    def _on_thumb_finished(self, seq: int, out: str):
        if seq != self._thumb_seq:
            self._safe_remove(out)
            return
        pix = QPixmap(out)
        if pix.isNull():
            self._safe_remove(out)
            return
        old = self._thumb_file
        self._thumb_file = out
        if old and old != out:
            self._safe_remove(old)
        self.thumb_label.setPixmap(pix.scaled(self.thumb_label.size(), Qt.KeepAspectRatio,
                                              Qt.SmoothTransformation))

    # ------------------------------------------------------------------ kaydetme
    def _set_editor_enabled(self, enabled: bool):
        for w in (self.controls_card, self.btn_play, self.btn_restart, self.cb_live,
                  self.cb_spec, self.waveform, self.btn_open):
            w.setEnabled(enabled)
        if enabled and self.region is None:
            self.cb_loop.setEnabled(False)
        self.btn_save.setEnabled(enabled)

    def save(self):
        if not self.loaded or self._saving or not self.info:
            return
        default = core.default_output_path(self.info.path, self.info.has_video)
        flt = ("MP4 videosu (*.mp4);;MOV videosu (*.mov);;Tüm dosyalar (*)" if self.info.has_video
               else "M4A ses dosyası (*.m4a);;Tüm dosyalar (*)")
        path, _ = QFileDialog.getSaveFileName(self, "Geliştirilmiş dosyayı kaydet", default, flt)
        if not path:
            return
        ext = os.path.splitext(path)[1].lower()
        allowed = (".mp4", ".mov", ".m4v") if self.info.has_video else (".m4a", ".mp4", ".mov")
        if ext not in allowed:
            path = path + (".mp4" if self.info.has_video else ".m4a")
        if os.path.abspath(path) == os.path.abspath(self.info.path):
            QMessageBox.warning(self, "Kaydedilemez",
                                "Kaynak dosyanın üzerine yazılamaz.\nLütfen farklı bir ad seçin.")
            return

        self._render_timer.stop()
        self._cancel_render()
        self._stop_playback_internal()
        self._play_when_ready = False

        self._saving = True
        self._set_editor_enabled(False)
        self.btn_save.setText("Kaydediliyor...")
        self.statusBar().showMessage("Hazırlanıyor...")

        worker = SaveWorker(self.info.path, self.orig_wav, self.params, self.info.sample_rate,
                            self.session_dir, path, self.info.has_video)
        worker.status.connect(self.statusBar().showMessage)
        worker.done.connect(self._on_save_done)
        worker.failed.connect(self._on_save_failed)
        self.save_worker = worker
        worker.start()

    def _finish_save_state(self):
        worker = self.save_worker
        if worker is not None and worker.isRunning():
            worker.wait(1500)
        self._saving = False
        self.save_worker = None
        self._set_editor_enabled(True)
        self.btn_save.setText("Geliştirilmiş videoyu kaydet")

    def _on_save_done(self, path: str):
        if self.sender() is not self.save_worker:
            return
        self._finish_save_state()
        self.statusBar().showMessage("Kaydedildi: " + path)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Information)
        box.setWindowTitle("Kayıt tamamlandı")
        box.setText("Geliştirilmiş dosya kaydedildi.")
        box.setInformativeText(path)
        box.setTextInteractionFlags(Qt.TextSelectableByMouse)
        open_btn = box.addButton("Klasörü aç", QMessageBox.ActionRole)
        open_btn.setFocusPolicy(Qt.NoFocus)
        ok_btn = box.addButton("Tamam", QMessageBox.AcceptRole)
        ok_btn.setFocusPolicy(Qt.NoFocus)
        box.setDefaultButton(ok_btn)
        box.exec_()
        if box.clickedButton() is open_btn:
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(path)))
        if self.loaded:
            self._schedule_render(immediate=True)

    def _on_save_failed(self, msg: str):
        if self.sender() is not self.save_worker:
            return
        self._finish_save_state()
        self.statusBar().showMessage("Kaydedilemedi")
        QMessageBox.warning(self, "Kaydedilemedi",
                            "Dosya kaydedilirken bir hata oluştu:\n\n" + (msg or "bilinmeyen hata"))
        if self.loaded:
            self._schedule_render(immediate=True)

    # ------------------------------------------------------------------ kapanış
    def closeEvent(self, event):
        if self._saving:
            self.statusBar().showMessage("Kayıt tamamlanmadan pencere kapatılamaz, lütfen bekleyin...")
            event.ignore()
            return
        self._render_timer.stop()
        self._stop_playback_internal()
        self._cancel_render()
        for worker in [self.load_worker, *self._stale_threads]:
            if worker is not None and worker.isRunning():
                worker.wait(2000)
        self._stale_threads.clear()
        proc = self._thumb_proc
        if proc is not None and proc.state() != QProcess.NotRunning:
            proc.kill()
            proc.waitForFinished(200)
        shutil.rmtree(self._workroot, ignore_errors=True)
        super().closeEvent(event)
