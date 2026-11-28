#!/usr/bin/env python3
"""
core/overlay_renderer.py
Decoupled High-Fidelity HTML/CSS Overlay & Motion Graphic Renderer using Playwright.

Standardized for modern viral marketing & enterprise video composition:
1. Lifecycle Management: Single persistent Chromium browser session for batch rendering.
2. Safe-Zone Center-Locked Kinetic Subtitles with two-tone virality color tagging.
3. Universal Custom Card Templates:
   - app_notification (iOS / Modern Push Alert with time badge and KPI)
   - metric_kpi (Financial / Performance Metric Highlight)
   - feature_showcase (Multi-item Value Proposition list with accent borders)
   - comparison_card (Problem vs Solution / Bad vs Good side-by-side)
   - quote_callout (Typographic statement card)
   - prompt_execution (Terminal / Code generation window)
4. Hook Capsules, Brand Badges, and Dynamic CTA Cards.
5. 1080x1920 Viral Cover Poster (JPEG quality 95).
"""

import os
import re
import sys
import base64
from pathlib import Path
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict, Any, Union
try:
    from playwright.sync_api import sync_playwright, Browser, Page
except ImportError:
    sync_playwright = None
    Browser = Any
    Page = Any

SAFE_ZONES = {
    "TOP_HOOK_Y": 250,
    "BRAND_BADGE_Y": 250,
    "SUBTITLE_CENTER_Y": 1080,
    "SUBTITLE_CTA_Y": 980,
    "CTA_CARD_Y": 1140,
    "MAX_GRAPHIC_WIDTH": 780
}

@dataclass
class SubtitleItem:
    start_time: float
    end_time: float
    text: str
    color_key: str = "white"

class OverlayRenderer:
    """
    Playwright-powered High-Resolution Overlay Renderer.
    Supports context management to reuse browser instance across multiple renders.
    """

    def __init__(self, temp_dir: Optional[Path] = None):
        self.temp_dir = temp_dir or Path("/tmp/overlay_renderer")
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self._pw = None
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def start(self):
        """Launches headless Chromium if not already started."""
        if self._browser is None:
            self._pw = sync_playwright().start()
            self._browser = self._pw.chromium.launch(
                args=["--enable-gpu", "--disable-dev-shm-usage", "--no-sandbox"]
            )
            self._page = self._browser.new_page(
                viewport={"width": 1080, "height": 1920},
                device_scale_factor=1
            )

    def close(self):
        """Closes the browser and stops Playwright."""
        if self._browser is not None:
            try:
                self._browser.close()
            except Exception:
                pass
            self._browser = None
            self._page = None
        if self._pw is not None:
            try:
                self._pw.stop()
            except Exception:
                pass
            self._pw = None

    def _get_page(self) -> Page:
        if self._page is None:
            self.start()
        return self._page

    def render_html_to_file(
        self,
        html_content: str,
        output_file: Path,
        omit_background: bool = True,
        is_jpeg: bool = False,
        quality: int = 95
    ) -> Path:
        """Renders raw HTML string into an image file."""
        output_file.parent.mkdir(parents=True, exist_ok=True)
        html_file = self.temp_dir / f"temp_{output_file.stem}.html"
        html_file.write_text(html_content, encoding="utf-8")

        page = self._get_page()
        page.goto(f"file://{html_file.resolve()}")

        if is_jpeg:
            page.screenshot(path=str(output_file), quality=quality, type="jpeg")
        else:
            page.screenshot(path=str(output_file), omit_background=omit_background)

        try:
            html_file.unlink(missing_ok=True)
        except Exception:
            pass
        return output_file

    def _render_subtitle_pillow(
        self,
        raw_text: str,
        img_path: Path,
        box_y: int,
        font_size: int = 42,
        box_free: bool = True,
    ) -> Path:
        """Zero-Chromium native Pillow subtitle fallback (4px stroke + diffused shadow, supports color spans)."""
        from PIL import Image, ImageDraw, ImageFilter
        try:
            from enterprise_renderer import resolve_font
            font = resolve_font("bold", font_size)
        except Exception:
            from PIL import ImageFont
            font = ImageFont.load_default()

        color_map = {
            "yellow": (250, 204, 21, 255),
            "cyan": (56, 189, 248, 255),
            "red": (248, 113, 113, 255),
            "green": (52, 211, 153, 255),
            "gold": (245, 158, 11, 255),
            "white": (255, 255, 255, 255),
        }

        # Parse inline <span class='color'>word</span> and <br>/\n breaks
        norm = str(raw_text).replace("\\n", "\n").replace("<br>", "\n").replace("<br/>", "\n")
        lines_parsed: List[List[Tuple[str, Tuple[int, int, int, int]]]] = []
        span_re = re.compile(r"<span\s+class=['\"]([a-zA-Z0-9_-]+)['\"]>(.*?)</span>", re.IGNORECASE)

        for raw_line in norm.split("\n"):
            tokens: List[Tuple[str, Tuple[int, int, int, int]]] = []
            pos = 0
            for m in span_re.finditer(raw_line):
                before = re.sub(r"<[^>]+>", "", raw_line[pos:m.start()]).strip()
                if before:
                    for w in before.split():
                        tokens.append((w, color_map["white"]))
                col = color_map.get(m.group(1).lower(), color_map["white"])
                inner = re.sub(r"<[^>]+>", "", m.group(2)).strip()
                for w in inner.split():
                    tokens.append((w, col))
                pos = m.end()
            tail = re.sub(r"<[^>]+>", "", raw_line[pos:]).strip()
            if tail:
                for w in tail.split():
                    tokens.append((w, color_map["white"]))
            if tokens:
                lines_parsed.append(tokens)

        W, H = 1080, 1920
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        line_h = int(font_size * 1.45)

        for li, words in enumerate(lines_parsed):
            line_w = sum((font.getbbox(w)[2] - font.getbbox(w)[0]) + 14 for w, _ in words) - 14
            cx = (W - line_w) // 2
            ly = box_y + li * line_h

            if not box_free:
                draw.rounded_rectangle(
                    [cx - 24, ly - 10, cx + line_w + 24, ly + font_size + 14],
                    radius=18,
                    fill=(15, 23, 42, 230),
                    outline=(255, 255, 255, 56),
                    width=2,
                )
            else:
                sh_strip = Image.new("RGBA", (W, max(120, font_size * 3)), (0, 0, 0, 0))
                sh_draw = ImageDraw.Draw(sh_strip)
                sx = cx
                for w_text, _ in words:
                    bb = font.getbbox(w_text)
                    ww = bb[2] - bb[0]
                    sh_draw.text((sx + 2, 24), w_text, font=font, fill=(0, 0, 0, 195), stroke_width=5, stroke_fill=(0, 0, 0, 165))
                    sx += ww + 14
                sh_strip = sh_strip.filter(ImageFilter.GaussianBlur(5))
                canvas.alpha_composite(sh_strip, (0, max(0, ly - 20)))

            for w_text, col in words:
                bb = font.getbbox(w_text)
                ww = bb[2] - bb[0]
                draw.text((cx, ly), w_text, font=font, fill=col, stroke_width=4, stroke_fill=(0, 0, 0, 255))
                cx += ww + 14

        img_path.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(img_path, "PNG")
        return img_path

    def render_subtitles(
        self,
        subtitles: List[Any],
        sub_dir: Path,
        cta_start_time: float = 999.0,
        font_size: int = 42,
        box_free: bool = True,
        sub_y_override: Optional[int] = None,
    ) -> List[Tuple[Path, float, float]]:
        """Renders center-locked kinetic HTML subtitles (box-free floating stroke+shadow by default, with automatic Pillow fallback if Chromium is unavailable)."""
        sub_dir.mkdir(parents=True, exist_ok=True)
        results: List[Tuple[Path, float, float]] = []

        sub_y = int(sub_y_override) if sub_y_override is not None else SAFE_ZONES["SUBTITLE_CENTER_Y"]
        use_pillow_fallback = sync_playwright is None

        for idx, sub in enumerate(subtitles):
            st = getattr(sub, "start_time", sub[0] if isinstance(sub, (list, tuple)) else 0.0)
            et = getattr(sub, "end_time", sub[1] if isinstance(sub, (list, tuple)) else 0.0)
            raw_text = getattr(sub, "text", sub[2] if isinstance(sub, (list, tuple)) else "")

            is_cta_active = st >= cta_start_time
            box_y = SAFE_ZONES["SUBTITLE_CTA_Y"] if is_cta_active else sub_y
            img_path = sub_dir / f"sub_{idx:02d}.png"

            if use_pillow_fallback:
                self._render_subtitle_pillow(raw_text, img_path, box_y, font_size=font_size, box_free=box_free)
                results.append((img_path, float(st), float(et)))
                continue

            formatted_html = str(raw_text).replace("\\n", "<br>").replace("\n", "<br>")

            if box_free:
                pill_css = (
                    "background: transparent; border: none; padding: 8px 24px; "
                    f"text-align: center; max-width: {SAFE_ZONES['MAX_GRAPHIC_WIDTH']}px;"
                )
                text_css = (
                    f"font-size: {font_size}px; font-weight: 900; color: #FFFFFF; "
                    "line-height: 1.24; letter-spacing: -0.4px; "
                    "-webkit-text-stroke: 3.5px #000000; paint-order: stroke fill; "
                    "text-shadow: 0 4px 12px rgba(0, 0, 0, 0.96), 0 8px 24px rgba(0, 0, 0, 0.78);"
                )
            else:
                pill_css = (
                    "background: rgba(15, 23, 42, 0.90); backdrop-filter: blur(20px); "
                    "border: 2.5px solid rgba(255, 255, 255, 0.22); border-radius: 28px; "
                    "padding: 16px 38px; box-shadow: 0 16px 40px rgba(0, 0, 0, 0.85); "
                    f"text-align: center; max-width: {SAFE_ZONES['MAX_GRAPHIC_WIDTH']}px;"
                )
                text_css = (
                    f"font-size: {font_size}px; font-weight: 900; color: #FFFFFF; text-transform: uppercase; "
                    "line-height: 1.25; letter-spacing: -0.5px; text-shadow: 0 4px 18px rgba(0, 0, 0, 0.9);"
                )

            html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{
      margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      display: flex; justify-content: center; align-items: flex-start; padding-top: {box_y - 60}px; box-sizing: border-box;
    }}
    .sub-pill {{ {pill_css} }}
    .sub-text {{ {text_css} }}
    .yellow {{ color: #FACC15; }}
    .cyan {{ color: #38BDF8; }}
    .red {{ color: #F87171; }}
    .green {{ color: #34D399; }}
    .gold {{ color: #F59E0B; }}
  </style>
</head>
<body>
  <div class="sub-pill">
    <div class="sub-text">{formatted_html}</div>
  </div>
</body>
</html>"""

            try:
                self.render_html_to_file(html_content, img_path)
            except Exception:
                use_pillow_fallback = True
                self.close()
                self._render_subtitle_pillow(raw_text, img_path, box_y, font_size=font_size, box_free=box_free)
            results.append((img_path, float(st), float(et)))

        return results

    def render_hook_badge_and_cta(
        self,
        hook_title_html: str,
        hook_badge_text: str,
        brand_name: str,
        brand_badge_title: str,
        brand_badge_tagline: str,
        brand_badge_pill: str,
        brand_color: str,
        app_icon_base64: str,
        cta_text: str,
        cta_subtext: str,
        cta_button_text: str,
        out_hook_png: Path,
        out_badge_png: Path,
        out_cta_png: Path
    ) -> Tuple[Path, Path, Path]:
        """Renders the top hook capsule, brand badge, and bottom CTA card."""
        hook_y = SAFE_ZONES["TOP_HOOK_Y"]
        badge_y = SAFE_ZONES["BRAND_BADGE_Y"]
        cta_y = SAFE_ZONES["CTA_CARD_Y"]

        # 1. Hook HTML
        hook_html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{
      margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      display: flex; justify-content: center; align-items: flex-start; padding-top: {hook_y}px; box-sizing: border-box;
    }}
    .hook-capsule {{
      background: rgba(15, 23, 42, 0.92); backdrop-filter: blur(24px);
      border: 2px solid rgba(255, 255, 255, 0.25); border-radius: 32px;
      padding: 22px 36px; box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8), 0 0 30px {brand_color}33;
      text-align: center; max-width: {SAFE_ZONES['MAX_GRAPHIC_WIDTH']}px;
    }}
    .badge {{
      display: inline-block; background: {brand_color}; color: #000000;
      font-size: 18px; font-weight: 900; letter-spacing: 1.5px;
      padding: 6px 18px; border-radius: 12px; text-transform: uppercase; margin-bottom: 12px;
    }}
    .hook-title {{
      font-size: 40px; font-weight: 900; color: #FFFFFF; line-height: 1.25;
      letter-spacing: -0.5px; text-shadow: 0 4px 20px rgba(0, 0, 0, 0.8);
    }}
    .accent {{ color: #FACC15; }}
    .cyan {{ color: #38BDF8; }}
  </style>
</head>
<body>
  <div class="hook-capsule">
    <div class="badge">{hook_badge_text}</div>
    <div class="hook-title">{hook_title_html}</div>
  </div>
</body>
</html>"""
        self.render_html_to_file(hook_html, out_hook_png)

        # 2. Badge HTML
        icon_html = f'<img src="data:image/png;base64,{app_icon_base64}" class="app-icon" />' if app_icon_base64 else '<div class="app-icon-placeholder">⚡</div>'
        badge_html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{
      margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      display: flex; justify-content: center; align-items: flex-start; padding-top: {badge_y}px; box-sizing: border-box;
    }}
    .brand-capsule {{
      background: rgba(15, 23, 42, 0.88); backdrop-filter: blur(20px);
      border: 1.5px solid rgba(255, 255, 255, 0.18); border-radius: 28px;
      padding: 14px 28px; box-shadow: 0 16px 40px rgba(0, 0, 0, 0.7);
      display: flex; align-items: center; gap: 18px; max-width: {SAFE_ZONES['MAX_GRAPHIC_WIDTH']}px;
    }}
    .app-icon {{ width: 56px; height: 56px; border-radius: 14px; object-fit: cover; border: 1.5px solid rgba(255, 255, 255, 0.2); }}
    .app-icon-placeholder {{ width: 56px; height: 56px; border-radius: 14px; background: {brand_color}; color: #000; font-size: 28px; display: flex; align-items: center; justify-content: center; font-weight: 900; }}
    .text-block {{ display: flex; flex-direction: column; }}
    .brand-title {{ font-size: 24px; font-weight: 800; color: #FFFFFF; letter-spacing: -0.3px; }}
    .brand-tagline {{ font-size: 17px; font-weight: 500; color: #94A3B8; margin-top: 2px; }}
    .verified-pill {{ background: rgba(52, 211, 153, 0.15); border: 1px solid {brand_color}; color: {brand_color}; font-size: 14px; font-weight: 700; padding: 4px 12px; border-radius: 20px; margin-left: auto; text-transform: uppercase; }}
  </style>
</head>
<body>
  <div class="brand-capsule">
    {icon_html}
    <div class="text-block">
      <div class="brand-title">{brand_badge_title}</div>
      <div class="brand-tagline">{brand_badge_tagline}</div>
    </div>
    <div class="verified-pill">{brand_badge_pill}</div>
  </div>
</body>
</html>"""
        self.render_html_to_file(badge_html, out_badge_png)

        # 3. CTA HTML
        cta_html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{
      margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      display: flex; justify-content: center; align-items: flex-start; padding-top: {cta_y}px; box-sizing: border-box;
    }}
    .cta-capsule {{
      background: rgba(15, 23, 42, 0.95); backdrop-filter: blur(28px);
      border: 2px solid {brand_color}; border-radius: 36px;
      padding: 28px 40px; box-shadow: 0 24px 60px rgba(0, 0, 0, 0.9), 0 0 40px {brand_color}44;
      text-align: center; width: 680px; box-sizing: border-box;
    }}
    .cta-title {{ font-size: 36px; font-weight: 900; color: #FFFFFF; margin-bottom: 8px; }}
    .cta-sub {{ font-size: 20px; font-weight: 500; color: #CBD5E1; margin-bottom: 22px; }}
    .cta-btn {{
      background: linear-gradient(135deg, {brand_color}, #059669); color: #FFFFFF;
      font-size: 24px; font-weight: 900; padding: 16px 36px; border-radius: 20px;
      display: inline-block; box-shadow: 0 8px 24px rgba(5, 150, 105, 0.5);
      text-transform: uppercase; letter-spacing: 0.5px;
    }}
  </style>
</head>
<body>
  <div class="cta-capsule">
    <div class="cta-title">{cta_text}</div>
    <div class="cta-sub">{cta_subtext}</div>
    <div class="cta-btn">{cta_button_text}</div>
  </div>
</body>
</html>"""
        self.render_html_to_file(cta_html, out_cta_png)

        return out_hook_png, out_badge_png, out_cta_png

    def render_custom_cards(
        self,
        cards: List[Dict[str, Any]],
        out_dir: Path,
        brand_name: str = "UYGULAMA",
        default_color: str = "#10B981"
    ) -> List[Dict[str, Any]]:
        """Renders universal custom cards (notifications, KPI cards, feature showcases, etc.)."""
        out_dir.mkdir(parents=True, exist_ok=True)
        rendered_cards: List[Dict[str, Any]] = []

        for idx, card in enumerate(cards):
            c_title = card.get("title", "ÖZEL ANALİZ")
            c_sub = card.get("subtitle", "")
            c_badge = card.get("badge_text", card.get("badge", "ÖNE ÇIKAN"))
            c_color = card.get("badge_color", card.get("color", default_color))
            c_quote = card.get("quote", card.get("description", card.get("message", "")))
            c_kpi = card.get("kpi", card.get("highlight", ""))
            c_items = card.get("items", [])
            tpl = card.get("template", "")

            if card.get("html"):
                card_html = card["html"]
            elif tpl in ["app_notification", "notification", "alert", "glitch_alert"]:
                card_html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{ margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", Roboto, sans-serif; display: flex; justify-content: center; align-items: center; }}
    .notif-box {{ width: 920px; background: rgba(15, 23, 42, 0.96); backdrop-filter: blur(32px); border-radius: 32px; border: 2px solid rgba(255, 255, 255, 0.15); box-shadow: 0 30px 70px rgba(0, 0, 0, 0.85), 0 0 40px {c_color}33; padding: 32px 36px; box-sizing: border-box; }}
    .notif-header {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; }}
    .app-pill {{ display: inline-flex; align-items: center; gap: 10px; background: rgba(255, 255, 255, 0.08); padding: 8px 18px; border-radius: 999px; border: 1px solid rgba(255, 255, 255, 0.12); }}
    .app-dot {{ width: 12px; height: 12px; border-radius: 50%; background: {c_color}; box-shadow: 0 0 10px {c_color}; }}
    .app-title {{ font-size: 20px; font-weight: 800; color: #FFFFFF; letter-spacing: 0.5px; }}
    .time-badge {{ font-size: 16px; font-weight: 700; color: #94A3B8; text-transform: uppercase; }}
    .notif-title {{ font-size: 34px; font-weight: 900; color: #FFFFFF; line-height: 1.2; margin-bottom: 14px; }}
    .notif-body {{ font-size: 24px; font-weight: 600; color: #CBD5E1; line-height: 1.4; margin-bottom: 18px; }}
    .notif-kpi {{ display: inline-block; background: {c_color}22; border: 1.5px solid {c_color}; color: #FFFFFF; font-size: 22px; font-weight: 800; padding: 10px 22px; border-radius: 16px; }}
  </style>
</head>
<body>
  <div class="notif-box">
    <div class="notif-header">
      <div class="app-pill"><div class="app-dot"></div><div class="app-title">{c_badge}</div></div>
      <div class="time-badge">Şimdi</div>
    </div>
    <div class="notif-title">{c_title}</div>
    {f'<div class="notif-body">{c_quote or c_sub}</div>' if (c_quote or c_sub) else ''}
    {f'<div class="notif-kpi">⚡ {c_kpi}</div>' if c_kpi else ''}
  </div>
</body>
</html>"""
            elif tpl in ["metric_kpi", "kpi", "metric", "vad_engine"]:
                card_html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{ margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", Roboto, sans-serif; display: flex; justify-content: center; align-items: center; }}
    .kpi-card {{ width: 920px; background: rgba(13, 20, 36, 0.96); backdrop-filter: blur(32px); border-radius: 36px; border: 2px solid {c_color}88; box-shadow: 0 30px 80px rgba(0, 0, 0, 0.9), 0 0 50px {c_color}33; padding: 40px 44px; box-sizing: border-box; text-align: center; }}
    .kpi-badge {{ display: inline-flex; align-items: center; gap: 8px; background: {c_color}22; border: 1.5px solid {c_color}; color: #FFFFFF; font-size: 18px; font-weight: 900; padding: 8px 24px; border-radius: 999px; text-transform: uppercase; margin-bottom: 24px; letter-spacing: 1px; }}
    .kpi-title {{ font-size: 32px; font-weight: 800; color: #94A3B8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px; }}
    .kpi-value {{ font-size: 68px; font-weight: 900; color: #FFFFFF; line-height: 1.1; margin-bottom: 18px; text-shadow: 0 0 35px {c_color}88; }}
    .kpi-desc {{ font-size: 24px; font-weight: 600; color: #E2E8F0; line-height: 1.35; }}
    .kpi-bar {{ height: 10px; background: linear-gradient(90deg, {c_color}, #FFFFFF); border-radius: 999px; margin-top: 24px; box-shadow: 0 0 16px {c_color}; }}
  </style>
</head>
<body>
  <div class="kpi-card">
    <div class="kpi-badge">📊 {c_badge}</div>
    <div class="kpi-title">{c_title}</div>
    <div class="kpi-value">{c_kpi or c_sub}</div>
    {f'<div class="kpi-desc">{c_quote}</div>' if c_quote else ''}
    <div class="kpi-bar"></div>
  </div>
</body>
</html>"""
            elif tpl in ["comparison_card", "traditional_struggle", "comparison", "problem_solution"]:
                card_html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{ margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", Roboto, sans-serif; display: flex; justify-content: center; align-items: center; }}
    .comp-box {{ width: 920px; background: rgba(15, 23, 42, 0.96); backdrop-filter: blur(32px); border-radius: 36px; border: 2px solid rgba(255, 255, 255, 0.15); box-shadow: 0 30px 80px rgba(0, 0, 0, 0.9); padding: 40px 44px; box-sizing: border-box; }}
    .comp-header {{ display: inline-flex; align-items: center; gap: 8px; background: rgba(239, 68, 68, 0.2); border: 1.5px solid #EF4444; color: #FCA5A5; font-size: 18px; font-weight: 900; padding: 8px 22px; border-radius: 999px; text-transform: uppercase; margin-bottom: 22px; }}
    .comp-title {{ font-size: 40px; font-weight: 900; color: #FFFFFF; line-height: 1.2; margin-bottom: 24px; }}
    .comp-rows {{ display: flex; flex-direction: column; gap: 16px; margin-bottom: 24px; }}
    .comp-row-bad {{ background: rgba(239, 68, 68, 0.1); border-left: 5px solid #EF4444; border-radius: 14px; padding: 18px 22px; color: #FEE2E2; font-size: 22px; font-weight: 700; }}
    .comp-row-good {{ background: rgba(16, 185, 129, 0.15); border-left: 5px solid #10B981; border-radius: 14px; padding: 18px 22px; color: #D1FAE5; font-size: 22px; font-weight: 800; }}
    .comp-footer {{ background: rgba(255, 255, 255, 0.08); border-radius: 16px; padding: 16px; text-align: center; color: #FFFFFF; font-size: 20px; font-weight: 800; }}
  </style>
</head>
<body>
  <div class="comp-box">
    <div class="comp-header">⚠️ {c_badge}</div>
    <div class="comp-title">{c_title}</div>
    <div class="comp-rows">
      <div class="comp-row-bad">❌ {c_sub or "Eski & Verimsiz Yöntemler"}</div>
      <div class="comp-row-good">✅ {c_quote or f"{brand_name} ile Akıllı Çözüm"}</div>
    </div>
    {f'<div class="comp-footer">🎯 {c_kpi}</div>' if c_kpi else ''}
  </div>
</body>
</html>"""
            else:
                # Default feature showcase
                items_html = "".join([f'<div class="feat-item"><div class="feat-text">{itm}</div><div class="feat-highlight">✓</div></div>' for itm in (c_items or [c_sub or "Akıllı Otomasyon"])])
                card_html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{ margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", Roboto, sans-serif; display: flex; justify-content: center; align-items: center; }}
    .feat-card {{ width: 920px; background: rgba(15, 23, 42, 0.96); backdrop-filter: blur(32px); border-radius: 36px; border: 2px solid {c_color}66; box-shadow: 0 30px 80px rgba(0, 0, 0, 0.9); padding: 40px 44px; box-sizing: border-box; }}
    .feat-badge {{ display: inline-flex; align-items: center; gap: 8px; background: {c_color}22; border: 1.5px solid {c_color}; color: #FFFFFF; font-size: 18px; font-weight: 900; padding: 8px 22px; border-radius: 999px; text-transform: uppercase; margin-bottom: 22px; }}
    .feat-title {{ font-size: 40px; font-weight: 900; color: #FFFFFF; line-height: 1.2; margin-bottom: 24px; }}
    .feat-items {{ display: flex; flex-direction: column; gap: 14px; margin-bottom: 24px; }}
    .feat-item {{ background: rgba(255, 255, 255, 0.05); border-left: 5px solid {c_color}; border-radius: 14px; padding: 18px 22px; display: flex; align-items: center; justify-content: space-between; }}
    .feat-text {{ font-size: 22px; font-weight: 700; color: #F1F5F9; }}
    .feat-highlight {{ font-size: 22px; font-weight: 800; color: {c_color}; }}
  </style>
</head>
<body>
  <div class="feat-card">
    <div class="feat-badge">✨ {c_badge}</div>
    <div class="feat-title">{c_title}</div>
    <div class="feat-items">{items_html}</div>
  </div>
</body>
</html>"""

            card_png = out_dir / f"card_{idx:02d}_{tpl}.png"
            self.render_html_to_file(card_html, card_png)
            rendered_cards.append({
                "path": card_png,
                "start": float(card.get("start_time", 5.0)),
                "end": float(card.get("end_time", 8.0)),
                "duration": float(card.get("end_time", 8.0)) - float(card.get("start_time", 5.0)),
                "title": c_title,
                "template": tpl
            })

        return rendered_cards

    def render_cover_poster(
        self,
        title: str,
        subtitle: str,
        brand: str,
        out_jpg_path: Path,
        app_icon_base64: str = ""
    ) -> Path:
        """Renders 1080x1920 Viral Cover Poster for Instagram/TikTok/YouTube Shorts."""
        icon_html = f'<img src="data:image/png;base64,{app_icon_base64}" class="app-icon" />' if app_icon_base64 else '<div class="app-icon-placeholder">⚡</div>'
        poster_html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{
      margin: 0; width: 1080px; height: 1920px; background: #0B0F19; overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", Roboto, sans-serif;
      display: flex; flex-direction: column; justify-content: space-between; align-items: center;
      padding: 120px 60px; box-sizing: border-box; position: relative;
    }}
    .glow-top {{ position: absolute; top: -150px; width: 600px; height: 600px; background: radial-gradient(circle, rgba(16, 185, 129, 0.45) 0%, rgba(0,0,0,0) 70%); filter: blur(50px); }}
    .glow-bot {{ position: absolute; bottom: -150px; width: 700px; height: 700px; background: radial-gradient(circle, rgba(59, 130, 246, 0.35) 0%, rgba(0,0,0,0) 70%); filter: blur(60px); }}
    .top-brand {{ display: flex; align-items: center; gap: 20px; z-index: 10; background: rgba(255, 255, 255, 0.08); padding: 16px 36px; border-radius: 999px; border: 1.5px solid rgba(255, 255, 255, 0.15); }}
    .app-icon {{ width: 64px; height: 64px; border-radius: 16px; }}
    .app-icon-placeholder {{ width: 64px; height: 64px; border-radius: 16px; background: #10B981; color: #000; font-size: 32px; display: flex; align-items: center; justify-content: center; font-weight: 900; }}
    .brand-name {{ font-size: 32px; font-weight: 900; color: #FFFFFF; letter-spacing: 0.5px; }}
    .main-box {{ z-index: 10; text-align: center; max-width: 960px; }}
    .badge-pill {{ display: inline-block; background: #10B981; color: #052e16; font-size: 24px; font-weight: 900; padding: 12px 32px; border-radius: 16px; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 36px; }}
    .headline {{ font-size: 76px; font-weight: 900; color: #FFFFFF; line-height: 1.15; letter-spacing: -1.5px; margin-bottom: 28px; text-shadow: 0 10px 40px rgba(0,0,0,0.8); }}
    .subtext {{ font-size: 34px; font-weight: 600; color: #94A3B8; line-height: 1.4; }}
    .footer-pill {{ z-index: 10; background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.12); padding: 18px 44px; border-radius: 999px; font-size: 22px; font-weight: 800; color: #E2E8F0; text-transform: uppercase; letter-spacing: 1px; }}
  </style>
</head>
<body>
  <div class="glow-top"></div>
  <div class="glow-bot"></div>
  <div class="top-brand">
    {icon_html}
    <div class="brand-name">{brand}</div>
  </div>
  <div class="main-box">
    <div class="badge-pill">ÖZEL ANALİZ</div>
    <div class="headline">{title}</div>
    <div class="subtext">{subtitle}</div>
  </div>
  <div class="footer-pill">▶ VİDEOYU İZLE & KEŞFET</div>
</body>
</html>"""
        return self.render_html_to_file(poster_html, out_jpg_path, is_jpeg=True, quality=95)
