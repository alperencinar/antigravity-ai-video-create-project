# Format 3: `faceless_motion` — %100 Tactile Paper-Cut Collage

- **Takma Adlar:** `motion`, `faceless`, `paper_cut`, `motion_graphics`
- **Motor:** `hyperframes` (`HTML/CSS/GSAP`) + `Gemini 3.8 Flash TTS` (Hazır AI Studio Sesi veya Ses Klonu)
- **Oran & Ses:** `%0` Kamera Videosu (`aroll_clips_required: false`) / `%100` Kolaj · Hazır Google AI Studio sesi, klon ses (`voice_...`) veya gerçek dış ses
- **Referans Örnek:** `projects/ALPEREN/video-32-kesfetin-3-kilidi-motion`

## Ne Zaman Seçilir?
- Kamera/avatar videosu çekmeden (`0` Google Flow video kredisi), tamamen dış ses + taktil buruşuk kağıt kolaj dünyasıyla dinamik bir mekanizma anlatımı istendiğinde.

---

## 🎙️ Google AI Studio / Gemini 3.8 Flash TTS Seslendirme Akışı (`video-edit/tools/voiceover.py`)

Ekip üyelerinin seslendirme için **ses klonlaması şart değildir** — yalnızca `.env` içine `GEMINI_API_KEY` koyarak 3 yoldan biriyle anında üretime geçilebilir:

### Seçenek A (En Hızlı — Klonlama Gerekmez): Hazır Google AI Studio Stüdyo Sesi Seçme
Ajan, videonun tonuna göre kullanıcıyla konuşarak aşağıdaki hazır seslerden birini önerir (veya 2–3 aday sesle kısa deneme klibi üretip dinleterek seçtirir):

| Ses ID (`--voice-id`) | Cinsiyet | Ton & Kişilik | İdeal Kullanım |
| :--- | :---: | :--- | :--- |
| **`puck`** *(varsayılan)* | Erkek | Enerjik, sıcak, Podcaster | Hızlı Reels/Shorts kancaları, teknoloji/pazarlama anlatımı |
| **`fenrir`** | Erkek | Yüksek enerjili, tutkulu | Agresif kanca, dinamik motion & büyüme videoları |
| **`charon`** | Erkek | Bilgilendirici, dengeli | Teknik mekanizma, algoritma ve derin analiz anlatımları |
| **`sadachbia`** | Erkek | Canlı, sohbet havasında | Günlük özetler, hızlı trend/haber paylaşımları |
| **`algieba`** | Erkek | Pürüzsüz, güven veren | Kurumsal / B2B SaaS / finans anlatımları |
| **`algenib`** | Erkek | Tok, çarpıcı, dramatik | Sert gerçekler, uyarı kancaları, hikaye anlatımı |
| **`laomedeia`** | Kadın | Enerjik, pozitif, pazarlama | Yüksek tempolu sosyal medya reklam & Reels |
| **`kore`** | Kadın | Net, otoriter, doğrudan | Uzmanlık, haber, net bilgi aktarımı |
| **`autonoe`** / **`zephyr`** | Kadın | Parlak, heyecanlı | Mobil uygulama / SaaS ürün ve özellik tanıtımı |
| **`tr-tr-tutor-1`** | Kadın | Yerel `tr-TR` sıcak & enerjik | Doğrudan yerel Türkçe öğretici/rehber anlatım |
| **`tr-tr-storyteller-1`** | Erkek | Yerel `tr-TR` derin & kadifemsi | Hikaye odaklı, sakin İstanbul Türkçesi anlatım |

```bash
# 1. Önerilen hazır sesleri gör (API key olmadan da çalışır) veya canlı AI Studio kataloğunu tara
python3 video-edit/tools/voiceover.py --list-voices --voice-type curated
python3 video-edit/tools/voiceover.py --list-voices --voice-type prebuilt --lang tr-TR
python3 video-edit/tools/voiceover.py --list-voices --voice-type prebuilt --core-only

# 2. Seçilen hazır ses + stil direktifiyle stüdyo WAV üret (GEMINI_VOICE_ID gerekmez!)
python3 video-edit/tools/voiceover.py projects/<proje>/script_tts.txt \
  -o projects/<proje>/voice_gemini_raw.wav \
  --provider gemini --voice-id puck \
  --style "Energetic, confident Turkish creator speaking in a crisp broadcast studio, lively 155-160 WPM Reels pace, rising open intonation on final phrase for seamless loop." \
  --skip-pacing-adjust
```

### Seçenek B (Opsiyonel): Kendi Sesini Klonlama (`Voice Replication`)
Kendi ses tonuyla anlatmak isteyen ekip üyesi iki yoldan birini kullanabilir:
1. **Google AI Studio Web Arayüzü:** `https://aistudio.google.com/docs/voice-replication` (*Generate Speech → Voice Replication*) ekranında sesini klonlayıp oluşan `voice_...` kimliğini `.env` içine `GEMINI_VOICE_ID=voice_...` olarak yazar.
2. **Doğrudan CLI ile Klonlama:** 10–30 sn temiz referans ses (`source.wav`) + resmi onay kaydı (`consent.wav`) ile:
   - **Resmi `tr-TR` onay cümlesi:** *"Bu sesin sahibi benim ve Google'ın bu sesi kullanarak sentetik bir ses modeli oluşturmasına izin veriyorum."*
   ```bash
   python3 video-edit/tools/voiceover.py --create-voice \
     --source-audio source.wav --consent-audio consent.wav --display-name "Adim Ses"
   ```
- **⚠️ Kritik Proje Kilidi (`404 NOT_FOUND` Kalkanı):** Klonlanan `voice_...` kimlikleri **yalnızca oluşturuldukları Google Cloud / AI Studio projesine** bağlıdır; farklı projenin `GEMINI_API_KEY`'i ile `404` döner. Eşleşmeyi doğrulamak için:
  ```bash
  python3 video-edit/tools/voiceover.py --list-voices --voice-type replicated
  ```

### Seçenek C: Gerçek Dış Ses Kaydı
Ekip üyesi kendi mikrofonuyla kaydettiği `.wav`/`.mp3` sesini proje klasörüne bırakabilir; aynı Auto-VAD + Whisper + `-14.0 LUFS` miks hattından geçer.

---

## Değişmez Kurgu & HyperFrames Kuralları
1. **A-Roll Gerektirmez & Ses Master Hattı:** `orchestrate.py generate` Flow video kuyruğu açmaz; üretilen veya sağlanan dış ses Auto-VAD + Whisper kelime zaman damgası + SFX/BGM miksi + EBU R128 (`-14.0 LUFS`, `TP <= -1.5 dBFS`) hattından geçirilip tam `N × (1/30s)` kare katı süresinde `composition/assets/master_audio.wav` olarak bağlanır.
2. **3-Kutu SaaS Şablonu Yasağı (6 Farklı Sahne Silüeti):**
   - Ardışık sahneler aynı ortalanmış dikdörtgen kutuyu tekrarlayamaz: Dergi kapağı + prop → Bantlı yapışkan notlar → 3D Prop + kauçuk damga → Eğimli iPhone + Polaroid şeridi → Polarite değişimli koyu buruşuk masa (`bg_paper_dark_emerald_crumpled.jpg`) + gazete kupürü + Bézier uçuş (`SVG <mask>`) → Yüzen macOS terminal + yeşil onay damgası + yaratıcı PNG cutout sticker (`assets/stickers/`).
3. **Motor Kalkanları (`Öğrenme #28–#34`):**
   - Buruşuk kağıt zemini **ASLA `scaleX(-1)` ile aynalanmaz** (`6fps ±4px`, loop uçlarında `(0, 0)` kilidi).
   - Ön plan sticker titreşimi `style.transform` yerine bağımsız CSS **`element.style.rotate`** kullanır.
   - Kesikli uçuş izleri `<mask maskUnits="userSpaceOnUse">` ile açılır; obje kuyruğa + teğete kilitlenir (`path.getPointAtLength`).
   - Prop PNG'lerde kapalı iç delikler (kilit halkası, anahtar başı) mutlaka alfa olarak temizlenir.
   - Tam-kanvas katmanlarda `mix-blend-mode` yok; `TOTAL_DUR` tam `N × (1/30s)` kare katı (son kare `visibility: hidden` koruması); boş disk `< 10 GB` ise `--low-memory-mode` + `MasterPostProcessor.finalize(..., crf=19, preset="medium")`.
