# EchoSmith Installation Guide (for beginners)

This guide assumes you have never used a terminal, Python or ffmpeg. Follow the steps in order. Total time: **about 5 minutes**.

> **Short version:** download the prebuilt package for your computer and open it — nothing else needs to be installed. Packages live on the [GitHub Releases](https://github.com/ozicozy/echosmith/releases/latest) page.

---

## Contents

1. [Which file do I download?](#1-which-file-do-i-download)
2. [Windows setup](#2-windows-setup)
3. [macOS setup](#3-macos-setup)
4. [Linux setup (Linux Mint / Ubuntu)](#4-linux-setup-linux-mint--ubuntu)
5. [First use: fix a video in 5 steps](#5-first-use-fix-a-video-in-5-steps)
6. [What do the settings do?](#6-what-do-the-settings-do)
7. [Troubleshooting](#7-troubleshooting)
8. [Uninstall](#8-uninstall)
9. [Run from source (for developers)](#9-run-from-source-for-developers)

---

## 1. Which file do I download?

Open the **Releases** page: <https://github.com/ozicozy/echosmith/releases/latest>

Under **Assets**, download the file that matches your computer:

| Your computer | File name |
|---|---|
| Windows 10 or 11 (most PCs) | `EchoSmith-1.0.0-Windows-x64.zip` |
| Mac with Apple silicon (M1, M2, M3, M4) | `EchoSmith-1.0.0-macOS-arm64.zip` |
| Mac with Intel processor (pre-2020) | `EchoSmith-1.0.0-macOS-x64.zip` |
| Linux Mint 21+, Ubuntu 22.04+ | `EchoSmith-1.0.0-Linux-x64.tar.gz` |

**Which Mac chip do I have?** Apple menu (top-left) → *About This Mac*. If it says "Chip: Apple M1/M2/M3/M4", pick `arm64`; if it says "Processor: Intel", pick `x64`.

> The files are large (~115–275 MB) because the audio engine (ffmpeg) and everything it needs is bundled inside. You will not need to download anything else.

---

## 2. Windows setup

Windows 10 or 11 (64-bit) required.

**Step 1 — Download** `EchoSmith-1.0.0-Windows-x64.zip` into your Downloads folder.

**Step 2 — Extract the zip (important).** Do not open files from inside the zip preview.
1. Right-click the zip → **Extract All…**
2. Choose a short path without spaces or special characters, e.g. `C:\EchoSmith`, and click **Extract**.

You should end up with a folder like:

```
EchoSmith.exe        ← double-click this
_internal\           ← must stay next to the exe
OKUBENI.txt
```

**Step 3 — Start it.** Double-click `EchoSmith.exe`.

On first launch Windows may show a blue "Windows protected your PC" dialog. That happens because the app is unsigned (free, open source), not because it is dangerous.
Click **More info → Run anyway**.

If the window opens, you are done.

**Desktop shortcut (optional):** right-click `EchoSmith.exe` → *Send to → Desktop (create shortcut)*.
**Do not** drag `EchoSmith.exe` alone to the desktop — it needs the `_internal` folder next to it.

**Uninstall:** delete the `C:\EchoSmith` folder and the shortcut. Nothing is written to the registry.

---

## 3. macOS setup

macOS 11 (Big Sur) or newer required.

1. Download `EchoSmith-1.0.0-macOS-arm64.zip` (Apple silicon) or `EchoSmith-1.0.0-macOS-x64.zip` (Intel).
2. Double-click the zip → an `EchoSmith.app` appears.
3. Drag `EchoSmith.app` into **Applications**.
4. **First launch:** right-click `EchoSmith` in Applications → **Open** → in the warning click **Open** again. This is needed only once because the app is unsigned.
5. If macOS says **"EchoSmith is damaged, move it to the Trash"**, open Terminal (Spotlight → "Terminal") and run:
   ```bash
   xattr -dr com.apple.quarantine /Applications/EchoSmith.app
   ```
   Then open the app normally.

**Uninstall:** drag `EchoSmith` from Applications to the Trash.

---

## 4. Linux setup (Linux Mint / Ubuntu)

Two ways; **way A** is the easiest for most people.

### Way A — Prebuilt portable package (recommended)

Requires Linux Mint 21+ / Ubuntu 22.04+ (64-bit).

1. Download `EchoSmith-1.0.0-Linux-x64.tar.gz`.
2. Right-click the archive in your file manager → **Extract Here**. You get a folder called `EchoSmith`.
3. Open the folder and double-click the `EchoSmith` file inside it.
   - If nothing happens: right-click in the folder → **Open in Terminal**, then run:
     ```bash
     ./EchoSmith
     ```
4. **Desktop and menu shortcut (optional):** in the same terminal run once:
   ```bash
   ./install-desktop.sh
   ```
   An **EchoSmith** icon now appears on your desktop and in the application menu. (If you move the folder, run the script again.)

### Way B — From source (Mint / Ubuntu, one command)

`install.sh` installs the system packages (ffmpeg, PyQt5, numpy) for you and creates desktop/menu shortcuts.

1. Download `Source code (zip)` from Releases, or clone:
   ```bash
   git clone https://github.com/ozicozy/echosmith.git
   ```
2. Extract the zip into a folder (e.g. `~/EchoSmith`).
3. Right-click in the folder → **Open in Terminal**, then run:
   ```bash
   bash install.sh
   ```
   It may ask for your password (for package installation). A desktop **EchoSmith** icon is created.
4. Start it from that icon, or with `./run.sh` in the project folder.

> On older systems such as Linux Mint 20 the prebuilt package may not run (glibc too old); use way B.

**Uninstall:** delete the folder and the files `~/.local/share/applications/echosmith.desktop` and `~/Desktop/EchoSmith.desktop`.

---

## 5. First use: fix a video in 5 steps

![EchoSmith main window](screenshots/editor.png)

**1. Drop your video.** Drag a video from your file manager onto the big dashed area in the EchoSmith window (or click it and pick a file). The audio is extracted and the waveform, preview, loudness analysis and spectrogram appear within seconds.

**2. Listen.**
- **Space** or the green **Play** button: play / pause.
- **Single click** on the waveform: pauses while playing; when paused it moves the playhead there.
- **Double click** on the waveform: starts playing from that point.
- **Restart** button: play from the beginning.

**3. Select a short region.** Instead of listening to the whole video, drag across the problem area on the waveform (hold the left mouse button). The selection gets a green border, everything else is dimmed.

- Playback, settings, LUFS readout and spectrogram now work **only for that region**.
- With *Loop* on, the region repeats so you can hear the same sentence again and again while tweaking.
- Press **Esc** or click **Clear selection** to remove the selection. Clicking outside the region also clears it.

**4. Try settings.** Pick a **preset** at the bottom: *Speech*, *Music*, *Noisy room*, *Echoey room*, *Light touch*. Move sliders; the green waveform updates within ~0.3 s and you hear the change live while playing.

The small **↺** button in a section header resets just that section to defaults.

> **Tip:** settings you find in a region are applied to the **whole video** when you save. Automatic levelling (LUFS normalisation) is always measured over the whole file, so the balance you hear in the region stays the same across the video.

**5. Save.** Press **Esc** to clear the selection, listen to the whole track once, then click **Save enhanced video**.
The suggested name is `your-video-enhanced.mp4` (`.mov` for MOV sources, `.m4a` for audio-only files). Click **Save**. When done, a dialog appears — click **Open folder** to see the result.

The video stream is copied without re-encoding (fast, no quality loss); the fixed audio is added as a new AAC 256 kbps track. The original file is never modified.

---

## 6. What do the settings do?

### LEVEL
| Setting | What it does | Suggestion |
|---|---|---|
| Auto normalisation (LUFS) | Brings audio to a target loudness | Leave on |
| Target (LUFS) | Loudness to hit | Speech: **-16**, music: **-14** |
| Gain | Extra dB on top of normalisation | Usually 0 |
| Compressor / Ratio | Brings loud and quiet parts closer | On for speech, ratio 2.5–3 |
| Peak limiter | Prevents clipping (keeps peaks under -1 dB) | Leave on |

### NOISE AND ECHO
| Setting | What it does | Suggestion |
|---|---|---|
| Background noise reduction | Reduces steady noise (hiss, wind, room hum) | On if there is noise |
| Reduction (dB) | How much noise is attenuated | Start at 10–18; too high muffles speech |
| Noise floor (dB) | Approximate noise level | Try -35 instead of -40 if noise is loud |
| **Echo / reverb reduction** | Shortens echo/reverb tails between speech | On if there is echo |
| Amount (%) | How hard tails are cut | Start at 50; 65–80 for strong echo |
| Echo threshold (dB) | Level where echo starts being cut | **Lower** = gentler; **higher** = more aggressive. If word endings get cut, lower it (1 or 0.5) |

### TONE (EQUALIZER)
| Setting | What it does | Suggestion |
|---|---|---|
| Bass (120 Hz) | Warmth / boom | -2…-4 dB to tame boomy audio |
| Mid (1 kHz) | Speech clarity | +1…+2 dB improves intelligibility |
| Treble (6 kHz) | Brightness | +1…+3 dB for dull recordings |
| High-pass | Cuts low rumble (wind, desk, traffic) | 80–100 Hz for speech |
| Low-pass | Cuts high hiss/crackle | Usually off (20000) |

### PITCH AND FORMAT
| Setting | What it does | Suggestion |
|---|---|---|
| Pitch (st) | Shifts pitch in semitones (±12) | Usually 0; try ±0.5–2 for odd recordings. Speed/duration stay unchanged |
| Sample rate | Output sampling frequency | Safest to leave at "Original" |

---

## 7. Troubleshooting

- **Windows: "Windows protected your PC"** — expected for unsigned open-source apps. Click **More info → Run anyway**.
- **Windows: won't start / "ffmpeg not found"** — you probably ran it from inside the zip. Extract with *Extract All…* so `EchoSmith.exe` and `_internal` sit together. If antivirus quarantined `ffmpeg.exe`, add the folder to exclusions.
- **macOS: "developer cannot be verified" / "damaged"** — right-click → Open → Open, or run `xattr -dr com.apple.quarantine /Applications/EchoSmith.app`.
- **Linux: `./EchoSmith` permission denied** — run `chmod +x EchoSmith` and retry; on old Mint (≤20) use the source install (way B).
- **"No audio stream found"** — the video has no audio track; nothing to fix.
- **Preview feels slow** — select a region so processing covers only that part; unchecking the spectrogram (*Show*) also helps.
- **Saving fails** — make sure you can write to the target folder and have free disk space. Saving over the source file itself is refused by design.
- **Echo reduction cuts word endings** — lower *Echo threshold* (e.g. +2 → +1 or 0.5) and/or reduce *Amount*. Dense reverb over speech can only be partly removed; tune it on a region.

---

## 8. Uninstall

- **Windows:** delete `C:\EchoSmith` and the shortcut.
- **macOS:** drag `EchoSmith` from Applications to the Trash.
- **Linux:** delete the folder plus `~/.local/share/applications/echosmith.desktop` and `~/Desktop/EchoSmith.desktop`.

EchoSmith leaves no settings or registry entries behind; temporary working files are removed on exit.

---

## 9. Run from source (for developers)

Requirements: Python 3.10+, ffmpeg (with ffprobe and ffplay), PyQt5, NumPy.

```bash
git clone https://github.com/ozicozy/echosmith.git
cd echosmith

# Linux Mint / Ubuntu / Debian — one command (installs system packages, creates shortcuts):
bash install.sh

# Or manually on any platform:
python3 -m pip install -r requirements.txt
python3 app.py
```

- **macOS:** after `brew install ffmpeg`, prefer a virtualenv:
  `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python app.py`
- **Windows:** install Python 3.12 from python.org, run `winget install Gyan.FFmpeg` in PowerShell, then `py -m pip install -r requirements.txt` and `py app.py`.

### Build a packaged release

```bash
python3 -m pip install -r requirements.txt pyinstaller
python3 packaging/build.py     # downloads static ffmpeg, bundles with PyInstaller, writes release/
```

Pushing a tag such as `v1.0.0` makes GitHub Actions build Windows, Linux and macOS (Intel + Apple silicon) packages and attach them to a GitHub Release — see `.github/workflows/release.yml`.

### Tests

```bash
python3 tests/test_core.py                                       # unit tests (no GUI)
QT_QPA_PLATFORM=offscreen python3 tests/smoke_test.py video.mp4  # GUI smoke test
```
