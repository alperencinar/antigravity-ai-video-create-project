#!/usr/bin/env python3
"""
video-edit/pipeline.py
Yapay Zeka Video Kurgu ve Montaj Fabrikası Ana Orkestratörü.

Adımlar:
1. Döküm ve Analiz (transcribe.py + pack_transcripts.py)
2. Renk Derecelendirme (grade.py)
3. Hareketli Grafik & Kanca Üretimi (HyperFrames / HTML Şablonu)
4. Montaj, 30ms Fade ve Birleştirme (render.py)
5. Kendi Çıktısını Denetleme (timeline_view.py)
6. Oturum Hafızasını Kaydetme (workspace/edit/project.md)
"""

import sys
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

PIPELINE_DIR = Path(__file__).parent.resolve()

def run_step(description: str, cmd: list):
    """Komutu çalıştırır ve adım başlığını basar."""
    print(f"\n=======================================================")
    print(f"▶ ADIM: {description}")
    print(f"  Komut: {' '.join(str(c) for c in cmd)}")
    print(f"=======================================================")
    res = subprocess.run(cmd, check=True)
    return res

def main():
    parser = argparse.ArgumentParser(description="End-to-End AI Video Editing Pipeline")
    parser.add_argument("--input", "-i", type=str, required=True, help="Ham girdi video dosyası (.mp4)")
    parser.add_argument("--output", "-o", type=str, default="workspace/edit/final.mp4", help="Nihai çıktı MP4 dosyası")
    parser.add_argument("--style", type=str, choices=["punch", "warm_cinematic", "cold_tech", "neutral"], default="punch", help="Renk profili")
    parser.add_argument("--hook-title", type=str, default="Bu Yapay Zeka Aracı İşinizi Değiştirecek!", help="Kanca başlık metni")
    parser.add_argument("--preview", action="store_true", help="Hızlı önizleme modu (720p)")
    args = parser.parse_args()

    input_file = Path(args.input).resolve()
    if not input_file.exists():
        print(f"Hata: Girdi dosyası bulunamadı: {input_file}", file=sys.stderr)
        sys.exit(1)

    output_file = Path(args.output).resolve()
    edit_dir = output_file.parent
    edit_dir.mkdir(parents=True, exist_ok=True)
    temp_dir = edit_dir / "temp_pipeline"
    temp_dir.mkdir(parents=True, exist_ok=True)

    print(f"🚀 AI Video Kurgu Fabrikası Başlatıldı: {input_file.name} -> {output_file.name}")

    # 1. ADIM: Ses dökümü al
    transcribe_script = PIPELINE_DIR / "core" / "transcribe.py"
    run_step("1. Kelime Düzeyinde Ses Dökümü", [
        sys.executable, str(transcribe_script), str(input_file), "--output-dir", str(edit_dir)
    ])

    # 2. ADIM: Dökümü analiz edilebilir hale getir
    pack_script = PIPELINE_DIR / "core" / "pack_transcripts.py"
    run_step("2. Cümle ve Sessizlik Analizi (takes_packed.md)", [
        sys.executable, str(pack_script), "--edit-dir", str(edit_dir)
    ])

    # 3. ADIM: Renk derecelendirme uygula
    graded_video = temp_dir / "graded_source.mp4"
    grade_script = PIPELINE_DIR / "core" / "grade.py"
    run_step(f"3. Sinematik Renk Derecelendirme ({args.style})", [
        sys.executable, str(grade_script), str(input_file), "-o", str(graded_video), "--preset", args.style
    ])

    # 4. ADIM: Hareketli kanca grafiğini hazırla
    hook_overlay = temp_dir / "overlay_hook.mp4"
    render_motion_script = PIPELINE_DIR / "motion" / "render_motion.sh"
    hook_template = PIPELINE_DIR / "motion" / "templates" / "hook_overlay_9x16.html"
    
    # HTML şablonuna özel başlık enjekte et
    temp_html = temp_dir / "custom_hook.html"
    html_content = hook_template.read_text(encoding="utf-8")
    html_content = html_content.replace("Bu Yapay Zeka Aracı <span class=\"highlight\">Tüm Sektörü</span> Değiştirecek!", args.hook_title)
    temp_html.write_text(html_content, encoding="utf-8")

    run_step("4. Kinetik Kanca Grafiği Renderı (HyperFrames/Motion)", [
        "bash", str(render_motion_script), str(temp_html), str(hook_overlay), "3.5"
    ])

    # 5. ADIM: EDL Oluştur ve Nihai Renderı Al
    # Video süresini al
    dur_cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(graded_video)]
    res = subprocess.run(dur_cmd, capture_output=True, text=True, check=True)
    video_dur = float(res.stdout.strip())

    edl_file = edit_dir / "edl.json"
    edl_data = {
        "version": "1.0",
        "created_at": datetime.now().isoformat(),
        "segments": [
            {
                "source": str(graded_video),
                "start": 0.0,
                "end": video_dur,
                "type": "main_cut"
            }
        ],
        "overlays": [
            {
                "path": str(hook_overlay),
                "start": 0.2,
                "duration": 3.5,
                "type": "kinetic_hook"
            }
        ]
    }
    with open(edl_file, "w", encoding="utf-8") as f:
        json.dump(edl_data, f, indent=2, ensure_ascii=False)

    render_script = PIPELINE_DIR / "core" / "render.py"
    render_cmd = [sys.executable, str(render_script), str(edl_file), "-o", str(output_file)]
    if args.preview:
        render_cmd.append("--preview")
    run_step("5. Nihai Montaj ve Overlay Birleştirme", render_cmd)

    # 6. ADIM: Kendi Çıktısını Denetleme (Self-Evaluation Gate)
    verify_png = edit_dir / "verify" / "timeline_check.png"
    timeline_script = PIPELINE_DIR / "core" / "timeline_view.py"
    run_step("6. Çıktı Denetimi ve Dalga Formu Doğrulama (Self-Eval)", [
        sys.executable, str(timeline_script), str(output_file), "0.0", f"{min(video_dur, 6.0):.2f}", "-o", str(verify_png)
    ])

    # 7. ADIM: Oturum Hafızasını Kaydet
    project_md = edit_dir / "project.md"
    memory_entry = f"""
### Kurgu Oturumu: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Girdi:** `{input_file.name}` (Süre: {video_dur:.2f}s)
- **Renk Profili:** `{args.style}`
- **Kanca Başlığı:** "{args.hook_title}"
- **Çıktı:** [`{output_file.name}`](file://{output_file})
- **Denetim Görseli:** [`timeline_check.png`](file://{verify_png})
- **Durum:** ✅ Başarıyla renderlandı ve doğrulandı.

---
"""
    with open(project_md, "a", encoding="utf-8") as f:
        f.write(memory_entry)

    print(f"\n🎉 [TEBRİKLER] Kurgu pipeline'ı başarıyla tamamlandı!")
    print(f"👉 Nihai Video: {output_file}")
    print(f"👉 Doğrulama Paneli: {verify_png}")
    print(f"👉 Oturum Hafızası: {project_md}")

if __name__ == "__main__":
    main()
