---
name: video-edit
version: 6.4.0
description: |
  Universal Autonomous AI Video Editing & Viral Post-Production Studio (v6.4). Decoupled from specific brands to edit ANY video (SaaS, E-commerce, Mobile Apps, Automotive, Talking Heads, Creators, Podcasts). STRICTLY SPEECH-DRIVEN & AGENT-SOVEREIGN: 100% creative control to Antigravity and Claude Code via video_config.json (language, hook/badge timing, styling colors, punch zoom, subtitles, EBU R128 LUFS target).
  Features:
  - Contextual Transition Engine: Automatically selects transitions via Whisper sentiment (Crisis/Trap -> CRT TV Glitch with scanlines; Solution/AI -> Anamorphic Light Leak; Emphasis/Cadence -> Clean Snap Cut; Scene Pivot -> Whip-Pan).
  - Universal Multi-Dimensional Framing: Circular PIP Facecam (320x320 antialiased with brand neon glow ring) and 50/50 Vertical/Horizontal Split-Screen with 4px neon divider.
  - Neurological -50ms Acoustic Pre-Roll Anticipation: Whooshes & risers start 50ms before cut so the crest hits on the cut frame with polite non-masking volume (-19.0 dBFS vs -14.0 LUFS dialogue).
  - Broadcast-Grade 48kHz Studio Foley Library: Sampled WAV foley (shutter_slr, cash_chime, coin_clink, paper_rustle, tactile_pop, sub_bass_50hz, glitch_zap) triggered dynamically by transcript keywords with graceful procedural fallback.
  - EBU R128 (-14.0 LUFS) Broadcast Mastering & Auto-VAD Zero Dead Air (<50ms).
  Use when: "edit video", "kurgula", "video edit", "montaj yap", "reels oluştur", "viral kurgu", "viral video standartları", "burn subtitles", "apply safe zones", "jump cut ekle", "cta ekle", "sound design ekle", "zero dead air", "auto edit", "otomatik kurgu", "universal edit", "video kurgu motoru".
argument-hint: "[--input <file.mp4>] [--folder <dir>] [--config <manifest.json>] [--brand <name>] [--color <hex>] [--framing <standard|pip_facecam|split_vertical>] [--pip-source <screen.mp4>]"
allowed-tools: Bash, view_file, write_to_file
---

# Video Edit Skill (Universal Autonomous AI Viral Post-Production Studio v6.4)

`video-edit`, tek bir ham video dosyasını (`--input`) veya çok parçalı çekim klasörünü (`--folder`) alıp hiçbir manuel müdahale veya harici montaj programı gerektirmeden profesyonel bir viral videoya dönüştüren **evrensel ve marka-bağımsız** otonom kurgu motorudur.

E-ticaret, mobil uygulama, SaaS, podcast, eğitim veya otomotiv fark etmeksizin; **Whisper Transkript Odaklı Semantik Kurgu (`SemanticDirector.plan_universal`)**, **Bağlamsal Geçiş Motoru (CRT Glitch / Light Leak / Clean Snap / Whip-Pan)**, **Çok Boyutlu Dairesel PIP ve Bölünmüş Ekran Çerçeveleme Motoru (`UniversalFramingEngine`)**, **-50ms İşitsel Pre-Roll & 48kHz Gerçek Stüdyo Foley Kütüphanesi**, **Dengeli Güvenli Alan Tipografisi (`wrap_text_balanced`)**, **EBU R128 (-14 LUFS) Yayın Standardı**, **Auto-VAD Sıfır Ölü Hava (<50ms)** ve **Çift Parçalı Akıllı Boşluk Sıkıştırma (`SmartGapCompressor`)** uygulayarak **90+ virallik skoru** garantiler.

---

## 🚫 MUTLAK MİMARİ KURAL: SIFIR HARDCODING (ZERO HARDCODING LAW)

> [!CAUTION]
> **KURGU KARARLARI ASLA VE KAT'A STATİK DEĞERLERLE HARDCODE EDİLEMEZ!**
> Antigravity veya alt ajanlar kurgu kodu üretirken, `p1_trim_start = 0.0`, `p1_trim_end = 7.86`, `jump_cuts = [1.8, 3.6, 5.4]` veya sabit altyazı zaman damgaları **YAZAMAZ**.
> Her videonun vokal başlangıcı, nefes alma süresi, mikrofona tıklama gecikmesi ve konuşma hızı farklıdır.
> 
> **UYULMASI ZORUNLU İŞ AKIŞI:**
> 1. Tüm budama (`p1_trim_start`, `p2_trim_start`, `end`) sınırları `AutoVocalOnsetDetector.auto_calibrate_config()` tarafından fiziksel ses dalgası (akustik VAD) ve Whisper kelime sınırları taranarak dinamik belirlenmelidir.
> 2. Tüm sahne kesimleri ve punch-in geçişleri `SemanticDirector.plan_universal()` tarafından Whisper kelime sınırlarına kilitlenmelidir.
> 3. Kurgu scriptleri doğrudan `UniversalViralEngine.from_folder()` veya `UniversalViralEngine.from_input()` factory metodlarını çağırarak motorun otonom hesaplama yapmasına izin vermelidir.

---

## 🌀 GEÇİŞ ANİMASYONLARI VE KESİM SENKRONİZASYON YASASI (TRANSITION ZERO-DRIFT LAW)

> [!CAUTION]
> **ÇOK SAHNELİ KURGULARDA KESİM ZAMANLARI ASLA TAHMİNİ FLOAT DEĞERLERLE HARDCODE EDİLEMEZ!**
> 1. **Dinamik Kümülatif Zamanlama:** Parçalar dilimlendikten sonra kümülatif kesim zamanları doğrudan fiziksel render dosyalarından `UniversalTransitionOrchestrator.calculate_cut_points(shot_files)` kullanılarak FFprobe ile hesaplanmalıdır. Aksi halde oluşan kare yuvarlama farkları (140-200ms) geçiş efektlerinin sahne öncesinde boşluğa patlamasına yol açar.
> 2. **Çıplak Kesim Yasağı (No Naked Scene Cuts):** Farklı sahneler/konular arasındaki geçişlerde dümdüz sert jump-cut bırakılamaz. Mutlaka senaryo bağlamına uygun 4 arketipten biri uygulanmalıdır:
>    - **Çözüm / AI / Fırsat:** `optical_light_leak` (10 kare anamorfik ışık huzmesi + beyaz tepe flaşı)
>    - **Kriz / Hata / Çile:** `crt_glitch` (80-90ms scanlines + RGB chromatic shift)
>    - **Hız / Mekan / Otomasyon:** `whip_pan` (160ms yatay hareket bulanıklığı `avgblur=72` + `rgbashift`)
>    - **Klon / İtiraf / Sürpriz:** `camera_flash` (100ms deklanşör pozlama patlaması + `shutter_slr.wav`)
> 3. **Zorunlu Akustik Pre-Roll (-50ms/-80ms):** Tüm geçiş SFX'leri kesim karesinden 50-80ms önce başlamalı, tepe noktası tam kesim karesinde vurmalıdır.
> 4. **Zorunlu Kalite Kapısı:** Kurgu tamamlandığında `MasterPostProcessor.audit_transitions()` çalıştırılarak tüm geçişlerin video dosyasında fiziksel olarak aktif olduğu doğrulanmalıdır.
> 5. **Sonsuz Döngü (Loop) ve Erken Konuşma 00:00 Giriş Sesi Yasağı (Zero-Obstruction Loop Mandate):** Video bir sonsuz döngü kurgusu içeriyorsa (`loop.type: "syntactic_hook"`) veya konuşmacı ilk 0.35 saniyede konuşmaya başlıyorsa, 00:00 anına kesinlikle hiçbir giriş sesi (`whoosh`, `sub_bass_50hz`, `impact`) ve yapay açılış flaşı **EKLENEMEZ**. Bu sesler konuşmacının ilk hecelerini örter, algıyı geciktirir ve videonun son cümlesinin başa bağlanarak kesintisiz bir döngü oluşturmasını (infinite loop illüzyonunu) tamamen bozar. Başa dönüldüğünde vokal sanki tek bir cümle gibi engelsizce akmalıdır.

---

## 🏗️ Evrensel Mimari ve Çok Boyutlu Düzen Desteği

Motor aşağıdaki çalışma ve çerçeveleme modlarını yerel olarak destekler:

1. **Standart Tek / Çok Parçalı Dikey Kurgu (`--mode standard`):**
   - Tek konuşmacı veya 2 parçalı AI video (Gemini Omni / Veo 3.1).
   - Ritmik jump-cut, semantik altyazı ve dinamik rozetler.

2. **Dairesel Yüzen Kamera Modu (`framing.mode: "pip_facecam"`):**
   - Ekranda bir mobil uygulama kaydı, SaaS paneli veya web sitesi dönerken (`pip_source`); konuşmacı sağ üst veya sağ alt güvenli alana 320x320 antialiased dairesel maske ve marka renginde neon parlama halkasıyla yerleştirilir.

3. **50/50 Bölünmüş Ekran Modu (`framing.mode: "split_vertical"`):**
   - Üst %50: Konuşmacı / AI video (1080x960).
   - Alt %50: Uygulama ekranı / İlan detayı / Ürün (1080x960).
   - Ortada 4px marka neon ayırıcı çizgi.

---

## ⚙️ Dinamik Yapılandırma (`video_config.json` Manifest Şeması v6.3)

Antigravity veya Claude Code, kurgu direktiflerini proje klasöründeki `video_config.json` dosyasına yazar:

```json
{
  "language": "tr", // "tr", "en", "auto" (Whisper dil seçimi ve Türkçe noktalı İ/ı büyüteç kalibrasyonu)
  "brand": {
    "name": "SaaSFlow",
    "color": "#6366F1",
    "tagline": "AI Dev Assistant",
    "pill": "AKTİF"
  },
  "creator_mode": false,
  "tighten_gaps": true,
  "hook": {
    "badge": "⚡ PRODÜKTİVİTE TÜYOSU",
    "headline_html": "Ekibinizin 10 Saatini <span class='cyan'>Geri Kazanın!</span>",
    "start_time": 0.15,
    "end_time": 3.40,
    "badge_bg": "#4F46E5",
    "badge_color": "#FFFFFF"
  },
  "badges": {
    "enabled": true,
    "start_time": 3.40,
    "end_time": 8.50
  },
  "cta": {
    "enabled": true,
    "title": "SaaSFlow'u Ücretsiz Dene",
    "subtitle": "Kredi kartı gerekmez • 14 gün deneme",
    "start_time": 13.50
  },
  "cards": [ // Antigravity'nin sektöre/markaya özel tasarladığı Yüz Kırıcı & B-Roll Kartları (Sıfır Hardcoding)
    {
      "template": "app_notification", // "app_notification", "metric_kpi", "feature_showcase", "comparison_card", "quote_callout"
      "badge": "CANLI BİLDİRİM",
      "title": "Kritik Sistem Uyarısı Engellendi",
      "quote": "Otomatik izleme hattı devreye girdi, veri kaybı önlendi.",
      "highlight": "%99.9 Uptime",
      "color": "#10B981",
      "start_time": 8.50,
      "end_time": 11.50,
      "sfx_cue": "pop"
    }
  ],
  "subtitles": {
    "enabled": true,
    "font_size": 40,
    "y_center": 1080,
    "highlights": {
      "green": ["tasarruf", "kar", "hızlı", "$100"],
      "red": ["hata", "çökme", "kayıp", "downtime"],
      "gold": ["saasflow", "pro", "ücretsiz"],
      "cyan": ["otomatik", "ai"]
    }
  },
  "style": {
    "color_grade": "warm_cinematic",
    "enable_de_ai": true,
    "enable_opening_flash": true,
    "zoom_scale": 1.22,
    "zoom_y": 130
  },
  "audio": {
    "sfx_volume": 0.16,
    "target_lufs": -14.0,
    "true_peak": -1.5
  },
  "framing": {
    "mode": "pip_facecam",
    "screen_source": "screen_record.mp4",
    "pip": {
      "position": "top_right",
      "diameter": 320
    }
  },
  "transitions": {
    "mode": "auto", // "auto" (asistan mod), "clean_snap" (tüm kesimler sade), "crt_glitch", "optical_light_leak"
    "cuts": [ // İsteğe bağlı: Antigravity / Claude doğrudan zaman damgalı cerrahi emir verebilir
      { "time": 3.85, "type": "crt_glitch", "sfx": "glitch_zap" },
      { "time": 9.40, "type": "optical_light_leak", "sfx": "success_chime" }
    ]
  },
  "triggers": { // Antigravity / Claude'un belirlediği kelime tetikleyicileri (Niche/Marka Bağımsız)
    "transitions": {
      "crt_glitch": ["tuzak", "patladı", "hata", "scam", "bug"],
      "optical_light_leak": ["çözüm", "yapay zeka", "fırsat", "otomatik"]
    },
    "foley_sfx": {
      "cash_chime": ["para", "fiyat", "indirim", "tasarruf", "maliyet"],
      "shutter_slr": ["rapor", "belge", "fotoğraf", "ekspertiz"],
      "glitch_zap": ["arıza", "kaza", "şasi", "tuzak"]
    },
    "punch_ins": ["sakın", "dikkat", "tam kırk beş bin", "asla"]
  }
}
```

---

## 📐 12 Temel Viral Post-Prodüksiyon Standardı

### 1. Bağlamsal Geçiş Motoru & Ajan İrade Hiyerarşisi (Contextual Transitions)
- **1. Seviye (Mutlak Karar Verici - Antigravity / Claude Code):**
  Yaratıcı yönetmen ajandır. Senaryonun kriz, çözüm ve vurgu anlarını bildiği için `video_config.json` içine `transitions.cuts` (zaman damgası + tip) veya `transitions.mode` ("clean_snap", "crt_glitch" vb.) yazar. Motor ajanın bu direktifini %100 öncelikle uygular.
- **2. Seviye (Otonom Asistan Modu - Fallback):**
  Ajan spesifik bir geçiş belirtmediğinde (`mode: "auto"`), motor Whisper transkriptindeki kelimelerden duygu durumunu analiz eder:
  - **Kriz / Hile / Uyarı / Problem:** 80-90ms CRT TV Scanlines + RGB Chromatic Aberration (`crt_glitch`).
  - **Çözüm / Fırsat / Keşif / Başarı:** 8-kare 45° Anamorphic Light Leak (`light_leak`).
  - **Vurgu / Ritim / Konuşma İçi:** Sıfır flaş, sıfır parazit; temiz kadans (`clean_snap`).
  - **Hızlı Sahne / Mekan Geçişi:** 150ms yatay hareket bulanıklığı (`whip_pan`).

### 2. Dairesel PIP Facecam ve Split-Screen (`UniversalFramingEngine`)
- **Antialiased 4x Süper-Örnekleme:** CPU donduran `geq` yerine PIL Lanczos ile pürüzsüz daire maskesi.
- **Güvenli Alan Koordinasyonu:** Sağ üst (X=700, Y=220) ile TikTok/Reels butonlarına sıfır çakışma.

### 3. Nörolojik -50ms İşitsel Pre-Roll Anticipation
- Whoosh ve geçiş sesleri görsel kesim karesinden **50ms önce** başlatılır; tepe noktası tam kesim anına vurarak doğal bir J-cut akustik köprüsü kurar.

### 4. Gerçek 48kHz Stüdyo Foley Kütüphanesi & Ajan Tanımlı Kelime Tetikleyicileri
- `video-edit/static/sfx/` kataloğu: `shutter_slr.wav`, `cash_chime.wav`, `coin_clink.wav`, `paper_rustle.wav`, `tactile_pop.wav`, `sub_bass_50hz.wav`, `glitch_zap.wav`, `success_chime.wav`.
- **Ajan Tanımlı Tetikleyiciler (`triggers.foley_sfx`):** Hangi kelimelerin hangi Foley sesini tetikleyeceğine doğrudan Antigravity / Claude karar verir (`cash_chime`: ["para", "indirim", "fatura"], `shutter_slr`: ["rapor", "belge", "fotoğraf"] vb.). Ajan belirtmezse evrensel Türkçe/İngilizce sözlük güvenlik ağı olarak devreye girer.
- **Vokal Koruma Seviyesi:** SFX tepe noktası $-19.0\text{ dBFS}$ seviyesine kalibre edilmiştir; konuşmacı vokalini ($-14.0\text{ LUFS}$) asla örtmez.
- **Graceful Fallback:** WAV dosyası eksikse sistem otomatik matematiksel sentezleyiciye düşer; asla çökmez.

### 5. Dengeli Güvenli Alan Tipografisi (`wrap_text_balanced`)
- En fazla 24 karakter/satır; sağ butonların altına taşma sıfır.

### 6. EBU R128 Yayın Standardı
- Entegre Ses Şiddeti: $-14.0\text{ LUFS} \pm 0.5\text{ LUFS}$, True Peak $\le -1.5\text{ dBFS}$.
- 30ms anti-pop `afade` pürüzsüzlüğü.

### 7. Auto-VAD Sıfır Ölü Hava & SmartGapCompressor
- Başlangıç nefes ve tıklamaları elenir (<50ms vokal başlangıcı); $\ge 380\text{ms}$ iç duraklamalar $200\text{ms}$ seviyesine sıkıştırılır.

### 8. Apple HIG macOS Geliştirici Prompt & Terminal Pencereleri
- **Arayüz Standartı:** 1024px genişlikte (%95 ekran kaplama), Apple HIG standartlarında kırmızı (`#FF5F56`), sarı (`#FFBD2E`), yeşil (`#27C93F`) pencere butonları, `SF Pro Text` başlık etiketi, derin `#090D16` cam gövde ve 20px köşe yuvarlama.
- **İki Ergonomik Dikey Bölge:**
  - *Büyük Kod/Prompt Penceresi:* $Y: 1240 - 1681$ (Altyazının hemen altında, 10-12 satırlık yoğun promptların cep telefonundan kelimesi kelimesine okunabilmesi için dev boyut).
  - *Kompakt Terminal/Denetim Penceresi:* $Y: 1480 - 1640$, alttan $\ge 280	ext{px}$ yukarıda; TikTok, Reels ve Shorts'un alt başlık ve etkileşim butonlarına asla temas etmeyen ferah alt kadraj.
- **Remotion Spring Girişi:** Her pencere `osc = 1.0 - exp(-4.5*p)*cos(6.5*p)` sönümlü yay ivmesiyle sahneye fırlar ve eş zamanlı `-3dB` `tactile_pop` ses efektiyle mühürlenir.

### 9. 4 Kademeli Semantik Punch-Zoom Kadans Standartı
- **Bilişsel Eşik:** 2.8 saniyeden uzun süren sabit kadrajlar "Statik Boğulma (Static Retention Sink)" yaratır ve kaydırma refleksini tetikler.
- **Whisper Senkronlu 4 Kademe:**
  - `1.00x` - Geniş Kadraj: Seri başlığı, genel stüdyo ortamı ve nefes alma aralıkları.
  - `1.12x` - Hafif Punch-In: Araç tanıtımı ve prompt pencerelerinin ekrana giriş anları.
  - `1.14x - 1.15x` - Güçlü Punch-In: Büyük iddia, değer vaadi ve mimari çözüm emirleri.
  - `1.18x` - Yakın Plan: Retorik merak kancası, cliffhanger ve döngü kapanışları.
- **Katman Bağımsız Zoom Yasası (Zero Overlay Distortion):** Kamera punch-zoom kırpması (`apply_camera_zoom`) **YALNIZCA ham video karesine** uygulanır. Üst Header, Checklist, Bilgi Kartları, Altyazı ve macOS Prompt Pencereleri zoomdan sonra 1080x1920 natif koordinatlarda bindirilir. Böylece arayüz piksellerinde en ufak bulanıklık, titreme veya ölçek bozulması yaşanmaz.

### 10. Hece Ortası Kesim Yasağı (Mid-Syllable Cut Prohibition)
- Kamera açı kesimleri ve sahne geçişleri rastgele yuvarlak sürelere (float) oturtulamaz. Mutlaka Whisper kelime başlangıç milisaniyesine (`word.start` downbeat) kilitlenmelidir. Bir kelimenin hece ortasında kamera açısı kesilemez.

### 11. Dinamik Apple Telefon Emojisi (`📱`) İlerleme Çubuğu
- Üst başlık kartının hemen altında ($Y: 401$) elektrik morundan zümrüt yeşiline yumuşakça dönen ve ucunda hareketli bir Apple telefon emojisi (`📱`) taşıyan izleyici tutundurma çubuğu. Videonun başından sonuna kadar izleyiciye içerik ilerlemesini somutlaştırır.

### 12. Mekansal Hiyerarşi, Anti-Clutter (Sıfır Metin Yorgunluğu) & Sıfır Yüz Kapanması
- **Açık Yüz Koridoru:** Konuşmacının yüz, baş ve mimik koridoru ($X: 300\text{–}780, Y: 290\text{–}1060$) %100 açık tutulur.
- **Yayın Kalitesinde Üst Başlık Standardı (Readable Broadcast Header):** Üst başlık hapı `X: 80–1000, Y: 124–242` bandında (`920×118px`, konuşmacı başının üstünde en az `170px` ferah alanla) konumlanır. macOS değişken ince `SFNSRounded.ttf` yerine statik **`Arial Bold` (`18–20px` üst etiket, `42px` altyazı)** + **`Arial Black` (`35–36px` `fit_font` ana başlık, Türkçe `ĞÜŞİÖÇ` tam destekli)** ve **`7px`** kalın ilerleme çubuğu kullanılır; rozet/kart ikonları kutucuk (`▯`) düşmemesi için geometrik PIL vektörleriyle çizilir.
- **Sıfır Metin Yorgunluğu (0.4s Glanceability Rule):**
  - Sağ kanıt kartları paragraf içermez; tek bakışta okunan **1 büyük metrik + 2 kelimelik alt etiket** ($\le 4$ kelime, `~256×140px`, `Y < 620`) formatındadır.
  - Alt macOS penceresi çok satırlı kod duvarı yerine **tek satırlık ince komut hapı** (`H <= 88px`) olarak sunulur.
  - **Part 1 (0–8s Kanca):** Yan checklist ve alt terminal **KAPALI** — izleyicinin tüm odağı ilk 2 saniyedeki kanca ve konuşmacıda kalır.
  - **Son Parça (Temiz Kadraj CTA):** Tüm yan kartlar ve terminal **KAPALI**; yalnızca yakın plan konuşmacı + altyazı + alt güvenli alanda tek ferah CTA hapı (`Y < 1500`).
  - **Kutusuz Süzülen Altyazı Standardı (Box-Free Whisper Subtitles):** Whisper konuşma altyazılarının arkasında koyu/yarı-saydam dikdörtgen kutu (background pill) **KULLANILMAZ**; bunun yerine metin doğrudan sahne üzerinde **kalın siyah dış kontur (`stroke_width=4`) + yumuşak yayılımlı gölge (`GaussianBlur(5)` drop shadow)** ile havada süzülür ve tek kelimelik yetim satır bırakılmaz.

### 13. Otomatik De-AI & Karşı Adli Bilişim Sterilizasyonu (`MasterPostProcessor`)
- **Varsayılan Olarak Aktif:** `creator_mode` dahil tüm modlarda De-AI filtresi devrededir.
- **Kriptografik & Bitstream Sıfırlama:** `-map_metadata -1`, `+bitexact`, `-bsf:v filter_units=remove_types=6` ile C2PA, XMP ve libx264 SEI NAL Type 6 etiketleri yok edilir.
- **Analog Sensör Emülasyonu:** Zamansal foton greni (`noise=alls=6:allf=t+u`) ve mikro-keskinlik (`unsharp=5:5:0.6`) ile difüzyonun plastik tensör pürüzsüzlüğü kırılır.
- **Zorunlu Kalite Kapısı:** Her render sonrası `verify_de_ai.py` otomatik tetiklenir; %100 temizlik onaylanmadan video finalize edilmez.

### 14. Sektörel Norm İhlali ve Smash-Cut Desen Kesintisi (Niche-Contrast Pattern Interrupt)
- **Beklenti Kırıcı Kurgu (Expectation Violation):** Sektörün standart monotonluğunu kırmak için ilk 1.5 saniyede veya kriz anlarında beklenmedik `crt_glitch` veya 1.18x smash punch-in uygulanır.
- **Kademeli Döngü Desteği (Cascading Loop Cues):** Senaryodaki pre-drop loop kelimeleri (*"bir şey daha var"*, *"çuvalladıkları yer"*, *"tuzak"*) algılandığında motor otomatik olarak 1.15x punch-in ve `glitch_zap` / `tactile_pop` vuruşu uygular.

---


## 🚀 Hızlı Çalıştırma

```bash
# Otomatik klasör kurgusu
video-edit/.venv/bin/python -m core.viral_engine \
  --folder "projects/{proje_veya_marka_adi}"

# PIP Facecam ile ekran videosu kurgusu
video-edit/.venv/bin/python -m core.viral_engine \
  --folder "projects/{proje}" \
  --framing pip_facecam \
  --pip-source "screen_record.mp4"
```
