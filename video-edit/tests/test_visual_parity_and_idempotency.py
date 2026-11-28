#!/usr/bin/env python3
"""
video-edit/tests/test_visual_parity_and_idempotency.py

Comprehensive CI/CD Regression Test Suite:
1. Verifies that MediaType.REAL_CAMERA enforces enable_noise=False and applies lossless bitstream copy.
2. Verifies Pipeline Idempotency: Running MasterPostProcessor.finalize() 3 consecutive times
   produces identical pixel values (f(f(x)) = f(x)), with zero generation loss and zero filter compounding.
3. Verifies VisualParityAuditor: Enforces MAD < 8.0 and PSNR > 38.0 dB between raw camera source and final master.
"""

import os
import sys
import shutil
import tempfile
import unittest
import subprocess
from pathlib import Path

TESTS_DIR = Path(__file__).parent.resolve()
CORE_DIR = TESTS_DIR.parent / "core"
sys.path.insert(0, str(CORE_DIR))

from post_processor import (
    MasterPostProcessor,
    MediaType,
    VisualParityAuditor,
    VisualParityError,
    DeAIVerificationError
)
from workspace_resolver import resolve_project_path


class TestVisualParityAndIdempotency(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp(prefix="test_parity_"))
        # Create a synthetic 1-second reference test video with real-like noise and color bars
        self.ref_video = self.temp_dir / "ref_clip.mp4"
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "testsrc=duration=1:size=720x1280:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=1000:duration=1",
            "-c:v", "libx264", "-crf", "14", "-preset", "ultrafast",
            "-c:a", "aac", "-b:a", "192k",
            str(self.ref_video)
        ]
        subprocess.run(cmd, check=True, capture_output=True)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_media_type_real_camera_enforces_lossless_bitstream(self):
        """Tests that MediaType.REAL_CAMERA forces enable_noise=False and performs bitstream copy."""
        out_sanitized = self.temp_dir / "sanitized_camera.mp4"
        # Even if someone accidentally passes enable_noise=True, REAL_CAMERA must override it to False!
        MasterPostProcessor.sanitize(
            input_video=self.ref_video,
            output_video=out_sanitized,
            media_type=MediaType.REAL_CAMERA,
            enable_noise=True,
            enable_audio_filter=False
        )

        parity = VisualParityAuditor.audit_parity(
            raw_video=self.ref_video,
            master_video=out_sanitized,
            timestamp_s=0.5,
            max_mean_diff=1.0
        )
        self.assertTrue(parity["passed"], f"REAL_CAMERA must maintain exact parity! Result: {parity}")
        self.assertEqual(parity["mean_diff"], 0.0, "Lossless bitstream copy must have exactly 0.0 mean diff!")

    def test_pipeline_idempotency_multi_pass_protection(self):
        """
        Tests that running MasterPostProcessor.finalize() 3 times on the same video
        hits the Idempotency Gate on passes 2 & 3, causing ZERO compounding and ZERO quality loss.
        """
        pass1_out = self.temp_dir / "pass1.mp4"
        pass2_out = self.temp_dir / "pass2.mp4"
        pass3_out = self.temp_dir / "pass3.mp4"

        # Pass 1: Initial sterilization
        MasterPostProcessor.finalize(
            rendered_video=self.ref_video,
            output_video=pass1_out,
            media_type=MediaType.REAL_CAMERA,
            enable_de_ai=True,
            verify=True
        )

        # Pass 2: Audio remix scenario (re-finalizing already sanitized video)
        MasterPostProcessor.finalize(
            rendered_video=pass1_out,
            output_video=pass2_out,
            media_type=MediaType.REAL_CAMERA,
            enable_de_ai=True,
            verify=True
        )

        # Pass 3: Another revision scenario
        MasterPostProcessor.finalize(
            rendered_video=pass2_out,
            output_video=pass3_out,
            media_type=MediaType.REAL_CAMERA,
            enable_de_ai=True,
            verify=True
        )

        # Compare Pass 1 vs Pass 3
        parity_pass1_vs_pass3 = VisualParityAuditor.audit_parity(
            raw_video=pass1_out,
            master_video=pass3_out,
            timestamp_s=0.5,
            max_mean_diff=0.01
        )
        self.assertTrue(parity_pass1_vs_pass3["passed"])
        self.assertEqual(parity_pass1_vs_pass3["mean_diff"], 0.0, "Multi-pass must have 0.0 diff (strict idempotency)")

    def test_visual_parity_auditor_flags_degradation(self):
        """Tests that VisualParityAuditor correctly catches and flags excessive noise or contrast."""
        source_video = self.temp_dir / "smpte_ref.mp4"
        degraded_video = self.temp_dir / "degraded.mp4"
        
        # Create standard SMPTE test pattern
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "smptebars=duration=1:size=720x1280:rate=30",
            "-c:v", "libx264", str(source_video)
        ], check=True, capture_output=True)

        # Simulate severe multi-pass noise and contrast degradation (analogous to multi-pass De-AI)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(source_video),
            "-vf", "eq=contrast=1.8:saturation=1.6:brightness=0.1,noise=alls=30:allf=t+u",
            "-c:v", "libx264", "-crf", "18", "-preset", "ultrafast",
            str(degraded_video)
        ], check=True, capture_output=True)

        parity = VisualParityAuditor.audit_parity(
            raw_video=source_video,
            master_video=degraded_video,
            timestamp_s=0.5,
            max_mean_diff=8.0
        )
        self.assertFalse(parity["passed"], "VisualParityAuditor must fail when video is degraded")
        self.assertGreater(parity["mean_diff"], 8.0, "Mean diff should exceed 8.0 on degraded video")

    def test_video_9_master_parity_against_stitched_raw(self):
        """Verifies that the restored Video 9 master passes the visual parity gate on unzoomed speaker area."""
        raw_video = resolve_project_path("ALPEREN/alperen-video-9-play-store-bolum-3/stitched_raw.mp4")
        master_video = TESTS_DIR.parent / "outputs/alperen_video_9_play_store_bolum_3_master.mp4"

        if not raw_video.exists() or not master_video.exists():
            self.skipTest("Video 9 test assets not present in environment")

        # Frame at 2.667s (Frame 80) is unzoomed (scale = 1.00x).
        # Crop box isolates the speaker's face and chest (Y: 600-1050, X: 380-700) from overlays (header/subtitles).
        parity = VisualParityAuditor.audit_parity(
            raw_video=raw_video,
            master_video=master_video,
            timestamp_s=2.667,
            crop_box=(600, 380, 1050, 700),
            max_mean_diff=8.0
        )
        VisualParityAuditor.print_parity_report(parity)
        self.assertTrue(parity["passed"], f"Video 9 master must pass Visual Parity Gate! Got: {parity}")
        self.assertLessEqual(parity["mean_diff"], 8.0)


if __name__ == "__main__":
    unittest.main()
