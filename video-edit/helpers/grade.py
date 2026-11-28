"""Apply a color grade to a video via ffmpeg filter chain.

Unified facade re-exporting from core.grade for zero code drift and 100% backward compatibility.
"""

from __future__ import annotations
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.resolve()
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
if str(Path(__file__).parent.resolve()) not in sys.path:
    sys.path.insert(0, str(Path(__file__).parent.resolve()))

from core.grade import (
    PRESETS,
    GRADE_PRESETS,
    get_preset,
    auto_grade_for_clip,
    apply_grade,
    main,
)

if __name__ == "__main__":
    main()
