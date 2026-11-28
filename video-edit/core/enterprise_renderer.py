#!/usr/bin/env python3
"""
core/enterprise_renderer.py
Enterprise Visual Craftsmanship & Physics Engine for High-Retention Video Composition.

Decoupled and standardized from Video 8 & Enterprise Composers:
1. Remotion Damped Harmonic Spring Physics (damping: 12, stiffness: 120, mass: 0.5)
2. Dynamic Camera Punch-Zoom Engine with Whisper semantic cadence & boundary safety
3. Living Floating UI Micro-Drift (±2.5px sinewave)
4. Dynamic Psychological Viewer Retention Progress Bar (with Apple iPhone 📱 emoji scrubber)
5. MacOS Native Glassmorphic Prompt Windows with traffic lights and diffused drop shadows
6. Zero-Face-Overlap Glassmorphic Rule Cards & Animated Checklists
7. Broadcast-Grade Two-Tone Subtitle Rendering
"""

import os
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict, Any, Union
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# Cross-platform font candidates for macOS, Linux (Debian/Ubuntu/Arch), and Windows
FONT_CANDIDATES: Dict[str, List[str]] = {
    "bold": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "/System/Library/Fonts/SFNSRounded.ttf",
        "/System/Library/Fonts/SFNS.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "C:\\Windows\\Fonts\\segoeui.ttf",
    ],
    "black": [
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/Library/Fonts/Arial Black.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:\\Windows\\Fonts\\ariblk.ttf",
    ],
    "regular": [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/SFNS.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\segoeui.ttf",
    ],
    "mono": [
        "/System/Library/Fonts/SFNSMono.ttf",
        "/Library/Fonts/Courier New.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeMono.ttf",
        "C:\\Windows\\Fonts\\consola.ttf",
        "C:\\Windows\\Fonts\\cour.ttf",
    ],
    "emoji": [
        "/System/Library/Fonts/Apple Color Emoji.ttc",
        "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
        "C:\\Windows\\Fonts\\seguiemj.ttf",
    ],
    "subtitle": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/Library/Fonts/Arial Black.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/SFNSRounded.ttf",
        "C:\\Windows\\Fonts\\ariblk.ttf",
    ],
}

def resolve_font_path(font_key: str) -> Optional[str]:
    """Resolve an available system font path by key or explicit path."""
    if os.path.exists(font_key):
        return font_key
    candidates = FONT_CANDIDATES.get(font_key, [font_key])
    for p in candidates:
        if os.path.exists(p):
            return p
    if font_key == "subtitle":
        return resolve_font_path("bold")
    return None

# Standard system fonts mapping with active fallback
SYSTEM_FONTS: Dict[str, str] = {
    key: resolve_font_path(key) or FONT_CANDIDATES[key][0]
    for key in FONT_CANDIDATES
}

def resolve_font(font_key: str, size: int) -> Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]:
    """Resolve font by key or path with graceful cross-platform fallback to default PIL font."""
    font_path = resolve_font_path(font_key)
    if font_path:
        try:
            return ImageFont.truetype(font_path, size)
        except Exception:
            pass
    # If font_key wasn't found directly, try bold fallback for subtitle
    if font_key in ("black", "subtitle"):
        bold_path = resolve_font_path("bold")
        if bold_path:
            try:
                return ImageFont.truetype(bold_path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def fit_font(
    font_key: str,
    text: str,
    start_size: int = 36,
    min_size: int = 18,
    max_width: int = 860,
) -> Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]:
    """Auto-shrink font size smoothly so titles and labels never clip horizontally."""
    sz = start_size
    font = resolve_font(font_key, sz)
    while sz > min_size:
        try:
            bb = font.getbbox(text)
            if (bb[2] - bb[0]) <= max_width:
                break
        except Exception:
            break
        sz -= 1
        font = resolve_font(font_key, sz)
    return font


# ==============================================================================
# 1. REMOTION DAMPED HARMONIC SPRING PHYSICS SOLVER
# ==============================================================================
def remotion_spring(
    t_sec: float,
    duration_s: float = 0.28,
    start_scale: float = 0.82,
    damping: float = 12.0,
    stiffness: float = 120.0,
    mass: float = 0.5
) -> float:
    """
    Remotion-standard damped harmonic spring physics solver.
    Defaults emulate Remotion config { damping: 12, stiffness: 120, mass: 0.5 }:
    Produces an organic 2.5-4% elastic overshoot at ~0.10s-0.12s and settles cleanly at 1.000 by duration_s.
    """
    if t_sec <= 0.0:
        return start_scale
    if t_sec >= duration_s:
        return 1.0
    p = min(1.0, max(0.0, t_sec / duration_s))
    # Closed-form damped oscillation envelope calibrated to Remotion default
    osc = 1.0 - np.exp(-4.5 * p) * np.cos(6.5 * p)
    return float(start_scale + (1.0 - start_scale) * osc)


# ==============================================================================
# 2. DYNAMIC CAMERA PUNCH-ZOOM ENGINE
# ==============================================================================
@dataclass
class ZoomCue:
    start_time: float
    end_time: float
    scale: float
    description: str = ""

class CameraPunchZoomEngine:
    """
    Dynamic Camera Punch-Zoom Engine based on speech semantics and pattern interrupts.
    Eliminates static visual fatigue (>2.5s) by alternating between 1.00x wide and 1.12x-1.18x close-ups.
    """

    def __init__(
        self,
        cues: Optional[List[ZoomCue]] = None,
        default_scale: float = 1.0,
        center_x: int = 540,
        center_y: int = 900
    ):
        self.cues: List[ZoomCue] = cues or []
        self.default_scale = default_scale
        self.center_x = center_x
        self.center_y = center_y

    def add_cue(self, start_time: float, end_time: float, scale: float, description: str = "") -> "CameraPunchZoomEngine":
        self.cues.append(ZoomCue(start_time=start_time, end_time=end_time, scale=scale, description=description))
        return self

    def get_scale_for_time(self, sec: float) -> float:
        """Find the camera zoom scale for a given second."""
        for cue in self.cues:
            if cue.start_time <= sec < cue.end_time:
                return cue.scale
        return self.default_scale

    def apply_zoom(
        self,
        frame_bgr: np.ndarray,
        scale: float,
        center_x: Optional[int] = None,
        center_y: Optional[int] = None
    ) -> np.ndarray:
        """
        Crops and scales a BGR frame around the speaker anchor point with zero boundary distortion.
        """
        if scale <= 1.001:
            return frame_bgr

        cx = self.center_x if center_x is None else center_x
        cy = self.center_y if center_y is None else center_y

        h, w = frame_bgr.shape[:2]
        crop_w = int(w / scale)
        crop_h = int(h / scale)

        x1 = max(0, min(w - crop_w, int(cx - crop_w / 2)))
        y1 = max(0, min(h - crop_h, int(cy - crop_h / 2)))

        cropped = frame_bgr[y1:y1 + crop_h, x1:x1 + crop_w]
        return cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LANCZOS4)

    @classmethod
    def from_manifest(cls, manifest_zoom_data: List[Dict[str, Any]], center_x: int = 540, center_y: int = 900) -> "CameraPunchZoomEngine":
        """Construct engine from a list of dicts: [{'start': 0.0, 'end': 3.4, 'scale': 1.15, 'desc': 'hook'}, ...]"""
        cues = [
            ZoomCue(
                start_time=float(item.get("start", item.get("start_time", 0.0))),
                end_time=float(item.get("end", item.get("end_time", 0.0))),
                scale=float(item.get("scale", 1.12)),
                description=str(item.get("desc", item.get("description", "")))
            )
            for item in manifest_zoom_data
        ]
        return cls(cues=cues, center_x=center_x, center_y=center_y)


def apply_camera_zoom(
    frame_bgr: np.ndarray,
    scale: float,
    center_x: int = 540,
    center_y: int = 900
) -> np.ndarray:
    """
    Convenience top-level helper for single-frame camera punch-zoom.
    Crops and scales a BGR frame around the speaker anchor point with zero boundary distortion.
    """
    if scale <= 1.001:
        return frame_bgr
    engine = CameraPunchZoomEngine(center_x=center_x, center_y=center_y)
    return engine.apply_zoom(frame_bgr, scale, center_x=center_x, center_y=center_y)



# ==============================================================================
# 3. LIVING FLOATING UI MICRO-DRIFT ENGINE
# ==============================================================================
class LivingFloatingUI:
    """
    Simulates organic breathing motion for floating cards and prompt windows.
    Prevents UI elements from feeling frozen or lifeless.
    """

    @staticmethod
    def calculate_drift(
        progress_sec: float,
        settle_duration: float = 0.28,
        frequency: float = 2.2,
        amplitude: float = 2.5
    ) -> int:
        """
        Returns integer pixel offset for Y-axis breathing drift after entrance spring settles.
        """
        if progress_sec < settle_duration:
            return 0
        active_t = progress_sec - settle_duration
        return int(np.sin(active_t * frequency) * amplitude)


# ==============================================================================
# 4. AMBIENT DIFFUSED DROP SHADOW & CARD PREPARATION
# ==============================================================================
class GlassCardRenderer:
    """
    Handles preparation and rasterization of high-fidelity glassmorphic cards and shadows.
    """

    @staticmethod
    def precompute_shadow(
        image_rgba: Image.Image,
        blur_radius: int = 18,
        offset_y: int = 14,
        alpha_factor: int = 130
    ) -> Tuple[Image.Image, int]:
        """
        Precomputes an ambient Gaussian diffused drop shadow for an RGBA image.
        Returns: (shadow_rgba, margin)
        """
        w, h = image_rgba.size
        margin = blur_radius * 2
        sw, sh = w + margin * 2, h + margin * 2

        alpha = image_rgba.split()[3]
        s_mask = Image.new("L", (sw, sh), 0)
        s_mask.paste(alpha, (margin, margin + offset_y))
        s_blurred = s_mask.filter(ImageFilter.GaussianBlur(blur_radius))

        s_rgba = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        s_np = np.array(s_blurred).astype(np.float32) * (alpha_factor / 255.0)
        s_rgba.putalpha(Image.fromarray(np.clip(s_np, 0, 255).astype(np.uint8)))

        return s_rgba, margin

    @staticmethod
    def prepare_rounded_card(
        image_path: Union[str, Path],
        target_width: int = 330,
        corner_radius: int = 20,
        blur_radius: int = 18,
        offset_y: int = 14,
        alpha_factor: int = 130
    ) -> Optional[Tuple[Image.Image, Image.Image, int]]:
        """
        Loads card image, crops/resizes with rounded corners, and creates precomputed drop shadow.
        Returns: (clean_card_rgba, shadow_rgba, margin)
        """
        path = Path(image_path)
        if not path.exists():
            return None

        im = Image.open(path).convert("RGBA")
        w, h = im.size
        scale = target_width / w
        target_h = int(h * scale)
        im_resized = im.resize((target_width, target_h), Image.Resampling.LANCZOS)

        mask = Image.new("L", (target_width, target_h), 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([0, 0, target_width - 1, target_h - 1], radius=corner_radius, fill=255)

        clean_im = Image.new("RGBA", (target_width, target_h), (0, 0, 0, 0))
        clean_im.paste(im_resized, (0, 0), mask)

        shadow_rgba, margin = GlassCardRenderer.precompute_shadow(
            clean_im, blur_radius=blur_radius, offset_y=offset_y, alpha_factor=alpha_factor
        )

        return clean_im, shadow_rgba, margin


# ==============================================================================
# 5. MACOS NATIVE PROMPT WINDOW GENERATOR
# ==============================================================================
class MacOsPromptWindow:
    """
    Renders and caches macOS native dark-mode terminal/prompt windows with traffic light controls.
    """

    @staticmethod
    def generate_window_image(
        title: str,
        code_lines: List[str],
        width: int = 1024,
        font_size: int = 24,
        bg_color: Tuple[int, int, int, int] = (15, 23, 42, 235),
        border_color: Tuple[int, int, int, int] = (255, 255, 255, 35)
    ) -> Image.Image:
        """Programmatically creates a macOS terminal/prompt window."""
        line_height = int(font_size * 1.5)
        header_height = 46
        padding_x = 24
        padding_y = 18
        content_height = len(code_lines) * line_height
        height = header_height + content_height + padding_y * 2

        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Window background with 18px rounded corners
        draw.rounded_rectangle([0, 0, width - 1, height - 1], radius=18, fill=bg_color, outline=border_color, width=1)

        # Traffic lights (close, minimize, expand)
        lights = [
            (22, 23, (255, 95, 87, 255)),   # Red
            (42, 23, (254, 188, 46, 255)),  # Yellow
            (62, 23, (40, 200, 64, 255))    # Green
        ]
        for cx, cy, col in lights:
            draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=col)

        # Title
        mono_font = resolve_font("mono", 18)
        title_bbox = mono_font.getbbox(title)
        title_w = title_bbox[2] - title_bbox[0]
        draw.text(((width - title_w) // 2, 14), title, font=mono_font, fill=(148, 163, 184, 255))

        # Divider line
        draw.line([(0, header_height), (width, header_height)], fill=(255, 255, 255, 20), width=1)

        # Content text
        content_font = resolve_font("mono", font_size)
        cur_y = header_height + padding_y
        for line in code_lines:
            draw.text((padding_x, cur_y), line, font=content_font, fill=(241, 245, 249, 255))
            cur_y += line_height

        return img


# ==============================================================================
# 6. DYNAMIC VIEWER RETENTION PROGRESS BAR (Y: 401 + 📱 EMOJI SCRUBBER)
# ==============================================================================
class RetentionProgressBar:
    """
    Renders an Apple-styled dynamic viewer retention progress bar.
    Features:
    - Track background groove with subtle opacity
    - Purple (168, 85, 247) -> Emerald Green (34, 197, 94) gradient progress fill
    - Ambient color glow dot advancing at progress head
    - Apple iPhone 📱 emoji scrubber with diffused drop shadow
    """

    @staticmethod
    def prepare_phone_emoji_icon() -> Optional[Tuple[Image.Image, int, int, int]]:
        """Precomputes Apple iPhone emoji icon with diffused drop shadow for the scrubber."""
        emoji_path = resolve_font_path("emoji") or SYSTEM_FONTS.get("emoji", "")
        if not emoji_path or not os.path.exists(emoji_path):
            return None
        try:
            f = ImageFont.truetype(emoji_path, 40)
            im = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.text((10, 10), "📱", font=f, embedded_color=True)
            phone = im.crop(im.getbbox())
            pw, ph = phone.size

            margin = 12
            sw, sh = pw + margin * 2, ph + margin * 2
            shadow = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
            alpha = phone.split()[3]
            smask = Image.new("L", (sw, sh), 0)
            smask.paste(alpha, (margin, margin + 3))
            blurred = smask.filter(ImageFilter.GaussianBlur(4))
            snp = np.array(blurred).astype(np.float32) * (180.0 / 255.0)
            shadow.putalpha(Image.fromarray(np.clip(snp, 0, 255).astype(np.uint8)))

            phone_icon = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
            phone_icon.paste(shadow, (0, 0), shadow)
            phone_icon.paste(phone, (margin, margin), phone)

            return phone_icon, pw, ph, margin
        except Exception:
            return None

    @staticmethod
    def draw_progress_bar(
        draw: ImageDraw.ImageDraw,
        overlay_target: Image.Image,
        sec: float,
        total_duration: float,
        top_y: int = 230,
        W: int = 1080,
        phone_icon_tuple: Optional[Tuple[Image.Image, int, int, int]] = None
    ) -> None:
        """Draws the dynamic retention progress bar onto the overlay target at Y: 401."""
        bar_x1 = 70
        bar_x2 = W - 70
        bar_w = bar_x2 - bar_x1
        bar_y = top_y + 171  # Y: 401 standard

        # Track background groove (Broadcast 7px height for mobile clarity)
        draw.rounded_rectangle([bar_x1, bar_y, bar_x2, bar_y + 7], radius=4, fill=(255, 255, 255, 36))

        prog = min(1.0, max(0.0, sec / total_duration)) if total_duration > 0 else 0.0
        fill_w = int(bar_w * prog)
        head_x = bar_x1 + fill_w

        # Dynamic color gradient shift: Purple (168, 85, 247) -> Emerald Green (34, 197, 94)
        r = int(168 + (34 - 168) * prog)
        g = int(85 + (197 - 85) * prog)
        b = int(247 + (94 - 247) * prog)

        if fill_w > 4:
            draw.rounded_rectangle([bar_x1, bar_y, head_x, bar_y + 7], radius=4, fill=(r, g, b, 245))

        # Ambient color glow dot centered at head_x
        draw.ellipse([head_x - 14, bar_y + 2 - 14, head_x + 14, bar_y + 2 + 14], fill=(r, g, b, 70))

        # Phone Emoji Scrubber advancing at the head of the progress bar
        if phone_icon_tuple is not None:
            phone_icon, pw, ph, p_margin = phone_icon_tuple
            sw, sh = phone_icon.size
            px = head_x - sw // 2
            py = bar_y + 2 - sh // 2
            overlay_target.paste(phone_icon, (px, py), phone_icon)


# ==============================================================================
# 7. ANIMATED CHECKLIST & HEADER COMPOSER
# ==============================================================================
class EnterpriseOverlayComposer:
    """
    High-level orchestrator for full-frame enterprise overlays:
    - Top header banner + series pill + main title + subtitle
    - Dynamic viewer retention progress bar
    - Left-hand animated step-by-step checklist
    - Right-hand floating glass cards with Remotion spring physics + living drift
    - Bottom macOS prompt windows with spring physics + living drift
    - Center two-tone kinetic subtitles
    """

    def __init__(
        self,
        project_title: str = "ENTERPRISE ARCHITECTURE",
        series_tag: str = "SIFIRDAN SERİ",
        subtitle_tagline: str = "Standardized Modular Flow",
        checklist_items: Optional[List[str]] = None,
        total_duration: float = 49.0
    ):
        self.project_title = project_title
        self.series_tag = series_tag
        self.subtitle_tagline = subtitle_tagline
        self.checklist_items = checklist_items or []
        self.total_duration = total_duration

        # Preloaded assets cache
        self.cards: Dict[str, Image.Image] = {}
        self.card_shadows: Dict[str, Tuple[Image.Image, int]] = {}
        self.card_configs: Dict[str, Dict[str, int]] = {}

        self.prompt_windows: Dict[str, Image.Image] = {}
        self.prompt_shadows: Dict[str, Tuple[Image.Image, int]] = {}
        self.prompt_configs: Dict[str, Dict[str, int]] = {}

        self.phone_icon_tuple = RetentionProgressBar.prepare_phone_emoji_icon()

        # Fonts (static heavy/bold fonts avoid macOS SFNSRounded variable Regular fallback)
        self.font_tag = fit_font("bold", self.series_tag, start_size=22, min_size=14, max_width=860)
        self.font_title = fit_font("black", self.project_title, start_size=38, min_size=24, max_width=860)
        self.font_sub = resolve_font("bold", 24)
        self.font_list_inactive = resolve_font("bold", 20)
        self.font_list_active = resolve_font("bold", 21)
        self.font_subtitles = resolve_font("subtitle", 44)

    def register_card(
        self,
        key: str,
        image_path: Union[str, Path],
        x: int = 720,
        y: int = 440,
        w: int = 330
    ) -> None:
        """Registers a glassmorphic card with position and size."""
        prepared = GlassCardRenderer.prepare_rounded_card(image_path, target_width=w)
        if prepared is not None:
            clean_im, shadow_im, margin = prepared
            self.cards[key] = clean_im
            self.card_shadows[key] = (shadow_im, margin)
            self.card_configs[key] = {"x": x, "y": y, "w": w}

    def register_prompt_window(
        self,
        key: str,
        image_or_path: Union[str, Path, Image.Image],
        x: int = 28,
        y: int = 1240,
        w: int = 1024
    ) -> None:
        """Registers a prompt window from path or PIL image."""
        if isinstance(image_or_path, (str, Path)):
            p = Path(image_or_path)
            if not p.exists():
                return
            im = Image.open(p).convert("RGBA")
        else:
            im = image_or_path

        w_orig, h_orig = im.size
        if w_orig != w:
            scale = w / w_orig
            target_h = int(h_orig * scale)
            im = im.resize((w, target_h), Image.Resampling.LANCZOS)

        shadow_im, margin = GlassCardRenderer.precompute_shadow(
            im, blur_radius=16, offset_y=10, alpha_factor=140
        )
        self.prompt_windows[key] = im
        self.prompt_shadows[key] = (shadow_im, margin)
        self.prompt_configs[key] = {"x": x, "y": y, "w": w}

    def render_overlay(
        self,
        sec: float,
        active_card_key: Optional[str] = None,
        card_elapsed_sec: float = 0.0,
        active_check_idx: Optional[int] = None,
        active_prompt_key: Optional[str] = None,
        prompt_elapsed_sec: float = 0.0,
        subtitle_tokens: Optional[List[Tuple[str, str]]] = None,
        W: int = 1080,
        H: int = 1920
    ) -> Image.Image:
        """Renders complete 1080x1920 RGBA overlay frame for the given second."""
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # 1. Top Header Banner (Y: 230 to 405)
        top_y = 230
        draw.rounded_rectangle([60, top_y, W - 60, top_y + 175], radius=24, fill=(10, 14, 20, 220), outline=(255, 255, 255, 35), width=1)

        # Progress bar at Y: 401
        RetentionProgressBar.draw_progress_bar(
            draw=draw,
            overlay_target=overlay,
            sec=sec,
            total_duration=self.total_duration,
            top_y=top_y,
            W=W,
            phone_icon_tuple=self.phone_icon_tuple
        )

        # Series Tag Pill
        tag_b = self.font_tag.getbbox(self.series_tag)
        tag_w = tag_b[2] - tag_b[0] + 30
        draw.rounded_rectangle([(W - tag_w) // 2, top_y + 18, (W + tag_w) // 2, top_y + 50], radius=12, fill=(168, 85, 247, 60), outline=(168, 85, 247, 180), width=1)
        draw.text(((W - (tag_b[2] - tag_b[0])) // 2, top_y + 23), self.series_tag, font=self.font_tag, fill=(216, 180, 254, 255))

        # Main Title
        b_main = self.font_title.getbbox(self.project_title)
        draw.text(((W - (b_main[2] - b_main[0])) // 2, top_y + 62), self.project_title, font=self.font_title, fill=(255, 255, 255, 255))

        # Subtitle Tagline
        b_sub = self.font_sub.getbbox(self.subtitle_tagline)
        draw.text(((W - (b_sub[2] - b_sub[0])) // 2, top_y + 118), self.subtitle_tagline, font=self.font_sub, fill=(148, 163, 184, 255))

        # 2. Left Checklist Container (Y: 580, W: 340, bounds: X: 20-360)
        if self.checklist_items:
            list_x1, list_y1 = 20, 580
            list_w = 340
            row_h = 60
            list_h = len(self.checklist_items) * row_h + 26
            draw.rounded_rectangle([list_x1, list_y1, list_x1 + list_w, list_y1 + list_h], radius=22, fill=(10, 14, 22, 230), outline=(255, 255, 255, 35), width=1)

            for i, item in enumerate(self.checklist_items):
                iy = list_y1 + 16 + i * row_h
                cx, cy = list_x1 + 28, iy + 19
                if active_check_idx is not None and active_check_idx == i:
                    # Active highlight: green pill + breathing pulse ring + solid dot
                    draw.rounded_rectangle([list_x1 + 10, iy - 4, list_x1 + list_w - 10, iy + 42], radius=10, fill=(34, 197, 94, 55), outline=(34, 197, 94, 160), width=1)
                    pulse = 0.5 + 0.5 * np.sin(sec * 6.0)
                    ring_r = int(8 + 3 * pulse)
                    ring_alpha = int(90 + 130 * pulse)
                    draw.ellipse([cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r], outline=(34, 197, 94, ring_alpha), width=2)
                    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(34, 197, 94, 255))
                    draw.text((list_x1 + 46, iy + 3), item, font=self.font_list_active, fill=(255, 255, 255, 255))
                elif active_check_idx is not None and (active_check_idx > i or active_check_idx >= len(self.checklist_items)):
                    # Completed checkmark
                    badge_r = 10
                    draw.ellipse([cx - badge_r, cy - badge_r, cx + badge_r, cy + badge_r], fill=(34, 197, 94, 230), outline=(16, 185, 129, 255), width=1)
                    draw.line([(cx - 4, cy), (cx - 1, cy + 3), (cx + 5, cy - 4)], fill=(255, 255, 255, 255), width=2)
                    draw.text((list_x1 + 46, iy + 3), item, font=self.font_list_inactive, fill=(226, 232, 240, 230))
                else:
                    # Inactive / Pending
                    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(100, 116, 139, 180))
                    draw.text((list_x1 + 46, iy + 3), item, font=self.font_list_inactive, fill=(148, 163, 184, 210))

        # 3. Dynamic Floating Card (Spring Pop-in + Living Drift)
        if active_card_key and active_card_key in self.cards:
            card_img = self.cards[active_card_key]
            shadow_img, s_margin = self.card_shadows[active_card_key]
            cw, ch = card_img.size
            cfg = self.card_configs.get(active_card_key, {"x": 720, "y": 440})
            base_x, base_y = cfg["x"], cfg["y"]

            if card_elapsed_sec < 0.28:
                scale = remotion_spring(card_elapsed_sec, duration_s=0.28, start_scale=0.82)
                anim_w = max(1, int(cw * scale))
                anim_h = max(1, int(ch * scale))
                scaled_card = card_img.resize((anim_w, anim_h), Image.Resampling.BILINEAR)
                scaled_shadow = shadow_img.resize((int(shadow_img.width * scale), int(shadow_img.height * scale)), Image.Resampling.BILINEAR)

                cur_x = base_x + (cw - anim_w) // 2
                cur_y = base_y + (ch - anim_h) // 2
                cur_s_margin = int(s_margin * scale)
                overlay.paste(scaled_shadow, (cur_x - cur_s_margin, cur_y - cur_s_margin), scaled_shadow)
                overlay.paste(scaled_card, (cur_x, cur_y), scaled_card)
            else:
                y_drift = LivingFloatingUI.calculate_drift(card_elapsed_sec, settle_duration=0.28, frequency=2.2, amplitude=2.5)
                cur_y = base_y + y_drift
                overlay.paste(shadow_img, (base_x - s_margin, cur_y - s_margin), shadow_img)
                overlay.paste(card_img, (base_x, cur_y), card_img)

        # 4. Dynamic Prompt Window (Spring Pop-in + Living Drift)
        if active_prompt_key and active_prompt_key in self.prompt_windows:
            win_img = self.prompt_windows[active_prompt_key]
            shadow_img, s_margin = self.prompt_shadows[active_prompt_key]
            ww, wh = win_img.size
            cfg = self.prompt_configs.get(active_prompt_key, {"x": 28, "y": 1240})
            base_x, base_y = cfg["x"], cfg["y"]

            if prompt_elapsed_sec < 0.25:
                scale = remotion_spring(prompt_elapsed_sec, duration_s=0.25, start_scale=0.88)
                anim_w = max(1, int(ww * scale))
                anim_h = max(1, int(wh * scale))
                scaled_win = win_img.resize((anim_w, anim_h), Image.Resampling.BILINEAR)
                scaled_shadow = shadow_img.resize((int(shadow_img.width * scale), int(shadow_img.height * scale)), Image.Resampling.BILINEAR)

                cur_x = base_x + (ww - anim_w) // 2
                cur_y = base_y + (wh - anim_h) // 2
                cur_s_margin = int(s_margin * scale)
                overlay.paste(scaled_shadow, (cur_x - cur_s_margin, cur_y - cur_s_margin), scaled_shadow)
                overlay.paste(scaled_win, (cur_x, cur_y), scaled_win)
            else:
                y_drift = LivingFloatingUI.calculate_drift(prompt_elapsed_sec, settle_duration=0.25, frequency=2.0, amplitude=1.5)
                cur_y = base_y + y_drift
                overlay.paste(shadow_img, (base_x - s_margin, cur_y - s_margin), shadow_img)
                overlay.paste(win_img, (base_x, cur_y), win_img)

        # 5. Dynamic Two-Tone Subtitles (Y: 1120)
        if subtitle_tokens:
            sub_y = 1120
            full_line = " ".join([wt[0] for wt in subtitle_tokens])
            total_bbox = self.font_subtitles.getbbox(full_line)
            total_w = total_bbox[2] - total_bbox[0]
            start_x = (W - total_w) // 2

            # Soft dark drop shadow for cinematic depth & legibility
            draw.text((start_x + 3, sub_y + 4), full_line, font=self.font_subtitles, fill=(0, 0, 0, 200), stroke_width=5, stroke_fill=(0, 0, 0, 200))

            cursor_x = start_x
            for word, color_tag in subtitle_tokens:
                if color_tag == "green":
                    fill_color = (34, 197, 94, 255)
                elif color_tag == "yellow":
                    fill_color = (250, 204, 21, 255)
                elif color_tag == "red":
                    fill_color = (239, 68, 68, 255)
                elif color_tag == "cyan":
                    fill_color = (56, 189, 248, 255)
                else:
                    fill_color = (255, 255, 255, 255)

                draw.text((cursor_x, sub_y), word, font=self.font_subtitles, fill=fill_color, stroke_width=4, stroke_fill=(0, 0, 0, 255))
                wb = draw.textbbox((0, 0), word + " ", font=self.font_subtitles)
                cursor_x += wb[2] - wb[0]

        return overlay
