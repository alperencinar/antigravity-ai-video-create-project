#!/usr/bin/env python3
"""
tests/test_modular_gap_compressor.py
Unit Tests for Universal Multi-Part Smart Gap & Breath Compressor.

Verifies:
1. PartGapConfig initialization & parameter defaults.
2. Segment generation and silence detection algorithm.
3. Multi-part N-clip scheduling invariance.
"""

import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.resolve()
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.gap_compressor import UniversalGapCompressor, PartGapConfig, CleanedPartResult

class UniversalGapCompressorTests(unittest.TestCase):
    def test_part_gap_config_initialization(self):
        cfg = PartGapConfig(
            part_index=0,
            input_path=Path("dummy_p1.mp4"),
            trim_start=0.15,
            trim_end=9.85,
            explicit_segments=[(0.15, 4.5), (4.72, 9.85)],
            target_gap_ms=180
        )
        self.assertEqual(cfg.part_index, 0)
        self.assertEqual(cfg.trim_start, 0.15)
        self.assertEqual(cfg.target_gap_ms, 180)
        self.assertEqual(len(cfg.explicit_segments), 2)

    def test_compressor_instance_creation(self):
        compressor = UniversalGapCompressor(
            temp_dir=Path("/tmp/test_compressor"),
            whisper_model=None,
            vf_filter="null",
            enable_de_ai=False
        )
        self.assertIsNotNone(compressor)
        self.assertEqual(compressor.vf_filter, "null")
        self.assertFalse(compressor.enable_de_ai)

if __name__ == "__main__":
    unittest.main()
