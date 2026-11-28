#!/usr/bin/env python3
"""
tests/test_auto_de_ai_pipeline.py
Unit tests for automated De-AI sterilization and verification pipeline.
"""

import sys
import shutil
import tempfile
import unittest
import subprocess
from pathlib import Path

TESTS_DIR = Path(__file__).parent.resolve()
CORE_DIR = TESTS_DIR.parent / "core"
sys.path.insert(0, str(CORE_DIR))

from post_processor import MasterPostProcessor, DeAIVerificationError
from viral_engine import ViralProjectConfig, UniversalViralEngine
from workspace_resolver import resolve_project_path


class TestAutoDeAIPipeline(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp(prefix="test_de_ai_"))

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_master_post_processor_audit_clean_video(self):
        """Verifies that alperen_video_2_final.mp4 passes all forensic checks."""
        final_video = resolve_project_path("ALPEREN/alperen-video-2/alperen_video_2_final.mp4")
        if not final_video.exists():
            self.skipTest(f"Test video not found: {final_video}")

        audit = MasterPostProcessor.audit_forensics(final_video)
        self.assertFalse(audit["c2pa"], "C2PA signature should be 0")
        self.assertFalse(audit["xmp"], "XMP signature should be 0")
        self.assertFalse(audit["synthid"], "SynthID marker should be 0")
        self.assertFalse(audit["sei_nal_6"], "SEI NAL Type 6 header should be stripped")
        self.assertEqual(len(audit["suspicious_tags"]), 0, "No suspicious AI generator tags allowed")
        self.assertTrue(audit["overall_pass"], "Overall De-AI audit must pass")

    def test_master_post_processor_detects_raw_ai_video(self):
        """Verifies that raw AI video part1.mp4 is detected as having AI signatures."""
        raw_video = resolve_project_path("ALPEREN/alperen-video-2/part1.mp4")
        if not raw_video.exists():
            self.skipTest(f"Test video not found: {raw_video}")

        audit = MasterPostProcessor.audit_forensics(raw_video)
        # part1.mp4 has active C2PA and/or SynthID and/or SEI NAL
        self.assertTrue(audit["c2pa"] or audit["synthid"] or audit["sei_nal_6"], "Raw AI clip should trigger detection")
        self.assertFalse(audit["overall_pass"], "Raw AI clip must fail De-AI audit")

    def test_master_post_processor_sanitize_and_clean(self):
        """Verifies that sanitize() cleans a raw clip to 100% De-AI compliance."""
        raw_video = resolve_project_path("ALPEREN/alperen-video-2/part1.mp4")
        if not raw_video.exists():
            self.skipTest(f"Test video not found: {raw_video}")

        out_clean = self.temp_dir / "sanitized_test.mp4"
        short_raw = self.temp_dir / "short_raw.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-ss", "0.0", "-t", "1.0",
            "-i", str(raw_video), "-c", "copy", str(short_raw)
        ], check=True, capture_output=True)

        MasterPostProcessor.sanitize(
            input_video=short_raw,
            output_video=out_clean,
            enable_noise=True,
            crf=23,
            preset="ultrafast"
        )

        audit = MasterPostProcessor.audit_forensics(out_clean)
        self.assertFalse(audit["c2pa"])
        self.assertFalse(audit["synthid"])
        self.assertFalse(audit["sei_nal_6"])
        self.assertTrue(audit["overall_pass"])

    def test_viral_engine_defaults_de_ai_true(self):
        """Verifies that ViralProjectConfig defaults enable_de_ai and enable_face_break to True."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = ViralProjectConfig(
                project_dir=Path(tmpdir),
                output_filename="test_de_ai_default.mp4"
            )
            self.assertTrue(cfg.enable_de_ai, "Default enable_de_ai in ViralProjectConfig must be True")
            self.assertTrue(cfg.enable_face_break, "Default enable_face_break in ViralProjectConfig must be True")
            self.assertEqual(cfg.max_continuous_face_s, 3.5, "Default max_continuous_face_s must be 3.5s")

    def test_viral_engine_face_break_generator(self):
        """Verifies that _resolve_and_generate_face_breaks prevents continuous face exposure > 3.5s."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = ViralProjectConfig(
                project_dir=Path(tmpdir),
                output_filename="test_fb.mp4",
                enable_face_break=True,
                max_continuous_face_s=3.5,
                enable_badges=True,
                hook_badge_text="TEST HOOK",
                hook_start_time=0.15,
                hook_end_time=3.0,
                enable_cta=True,
                cta_start_time=27.0
            )
            engine = UniversalViralEngine(cfg)
            engine.whisper_words = [
                {"word": "yapay", "start": 5.0, "end": 5.4},
                {"word": "zeka", "start": 5.5, "end": 5.9},
                {"word": "uygulama", "start": 6.0, "end": 6.6},
                {"word": "kodlama", "start": 6.7, "end": 7.2},
                {"word": "saatlerce", "start": 12.0, "end": 12.5},
                {"word": "çile", "start": 12.6, "end": 13.0},
                {"word": "çekim", "start": 18.0, "end": 18.5},
                {"word": "korna", "start": 18.6, "end": 19.0}
            ]

            total_dur = 30.0
            cards = engine._resolve_and_generate_face_breaks(total_dur)
            self.assertGreater(len(cards), 0, "Should generate face-break cards for 30s video")

            # Verify that with hook, cta and generated cards, no uncovered gap exceeds 3.5s
            all_covered = [(0.15, 3.0), (27.0, 30.0)]
            for c in cards:
                self.assertIn("template", c)
                self.assertIn("start_time", c)
                self.assertIn("end_time", c)
                self.assertGreater(c["end_time"], c["start_time"])
                all_covered.append((c["start_time"], c["end_time"]))

            all_covered.sort(key=lambda x: x[0])
            # Merge
            merged = [all_covered[0]]
            for cur in all_covered[1:]:
                if cur[0] <= merged[-1][1] + 0.1:
                    merged[-1] = (merged[-1][0], max(merged[-1][1], cur[1]))
                else:
                    merged.append(cur)

            # Check gaps
            curr_t = 0.0
            for st, et in merged:
                gap = st - curr_t
                self.assertLessEqual(gap, 3.55, f"Uncovered face gap ({gap:.2f}s) from {curr_t:.2f}s to {st:.2f}s exceeds 3.5s!")
                curr_t = max(curr_t, et)
            final_gap = total_dur - curr_t
            self.assertLessEqual(final_gap, 3.55, f"Final gap ({final_gap:.2f}s) exceeds 3.5s!")

    def test_multilingual_face_break_generation(self):
        """Verifies that English transcript generates English titles and badges."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = ViralProjectConfig(
                project_dir=Path(tmpdir),
                output_filename="test_en.mp4",
                enable_face_break=True,
                max_continuous_face_s=3.5
            )
            engine = UniversalViralEngine(cfg)
            engine.whisper_words = [
                {"word": "the", "start": 1.0, "end": 1.2},
                {"word": "neural", "start": 4.5, "end": 4.9},
                {"word": "code", "start": 5.0, "end": 5.4},
                {"word": "software", "start": 5.5, "end": 5.9},
                {"word": "and", "start": 6.0, "end": 6.2},
                {"word": "automation", "start": 6.3, "end": 6.8}
            ]
            cards = engine._resolve_and_generate_face_breaks(15.0)
            self.assertGreater(len(cards), 0)
            # First card should be universal feature_showcase with English title
            self.assertEqual(cards[0]["template"], "feature_showcase")
            self.assertIn("SOLUTION", cards[0]["title"])
        self.assertEqual(cards[0]["badge_text"], "NEXT GEN")

    def test_universal_custom_asset_detection(self):
        """Verifies that arbitrary brand/product images generate valid structured cards."""
        project_dir = self.temp_dir / "arbitrary_project"
        project_dir.mkdir(parents=True)
        # Generate valid 0.1s dummy mp4s using lavfi
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=100x100:d=0.1",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(project_dir / "part1.mp4")
        ], check=True, capture_output=True)
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=100x100:d=0.1",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(project_dir / "part2.mp4")
        ], check=True, capture_output=True)
        (project_dir / "manifest.json").write_text('{"auto_vad": false}', encoding="utf-8")
        (project_dir / "saas_dashboard.png").write_bytes(b"dummy")
        (project_dir / "financial_crypto_profit.jpg").write_bytes(b"dummy")
        (project_dir / "customer_review.png").write_bytes(b"dummy")

        engine = UniversalViralEngine.from_folder(project_dir, brand_name="UniversalBrand")
        cards = engine.cfg.custom_cards
        self.assertEqual(len(cards), 3)

        titles = [c["title"] for c in cards]
        self.assertIn("SAAS DASHBOARD", titles)
        self.assertIn("FINANCIAL CRYPTO PROFIT", titles)
        self.assertIn("CUSTOMER REVIEW", titles)

        # Check badges
        badge_map = {c["title"]: c["badge_text"] for c in cards}
        self.assertEqual(badge_map["SAAS DASHBOARD"], "SİSTEM MİMARİSİ")
        self.assertEqual(badge_map["FINANCIAL CRYPTO PROFIT"], "FİNANSAL VERİ")
        self.assertEqual(badge_map["CUSTOMER REVIEW"], "DOĞRULANMIŞ KANIT")

    def test_alperen_video_3_final_forensic_pass(self):
        """Verifies that rebuilt alperen_video_3_final.mp4 passes all forensic checks."""
        v3_final = resolve_project_path("ALPEREN/alperen-video-3-tembel-muhendis/alperen_video_3_final.mp4")
        if not v3_final.exists():
            self.skipTest(f"Test video not found: {v3_final}")

        audit = MasterPostProcessor.audit_forensics(v3_final)
        self.assertFalse(audit["c2pa"], "C2PA signature should be 0")
        self.assertFalse(audit["xmp"], "XMP signature should be 0")
        self.assertFalse(audit["synthid"], "SynthID marker should be 0")
        self.assertFalse(audit["sei_nal_6"], "SEI NAL Type 6 header should be stripped")
        self.assertEqual(len(audit["suspicious_tags"]), 0, "No suspicious AI generator tags allowed")
        self.assertTrue(audit["overall_pass"], "Overall De-AI audit must pass")


if __name__ == "__main__":
    unittest.main()
