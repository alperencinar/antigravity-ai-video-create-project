# 01. HeyGen HyperFrames Mimari ve Kullanım Analizi (DeepSearch)

> **Kapsam:** `https://github.com/heygen-com/hyperframes` reposunun mimari yapısı, "Write HTML. Render video. Built for agents" vizyonu, monorepo paketleri, 20 adet AI agent yeteneği (skills), Remotion ile karşılaştırması ve `marketing-video-create-manual/video-edit` kurgu hattına entegrasyonu.

---

## 1. Yönetici Özeti (Executive Summary)

**HyperFrames**, yapay zeka video üreticisi **HeyGen** tarafından açık kaynak (**Apache 2.0**) olarak geliştirilen; **HTML, CSS, JavaScript, WebGL ve medya bileşenlerini deterministik (kare-kare kusursuz) MP4 videolara dönüştüren yeni nesil kod tabanlı video üretim ve kurgu motorudur.**

Projenin temel sloganı:
> **"Write HTML. Render video. Built for agents."**  
> *(HTML yaz. Video render et. Yapay zeka ajanları için inşa edildi.)*

Geleneksel video kurgu yazılımları (Premiere Pro, After Effects, DaVinci Resolve, CapCut) bir insan kurgucunun fare ve GUI (grafiksel arayüz) kullanması üzerine kuruludur. Yapay zeka ajanlarının (Claude Code, Cursor, Codex, Gemini CLI) bu arayüzleri manipüle etmesi imkansıza yakındır. HyperFrames ise **web teknolojilerini video kurgu zaman çizelgesine (timeline) çevirerek**, LLM'lerin en yetkin olduğu "HTML/CSS/JS üretme" becerisini doğrudan profesyonel video kurgusuna dönüştürür.

---

## 2. HyperFrames Ne İçin Kullanılır?

### 1. Programatik ve Ajan Odaklı Video Kurgusu (Agentic Video Editing)
* Bir yapay zeka ajanına *"Şu metin ve şu ürün görselleriyle 15 saniyelik dikey bir SaaS tanıtım videosu oluştur"* dediğinizde; ajan bir Premiere projesi açamaz, fakat mükemmel bir `index.html` yazabilir.
* HyperFrames, ajanın yazdığı bu HTML sayfasını headless Chromium (Puppeteer) ve FFmpeg üzerinde saniye saniye değil, **kare kare (frame-deterministic)** renderlayarak kusursuz bir MP4 video dosyası üretir.

### 2. Ölçekli Kişiselleştirme ve A/B Test Varyasyonları (Dynamic Video at Scale)
* Tek bir temel HTML/CSS şablonu hazırlanır.
* Çalışma anında (runtime parameters) ürün adı, indirim oranı, kullanıcı adı, arka plan videosu veya para birimi parametre olarak geçilir.
* Tek komutla yüzlerce farklı dilde veya farklı kanca (hook) varyantında pazarlama videosu saniyeler içinde basılır.

### 3. Hareketli Grafikler ve Kinetik Tipografi (Motion Graphics & Kinetic Typography)
* CSS Animations, GSAP, SVG ve Three.js/WebGL kullanılarak 1080x1920 dikey veya 4K yatay formatta modern hareketli grafikler, lower-third alt bantları, logo introları ve veri grafiği (data viz) animasyonları oluşturulur.

### 4. Konuşan Kafa ve UGC Videolarının Otomasyonla Paketlenmesi (Recut & Overlays)
* HeyGen avatarından, Higgsfield'dan veya gerçek kameradan gelen ham bir konuşma videosunun üzerine;
  * Konuşmacının arkasına veya önüne dinamik kelime vurgulu altyazılar (embedded captions),
  * Ekran yanına veri panelleri ve referans görselleri (PiP / side panels),
  * Dikkat çekici kinetik başlıklar eklemek için kullanılır.

---

## 3. Mimari Yapı ve Monorepo Paketleri

HyperFrames, modüler bir monorepo yapısında geliştirilmiştir:

```mermaid
flowchart TD
    subgraph Authoring["Yazarlık & Geliştirme"]
        HTML["HTML / CSS / JS / GSAP"]
        Agent["AI Coding Agent (Claude, Cursor, Codex)"]
        Skills["20x Agent Skills (npx skills add ...)"]
    end

    subgraph CoreEngine["HyperFrames Çekirdeği"]
        CLI["@hyperframes/cli (hyperframes dev / render)"]
        Core["@hyperframes/core (Parser, Lint, Time Runtime)"]
        Engine["@hyperframes/engine (Puppeteer Headless Frame Capture)"]
        Studio["@hyperframes/studio (React UI / Timeline Scrubber)"]
        Producer["@hyperframes/producer (Audio Mix + FFmpeg Encoder)"]
    end

    subgraph OutputScaling["Dağıtım & Render Çıktısı"]
        Local["Local MP4 / WebM"]
        Cloud["AWS Lambda / GCP Cloud Run (Paralel Dağıtık Render)"]
        Hosted["HeyGen Cloud Rendering Platform"]
    end

    Agent --> Skills
    Skills --> HTML
    HTML --> CLI
    CLI --> Core
    Core --> Studio
    Core --> Engine
    Engine --> Producer
    Producer --> Local
    Producer --> Cloud
    Producer --> Hosted
```

### Öne Çıkan Paketler:
1. **`@hyperframes/cli`**: Geliştiricinin ve ajanın kullandığı komut satırı aracı (`init`, `dev`, `render`, `lint`, `skills`).
2. **`@hyperframes/core`**: "Paused-and-seekable" (duraklatılabilir ve ileri-geri sarılabilir) zaman protokolünü yürütür. Zamanın $t=1.25$ saniyesinde tarayıcının DOM durumunun ne olması gerektiğini garanti eder.
3. **`@hyperframes/engine`**: Headless Chromium tarayıcısını yönetir, her bir kareyi sanal zaman adımıyla ilerletip ekran görüntüsü (frame snapshot) alır.
4. **`@hyperframes/producer`**: Yakalanan ham kareleri FFmpeg ile birleştirir, ses kanallarını (voiceover, BGM, SFX) miksler ve nihai MP4'ü kodlar.
5. **`@hyperframes/studio`**: Geliştirme anında tarayıcıda canlı oynatma, timeline üzerinde scrub yapma ve anlık hata ayıklama imkanı sağlayan arayüz.
6. **`@hyperframes/shader-transitions`**: GLSL WebGL gölgelendiricileriyle sahneler arası 3D, erime, dalgalanma geçişleri.
7. **`@hyperframes/aws-lambda` & `@hyperframes/gcp-cloud-run`**: Uzun videoları 2 saniyelik parçalara bölerek yüzlerce sunucusuz (serverless) fonksiyonda paralel işleyip birleştiren yüksek hızlı bulut mimarisi.

---

## 4. HyperFrames Agent Yetenekleri (20 Built-in Skills)

HyperFrames'i rakiplerinden ayıran en büyük özellik, **yapay zeka ajanları için önceden tasarlanmış 20 adet üretim yeteneği (skill)** ile gelmesidir:

| Beceri (Skill) | Ne İşe Yarar? (Use Case) |
| :--- | :--- |
| `/hyperframes` | **Ana Yönlendirici (Router):** Kullanıcının video talebini analiz eder ve doğru iş akışını seçer. |
| `/product-launch-video` | Bir SaaS veya web sitesinin URL'sini / metnini alarak 30-90 saniyelik lansman videosu kurgular. |
| `/faceless-explainer` | Yüzsüz (faceless) kavram açıklama videoları; veri grafikleri, şemalar ve kinetik tipografi üretir. |
| `/pr-to-video` | Bir GitHub Pull Request'ini okuyup sürüm güncelleme (changelog/feature-reveal) videosu hazırlar. |
| `/embedded-captions` | Ham konuşma videolarına kelime bazlı, karakterin arkasına veya önüne gömülen viral altyazılar basar. |
| `/talking-head-recut` | Podcast / röportaj / avatar videolarına lower-third, veri kartı, yan panel ve PiP grafik katmanları ekler. |
| `/motion-graphics` | 10 saniyenin altında tasarım odaklı hareketli grafikler, istatistik kartları ve logo animasyonları üretir. |
| `/music-to-video` | Bir ses dosyasının ritim vuruşlarını (beat detection) analiz ederek ritimle senkronize video kurgular. |
| `/slideshow` | İnteraktif sunum ve pitch deck formatında slayt bazlı videolar renderlar. |

---

## 5. HyperFrames vs. Remotion vs. Manuel Kurgu Karşılaştırması

| Özellik | HyperFrames | Remotion | CapCut / Premiere |
| :--- | :--- | :--- | :--- |
| **Temel Dil** | **Saf HTML / CSS / Vanilla JS** (veya modüler) | React / TypeScript / JSX | GUI (Timeline, Keyframes, Drag-Drop) |
| **Ajan (LLM) Uyumluluğu** | **Olağanüstü Yüksek** (Doğal HTML DOM & CSS) | Orta-Yüksek (React component kuralları gerekir) | Sıfır (Ajan GUI kullanamaz) |
| **Build Aşaması** | **Sıfır Build** (Doğrudan `index.html` çalıştırılabilir) | Zorunlu Webpack / Vite bundle | Yok (Masaüstü yazılımı) |
| **Lisans** | **Apache 2.0 (Tamamen Özgür Açık Kaynak)** | Source-Available (Büyük ekiplerde ücretli) | Ticari / Abonelik |
| **Bulut Render** | Yerleşik Lambda / Cloud Run / HeyGen Cloud | Remotion Lambda | Bulut render yok / Sınırlı export API |
| **Hedef Kitle** | AI Coding Agent'lar, Otomasyon Ekipleri | React Geliştiricileri | Video Editörleri / İçerik Üreticileri |

---

## 6. Projemizle Bağlantısı: `video-edit` Klasöründe Nasıl Kullanılır?

`marketing-video-create-manual` projemizin mimarisinde:
1. **Görsel/Video Üretimi:** Higgsfield AI (`Shorts Studio`, `Soul ID`), Google Veo ve FLUX ham sahneleri üretir.
2. **Seslendirme:** ElevenLabs konuşma ve Foley ses efektlerini üretir.
3. **Kurgu ve Montaj (`video-edit`):** İşte **HyperFrames**, tam bu noktada projemizin `video-edit` modülünün motoru olmak için idealdir!

```mermaid
sequenceDiagram
    autonumber
    participant LLM as AI Ajanı (Antigravity / Claude)
    participant Assets as Üretilen Ham Varlıklar (Higgsfield + ElevenLabs)
    participant VideoEdit as video-edit (HyperFrames)
    participant Render as Headless Renderer (MP4)

    Assets->>VideoEdit: Ham video klip + Ses dosyası aktarılır
    LLM->>VideoEdit: HTML/CSS/GSAP kurgu şablonunu oluşturur (index.html)
    Note over VideoEdit: Altyazı, logo, zoom efektleri,<br/>renk kartları, kinetic text eklenir
    VideoEdit->>Render: npx hyperframes render --output out.mp4
    Render-->>VideoEdit: Nihai Pazarlama Videosu (1080x1920 60fps MP4)
```

### Örnek Minimal HyperFrames Şablonu:
```html
<!DOCTYPE html>
<html>
<head>
  <style>
    body { margin: 0; width: 1080px; height: 1920px; background: #000; overflow: hidden; font-family: sans-serif; }
    .bg-video { width: 100%; height: 100%; object-fit: cover; }
    .overlay-hook {
      position: absolute; top: 20%; left: 5%; right: 5%;
      font-size: 64px; font-weight: 900; color: #FFDD00; text-shadow: 0 4px 20px rgba(0,0,0,0.8);
      text-align: center; text-transform: uppercase;
      opacity: 0; transform: translateY(50px);
      animation: popIn 0.5s ease-out 0.2s forwards;
    }
    @keyframes popIn {
      to { opacity: 1; transform: translateY(0); }
    }
  </style>
</head>
<body>
  <!-- Higgsfield veya Veo'dan üretilen video -->
  <video class="bg-video" src="assets/higgsfield_scene_01.mp4" autoplay muted></video>
  <div class="overlay-hook">Bu Yapay Zeka Aracı İşinizi Değiştirecek!</div>
</body>
</html>
```

Bu şablon `npx hyperframes render index.html -o final_marketing_video.mp4` komutuyla doğrudan stüdyo kalitesinde MP4'e dönüştürülür.

---

## 7. Sonuç ve Özet Karar

* `heygen-com/hyperframes`, geleneksel video kurgu programlarını aradan çıkarıp **web kodunu (HTML/CSS) doğrudan MP4 videoya dönüştüren modern bir render çerçevesidir.**
* Projenizin `video-edit` katmanında yapay zeka ajanlarının otomatik kurgu, hareketli altyazı, dinamik ürün kartları ve video birleştirme yapabilmesi için biçilmiş kaftandır.
* Tamamen açık kaynak (Apache 2.0) olması ve 20 hazır agent skill'i sunması sayesinde, pazarlama videolarının son kurgu aşamasını sıfır manuel iş yüküyle otomatikleştirebilir.
