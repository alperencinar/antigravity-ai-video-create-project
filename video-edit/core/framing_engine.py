#!/usr/bin/env python3
"""
video-edit/core/framing_engine.py
Universal Multi-Dimensional Framing & Layout Engine for Viral Short-Form Video.
Supports:
1. Circular PIP Facecam (320x320 antialiased circular avatar with brand neon glow border)
2. 50/50 Vertical Split Screen (1080x960 top, 1080x960 bottom, 4px brand neon divider)
3. 50/50 Horizontal Split Screen (540x1920 left, 540x1920 right, 4px brand neon divider)
4. Dynamic Timeline State Machine (Full Speaker -> PIP over App -> Split -> Full CTA)
"""

import os
import subprocess
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
from PIL import Image, ImageDraw


class UniversalFramingEngine:
    """Universal framing and multi-layer composition engine."""

    def __init__(
        self,
        width: int = 1080,
        height: int = 1920,
        brand_color: str = "#10B981"
    ):
        self.width = width
        self.height = height
        self.brand_color = brand_color
        self.brand_rgb = self._hex_to_rgb(brand_color)

    @staticmethod
    def _hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
        hex_clean = hex_str.lstrip("#")
        if len(hex_clean) == 3:
            hex_clean = "".join(c * 2 for c in hex_clean)
        try:
            return (
                int(hex_clean[0:2], 16),
                int(hex_clean[2:4], 16),
                int(hex_clean[4:6], 16)
            )
        except Exception:
            return (16, 185, 129)

    def generate_pip_assets(
        self,
        temp_dir: Path,
        diameter: int = 320,
        border_width: int = 4
    ) -> Tuple[Path, Path]:
        """
        Generates 4x super-sampled antialiased circle mask (L-mode)
        and glowing neon border ring (RGBA) for hardware-accelerated alphamerge.
        """
        temp_dir.mkdir(parents=True, exist_ok=True)
        scale = 4
        big_d = diameter * scale
        big_border = border_width * scale

        # 1. Antialiased Circle Mask
        big_mask = Image.new("L", (big_d, big_d), 0)
        draw_m = ImageDraw.Draw(big_mask)
        draw_m.ellipse((0, 0, big_d, big_d), fill=255)
        mask = big_mask.resize((diameter, diameter), Image.Resampling.LANCZOS)
        mask_path = temp_dir / "pip_circle_mask.png"
        mask.save(mask_path)

        # 2. Glowing Neon Border Ring (RGBA)
        big_ring = Image.new("RGBA", (big_d, big_d), (0, 0, 0, 0))
        draw_r = ImageDraw.Draw(big_ring)
        offset = big_border // 2
        draw_r.ellipse(
            (offset, offset, big_d - offset, big_d - offset),
            outline=(*self.brand_rgb, 255),
            width=big_border
        )
        ring = big_ring.resize((diameter, diameter), Image.Resampling.LANCZOS)
        ring_path = temp_dir / "pip_neon_ring.png"
        ring.save(ring_path)

        return mask_path, ring_path

    def build_pip_filtergraph(
        self,
        diameter: int = 320,
        position: str = "top_right",
        custom_pos: Optional[Tuple[int, int]] = None,
        enable_interval: Optional[Tuple[float, float]] = None
    ) -> Tuple[str, Tuple[int, int]]:
        """
        Builds FFmpeg filtergraph segments for circular facecam PIP overlay.
        Inputs expected:
          [0:v] = Main background (e.g. screen recording / app demo)
          [1:v] = Speaker video
          [2:v] = Circle mask PNG
          [3:v] = Neon ring PNG
        """
        # Safe-zone positions in 1080x1920:
        # Top-right: X=700, Y=220 (avoids TikTok top icons and right rail)
        # Bottom-right: X=700, Y=1380 (above bottom CTA / caption zone)
        # Top-left: X=60, Y=220
        # Bottom-left: X=60, Y=1380
        pos_map = {
            "top_right": (700, 220),
            "bottom_right": (700, 1380),
            "top_left": (60, 220),
            "bottom_left": (60, 1380),
        }
        x, y = custom_pos if custom_pos else pos_map.get(position, (700, 220))

        enable_clause = ""
        if enable_interval:
            st, et = enable_interval
            enable_clause = f":enable='between(t,{st:.3f},{et:.3f})'"

        # Filtergraph segments:
        # 1. Scale and center-crop speaker to exact diameter square
        # 2. Apply alphamerge with circular mask
        # 3. Overlay neon ring
        # 4. Overlay onto base video with timing enable
        fg = (
            f"[1:v]scale={diameter}:{diameter}:force_original_aspect_ratio=increase,"
            f"crop={diameter}:{diameter}[spk_sq];"
            f"[spk_sq][2:v]alphamerge[spk_circle];"
            f"[spk_circle][3:v]overlay=0:0[spk_pip_ready];"
            f"[0:v][spk_pip_ready]overlay=x={x}:y={y}{enable_clause}:eof_action=repeat[v_pip_out]"
        )
        return fg, (x, y)

    def build_split_vertical_filtergraph(
        self,
        border_px: int = 4
    ) -> str:
        """
        Builds 50/50 vertical split-screen filtergraph.
        Inputs:
          [0:v] = Top video (1080x960)
          [1:v] = Bottom video (1080x960)
        Draws brand neon dividing line at Y=958 (height=4).
        """
        half_h = self.height // 2
        line_y = half_h - (border_px // 2)
        hex_color = self.brand_color.lstrip("#")

        fg = (
            f"[0:v]scale={self.width}:{half_h}:force_original_aspect_ratio=increase,"
            f"crop={self.width}:{half_h}[v_top];"
            f"[1:v]scale={self.width}:{half_h}:force_original_aspect_ratio=increase,"
            f"crop={self.width}:{half_h}[v_bottom];"
            f"[v_top][v_bottom]vstack=inputs=2[v_stacked];"
            f"[v_stacked]drawbox=x=0:y={line_y}:w={self.width}:h={border_px}:color=0x{hex_color}@1:t=fill[v_split_out]"
        )
        return fg

    def build_split_horizontal_filtergraph(
        self,
        border_px: int = 4
    ) -> str:
        """
        Builds 50/50 horizontal split-screen filtergraph (Comparison mode).
        Inputs:
          [0:v] = Left video (540x1920)
          [1:v] = Right video (540x1920)
        Draws brand neon dividing line at X=538 (width=4).
        """
        half_w = self.width // 2
        line_x = half_w - (border_px // 2)
        hex_color = self.brand_color.lstrip("#")

        fg = (
            f"[0:v]scale={half_w}:{self.height}:force_original_aspect_ratio=increase,"
            f"crop={half_w}:{self.height}[v_left];"
            f"[1:v]scale={half_w}:{self.height}:force_original_aspect_ratio=increase,"
            f"crop={half_w}:{self.height}[v_right];"
            f"[v_left][v_right]hstack=inputs=2[v_hstacked];"
            f"[v_hstacked]drawbox=x={line_x}:y=0:w={border_px}:h={self.height}:color=0x{hex_color}@1:t=fill[v_split_out]"
        )
        return fg
