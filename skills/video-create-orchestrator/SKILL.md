---
name: video-create-orchestrator
version: 4.0.0
description: |
  Full-Autonomous Smart Master Orchestrator for end-to-end AI marketing and creator video production (v4.0).
  Follows the "Ask Only What's Missing, Own Everything Else" protocol: autonomously orchestrates reference video deconstruction (/video-analyze), multi-part 8-10s prompt + prompts.json + video_config.json compilation (/ai-video-prompt-generator), Stage 2 AI video generation via Antigravity Browser Agent on Google Flow (Omni 1.2 Flash / Veo 3.1 - Lite, zero Veo API bill) OR Higgsfield CLI, automatic clip ingestion (ingest), Dual-Engine Post-Production (Universal Viral Engine v6.4 for talking-head/UGC vs. HyperFrames/Remotion for UI/motion), and mandatory >= 90/100 virality & De-AI auditing (/video-virality-predictor).
  Pauses to ask the user ONLY for genuinely missing inputs (ambiguous brief, required local media/screen recording, one-time Google Flow login/CAPTCHA in the browser pane, or credit-spend confirmation before generation).
  Use when: "create marketing video", "video production workflow", "orchestrate video creation", "yeni video yapalım", "otomatik reels üret", "videoları birleştir", "google flow ile video üret", "gemini omni video kurgusu", "viral video pipeline", "universal video orchestrator", "video pipeline", "otomatik video üretimi", "rakip reels uyarla".
  Directs subskills: /video-analyze, /video-script-architect, /ai-video-prompt-generator, /video-edit, /hyperframes, /video-de-ai, and /video-virality-predictor.
argument-hint: "[status | next | analyze | plan | generate | ingest | check-raw | assemble | audit | run] [--dir <path>] [--url <url>] [--provider google_flow_browser|higgsfield_cli] [--engine auto|viral_engine|hyperframes]"
allowed-tools: Bash, view_file, write_to_file
---

# Video Create Orchestrator v4.0 (Tam Otonom Akıllı Video Üretim Orkestratörü)

Bu skill; referans viral videonun analizinden, çok parçalı senaryo ve prompt derlemesine, **Google Flow (`Omni 1.2 Flash` / `Veo 3.1 - Lite`)** veya **Higgsfield CLI** üzerinden klip üretimine, **Çift Motorlu Post-Prodüksiyon**a (`UniversalViralEngine v6.4` + `HyperFrames`/`Remotion`) ve **$\ge 90/100$ Virallik & De-AI Kalite Kapısı**na kadar tüm yaşam döngüsünü tek merkezden otonom yönetir.

---

## 🧠 1. Temel İlke: "Sadece Eksik Olanı Sor, Geri Kalan Her Şeyi Otonom Yönet"

Ajan yeni bir video isteği aldığında veya yarım kalan bir projeyi devraldığında **önce `orchestrate.py next --dir <proje> --json` çalıştırır** ve duruma göre hareket eder.

### Ajanın Kendi Başına Otonom Karar Vereceği Şeyler (Kullanıcıya Sorma!)
- Kanca arketipi (`contrarian`, `numerical_outcome`, `curiosity_gap`, `pov_realism`), retorik pivot sorusu ve sonsuz döngü köprüsü.
- Parça sayısı (blueprint varsa süresinden otomatik, yoksa 2–4 parça × 8–10s), 150 WPM kelime kalibrasyonu (18–24 kelime/parça) ve fonetik telaffuz çapaları.
- `prompts.md`, makine-okunabilir `prompts.json` ve sıfır hardcoded zaman damgalı `video_config.json` (marka rengi, altyazı vurguları, bağlamsal geçişler, Foley kelime tetikleyicileri, yüz kırıcı kartlar).
- Kurgu motoru seçimi (konuşan karakter/UGC → `UniversalViralEngine`; UI/motion ağırlıklı demo → `HyperFrames` veya React/Expo bileşenleri için `Remotion`).
- İndirilen ham kliplerin `part1.mp4`, `part2.mp4` şeklinde içe alınması (`ingest`), `check-raw`, `assemble`, `De-AI` sterilizasyonu ve `audit` ($\ge 90/100$) döngüsü.
- Skor `< 90` çıkarsa `--tighten-gaps`, altyazı/kanca iyileştirmesi veya kesim ayarıyla **en fazla 2 otonom iyileştirme turu**.

### Kullanıcıdan İstenecek Yalnızca 4 Meşru Durum (Zorunlu İnsan Kapıları)
1. **Eksik Brief / Belirsiz Hedef:** Hangi ürün/konu için video yapılacağı ve temel değer önerisi hiç belirtilmemişse (veya referans video/URL yoksa) tek seferde net ve kısa sorularla iste.
2. **Eksik Gerçek Varlık (Asset):** Kullanıcı `pip_facecam` / `split_vertical` istediyse ve `screen_record.mp4` yoksa; ya da özel marka logosu (`icon.png`) / kişisel referans fotoğraf (`reference_images`) klasörde bulunamadıysa kullanıcıdan sağlamasını iste (bulunamazsa alternatif öner).
3. **Google Flow Oturum / CAPTCHA Devralması:** Antigravity Tarayıcı Ajanı `https://flow.google.com` açtığında `accounts.google.com` girişi veya reCAPTCHA çıkarsa **asla aşmaya çalışma**; hemen dur, kullanıcıdan açık tarayıcı panelinde girişi/doğrulamayı tamamlamasını iste ve onay gelince **aynı açık sekmeden (`send_message`)** devam et.
4. **Kredi Harcama Onayı:** Aşama 2 video üretimine geçmeden önce `prompts.json` özetini, kullanılacak motoru (`Omni 1.2 Flash` / `Veo 3.1 - Lite` / Higgsfield CLI maliyet tahmini) ve parça sayısını 3 satırda özetleyip tek tık onay al (kullanıcı baştan *"sormadan üret"* demediyse).

---

## 🏗️ 2. Tam Otonom 6 Aşamalı Yaşam Döngüsü (End-to-End Autonomous Lifecycle)

```mermaid
flowchart TD
    S0["Aşama 0: Analiz (/video-analyze)<br/>• Yerel MP4, klasör (--batch) veya URL (--url / yt-dlp)<br/>• blueprint.json + META_SYNTHESIS.md"] --> S1["Aşama 1: Planlama & Manifest (orchestrate.py plan)<br/>• prompts.md + makine-okunabilir prompts.json<br/>• Sıfır hardcode video_config.json + pipeline_state.json<br/>• Blueprint ritim/süre mirası (--blueprint)"]
    S1 --> G1{"İnsan Kapısı 1<br/>(Kredi / Plan Onayı)"}
    G1 -->|"Onay"| S2["Aşama 2: AI Video Üretimi (orchestrate.py generate)<br/>• Varsayılan: Google Flow (Antigravity Browser Agent)<br/>  Omni 1.2 Flash | 9:16 | x1 | + MeAvatar / Upload<br/>  (Login/CAPTCHA gerekirse canlı panelde kullanıcı devralır)<br/>• Yedek Tam Otonom: Higgsfield CLI (--dry-run cost -> --execute)"]
    S2 --> S3["Aşama 3: Otomatik İçe Alma & Doğrulama<br/>• orchestrate.py ingest (--from browser_downloads)<br/>• part1.mp4, part2.mp4 otomatik eşleme + check-raw (ffprobe)"]
    S3 --> S4["Aşama 4: Çift Motorlu Kurgu (orchestrate.py assemble)<br/>• Hat 1 (Talking-Head / UGC): UniversalViralEngine v6.4 (/video-edit)<br/>  Whisper + Bağlamsal Geçiş + -50ms Foley + EBU R128 + De-AI<br/>• Hat 2 (UI Demo / Motion Remake): HyperFrames (/hyperframes)<br/>  veya React/Expo bileşenleri için Remotion"]
    S4 --> S5["Aşama 5: Otonom Virallik & Yayın Kapısı (orchestrate.py audit)<br/>• /video-virality-predictor >= 90/100 + De-AI doğrulama<br/>• timeline_check.png + virality_report.json"]
    S5 -->|"Skor < 90 (Max 2 tur)"| S4
    S5 -->|"Skor >= 90"| DONE["✅ Yayına Hazır 9:16 Master Reels"]
```

---

## 🌐 3. Aşama 2 İki Sağlayıcılı Üretim Protokolü (Veo 3.1 API Faturası Olmadan)

### Seçenek A (Varsayılan): Google Flow — Antigravity Browser Agent
Mevcut Google AI Pro/Ultra aboneliğindeki Flow kredilerini ek API ücreti ödemeden kullanır.
1. `python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir <proje> --provider google_flow_browser` çalıştırılır → `<proje>/flow_browser_job.json` üretilir.
2. Antigravity, `browser` alt ajanını (`Model: "flash"`) çağırarak `flow_browser_job.json` içindeki parçaları [references/google-flow-browser-protocol.md](references/google-flow-browser-protocol.md) kural kitabına göre icra eder:
   - **Canlı Doğrulanmış Arayüz (Kasım 2026):** `https://flow.google.com` → giriş gerekiyorsa kullanıcıya devir → `New project` (`"What's new"` modalı çıkarsa sayfayı bir kez yenile) → sağdaki **Agent paneli (`Untitled session`)** → **Agent settings → Video defaults** → Model: **`Omni 1.2 Flash`** (yedek: `Veo 3.1 - Lite`; *not: Omni 1.1 Flash & Veo 3.1 Fast/Quality 5 Aralık'ta kalkıyor*), Oran: **`9:16`**, Çıktı: **`x1`**.
   - **Zorunlu `@` Rol Ayrımı & Sıfır Tekrar Kuralı:** `generate_video_with_references` (Reference-to-Video) üzerinden **`@<SahneRef>`** (ör. `@KARAKTER_VE_ODA_REFERANSI.png`) arka plan oda, eşyalar, kıyafet ve karakter kilidi için seçilir ve **görselde zaten bulunan eşyalar metinde ASLA tekrar tarif edilmez** (çift mikrofon/ikinci klavye önleyici; prompt ~850–950 karakter kompakt tutulur). **`@Me` (`MeAvatar`)** ise **yalnızca ses klonu (`VOICE CLONE ONLY`)** için etiketlenir *(not: `generate_video_with_first_frame` `@Me` ses klonuyla birleştirilemez)*.
   - **Tek-Klip-Per-Tur & Zorunlu Parça Süreklilik Kapısı (`verify-part --camera-lock flexible`):** Tarayıcı alt ajanına tek mesajda **en fazla 1 klip** gönderilir (`max_clips_per_browser_turn = 1`, bağlam kırpılmasını önler). Her parça indikten hemen sonra `orchestrate.py verify-part --clip partN.mp4 --ref <sahne_foto>` + görsel kare + Whisper denetimi yapılır. **Kamera Açısı İstisnası:** Parçalar arasında kamera açısı/yakınlık değişebilir; **ANCAK arka plandaki oda detayları, eşya detayları (aynalama/çift obje yok) ve referans karakter/kıyafet kesinlikle %100 aynı kalmalıdır!** Bu şart sağlanmadan ve kök neden çözülmeden ASLA Part N+1 üretimine geçilmez (birebir sabit kamera açısı gerekirse `--camera-lock strict` kullanılır).
   - **Self-Learning Günlüğü:** Canlı üretimde yakalanan her yeni hata ve kalkan [references/self-learning-log.md](references/self-learning-log.md) dosyasına ve ilgili scriptlere işlenir.
   - İndirilen `.mp4` dosyaları doğrudan `orchestrate.py run --dir <proje> --from <indirme_klasörü>` komutuyla kurgu + denetim hattına aktarılır.

### Seçenek B (Tam Otonom CLI): Higgsfield CLI (`~/.local/bin/higgsfield`)
Tarayıcı beklemeden, başıboş `/goal` kampanyaları veya Kling / Seedance / Speak 2.0 modelleri için:
1. **Zorunlu Maliyet Önizleme:** `orchestrate.py generate --dir <proje> --provider higgsfield_cli --dry-run` (`higgsfield generate cost` ile kredi maliyeti raporlanır).
2. **Onaylı Üretim:** `orchestrate.py generate --dir <proje> --provider higgsfield_cli --execute` (`--wait` ile klipleri doğrudan `part1.mp4`, `part2.mp4` olarak indirir).
*(Not: Higgsfield web arayüzündeki "Unlimited" kampanyaları CLI çağrılarında geçerli değildir; her çağrı plan kredisinden düşer.)*

---

## 🔀 4. Çift Motorlu Kurgu Yönlendirme Politikası

| Video Türü | Seçilecek Motor | Neden? |
| :--- | :--- | :--- |
| Konuşan karakter, AI avatar (Omni 1.2 Flash / Veo), UGC, fake podcast, sokak röportajı | **`UniversalViralEngine v6.4` (`/video-edit`)** | Whisper kelime sınırlarına kilitli Auto-VAD (`<50ms`), `SmartGapCompressor`, `-50ms` Foley pre-roll, EBU R128 (`-14 LUFS`) ve `video-de-ai` ile en yüksek ses-ritim kararlılığı. |
| Mobil uygulama UI vitrini, SaaS ekran demosu, faceless motion, rakip motion grafik uyarlaması | **`HyperFrames` (`/hyperframes`)** *(repo `video-edit/package.json` içinde kurulu)* | Derlemesiz HTML/CSS/GSAP katmanları, 450+ hazır bileşen ve `npx hyperframes diff` ile piksel hassasiyetinde görsel QA. |
| Kendi React / React Native (Expo) uygulamasının gerçek bileşenlerini birebir videoya taşıma | **`Remotion` (`/remotion-best-practices`)** | Uygulamanın gerçek tasarım sistemi ve bileşenlerini doğrudan video karesi olarak render etme gücü. |

> **Ortak Final Kuralı:** Hangi kurgu motoru kullanılırsa kullanılsın final `.mp4` dosyası mutlaka `orchestrate.py audit` (`/video-virality-predictor` $\ge 90/100$) ve yayın ses/safe-zone kapısından geçmeden kullanıcıya teslim edilmez.

---

## 🧭 5. Akıllı Niyet Yönlendirme Tablosu

| Kullanıcı İsteği / Durumu | Otonom Aksiyon & Skill |
| :--- | :--- |
| *"Bu viral Reels'i analiz edip benim uygulamama uyarla"* | `orchestrate.py analyze` (`/video-analyze`) → `orchestrate.py plan --blueprint ...` → `generate` → `run` |
| *"Sıfırdan ürünüm için viral Reels yap"* | Eksik brief varsa 1 kez sor → `plan` → onay sonrası `generate` (Google Flow Browser / Higgsfield) → `run` |
| *"Kaldığımız yerden devam et / ne eksik?"* | `orchestrate.py next --dir <proje> --json` → sadece `missing_user_inputs` varsa sor, yoksa `next_command` icra et |
| *"Kamera karşısında konuşacağım / teleprompter yaz"* | `/video-script-architect` |
| *"Klipleri indirdim / klasöre attım, kurgula ve denetle"* | `orchestrate.py run --dir <proje> [--from ~/Downloads]` |
| *"Ekran kaydı üstünde konuşmacı olsun"* | `video_config.json` → `framing.mode: "pip_facecam"` (`screen_record.mp4` yoksa kullanıcıdan iste) |
| *"Ekranın yarısında video, yarısında uygulama olsun"* | `video_config.json` → `framing.mode: "split_vertical"` (`screen_record.mp4` yoksa kullanıcıdan iste) |
| *"Uygulama arayüzünü motion grafik / HTML ile tanıt"* | `/hyperframes` (veya React/Expo için `/remotion-best-practices`) → `orchestrate.py audit` |

---

## 🛠️ 6. Hızlı Komut Referansı (`orchestrate.py` v4.0)

```bash
# 0. Proje durumu & sıradaki otonom adım (eksik kullanıcı girdisi kontrolü)
python3 skills/video-create-orchestrator/scripts/orchestrate.py next --dir projects/<marka>/<proje> --json

# 1. Referans video analizi (dosya, klasör veya URL)
python3 skills/video-create-orchestrator/scripts/orchestrate.py analyze --input reference-videos/ref.mp4 --output blueprints/ref
python3 skills/video-create-orchestrator/scripts/orchestrate.py analyze --url "https://..." --output blueprints/ref

# 2. Plan + prompts.json + video_config.json derleme (blueprint mirası opsiyonel)
python3 skills/video-create-orchestrator/scripts/orchestrate.py plan \
  --product-name "Masrafo" --product-type mobile_app \
  --value-prop "Yapay zeka destekli harcama ve bütçe takibi" \
  --blueprint blueprints/ref/blueprint.json \
  --provider google_flow_browser --flow-model "Omni 1.2 Flash" --flow-ingredient "MeAvatar"

# 3a. Aşama 2 — Google Flow Browser Agent iş paketi üret
python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir projects/masrafo/masrafo_video-1 --provider google_flow_browser

# 3b. Aşama 2 — Higgsfield CLI (önce maliyet tahmini, onay sonrası --execute)
python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir projects/masrafo/masrafo_video-1 --provider higgsfield_cli --dry-run
python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir projects/masrafo/masrafo_video-1 --provider higgsfield_cli --execute

# 4. İndirilen klipleri al + doğrula + kurgula + >=90 virallik denetimi (Tek Komut)
python3 skills/video-create-orchestrator/scripts/orchestrate.py run --dir projects/masrafo/masrafo_video-1 --from ~/Downloads
```

---

## 📋 7. Alt Skill ve Kalite Sözleşmeleri (Değişmez Kurallar)

1. **`video-script-architect` (v1.2):** Üretim öncesi **7 Altın Kanca & Metin Kapısı** (`generate_script.py --audit-script`): ilk 2 saniyede sıfır teknik jargon (`/komut`, `API`, `CLI`, `repo` yasak), önleyici dürüstlük (`"ekstra para harcamadan"`), doğal konuşma dili, **Arzu Odaklı CTA kelimesi** (`REELS` > `REPO`/`FLOW`), parça başı `18–20` kelime + hece takas denkliği, HUD aynalaması ve semantik sonsuz döngü dilbilgisi (`Böylece--` / `Çünkü--`).
2. **`ai-video-prompt-generator` (v2.9):** Her parça 8–10s (`Omni 1.2 Flash` = 8.04s), 18–20 kelime (150–155 WPM), ilk 2s sıfır jargon & telaffuz koruması, 00:00 Zero Dead Air, Part 1 sonu retorik pivot köprüsü, `prompts.json` + `prompts.md` eş zamanlı üretimi.
3. **`video-edit` (Universal Viral Engine v6.4):** **Sıfır Hardcoding Yasası** (tüm trim ve kesimler Whisper + Auto-VAD ile dinamik hesaplanır), kutusuz süzülen altyazı (`4px` stroke + yumuşak gölge), `-50ms` Foley pre-roll, `-19 dBFS` SFX tavanı, EBU R128 (`-14.0 LUFS`, `TP <= -1.5 dBFS`), hece ortası kesim yasağı, sıfır yüz kapanması ($X: 370\text{–}680$), varsayılan `De-AI` sterilizasyonu.
4. **`video-virality-predictor` (v2.7):** Kompozit virallik skoru $\ge 90/100$, konuşma başlangıcı $\le 50\text{ms}$, güvenli alan ihlali $= 0$, 38 noktalı retansiyon + İlk 2s Jargon & Mekanizma CTA denetimi.
5. **Google Flow Tarayıcı Kural Kitabı:** Detaylı canlı doğrulanmış adımlar için [references/google-flow-browser-protocol.md](references/google-flow-browser-protocol.md) ve aşama matrisi için [references/workflow-orchestration-matrix.md](references/workflow-orchestration-matrix.md) dosyalarına başvurun.
