# AI Video Edit Studio (`video-edit`)

> **Autonomous AI-Powered Video Editing & Motion Graphics Pipeline**  
> `HyperFrames` + `Video-Use` + `Claude Code Video Toolkit` sentezi ile inşa edilmiş otonom kurgu ve post-prodüksiyon stüdyosu.

---

## 🌟 Temel Özellikler

* **🎙️ Kelime Düzeyinde Döküm ve Boşluk Budama:** ElevenLabs Scribe ASR ile milisaniyelik zamanlama, *"ııı"* ve sessizlik temizliği.
* **✂️ Pop-Free 30ms Audio Crossfade:** Kesim noktalarında sıfır klik ve ses patlaması.
* **🎨 Sinematik Renk Derecelendirme (Grade):** `punch`, `warm_cinematic`, `cold_tech` veya özel FFmpeg eğrileri.
* **✨ HTML/CSS ile Kinetik Grafikler (HyperFrames):** 1080x1920 dikey format için kanca başlıkları, cam efektli (glassmorphic) ürün kartları ve sayaçlar.
* **🌐 SaaS Otomatik Ekran Kaydı:** Playwright ile web sitelerinden dikey veya yatay stüdyo kalitesinde gezinti videosu çekimi.
* **🔍 Otomatik Çıktı Denetimi (Self-Eval):** Filmstrip ve ses dalga formu (`timeline_view.py`) ile insan gözü onayından önce yapay zeka denetimi.
* **🧠 Kalıcı Oturum Hafızası:** Her kararın `project.md` içine kaydedilerek kurgu tarzının korunması.

---

## 🚀 Hızlı Başlangıç

### 1. Bağımlılıkları Yükleyin

```bash
# Python ortamı (uv)
uv sync

# Playwright tarayıcıları
uv run playwright install chromium

# Node.js ortamı (HyperFrames)
npm install
```

### 2. Ortam Değişkenleri

```bash
cp .env.example .env
# .env dosyasını açıp ELEVENLABS_API_KEY anahtarınızı ekleyin
```

---

## 🎬 Kullanım Senaryoları

### 1. Uçtan Uca Otomatik Kurgu Pipeline'ı

Ham bir konuşma veya B-roll videosunu alın, renklendirin, kinetik kanca başlığı ekleyin ve montajlayın:

```bash
python pipeline.py \
  --input workspace/raw/sample.mp4 \
  --output workspace/edit/final.mp4 \
  --style punch \
  --hook-title "Bu Yapay Zeka Aracı İşinizi Değiştirecek!"
```

### 2. SaaS Ürününden Otomatik Video Çekimi (Playwright)

Bir web sitesinin dikey mobil arayüzünü stüdyo kalitesinde kaydedin:

```bash
python tools/screen_recorder.py https://github.com -o workspace/raw/github_demo.mp4 --aspect 9:16 --duration 8
```

### 3. Hız Kontrollü Seslendirme (Pacing QC)

```bash
python tools/voiceover.py "Yapay zeka ile video üretimi artık saniyeler sürüyor." -o workspace/edit/voiceover.mp3
```

### 4. Renk Derecelendirme (Color Grade)

```bash
python core/grade.py workspace/raw/sample.mp4 -o workspace/edit/graded.mp4 --preset warm_cinematic
```

---

## 📂 Dizin Mimarisi

```
video-edit/
├── core/
│   ├── transcribe.py          # Scribe kelime düzeyinde ses dökümü
│   ├── pack_transcripts.py    # takes_packed.md oluşturucu (sessizlik analizi)
│   ├── grade.py               # FFmpeg renk profilleri
│   ├── timeline_view.py       # Filmstrip + waveform self-eval aracı
│   └── render.py              # EDL, 30ms fade concat, overlay birleştirici
├── motion/
│   ├── templates/             # HTML/CSS/GSAP kanca & ürün kartı şablonları
│   └── render_motion.sh       # HyperFrames/Headless render wrapper'ı
├── tools/
│   ├── screen_recorder.py     # Playwright web ekran kayıt aracı
│   └── voiceover.py           # ElevenLabs TTS + WPM pacing QC
├── workspace/
│   ├── raw/                   # Ham çekimler klasörü (dokunulmaz)
│   └── edit/                  # Çıktılar (final.mp4, edl.json, verify/)
└── pipeline.py                # Tek komutla uçtan uca orkestratör
```
