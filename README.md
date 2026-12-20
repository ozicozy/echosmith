# EchoSmith

**Video audio repair studio** — fix quiet, noisy, echoey or badly levelled audio in your videos in seconds. Everything runs locally; no internet connection is used.

**English** · [Türkçe](README.tr.md)

![EchoSmith screenshot](docs/screenshots/editor.png)

Drop a video onto the window: you get a small video preview next to a wide audio waveform. Select a region on the waveform to experiment on just that part, then save an improved copy of the **same video** (`video-enhanced.mp4`) with one click.

---

## Download & install (3 steps)

Grab the package for your OS from the [**Releases**](https://github.com/ozicozy/echosmith/releases/latest) page. The prebuilt packages are self-contained — **no Python and no ffmpeg installation needed**.

| Your computer | File to download | Size |
|---|---|---|
| Windows 10/11 (64-bit) | `EchoSmith-1.0.0-Windows-x64.zip` | ~235 MB |
| Mac (M1/M2/M3/M4) | `EchoSmith-1.0.0-macOS-arm64.zip` | ~115 MB |
| Mac (Intel) | `EchoSmith-1.0.0-macOS-x64.zip` | ~130 MB |
| Linux (Mint 21+, Ubuntu 22.04+) | `EchoSmith-1.0.0-Linux-x64.tar.gz` | ~275 MB |

- **Windows:** right-click the zip → *Extract All…* into a folder (e.g. `C:\EchoSmith`), then double-click `EchoSmith.exe`. If SmartScreen says "Windows protected your PC" → **More info → Run anyway**.
- **macOS:** drag `EchoSmith.app` from the zip into **Applications**. On first launch right-click the app → **Open** → **Open** (the app is unsigned, so Gatekeeper complains once).
- **Linux:** extract the archive, enter the `EchoSmith` folder and run `./EchoSmith` in a terminal. Optional desktop/menu shortcut: run `./install-desktop.sh` once.

Step-by-step, beginner-friendly instructions with screenshots: **[docs/INSTALL.md](docs/INSTALL.md)** (English) · **[docs/KURULUM.md](docs/KURULUM.md)** (Türkçe).

---

## Features

- **Drag & drop** MP4, MOV, MKV, WebM, AVI and audio files (MP3/WAV/M4A/FLAC…).
- **Wide waveform**: original in grey, processed in green. Click to seek, double-click to play, **Space** to play/pause.
- **Region selection**: drag an area on the waveform. Playback, preview, spectrogram and all settings then apply to that region only (loop it and compare). On save, settings apply to the **whole file**; automatic levelling (LUFS) is always measured over the full track.
- **Level**: EBU R128 loudness normalisation, gain, compressor, peak limiter.
- **Noise & echo**: background noise reduction (ffmpeg `afftdn`), **echo/reverb tail reduction** (downward gate on speech gaps), high-pass / low-pass filters.
- **Tone**: bass (120 Hz), mid (1 kHz), treble (6 kHz) EQ.
- **Pitch**: ±12 semitones with `rubberband`; video speed and duration are unchanged.
- **Format**: output sample rate 22.05–96 kHz.
- **Analysis**: LUFS + true peak for original and processed audio, comparison bar with target marker, clipping warning, spectrogram of the processed audio.
- **Presets & reset**: Speech, Music, Noisy room, Echoey room, Light touch; each section header has a `↺` button to reset just that section.
- **Saving**: video is stream-copied (no re-encode), processed audio is added as a new AAC 256k track → `clip-enhanced.mp4` (`.mov` for MOV sources, `.m4a` for audio-only). The source file is never overwritten.

## 30-second workflow

1. Drag a video onto the window.
2. Drag-select a 3–5 second problem area on the waveform.
3. Try the *Echoey room* or *Noisy room* preset and tweak sliders (`Echo threshold`, `Amount`, `Reduction`). Space = play/pause.
4. When the region sounds clean and natural, press **Esc** to clear the selection and listen to the whole track.
5. Click **Save enhanced video** → `clip-enhanced.mp4`.

More: [docs/INSTALL.md](docs/INSTALL.md#usage).

---

## Run from source

Requirements: Python 3.10+, ffmpeg (with ffprobe/ffplay), PyQt5, NumPy.

```bash
git clone https://github.com/ozicozy/echosmith.git
cd echosmith
python3 -m pip install -r requirements.txt
python3 app.py
```

- **Linux (Mint/Ubuntu/Debian):** just run `bash install.sh` — it installs `ffmpeg`, `python3-pyqt5`, `python3-numpy` via apt and creates desktop/menu shortcuts.
- **macOS:** `brew install ffmpeg`, then `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python app.py`.
- **Windows:** install Python 3.12 from python.org and run `winget install Gyan.FFmpeg` in PowerShell, then `py -m pip install -r requirements.txt` and `py app.py`.

### Build a packaged release yourself

```bash
python3 -m pip install -r requirements.txt pyinstaller
python3 packaging/build.py        # downloads static ffmpeg, runs PyInstaller, writes release/
```

`packaging/fetch_ffmpeg.py` downloads static builds of ffmpeg/ffprobe/ffplay for the current OS (BtbN builds for Linux/Windows, ffmpeg.martin-riedl.de snapshots for macOS) into `packaging/vendor/bin`. Pushing a tag like `v1.0.0` makes GitHub Actions build all four packages and attach them to a GitHub Release (see `.github/workflows/release.yml`).

## How it works

All DSP is done by an ffmpeg filter chain (`highpass`, `afftdn`, `agate`, `bass/equalizer/treble`, `acompressor`, `rubberband`, `volume`, `alimiter`, `aresample`, with `loudnorm` used only as a meter). The UI is Python + PyQt5; waveform drawing uses NumPy. Loudness normalisation is applied as a fixed gain computed from the whole-file measurement, so **the region preview and the final export match exactly**.

## FAQ

- **Echo reduction cuts the ends of words.** Lower `Echo threshold` or reduce `Amount`.
- **Antivirus / SmartScreen warns.** The binaries are unsigned open-source packages; choose "Run anyway", or build from source.
- **macOS says the app is damaged.** Run `xattr -dr com.apple.quarantine /Applications/EchoSmith.app`.
- **Long videos feel slow to preview.** Select a region — processing then covers only the selection.
- **File has no audio stream.** EchoSmith warns and refuses; there is nothing to process.

## Known limitations

- Echo reduction targets delayed echoes and moderate reverb; dense reverb overlapping the speech itself is only partly helped.
- Builds are unsigned/not notarised (requires paid developer accounts).
- Bundled ffmpeg builds include every codec, hence the ~115–275 MB packages.

## License

Code: [MIT](LICENSE). The ffmpeg/ffprobe/ffplay binaries bundled in release packages are separate programs under their own licences (GPLv3) — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
