# Format 1: `talking_head_hud` (Broadcast HUD Talking-Head)

- **Takma Adlar:** `hud`, `broadcast`, `video20_30`
- **Motor:** `viral_engine` (`UniversalViralEngine v6.5`, `Python + PIL RGBA + FFmpeg`)
- **Oran & Ses:** `%100` Konuşmacı A-Roll / `%0` Tam Ekran B-Roll · Konuşmacı dudak senkronu
- **Referans Örnekler:** `projects/ALPEREN/video-20-open-source-repo-launch`, `video-29-200-view-trap-hook-anatomy`, `video-31-doctors-lawyers-experts-reels`

## Ne Zaman Seçilir?
- Kişisel marka duyuruları, günlük uzmanlık Reels'leri, hızlı fikir/kanca videoları.
- Ekran kaydı veya ağır tam ekran motion kolaj gerektirmeyen, **en hızlı ve öngörülebilir** Talking-Head üretim hattıdır.

## Değişmez Kurgu Kuralları (v2.0 Skip-Rate Kırıcı Güncelleme)
1. **Tek Dikey Odak Sütunu & 0–2.2s Banner-Blindness Kalkanı:** İlk `2.2s` boyunca kurumsal/reklam şeridi görünümü yerine konuşmacının alnının hemen üstünde **3–6 kelimelik natif merak başlık hapı** + (varsa) üst-orta görsel kanıt (`Y: 165–500px`) konumlandırılır; `1–3` kelimelik hızlı altyazılar dar odak ekseninde tutulur.
2. **Sakin & Kasıtlı Kamera Ritmi (Anti-Cheap-Zoom Cap):** Sürekli mekanik zoom spam'i yapılmaz; `1.00x ↔ 1.14x` jump-cut/punch-in yalnızca vurgu ve re-hook dönüm noktalarında (30s videoda max `2–3` kasıtlı zoom veya temiz kategori kesmesi) uygulanır; `10ms` RMS sessizlik sıkıştırması ile akıcılık korunur.
3. **Sıfır Yüz Çakışması:** Yüz koridoru ($X: 300\text{–}780, Y: 290\text{–}1060$) %100 açık tutulur.
4. **Yayın Kalitesinde HUD Hiyerarşisi:**
   - Üst başlık: `BroadcastHeaderBar` (`X: 80–1000, Y: 124–242`, `Arial Bold` + `Arial Black`) — soğuk bağlam gerektiren `tier_list_sorting_hud` hariç ilk `2.2s` sonrası devreye girer.
   - Yan katman: `3-step` tracker veya `256×136` tek bakışlık (`0.4s glanceability`) metrik rozetleri (Part 1 kancasında ve son parça CTA'da kapalı); kalabalık kartlarda ok/highlight ile dikkat hedefe yönlendirilir.
   - Alt komut hapı: Tek satırlık `900×80` macOS komut hapı.
   - Altyazı: Kutusuz, kalın `4px` dış konturlu + yumuşak gölgeli `1–3` kelimelik Whisper altyazısı.
5. **Stüdyo Ses Yatağı (`assets/audio/` + `audio_bed_engine.py`) & Final Kodlama:** Ucuz kurumsal müzik yerine nişe uygun stüdyo müzik yatağı (`neffex_free_me`, `psychology_slow`, `romantic_warm`, `mystery_suspense`, `luxury_chill` veya `none`) + `align="peak"` doğrulanmış SFX (`<proje>/sound_plan.json` ile), ardından `MasterPostProcessor.finalize(..., crf=19, enable_de_ai=True)`.

## Görsel Preset: `tier_list_sorting_hud` (HyperFrames 3 Sütunlu Canlı Puanlama Panosu — Video 36: `97/100`)
- **Ne Zaman Seçilir?** Bir konudaki maddeleri 3 kategoriye (`🟢 ÇOK ÖNEMLİ` | `🟡 ÖNEMSİZ` | `🔴 ZARAR VERİR` gibi) canlı olarak sınıflandıran viral konuşmacı (talking-head) videolarında.
- **Motor:** `hyperframes` (`HTML/CSS/GSAP 30fps`) — canlı A-Roll üzerinde interaktif SVG ikon animasyonu.
- **Tasarım & Geometri Kuralları:**
  1. **Kalıcı Üst Konu Şeridi (`Y: 90..144px` — Soğuk İzleyici Bağlam Çapası):** 3 sütunun hemen üstünde tek satırlık yüksek kontrastlı konu başlığı (`ör. 2026 REELS ALGORİTMASI · NE İŞE YARAR?`) video boyunca sabit kalır. Sesi kapalı veya ortadan giren izleyici `0.1s` içinde videonun ne üzerine olduğunu anlar.
  2. **Üst 3 Sütun Panosu (`Y: 156..478px`):** Yüksek açılı konuşmacı karesinde kafa üstü boşluğuna (`Y < 510px`) 3 renkli WCAG AA (`>= 4.5:1`) sütun başlığı (`#047857`, `#f59e0b`, `#b91c1c`) + kesikli beyaz dikey ayraçlar + 2×2 yerleşimli `113×113px` (`0.60x`) hedef ikon yuvaları yerleştirilir (saç üstünden `>135px` temiz boşluk).
  3. **Göğüs Hizası Pop → İki Aşamalı Soru→Karar Hapı → Yaylı Uçuş (`Y: 1120px` / `Y: 1226px`):** Her madde konuşulurken konuşmacının çene altı / göğüs bölgesinde (`0%` yüz örtüşmesi) `188×188px` özel vektör/prop kart + soru hapı açılır; karar kelimesinde kart hedef sütuna uçarken alttaki hap renklenerek **karar + 2 kelimelik net sebebi** gösterir (`ör. ZARAR VERİR · ORGANİK ERİŞİM DÜŞER`). **SFX Disiplini (Anti-Spam):** Aynı kart için 3 ayrı SFX (çıkış + uçuş + iniş) üst üste yığılmaz; kart başına yalnızca **1 imza gerçek stüdyo foley** (`error_tone_soft`, `ui_click_soft`, `success_chime` veya `stamp_thud`) çalınır (`30s` videoda toplam **`6–9` SFX**, aralık `>= 0.95s`; para dışı konularda `coin_clink` YASAK).
  4. **Flaşsız Temiz Broadcast Jump-Cut (`~1.6–2.3s`):** Yumuşak zoom yerine **tamamen flaşsız, saf `1-frame` anlık `1.00x ↔ 1.12x`** (`y: +42` kafa boşluğu korumalı) kesme uygulanır (`Pacing: 100/100`). Kesmelere `#cut-beat-glaze` / beyaz parlama veya sık `#red-flash-vignette` koymak **KESİNLİKLE YASAKTIR** (stroboskop yorgunluğu yaratır; saf 1.12x kesme zaten sahne eşiğine yeter). Ekran görüntüsü anında tam beyaz flaş (`opacity: 0.65`) yerine en fazla ince kamera vizör köşeleri + `<= 0.14` 1-karelik yumuşak parıltı kullanılır.
  5. **Kutusuz Altyazı & CTA:** `Y: 1318..1470px` kutusuz `10px` dış konturlu aktif-renkli altyazı; son parçada `Y: 1494..1602px` (Instagram alt rayı `1620px` üstü) parlak CTA hapı (`YORUMA "REELS" YAZ`).
  6. **Referans Örnek:** `projects/alperen/video-36-reels-algoritmasi-gercekler` (`reels-algoritmasi-gercekler.mp4`, `34.8s`, `97/100`, De-AI v3.2 ✅).

## HyperFrames Modüler HUD & Sıfır-Hata Kurgu Kalkanları (Video 42 — `#52–#54`)
- **Son Kelime Kuyruk Kilidi (`#52`):** `prepare_*.py` birleştirme süresi sabit `30.000s` hedefi uğruna son klibin son kelimesini ortadan kesemez. Ham son klibin `Whisper word.end` + `50ms` RMS enerjisi kontrol edilir; toplam süre `max(hedef, son_kelime_bitişi + 0.15s)` (3'ün katı kare, `30fps`) olarak uzatılır (`30.30s` / `909` kare gibi).
- **Modüler Mimari & `.hud-slot` Z-Index Kuralı:** `index.html` (`< 250` satır) + `compositions/*.html` (`<template>` sarılı) ayrılır. HyperFrames derleyicisi `data-composition-src` niteliğini sildiği için alt kompozisyon slotları ASLA `div[data-composition-src]` ile değil **`.hud-slot`** sınıfı / `#slot-id` ile stillenir. Frame `0.00s` bileşeni asla kısmen clip'lenmez veya gizlenmez.
- **Hareket, SVG & Seek-Safe Determinizm (`#53`):**
  1. Paylaşılan SVG `<feGaussianBlur>` filtresine gelecek kesmeler için `tl.fromTo(blurProxy, ...)` YAZILMAZ (GSAP `immediateRender: true` ilk saniyeleri kalıcı blurlu bırakır); yönlü blur `onUpdate` içinde saf `tl.time()` aralığıyla hesaplanır ve gelecek `.fromTo` tween'lerine `immediateRender: false` eklenir.
  2. SVG `<circle>` ilerleme halkalarında `gsap.set(..., { rotation: -90, transformOrigin: "..." })` YASAKTIR (`getBBox()` kaymasına yol açar); doğrudan SVG **`transform="rotate(-90 cx cy)"`** kullanılır.
  3. Aynı alandaki opak kart geçişlerinde şeffaf opacity çakışması (çift pozlanma / ghosting) YASAKTIR: `#focus-deck` içinde `overflow: hidden` ayrık yatay kaydırma veya giden kart `autoAlpha: 0` kapandıktan sonra gelen kartta `clipPath` açılışı uygulanır.
  4. Altyazı `.kw` öğelerinde CSS `transition` YASAKTIR (seek sırasında titrer); `asr-keyword-glow` zarfı `tl.time()` üzerinden sürülür. Tek tip `back.out` ve 3-kutu SaaS ızgarası yerine `>= 3` yumuşak easing (`expo.out`, `power4.out`, `springEase`, `sine.inOut`) + SVG/3D/cursor teknikleri kullanılır.
- **SFX Pre-Roll, Kesim Kare Denetimi & De-AI Ses Koruması (`#54`):**
  1. Tüm whoosh/rewind efektleri `align: "peak"` (`-50ms..-80ms` pre-roll) ve aktif müzik enerjisine uyumlu seçilir (NEFFEX altında `whoosh_soft` yasak); `<= 10` cue/30s, `0` anti-spam uyarısı.
  2. Render öncesi `--snapshots --at` ile **kesim/geçiş sınırları (`tCut ± 50ms`)** görsel olarak kontrol edilir. GSAP `stagger` ile açılan liste/chip öğelerinde erken kare sızıntısını önlemek için başlangıç CSS `opacity: 0; visibility: hidden` verilir ve `immediateRender: false` yazılmaz (`#56`). Altyazılar varsayılan olarak **kutusuz (`paint-order: stroke fill`)**, `.sub-line` `gap >= 20px` ve A-Roll tüm konuşma parçaları **2-vuruşlu mikro-koreografi + vokal duygu** (`#55`) ile üretilir.
  3. Zaten `-14 LUFS` masterlanmış HyperFrames çıktılarında ses tekrar `aecho` / dinamik `loudnorm` / `crf 14` (260 MB) ile ezilmez; **`de_ai_processor.py --preserve-audio --crf 18`** (`~30 MB`, max şot `<= 2.60s`) ile `-14.1 LUFS` ses birebir korunur.
