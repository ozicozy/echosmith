#!/usr/bin/env python3
"""Çekirdek birim testleri (GUI gerektirmez): çalıştırılabilir bulma, filtre zinciri, ayrıştırma."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from enhancer import core  # noqa: E402
from enhancer.core import Params  # noqa: E402


class TestBinaryResolution(unittest.TestCase):
    def test_frozen_layout_meipass_bin(self):
        with tempfile.TemporaryDirectory() as td:
            meipass = Path(td) / "_internal"
            (meipass / "bin").mkdir(parents=True)
            exe_name = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
            fake = meipass / "bin" / exe_name
            fake.write_bytes(b"x")
            old_frozen = getattr(sys, "frozen", None)
            old_meipass = getattr(sys, "_MEIPASS", None)
            old_env = os.environ.pop("ECHOSMITH_FFMPEG_DIR", None)
            try:
                sys.frozen = True
                sys._MEIPASS = str(meipass)
                self.assertEqual(core.binary_path("ffmpeg"), str(fake))
                self.assertTrue(core.has_tool("ffmpeg"))
            finally:
                if old_frozen is None:
                    del sys.frozen
                else:
                    sys.frozen = old_frozen
                if old_meipass is None:
                    if hasattr(sys, "_MEIPASS"):
                        del sys._MEIPASS
                else:
                    sys._MEIPASS = old_meipass
                if old_env is not None:
                    os.environ["ECHOSMITH_FFMPEG_DIR"] = old_env

    def test_env_override(self):
        with tempfile.TemporaryDirectory() as td:
            exe_name = "ffprobe.exe" if os.name == "nt" else "ffprobe"
            fake = Path(td) / exe_name
            fake.write_bytes(b"x")
            os.environ["ECHOSMITH_FFMPEG_DIR"] = td
            try:
                self.assertEqual(core.binary_path("ffprobe"), str(fake))
            finally:
                os.environ.pop("ECHOSMITH_FFMPEG_DIR", None)


class TestFilterChain(unittest.TestCase):
    def test_default_chain_only_limiter_and_resample(self):
        p = Params()
        chain = core.build_full_chain(p, 48000, None)
        self.assertIn("alimiter=", chain)
        self.assertIn("aresample=48000", chain)
        self.assertNotIn("loudnorm", chain)  # dinamik loudnorm kullanılmaz (önizleme = kayıt)
        self.assertNotIn("agate=", chain)

    def test_normalize_uses_static_gain_from_pre_lufs(self):
        p = Params(normalize=True, target_lufs=-16.0)
        chain = core.build_full_chain(p, 48000, -26.0)
        self.assertIn("volume=10.000dB", chain)
        self.assertEqual(core.compute_norm_gain(p, -26.0), 10.0)
        self.assertEqual(core.compute_norm_gain(p, None), 0.0)

    def test_dereverb_threshold_relative_to_program_level(self):
        p = Params(normalize=True, target_lufs=-16.0, dereverb=True,
                   dereverb_amount=50.0, dereverb_threshold=2.0)
        chain = core.build_full_chain(p, 48000, -26.0)
        # program seviyesi -16 + 20*log10(0.19953) = -30 dB -> 0.19953 lineer
        self.assertIn("agate=mode=downward", chain)
        self.assertIn("threshold=0.19953", chain)
        self.assertIn("ratio=7.00", chain)
        self.assertIn("volume=10.000dB", chain)
        # agate, normalizasyon kazancından sonra gelmeli
        self.assertLess(chain.index("volume=10.000dB"), chain.index("agate="))

    def test_dereverb_amount_changes_ratio_and_range(self):
        low = core.build_full_chain(Params(dereverb=True, dereverb_amount=20), 48000, -18.0)
        high = core.build_full_chain(Params(dereverb=True, dereverb_amount=100), 48000, -18.0)
        self.assertIn("ratio=4.00", low)
        self.assertIn("ratio=12.00", high)
        self.assertIn("range=0.2884", low)   # -(6+20*0.24)= -10.8 dB
        self.assertIn("range=0.0316", high)  # -(6+100*0.24)= -30 dB

    def test_pre_chain_contains_selected_filters(self):
        p = Params(highpass=80, lowpass=12000, denoise=True, denoise_nr=18, denoise_nf=-35,
                   bass=-2, mid=1.5, treble=2, compressor=True, comp_ratio=3, pitch=2.0)
        chain = core.build_pre_chain(p)
        joined = ",".join(chain)
        for frag in ("highpass=f=80", "lowpass=f=12000", "afftdn=nr=18:nf=-35",
                     "bass=g=-2:f=120", "equalizer=f=1000:t=q:w=1:g=1.5",
                     "treble=g=2:f=6000", "acompressor=", "rubberband=pitch=1.122462:tempo=1"):
            self.assertIn(frag, joined)

    def test_pitch_does_not_change_tempo(self):
        chain = core.build_full_chain(Params(pitch=-12.0), 48000, None)
        self.assertIn("rubberband=pitch=0.500000:tempo=1", chain)

    def test_sample_rate_override(self):
        chain = core.build_full_chain(Params(sample_rate=44100), 48000, None)
        self.assertTrue(chain.endswith("aresample=44100"))
        self.assertEqual(core.target_sample_rate(Params(), 0), 48000)

    def test_render_cmd_region(self):
        p = Params()
        cmd = core.build_render_cmd("in.wav", p, "out.wav", 48000, None, region=(2.0, 4.5))
        i = cmd.index("-ss")
        self.assertEqual(cmd[i + 1], "2.000")
        self.assertEqual(cmd[i + 3], "2.500")
        cmd_full = core.build_render_cmd("in.wav", p, "out.wav", 48000, None, region=None)
        self.assertNotIn("-ss", cmd_full)


class TestParsingAndNaming(unittest.TestCase):
    def test_parse_lufs_text(self):
        text = 'some log\n{\n  "input_i" : "-16.05",\n  "input_tp" : "-1.20",\n  "input_lra" : "3.10"\n}\n'
        self.assertAlmostEqual(core.parse_lufs_text(text), -16.05)
        self.assertIsNone(core.parse_lufs_text("no json here"))
        self.assertIsNone(core.parse_lufs_text('{"input_i" : "-inf"}'))
        self.assertIsNone(core.parse_lufs_text(""))

    def test_default_output_path(self):
        self.assertEqual(core.default_output_path("/a/b/clip.mp4", True), "/a/b/clip-enhanced.mp4")
        self.assertEqual(core.default_output_path("/a/b/clip.MOV", True), "/a/b/clip-enhanced.mov")
        self.assertEqual(core.default_output_path("/a/b/clip.mkv", True), "/a/b/clip-enhanced.mp4")
        self.assertEqual(core.default_output_path("/a/b/clip.wav", False), "/a/b/clip-enhanced.m4a")

    def test_params_roundtrip(self):
        p = Params(normalize=True, dereverb=True, dereverb_amount=65, pitch=1.5, sample_rate=44100)
        q = Params.from_dict(p.to_dict())
        self.assertEqual(q, p)


if __name__ == "__main__":
    unittest.main(verbosity=2)
