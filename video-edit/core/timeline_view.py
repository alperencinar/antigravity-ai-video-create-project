#!/usr/bin/env python3
"""
core/timeline_view.py
Videonun belirli bir zaman penceresindeki (ör. kesim sınırları çevresi)
karelerini (filmstrip) ve ses dalga formunu (waveform) tek bir PNG grafiğinde birleştirir.
Yapay zeka ajanının kurgu kalitesini görsel ve işitsel olarak denetlemesini (self-evaluation) sağlar.
"""

import sys
import argparse
import subprocess
from pathlib import Path
import numpy as np

def generate_timeline_view(video_path: Path, output_png: Path, start: float, end: float, num_frames: int = 5):
    """FFmpeg ve Matplotlib kullanarak filmstrip + waveform PNG oluşturur."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    duration = end - start
    if duration <= 0:
        duration = 1.0
        end = start + 1.0

    # 1. Num frames kadar kare çıkar
    temp_dir = output_png.parent / "temp_frames"
    temp_dir.mkdir(parents=True, exist_ok=True)
    frame_paths = []

    times = np.linspace(start, end, num_frames)
    for i, t in enumerate(times):
        fpath = temp_dir / f"frame_{i:02d}.png"
        cmd = [
            "ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", str(video_path),
            "-vframes", "1", "-pix_fmt", "rgb24",
            "-loglevel", "error",
            str(fpath)
        ]
        subprocess.run(cmd, check=False)
        if fpath.exists():
            frame_paths.append((t, fpath))

    # 2. Sesi WAV olarak çıkar ve dalga formunu oku
    temp_wav = temp_dir / "clip_audio.wav"
    cmd_audio = [
        "ffmpeg", "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
        "-i", str(video_path), "-vn", "-ar", "8000", "-ac", "1",
        "-loglevel", "error", str(temp_wav)
    ]
    subprocess.run(cmd_audio, check=False)

    waveform = np.array([])
    if temp_wav.exists() and temp_wav.stat().st_size > 44:
        try:
            import soundfile as sf
            data, samplerate = sf.read(str(temp_wav))
            waveform = data
        except Exception:
            try:
                import wave
                with wave.open(str(temp_wav), "rb") as wf:
                    raw = wf.readframes(wf.getnframes())
                    waveform = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            except Exception:
                waveform = np.zeros(100)

    # 3. Matplotlib ile Filmstrip + Dalga Formu Çiz
    fig = plt.figure(figsize=(12, 6), dpi=100)
    
    # Üst kısım: Kareler
    if frame_paths:
        for idx, (t, fp) in enumerate(frame_paths):
            ax = plt.subplot2grid((2, len(frame_paths)), (0, idx))
            img = Image.open(fp)
            ax.imshow(img)
            ax.set_title(f"{t:.2f}s", fontsize=9)
            ax.axis("off")

    # Alt kısım: Dalga Formu
    ax_wave = plt.subplot2grid((2, 1), (1, 0))
    if len(waveform) > 0:
        ax_wave.plot(np.linspace(start, end, len(waveform)), waveform, color="#2563eb", linewidth=0.8)
        ax_wave.set_xlim(start, end)
        ax_wave.set_ylabel("Genlik (Audio)")
        ax_wave.set_xlabel("Zaman (sn)")
        ax_wave.grid(True, linestyle="--", alpha=0.5)
    else:
        ax_wave.text(0.5, 0.5, "Ses kanalı bulunamadı", ha="center", va="center")

    plt.suptitle(f"Zaman Çizelgesi İncelemesi: {video_path.name} ({start:.2f}s - {end:.2f}s)", fontsize=12)
    plt.tight_layout()
    plt.savefig(output_png)
    plt.close()

    # Temizlik
    for _, fp in frame_paths:
        if fp.exists():
            fp.unlink()
    if temp_wav.exists():
        temp_wav.unlink()
    if temp_dir.exists():
        temp_dir.rmdir()

    print(f"[BAŞARILI] Zaman çizelgesi görseli kaydedildi: {output_png}")

def main():
    parser = argparse.ArgumentParser(description="Generate timeline filmstrip and waveform PNG")
    parser.add_argument("video", type=str, help="Girdi video dosyası")
    parser.add_argument("start", type=float, help="Başlangıç saniyesi")
    parser.add_argument("end", type=float, help="Bitiş saniyesi")
    parser.add_argument("-o", "--output", type=str, default="workspace/edit/verify/timeline.png", help="Çıktı PNG dosyası")
    parser.add_argument("--frames", type=int, default=5, help="Çıkarılacak filmstrip kare sayısı")
    args = parser.parse_args()

    v_path = Path(args.video).resolve()
    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if not v_path.exists():
        print(f"Hata: Video bulunamadı: {v_path}", file=sys.stderr)
        sys.exit(1)

    generate_timeline_view(v_path, out_path, args.start, args.end, num_frames=args.frames)

if __name__ == "__main__":
    main()
