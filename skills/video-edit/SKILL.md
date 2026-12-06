---
name: video-edit
version: 6.7.0
description: |
  Universal Autonomous AI Video Editing & Viral Post-Production Studio (v6.7 + 3-Layer Multi-Niche Sound Director + De-AI v3.2). Decoupled from specific brands to edit ANY video (SaaS, E-commerce, Mobile Apps, Finance, Health, Lifestyle, Real Estate, Talking Heads, Creators, Podcasts). STRICTLY SPEECH-DRIVEN & AGENT-SOVEREIGN: 100% creative control to Antigravity and Claude Code via video_config.json & sound_plan.json.
  Features:
  - Contextual Transition Engine: Automatically selects transitions via Whisper sentiment (Crisis/Trap -> CRT TV Glitch with scanlines; Solution/AI -> Anamorphic Light Leak; Emphasis/Cadence -> Clean Snap Cut; Scene Pivot -> Whip-Pan).
  - Universal Multi-Dimensional Framing: Circular PIP Facecam (320x320 antialiased with brand neon glow ring) and 50/50 Vertical/Horizontal Split-Screen with 4px neon divider.
  - 3-Layer Sound Director & Audio Bed Engine (`video-edit/core/audio_bed_engine.py` v2.2 + `assets/audio/audio_catalog.json`): Layer 1 Agent-Sovereign `<project>/sound_plan.json` (`--plan`), Layer 2 Niche-Aware Anti-Spam Fallback (`--auto-plan`, 12 universal team niches), Layer 3 On-Demand Studio Expansion (`assets/audio/`). Includes 5 studio-grade commercial-safe music beds (`neffex_free_me`, `psychology_slow`, `romantic_warm`, `mystery_suspense`, `luxury_chill`, plus `none`), vocal pocket EQ, dynamic LUFS calibration, smooth cosine breath dips, waveform-verified `align="peak"`/`align="end"` 48kHz Studio SFX (20 WAVs), and automatic CC-BY attribution surfacing.
  - Skip-Rate Killer Opening Contract: 0.00–2.16s Single Vertical Focal Stack (Upper-Center Visual Proof + Native Curiosity Headline Pill + 1–3w Chest Captions), Banner-Blindness Top-Ribbon Hide, Anti-Cheap-Zoom Cap (<= 3/30s), Visual Attention Guides.
  - EBU R128 (-14.0 LUFS) Broadcast Mastering & Auto-VAD Zero Dead Air (<50ms).
  Use when: "edit video", "kurgula", "video edit", "montaj yap", "reels oluştur", "viral kurgu", "viral video standartları", "burn subtitles", "apply safe zones", "jump cut ekle", "cta ekle", "sound design ekle", "zero dead air", "auto edit", "otomatik kurgu", "universal edit", "video kurgu motoru".
argument-hint: "[--input <file.mp4>] [--folder <dir>] [--config <manifest.json>] [--brand <name>] [--color <hex>] [--framing <standard|pip_facecam|split_vertical>] [--pip-source <screen.mp4>]"
allowed-tools: Bash, view_file, write_to_file
---

# Video Edit Skill (Universal Autonomous AI Viral Post-Production Studio v6.7)

`video-edit`, tek bir ham video dosyasını (`--input`) veya çok parçalı çekim klasörünü (`--folder`) alıp hiçbir manuel müdahale veya harici montaj programı gerektirmeden profesyonel bir viral videoya dönüştüren **evrensel ve marka-bağımsız** otonom kurgu motorudur.

E-ticaret, mobil uygulama, SaaS, podcast, eğitim veya otomotiv fark etmeksizin; **Whisper Transkript Odaklı Semantik Kurgu (`SemanticDirector.plan_universal`)**, **Bağlamsal Geçiş Motoru (CRT Glitch / Light Leak / Clean Snap / Whip-Pan)**, **Çok Boyutlu Dairesel PIP ve Bölünmüş Ekran Çerçeveleme Motoru (`UniversalFramingEngine`)**, **-50ms İşitsel Pre-Roll & 48kHz Gerçek Stüdyo Foley Kütüphanesi**, **Dengeli Güvenli Alan Tipografisi (`wrap_text_balanced`)**, **EBU R128 (-14 LUFS) Yayın Standardı**, **Auto-VAD Sıfır Ölü Hava (<50ms)** ve **Çift Parçalı Akıllı Boşluk Sıkıştırma (`SmartGapCompressor`)** uygulayarak **90+ virallik skoru** garantiler.

> **Kullanıcı profili:** `/video-create-goal` çalıştırıldıysa repo kökündeki git dışı `workspace/profile/active-editing-profile.md` dosyasını (ve `workspace/profile/workspace_profile.json`) önce oku; marka, dil ve CTA varsayılanları oradadır. Bu dosyalar kullanıcıya özeldir: içeriklerini `skills/` altına kopyalama.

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
> 5. **Sonsuz Döngü (Loop) & 00:00 Vokal-Koruyucu Ses Yasası (Zero-Obstruction Loop & Sub-Hit Mandate — v6.6):** Video sentaktik bir sonsuz döngü kurgusu içeriyorsa (`loop.type: "syntactic_hook"`), 00:00 anına **hiçbir** giriş sesi veya açılış flaşı eklenmez — döngü tek bir cümle gibi engelsiz akar. Sonsuz döngü olmayan bağımsız kurgularda ise konuşmacı ilk 0.35s içinde başlasa dahi orta/üst frekanslı maskeleyici `whoosh`/flaş **YASAK**, ancak yalnızca düşük geçişli (`<= 240Hz`, `0.32s`, `-16 dBFS`) **`hook_sub_hit.wav`** alt-bas vurumu kullanılarak vokal anlaşılırlığı bozulmadan `00:00` işitsel başparmak durdurma sağlanabilir; tam gövdeli `cinema_boom_impact.wav` ise büyük görsel ifşa/B-Roll kırılımlarına saklanır.

---

## 🏗️ Kurgu Formatları & Seçim Yönlendirmesi (`/video-edit-type-decide`)

Bu skill kurgu motorunu (`UniversalViralEngine` / `HyperFrames` / `Hybrid`) uygular; **hangi edit tipinin ne olduğu, ne zaman seçileceği ve format-özel tasarım kuralları** artık tek hakikat kaynağı olarak [`/video-edit-type-decide`](../video-edit-type-decide/SKILL.md) altında tutulur (`references/edit_styles.json`). Kurguya başlamadan önce **yalnızca aktif `edit_style` dosyasına** bak:
- `talking_head_hud` · `talking_head_pip` · `faceless_motion` · `hybrid_talking_head_motion` · `threejs_diorama` → [`../video-edit-type-decide/references/formats/`](../video-edit-type-decide/references/formats)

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

### 4. 3 Katmanlı Evrensel Stüdyo Ses Yönetmenliği, 29 Gerçek Stüdyo Foley SFX & 5 Ticari-Güvenli Müzik (`assets/audio/` + `audio_bed_engine.py` v2.3)
Farklı ekip üyeleri tamamen farklı nişlerde (AI/SaaS, Psikoloji/Felsefe, İlişki/Çiftler, Finans/Gizem, Lüks/Yaşam, E-Ticaret, Kişisel Marka, Eğitim, Podcast) video ürettiği için ses tasarımı **asla tek tip kör otomasyona bırakılmaz**; tüm ses varlıkları Mac & Windows uyumlu tek hakikat kaynağı olarak üst seviye **`assets/audio/`** klasöründe tutulur (sıfır symlink) ve 3 katmanlı hiyerarşi uygulanır:

1. **Katman 1 (Varsayılan — Ajan Yönetmenliği / Agent-Sovereign):**
   - Antigravity / Claude, kurguya başlamadan önce `python3 video-edit/core/audio_bed_engine.py --list-catalog` (SSOT: `assets/audio/audio_catalog.json`) ile eldeki tüm **29 gerçek stüdyo SFX** ve 5 stüdyo müzik yatağını + lisans/atıf durumlarını görür.
   - Videonun konusuna, duygusuna, nişine ve Whisper kelime zaman damgalarına (`aroll_words.json`) bakarak proje klasörüne özel **`<proje>/sound_plan.json`** yazar ve `audio_bed_engine.py --plan <proje>/sound_plan.json` ile miksler.
   - **SFX Anti-Spam & Anlamsal Temizlik Yasası:** 30 saniyelik konuşma videosunda **ideal tavan `6–9` temiz SFX**'tir (maks `10`); aynı kart/öğe için çıkış+uçuş+iniş şeklinde 3 efekt yığılmaz (kart başına tek imza ses), ardışık non-riser efektler arası **`>= 0.95s`** boşluk bırakılır (`qa_audit.anti_spam_warnings` ile otomatik denetlenir), para dışı konularda `coin_clink` / `cash_chime` kullanılmaz ve **kesmelere fuzuli `#cut-beat-glaze` beyaz flaşı konmaz**.
   - *Nişe Göre Doğru Ton Örneği:* AI/SaaS/lansman/challenge'ta **`neffex_free_me`** (doğal Chorus Drop, yapay sessizlik kesintisi yok) + `hook_sub_hit` + `cinema_boom_impact` + `keyboard_type` / `ui_click`; psikoloji/felsefede **`psychology_slow`** (*Scott Buckley — The Long Dark*) + `whoosh_soft` + `sub_bass_50hz` + `heartbeat_pulse` (agresif boom/glitch YOK); ilişki/çiftler/aile/kişisel hikâyede **`romantic_warm`** (*Scott Buckley — Moonlight*) + `whoosh_soft` + `tactile_pop`; finans/gizem/uyarı/belgeselde **`mystery_suspense`** (*Scott Buckley — Sanctuary*) + `error_tone_soft` + `cash_chime` + `clock_tick`; lüks/estetik/yaşam/sakin eğitimde **`luxury_chill`** (*Liborio Conti — Mellow*) + `whoosh_soft` + `ui_click_soft` + `card_flip`; samimi podcast/UGC'de **`none`** (kuru ses + cerrahi foley).
2. **Katman 2 (1-Tık Otonom Fallback — `--auto-plan`):**
   - Özel `sound_plan.json` yazmadan doğrudan tek komutla çalıştırmak isteyenler için `audio_bed_engine.py --auto-plan --words aroll_words.json --cuts "2.16,8.24,16.54" --niche <niche>` devreye girer (`12` hazır evrensel `niche_profiles`, anti-spam `>=1.15s` bekleme süresi, maksimum 1 yumuşak kosinüs müzikal nefes ve kelime bazlı foley eşlemesi).
3. **Katman 3 (Sınırsız Ekip Genişlemesi — `assets/audio/`):**
   - Özel bir konsept (`kahve/mutfak`, `motor`, `klasik keman` vb.) katalogda olmayan bir müzik/foley gerektiriyorsa herhangi bir ticari-güvenli gerçek kayıt (Mixkit Free SFX / Pixabay Content License / CC-BY 4.0) `.mp3`/`.wav` olarak `assets/audio/music/` veya `assets/audio/sfx/` içine eklenir (`48kHz stereo`, `<=12.2kHz` 8-pole lowpass — sentetik beyaz-gürültü/sinüs üretimi YASAK), `assets/audio/audio_catalog.json` + `assets/audio/LICENSE_AND_CREDITS.md` güncellenir; tüm ekip sonraki videolarda doğrudan kullanır. *(Uyarı: Ticari kısıtlı ücretsiz siteler — ör. `freetouse.com` ücretsiz katmanı — veya ucuz synth stock döngüler YASAKTIR.)*

- **Hazır 48kHz Dalga-Formu & Kulak Doğrulanmış Gerçek Stüdyo SFX Kataloğu (`assets/audio/sfx/` — 29 WAV, 0 klip, 0 sentetik gürültü):**
  - *Kanca, Gerilim & Darbe:* `hook_sub_hit` (`0.40s <=220Hz`), `tonal_riser_short` (`1.94s align=end`), `tonal_riser_long` (`3.51s align=end`), `cinema_boom_impact` (`2.25s align=peak @0.13s`), `sub_bass_50hz` (`0.85s` organik bass), `stamp_thud` (`0.36s` fiziksel mühür/damga).
  - *Geçişler (`align=peak`):* `whoosh_deep_impact` (`1.75s peak@0.42s`), `whoosh_cinematic_short` (`0.57s peak@0.16s`), `whoosh_fast` (`0.37s` gerçek hava geçişi), `whoosh_soft` (`0.78s` yumuşak hava geçişi), `tape_rewind` (`0.95s` mit kırma/geri sarma).
  - *UI, Bildirim & Etkileşim:* `attention_pop` (`0.09s` tek temiz pop), `tactile_pop` (`0.30s` organik pop), `ui_click` (`0.19s` mekanik fare/buton tıkı), `ui_click_soft` (`0.13s` yumuşak tuş/UI dokunuşu), `notification_ping` (`1.02s` DM/WhatsApp/yorum), `keyboard_type` (`0.61s` prompt/chat), `error_tone_soft` (`0.25s` kırmızı bayrak/hata tonu).
  - *Evrensel Konsept Foley:* `shutter_slr` (`0.16s` gerçek mekanik DSLR deklanşör), `card_flip` (`0.31s` sayfa/kart çevirme), `paper_rustle` (`0.46s` gerçek kağıt kayması), `clock_tick` (`0.54s` mekanik saat/süre tiki), `marker_draw` (`0.65s` kalem/alt çizgi çizimi), `heartbeat_pulse` (`0.51s` gerçek kalp atışı), `glitch_zap` (`0.42s` dokulu dijital glitch), `success_chime` (`1.05s` sıcak stüdyo çanı), `sparkle_reveal` (`1.15s` parlama/dönüşüm), `cash_chime` (`1.10s` yalnızca finans/kazanç), `coin_clink` (`0.68s` yalnızca para/kredi).
- **Hazır 5 Stüdyo-Kalite Ticari-Güvenli Müzik Yatağı (`assets/audio/music/` — 192kbps 48kHz stereo MP3):**
  - **`neffex_free_me`** (*NEFFEX — Free Me Instrumental*, Copyright Free / YouTube Audio Library, `start_s=19.45` → `24.76s` doğal Chorus Drop; atıf opsiyonel)
  - **`psychology_slow`** (*Scott Buckley — The Long Dark*, CC-BY 4.0 — 1 satır atıf otomatik raporlanır)
  - **`romantic_warm`** (*Scott Buckley — Moonlight*, CC-BY 4.0 — 1 satır atıf otomatik raporlanır)
  - **`mystery_suspense`** (*Scott Buckley — Sanctuary*, CC-BY 4.0 — 1 satır atıf otomatik raporlanır)
  - **`luxury_chill`** (*Liborio Conti — Mellow*, %100 Ticari Telifsiz — atıf gerekmez)
  - **`none`** *(Kuru Ses + Cerrahi Foley)*
- **Lineer Broadcast Mastering, Aktif-RMS SFX Dengesi & Dahili QA:** `audio_bed_engine.py`, her SFX'i algısal **aktif-RMS + güvenli tepe tavanı** (`crest` telafisi `±4.5 dB`) ile dengeleyerek tık/deklanşör ile tonlu efektler arasındaki 8–12 dB ses uçurumunu yok eder; `2400Hz -3.5dB` vokal cebi EQ + dinamik gerçek-LUFS müzik kalibrasyonu + yavaş `-1.8 dB / 360ms` tutkal ducking + lineer `-14.0 LUFS` mastering + `lowpass=12200` (De-AI ultrasonik koruma) + lineer `alimiter` (`-1.5 dBFS`, `0` klip) + dahili `qa_audit` (`cutoff_warnings` + `anti_spam_warnings`) uygular; CC-BY 4.0 parçalarda `music_attribution` satırını JSON çıktısında otomatik sunar. `MasterPostProcessor` zaten ultrasonik-temiz master sesi `-c:a copy` ile bozmadan korur.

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

### 13. Otomatik De-AI v3.2 & Karşı Adli Bilişim / Gerçek Sinyal Kapısı (`MasterPostProcessor` + `UniversalViralEngine`)
- **Varsayılan Olarak Aktif (Mod A & Mod B):** `--creator` (Mod A: Sıfır Yüz Kapanması, `enable_face_break=False`) dahil tüm modlarda De-AI v3.2 devrededir.
- **Kriptografik & Bitstream Sıfırlama (`BITEXACT_CLEAN_FLAGS`):** Hem parça budama/birleştirme (`UniversalGapCompressor`, `step_1`) hem final render (`step_4`) adımlarında `-map_metadata -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact -bsf:v filter_units=remove_types=6` uygulanarak C2PA, XMP, SynthID, `Google Inc.`, `Lavf`/`Lavc` ve SEI NAL Type 6 izleri baş+kuyruk baytlarında sıfırlanır.
- **Çift Kollu Alt-Piksel Harmonik Salınım & HUD-Öncesi Kamera CMOS Greni:** Hem `1.00x` (`[v_norm]`) hem `1.22x` (`[v_zoom]`) şotlarında kesintisiz `1*sin/cos` alt-piksel Lanczos kaydırması uygulanır; kalibre S-Curve + `unsharp=5:5:0.5` + `noise=alls=6:allf=t+u` (`-crf 14`) zoom sonrasında ve **Broadcast Header / Altyazı katmanları bindirilmeden hemen önce** uygulanarak HUD tipografisi %100 jilet keskinliğinde korunur (`cmos_hp_std >= 0.85`).
- **Üçlü Kaskad Ultrasonik Kesici & Biyometrik `<= 2.55s` Şot Kilidi:** Diyalog kanalına tek geçişte `LAYER5_VOCODER_AF` (`highpass=75` + `3x lowpass 12.2/12.8/13.5kHz` + `aecho=38ms`) ve SFX miksi sonrasında `LAYER5_ULTRASONIC_LP` uygulanır (`>=13.5 kHz <= 0.00010`); `SemanticSpeechDirector` ve `enforce_biometric_viral_shots` tüm şotları `<= 2.55s` (`< 2.80s` kapısı) altında tutup ardışık ölçekleri otomatik değiştirir.
- **Zorunlu Kalite Kapısı (`step_7`):** Her render sonunda `audit_forensics` + `audit_signals` otomatik koşar; konteyner veya sinyal eşiği şaşarsa `DeAIVerificationError` fırlatılır.

### 14. Sektörel Norm İhlali ve Smash-Cut Desen Kesintisi (Niche-Contrast Pattern Interrupt)
- **Beklenti Kırıcı Kurgu (Expectation Violation):** Sektörün standart monotonluğunu kırmak için ilk 1.5 saniyede veya kriz anlarında beklenmedik `crt_glitch` veya 1.18x smash punch-in uygulanır.
- **Kademeli Döngü Desteği (Cascading Loop Cues):** Senaryodaki pre-drop loop kelimeleri (*"bir şey daha var"*, *"çuvalladıkları yer"*, *"tuzak"*) algılandığında motor otomatik olarak 1.15x punch-in ve `glitch_zap` / `tactile_pop` vuruşu uygular.

### 15. HyperFrames "Tactile Paper-Cut Collage" & 3D WebGL Ortak Motor Kalkanları (`faceless_motion` / `hybrid_talking_head_motion` / `threejs_diorama`)
- **Format-Özel Kurallar:** `faceless_motion` ([`faceless-motion.md`](../video-edit-type-decide/references/formats/faceless-motion.md)), `hybrid_talking_head_motion` ([`hybrid-talking-head-motion.md`](../video-edit-type-decide/references/formats/hybrid-talking-head-motion.md)) ve `threejs_diorama` ([`threejs-diorama.md`](../video-edit-type-decide/references/formats/threejs-diorama.md)) uygulama detayları yalnızca aktif format seçildiğinde **`/video-edit-type-decide`** üzerinden okunur.
- **Ortak İnvaryantlar:** Ardışık sahneler aynı 3-kutu SaaS şablonunu tekrarlayamaz; arka plan kağıdı **asla `scaleX(-1)` ile aynalanmaz** (`6fps ±4px`, loop uçlarında `(0,0)`), sticker titreşimi yalnız CSS `element.style.rotate` kullanır, kesikli izler `<mask>` + `path.getPointAtLength` ile sürülür, tam-kanvas `mix-blend-mode` yasaktır ve boş disk `< 10 GB` olduğunda `--low-memory-mode` + `MasterPostProcessor.finalize(..., media_type=MediaType.SYNTHETIC_AI, crf=19, preset="medium")` zorunludur (`~35–55 MB`). Teslim öncesi `16/17` kilit kare tek contact-sheet üzerinde sıfır çakışma açısından doğrulanır.

### 16. Google AI Studio / Gemini 3.8 Flash TTS Seslendirme (`video-edit/tools/voiceover.py`)
- Dış ses gerektiğinde (özellikle `faceless_motion` ve çift sesli `threejs_diorama`) `video-edit/tools/voiceover.py` üzerinden `POST /v1beta/interactions` (`model: "gemini-3.8-flash-tts"`) kullanılır. **Ses klonlama zorunlu değildir:**
  - **Hazır AI Studio Stüdyo Sesleri (Yalnızca `GEMINI_API_KEY` yeterli):** Kullanıcı Antigravity ile konuşarak ton/cinsiyete göre hazır ses seçebilir (`--list-voices --voice-type curated` veya `--voice-type prebuilt --lang tr-TR` / `--core-only`; ör. `puck`, `fenrir`, `charon`, `laomedeia`, `kore`, `tr-tr-tutor-1`, `tr-tr-storyteller-1`) ve `--voice-id <ad>` + `--style "..."` ile doğrudan stüdyo WAV üretebilir.
  - **Opsiyonel Ses Klonlama (`Voice Replication`):** Kendi sesini kullanmak isteyen ekip üyeleri AI Studio veya `--create-voice` ile klonlayıp aynı projenin `GEMINI_API_KEY` + `GEMINI_VOICE_ID=voice_...` çiftini `.env` içine yazar (`--list-voices --voice-type replicated` ile proje eşleşmesi doğrulanır).
- `.env` kesinlikle `.gitignore` altında tutulur ve üretilen ses her zaman Auto-VAD + Whisper + `-14.0 LUFS` miks hattından geçirilir.

### 17. Skip-Rate Kırıcı 0–2.5s Tek Dikey Odak Sütunu, Ucuz Zoom Tavanı & Görsel Dikkat Rehberleri (v6.6)
- **Banner-Blindness Kalkanı (`0.00–2.16s`):** İlk `2.16` saniyede üst seri/marka şeridi (`#top-ribbon`) GİZLİ tutulur (soğuk bağlam gerektiren `tier_list_sorting_hud` hariç). İzleyici "reklam/kurs afişi" refleksiyle `0.4s`'te kaydırmaz.
- **Tek Dikey Odak Sütunu (Single Vertical Focal Stack):** `0.00s` karesinde konuşmacının başı üstündeki boş duvar yerine üst-ortaya (`Y: 162..498px, X: 140..940px`) canlı görsel kanıt/grafik + hemen altına (`Y: 508..576px`) 3–6 kelimelik natif merak başlık hapı + göğüs hizasına (`Y: 950..1070px`) `1–3` kelimelik hızlı altyazı yığılır; göz tek dar eksende kilitlenir.
- **Ucuz Zoom Spam Yasağı (Anti-Cheap-Zoom Cap):** 30 saniyede en fazla **2–3 kasıtlı push-in** yapılır; amaçsız sürekli `1.00x ↔ 1.18x` sallanma yerine sakin doğal A-Roll kadrajı + güçlü B-Roll kesmeleri ve görsel kanıtlar kullanılır.
- **Görsel Dikkat Rehberi (Visual Attention Guide):** Kalabalık B-Roll kartlarında ve arayüz ekranlarında animasyonlu SVG yönlendirme okları (`arrow`), vurgu çerçeveleri (`highlight glow`) veya arka plan soluklaştırma ile izleyicinin gözü tek bir odak noktasına çekilir.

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
