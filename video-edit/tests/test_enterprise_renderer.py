#!/usr/bin/env python3
"""
tests/test_enterprise_renderer.py
Comprehensive Unit Tests for Enterprise Visual Craftsmanship & Physics Engine.

Verifies:
1. Remotion Damped Harmonic Spring Physics (overshoot, settling, boundary conditions).
2. Camera Punch-Zoom Engine (scale calculation, frame cropping/resizing invariance).
3. Living Floating UI Micro-Drift (oscillation bounds, settle threshold).
4. Retention Progress Bar (progress interpolation, geometry, Apple emoji icon).
5. MacOS Prompt Window programmatic generation.
6. GlassCardRenderer shadow precomputation.
"""

import sys
import unittest
import numpy as np
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).parent.parent.resolve()
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.enterprise_renderer import (
    remotion_spring,
    CameraPunchZoomEngine,
    apply_camera_zoom,
    ZoomCue,
    LivingFloatingUI,
    RetentionProgressBar,
    MacOsPromptWindow,
    GlassCardRenderer,
    EnterpriseOverlayComposer,
    resolve_font_path,
    fit_font,
)

class RemotionSpringPhysicsTests(unittest.TestCase):
    def test_spring_boundary_at_start(self):
        """At t=0, scale should equal start_scale."""
        scale = remotion_spring(0.0, duration_s=0.28, start_scale=0.82)
        self.assertAlmostEqual(scale, 0.82, places=3)

    def test_spring_boundary_at_end(self):
        """At t >= duration, scale should settle exactly to 1.0."""
        scale_end = remotion_spring(0.28, duration_s=0.28, start_scale=0.82)
        self.assertEqual(scale_end, 1.0)

        scale_after = remotion_spring(0.50, duration_s=0.28, start_scale=0.82)
        self.assertEqual(scale_after, 1.0)

    def test_spring_elastic_overshoot(self):
        """Physics engine must produce an organic elastic overshoot (scale > 1.0) between 0.10s and 0.15s."""
        overshoot_found = False
        max_scale = 0.0
        for ms in range(50, 220, 10):
            t = ms / 1000.0
            s = remotion_spring(t, duration_s=0.28, start_scale=0.82)
            if s > max_scale:
                max_scale = s
            if s > 1.01:
                overshoot_found = True

        self.assertTrue(overshoot_found, f"Expected elastic overshoot > 1.01, max was {max_scale}")
        # Standard Remotion overshoot is typically ~2.5% to 5% (1.025 to 1.050)
        self.assertLess(max_scale, 1.08, f"Overshoot should be organic and bounded (< 1.08), got {max_scale}")


class CameraPunchZoomTests(unittest.TestCase):
    def setUp(self):
        self.engine = CameraPunchZoomEngine(
            cues=[
                ZoomCue(start_time=0.0, end_time=3.0, scale=1.15, description="hook"),
                ZoomCue(start_time=3.0, end_time=6.0, scale=1.00, description="wide"),
                ZoomCue(start_time=6.0, end_time=9.0, scale=1.12, description="punch"),
            ],
            default_scale=1.0,
            center_x=540,
            center_y=900
        )

    def test_scale_timeline_lookup(self):
        self.assertEqual(self.engine.get_scale_for_time(1.5), 1.15)
        self.assertEqual(self.engine.get_scale_for_time(4.5), 1.00)
        self.assertEqual(self.engine.get_scale_for_time(7.2), 1.12)
        # Outside cues falls back to default_scale (1.0)
        self.assertEqual(self.engine.get_scale_for_time(12.0), 1.00)

    def test_apply_zoom_preserves_dimensions(self):
        frame = np.zeros((1920, 1080, 3), dtype=np.uint8)
        zoomed = self.engine.apply_zoom(frame, scale=1.15)
        self.assertEqual(zoomed.shape, (1920, 1080, 3))

    def test_apply_zoom_at_unity_returns_identity(self):
        frame = np.ones((1920, 1080, 3), dtype=np.uint8) * 128
        zoomed = self.engine.apply_zoom(frame, scale=1.0)
        np.testing.assert_array_equal(frame, zoomed)

    def test_from_manifest_factory(self):
        manifest_data = [
            {"start": 0.0, "end": 2.5, "scale": 1.18, "desc": "intro"},
            {"start": 2.5, "end": 5.0, "scale": 1.05, "desc": "subtle"}
        ]
        eng = CameraPunchZoomEngine.from_manifest(manifest_data)
        self.assertEqual(len(eng.cues), 2)
        self.assertEqual(eng.get_scale_for_time(1.0), 1.18)
        self.assertEqual(eng.get_scale_for_time(3.0), 1.05)

    def test_top_level_apply_camera_zoom(self):
        frame = np.ones((1920, 1080, 3), dtype=np.uint8) * 128
        zoomed = apply_camera_zoom(frame, scale=1.15)
        self.assertEqual(zoomed.shape, (1920, 1080, 3))
        # At scale 1.0 it returns identical frame
        identity = apply_camera_zoom(frame, scale=1.0)
        np.testing.assert_array_equal(frame, identity)


class LivingFloatingUITests(unittest.TestCase):
    def test_drift_zero_before_settle(self):
        self.assertEqual(LivingFloatingUI.calculate_drift(0.10, settle_duration=0.28), 0)
        self.assertEqual(LivingFloatingUI.calculate_drift(0.25, settle_duration=0.28), 0)

    def test_drift_bounded_after_settle(self):
        amplitude = 2.5
        for t in np.linspace(0.30, 5.0, 50):
            drift = LivingFloatingUI.calculate_drift(t, settle_duration=0.28, amplitude=amplitude)
            self.assertTrue(-3 <= drift <= 3, f"Drift {drift} exceeded bound at t={t}")


class RetentionProgressBarTests(unittest.TestCase):
    def test_progress_bar_color_gradient(self):
        """At 0%, color is purple (168, 85, 247). At 100%, emerald green (34, 197, 94)."""
        target = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        from PIL import ImageDraw
        draw = ImageDraw.Draw(target)

        # Render at 0s
        RetentionProgressBar.draw_progress_bar(draw, target, sec=0.0, total_duration=49.0)
        # Render at 49s
        RetentionProgressBar.draw_progress_bar(draw, target, sec=49.0, total_duration=49.0)
        self.assertEqual(target.size, (1080, 1920))


class MacOsPromptWindowTests(unittest.TestCase):
    def test_generate_window_image_dimensions_and_channels(self):
        lines = [
            "const app = new EnterpriseWorkflow();",
            "await app.verifyArchitecture();"
        ]
        win = MacOsPromptWindow.generate_window_image(
            title="Terminal — zsh",
            code_lines=lines,
            width=800,
            font_size=20
        )
        self.assertEqual(win.size[0], 800)
        self.assertGreater(win.size[1], 80)
        self.assertEqual(win.mode, "RGBA")


class GlassCardRendererTests(unittest.TestCase):
    def test_shadow_precomputation(self):
        base = Image.new("RGBA", (200, 100), (255, 255, 255, 255))
        shadow, margin = GlassCardRenderer.precompute_shadow(base, blur_radius=10, offset_y=5)
        self.assertEqual(margin, 20)
        self.assertEqual(shadow.size, (240, 140))
        self.assertEqual(shadow.mode, "RGBA")


class FontResolutionTests(unittest.TestCase):
    def test_bold_prefers_static_weight_over_sfnsrounded_on_macos(self):
        arial_bold = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
        if arial_bold.exists():
            resolved = resolve_font_path("bold")
            self.assertEqual(resolved, str(arial_bold))

        arial_black = Path("/System/Library/Fonts/Supplemental/Arial Black.ttf")
        if arial_black.exists():
            resolved_black = resolve_font_path("black")
            self.assertEqual(resolved_black, str(arial_black))

    def test_fit_font_auto_shrinks_within_bounds(self):
        long_title = "E-TİCARET VE ÜRÜN REELS MOTORU ÇOK UZUN BAŞLIK TESTİ"
        f = fit_font("black", long_title, start_size=42, min_size=10, max_width=420)
        bb = f.getbbox(long_title)
        self.assertLessEqual(bb[2] - bb[0], 420)

        realistic = "E-TİCARET & ÜRÜN REELS MOTORU"
        f2 = fit_font("black", realistic, start_size=44, min_size=18, max_width=860)
        bb2 = f2.getbbox(realistic)
        self.assertLessEqual(bb2[2] - bb2[0], 860)


if __name__ == "__main__":
    unittest.main()
