#!/usr/bin/env python3
"""
video-edit/pipeline_reels.py
Klasör bazlı çoklu klip (multi-clip) Reels kurgu CLI'ı.
Kullanım:
  uv run python pipeline_reels.py --folder projects/demo-reel
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
sys.path.insert(0, str(BASE_DIR / "core"))

from multiclip_reels import main

if __name__ == "__main__":
    main()
