#!/usr/bin/env python3
"""
tools/voiceover.py
ElevenLabs API kullanarak senaryo metninden profesyonel seslendirme üretir.
WPM (Dakika Başına Kelime) hız denetimi (Pacing QC) ve otomatik pitch korumalı tempo ayarı yapar.
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def generate_voiceover_elevenlabs(text: str, output_audio: Path, voice_id: str = "21m00Tcm4TlvDq8ikWAM", api_key: str = None):
    """ElevenLabs TTS API'sine istek atar."""
    import requests

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json"
    }
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.8
        }
    }

    resp = requests.post(url, json=payload, headers=headers)
    if resp.status_code != 200:
        raise RuntimeError(f"ElevenLabs TTS Hatası: {resp.status_code} - {resp.text}")

    with open(output_audio, "wb") as f:
        f.write(resp.content)

def generate_mock_voiceover(text: str, output_audio: Path):
    """API anahtarı olmadığında macOS yerel 'say' komutu veya FFmpeg sinüs sesi ile test üretir."""
    # macOS 'say' komutunu dene
    try:
        temp_aiff = output_audio.with_suffix(".aiff")
        subprocess.run(["say", "-o", str(temp_aiff), text], check=True)
        # MP3'e çevir
        subprocess.run(["ffmpeg", "-y", "-i", str(temp_aiff), "-loglevel", "error", str(output_audio)], check=True)
        temp_aiff.unlink()
        print(f"[MOCK] macOS TTS ile ses üretildi: {output_audio}")
        return
    except Exception:
        pass

    # FFmpeg ile 4 saniyelik sentetik ses tonu üret
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "sine=frequency=440:duration=4",
        "-c:a", "libmp3lame", "-loglevel", "error",
        str(output_audio)
    ]
    subprocess.run(cmd, check=True)
    print(f"[MOCK] Sentetik test sesi üretildi: {output_audio}")

def check_pacing_and_adjust(audio_path: Path, word_count: int, target_wpm: int = 150):
    """Ses süresini ölçer, WPM hesaplar ve gerekirse atempo filtresi uygular."""
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    duration = float(res.stdout.strip())
    
    minutes = duration / 60.0
    wpm = round(word_count / minutes) if minutes > 0 else 0
    print(f"[*] Ses Süresi: {duration:.2f}s | Kelime Sayısı: {word_count} | Hız: {wpm} WPM")

    if wpm > 175:
        print(f"[UYARI] Konuşma çok hızlı ({wpm} WPM > 175). Hız 0.9x seviyesine yavaşlatılıyor...")
        temp_adjusted = audio_path.with_name("adjusted_" + audio_path.name)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(audio_path),
            "-filter:a", "atempo=0.9",
            "-loglevel", "error",
            str(temp_adjusted)
        ], check=True)
        temp_adjusted.replace(audio_path)
    elif wpm < 110 and duration > 3.0:
        print(f"[UYARI] Konuşma çok yavaş ({wpm} WPM < 110). Hız 1.1x seviyesine çekiliyor...")
        temp_adjusted = audio_path.with_name("adjusted_" + audio_path.name)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(audio_path),
            "-filter:a", "atempo=1.1",
            "-loglevel", "error",
            str(temp_adjusted)
        ], check=True)
        temp_adjusted.replace(audio_path)

def main():
    parser = argparse.ArgumentParser(description="Generate TTS Voiceover with Pacing QC")
    parser.add_argument("script", type=str, help="Seslendirilecek metin veya .txt/.md dosya yolu")
    parser.add_argument("-o", "--output", type=str, default="workspace/edit/voiceover.mp3", help="Çıktı ses dosyası")
    parser.add_argument("--voice-id", type=str, default="21m00Tcm4TlvDq8ikWAM", help="ElevenLabs Voice ID")
    args = parser.parse_args()

    out_p = Path(args.output).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    text = args.script
    script_path = Path(args.script)
    if script_path.exists() and script_path.is_file():
        text = script_path.read_text(encoding="utf-8")

    text = text.strip()
    words = text.split()
    word_count = len(words)

    api_key = os.getenv("ELEVENLABS_API_KEY")
    if api_key:
        print("[*] ElevenLabs üzerinden seslendirme üretiliyor...")
        generate_voiceover_elevenlabs(text, out_p, voice_id=args.voice_id, api_key=api_key)
    else:
        print("[UYARI] ELEVENLABS_API_KEY bulunamadı. Mock seslendirme üretiliyor...")
        generate_mock_voiceover(text, out_p)

    check_pacing_and_adjust(out_p, word_count)
    print(f"[BAŞARILI] Seslendirme hazır: {out_p}")

if __name__ == "__main__":
    main()
