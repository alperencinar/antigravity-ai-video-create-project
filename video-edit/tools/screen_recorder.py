#!/usr/bin/env python3
"""
tools/screen_recorder.py
Playwright kullanarak herhangi bir web sitesinin veya SaaS ürününün
stüdyo kalitesinde ekran gezintisi videosunu kaydeder.
Format desteği: 9:16 (Dikey mobil ekran) veya 16:9 (Masaüstü ekran).
"""

import sys
import asyncio
import argparse
import subprocess
from pathlib import Path
from playwright.async_api import async_playwright

VIEWPORT_PRESETS = {
    "9:16": {"width": 1080, "height": 1920, "is_mobile": True, "has_touch": True},
    "16:9": {"width": 1920, "height": 1080, "is_mobile": False, "has_touch": False},
}

async def record_screen_session(
    url: str,
    output_path: Path,
    aspect_ratio: str = "9:16",
    duration: int = 10,
    smooth_scroll: bool = True
):
    """Playwright tarayıcısını açar ve belirtilen sayfayı kaydeder."""
    preset = VIEWPORT_PRESETS.get(aspect_ratio, VIEWPORT_PRESETS["9:16"])
    temp_video_dir = output_path.parent / "temp_recorders"
    temp_video_dir.mkdir(parents=True, exist_ok=True)

    print(f"[*] Ekran kaydı başlatılıyor: {url} ({aspect_ratio}, {duration} sn)")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": preset["width"], "height": preset["height"]},
            record_video_dir=str(temp_video_dir),
            record_video_size={"width": preset["width"], "height": preset["height"]},
            is_mobile=preset["is_mobile"],
            has_touch=preset["has_touch"]
        )
        
        page = await context.new_page()
        await page.goto(url, wait_until="networkidle")
        await page.wait_for_timeout(1000)

        # Yumuşak kaydırma simülasyonu
        if smooth_scroll:
            scroll_steps = int(duration * 2)
            for _ in range(scroll_steps):
                await page.mouse.wheel(0, 200)
                await page.wait_for_timeout(450)
        else:
            await page.wait_for_timeout(duration * 1000)

        # Sayfayı ve bağlamı kapat (video dosyası diske yazılır)
        await page.close()
        video_obj = page.video
        video_raw_path = None
        if video_obj:
            video_raw_path = await video_obj.path()

        await context.close()
        await browser.close()

    if video_raw_path and Path(video_raw_path).exists():
        # FFmpeg ile temiz x264 MP4'e kodla
        cmd = [
            "ffmpeg", "-y", "-i", str(video_raw_path),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-loglevel", "error",
            str(output_path)
        ]
        subprocess.run(cmd, check=True)
        Path(video_raw_path).unlink()
        try:
            temp_video_dir.rmdir()
        except Exception:
            pass
        print(f"[BAŞARILI] Ekran kaydı tamamlandı: {output_path}")
    else:
        print("Hata: Playwright video dosyası oluşturulamadı.", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Record SaaS / Web UI interactions to video")
    parser.add_argument("url", type=str, help="Kaydedilecek web sitesi URL'si")
    parser.add_argument("-o", "--output", type=str, default="workspace/raw/screen_demo.mp4", help="Çıktı MP4 dosyası")
    parser.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16", help="Görüntü en-boy oranı")
    parser.add_argument("--duration", type=int, default=8, help="Kayıt süresi (saniye)")
    args = parser.parse_args()

    out_p = Path(args.output).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    asyncio.run(record_screen_session(
        url=args.url,
        output_path=out_p,
        aspect_ratio=args.aspect,
        duration=args.duration
    ))

if __name__ == "__main__":
    main()
