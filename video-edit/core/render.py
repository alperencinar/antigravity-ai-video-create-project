#!/usr/bin/env python3
"""
core/render.py
Unified Master Video Rendering Engine for EDL and Composite Workflows.

Features:
- Seamless integration with helpers/render.py (HDR-to-SDR, 2-pass Loudnorm, Rotation safety).
- De-AI Post-Processing & C2PA Forensic Sterilization via MasterPostProcessor.
- Backward-compatible segment extraction with 30ms anti-pop fades.
- PTS-shifted overlay compositing and subtitles.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

BASE_DIR = Path(__file__).parent.parent.resolve()
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
if str(BASE_DIR / "helpers") not in sys.path:
    sys.path.insert(0, str(BASE_DIR / "helpers"))

from helpers.render import (
    SUB_FORCE_STYLE,
    HDR_TRANSFERS,
    TONEMAP_CHAIN,
    LOUDNORM_I,
    LOUDNORM_TP,
    LOUDNORM_LRA,
    run,
    resolve_grade_filter,
    resolve_path,
    is_hdr_source,
    is_portrait_source,
    parse_fps,
    probe_source_fps,
    extract_segment,
    extract_all_segments,
    concat_segments,
    build_master_srt,
    measure_loudness,
    apply_loudnorm_two_pass,
    build_final_composite,
    main as helper_render_main,
)
from core.post_processor import MasterPostProcessor


def extract_segment_with_fades(
    source_video: Path,
    out_segment: Path,
    start: float,
    end: float,
    grade_filter: str = ""
) -> None:
    """Extract a single cut range with 30ms anti-pop audio fades."""
    dur = end - start
    extract_segment(
        source=source_video,
        seg_start=start,
        duration=dur,
        grade_filter=grade_filter,
        out_path=out_segment
    )


def apply_overlays_and_subtitles(
    base_video: Path,
    out_final: Path,
    overlays: Optional[List[Dict[str, Any]]] = None,
    subtitle_srt: Optional[Path] = None,
    preview: bool = False,
    enable_de_ai: bool = True
) -> None:
    """
    Composite overlays and subtitles on top of base video,
    followed by mandatory De-AI sterilization if enabled.
    """
    edit_dir = base_video.parent
    tmp_out = out_final.with_suffix(".temp_rendered.mp4")

    # Map overlay format if needed
    normalized_overlays = []
    for ov in (overlays or []):
        normalized_overlays.append({
            "file": ov.get("file", ov.get("path")),
            "start_in_output": ov.get("start_in_output", ov.get("start", 0.0)),
            "duration": ov.get("duration", 5.0)
        })

    build_final_composite(
        base_path=base_video,
        overlays=normalized_overlays,
        subtitles_path=subtitle_srt,
        out_path=tmp_out,
        edit_dir=edit_dir
    )

    if enable_de_ai:
        MasterPostProcessor.finalize(
            rendered_video=tmp_out,
            output_video=out_final,
            enable_de_ai=True,
            verify=False
        )
        tmp_out.unlink(missing_ok=True)
    else:
        tmp_out.replace(out_final)


def main():
    helper_render_main()


if __name__ == "__main__":
    main()
