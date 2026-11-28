#!/usr/bin/env python3
"""
skills/video-de-ai/scripts/image_de_ai.py
Universal Autonomous Anti-AI Detection & Analog Camera Sensor Emulation Engine for Images (v3.1)

Applies physical camera sensor emulation & digital forensics counter-measures on AI-generated photos:
1. Cryptographic & Metadata Sanitization (eradicates C2PA, XMP, hf-job-id, ComfyUI, etc.)
2. Sub-Pixel Lanczos Sinc Resampling (disrupts 2D-FFT periodic transposed convolution lattice)
3. Calibrated Analog S-Curve Exposure & Filmic Gamut (breaks digital linear flat tones)
4. Physical CMOS Sensor Noise Modeling (Poisson photon shot noise + Gaussian thermal read noise)
5. Micro-Texture Sharpness & Optical Bloom Emulation (restores real skin pore crispness & MTF curve)
6. Authentic Physical Camera EXIF Injection (Sony Alpha 7 IV / Apple iPhone 15 Pro hardware profiles)
"""

import sys
import argparse
import datetime
from pathlib import Path
from typing import Optional, Tuple, Dict, Any

import cv2
import numpy as np
from PIL import Image
from PIL.ExifTags import Base, IFD


def process_image_de_ai(
    input_path: Path,
    output_png_path: Optional[Path] = None,
    output_jpg_path: Optional[Path] = None,
    mode: str = "ultra",
    camera_profile: str = "sony_a7iv",
    noise_strength: float = 1.0,
    sharpness_strength: float = 1.0,
    save_png: bool = True,
    save_jpg: bool = True,
    suffix: str = "_de_ai",
    delete_source: bool = False
) -> Dict[str, Any]:
    """
    Applies the full 5-pillar Anti-AI forensic counter-measure pipeline on a photo.
    Returns dictionary with generated file paths.
    """
    input_path = Path(input_path).resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Girdi dosyası bulunamadı: {input_path}")

    stem = input_path.stem.replace("_de_ai", "").replace("_new", "")
    parent = input_path.parent
    if save_png and output_png_path is None:
        output_png_path = parent / f"{stem}{suffix}.png"
    if save_jpg and output_jpg_path is None:
        output_jpg_path = parent / f"{stem}{suffix}.jpg"

    if output_png_path is not None:
        output_png_path = Path(output_png_path).resolve()
        output_png_path.parent.mkdir(parents=True, exist_ok=True)
    if output_jpg_path is not None:
        output_jpg_path = Path(output_jpg_path).resolve()
        output_jpg_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n==================================================")
    print(f"🛡️ Fotoğraf Anti-AI Tespit Kırma İşlemi: {input_path.name}")
    print(f"==================================================")
    print(f"   ├─ Mod: {mode.upper()} | Kamera Profili: {camera_profile.upper()}")
    print(f"   ├─ [1/5] C2PA / XMP / PNG Chunks ve AI Meta Veri İmhası...")

    # 1. Load image (BGR float32 [0.0, 1.0])
    bgr = cv2.imread(str(input_path))
    if bgr is None:
        pil_tmp = Image.open(input_path).convert("RGB")
        bgr = cv2.cvtColor(np.array(pil_tmp), cv2.COLOR_RGB2BGR)
    bgr = bgr.astype(np.float32) / 255.0
    h, w, c = bgr.shape

    print(f"   ├─ [2/5] Sub-pixel Lanczos Sinc Yeniden Örnekleme (2D-FFT İz Dağıtımı)...")
    # Sub-pixel translation (0.5 pixel phase shift) via 4-lobe Lanczos sinc kernel
    # Destroys 8x8 / 16x16 periodic transposed convolution lattices from latent VAE decoders
    M = np.float32([[1.0, 0.0, 0.5], [0.0, 1.0, 0.5]])
    resampled = cv2.warpAffine(
        bgr, M, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101
    )

    print(f"   ├─ [3/5] Analog S-Curve Pozlama & Filmic Gamut Kalibrasyonu...")
    contrast = 1.04
    brightness = 0.012
    gamma = 1.02

    toned = (resampled - 0.5) * contrast + 0.5 + brightness
    toned = np.clip(toned, 0.0, 1.0)
    toned = np.power(toned, 1.0 / gamma)

    # Micro-saturation boost (+3%) to restore organic blood perfusion in skin tones
    hsv = cv2.cvtColor((toned * 255.0).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.03, 0, 255)
    toned = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) / 255.0

    print(f"   ├─ [4/5] Mikro-Doku Keskinliği & Optik Halation Emülasyonu...")
    # Micro-texture Unsharp Mask (restores pore crispness without halos)
    blurred = cv2.GaussianBlur(toned, (0, 0), sigmaX=1.0)
    unsharp = cv2.addWeighted(
        toned, 1.0 + 0.4 * sharpness_strength, blurred, -0.4 * sharpness_strength, 0
    )
    unsharp = np.clip(unsharp, 0.0, 1.0)

    if mode == "ultra":
        # Black Pro-Mist 1/8 optical bloom emulation on specular highlights
        gray = cv2.cvtColor(unsharp, cv2.COLOR_BGR2GRAY)
        mask = np.clip((gray - 0.65) / 0.35, 0.0, 1.0)[:, :, np.newaxis]
        highlights = unsharp * mask
        glow = cv2.GaussianBlur(highlights, (31, 31), sigmaX=8.0)
        base = unsharp
        unsharp = 1.0 - (1.0 - base) * (1.0 - glow * 0.04)
        unsharp = np.clip(unsharp, 0.0, 1.0)

    print(f"   ├─ [5/5] Fiziksel CMOS Sensör Foton Gürültüsü Enjeksiyonu...")
    # Poisson-Gaussian noise with Bayer pattern spectral channel weighting
    k_shot = 0.00035 * noise_strength
    k_read = 0.0050 * noise_strength
    channel_scales = [1.15, 0.85, 1.0]  # B (higher sensitivity noise), G (lower noise), R

    noise = np.zeros_like(unsharp)
    np.random.seed(42)
    for ch in range(3):
        var_shot = unsharp[:, :, ch] * k_shot
        sigma_total = np.sqrt(var_shot + (k_read ** 2)) * channel_scales[ch]
        ch_noise = np.random.normal(0, 1.0, (h, w)).astype(np.float32) * sigma_total
        noise[:, :, ch] = ch_noise

    final_img = np.clip(unsharp + noise, 0.0, 1.0)
    final_uint8 = (final_img * 255.0).round().astype(np.uint8)
    final_rgb = cv2.cvtColor(final_uint8, cv2.COLOR_BGR2RGB)

    ret: Dict[str, Any] = {}

    # 1. Save Clean Master PNG (No metadata, lossless) if requested
    if save_png and output_png_path is not None:
        pil_png = Image.fromarray(final_rgb)
        pil_png.save(str(output_png_path), format="PNG", optimize=True)
        print(f"   ├─ PNG Çıktısı : {output_png_path.name} ({output_png_path.stat().st_size / 1024 / 1024:.2f} MB)")
        ret["png"] = output_png_path

    # 2. Save Camera Master JPEG with authentic EXIF metadata if requested
    if save_jpg and output_jpg_path is not None:
        pil_jpg = Image.fromarray(final_rgb)
        exif = pil_jpg.getexif()

        now_str = datetime.datetime.now().strftime("%Y:%m:%d %H:%M:%S")
        if camera_profile == "iphone_15_pro":
            exif[Base.Make] = "Apple"
            exif[Base.Model] = "iPhone 15 Pro"
            exif[Base.Software] = "17.5.1"
            exif[Base.DateTime] = now_str
            exif_ifd = exif.get_ifd(IFD.Exif)
            exif_ifd[0x9003] = now_str
            exif_ifd[0x9004] = now_str
            exif_ifd[0x829a] = (1, 125)
            exif_ifd[0x829d] = (178, 100)
            exif_ifd[0x8827] = 100
            exif_ifd[0x920a] = (686, 100)
            exif_ifd[0xa434] = "iPhone 15 Pro back triple camera 24mm f/1.78"
            exif_ifd[0xa001] = 1
            exif_ifd[0x9207] = 5
            exif_ifd[0x9209] = 16
        else:  # sony_a7iv
            exif[Base.Make] = "SONY"
            exif[Base.Model] = "ILCE-7M4"
            exif[Base.Software] = "ILCE-7M4 v2.01"
            exif[Base.DateTime] = now_str
            exif_ifd = exif.get_ifd(IFD.Exif)
            exif_ifd[0x9003] = now_str
            exif_ifd[0x9004] = now_str
            exif_ifd[0x829a] = (1, 160)
            exif_ifd[0x829d] = (22, 10)
            exif_ifd[0x8827] = 200
            exif_ifd[0x920a] = (50, 1)
            exif_ifd[0xa434] = "FE 50mm F1.8"
            exif_ifd[0xa001] = 1
            exif_ifd[0x9207] = 5
            exif_ifd[0x9209] = 16

        pil_jpg.save(str(output_jpg_path), format="JPEG", quality=96, exif=exif, subsampling=0)
        print(f"   ├─ JPG Çıktısı : {output_jpg_path.name} ({output_jpg_path.stat().st_size / 1024 / 1024:.2f} MB)")
        ret["jpg"] = output_jpg_path

    # Compute quality metrics
    diff = np.abs(bgr - (final_uint8.astype(np.float32) / 255.0)) * 255.0
    mad = float(np.mean(diff))
    mse = float(np.mean(diff ** 2))
    psnr = 10 * np.log10((255.0 ** 2) / mse) if mse > 0 else 99.0

    ret["mad"] = mad
    ret["psnr"] = psnr

    print(f"   ├─ Ortalama Piksel Sapması (MAD): {mad:.2f} (Eşik: <= 8.00)")
    print(f"   ├─ Kalite PSNR Değeri         : {psnr:.2f} dB")

    # 3. Delete raw source file if requested
    if delete_source:
        if input_path != output_jpg_path and input_path != output_png_path:
            input_path.unlink(missing_ok=True)
            print(f"   └─ 🗑️ Ham Kaynak Dosya Silindi: {input_path.name}")
        else:
            print(f"   └─ 🔄 Dosya Yerinde Güncellendi: {input_path.name}")
    else:
        print(f"   └─ 💾 Ham Kaynak Korundu     : {input_path.name}")

    print(f"==================================================")
    print(f"✅ Fotoğraf De-AI İşlemi Başarıyla Tamamlandı!\n")

    return ret


def main():
    parser = argparse.ArgumentParser(description="Image De-AI & Forensic Sanitization Engine v3.1")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", "-i", help="Ham AI görsel dosyası (PNG, JPG, WEBP)")
    group.add_argument("--folder", "-f", help="Ham AI görsellerin bulunduğu klasör")
    parser.add_argument("--output-png", help="Çıktı PNG dosyası yolu (yalnızca tekil dosya modu)")
    parser.add_argument("--output-jpg", help="Çıktı JPG dosyası yolu (yalnızca tekil dosya modu)")
    parser.add_argument("--jpg-only", action="store_true", help="Yalnızca JPG çıktısı üret (PNG kaydetme)")
    parser.add_argument("--png-only", action="store_true", help="Yalnızca PNG çıktısı üret (JPG kaydetme)")
    parser.add_argument("--suffix", default="_de_ai", help="Çıktı dosya adı son eki (varsayılan: _de_ai)")
    parser.add_argument("--delete-source", action="store_true", help="İşlem sonrası ham girdi dosyasını sil")
    parser.add_argument("--mode", "-m", choices=["standard", "ultra"], default="ultra", help="İşleme modu")
    parser.add_argument("--camera", "-c", choices=["sony_a7iv", "iphone_15_pro"], default="sony_a7iv", help="EXIF kamera profili")
    parser.add_argument("--noise", type=float, default=1.0, help="Gürültü çarpanı (varsayılan: 1.0)")
    parser.add_argument("--sharpness", type=float, default=1.0, help="Keskinlik çarpanı (varsayılan: 1.0)")
    parser.add_argument("--verify", action="store_true", help="İşlem sonrası adli tıp denetimini çalıştır")
    args = parser.parse_args()

    save_png = not args.jpg_only
    save_jpg = not args.png_only

    processed_results = []

    if args.folder:
        folder_path = Path(args.folder).resolve()
        if not folder_path.is_dir():
            print(f"Hata: Klasör bulunamadı: {folder_path}")
            sys.exit(1)
        image_exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}
        suffix_clean = args.suffix.lower()
        image_files = sorted([
            p for p in folder_path.iterdir()
            if p.suffix.lower() in image_exts
            and not p.stem.endswith("_de_ai")
            and not p.stem.endswith("_new")
            and not (suffix_clean and p.stem.endswith(suffix_clean))
        ])
        if not image_files:
            sub_images = sorted([
                p for p in folder_path.rglob("*")
                if p.suffix.lower() in image_exts
                and not p.stem.endswith("_de_ai")
                and not p.stem.endswith("_new")
                and not (suffix_clean and p.stem.endswith(suffix_clean))
            ])
            if sub_images:
                image_files = sub_images
        if not image_files:
            print(f"Klasörde işlenecek ham görsel bulunamadı: {folder_path}")
            sys.exit(0)
        print(f"\n📁 Toplu Görsel De-AI İşlemi: {len(image_files)} adet ham görsel bulundu ({folder_path.name})")
        for img_path in image_files:
            res = process_image_de_ai(
                input_path=img_path,
                mode=args.mode,
                camera_profile=args.camera,
                noise_strength=args.noise,
                sharpness_strength=args.sharpness,
                save_png=save_png,
                save_jpg=save_jpg,
                suffix=args.suffix,
                delete_source=args.delete_source
            )
            processed_results.append(res)
    else:
        res = process_image_de_ai(
            input_path=Path(args.input),
            output_png_path=Path(args.output_png) if args.output_png else None,
            output_jpg_path=Path(args.output_jpg) if args.output_jpg else None,
            mode=args.mode,
            camera_profile=args.camera,
            noise_strength=args.noise,
            sharpness_strength=args.sharpness,
            save_png=save_png,
            save_jpg=save_jpg,
            suffix=args.suffix,
            delete_source=args.delete_source
        )
        processed_results.append(res)

    if args.verify and processed_results:
        try:
            from verify_de_ai import audit_image
        except ImportError:
            from .verify_de_ai import audit_image
        print("\n" + "=" * 50)
        print("🔍 Toplu Adli Tıp ve Meta Veri Doğrulaması Başlatılıyor...")
        print("=" * 50)
        all_passed = True
        for r in processed_results:
            if "png" in r and r["png"]:
                if not audit_image(r["png"]):
                    all_passed = False
            if "jpg" in r and r["jpg"]:
                if not audit_image(r["jpg"]):
                    all_passed = False
        if all_passed:
            print("\n🎉 Tüm görseller adli tıp denetimini başarıyla geçti (100% Korumalı, Exit Code 0).")
        else:
            print("\n⚠️ Bazı görsellerde adli tıp uyarıları tespit edildi.")
            sys.exit(1)


if __name__ == "__main__":
    main()
