#!/usr/bin/env python3
"""
core/transcribe.py
ElevenLabs Scribe ASR kullanarak video sesinden kelime düzeyinde zaman damgalı JSON üretir.
Önbellekleme (caching) desteği vardır.
"""

import os
import sys
import json
import argparse
import subprocess
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def extract_audio(video_path: Path, temp_audio_path: Path):
    """Videodan 16kHz mono WAV çıkarır."""
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vn", "-ar", "16000", "-ac", "1",
        "-loglevel", "error",
        str(temp_audio_path)
    ]
    subprocess.run(cmd, check=True)

def transcribe_with_elevenlabs(audio_path: Path, api_key: str):
    """ElevenLabs Scribe API'sine ses dosyasını gönderir."""
    import requests

    url = "https://api.elevenlabs.io/v1/speech-to-text"
    headers = {"xi-api-key": api_key}
    
    with open(audio_path, "rb") as f:
        files = {"file": (audio_path.name, f, "audio/wav")}
        data = {
            "model_id": "scribe_v1",
            "tag_audio_events": "true",
            "timestamps_granularity": "word"
        }
        resp = requests.post(url, headers=headers, files=files, data=data)
        
    if resp.status_code != 200:
        raise RuntimeError(f"ElevenLabs Scribe Hatası: {resp.status_code} - {resp.text}")
        
    return resp.json()

def generate_mock_transcript(video_path: Path):
    """API Key bulunmadığında test amaçlı sentetik döküm oluşturur."""
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "default=noprint_wrappers=1:nokey=1",
        str(video_path)
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        dur = float(res.stdout.strip())
    except Exception:
        dur = 5.0

    return {
        "text": "Bu harika bir yapay zeka video düzenleme testidir.",
        "words": [
            {"text": "Bu", "start": 0.2, "end": 0.5, "type": "word"},
            {"text": "harika", "start": 0.6, "end": 1.1, "type": "word"},
            {"text": "bir", "start": 1.15, "end": 1.35, "type": "word"},
            {"text": "yapay", "start": 1.4, "end": 1.8, "type": "word"},
            {"text": "zeka", "start": 1.85, "end": 2.2, "type": "word"},
            {"text": "video", "start": 2.3, "end": 2.8, "type": "word"},
            {"text": "düzenleme", "start": 2.85, "end": 3.4, "type": "word"},
            {"text": "testidir.", "start": 3.45, "end": 4.1, "type": "word"}
        ],
        "duration": dur
    }

def main():
    parser = argparse.ArgumentParser(description="Transcribe video with word-level timestamps")
    parser.add_argument("video", type=str, help="Girdi video dosyası")
    parser.add_argument("--output-dir", type=str, default="workspace/edit", help="Çıktı klasörü")
    parser.add_argument("--force", action="store_true", help="Önbelleği yok say ve tekrar döküm al")
    args = parser.parse_args()

    video_path = Path(args.video).resolve()
    if not video_path.exists():
        print(f"Hata: Video bulunamadı: {video_path}", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.output_dir).resolve()
    transcripts_dir = out_dir / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    cache_file = transcripts_dir / f"{video_path.stem}.json"

    if cache_file.exists() and not args.force:
        print(f"[CACHE] Döküm önbellekten okundu: {cache_file}")
        with open(cache_file, "r", encoding="utf-8") as f:
            print(json.dumps(json.load(f), indent=2, ensure_ascii=False))
        return

    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        print("[UYARI] ELEVENLABS_API_KEY bulunamadı. Yerel/sentetik test dökümü kullanılıyor...", file=sys.stderr)
        data = generate_mock_transcript(video_path)
    else:
        temp_audio = out_dir / f"temp_{video_path.stem}.wav"
        try:
            print(f"[*] Ses çıkarılıyor: {video_path.name}")
            extract_audio(video_path, temp_audio)
            print(f"[*] ElevenLabs Scribe'a gönderiliyor...")
            data = transcribe_with_elevenlabs(temp_audio, api_key)
        finally:
            if temp_audio.exists():
                temp_audio.unlink()

    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"[BAŞARILI] Döküm kaydedildi: {cache_file}")

if __name__ == "__main__":
    main()
