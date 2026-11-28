# 03. Digital Samba Claude Code Video Toolkit Mimari ve Üretim Hattı Analizi (DeepSearch)

> **Kapsam:** `https://github.com/digitalsamba/claude-code-video-toolkit` reposunun mimari yapısı, uçtan uca AI video üretim fabrikası (`NARRATE ▸ SCORE ▸ GENERATE ▸ COMPOSE ▸ RENDER`), Remotion / MoviePy / Playwright / LTX-2 entegrasyonları, açık kaynak model maliyet optimizasyonları ve `marketing-video-create-manual/video-edit` klasörüne entegrasyon haritası.

---

## 1. Yönetici Özeti (Executive Summary)

**`claude-code-video-toolkit`**, Digital Samba'nın yapay zeka mobil geliştirme kolu tarafından geliştirilen ve **MIT lisansı** ile açık kaynak paylaşılan, **LLM kodlama ajanları için sıfırdan tasarlanmış uçtan uca (concept-to-render) bir yapay zeka video stüdyosudur.**

Projenin temel iddiası:
> **"Tell Claude Code what video you want — it writes the script, generates the voiceover, music, and visuals, and renders the MP4."**  
> *(Ajanına hangi videoyu istediğini söyle; senaryoyu yazsın, seslendirmeyi ve müziği üretsin, görselleri/videoları oluştursun ve nihai MP4'ü renderlasın.)*

Diğer araçlar çoğunlukla sadece kurguya (`video-use`) veya sadece HTML renderına (`hyperframes`) odaklanırken; bu toolkit **fikirden (prompt) yayına (YouTube upload) kadar tüm üretim adımlarını (ses, müzik, B-roll, ekran kaydı, şablon, kurgu)** açık kaynak modellerle kuruşlar seviyesindeki maliyetlerle ($0.01 seslendirme, $0.23 AI video klip) otomatikleştiren eksiksiz bir çalışma alanıdır (workspace).

---

## 2. 5 Aşamalı Üretim Hattı (The Production Loop)

Toolkit, videoyu 5 temel disiplinli fazda üretir:

```mermaid
flowchart LR
    A["1. NARRATE<br/>(Senaryo & TTS)"] --> B["2. SCORE<br/>(AI Arka Plan Müziği)"]
    B --> C["3. GENERATE<br/>(Görsel, B-Roll & Ekran)"]
    C --> D["4. COMPOSE<br/>(Remotion / MoviePy)"]
    D --> E["5. RENDER & PUBLISH<br/>(MP4 & YouTube)"]

    subgraph NarrateTools["Narrate Araçları"]
        T1["ElevenLabs / Qwen3-TTS / 60db"]
    end
    subgraph ScoreTools["Score Araçları"]
        T2["ACE-Step 1.5 / ElevenLabs Music"]
    end
    subgraph GenTools["Generate Araçları"]
        T3["Ideogram 4 (Tipografik Görsel)"]
        T4["LTX-2 (Açık Kaynak T2V/I2V Video)"]
        T5["Playwright (SaaS UI Otomatik Kayıt)"]
    end
    subgraph ComposeTools["Compose Araçları"]
        T6["Remotion (React Video)"]
        T7["MoviePy 2.x (Python Video)"]
        T8["FFmpeg"]
    end

    A -.-> NarrateTools
    B -.-> ScoreTools
    C -.-> GenTools
    D -.-> ComposeTools
```

### 1. NARRATE (Anlatı ve Seslendirme):
* Ajan hedef kitleye ve marka kimliğine (`/brand`) uygun senaryoyu yazar.
* `tools/voiceover.py` ile **ElevenLabs**, açık kaynak **Qwen3-TTS** veya **60db** üzerinden seslendirme üretilir. WPM (dakikadaki kelime hızı) kalite kontrolü yapılarak aşırı hızlı veya yavaş okumalar otomatik dengelenir.

### 2. SCORE (Özgün Müzik Üretimi):
* Telifli stok müzikler yerine `tools/music_gen.py` üzerinden açık kaynak **ACE-Step 1.5** modeli çalıştırılır.
* BPM (tempo), müzikal gam (key), tür (upbeat-tech, corporate-bg, dramatic) ve sahne ruh haline göre tam video süresinde özgün arka plan müziği üretilir.

### 3. GENERATE (Görsel, B-Roll ve Ürün Kayıtları):
* **Ideogram 4 (`tools/ideogram4.py`):** Kusursuz metin içeren başlık kartları, küçük resimler (thumbnails) ve infografikler üretir.
* **LTX-2 AI Video (`skills/ltx2/`):** Metinden veya görselden 5-10 saniyelik sinematik B-roll video klipleri türetir (~$0.23 maliyet).
* **Playwright Recording (`/record-demo`):** Bir web sitesinin veya SaaS ürününün arayüzünü tarayıcıda otomatik gezerek stüdyo kalitesinde gerçek ekran videosu kaydeder.

### 4. COMPOSE (Bileştirme ve Kurgu):
* **Remotion:** React bileşenleri, sahne geçişleri, marka renkleri ve dinamik sayaçlarla zengin video kompozisyonları oluşturulur.
* **MoviePy 2.x:** Python ile LTX-2 kliplerinin üzerine hızlıca metin bindirme ve hafif montaj yapma alternatifi sunar.

### 5. RENDER & PUBLISH (Dışa Aktarma ve Dağıtım):
* Remotion Studio veya FFmpeg ile MP4 çıktısı alınır.
* `/publish` komutu ile `project.json` içindeki başlık, açıklama ve etiketler otomatik doldurularak YouTube'a yüklenir.

---

## 3. Mimari Yapı ve Bileşen Kataloğu

Repo içinde ajan için yapılandırılmış 11 özel yetenek (skill) ve 14 eğik çizgi komutu (slash command) bulunmaktadır:

| Kategori | Bileşen Adı | İşlevi |
| :--- | :--- | :--- |
| **Beceriler (Skills)** | `remotion-official` & `remotion` | Remotion video şablonları, sahne mimarisi ve render kuralları. |
| | `elevenlabs` | TTS, ses klonlama ve foley ses efektleri. |
| | `acestep` | ACE-Step 1.5 ile yapay zeka müzik besteleme ve stem ayrıştırma. |
| | `ltx2` | Lightricks LTX-2 modeliyle açık kaynak AI video üretimi. |
| | `ideogram4` | Tipografik doğruluğu yüksek görsel ve başlık kartları üretimi. |
| | `playwright-recording` | SaaS ürün demolarını tarayıcıda kodla gezip video kaydetme. |
| | `moviepy` | Python tabanlı video katmanlama ve hızlı prototipleme. |
| | `runpod` / `modal` | Açık kaynak modelleri saatliği birkaç sente bulut GPU'da koşturma. |
| **Komutlar (Commands)** | `/setup` | GPU, bulut depolama (Cloudflare R2), ses anahtarlarını yapılandırır. |
| | `/video` | Yeni video projesi başlatır veya mevcut projeyi devam ettirir. |
| | `/scene-review` | Remotion Studio'da sahne sahne görsel inceleme oturumu açar. |
| | `/design` | Tek bir sahnenin görsel tasarımını ve tipografisini cilalar. |
| | `/brand` | Marka renkleri, logolar, yazı tipleri ve klon ses profillerini yönetir. |
| | `/record-demo` | Web sitesinden otomatik demo video kaydeder. |
| | `/publish` | Bitmiş videoyu YouTube'a otomatik metadata ile yükler. |

---

## 4. Üç Büyük Aracın Karşılaştırma Matrisi (Büyük Resim)

Şu ana kadar incelediğimiz üç repo, yapay zeka video dünyasındaki 3 farklı ihtiyacı mükemmel biçimde temsil eder:

| Boyut | `heygen-com/hyperframes` | `browser-use/video-use` | `digitalsamba/claude-code-video-toolkit` |
| :--- | :--- | :--- | :--- |
| **Temel Tanım** | **HTML/CSS Video Motoru** | **Otonom Ham Çekim Kurgucusu** | **Uçtan Uca AI Video Fabrikası** |
| **En Güçlü Yanı** | Sıfır-build HTML animasyonları ve şeffaf grafik katmanları. | Konuşma dökümü, sessizlik/ııı temizliği, 30ms ses fade, altyazı. | Senaryo $\rightarrow$ Ses $\rightarrow$ Müzik $\rightarrow$ Görsel $\rightarrow$ Playwright Demo $\rightarrow$ Remotion. |
| **Girdi (Input)** | HTML / CSS / JS / WebGL | Ham kamera/telefon çekimleri (.mp4) | Fikir / Prompt / Web Sitesi URL'si |
| **Kurgu Çatısı** | Headless Chrome + FFmpeg | FFmpeg + Python Helpers | Remotion (React) + MoviePy |
| **Açık Kaynak Modeller** | Hayır (Render aracı) | Scribe (ElevenLabs API) | LTX-2, ACE-Step, Qwen3, Ideogram |
| **Lisans** | Apache 2.0 | MIT | MIT |

---

## 5. `marketing-video-create-manual/video-edit` Klasörüne Entegrasyon Planı

Kullanıcımızın `/video-edit` klasöründe kuracağı nihai yapay zeka video kurgu merkezi için bu üç repodan alacağımız **en iyi pratikler (Best-of-Breed Architecture):**

```
marketing-video-create-manual/video-edit/
├── engine/
│   ├── composer_remotion/       ← Claude Video Toolkit'ten: Remotion sahne mimarisi & brand profilleri
│   ├── composer_hyperframes/    ← HyperFrames'ten: HTML/CSS dinamik hareketli grafik & overlay renderı
│   └── trimmer_videouse/        ← Video-Use'tan: ffmpeg kesim, 30ms fade, sessizlik ve filler temizliği
├── tools/
│   ├── voiceover.py             ← Toolkit'ten: ElevenLabs & Qwen3-TTS seslendirme + WPM hız kontrolü
│   ├── music_gen.py             ← Toolkit'ten: Video süresine göre ritimli fon müziği üretimi
│   ├── screen_recorder.py       ← Toolkit'ten: Playwright ile otomatik SaaS web gezintisi kaydı
│   └── transcribe.py            ← Video-Use'tan: Kelime bazlı altyazı ve döküm üretimi
├── templates/                   ← Dikey (9:16) Reels/Shorts ve Yatay (16:9) hazır kurgu şablonları
└── pipeline.py                  ← Tüm bu parçaları sırayla bağlayan otonom kurgu CLI'ı
```

### Elde Edilen Avantaj:
Bu entegrasyon sayesinde sistemimiz sadece bir montajcı değil;
1. Senaryoyu yazıp seslendiren,
2. Müziği besteleyen,
3. Web sitesinin canlı demo ekran kaydını alan,
4. Çekimlerdeki gereksiz boşlukları kırpan,
5. Üzerine HTML/CSS ile modern kinetik tipografi ve ürün kartları giydiren
**tam otonom bir AI video prodüksiyon şirketine** dönüşecektir.
