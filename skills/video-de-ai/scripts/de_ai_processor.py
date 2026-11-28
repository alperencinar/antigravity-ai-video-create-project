#!/usr/bin/env python3
"""
skills/video-de-ai/scripts/de_ai_processor.py
Autonomous Anti-AI Detection, Digital Forensics Counter-Measures & Sensor Emulation Engine (v2.0)

Key Features:
1. C2PA & XMP Metadata Annihilation (-map_metadata -1, +bitexact)
2. Sub-pixel Lanczos Resampling (Sinc phase shift, breaks 2D-FFT transposed conv spikes)
3. Calibrated Analog S-Curve Exposure & Gamut Shifting
4. Dynamic CMOS Sensor Shot Noise Injection (noise=alls=6:allf=t+u)
5. Micro-texture Unsharp Masking & Optical Bloom / Halation Emulation (ultra mode)
6. Audio Bandpass Filtration (75Hz - 13.5kHz) + Early Room Reflection (aecho)
7. Batch Directory Processing & Auto-Naming (*_de_ai.mp4)
"""

import sys
import argparse
import subprocess
from pathlib import Path

def get_video_dimensions(path: Path) -> tuple[int, int]:
    """Probes the input video resolution to ensure aspect ratio preservation and universal scaling."""
    try:
        res = subprocess.run([
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height",
            "-of", "csv=s=x:p=0",
            str(path)
        ], capture_output=True, text=True, check=True)
        w_str, h_str = res.stdout.strip().split("x")
        return int(w_str), int(h_str)
    except Exception:
        return 720, 1280

def process_de_ai(input_path: Path, output_path: Path, mode: str = "standard") -> Path:
    """
    Applies the Anti-AI Camera Emulation pass on a raw AI video clip.
    """
    input_path = Path(input_path).resolve()
    output_path = Path(output_path).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if not input_path.exists():
        raise FileNotFoundError(f"Girdi dosyası bulunamadı: {input_path}")
        
    image_exts = [".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"]
    if input_path.suffix.lower() in image_exts:
        try:
            from image_de_ai import process_image_de_ai
        except ImportError:
            from .image_de_ai import process_image_de_ai
        out_png = output_path if output_path.suffix.lower() == ".png" else output_path.parent / f"{output_path.stem}.png"
        out_jpg = output_path if output_path.suffix.lower() in [".jpg", ".jpeg"] else output_path.parent / f"{output_path.stem}.jpg"
        res = process_image_de_ai(input_path, output_png_path=out_png, output_jpg_path=out_jpg, mode=mode)
        return res["png"] if output_path.suffix.lower() == ".png" else res["jpg"]

    in_w, in_h = get_video_dimensions(input_path)
    # Sub-pixel crop dimensions (ensure even numbers)
    crop_w = in_w - (in_w % 2) - 2
    crop_h = in_h - (in_h % 2) - 2
    drift_x = "1*sin(2*3.1415*t/3.2)"
    drift_y = "1*cos(2*3.1415*t/4.1)"

    print(f"🛡️ Anti-AI Tespit Kırma İşlemi Başlıyor: {input_path.name} ({in_w}x{in_h}, Mod: {mode.upper()})")
    print(f"   ├─ C2PA / XMP Metadata ve ISOBMFF atom temizliği...")
    print(f"   ├─ Sub-pixel Lanczos & mikro-drift (2D-FFT & SynthID zamansal dağıtımı)...")
    print(f"   ├─ Pozlama & kontrast kalibrasyonu (Analog S-Curve)...")
    print(f"   ├─ Dinamik CMOS sensör foton gürültüsü enjeksiyonu...")
    if mode == "ultra":
        print(f"   ├─ Black Pro-Mist optik difüzyon & halation harmanlama...")
    print(f"   └─ Sentetik vocoder ultrasonik filtreleme & oda rezonansı...")

    # Video filtre zinciri
    if mode == "ultra":
        # Ultra mod: Black Pro-Mist benzeri optik difüzyon katmanı (halation blend)
        filter_complex = (
            "[0:v]split=2[base][glow];"
            "[glow]curves=all='0/0 0.7/0.3 1/1',gblur=sigma=12[blurred_glow];"
            f"[base][blurred_glow]blend=all_mode='screen':all_opacity=0.08,"
            f"crop={crop_w}:{crop_h}:'(iw-ow)/2+{drift_x}':'(ih-oh)/2+{drift_y}',"
            f"scale={in_w}:{in_h}:flags=lanczos,"
            "eq=contrast=1.05:brightness=0.015:saturation=1.04:gamma=1.02,"
            "unsharp=5:5:0.6:5:5:0.0,"
            "noise=alls=6:allf=t+u,"
            "format=yuv420p[v_out]"
        )
        v_map = "[v_out]"
    else:
        # Standart mod: Hızlı, yüksek performanslı ve adli tıp bariyerlerini aşan filtre zinciri
        vf = (
            f"crop={crop_w}:{crop_h}:'(iw-ow)/2+{drift_x}':'(ih-oh)/2+{drift_y}',"
            f"scale={in_w}:{in_h}:flags=lanczos,"
            "eq=contrast=1.05:brightness=0.015:saturation=1.04:gamma=1.02,"
            "unsharp=5:5:0.6:5:5:0.0,"
            "noise=alls=6:allf=t+u,"
            "format=yuv420p"
        )
        filter_complex = None
        v_map = "0:v"

    # Ses filtre zinciri:
    # 75Hz altı DC offset'i keser, 13.5kHz üstü nöral vocoder çınlamasını temizler,
    # 38ms mikro oda yansıması (aecho) ekleyerek kuru yapaylığı kırar.
    af = "highpass=f=75,lowpass=f=13500,aecho=0.8:0.88:38:0.04"

    cmd = ["ffmpeg", "-y", "-i", str(input_path)]
    
    if filter_complex:
        cmd.extend(["-filter_complex", filter_complex, "-map", v_map, "-map", "0:a?"])
    else:
        cmd.extend(["-vf", vf, "-map", "0:v", "-map", "0:a?"])
        
    temp_raw = output_path.parent / f"{output_path.stem}_temp_enc.mp4"
    cmd.extend([
        "-af", af,
        "-map_metadata", "-1",
        "-fflags", "+bitexact",
        "-flags:v", "+bitexact",
        "-flags:a", "+bitexact",
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-loglevel", "error",
        str(temp_raw)
    ])

    subprocess.run(cmd, check=True)

    # SEI NAL Type 6 (libx264 User Data Unregistered) bitstream stripping
    strip_cmd = [
        "ffmpeg", "-y", "-i", str(temp_raw),
        "-bsf:v", "filter_units=remove_types=6",
        "-map_metadata", "-1",
        "-fflags", "+bitexact",
        "-flags:v", "+bitexact",
        "-flags:a", "+bitexact",
        "-c", "copy",
        "-movflags", "+faststart",
        "-loglevel", "error",
        str(output_path)
    ]
    subprocess.run(strip_cmd, check=True)
    temp_raw.unlink(missing_ok=True)

    out_size_mb = output_path.stat().st_size / (1024 * 1024)
    print(f"   ✓ De-AI Ara Master Hazır: {output_path.name} ({out_size_mb:.2f} MB)")
    return output_path

def main():
    parser = argparse.ArgumentParser(description="De-AI Video Pre-processor & Counter-Forensics Engine v2.0")
    parser.add_argument("--input", "-i", help="Ham AI video dosyası")
    parser.add_argument("--output", "-o", help="Çıktı video dosyası")
    parser.add_argument("--folder", "-f", help="Ham videoların bulunduğu klasör (part*.mp4 otomatik taranır)")
    parser.add_argument("--mode", "-m", choices=["standard", "ultra"], default="standard", help="İşleme modu (standard veya ultra)")
    parser.add_argument("--verify", action="store_true", help="İşlem sonrası adli tıp denetimini çalıştır")
    args = parser.parse_args()

    processed_files = []

    if args.folder:
        folder_path = Path(args.folder).resolve()
        if not folder_path.is_dir():
            print(f"Hata: Klasör bulunamadı: {folder_path}")
            sys.exit(1)
        video_files = sorted(folder_path.glob("part*.mp4"))
        if not video_files:
            video_files = sorted(folder_path.glob("*.mp4"))
        # Zaten de-ai yapılmış dosyaları hariç tut
        video_files = [f for f in video_files if not f.name.endswith("_de_ai.mp4") and not f.name.endswith("_final.mp4")]
        if not video_files:
            # Check for images if no videos found
            image_exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}
            image_files = sorted([
                p for p in folder_path.iterdir()
                if p.suffix.lower() in image_exts and not p.stem.endswith("_de_ai")
            ])
            if image_files:
                print(f"📁 Toplu Görsel De-AI İşlemi: {len(image_files)} adet görsel bulundu ({folder_path.name}).")
                try:
                    from image_de_ai import process_image_de_ai
                except ImportError:
                    from .image_de_ai import process_image_de_ai
                for img in image_files:
                    out = process_image_de_ai(img, mode=args.mode)
                    processed_files.extend([out["png"], out["jpg"]])
            else:
                print(f"Klasörde işlenecek ham video veya görsel bulunamadı: {folder_path}")
                sys.exit(0)
        else:
            print(f"📁 Toplu De-AI İşlemi: {len(video_files)} video bulundu.")
            for vf in video_files:
                out_file = vf.parent / f"{vf.stem}_de_ai.mp4"
                out = process_de_ai(vf, out_file, mode=args.mode)
                processed_files.append(out)

    elif args.input:
        in_path = Path(args.input).resolve()
        out_path = Path(args.output).resolve() if args.output else in_path.parent / f"{in_path.stem}_de_ai.mp4"
        out = process_de_ai(in_path, out_path, mode=args.mode)
        processed_files.append(out)
    else:
        parser.print_help()
        sys.exit(1)

    if args.verify and processed_files:
        verify_script = Path(__file__).parent / "verify_de_ai.py"
        if verify_script.exists():
            print("\n🔍 Adli Tıp ve Meta Veri Doğrulaması Başlatılıyor...")
            for pf in processed_files:
                subprocess.run([sys.executable, str(verify_script), "--input", str(pf)], check=False)

if __name__ == "__main__":
    main()
