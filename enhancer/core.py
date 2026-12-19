"""Ses işleme çekirdeği: ffprobe/ffmpeg sarmalayıcıları, filtre zinciri, ölçüm ve kayıt."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, asdict, fields
from typing import Optional

import numpy as np

from .version import APP_NAME, APP_TAGLINE, APP_ID, __version__  # noqa: F401

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"
FFPLAY = "ffplay"

# Windows'ta pencere uygulamasından ffmpeg/ffplay başlatırken siyah konsol penceresi açılmasın
CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def _no_window_kwargs() -> dict:
    if os.name == "nt":
        return {"creationflags": CREATE_NO_WINDOW}
    return {}


def _binary_dirs() -> list[str]:
    """ffmpeg/ffprobe/ffplay için aranacak klasörler (öncelik sırasıyla)."""
    dirs: list[str] = []
    env_dir = os.environ.get("ECHOSMITH_FFMPEG_DIR")
    if env_dir:
        dirs.append(env_dir)
    exe_name = FFMPEG + (".exe" if os.name == "nt" else "")
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        candidates = [os.path.join(exe_dir, "bin"), exe_dir,
                      os.path.join(exe_dir, "..", "Resources"), os.path.join(exe_dir, "..", "Resources", "bin")]
        if meipass:
            candidates = [os.path.join(meipass, "bin"), meipass,
                          os.path.join(meipass, "..", "Resources"), os.path.join(meipass, "..", "Resources", "bin"),
                          os.path.join(meipass, "..", "..", "Resources", "bin")] + candidates
        for cand in candidates:
            if cand and os.path.isfile(os.path.join(cand, exe_name)):
                dirs.append(os.path.normpath(cand))
    else:
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for cand in (os.path.join(repo_root, "bin"), os.path.join(repo_root, "packaging", "vendor", "bin")):
            if os.path.isfile(os.path.join(cand, exe_name)):
                dirs.append(cand)
    return dirs


def binary_path(name: str) -> str:
    """ffmpeg aracının tam yolu; gömülü sürüm varsa onu, yoksa sistemdekini döndürür."""
    exe = name + (".exe" if os.name == "nt" else "")
    for d in _binary_dirs():
        cand = os.path.join(d, exe)
        if os.path.isfile(cand):
            return cand
    found = shutil.which(name)
    return found if found else name


def has_tool(name: str) -> bool:
    path = binary_path(name)
    return os.path.isfile(path) or shutil.which(path) is not None


def require_tools() -> list[str]:
    missing = [t for t in (FFMPEG, FFPROBE) if not has_tool(t)]
    return missing


@dataclass
class Params:
    highpass: float = 0.0          # Hz (20'nin altı = kapalı)
    lowpass: float = 20000.0       # Hz (20000 = kapalı)
    denoise: bool = False
    denoise_nr: float = 12.0       # dB azaltma
    denoise_nf: float = -40.0      # gürültü tabanı (dB)
    dereverb: bool = False
    dereverb_amount: float = 50.0      # 0-100: yankı kuyruklarını kısma derinliği
    dereverb_threshold: float = 2.0    # program seviyesine göre eşik (dB üstü)
    bass: float = 0.0              # dB
    mid: float = 0.0               # dB
    treble: float = 0.0            # dB
    compressor: bool = False
    comp_threshold_db: float = -18.0
    comp_ratio: float = 3.0
    pitch: float = 0.0             # yarım ton (semiton)
    normalize: bool = False
    target_lufs: float = -16.0
    gain_db: float = 0.0
    limiter: bool = True
    sample_rate: int = 0           # 0 = orijinali koru

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Params":
        valid = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in valid})


@dataclass
class VideoInfo:
    path: str
    duration: float
    width: int
    height: int
    fps: float
    video_codec: str
    audio_codec: str
    sample_rate: int
    channels: int
    channel_layout: str
    has_video: bool
    has_audio: bool
    size_bytes: int

    def audio_channels_text(self) -> str:
        if self.channels == 1:
            return "mono"
        if self.channels == 2:
            return "stereo"
        if self.channels > 2:
            return f"{self.channels} kanal"
        return "—"


@dataclass
class LoudnessStats:
    lufs: Optional[float]
    true_peak: Optional[float]
    lra: Optional[float]
    threshold: Optional[float]


def _fraction(s: str, default: float = 0.0) -> float:
    try:
        if "/" in s:
            a, b = s.split("/", 1)
            return float(a) / float(b) if float(b) else default
        return float(s)
    except Exception:
        return default


def probe(path: str) -> VideoInfo:
    cmd = [binary_path(FFPROBE), "-v", "error", "-print_format", "json",
           "-show_format", "-show_streams", path]
    res = subprocess.run(cmd, capture_output=True, text=True, **_no_window_kwargs())
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or "Dosya okunamadı.")
    data = json.loads(res.stdout or "{}")
    streams = data.get("streams", [])
    fmt = data.get("format", {})

    video = None
    for s in streams:
        if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic"):
            video = s
            break
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)

    duration = _fraction(str(fmt.get("duration", "0")))
    if duration <= 0 and audio is not None:
        duration = _fraction(str(audio.get("duration", "0")))
    if duration <= 0 and video is not None:
        duration = _fraction(str(video.get("duration", "0")))

    fps = _fraction(str(video.get("avg_frame_rate", "0"))) if video else 0.0
    if fps <= 0 and video:
        fps = _fraction(str(video.get("r_frame_rate", "0")))

    return VideoInfo(
        path=path,
        duration=duration,
        width=int(video.get("width", 0)) if video else 0,
        height=int(video.get("height", 0)) if video else 0,
        fps=fps,
        video_codec=video.get("codec_name", "") if video else "",
        audio_codec=audio.get("codec_name", "") if audio else "",
        sample_rate=int(audio.get("sample_rate", 0)) if audio else 0,
        channels=int(audio.get("channels", 0)) if audio else 0,
        channel_layout=audio.get("channel_layout", "") if audio else "",
        has_video=video is not None,
        has_audio=audio is not None,
        size_bytes=int(fmt.get("size", 0) or 0),
    )


def extract_audio(src: str, dst: str, downmix_stereo: bool = True) -> None:
    """Videonun ilk ses akışını 32-bit float WAV olarak çıkarır."""
    cmd = [binary_path(FFMPEG), "-y", "-hide_banner", "-nostdin", "-loglevel", "error",
           "-i", src, "-map", "0:a:0", "-vn", "-sn", "-dn"]
    if downmix_stereo:
        cmd += ["-ac", "2"]
    cmd += ["-c:a", "pcm_f32le", dst]
    res = subprocess.run(cmd, capture_output=True, text=True, **_no_window_kwargs())
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or "Ses akışı çıkarılamadı.")


def target_sample_rate(params: Params, orig_sr: int) -> int:
    return int(params.sample_rate) if params.sample_rate else int(orig_sr or 48000)


# --------------------------------------------------------------------------- filtre zinciri
def build_pre_chain(params: Params) -> list[str]:
    """Normalizasyon ve seviye öncesi ses şekillendirme filtreleri.

    Bu filtrelerin çıktısının ses yüksekliği (LUFS) tüm dosya için ölçülür;
    normalizasyon kazancı ve yankı eşiği bu ölçüme göre hesaplanır.
    """
    p = params
    filters: list[str] = []

    if p.highpass >= 20:
        filters.append(f"highpass=f={p.highpass:g}")
    if 500 < p.lowpass < 20000:
        filters.append(f"lowpass=f={p.lowpass:g}")

    if p.denoise:
        filters.append(f"afftdn=nr={p.denoise_nr:g}:nf={p.denoise_nf:g}")

    if abs(p.bass) >= 0.05:
        filters.append(f"bass=g={p.bass:g}:f=120")
    if abs(p.mid) >= 0.05:
        filters.append(f"equalizer=f=1000:t=q:w=1:g={p.mid:g}")
    if abs(p.treble) >= 0.05:
        filters.append(f"treble=g={p.treble:g}:f=6000")

    if p.compressor:
        threshold = min(1.0, max(0.000976563, 10 ** (p.comp_threshold_db / 20.0)))
        filters.append(
            f"acompressor=threshold={threshold:.5f}:ratio={p.comp_ratio:g}"
            ":attack=15:release=220:makeup=1"
        )

    if abs(p.pitch) >= 0.05:
        factor = 2 ** (p.pitch / 12.0)
        filters.append(f"rubberband=pitch={factor:.6f}:tempo=1:pitchq=quality")

    return filters


def compute_norm_gain(params: Params, pre_lufs: Optional[float]) -> float:
    if not params.normalize or pre_lufs is None:
        return 0.0
    return float(params.target_lufs - pre_lufs)


def _dereverb_filter(params: Params, base_level_db: float) -> str:
    amount = max(0.0, min(100.0, float(params.dereverb_amount)))
    ratio = 2.0 + amount / 10.0
    rng = 10 ** (-(6.0 + amount * 0.24) / 20.0)
    thr_db = base_level_db + float(params.dereverb_threshold)
    thr = min(1.0, max(0.0001, 10 ** (thr_db / 20.0)))
    return (f"agate=mode=downward:range={rng:.4f}:threshold={thr:.5f}:ratio={ratio:.2f}"
            ":attack=2:release=50:knee=2:detection=rms:link=average")


def build_full_chain(params: Params, orig_sr: int, pre_lufs: Optional[float]) -> str:
    """Tüm zincir: şekillendirme -> normalizasyon kazancı -> yankı kapısı -> kazanç -> limiter -> örnekleme.

    Normalizasyon, tüm dosyanın ölçülen (pre_lufs) yüksekliğine göre sabit kazanç olarak uygulanır;
    böylece bölge önizlemesi ile nihai kayıt birebir aynı sonucu verir.
    """
    p = params
    filters = build_pre_chain(p)
    norm_gain = compute_norm_gain(p, pre_lufs)

    if p.normalize and pre_lufs is not None:
        filters.append(f"volume={norm_gain:.3f}dB")

    if p.dereverb:
        if pre_lufs is not None:
            base = pre_lufs + norm_gain
        else:
            base = p.target_lufs if p.normalize else -16.0
        filters.append(_dereverb_filter(p, base))

    if abs(p.gain_db) >= 0.05:
        filters.append(f"volume={p.gain_db:g}dB")

    if p.limiter:
        filters.append("alimiter=limit=0.891:attack=5:release=50:level=false")

    sr = target_sample_rate(p, orig_sr)
    filters.append(f"aresample={sr}")
    return ",".join(filters)


def build_measure_cmd(src_wav: str, pre_chain: list[str]) -> list[str]:
    """pre_chain çıktısının tüm dosya için LUFS ölçümünü yapan komut."""
    analysis = ",".join(list(pre_chain) + ["loudnorm=print_format=json"])
    return [binary_path(FFMPEG), "-hide_banner", "-nostdin", "-i", src_wav, "-map", "0:a:0",
            "-af", analysis, "-f", "null", "-"]


def parse_lufs_text(text: str) -> Optional[float]:
    """loudnorm JSON çıktısından entegre yükseklik (input_i) değerini ayıklar."""
    m = re.search(r"\{\s*\"input_i\".*?\}", text or "", re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
        value = float(data.get("input_i"))
    except Exception:
        return None
    return value if np.isfinite(value) else None


def _measure_lufs_from_cmd(cmd: list[str]) -> Optional[float]:
    proc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, **_no_window_kwargs())
    if proc.returncode != 0:
        return None
    return parse_lufs_text(proc.stderr.decode("utf-8", "replace"))


def measure_pre_lufs(src_wav: str, pre_chain: list[str]) -> Optional[float]:
    """pre_chain uygulanmış tüm sesin entegre yüksekliği (LUFS); ölçülemezse None."""
    return _measure_lufs_from_cmd(build_measure_cmd(src_wav, pre_chain))


def build_render_cmd(src_wav: str, params: Params, dst_wav: str, orig_sr: int,
                     pre_lufs: Optional[float] = None,
                     region: Optional[tuple[float, float]] = None) -> list[str]:
    chain = build_full_chain(params, orig_sr, pre_lufs)
    sr = target_sample_rate(params, orig_sr)
    cmd = [binary_path(FFMPEG), "-y", "-hide_banner", "-nostdin", "-loglevel", "error"]
    if region is not None:
        start, end = region
        cmd += ["-ss", f"{max(0.0, start):.3f}", "-t", f"{max(0.02, end - start):.3f}"]
    cmd += ["-i", src_wav, "-map", "0:a:0", "-af", chain,
            "-ar", str(sr), "-c:a", "pcm_f32le", dst_wav]
    return cmd


def render_audio(src_wav: str, params: Params, dst_wav: str, orig_sr: int,
                 pre_lufs: Optional[float] = None) -> str:
    cmd = build_render_cmd(src_wav, params, dst_wav, orig_sr, pre_lufs)
    res = subprocess.run(cmd, capture_output=True, text=True, **_no_window_kwargs())
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or "Ses işlenemedi.")
    return dst_wav


# --------------------------------------------------------------------------- analiz / görselleştirme
def compute_envelope(wav_path: str, buckets: int = 3000) -> dict:
    """Dalgayı çizmek için tepe (peak) ve RMS zarfını hesaplar."""
    cmd = [binary_path(FFMPEG), "-v", "error", "-nostdin", "-i", wav_path, "-map", "0:a:0",
           "-ac", "1", "-ar", "32000", "-f", "s16le", "-"]
    res = subprocess.run(cmd, capture_output=True, **_no_window_kwargs())
    if res.returncode != 0:
        raise RuntimeError(res.stderr.decode("utf-8", "replace").strip() or "Ses çözümlenemedi.")
    x = np.frombuffer(res.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    n = x.size
    peaks = np.zeros(buckets, dtype=np.float32)
    rms = np.zeros(buckets, dtype=np.float32)
    if n > 0:
        edges = np.linspace(0, n, buckets + 1).astype(np.int64)
        for i in range(buckets):
            a, b = int(edges[i]), int(edges[i + 1])
            if b > a:
                seg = x[a:b]
                peaks[i] = float(np.abs(seg).max())
                rms[i] = float(np.sqrt(np.mean(seg * seg)))
    return {"peaks": peaks, "rms": rms}


def _to_float(value) -> Optional[float]:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    if not np.isfinite(v):
        return None
    return v


def analyze_loudness(wav_path: str) -> LoudnessStats:
    """EBU R128 entegre ses yüksekliği (LUFS) ve true peak ölçümü."""
    cmd = [binary_path(FFMPEG), "-hide_banner", "-nostdin", "-i", wav_path, "-map", "0:a:0",
           "-af", "loudnorm=print_format=json", "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True, **_no_window_kwargs())
    text = res.stderr or ""
    m = re.search(r"\{\s*\"input_i\".*?\}", text, re.S)
    if not m:
        return LoudnessStats(None, None, None, None)
    try:
        data = json.loads(m.group(0))
    except Exception:
        return LoudnessStats(None, None, None, None)
    return LoudnessStats(
        lufs=_to_float(data.get("input_i")),
        true_peak=_to_float(data.get("input_tp")),
        lra=_to_float(data.get("input_lra")),
        threshold=_to_float(data.get("input_thresh")),
    )


def make_spectrogram(wav_path: str, png_path: str, width: int = 1200, height: int = 150) -> str:
    cmd = [binary_path(FFMPEG), "-y", "-hide_banner", "-nostdin", "-loglevel", "error",
           "-i", wav_path,
           "-lavfi", f"showspectrumpic=s={width}x{height}:legend=0:scale=log:fscale=log:color=fiery",
           "-frames:v", "1", png_path]
    res = subprocess.run(cmd, capture_output=True, text=True, **_no_window_kwargs())
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or "Spektrum üretilemedi.")
    return png_path


def extract_frame(src: str, t: float, dst: str, width: int = 640) -> str:
    cmd = [binary_path(FFMPEG), "-y", "-hide_banner", "-nostdin", "-loglevel", "error",
           "-ss", f"{max(0.0, t):.3f}", "-i", src, "-frames:v", "1",
           "-vf", f"scale={width}:-2:flags=lanczos", "-q:v", "3", dst]
    res = subprocess.run(cmd, capture_output=True, text=True, **_no_window_kwargs())
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or "Kare alınamadı.")
    return dst


def default_output_path(src: str, has_video: bool) -> str:
    stem, ext = os.path.splitext(src)
    ext_l = ext.lower()
    if has_video:
        out_ext = ext_l if ext_l in (".mp4", ".mov", ".m4v") else ".mp4"
    else:
        out_ext = ".m4a"
    return f"{stem}-enhanced{out_ext}"


def _run_ffmpeg(args: list[str]) -> None:
    res = subprocess.run([binary_path(FFMPEG), "-hide_banner", "-nostdin", "-loglevel", "error"] + args,
                         capture_output=True, text=True, **_no_window_kwargs())
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or "ffmpeg hatası")


def save_video(src: str, processed_wav: str, out_path: str, has_video: bool = True) -> str:
    """İşlenmiş sesi videonun kopyası üzerine yeni ses parçası olarak ekler."""
    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)
    base, ext = os.path.splitext(out_path)
    tmp = f"{base}.tmp{ext}"

    try:
        if has_video:
            copy_args = ["-y", "-i", src, "-i", processed_wav,
                         "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "0",
                         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                         "-movflags", "+faststart", tmp]
            try:
                _run_ffmpeg(copy_args)
            except RuntimeError:
                if os.path.exists(tmp):
                    os.remove(tmp)
                encode_args = ["-y", "-i", src, "-i", processed_wav,
                               "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "0",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                               "-movflags", "+faststart", tmp]
                _run_ffmpeg(encode_args)
        else:
            _run_ffmpeg(["-y", "-i", processed_wav, "-c:a", "aac", "-b:a", "256k", tmp])
        os.replace(tmp, out_path)
    except Exception:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
        raise
    return out_path


PRESETS: dict[str, dict] = {
    "Konuşma": dict(normalize=True, target_lufs=-16.0, highpass=80, denoise=True,
                   denoise_nr=12.0, denoise_nf=-40.0, compressor=True, comp_ratio=3.0,
                   bass=0.0, mid=1.5, treble=1.0, gain_db=0.0, pitch=0.0,
                   limiter=True, sample_rate=0),
    "Müzik": dict(normalize=True, target_lufs=-14.0, highpass=0, denoise=False,
                  compressor=False, bass=0.0, mid=0.0, treble=0.0, gain_db=0.0,
                  pitch=0.0, limiter=True, sample_rate=0),
    "Gürültülü ortam": dict(normalize=True, target_lufs=-16.0, highpass=100, lowpass=12000,
                           denoise=True, denoise_nr=18.0, denoise_nf=-35.0, compressor=True,
                           comp_ratio=3.0, bass=0.0, mid=1.0, treble=1.5, gain_db=0.0,
                           pitch=0.0, limiter=True, sample_rate=0),
    "Yankılı ortam": dict(normalize=True, target_lufs=-16.0, highpass=80, denoise=True,
                         denoise_nr=10.0, denoise_nf=-40.0, dereverb=True,
                         dereverb_amount=50.0, dereverb_threshold=2.0, compressor=True,
                         comp_ratio=2.5, bass=0.0, mid=1.0, treble=1.5, gain_db=0.0,
                         pitch=0.0, limiter=True, sample_rate=0),
    "Hafif dokunuş": dict(normalize=True, target_lufs=-16.0, highpass=60, denoise=True,
                         denoise_nr=6.0, denoise_nf=-45.0, compressor=False, bass=0.0,
                         mid=0.0, treble=0.0, gain_db=0.0, pitch=0.0, limiter=True,
                         sample_rate=0),
}
