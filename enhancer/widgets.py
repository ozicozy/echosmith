"""Özel PyQt5 bileşenleri: dalga formu, ses yüksekliği çubuğu, sürükle-bırak alanı, slider satırı."""
from __future__ import annotations

import math
from typing import Callable, Optional

import numpy as np
from PyQt5.QtCore import Qt, QRectF, QPointF, pyqtSignal
from PyQt5.QtGui import (QPainter, QColor, QLinearGradient, QPainterPath, QPen, QFont,
                         QFontMetrics, QBrush)
from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QLabel, QSlider, QSizePolicy)

ACCENT = QColor("#34d399")
ACCENT_DIM = QColor("#10b981")
ORIG_COLOR = QColor(148, 163, 184)


def fmt_time(seconds: float) -> str:
    if seconds is None or not math.isfinite(seconds):
        return "00:00"
    seconds = max(0.0, seconds)
    total = int(seconds)
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def _nice_step(duration: float, target_ticks: int = 8) -> float:
    if duration <= 0:
        return 1.0
    raw = duration / max(1, target_ticks)
    candidates = [0.25, 0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 900, 1800, 3600]
    for c in candidates:
        if c >= raw:
            return float(c)
    return 3600.0


class WaveformWidget(QWidget):
    clicked = pyqtSignal(float)              # tek tıklama: 0..1 oranı (oynarken duraklat, dururken konum)
    doubleClicked = pyqtSignal(float)        # çift tıklama: 0..1 oranı (oynat)
    regionSelected = pyqtSignal(float, float)  # sürükleyerek seçilen bölge (saniye)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMouseTracking(True)
        self.setCursor(Qt.CrossCursor)

        self._orig_peaks: Optional[np.ndarray] = None
        self._orig_rms: Optional[np.ndarray] = None
        self._proc_peaks: Optional[np.ndarray] = None
        self._proc_rms: Optional[np.ndarray] = None
        self.duration = 0.0
        self.position = 0.0
        self.rendering = False
        self.region: Optional[tuple[float, float]] = None   # seçili bölge (başlangıç, bitiş) sn
        self._drag_sel: Optional[tuple[float, float]] = None
        self._press_x: Optional[float] = None
        self._press_sec: float = 0.0
        self._drag_mode: Optional[str] = None
        self._suppress_release = False
        self._hover_x: Optional[float] = None

    # ---- veri ----
    def set_original(self, env: Optional[dict], duration: float):
        if env:
            self._orig_peaks = np.asarray(env["peaks"], dtype=np.float32)
            self._orig_rms = np.asarray(env["rms"], dtype=np.float32)
        else:
            self._orig_peaks = self._orig_rms = None
        self.duration = float(duration or 0.0)
        self.position = 0.0
        self.region = None
        self._drag_sel = None
        self.setCursor(Qt.CrossCursor if self._orig_peaks is not None else Qt.ArrowCursor)
        self.update()

    def set_processed(self, env: Optional[dict]):
        """İşlenmiş zarf: bölge seçiliyse yalnızca bölgeye ait zarf verilir."""
        if env:
            self._proc_peaks = np.asarray(env["peaks"], dtype=np.float32)
            self._proc_rms = np.asarray(env["rms"], dtype=np.float32)
        else:
            self._proc_peaks = self._proc_rms = None
        self.update()

    def set_region(self, region: Optional[tuple[float, float]]):
        self.region = region
        self._drag_sel = None
        self.update()

    def set_position(self, seconds: float):
        self.position = max(0.0, min(self.duration, float(seconds))) if self.duration else 0.0
        self.update()

    def set_rendering(self, flag: bool):
        self.rendering = flag
        self.update()

    # ---- geometri ----
    def _plot_rect(self) -> QRectF:
        w, h = self.width(), self.height()
        return QRectF(46.0, 14.0, max(10.0, w - 46.0 - 14.0), max(10.0, h - 14.0 - 24.0))

    def _x_to_frac(self, x: float) -> float:
        plot = self._plot_rect()
        return max(0.0, min(1.0, (x - plot.left()) / plot.width()))

    def _clamped_x(self, x: float) -> float:
        plot = self._plot_rect()
        return min(max(float(x), plot.left()), plot.right())

    def _sec_to_x(self, t: float, plot: QRectF) -> float:
        if self.duration <= 0:
            return plot.left()
        return plot.left() + max(0.0, min(1.0, t / self.duration)) * plot.width()

    # ---- çizim ----
    @staticmethod
    def _columns(peaks: np.ndarray, plot_w: int) -> np.ndarray:
        n = peaks.size
        if n == 0 or plot_w <= 0:
            return np.zeros(0, dtype=np.float32)
        cols = np.zeros(plot_w, dtype=np.float32)
        edges = np.linspace(0, n, plot_w + 1).astype(np.int64)
        for i in range(plot_w):
            a, b = int(edges[i]), int(edges[i + 1])
            if b > a:
                cols[i] = float(peaks[a:b].max())
            elif a < n:
                cols[i] = float(peaks[a])
        return cols

    def _polygon(self, cols: np.ndarray, plot: QRectF, x_left: Optional[float] = None,
                 x_right: Optional[float] = None) -> QPainterPath:
        mid = plot.center().y()
        half = plot.height() / 2.0
        path = QPainterPath()
        n = cols.size
        if n == 0:
            return path
        xl = plot.left() if x_left is None else x_left
        xr = plot.right() if x_right is None else x_right
        span = max(1.0, xr - xl)
        top: list[QPointF] = []
        bottom: list[QPointF] = []
        for i in range(n):
            x = xl + (i + 0.5) * span / n
            amp = min(0.98, float(cols[i]))
            top.append(QPointF(x, mid - amp * half))
            bottom.append(QPointF(x, mid + amp * half))
        path.moveTo(xl, mid - float(cols[0]) * half)
        for pt in top:
            path.lineTo(pt)
        path.lineTo(xr, mid - float(cols[-1]) * half)
        path.lineTo(xr, mid + float(cols[-1]) * half)
        for pt in reversed(bottom):
            path.lineTo(pt)
        path.lineTo(xl, mid + float(cols[0]) * half)
        path.closeSubpath()
        return path

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)

        bg = QLinearGradient(0, rect.top(), 0, rect.bottom())
        bg.setColorAt(0.0, QColor("#131924"))
        bg.setColorAt(1.0, QColor("#0c1017"))
        p.setBrush(QBrush(bg))
        p.setPen(QPen(QColor("#222b3a"), 1))
        p.drawRoundedRect(rect, 12, 12)

        plot = self._plot_rect()
        mid = plot.center().y()
        half = plot.height() / 2.0

        # dB ızgara çizgileri
        grid_font = QFont(self.font())
        grid_font.setPointSizeF(max(7.0, grid_font.pointSizeF() - 2.0))
        p.setFont(grid_font)
        for db, label in ((0, "0"), (-6, "-6"), (-12, "-12"), (-24, "-24"), (-48, "-48")):
            off = (10 ** (db / 20.0)) * half
            pen = QPen(QColor("#1d2634"), 1)
            if db == -24:
                pen.setStyle(Qt.DashLine)
            p.setPen(pen)
            p.drawLine(QPointF(plot.left(), mid - off), QPointF(plot.right(), mid - off))
            p.drawLine(QPointF(plot.left(), mid + off), QPointF(plot.right(), mid + off))
            p.setPen(QColor("#5b667c"))
            fm = QFontMetrics(grid_font)
            tw = fm.horizontalAdvance(label)
            p.drawText(QPointF(plot.left() - tw - 6, mid - off + fm.ascent() / 2 - 1), label)
        p.setPen(QPen(QColor("#2a3444"), 1))
        p.drawLine(QPointF(plot.left(), mid), QPointF(plot.right(), mid))

        if self._orig_peaks is None or self._orig_peaks.size == 0:
            p.setPen(QColor("#5b667c"))
            f = QFont(self.font())
            f.setPointSizeF(f.pointSizeF() + 1.0)
            p.setFont(f)
            p.drawText(rect, Qt.AlignCenter, "Ses dalga formu burada görünecek")
            self._draw_border(p, rect)
            return

        plot_w = max(2, int(plot.width()))
        dur = self.duration

        # zaman çizelgesi
        p.setFont(grid_font)
        if dur > 0:
            step = _nice_step(dur, max(4, min(10, plot_w // 110)))
            t = 0.0
            fm = QFontMetrics(grid_font)
            while t <= dur + 1e-6:
                x = plot.left() + plot.width() * (t / dur)
                p.setPen(QPen(QColor("#2a3444"), 1))
                p.drawLine(QPointF(x, plot.bottom()), QPointF(x, plot.bottom() + 4))
                label = fmt_time(t)
                p.setPen(QColor("#6b768c"))
                p.drawText(QPointF(x + 4, plot.bottom() + 6 + fm.ascent()), label)
                t += step

        # orijinal zarf (arka plan)
        orig_cols = self._columns(self._orig_peaks, plot_w)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(ORIG_COLOR.red(), ORIG_COLOR.green(), ORIG_COLOR.blue(), 46))
        p.drawPath(self._polygon(orig_cols, plot))
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(ORIG_COLOR.red(), ORIG_COLOR.green(), ORIG_COLOR.blue(), 110), 1.0))
        p.drawPath(self._polygon(orig_cols, plot))

        # bölge (seçili ya da sürükleniyor)
        active_sel = self.region
        live = False
        if self._drag_sel is not None and dur > 0:
            active_sel = self._drag_sel
            live = True

        if active_sel is not None and dur > 0:
            sx0 = self._sec_to_x(active_sel[0], plot)
            sx1 = self._sec_to_x(active_sel[1], plot)
            # bölge dışını karart
            dim = QColor(8, 11, 17, 165)
            p.setPen(Qt.NoPen)
            p.setBrush(dim)
            p.drawRect(QRectF(plot.left(), plot.top(), max(0.0, sx0 - plot.left()), plot.height()))
            p.drawRect(QRectF(sx1, plot.top(), max(0.0, plot.right() - sx1), plot.height()))
            # bölge içi hafif vurgu
            p.setBrush(QColor(52, 211, 153, 16 if not live else 28))
            p.drawRect(QRectF(sx0, plot.top(), max(0.0, sx1 - sx0), plot.height()))
            # sınır çizgileri ve tutamaçlar
            pen = QPen(QColor("#34d399") if not live else QColor("#fbbf24"), 1.6,
                       Qt.DashLine if live else Qt.SolidLine)
            p.setPen(pen)
            p.drawLine(QPointF(sx0, plot.top()), QPointF(sx0, plot.bottom()))
            p.drawLine(QPointF(sx1, plot.top()), QPointF(sx1, plot.bottom()))
            p.setPen(Qt.NoPen)
            p.setBrush(QPen(pen).color())
            p.drawRoundedRect(QRectF(sx0 - 2.5, plot.top() - 3, 5, 13), 2, 2)
            p.drawRoundedRect(QRectF(sx1 - 2.5, plot.top() - 3, 5, 13), 2, 2)
            # bölge etiketi
            p.setFont(grid_font)
            label = f"Seçim  {fmt_time(active_sel[0])} – {fmt_time(active_sel[1])}  ·  {active_sel[1] - active_sel[0]:.1f} sn"
            if not live:
                label += "   (Esc: temizle)"
            fm = QFontMetrics(grid_font)
            tw = fm.horizontalAdvance(label) + 16
            lx = min(max(sx0 + 6, plot.left() + 4), plot.right() - tw - 2)
            box = QRectF(lx, plot.top() + 4, tw, fm.height() + 6)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(12, 20, 18, 225))
            p.drawRoundedRect(box, 6, 6)
            p.setPen(QColor("#fbbf24") if live else QColor("#6ee7b7"))
            p.drawText(box, Qt.AlignCenter, label)

        # işlenmiş zarf (bölge varsa yalnızca bölge aralığına çizilir)
        if self._proc_peaks is not None and self._proc_peaks.size:
            if self.region is not None and dur > 0 and self._drag_sel is None:
                rx0 = self._sec_to_x(self.region[0], plot)
                rx1 = self._sec_to_x(self.region[1], plot)
            else:
                rx0, rx1 = plot.left(), plot.right()
            proc_w = max(2, int(rx1 - rx0))
            proc_cols = self._columns(self._proc_peaks, proc_w)
            grad = QLinearGradient(0, plot.top(), 0, plot.bottom())
            grad.setColorAt(0.0, QColor(52, 211, 153, 235))
            grad.setColorAt(0.5, QColor(16, 185, 129, 200))
            grad.setColorAt(1.0, QColor(52, 211, 153, 235))
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(grad))
            p.drawPath(self._polygon(proc_cols, plot, rx0, rx1))
            p.setPen(QPen(QColor(167, 243, 208, 200), 1.0))
            p.drawPath(self._polygon(proc_cols, plot, rx0, rx1))

            if self._proc_rms is not None and self._proc_rms.size:
                rms_cols = self._columns(self._proc_rms, proc_w)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(6, 78, 59, 150))
                p.drawPath(self._polygon(rms_cols, plot, rx0, rx1))

        # oynatma konumu
        if dur > 0:
            frac = max(0.0, min(1.0, self.position / dur))
            x = plot.left() + frac * plot.width()
            p.fillRect(QRectF(plot.left(), plot.top(), x - plot.left(), plot.height()),
                       QColor(255, 255, 255, 10))
            p.setPen(QPen(QColor("#f8fafc"), 1.6))
            p.drawLine(QPointF(x, plot.top() - 4), QPointF(x, plot.bottom() + 2))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#f8fafc"))
            tri = QPainterPath()
            tri.moveTo(x - 5, plot.top() - 6)
            tri.lineTo(x + 5, plot.top() - 6)
            tri.lineTo(x, plot.top() + 1)
            tri.closeSubpath()
            p.drawPath(tri)

        # fare üzerindeyken zaman ipucu
        if self._hover_x is not None and self._drag_mode is None and dur > 0:
            hx = min(max(self._hover_x, plot.left()), plot.right())
            p.setPen(QPen(QColor(255, 255, 255, 55), 1, Qt.DashLine))
            p.drawLine(QPointF(hx, plot.top()), QPointF(hx, plot.bottom()))
            t = (hx - plot.left()) / plot.width() * dur
            label = fmt_time(t)
            fm = QFontMetrics(grid_font)
            tw = fm.horizontalAdvance(label) + 12
            bx = min(max(hx - tw / 2, plot.left()), plot.right() - tw)
            box = QRectF(bx, plot.top() + 2, tw, fm.height() + 6)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(15, 20, 28, 225))
            p.drawRoundedRect(box, 5, 5)
            p.setPen(QColor("#e5e9f0"))
            p.drawText(box, Qt.AlignCenter, label)

        # "işleniyor" rozeti
        if self.rendering:
            p.setFont(grid_font)
            label = "güncelleniyor..."
            fm = QFontMetrics(grid_font)
            tw = fm.horizontalAdvance(label) + 16
            box = QRectF(plot.right() - tw - 4, plot.bottom() - fm.height() - 10, tw, fm.height() + 6)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(15, 20, 28, 215))
            p.drawRoundedRect(box, 6, 6)
            p.setPen(QColor("#fbbf24"))
            p.drawText(box, Qt.AlignCenter, label)

        # kullanım ipucu (seçim yokken, sol alt)
        if self.region is None and not self.rendering:
            p.setFont(grid_font)
            hint = "Sürükle: bölge seç · Çift tık: oynat · Tık: duraklat/konum · Boşluk: oynat-duraklat"
            fm = QFontMetrics(grid_font)
            p.setPen(QColor(120, 132, 152, 170))
            p.drawText(QPointF(plot.left() + 6, plot.bottom() - 4), hint)

        self._draw_border(p, rect)
        p.end()

    @staticmethod
    def _draw_border(p: QPainter, rect: QRectF):
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#222b3a"), 1))
        p.drawRoundedRect(rect, 12, 12)

    # ---- fare ----
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self._orig_peaks is not None and self.duration > 0:
            self._press_x = float(event.x())
            self._press_sec = self._x_to_frac(event.x()) * self.duration
            self._drag_mode = None
            self._drag_sel = None
            self._suppress_release = False
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._orig_peaks is not None:
            self._hover_x = event.x()
        if (self._press_x is not None and (event.buttons() & Qt.LeftButton)
                and self._orig_peaks is not None and self.duration > 0):
            if self._drag_mode is None and abs(event.x() - self._press_x) >= 4:
                self._drag_mode = "region"
            if self._drag_mode == "region":
                t = self._x_to_frac(self._clamped_x(event.x())) * self.duration
                self._drag_sel = (min(self._press_sec, t), max(self._press_sec, t))
                self.update()
                event.accept()
                return
        self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._press_x is not None:
            suppress = self._suppress_release
            self._suppress_release = False
            mode = self._drag_mode
            drag_sel = self._drag_sel
            press_sec = self._press_sec
            self._press_x = None
            self._drag_mode = None
            self._drag_sel = None
            if not suppress:
                if mode == "region" and drag_sel is not None:
                    a, b = drag_sel
                    if b - a >= 0.05 and self.duration > 0:
                        self.regionSelected.emit(a, b)
                    else:
                        self.clicked.emit(press_sec / self.duration if self.duration else 0.0)
                else:
                    self.clicked.emit(press_sec / self.duration if self.duration else 0.0)
            self.update()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self._orig_peaks is not None and self.duration > 0:
            # ilk tıklamanın bırakma olayı zaten işlendi; ikinci bırakmayı yoksay
            self._suppress_release = True
            self._press_x = None
            self._drag_mode = None
            self._drag_sel = None
            self.doubleClicked.emit(self._x_to_frac(event.x()))
            self.update()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def leaveEvent(self, event):
        self._hover_x = None
        self.update()
        super().leaveEvent(event)


class LoudnessBar(QWidget):
    """Orijinal ve işlenmiş sesin LUFS değerlerini karşılaştıran kompakt ölçek."""

    SCALE_MIN = -40.0
    SCALE_MAX = 0.0

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(66)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.orig_lufs: Optional[float] = None
        self.proc_lufs: Optional[float] = None
        self.target_lufs: Optional[float] = None

    def set_values(self, orig: Optional[float], proc: Optional[float], target: Optional[float]):
        self.orig_lufs = orig
        self.proc_lufs = proc
        self.target_lufs = target
        self.update()

    def _x(self, lufs: float, left: float, width: float) -> float:
        frac = (lufs - self.SCALE_MIN) / (self.SCALE_MAX - self.SCALE_MIN)
        frac = max(0.0, min(1.0, frac))
        return left + frac * width

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        left, width = 8.0, max(10.0, w - 16.0)
        track_y, track_h = 26.0, 10.0

        grad = QLinearGradient(left, 0, left + width, 0)
        grad.setColorAt(0.00, QColor("#1e3a5f"))
        grad.setColorAt(0.45, QColor("#0e7490"))
        grad.setColorAt(0.62, QColor("#059669"))
        grad.setColorAt(0.82, QColor("#d97706"))
        grad.setColorAt(1.00, QColor("#dc2626"))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(grad))
        p.drawRoundedRect(QRectF(left, track_y, width, track_h), 5, 5)

        font = QFont(self.font())
        font.setPointSizeF(max(7.0, font.pointSizeF() - 2.0))
        p.setFont(font)
        fm = QFontMetrics(font)
        for val, label in ((-40, "-40"), (-30, "-30"), (-23, "-23"), (-16, "-16"), (-9, "-9"), (0, "0 LUFS")):
            x = self._x(val, left, width)
            p.setPen(QPen(QColor("#3a465c"), 1))
            p.drawLine(QPointF(x, track_y + track_h), QPointF(x, track_y + track_h + 3))
            tw = fm.horizontalAdvance(label)
            tx = min(max(x - tw / 2, 0), w - tw)
            p.setPen(QColor("#6b768c"))
            p.drawText(QPointF(tx, track_y + track_h + 5 + fm.ascent()), label)

        # hedef çizgisi
        if self.target_lufs is not None:
            x = self._x(self.target_lufs, left, width)
            pen = QPen(QColor("#fbbf24"), 1.4, Qt.DashLine)
            p.setPen(pen)
            p.drawLine(QPointF(x, track_y - 6), QPointF(x, track_y + track_h + 2))
            p.setPen(QColor("#fbbf24"))
            p.drawText(QPointF(min(max(x + 3, 0), w - 36), track_y - 5), "hedef")

        markers = []
        if self.orig_lufs is not None:
            markers.append((self.orig_lufs, QColor("#94a3b8"), 1.0))
        if self.proc_lufs is not None:
            markers.append((self.proc_lufs, QColor("#34d399"), 2.2))
        for lufs, color, mw in markers:
            x = self._x(lufs, left, width)
            p.setPen(QPen(QColor("#0c1017"), 1))
            p.setBrush(color)
            p.drawRoundedRect(QRectF(x - mw / 2, track_y - 4, mw, track_h + 8), 2, 2)
        p.end()


class DropZone(QWidget):
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(360)
        self._hover = False
        self.loading_text: Optional[str] = None

    def set_loading(self, text: Optional[str]):
        self.loading_text = text
        self.update()

    def enterEvent(self, event):
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.loading_text is None:
            self.clicked.emit()
        super().mousePressEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        p.setBrush(QColor("#111722") if not self._hover else QColor("#132029"))
        pen = QPen(QColor("#2c3a50") if not self._hover else QColor("#34d399"), 2)
        pen.setStyle(Qt.DashLine)
        pen.setDashPattern([6, 4])
        p.setPen(pen)
        p.drawRoundedRect(rect, 18, 18)

        cx, cy = rect.center().x(), rect.center().y()

        if self.loading_text:
            f = QFont(self.font())
            f.setPointSizeF(f.pointSizeF() + 3)
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor("#e5e9f0"))
            p.drawText(QRectF(rect.left(), cy - 40, rect.width(), 40), Qt.AlignCenter, self.loading_text)
            f2 = QFont(self.font())
            p.setFont(f2)
            p.setPen(QColor("#8b95a9"))
            p.drawText(QRectF(rect.left(), cy + 2, rect.width(), 30), Qt.AlignCenter,
                       "Ses çıkarılıyor ve analiz ediliyor...")
            p.end()
            return

        # dalga formu ikonu
        bars = [18, 34, 58, 26, 46, 72, 40, 60, 24, 50, 30, 16]
        bw, gap = 6.0, 6.0
        total = len(bars) * bw + (len(bars) - 1) * gap
        bx = cx - total / 2
        base_y = cy - 68
        p.setPen(Qt.NoPen)
        for i, bh in enumerate(bars):
            p.setBrush(QColor("#34d399") if i % 3 else QColor("#22d3ee"))
            p.drawRoundedRect(QRectF(bx + i * (bw + gap), base_y - bh, bw, bh), 3, 3)

        f = QFont(self.font())
        f.setPointSizeF(f.pointSizeF() + 8)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor("#f1f5f9"))
        p.drawText(QRectF(rect.left(), cy - 34, rect.width(), 44), Qt.AlignCenter,
                   "Videonuzu buraya sürükleyip bırakın")

        f2 = QFont(self.font())
        f2.setPointSizeF(f2.pointSizeF() + 2)
        p.setFont(f2)
        p.setPen(QColor("#9aa5b8"))
        p.drawText(QRectF(rect.left(), cy + 14, rect.width(), 30), Qt.AlignCenter,
                   "veya tıklayıp bilgisayarınızdan bir dosya seçin")

        f3 = QFont(self.font())
        p.setFont(f3)
        p.setPen(QColor("#5b667c"))
        p.drawText(QRectF(rect.left(), cy + 54, rect.width(), 24), Qt.AlignCenter,
                   "MP4 · MOV · MKV · WebM · AVI  —  ses dosyaları da desteklenir")
        p.end()


class SliderControl(QWidget):
    valueChanged = pyqtSignal(float)

    def __init__(self, label: str, minimum: float, maximum: float, step: float,
                 value: float, formatter: Callable[[float], str], tooltip: str = "", parent=None):
        super().__init__(parent)
        self._min = float(minimum)
        self._max = float(maximum)
        self._step = float(step)
        self._fmt = formatter
        self._steps = int(round((maximum - minimum) / step))
        self.setFixedHeight(28)
        if tooltip:
            self.setToolTip(tooltip)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self.name_label = QLabel(label)
        self.name_label.setObjectName("paramName")
        self.name_label.setFixedWidth(80)
        self.name_label.setToolTip(tooltip)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, self._steps)
        self.slider.setSingleStep(1)
        self.slider.setPageStep(max(1, self._steps // 10))
        self.slider.setMinimumWidth(46)
        self.slider.setFocusPolicy(Qt.StrongFocus)
        self.slider.setToolTip(tooltip)

        self.value_label = QLabel()
        self.value_label.setObjectName("paramValue")
        self.value_label.setFixedWidth(66)
        self.value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lay.addWidget(self.name_label)
        lay.addWidget(self.slider, 1)
        lay.addWidget(self.value_label)

        self.slider.setValue(self._to_index(value))
        self._update_label()
        self.slider.valueChanged.connect(self._on_slider)

    def _to_index(self, value: float) -> int:
        v = max(self._min, min(self._max, float(value)))
        return int(round((v - self._min) / self._step))

    def _to_value(self, index: int) -> float:
        return round(self._min + index * self._step, 4)

    def value(self) -> float:
        return self._to_value(self.slider.value())

    def setValue(self, value: float):
        self.slider.setValue(self._to_index(value))
        self._update_label()

    def _update_label(self):
        self.value_label.setText(self._fmt(self.value()))

    def _on_slider(self, _index: int):
        self._update_label()
        self.valueChanged.emit(self.value())
