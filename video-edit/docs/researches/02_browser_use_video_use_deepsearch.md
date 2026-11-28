# 02. Browser-Use Video-Use Mimari ve Kurgu Hattı Analizi (DeepSearch)

> **Kapsam:** `https://github.com/browser-use/video-use` reposunun mimari yapısı, conversation-driven (sohbetle yönetilen) otonom kurgu motoru, yardımcı Python scriptleri (`helpers/`), katı kurgu kuralları (Hard Rules), `HyperFrames` ile paralel alt-ajan entegrasyonu ve `marketing-video-create-manual/video-edit` klasörüne kurulum stratejisi.

---

## 1. Yönetici Özeti (Executive Summary)

**`video-use`**, tarayıcı otomasyonunun öncüsü olan **Browser Use** ekibi tarafından geliştirilen ve açık kaynak olarak sunulan, **LLM kodlama ajanlarını (Claude Code, Antigravity, Cursor, Codex) tam yetkili bir profesyonel video kurgucusuna (autonomous video editor) dönüştüren yeni nesil bir kurgu altyapısıdır.**

Projenin temel felsefesi:
> **"Drop raw footage in a folder, chat with your agent, get `final.mp4` back."**  
> *(Ham çekimleri bir klasöre at, yapay zeka ajanınla sohbet et, kurgulanmış `final.mp4` çıktını al.)*

`video-use`, önceden tanımlanmış katı şablonlar (presets) veya menüler yerine; videonun ses dökümünü kelime bazında analiz eden (ElevenLabs Scribe ASR), kesme kararlarını bir EDL (Edit Decision List) formatına döken, renk derecelendirmesi yapan, altyazı basan ve grafik animasyonları için **HyperFrames** veya **Remotion** motorlarını alt-ajanlar (sub-agents) aracılığıyla paralel tetikleyen uçtan uca bir kurgu orkestrasyonudur.

---

## 2. Temel Yetenekler ve Kurgu Mekaniği

`video-use` geleneksel kurgu süreçlerindeki amele işlerini (grunt work) yapay zekaya devreder:

1. **Dolgu Kelimeleri ve Boşluk Temizliği (Filler Word & Silence Elimination):**
   * Ham kayıttaki *"ııı"*, *"şey"*, duraksamalar, nefes sesleri ve yanlış telaffuz edilip baştan alınan (retake) cümleleri kelime seviyesinde tespit edip otomatik olarak atar.
2. **30ms Mikro Ses Yumuşatma (Pop-Free Audio Fades):**
   * Her kesim noktasına milisaniyelik çapraz geçiş (`afade=30ms`) uygulayarak kesimlerdeki ses patlamalarını (audio pops) tamamen engeller.
3. **Otomatik Sinematik Renk Derecelendirme (Color Grading):**
   * FFmpeg filtre zincirleri (`grade.py`) ile sahnelere sıcak sinematik ton, canlı kontrast veya özel eğriler (curves) uygular.
4. **Dinamik ve Kinetik Altyazı Basımı (Burned Subtitles):**
   * Saniye değil, kelime seviyesinde zamanlanmış (word-level verbatim) modern 2 kelimelik büyük harfli viral altyazıları videoya doğrudan gömer.
5. **Animasyon Katmanları (Animation Overlays with HyperFrames):**
   * Metin kartları, infografikler, lower-third alt bantları veya 3D geçişler gerektiğinde; paralel alt-ajanlar başlatarak **HyperFrames**, Remotion veya Manim ile animasyonu renderlar ve ana videonun üzerine (`setpts` zaman kaydırmasıyla) biner.
6. **Kendi Çıktısını Denetleme (Self-Evaluation Gate):**
   * Render alınan videoyu kullanıcıya sunmadan önce kesim sınırlarını (`timeline_view.py` filmstrip ve dalga formu) görsel olarak denetler; atlama (jump-cut) veya ses patlaması varsa düzeltip yeniden renderlar.
7. **Kalıcı Oturum Hafızası (Session Memory):**
   * Kararları `project.md` içinde saklar, böylece haftalar sonra bile kurgu stili ve marka kararları korunur.

---

## 3. Mimari Bileşenler ve `helpers/` Katmanı

`video-use`, karmaşık bir Python kütüphanesi yerine hafif ve doğrudan CLI ile çağrılabilen modüler scriptlerden oluşur:

```mermaid
flowchart TD
    subgraph Sources["Girdi Katmanı"]
        Raw["Ham Videolar / Çekimler (.mp4)"]
        Voice["ElevenLabs Scribe ASR"]
    end

    subgraph Helpers["video-use / helpers/"]
        Transcribe["transcribe.py / transcribe_batch.py<br/>(Kelime Düzeyinde Verbatim Döküm)"]
        Pack["pack_transcripts.py<br/>(takes_packed.md Oluşturucu)"]
        Timeline["timeline_view.py<br/>(Filmstrip & Waveform PNG Denetimi)"]
        Grade["grade.py<br/>(FFmpeg Renk Derecelendirme)"]
        Render["render.py<br/>(EDL -> Segment Extract -> Lossless Concat -> Overlays -> Subtitles)"]
    end

    subgraph ParallelEngine["Paralel Animasyon Motorları"]
        HF["HyperFrames (HTML/CSS Animasyon)"]
        Remotion["Remotion (React Video)"]
        Manim["Manim (Matematik/Kod Animasyonu)"]
    end

    subgraph Output["Çıktı Katmanı (<videos_dir>/edit/)"]
        EDL["edl.json (Kurgu Kararları Listesi)"]
        MasterSRT["master.srt (Zaman Hizalı Altyazı)"]
        FinalMP4["final.mp4 & preview.mp4"]
        Memory["project.md (Kurgu Hafızası)"]
    end

    Raw --> Transcribe
    Voice --> Transcribe
    Transcribe --> Pack
    Pack --> Timeline
    Timeline --> EDL
    EDL --> ParallelEngine
    ParallelEngine --> Render
    Grade --> Render
    Render --> MasterSRT
    Render --> FinalMP4
    FinalMP4 --> Memory
```

### Yardımcı Scriptlerin Görevleri:
* **`transcribe.py <video>` / `transcribe_batch.py <dir>`:** Videoyu ElevenLabs Scribe API'sine gönderir ve milisaniye hassasiyetinde kelime zamanlamalarını içeren JSON dökümünü üretir (önbelleklenir).
* **`pack_transcripts.py --edit-dir <dir>`:** Ham JSON dökümlerini ajanın okuyabileceği yapılandırılmış cümle ve sessizlik bloklarına dönüştürerek `takes_packed.md` dosyasını oluşturur.
* **`timeline_view.py <video> <start> <end>`:** Video ve ses dalga formundan görsel filmstrip (PNG) üretir; ajan kesim kalitesini gözleriyle teyit eder.
* **`grade.py <in> -o <out>`:** Sahneye özel FFmpeg filtre zincirini uygular.
* **`render.py <edl.json> -o <out>`:** Parça çıkarma (extract) $\rightarrow$ kayıpsız birleştirme (`-c copy concat`) $\rightarrow$ overlay giydirme $\rightarrow$ son olarak altyazı basma zincirini çalıştırır.

---

## 4. Üretim Doğruluğu İçin Katı Kurallar (Hard Rules)

`video-use` mimarisinde kurgunun kusursuz çıkması için asla esnetilemeyen 12 kural tanımlanmıştır:

1. **Altyazı En Son Basılır:** Altyazı filtresi her zaman zincirin en sonundadır. Yoksa üzerine gelen grafik overlay'ler altyazıyı gizler.
2. **Segment Extract $\rightarrow$ Lossless Concat:** Tüm video baştan çift-kodlanmaz (double-encode). Parçalar ayrı çıkarılıp kayıpsız birleştirilir.
3. **Her Sınırda 30ms Ses Yumuşatma (`afade`):** Kesim anındaki patlama ve klik seslerini sıfıra indirir.
4. **Overlay'lerde `setpts=PTS-STARTPTS+T/TB` Kullanımı:** Animasyon katmanının 0. karesini tam görünmesi gereken zaman penceresine öteler.
5. **Master SRT Çıktı Zamanına Göre Hesaplanır:** Parçalar birleştiğinde altyazının kaymaması için kaynak zamanı değil, nihai video ofseti kullanılır.
6. **Asla Kelime Ortasından Kesilmez:** Kesim noktaları her zaman Scribe dökümündeki kelime boşluklarına kenetlenir (snap).
7. **30–200ms Kesim Payı (Padding):** Zamanlama kaymalarını absorbe etmek için kelime öncesine ve sonrasına mikro pay bırakılır.
8. **Kelime Seviyesinde Döküm Zorunludur:** Normalleştirilmiş veya cümle bazlı dökümler reddedilir.
9. **Kaynak Başına Önbellekleme:** Kaynak dosya değişmedikçe ASR tekrar çalıştırılmaz.
10. **Animasyonlar İçin Paralel Alt-Ajanlar:** Birden fazla animasyon gerektiğinde seri değil, paralel sub-agent'lar başlatılır.
11. **Onaysız Kesim Yapılmaz:** Ajan planını kullanıcıya düz metin olarak onaylatmadan kurguya dokunmaz.
12. **Tüm Çıktılar `<videos_dir>/edit/` İçinde Yaşar:** Kaynak dosyalar ve proje kök dizini temiz kalır.

---

## 5. HyperFrames ve Video-Use Sinerjisi

İki repo birbirinin rakibi değil, **tamamlayıcı iki parçasıdır**:

| Rol | `video-use` | `hyperframes` |
| :--- | :--- | :--- |
| **Ana Görev** | **Kurgucu & Yönetmen (Editor & Director):** Kesim, döküm, ritim, renk, altyazı ve orkestrasyon. | **Hareketli Grafik & Sahne Motoru (Motion Engine):** HTML/CSS ile dinamik intro, lower-third, ürün kartı üretimi. |
| **Kullanım Yeri** | Ana kurgu hattı ve FFmpeg montaj omurgası. | `video-use`'un `animations/slot_<id>/` içinde çağırdığı animasyon renderlayıcı. |
| **Çalışma Biçimi** | Sesi analiz eder, gereksizleri atar, montajlar. | Kodla çizilen grafiği şeffaf/dolu MP4 olarak renderlar. |

`video-use`, 27. satırında animasyon motoru olarak açıkça **HyperFrames**'i desteklemekte ve her bir animasyon kartı için arka planda bir alt-ajan çalıştırarak HyperFrames ile render almaktadır!

---

## 6. Projemizle Bağlantı: `video-edit` Klasörüne Kurulum Stratejisi

Kullanıcımızın talimatı nettir:
> **"Yapay zeka ile video edit projesinin kurulumunu bu klasöre (`/video-edit`) yapacağız."**

Bu mimariyi projemize entegre ederken izlenecek kurulum adımları:

```
marketing-video-create-manual/
└── video-edit/
    ├── helpers/              ← video-use helper scriptleri (transcribe, render, grade, timeline)
    ├── templates/            ← HyperFrames HTML/CSS kurgu ve animasyon şablonları
    ├── skills/               ← video-use & hyperframes ajan yetenekleri
    ├── .env                  ← ELEVENLABS_API_KEY ve ortam değişkenleri
    ├── pyproject.toml        ← Python bağımlılıkları (uv / pip)
    ├── package.json          ← HyperFrames ve Node bağımlılıkları
    └── workspace/            ← Ham çekimlerin atıldığı ve edit/ çıktısının üretildiği alan
```

Bu yapı kurulduğunda:
1. `video-edit`, hem bir konuşmacı videosunu temizleyen ve altyazı basan bir kurgu motoruna (`video-use`),
2. Hem de SaaS ürün kartlarını, kinetik başlıkları ve web sitesi gezintilerini kodla çizen bir animasyon fabrikasına (`hyperframes`) aynı anda sahip olacaktır.
