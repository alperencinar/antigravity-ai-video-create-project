#!/usr/bin/env python3
"""
core/multiclip_reels.py
Bir klasördeki 2 veya daha fazla ham videoyu (8-10 sn) alarak
otomatik olarak viral bir dikey (1080x1920) Instagram Reels / TikTok videosu üretir.

İşlem Adımları:
1. Klipleri keşfet ve en dinamik 2-3 saniyelik planları seç.
2. Dikey 1080x1920 formatına akıllı ölçekle & kırp (scale & crop).
3. Sinematik renk derecelendirmesi (grade) uygula.
4. 30ms ses yumuşatma (afade) ile patlamaları önleyerek birleştir.
5. HyperFrames Kanca Başlığı ve Ürün/Marka Bilgi Kartı katmanlarını giydir.
6. Klasör içine final_reels.mp4 ve timeline_check.png oluştur.
"""

import sys
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

CORE_DIR = Path(__file__).parent.resolve()
BASE_DIR = CORE_DIR.parent
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))
from post_processor import MasterPostProcessor

def get_video_info(video_path: Path):
    """Videonun süre ve çözünürlük bilgilerini döner."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=width,height",
        "-of", "json", str(video_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    dur = float(data.get("format", {}).get("duration", 5.0))
    streams = data.get("streams", [{}])
    w = int(streams[0].get("width", 1080))
    h = int(streams[0].get("height", 1920))
    return {"duration": dur, "width": w, "height": h}

def process_and_slice_clip(
    src_clip: Path,
    out_clip: Path,
    start_time: float,
    slice_duration: float,
    grade_preset: str = "punch"
):
    """
    Klipten belirli saniyeyi keser, 1080x1920 dikey formata getirir,
    renk derecelendirir ve 30ms ses geçişi uygular.
    """
    from grade import GRADE_PRESETS

    color_filter = GRADE_PRESETS.get(grade_preset, GRADE_PRESETS["punch"])
    # 1080x1920 merkeze oturt ve kırp
    scale_crop_filter = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    full_vf = f"{scale_crop_filter},{color_filter}"

    fade_dur = min(0.03, slice_duration / 2)
    fade_out_st = max(0.0, slice_duration - fade_dur)
    af = f"afade=t=in:st=0:d={fade_dur:.3f},afade=t=out:st={fade_out_st:.3f}:d={fade_dur:.3f}"

    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{start_time:.3f}", "-t", f"{slice_duration:.3f}",
        "-i", str(src_clip),
        "-vf", full_vf,
        "-af", af,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k",
        "-loglevel", "error",
        str(out_clip)
    ]
    subprocess.run(cmd, check=True)

def main():
    parser = argparse.ArgumentParser(description="Multi-Clip Automated Reels Editor")
    parser.add_argument("--folder", "-f", type=str, required=True, help="Ham videoların bulunduğu klasör")
    parser.add_argument("--title", type=str, default="Bu Fiyata Bu Konfor Şaka mı?", help="İlk 3 saniye kanca başlığı")
    parser.add_argument("--badge", type=str, default="GÜNCELLENDİ 2026", help="Üst rozet metni")
    parser.add_argument("--card-title", "--car-title", dest="car_title", type=str, default="Özel Seçilmiş Premium Fırsat", help="Bilgi kartı başlığı")
    parser.add_argument("--style", type=str, default="punch", help="Renk profili (punch, warm_cinematic, cold_tech)")
    parser.add_argument("--beat-duration", type=float, default=2.5, help="Her klip sahnesinin saniyesi (Reels ritmi)")
    parser.add_argument("--no-de-ai", action="store_true", help="De-AI sterilizasyonunu kapat")
    args = parser.parse_args()

    folder_path = Path(args.folder).resolve()
    if not folder_path.exists():
        print(f"Hata: Klasör bulunamadı: {folder_path}", file=sys.stderr)
        sys.exit(1)

    # 1. Klasördeki tüm video dosyalarını topla
    video_extensions = {".mp4", ".mov", ".mkv", ".webm"}
    raw_clips = [f for f in sorted(folder_path.iterdir()) if f.suffix.lower() in video_extensions and not f.name.startswith("final_") and not f.name.startswith("temp_")]

    if not raw_clips:
        print(f"Hata: {folder_path} altında işlenecek ham video bulunamadı!", file=sys.stderr)
        sys.exit(1)

    print(f"\n🎬 [REELS OTOMASYONU] {len(raw_clips)} adet ham video bulundu:")
    for idx, c in enumerate(raw_clips, 1):
        info = get_video_info(c)
        print(f"  {idx}. {c.name} ({info['duration']:.1f}s, {info['width']}x{info['height']})")

    temp_dir = folder_path / "temp_reels_build"
    temp_dir.mkdir(parents=True, exist_ok=True)

    # 2. Her klipten dinamik plan çıkar
    sliced_paths = []
    beat_dur = args.beat_duration

    for idx, clip in enumerate(raw_clips, 1):
        info = get_video_info(clip)
        dur = info["duration"]
        # Klibin başındaki titremeyi atlayıp merkezini al (ör. 1.0s başlangıç)
        start_t = 1.0 if dur > (beat_dur + 1.5) else 0.0
        actual_slice_dur = min(beat_dur, dur - start_t)

        out_slice = temp_dir / f"slice_{idx:02d}.mp4"
        print(f"[*] Klip {idx} işleniyor: {clip.name} (Plan: {start_t:.1f}s - {start_t+actual_slice_dur:.1f}s)")
        process_and_slice_clip(
            src_clip=clip,
            out_clip=out_slice,
            start_time=start_t,
            slice_duration=actual_slice_dur,
            grade_preset=args.style
        )
        sliced_paths.append((out_slice, actual_slice_dur))

    # 3. Klipleri birleştir (Concat)
    concat_list = temp_dir / "concat_list.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for sp, _ in sliced_paths:
            f.write(f"file '{sp.resolve()}'\n")

    concat_out = temp_dir / "concat_full.mp4"
    print("[*] Planlar kesintisiz birleştiriliyor...")
    cmd_concat = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-c", "copy", "-loglevel", "error",
        str(concat_out)
    ]
    subprocess.run(cmd_concat, check=True)

    total_reels_dur = sum(d for _, d in sliced_paths)
    print(f"[*] Toplam Reels Süresi: {total_reels_dur:.2f} saniye")

    # 4. Kanca Başlığı Renderı (0.0s - 3.5s)
    hook_video = temp_dir / "hook_overlay.mp4"
    hook_template = BASE_DIR / "motion" / "templates" / "hook_overlay_9x16.html"
    render_motion_sh = BASE_DIR / "motion" / "render_motion.sh"

    custom_hook_html = temp_dir / "custom_hook.html"
    html_text = hook_template.read_text(encoding="utf-8")
    html_text = html_text.replace("Bu Yapay Zeka Aracı <span class=\"highlight\">Tüm Sektörü</span> Değiştirecek!", args.title)
    html_text = html_text.replace("GÜNCELLENDİ 2026", args.badge)
    custom_hook_html.write_text(html_text, encoding="utf-8")

    print("[*] 1. Kanca Katmanı Render Ediliyor...")
    subprocess.run(["bash", str(render_motion_sh), str(custom_hook_html), str(hook_video), "3.5"], check=True)

    # 5. Ürün/Marka Bilgi Kartı Renderı (3.5s - son)
    card_video = temp_dir / "card_overlay.mp4"
    card_template = BASE_DIR / "motion" / "templates" / "product_card_9x16.html"

    card_dur = max(2.0, total_reels_dur - 3.5)
    custom_card_html = temp_dir / "custom_card_badge.html"
    card_html_text = card_template.read_text(encoding="utf-8")
    card_html_text = card_html_text.replace("Özel Seçilmiş Premium Fırsat", args.car_title)
    card_html_text = card_html_text.replace('data-duration="5"', f'data-duration="{card_dur:.1f}"')
    custom_card_html.write_text(card_html_text, encoding="utf-8")

    print("[*] 2. Bilgi Kartı Katmanı Render Ediliyor...")
    subprocess.run(["bash", str(render_motion_sh), str(custom_card_html), str(card_video), f"{card_dur:.1f}"], check=True)

    # 6. Kompozisyonu Birleştir
    final_output = folder_path / "final_reels.mp4"
    print(f"[*] Katmanlar birleştiriliyor -> {final_output.name}")

    filter_complex = (
        "[0:v][1:v]overlay=enable='between(t,0,3.5)':eof_action=pass[v_hook];"
        f"[v_hook][2:v]overlay=enable='between(t,3.5,{total_reels_dur:.2f})':eof_action=pass[v_out]"
    )

    cmd_final = [
        "ffmpeg", "-y",
        "-i", str(concat_out),
        "-i", str(hook_video),
        "-i", str(card_video),
        "-filter_complex", filter_complex,
        "-map", "[v_out]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k",
        "-loglevel", "error",
        str(final_output)
    ]
    subprocess.run(cmd_final, check=True)
    print(f"[*] Ham render tamamlandı. De-AI sterilizasyonu uygulanıyor...")
    MasterPostProcessor.finalize(
        rendered_video=final_output,
        output_video=final_output,
        enable_de_ai=not args.no_de_ai,
        verify=True
    )

    # 7. Kalite Kontrol Paneli (timeline_check.png)
    verify_png = folder_path / "timeline_check.png"
    timeline_script = CORE_DIR / "timeline_view.py"
    subprocess.run([
        sys.executable, str(timeline_script),
        str(final_output), "0.0", f"{min(total_reels_dur, 7.0):.2f}",
        "-o", str(verify_png)
    ], check=True)

    # 8. Oturum Raporu
    summary_md = folder_path / "reels_summary.md"
    summary_text = f"""# Reels Kurgu Özeti

- **Tarih:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **İşlenen Ham Klipler:** {len(raw_clips)} adet ({', '.join(c.name for c in raw_clips)})
- **Reels Süresi:** {total_reels_dur:.2f} saniye (1080x1920 60fps)
- **Renk Profili:** `{args.style}`
- **Kanca Başlığı (0-3.5s):** "{args.title}"
- **Bilgi Kartı (3.5s+):** "{args.car_title}"
- **Çıktı Video:** [`final_reels.mp4`](file://{final_output})
- **Denetim Paneli:** [`timeline_check.png`](file://{verify_png})

> ✅ Bu video doğrudan Instagram Reels, TikTok ve YouTube Shorts'ta paylaşıma hazırdır.
"""
    summary_md.write_text(summary_text, encoding="utf-8")

    # Temizlik
    for sp, _ in sliced_paths:
        if sp.exists(): sp.unlink()
    if concat_list.exists(): concat_list.unlink()
    if concat_out.exists(): concat_out.unlink()
    if hook_video.exists(): hook_video.unlink()
    if card_video.exists(): card_video.unlink()
    if custom_hook_html.exists(): custom_hook_html.unlink()
    if custom_card_html.exists(): custom_card_html.unlink()
    try:
        temp_dir.rmdir()
    except Exception:
        pass

    print(f"\n🎉 [BAŞARILI] Reels Kurgusu Tamamlandı!")
    print(f"👉 Çıktı: {final_output}")
    print(f"👉 Denetim Görseli: {verify_png}")
    print(f"👉 Rapor: {summary_md}\n")

if __name__ == "__main__":
    main()
