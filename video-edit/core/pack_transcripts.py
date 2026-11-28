#!/usr/bin/env python3
"""
core/pack_transcripts.py
Ham Scribe JSON dökümünü okur ve yapay zeka ajanının analiz edebileceği
cümle/ifade bloklarını içeren takes_packed.md dosyasını üretir.
Sessizlikleri (≥0.4s) ve dolgu kelimelerini (filler words) işaretler.
"""

import sys
import json
import argparse
from pathlib import Path

FILLER_WORDS = {"umm", "uh", "um", "ah", "er", "ııı", "şey", "yani", "hani", "like"}

def pack_words_into_phrases(words, silence_threshold=0.4):
    """Kelimeleri sessizlik aralıklarına göre cümle bloklarına böler."""
    phrases = []
    current_phrase = []
    
    for i, w in enumerate(words):
        current_phrase.append(w)
        
        # Son kelime veya sonraki kelimeyle arasında eşik üstü sessizlik varsa böl
        if i < len(words) - 1:
            gap = words[i+1]["start"] - w["end"]
            if gap >= silence_threshold:
                phrases.append(current_phrase)
                current_phrase = []
        else:
            phrases.append(current_phrase)

    return phrases

def format_packed_markdown(source_name, phrases):
    """Markdown formatında temiz bir özet ve zaman tablosu oluşturur."""
    lines = [
        f"## Kaynak: `{source_name}`\n",
        "| ID | Başlangıç | Bitiş | Süre | İfade / Metin | Notlar / Dolgular |",
        "|:--:|:---------:|:-----:|:----:|:--------------|:------------------|"
    ]

    for idx, p in enumerate(phrases, 1):
        start = p[0]["start"]
        end = p[-1]["end"]
        dur = round(end - start, 2)
        text = " ".join(w["text"] for w in p)
        
        # Dolgu kelimeleri tespit et
        fillers = [w["text"] for w in p if w["text"].lower().strip(".,!?") in FILLER_WORDS]
        filler_note = f"Dolgu ({', '.join(fillers)})" if fillers else "Temiz"

        lines.append(f"| {idx} | {start:.2f}s | {end:.2f}s | {dur:.2f}s | {text} | {filler_note} |")

    lines.append("\n---\n")
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description="Pack word transcripts into phrase-level markdown")
    parser.add_argument("--edit-dir", type=str, default="workspace/edit", help="Çalışma edit klasörü")
    parser.add_argument("--silence", type=float, default=0.4, help="Cümle bölme sessizlik eşiği (sn)")
    args = parser.parse_args()

    edit_dir = Path(args.edit_dir).resolve()
    transcripts_dir = edit_dir / "transcripts"
    if not transcripts_dir.exists():
        print(f"Hata: {transcripts_dir} bulunamadı. Önce transcribe.py çalıştırın.", file=sys.stderr)
        sys.exit(1)

    json_files = list(transcripts_dir.glob("*.json"))
    if not json_files:
        print(f"Hata: {transcripts_dir} altında hiç .json döküm bulunamadı.", file=sys.stderr)
        sys.exit(1)

    output_file = edit_dir / "takes_packed.md"
    content = ["# Video Konuşma Dökümü ve Sahne Blokları (`takes_packed.md`)\n",
               "> Bu dosya yapay zeka ajanının kurgu ve kesim kararları (EDL) vermesi için üretilmiştir.\n"]

    for jf in sorted(json_files):
        with open(jf, "r", encoding="utf-8") as f:
            data = json.load(f)
            words = data.get("words", [])
            if not words:
                continue
            phrases = pack_words_into_phrases(words, silence_threshold=args.silence)
            content.append(format_packed_markdown(jf.stem, phrases))

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(content))

    print(f"[BAŞARILI] takes_packed.md oluşturuldu: {output_file}")

if __name__ == "__main__":
    main()
