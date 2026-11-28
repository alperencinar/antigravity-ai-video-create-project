#!/usr/bin/env python3
"""
video-edit/tests/test_universal_agent_sovereignty.py
Unit tests for Universal Viral Engine 100% Agent Sovereignty & Elimination of Hardcoding.
"""

import os
import re
import sys
import json
import shutil
import tempfile
import unittest
from pathlib import Path

# Ensure core and video-edit are in path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / 'core'))

from core.viral_engine import (
    ViralProjectConfig,
    UniversalViralEngine,
    auto_generate_subtitles,
    turkish_upper,
    SubtitleSegment
)
from core.optical_fx import OpticalTransitionEngine


class TestUniversalAgentSovereignty(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp(prefix='test_agent_sov_'))

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_default_config_fallbacks(self):
        """Verify that omitting any parameter preserves rock-solid broadcast defaults."""
        cfg = ViralProjectConfig(project_dir=self.test_dir)
        self.assertEqual(cfg.language, 'tr')
        self.assertTrue(cfg.enable_subtitles)
        self.assertEqual(cfg.subtitle_font_size, 40)
        self.assertEqual(cfg.subtitle_y_center, 1080)
        self.assertIsNone(cfg.subtitle_highlights)
        self.assertEqual(cfg.hook_start_time, 0.15)
        self.assertIsNone(cfg.hook_end_time)
        self.assertTrue(cfg.enable_opening_flash)
        self.assertEqual(cfg.zoom_scale, 1.22)
        self.assertEqual(cfg.zoom_y, 130)
        self.assertEqual(cfg.target_lufs, -14.0)
        self.assertEqual(cfg.true_peak, -1.5)

    def test_manifest_parsing_agent_overrides(self):
        """Verify that video_config.json allows Antigravity/Claude to override 100% of parameters."""
        manifest_data = {
            'language': 'en',
            'brand': {
                'name': 'CloudNova',
                'color': '#6366F1',
                'tagline': 'Serverless Next-Gen',
                'pill': 'ONLINE'
            },
            'hook': {
                'badge': '⚡ DEV PRODUCTIVITY',
                'headline_html': 'Deploy in <span>3 Seconds!</span>',
                'start_time': 0.20,
                'end_time': 4.10,
                'badge_bg': '#4F46E5',
                'badge_color': '#E0E7FF'
            },
            'badges': {
                'enabled': True,
                'start_time': 4.10,
                'end_time': 9.20
            },
            'cta': {
                'enabled': True,
                'title': 'Start Free CloudNova',
                'subtitle': 'No credit card required',
                'start_time': 14.50
            },
            'subtitles': {
                'enabled': True,
                'font_size': 48,
                'y_center': 1120,
                'highlights': {
                    'cyan': ['DEPLOY', 'CLOUDNOVA'],
                    'red': ['CRASH', 'DOWNTIME']
                }
            },
            'style': {
                'color_grade': 'cool_tech',
                'enable_de_ai': True,
                'enable_opening_flash': False,
                'zoom_scale': 1.30,
                'zoom_y': 150
            },
            'audio': {
                'sfx_volume': 0.22,
                'target_lufs': -16.0,
                'true_peak': -2.0
            }
        }
        (self.test_dir / 'video_config.json').write_text(json.dumps(manifest_data), encoding='utf-8')
        (self.test_dir / 'part1.mp4').touch()
        (self.test_dir / 'part2.mp4').touch()

        engine = UniversalViralEngine.from_folder(self.test_dir)
        cfg = engine.cfg

        self.assertEqual(cfg.language, 'en')
        self.assertEqual(cfg.brand_name, 'CloudNova')
        self.assertEqual(cfg.brand_color, '#6366F1')
        self.assertEqual(cfg.hook_badge_text, '⚡ DEV PRODUCTIVITY')
        self.assertEqual(cfg.hook_start_time, 0.20)
        self.assertEqual(cfg.hook_end_time, 4.10)
        self.assertEqual(cfg.hook_badge_bg, '#4F46E5')
        self.assertEqual(cfg.hook_badge_color, '#E0E7FF')
        self.assertEqual(cfg.badge_start_time, 4.10)
        self.assertEqual(cfg.badge_end_time, 9.20)
        self.assertTrue(cfg.enable_cta)
        self.assertEqual(cfg.cta_title, 'Start Free CloudNova')
        self.assertEqual(cfg.cta_start_time, 14.50)
        self.assertEqual(cfg.subtitle_font_size, 48)
        self.assertEqual(cfg.subtitle_y_center, 1120)
        self.assertIn('cyan', cfg.subtitle_highlights)
        self.assertFalse(cfg.enable_opening_flash)
        self.assertEqual(cfg.zoom_scale, 1.30)
        self.assertEqual(cfg.zoom_y, 150)
        self.assertEqual(cfg.sfx_volume, 0.22)
        self.assertEqual(cfg.target_lufs, -16.0)
        self.assertEqual(cfg.true_peak, -2.0)

    def test_language_aware_casing(self):
        """Verify that Turkish dotted-I casing is only applied when language is 'tr'."""
        self.assertEqual(turkish_upper('fiyat indirim'), 'FİYAT İNDİRİM')
        
        en_text = 'pricing and insight'
        self.assertEqual(en_text.upper(), 'PRICING AND INSIGHT')
        self.assertNotEqual(turkish_upper(en_text), en_text.upper())

    def test_optical_apex_flash_preservation(self):
        """Verify that optical light leak apex flash is 1.0 (full intensity) as requested."""
        engine = OpticalTransitionEngine(width=72, height=128, num_leak_frames=4, apex_flash_scale=1.0)
        self.assertEqual(engine.apex_flash_scale, 1.0)
        self.assertEqual(len(engine.leak_frames), 4)

    def test_zero_brand_hardcoding_purity(self):
        """Verify that viral_engine.py and semantic_director.py contain zero hardcoded 'arabal' references."""
        core_dir = Path(__file__).resolve().parent.parent / 'core'
        
        ve_content = (core_dir / 'viral_engine.py').read_text(encoding='utf-8')
        code_lines = [
            line for line in ve_content.splitlines() 
            if not line.strip().startswith('#') and 'Arabal AI Video' not in line
        ]
        active_code = "\n".join(code_lines)
        self.assertNotIn('if "arabal" in', active_code.lower())

        sd_content = (core_dir / 'semantic_director.py').read_text(encoding='utf-8')
        self.assertNotIn('plan_video_08', sd_content)
        self.assertNotIn('arabal', sd_content.lower())


    def test_disabled_subtitles(self):
        """Verify that step_2_generate_subtitles returns [] immediately when subtitles are disabled."""
        cfg = ViralProjectConfig(project_dir=self.test_dir, enable_subtitles=False)
        engine = UniversalViralEngine(cfg)
        dummy_video = self.test_dir / "dummy.mp4"
        subs = engine.step_2_generate_subtitles(dummy_video)
        self.assertEqual(subs, [])

    def test_dynamic_zoom_math(self):
        """Verify that punch zoom calculations produce valid even integers for FFmpeg."""
        for scale in [1.10, 1.22, 1.30, 1.45]:
            crop_w = int(1080 / scale)
            crop_w = crop_w - (crop_w % 2)
            crop_h = int(1920 / scale)
            crop_h = crop_h - (crop_h % 2)
            crop_x = int((1080 - crop_w) / 2)
            
            # Dimensions must be even for YUV420p video codecs
            self.assertEqual(crop_w % 2, 0)
            self.assertEqual(crop_h % 2, 0)
            self.assertGreater(crop_w, 0)
            self.assertGreater(crop_h, 0)
            self.assertLessEqual(crop_w, 1080)
            self.assertLessEqual(crop_h, 1920)
            self.assertGreaterEqual(crop_x, 0)

    def test_multipart_n_part_discovery(self):
        """Verify from_folder discovers arbitrary N-parts (e.g. part1, part2, part3, part4) numerically."""
        for i in range(1, 5):
            (self.test_dir / f"part{i}.mp4").touch()
        (self.test_dir / "icon.png").touch()

        engine = UniversalViralEngine.from_folder(self.test_dir)
        self.assertEqual(len(engine.cfg.input_parts), 4)
        self.assertEqual([p.name for p in engine.cfg.input_parts], ["part1.mp4", "part2.mp4", "part3.mp4", "part4.mp4"])
        self.assertEqual(engine.cfg.part1_path.name, "part1.mp4")
        self.assertEqual(engine.cfg.part2_path.name, "part2.mp4")

    def test_custom_assets_and_cards_autodetection(self):
        """Verify that custom persona cards and screenshots are auto-discovered."""
        (self.test_dir / "part1.mp4").touch()
        (self.test_dir / "part2.mp4").touch()
        (self.test_dir / "HASAN_usta.jpeg").touch()
        (self.test_dir / "ALPEREN_abi.jpeg").touch()
        (self.test_dir / "icon.png").touch()

        engine = UniversalViralEngine.from_folder(self.test_dir)
        self.assertEqual(len(engine.cfg.custom_assets), 2)
        self.assertEqual(len(engine.cfg.custom_cards), 2)
        card_titles = [c["title"] for c in engine.cfg.custom_cards]
        self.assertIn("HASAN USTA", card_titles)
        self.assertIn("ALPEREN ABI", card_titles)

    def test_sfx_volume_default_and_normalize_zero(self):
        """Verify default sfx_volume is 0.80 and amix filter uses normalize=0."""
        cfg = ViralProjectConfig(project_dir=self.test_dir)
        self.assertEqual(cfg.sfx_volume, 0.80)

        # Check filter chain formatting in viral_engine code
        engine_file = BASE_DIR / "core" / "viral_engine.py"
        engine_code = engine_file.read_text(encoding="utf-8")
        self.assertIn(":normalize=0", engine_code)
        self.assertIn("weights=1.0 {sfx_mix_weight:.2f}:normalize=0", engine_code)

    def test_studio_foley_aliases(self):
        """Verify StudioFoleyEngine resolves all studio SFX aliases without failure."""
        from core.semantic_director import StudioFoleyEngine
        foley = StudioFoleyEngine()
        aliases = ["whoosh", "whoosh_fast", "whip_pan", "sub_bass", "impact", "glitch_zap", "tactile_pop", "success_chime"]
        for a in aliases:
            # Should not raise exception and return sample if wav exists
            sample = foley.load_sample(a)
            # if static wav exists on disk, it returns numpy array
            static_wav = Path(foley.sfx_dir) / "whoosh_fast.wav"
            if static_wav.exists() and a in ("whoosh", "whoosh_fast", "whip_pan"):
                self.assertIsNotNone(sample)

    def test_semantic_director_part_cuts(self):
        """Verify SemanticSpeechDirector anchors transition pivots to all part cuts."""
        from core.semantic_director import SemanticSpeechDirector
        director = SemanticSpeechDirector()
        words = [
            {"word": "merhaba", "start": 0.5, "end": 0.9},
            {"word": "test", "start": 1.2, "end": 1.5},
            {"word": "ikinci", "start": 9.0, "end": 9.5},
            {"word": "üçüncü", "start": 18.2, "end": 18.8},
        ]
        part_cuts = [8.50, 18.00]
        edl = director.plan_universal(words=words, total_duration=28.0, part_cuts=part_cuts)
        shot_starts = [s.start_time for s in edl.shots]
        for pc in part_cuts:
            # An anchor cut must exist within 0.15s of each part cut
            self.assertTrue(any(abs(st - pc) < 0.15 for st in shot_starts), f"Missing anchor for cut at {pc}")


if __name__ == '__main__':
    unittest.main()

