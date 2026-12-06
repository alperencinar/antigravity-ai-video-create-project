# 🎬 Antigravity Autonomous AI Video Creation Pipeline

> **Kamera açmadan, tek kuruş Veo API ücreti ödemeden — yalnızca Gemini Pro (Google AI Pro) + Antigravity + Google Flow (`Omni 1.2 Flash`) ile uçtan uca otonom viral Instagram Reels / TikTok / YouTube Shorts üretim sistemi.**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](video-edit/pyproject.toml)
[![Zero Veo API Cost](https://img.shields.io/badge/API%20Cost-%240%20(Gemini%20Pro%20Only)-10B981.svg)](QUICKSTART_FLOW.md)

Instagram'dan **"FLOW"** yazarak geldiysen 👉 doğrudan **[5 Adımlık Hızlı Başlangıç Rehberi (QUICKSTART_FLOW.md)](QUICKSTART_FLOW.md)** dosyasına geç veya kurulum sonrası Antigravity'de **`/video-create-goal`** yaz!

---

## ⚙️ Cihazda Kurulu Olması Gereken Teknolojiler (Prerequisites)

Bu sistemin cihazında sorunsuz çalışması için gereken **zorunlu** ve **opsiyonel** teknolojiler:

| Teknoloji | Durum | Ne İşe Yarar? | Kurulum |
| :--- | :---: | :--- | :--- |
| **Google Antigravity** | **Zorunlu** | Skill motoru + yerleşik Tarayıcı Ajanı (Google Flow otomasyonu için) | Google Antigravity masaüstü uygulaması |
| **Python `3.10+`** *(3.11/3.12 önerilir)* | **Zorunlu** | Orkestratör (`orchestrate.py`), OpenAI Whisper ASR, OpenCV, Pillow, `verify-part` | [python.org](https://www.python.org/) veya `brew install python@3.12` |
| **FFmpeg & FFprobe** | **Zorunlu** | Video birleştirme, EBU R128 (`-14 LUFS`), Foley ses miksajı, De-AI bitstream temizliği ve zaman çizelgesi | macOS: `brew install ffmpeg` · Linux: `sudo apt install ffmpeg` |
| **Playwright Chromium** | **Önerilen** *(otomatik kurulur)* | HTML/CSS marka kartları, kinetik overlay'ler ve SaaS ekran kaydı *(kurulmazsa altyazılar otomatik Pillow yedeğiyle çalışır)* | `./scripts/setup.sh` otomatik kurar (`python -m playwright install chromium`) |
| **Git** | **Zorunlu** | Repoyu cihazına indirmek ve güncellemeleri almak | macOS: `xcode-select --install` · Linux: `sudo apt install git` |
| **Google AI Pro / Ultra Hesabı** | **Google Flow için Zorunlu** | Veo API faturası olmadan [flow.google.com](https://flow.google.com) üzerinde `Omni 1.2 Flash` kredilerini kullanmak | Mevcut Gemini Pro aboneliğin yeterlidir (**\$0 ek API maliyeti**) |
| **`yt-dlp`** | *Opsiyonel* | Referans viral video linklerini (`--url`) doğrudan indirip analiz etmek | `brew install yt-dlp` veya `pip install yt-dlp` |
| **Node.js `18+`** | *Opsiyonel* | Yalnızca HTML/GSAP motion grafik motoru (`HyperFrames`) kullanılacaksa | `brew install node` |
| **Higgsfield MCP / CLI** | *Opsiyonel* | Google Flow yerine Higgsfield (Kling / Seedance / Speak) ile video üretecekler için | `npm i -g @higgsfield/cli` veya Higgsfield MCP kurulumu |

> [!IMPORTANT]
> ### 🔐 Google Flow ile Üretimde İlk Giriş (Gemini Pro Oturum Akışı)
> Videoları **Higgsfield MCP / CLI** yerine **Google Flow** ile üretecekseniz:
> 1. Antigravity'nin yerleşik tarayıcı ajanı (**Browser Agent**) ilk kez `https://flow.google.com` adresini açtığında tarayıcı oturumu kapalı olacağı için **otomatik olarak durur** ve sizden giriş yapmanızı ister.
> 2. Açılan Antigravity tarayıcı panelinde **kendi Gemini Pro (Google AI Pro / Ultra) hesabınızla manuel olarak giriş yapın** (varsa reCAPTCHA doğrulamasını tamamlayın).
> 3. Giriş bittikten sonra Antigravity sohbetine **`"giriş yaptım, devam et"`** yazmanız yeterlidir.
> - *Güvenlik Kuralı:* Ajan asla şifrenizi istemez, otomatik giriş veya CAPTCHA atlatma yapmaz; oturum açıldıktan sonra **aynı açık sekmeden** tüm sahne üretimini ve indirmeyi otonom şekilde sürdürür.

---

## ⚡ 3 Dakikada Kurulum & Kişiselleştirme (`/video-create-goal`)

### 1. Repoyu İndir ve Tek Komutla Kur
```bash
git clone https://github.com/alperencinar/antigravity-ai-video-create-project.git
cd antigravity-ai-video-create-project
chmod +x scripts/setup.sh
./scripts/setup.sh
```

`setup.sh` betiği otomatik olarak:
1. `python3`, `ffmpeg` ve `ffprobe` kurulumlarını doğrular,
2. `video-edit/.venv` sanal ortamını kurup tüm Python paketlerini (`openai-whisper`, `opencv-python`, `pillow`, `librosa`, `matplotlib`, `playwright`, `edge-tts`, `pytest` vb.) ve **Playwright Chromium** tarayıcısını yükler,
3. `skills/` altındaki **7 otonom skilli** Antigravity'ye (`~/.gemini/config/skills/`) sembolik bağ (symlink) ile ekler *(isteğe bağlı `--claude` bayrağıyla `~/.claude/skills/` altına da bağlar)*,
4. Otomatik `pytest` testiyle sistemin eksiksiz çalıştığını doğrular.

### 2. Antigravity'de `/video-create-goal` ile Sistemi Kendine Göre Ayarla!
Bu klasörü **Google Antigravity**'de aç ve sohbete sadece şunu yaz:

```text
/video-create-goal
```

`/video-create-goal` skili tıpkı bir **Ürün Analisti + Yaratıcı Direktör** gibi teknik terimlere boğmadan sana kısa sorular sorar *(ne tür içerik üretiyorsun, Google Flow mu Higgsfield mı kullanacaksın, yüzün/sesin mi olacak yoksa yüzsüz mü, altyazı/HUD tarzın nasıl olsun, CTA hedefin ne?)* ve **üretime başlamadan önce**:
- Tüm skilleri (`video-create-orchestrator`, `ai-video-prompt-generator`, `video-edit`) senin amacına göre yeniden kalibre eder,
- `workspace_profile.json` ve kurgu motoru şablonunu (`projects/<markan>/video_config.json`) otomatik düzenler,
- Ardından ilk videon için otonom üretim hattını başlatır!

---

## 🧠 Sistem Nasıl Çalışır? (Uçtan Uca Otonom Mimari)

```mermaid
flowchart TD
    G["0. Hedef Keşfi & Kalibrasyon (/video-create-goal)<br/>Sıfır teknik jargonlu mülakat → workspace_profile.json<br/>Skilleri & kurgu motorunu kullanıcının amacına uyarlar"] --> A["1. Referans Analiz (/video-analyze)<br/>Yerel video veya URL (--url / yt-dlp)<br/>→ blueprint.json (tempo, WPM, kanca DNA)"]
    A --> B["2. Çok Parçalı Planlama (/ai-video-prompt-generator)<br/>8-10s parçalar, 150-155 WPM, retorik pivot + sonsuz döngü<br/>→ prompts.md + prompts.json + video_config.json"]
    B --> C["3. AI Sahne Üretimi (Google Flow / Higgsfield)<br/>Antigravity Browser Agent (ilk seferde Gemini Pro girişi)<br/>@SahneRef (görsel kilit) + @Me (yalnızca ses klonu)"]
    C --> D{"4. Sert Parça Süreklilik Kapısı<br/>(orchestrate.py verify-part)<br/>Oda/Eşya/Karakter >= 72 & HSV >= 0.50"}
    D -->|"Halüsinasyon / Aynalama!"| C
    D -->|"Geçti (Part N Kilitli)"| E["5. Otonom Kurgu (Universal Viral Engine v6.4)<br/>10ms Fiziksel VAD • Kutusuz 4px Konturlu Altyazı<br/>-50ms Studio Foley • EBU R128 (-14 LUFS)"]
    E --> F{"6. Virallik & Yayın Kapısı<br/>(/video-virality-predictor)<br/>Skor >= 90/100 + Safe-Zone 0 Risk"}
    F -->|"Skor < 90"| E
    F -->|"Skor >= 90"| DONE["🚀 Yayına Hazır 9:16 Master Reels"]
```

---

## 🧩 Dahil Edilen 7 Otonom Skill

| Skill | Klasör | Görevi |
| :--- | :--- | :--- |
| **`video-create-goal`** *(Yeni!)* | `skills/video-create-goal/` | **Başlangıç Noktası:** Kullanıcıya iş/yaratıcı sorular sorarak hedefini anlar; üretime başlamadan önce tüm skilleri ve `video-edit` kurgu motorunu kullanıcının amacına göre özelleştirir (`configure_workspace.py`). |
| **`video-create-orchestrator`** | `skills/video-create-orchestrator/` | Ana otonom yönetici (`orchestrate.py` v4.0): eksik girdi tespiti (`next`), Google Flow tarayıcı iş paketi, `verify-part` halüsinasyon kapısı, tek komut `run` ve self-learning günlüğü. |
| **`video-analyze`** | `skills/video-analyze/` | Referans viral Reels/Shorts/TikTok videosunu (dosya veya URL) kesim ritmi, WPM, kanca ve görsel enerji açısından söküp `blueprint.json` çıkarır. |
| **`video-script-architect`** | `skills/video-script-architect/` | Yüksek izlenme tutma (retention), retorik pivot soruları ve sonsuz döngü köprüleriyle senaryo mimarisi kurar. |
| **`ai-video-prompt-generator`** | `skills/ai-video-prompt-generator/` | `Omni 1.2 Flash` (8s) ve Higgsfield için 18–24 kelimelik, `00:00` ölü-boşluksuz, `--scene-ref` çift-etiketli `prompts.md` + `prompts.json` üretir. |
| **`video-edit`** | `skills/video-edit/` | `UniversalViralEngine v6.4` kurgu standartları: 10ms fiziksel VAD, kutusuz (`4px` kontur + gölge) altyazı, Anti-Clutter HUD, `-50ms` Foley SFX, `-14 LUFS`. |
| **`video-virality-predictor`** | `skills/video-virality-predictor/` | Final videoyu Hook Velocity, Pacing, EBU R128, Infinite Loop SSIM ve Safe-Zone yönünden puanlar (`>= 90/100` kapısı). |

---

## 🛡️ Canlı Üretimden Öğrenilmiş 4 Altın Kalkan (`Self-Learning`)

Bu sistem gerçek viral Reels üretimlerinde yakalanan hatalarla sertleştirilmiştir ([self-learning-log.md](skills/video-create-orchestrator/references/self-learning-log.md)):

1. **Çift `@` Rol Ayrımı & Sıfır Oda-Kelimesi Kuralı:**
   - Google Flow'da **`generate_video_with_references`** ile `@<SahneFoto>` (görsel/oda/eşya/kıyafet kilidi) ve `@Me` (**`STRICTLY VOICE CLONE ONLY`**) ayrılır.
   - Referans fotoğrafta zaten olan duvar/raf/mikrofon/masa gibi nesnelerin **adı bile promptta geçmez** (metinde tekrarlamak AI'ın çift mikrofon, ekstra monitör veya farklı raflar uydurmasına yol açar!).
2. **Sert Parça Süreklilik Kapısı (`verify-part --camera-lock flexible`):**
   - Parça N geçmeden Parça N+1'e geçilmez.
   - **Kamera Açısı İstisnası:** Parçalar arasında kamera açısı/yakınlık değişebilir; **ancak arka plandaki oda detayları, eşyalar (aynalama/ekstra obje yok) ve karakter/kıyafet %100 aynı kalmak zorundadır** (`HSV >= 0.50`, `L/R LAB >= 0.72`, `Skor >= 72/100` + obje-obje göz QA).
3. **Kutusuz Süzülen Altyazı & Anti-Clutter HUD:**
   - Whisper altyazılarının arkasında dikdörtgen kutu kullanılmaz; bunun yerine `4px` kalın siyah kontur + `GaussianBlur(5)` yumuşak gölge ile temiz tipografi uygulanır *(Playwright Chromium kurulu değilse yerel Pillow yedeği otomatik çalışır)*.
   - Part 1 kancada yan kartlar ve alt terminal kapalıdır; son parçada Temiz Kadraj CTA sunulur.
4. **Fiziksel 10ms RMS VAD + `>= 90/100` Kapısı:**
   - Whisper `0.00s` raporlasa bile fiziksel ses dalgasındaki ilk `150–300ms` sessizlik kesilir (`Hook Velocity: 100/100`).

---

## 🛠️ Hızlı CLI Referansı (`orchestrate.py`)

```bash
# 0. Sistemi kendi amacına göre kalibre et (veya Antigravity'de /video-create-goal yaz)
python3 skills/video-create-goal/scripts/configure_workspace.py \
  --brand-name "Markam" --niche creator --value-prop "Yapay zeka ile otonom Reels" \
  --provider google_flow_browser --subtitle-style box_free --run-plan

# 1. Proje durumunu ve eksik girdileri denetle
python3 skills/video-create-orchestrator/scripts/orchestrate.py next \
  --dir projects/demo-reel --json

# 2. Referans viral videoyu analiz et (dosya veya URL)
python3 skills/video-create-orchestrator/scripts/orchestrate.py analyze \
  --input reference-videos/viral.mp4 --output blueprints/viral

# 3. Google Flow Tarayıcı Ajanı iş paketi oluştur (1 klip/tur, Omni 1.2 Flash)
python3 skills/video-create-orchestrator/scripts/orchestrate.py generate \
  --dir projects/demo-reel --provider google_flow_browser

# 4. İnen her parçayı sıradaki parçaya geçmeden önce referansla doğrula!
python3 skills/video-create-orchestrator/scripts/orchestrate.py verify-part \
  --clip projects/demo-reel/part1.mp4 \
  --ref projects/demo-reel/scene_reference.jpg

# 5. Tüm parçalar hazır olduğunda tek komutla doğrula + kurgula + >=90 denetle
python3 skills/video-create-orchestrator/scripts/orchestrate.py run \
  --dir projects/demo-reel
```

---

## 📂 Proje Dizin Yapısı

```text
antigravity-ai-video-create-project/
├── QUICKSTART_FLOW.md           # "FLOW" yazanlar için 5 adımlık başlangıç rehberi
├── scripts/setup.sh             # Tek komutluk kurulum + Chromium + 7 skill symlink
├── skills/                      # 7 otonom AI video üretim skilli (video-create-goal dahil)
├── video-edit/                  # Universal Viral Engine v6.4 (Python + FFmpeg + Whisper)
│   ├── core/                    # Kurgu, VAD, Foley, Optik FX, Timeline motorları
│   ├── static/sfx/              # Kendi lisanslı SFX .wav dosyaların (git'e girmez, bkz. Lisans)
│   └── tests/                   # 60+ otomatik birim & regresyon testi (pytest)
├── examples/sample-creator-reel/# Temiz örnek proje şablonu (video_config.json + script.txt)
├── docs/researches/             # Viral algoritma, Google Flow ve kurgu araştırma belgeleri
├── projects/                    # Kendi video projelerin (.gitignore korumalı)
├── blueprints/                  # Analiz edilen referans video DNA çıktıları
└── reference-videos/            # Referans videolar ve opsiyonel telifsiz arka plan müzikleri
```

---

## 🧪 Testleri Çalıştırma

```bash
PYTHONPATH="video-edit:video-edit/core" video-edit/.venv/bin/pytest video-edit/tests -v
```

---

## 📄 Lisans

MIT Lisansı altında tamamen açık kaynaklıdır — detaylar için [LICENSE](LICENSE) dosyasına bakabilirsiniz. Katkıda bulunmak için [CONTRIBUTING.md](CONTRIBUTING.md) rehberini inceleyin.

**Ses dosyaları:** Ham SFX ve müzik dosyaları bu repoda dağıtılmaz; stüdyo seslerinin lisansları onları yalnızca render edilmiş videolarda kullanmaya izin verir, ham dosyaların ayrıca dağıtılmasına izin vermez. `video-edit/static/sfx/` boşken motor bazı efektleri (whoosh, pop/click, glitch, chime) prosedürel olarak sentezler, diğerlerini atlar. Stüdyo sesi kullanmak istersen kendi lisanslı `.wav` dosyalarını şu adlarla bu klasöre koy: `whoosh_fast`, `whoosh_soft`, `whoosh_cinematic_short`, `tactile_pop`, `success_chime`, `sub_bass_50hz`, `glitch_zap`, `shutter_slr`, `cash_chime`, `coin_clink`, `paper_rustle`. `.gitignore` bu dosyaları repoya almaz.
