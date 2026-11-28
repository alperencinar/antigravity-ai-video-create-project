#!/usr/bin/env bash
# motion/render_motion.sh
# High-Fidelity Motion Graphic Renderer for HTML/CSS/HyperFrames components.
# Supports deterministic frame capture and pristine alpha transparency:
# - .mov: Apple ProRes 4444 with 10-bit Alpha (yuva444p10le)
# - .webm: VP9 Alpha (yuva420p)
# - .mp4: Standard H.264 broadcast (yuv420p / yuva420p)

set -e

HTML_FILE="${1:-motion/templates/hook_overlay_9x16.html}"
OUT_FILE="${2:-workspace/edit/overlay_hook.mp4}"
DURATION="${3:-3.5}"
FPS="${4:-30}"

echo "[*] Hareketli grafik render ediliyor: $HTML_FILE -> $OUT_FILE (${DURATION}s @ ${FPS}fps)"

# 1. HyperFrames CLI ile renderlamayı dene
if npx --yes hyperframes render "$HTML_FILE" -o "$OUT_FILE" 2>/dev/null; then
    echo "[BAŞARILI] HyperFrames ile renderlandı: $OUT_FILE"
    exit 0
fi

# 2. Fallback: Deterministic Playwright Headless Chromium Frame Stepper
echo "[*] HyperFrames CLI yedek modu (Playwright Headless Deterministic Stepper) devreye giriyor..."
python3 - <<PY_EOF
import os
import sys
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
import subprocess

async def render_html_to_video():
    html_path = Path("$HTML_FILE").resolve()
    out_path = Path("$OUT_FILE").resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    temp_dir = out_path.parent / "temp_motion_frames"
    temp_dir.mkdir(parents=True, exist_ok=True)

    fps = int("$FPS")
    duration = float("$DURATION")
    total_frames = int(duration * fps)

    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--enable-gpu", "--disable-dev-shm-usage", "--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        await page.goto(f"file://{html_path}")
        await page.wait_for_timeout(200)

        # Deterministic frame capture loop
        for i in range(total_frames):
            frame_file = temp_dir / f"frame_{i:04d}.png"
            t_sec = i / fps

            # Seek CSS animations / Web Animations API deterministically if supported
            await page.evaluate(f"""
                (t) => {
                    if (window.__seekAnimation) {
                        window.__seekAnimation(t);
                    } else if (document.getAnimations) {
                        document.getAnimations().forEach(anim => {
                            anim.currentTime = t * 1000;
                            anim.pause();
                        });
                    }
                }
            """, t_sec)

            await page.screenshot(path=str(frame_file), omit_background=True)

        await browser.close()

    # Determine optimal codec based on output container extension
    ext = out_path.suffix.lower()
    if ext == ".mov":
        # Apple ProRes 4444 with pristine 10-bit Alpha channel
        codec_args = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
    elif ext == ".webm":
        # WebM VP9 with Alpha channel
        codec_args = ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18"]
    else:
        # Standard broadcast MP4
        codec_args = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow"]

    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", str(temp_dir / "frame_%04d.png"),
        *codec_args,
        "-movflags", "+faststart",
        "-loglevel", "error",
        str(out_path)
    ]
    subprocess.run(cmd, check=True)

    for f in temp_dir.glob("*.png"):
        f.unlink()
    try:
        temp_dir.rmdir()
    except Exception:
        pass
    print(f"[BAŞARILI] Deterministic motion render tamamlandı: {out_path}")

asyncio.run(render_html_to_video())
PY_EOF
