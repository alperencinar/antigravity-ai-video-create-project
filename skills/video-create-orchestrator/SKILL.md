---
name: video-create-orchestrator
version: 4.4.0
description: |
  Full-Autonomous Smart Master Orchestrator for end-to-end AI marketing and creator video production (v4.4 + Skip-Rate <%35 & 3-Layer Sound Director).
  Follows the "Ask Only What's Missing, Own Everything Else" protocol: autonomously orchestrates reference video deconstruction (/video-analyze), multi-part 8-10s prompt + prompts.json + video_config.json compilation (/ai-video-prompt-generator), Stage 2 AI video generation via Antigravity Browser Agent on Google Flow (Omni 1.2 Flash / Veo 3.1 - Lite, zero Veo API bill) OR Higgsfield CLI, automatic clip ingestion (ingest), Multi-Format Post-Production Routing (`talking_head_hud`, `talking_head_pip`, `faceless_motion`, `hybrid_talking_head_motion`, `threejs_diorama` across Universal Viral Engine & HyperFrames WebGL2/Paper-Cut), mandatory >= 90/100 virality & De-AI auditing (/video-virality-predictor), and Closed-Loop Self-Learning (`guardrails.json`, `runs.jsonl` telemetry, `learn`/`lint`/`repair-prompt`, post-publish `log-metrics` + Bayesian `calibrate`).
  Pauses to ask the user ONLY for genuinely missing inputs (ambiguous brief, required local media/screen recording, one-time Google Flow login/CAPTCHA in the browser pane, credit-spend confirmation before generation, or likeness consent before a real person's face/look is uploaded).
  Use when: "create marketing video", "video production workflow", "orchestrate video creation", "yeni video yapalım", "otomatik reels üret", "videoları birleştir", "google flow ile video üret", "gemini omni video kurgusu", "viral video pipeline", "universal video orchestrator", "video pipeline", "otomatik video üretimi", "rakip reels uyarla", "faceless motion", "hibrit kurgu", "3d diorama", "self learning", "kalibrasyon", "performans kaydet".
  Directs subskills: /video-analyze, /video-edit-type-decide, /video-script-architect, /ai-video-prompt-generator, /video-edit, /hyperframes, /video-de-ai, and /video-virality-predictor.
argument-hint: "[status | next | analyze | plan | generate | ingest | verify-part | consent | check-raw | assemble | audit | run | learn | lint | repair-prompt | log-metrics | calibrate | telemetry] [--dir <path>] [--edit-style auto|talking_head_hud|talking_head_pip|faceless_motion|hybrid_talking_head_motion|threejs_diorama]"
allowed-tools: Bash, view_file, write_to_file
---

# Video Create Orchestrator v4.4 (Tam Otonom Akıllı & Self-Learning Video Üretim Orkestratörü)

Bu skill; referans viral videonun analizinden, format kararına (`/video-edit-type-decide`), çok parçalı senaryo ve prompt derlemesine, **Google Flow (`Omni 1.2 Flash` / `Veo 3.1 - Lite`)** veya **Higgsfield CLI** üzerinden klip üretimine, **Çok Motorlu Post-Prodüksiyon**a (`UniversalViralEngine` + `HyperFrames`/`Hybrid`/`Remotion`) ve **$\ge 90/100$ Virallik & De-AI Kalite Kapısı**na kadar tüm yaşam döngüsünü tek merkezden otonom yönetir.

> **Kullanıcı profili:** `/video-create-goal` çalıştırıldıysa repo kökündeki git dışı `workspace/profile/active-workspace-profile.md` dosyasını (ve `workspace/profile/workspace_profile.json`) önce oku; marka, dil ve CTA varsayılanları oradadır. Bu dosyalar kullanıcıya özeldir: içeriklerini `skills/` altına kopyalama.

---

## 🧠 1. Temel İlke: "Sadece Eksik Olanı Sor, Geri Kalan Her Şeyi Otonom Yönet"

Ajan yeni bir video isteği aldığında veya yarım kalan bir projeyi devraldığında **önce `orchestrate.py next --dir <proje> --json` çalıştırır** ve duruma göre hareket eder.

### Ajanın Kendi Başına Otonom Karar Vereceği Şeyler (Kullanıcıya Sorma!)
- Kanca arketipi (`contrarian`, `numerical_outcome`, `curiosity_gap`, `pov_realism`), retorik pivot sorusu ve sonsuz döngü köprüsü.
- Parça sayısı (blueprint varsa süresinden otomatik **1–12 parça**, yoksa 2 parça × 8–10s), 150 WPM kelime kalibrasyonu (16–20 kelime/parça, üst sınır 21) ve fonetik telaffuz çapaları.
- Gerçek kamera çekimleri (`--source-mode real_camera`, tek parça `raw_talk.mp4`), kapanış modu (`--closing-mode loop|clean_cta`) ve görsel preset yönlendirmesi (`--visual-preset split_graphic_talking_head`, `framing.mode: split_graphic_bottom`).
- `prompts.md`, makine-okunabilir `prompts.json`, sıfır hardcoded zaman damgalı `video_config.json` ve videonun niş/duygusuna özel **`sound_plan.json`** (`assets/audio/audio_catalog.json` + `audio_bed_engine.py --list-catalog` üzerinden Katman 1 Ajan Ses Yönetmenliği — 5 ticari-güvenli stüdyo müzik yatağı + 20 48kHz SFX; eksik özel sesler için `assets/audio/`'ya on-demand genişleme; toplu/hızlı koşularda `--auto-plan` yedeği).
- Kurgu motoru seçimi (konuşan karakter/UGC → `UniversalViralEngine`; UI/motion ağırlıklı demo → `HyperFrames` veya React/Expo bileşenleri için `Remotion`).
- İndirilen ham kliplerin `part1.mp4`, `part2.mp4` şeklinde içe alınması (`ingest`), `check-raw`, `assemble`, `De-AI` sterilizasyonu ve `audit` ($\ge 90/100$) döngüsü.
- Skor `< 90` çıkarsa `--tighten-gaps`, altyazı/kanca iyileştirmesi veya kesim ayarıyla **en fazla 2 otonom iyileştirme turu**.

### Kullanıcıdan İstenecek Yalnızca 5 Meşru Durum (Zorunlu İnsan Kapıları)
1. **Eksik Brief / Belirsiz Hedef:** Hangi ürün/konu için video yapılacağı ve temel değer önerisi hiç belirtilmemişse (veya referans video/URL yoksa) tek seferde net ve kısa sorularla iste.
2. **Eksik Gerçek Varlık (Asset):** Kullanıcı `pip_facecam` / `split_vertical` istediyse ve `screen_record.mp4` yoksa; ya da özel marka logosu (`icon.png`) / kişisel referans fotoğraf (`reference_images`) klasörde bulunamadıysa kullanıcıdan sağlamasını iste (bulunamazsa alternatif öner).
3. **Google Flow Oturum / CAPTCHA Devralması:** Antigravity Tarayıcı Ajanı `https://flow.google.com` açtığında `accounts.google.com` girişi veya reCAPTCHA çıkarsa **asla aşmaya çalışma**; hemen dur, kullanıcıdan açık tarayıcı panelinde girişi/doğrulamayı tamamlamasını iste ve onay gelince **aynı açık sekmeden (`send_message`)** devam et.
4. **Kredi Harcama Onayı:** Aşama 2 video üretimine geçmeden önce `prompts.json` özetini, kullanılacak motoru (`Omni 1.2 Flash` / `Veo 3.1 - Lite` / Higgsfield CLI maliyet tahmini) ve parça sayısını 3 satırda özetleyip tek tık onay al (kullanıcı baştan *"sormadan üret"* demediyse).
5. **Kişilik Hakkı (Yüz/Görünüm) Onayı — SEC-8:** Plan `scene_ref`, `reference_images`, Flow ingredient veya `@Me` avatarı kullanıyorsa `next` aşamayı `NEEDS_USER_INPUT` / `ask_user_for_likeness_consent` olarak döndürür; `generate` ve `verify-part --vision on` onay kaydı olmadan `exit 2` ile durur (`--vision auto` Gemini'ye hiçbir kare yüklemeden yalnızca yerel OpenCV denetimi yapar). Ses klonundaki onay deseninin aynısıdır:
   - Kullanıcıya `consent` komutunun yazdırdığı onay cümlesini göster ve kimin göründüğünü sor (kendisi → `self`; başka biri → `third_party` + imzalı onay belgesi `--evidence` + bitiş tarihi `--expires`; gerçek kişi değil → `synthetic`).
   - **`--confirm` bayrağını yalnızca kullanıcı sohbette açıkça kabul ettikten sonra ver; onayı asla varsayma veya kendin üretme.** Kayıt git dışı `<proje veya marka>/consent/likeness.json` dosyasına yazılır, iki üst klasöre kadar geçerlidir ve `consent --revoke` ile geri çekilir.

---

## 🏗️ 2. Tam Otonom 6 Aşamalı Yaşam Döngüsü (End-to-End Autonomous Lifecycle)

```mermaid
flowchart TD
    S0["Aşama 0: Analiz (/video-analyze)<br/>• Yerel MP4, klasör (--batch) veya URL (--url / yt-dlp)<br/>• blueprint.json + META_SYNTHESIS.md"] --> S1["Aşama 1: Planlama & Manifest (orchestrate.py plan)<br/>• prompts.md + makine-okunabilir prompts.json<br/>• Sıfır hardcode video_config.json + pipeline_state.json<br/>• Blueprint ritim/süre mirası (--blueprint)"]
    S1 --> G1{"İnsan Kapısı 1<br/>(Kredi / Plan Onayı +<br/>Kişilik Hakkı Onayı)"}
    G1 -->|"Onay"| S2["Aşama 2: AI Video Üretimi (orchestrate.py generate)<br/>• Varsayılan: Google Flow (Antigravity Browser Agent)<br/>  Omni 1.2 Flash | 9:16 | x1 | + MeAvatar / Upload<br/>  (Login/CAPTCHA gerekirse canlı panelde kullanıcı devralır)<br/>• Yedek Tam Otonom: Higgsfield CLI (--dry-run cost -> --execute)"]
    S2 --> S3["Aşama 3: Otomatik İçe Alma & Doğrulama<br/>• orchestrate.py ingest (--from browser_downloads)<br/>• part1.mp4, part2.mp4 otomatik eşleme + check-raw (ffprobe)"]
    S3 --> S4["Aşama 4: Çift Motorlu Kurgu (orchestrate.py assemble)<br/>• Hat 1 (Talking-Head / UGC): UniversalViralEngine (/video-edit)<br/>  Whisper + Bağlamsal Geçiş + -50ms Foley + EBU R128 + De-AI<br/>• Hat 2 (UI Demo / Motion Remake): HyperFrames (/hyperframes)<br/>  veya React/Expo bileşenleri için Remotion"]
    S4 --> S5["Aşama 5: Otonom Virallik & Yayın Kapısı (orchestrate.py audit)<br/>• /video-virality-predictor >= 90/100 + De-AI doğrulama<br/>• timeline_check.png + virality_report.json"]
    S5 -->|"Skor < 90 (Max 2 tur)"| S4
    S5 -->|"Skor >= 90"| DONE["✅ Yayına Hazır 9:16 Master Reels"]
```

---

## 🌐 3. Aşama 2 İki Sağlayıcılı Üretim Protokolü (Veo 3.1 API Faturası Olmadan)

### Seçenek A (Varsayılan): Google Flow — Antigravity Browser Agent
Mevcut Google AI Pro/Ultra aboneliğindeki Flow kredilerini ek API ücreti ödemeden kullanır.
1. `python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir <proje> --provider google_flow_browser` çalıştırılır → `<proje>/flow_browser_job.json` üretilir. Bekleyen parçalardan birinin Flow promptu guardrail lint'inden geçmiyorsa (`orchestrate.py lint --dir <proje>` çıkış kodu 2) iş paketi hazırlanmaz (`LINT_FAILED`, çıkış kodu 2); önce `lint --dir <proje> --fix` veya elle düzeltme yapılır, bilerek devam etmek için `--allow-lint-violations` verilir.
2. Antigravity, `browser` alt ajanını (`Model: "flash"`) çağırarak `flow_browser_job.json` içindeki parçaları [references/google-flow-browser-protocol.md](references/google-flow-browser-protocol.md) kural kitabına göre icra eder:
   - **Canlı Doğrulanmış Arayüz (Aralık 2026 — `#60`):** Açık/hazır bir Flow proje URL'si varsa (`https://flow.google.com/u/0/project/<id>`) doğrudan o projeyi açıp sağ panelden `New chat` başlat (`+` içindeki mevcut `@SahneRef`/`@Me` varlıklarını yeniden yüklemeden kullan; **yalnızca hiç proje yoksa veya bambaşka sahneye geçilecekse `New project` aç**, `"What's new"` modalı çıkarsa bir kez `reload` et). Giriş gerekirse kullanıcıya devret → sağdaki **Agent paneli** → **Agent settings → Video defaults** → Model: **`Omni 1.2 Flash`** (yedek: `Veo 3.1 - Lite`; *not: Omni 1.1 Flash & Veo 3.1 Fast/Quality 5 Aralık'ta kalkıyor*), Oran: **`9:16`**, Çıktı: **`x1`**. `#61`: Part 4'te `@Me` güvenlik filtresi için `emphasizing CTA`/`inviting comments` yerine nötr sunum + gerekirse `aşağıya ... yazman yeterli` kullan.
   - **Zorunlu `@` Rol Ayrımı & Sıfır Tekrar Kuralı:** `generate_video_with_references` (Reference-to-Video) üzerinden **`@<SahneRef>`** (ör. `@KARAKTER_VE_ODA_REFERANSI.png`) arka plan oda, eşyalar, kıyafet ve karakter kilidi için seçilir ve **görselde zaten bulunan eşyalar metinde ASLA tekrar tarif edilmez** (çift mikrofon/ikinci klavye önleyici; prompt ~850–950 karakter kompakt tutulur). **`@Me` (`MeAvatar`)** ise **yalnızca ses klonu (`VOICE CLONE ONLY`)** için etiketlenir *(not: `generate_video_with_first_frame` `@Me` ses klonuyla birleştirilemez)*.
   - **Tek-Klip-Per-Tur & Zorunlu Parça Süreklilik Kapısı (`verify-part --camera-lock flexible` — `#57`):** Tarayıcı alt ajanına tek mesajda **en fazla 1 klip** gönderilir (`max_clips_per_browser_turn = 1`, bağlam kırpılmasını önler). Her parça indikten hemen sonra `orchestrate.py verify-part --clip partN.mp4 --ref <sahne_foto>` + görsel kare + Whisper denetimi yapılır. **Kamera Açısı İstisnası (`#57`):** Parçalar arasında kamera açısı/yakınlık/masa perspektifi değişebilir; Gemini Vision halüsinasyon (`[]`) ve karakter sapması (`false`) görmüyor, duvar ışık yönü ve kıyafet tutarlı kalıyorsa farklı kamera açısı izleyici dikkatini toplayan **pozitif pattern interrupt** olarak doğrudan kabul edilir (`--camera-lock flexible`; sabit tripod şartı varsa `--camera-lock strict` verilir). Bu şartlar sağlanmadan ve kök neden çözülmeden ASLA Part N+1 üretimine geçilmez.
   - **Self-Learning Günlüğü:** Canlı üretimde yakalanan her yeni hata ve kalkan [references/self-learning-log.md](references/self-learning-log.md) dosyasına ve ilgili scriptlere işlenir.
   - İndirilen `.mp4` dosyaları doğrudan `orchestrate.py run --dir <proje> --from <indirme_klasörü>` komutuyla kurgu + denetim hattına aktarılır.

### Seçenek B (Tam Otonom CLI): Higgsfield CLI (`~/.local/bin/higgsfield`)
Tarayıcı beklemeden, başıboş `/goal` kampanyaları veya Kling / Seedance / Speak 2.0 modelleri için:
1. **Zorunlu Maliyet Önizleme:** `orchestrate.py generate --dir <proje> --provider higgsfield_cli --dry-run` (`higgsfield generate cost` ile kredi maliyeti raporlanır).
2. **Onaylı Üretim:** `orchestrate.py generate --dir <proje> --provider higgsfield_cli --execute` (`--wait` ile klipleri doğrudan `part1.mp4`, `part2.mp4` olarak indirir).
*(Not: Higgsfield web arayüzündeki "Unlimited" kampanyaları CLI çağrılarında geçerli değildir; her çağrı plan kredisinden düşer.)*

---

## 🔀 4. Çok Modlu Format Seçimi (`/video-edit-type-decide` Delegasyonu)

Format tiplerinin tanımları, karar ağacı ve format-bazlı kurallar konseyin tek merkez skili **`/video-edit-type-decide`** ([`../video-edit-type-decide/SKILL.md`](../video-edit-type-decide/SKILL.md)) tarafından yönetilir; orkestratör aynı kural metinlerini içinde tekrarlamaz.

- **Format belirsizse veya referans videodan geliyorsa:** `orchestrate.py analyze --vision auto` `blueprint.json -> visual_dna` üretir; ardından `/video-edit-type-decide` (`decide_edit_style.py decide --blueprint ...`) bilinen stile eşler veya katalogda olmayan bir kurgu için `NOVEL_EDIT_STYLE_DETECTED` (yeni `experimental` stil keşfi / tema ekleme) akışını başlatır.
- **Format belliyse (`--edit-style` veya `--blueprint` mirası):** `orchestrate.py`, `generate_prompt.py` ve `generate_script.py` tüm parametreleri ortak [`edit_styles.json`](../video-edit-type-decide/references/edit_styles.json) sözleşmesinden dinamik okur: `talking_head_hud`, `talking_head_pip`, `faceless_motion`, `hybrid_talking_head_motion`, `threejs_diorama` (3D WebGL2 `--browser-gpu` + çift ses diyalog) ve `register-style` ile eklenen yeni formatlar.
- **Yalnızca Seçilen Formatı Oku (Progressive Disclosure):** Kurgu/prompt aşamasında sadece aktif `edit_style` dosyasını (`skills/video-edit-type-decide/references/formats/<format>.md`) aç; diğer formatları yükleme.
- **Ortak Final Kuralı:** Hangi format/motor seçilirse seçilsin final `.mp4` dosyası `MasterPostProcessor` (3D CGI formatlarda `de_ai_noise_default: false` ile ses/metadata temizliği, canlı/hibrit videolarda tam `De-AI v3.2`) + `orchestrate.py audit` (`/video-virality-predictor` $\ge 90/100$) kapılarından geçmeden teslim edilmez.

---

## 🧭 5. Akıllı Niyet Yönlendirme Tablosu

| Kullanıcı İsteği / Durumu | Otonom Aksiyon |
| :--- | :--- |
| *"Edit tiplerimiz neler / hangisi uygun?"* | `/video-edit-type-decide` → 4 formatı karşılaştırıp seçtir (`decide_edit_style.py`) |
| *"Bu konuyu videoya çevir"* (`--edit-style` belli) | `/video-edit-type-decide` referansını aç → `plan --edit-style ...` → `generate` → `run` |
| *"Bu viral Reels'i analiz edip uyarla"* | `orchestrate.py analyze` (`/video-analyze`) → `/video-edit-type-decide` ile format onayı → `plan --blueprint ...` |
| *"Kaldığımız yerden devam et / ne eksik?"* | `orchestrate.py next --dir <proje> --json` → `edit_style` + `missing_user_inputs` kontrolü |

---

## 🛠️ 6. Hızlı Komut Referansı (`orchestrate.py` v4.4)

```bash
# 0. Proje durumu & sıradaki otonom adım (eksik kullanıcı girdisi kontrolü)
python3 skills/video-create-orchestrator/scripts/orchestrate.py next --dir projects/<marka>/<proje> --json

# 1. Referans video analizi (dosya, klasör veya URL)
python3 skills/video-create-orchestrator/scripts/orchestrate.py analyze --input reference-videos/ref.mp4 --output blueprints/ref
python3 skills/video-create-orchestrator/scripts/orchestrate.py analyze --url "https://..." --output blueprints/ref

# 2. Plan + prompts.json + video_config.json derleme (edit-style: talking_head_hud | talking_head_pip | faceless_motion | hybrid_talking_head_motion | threejs_diorama)
python3 skills/video-create-orchestrator/scripts/orchestrate.py plan \
  --product-name "Masrafo" --product-type mobile_app \
  --edit-style hybrid_talking_head_motion \
  --value-prop "Yapay zeka destekli harcama ve bütçe takibi" \
  --blueprint blueprints/ref/blueprint.json \
  --provider google_flow_browser --flow-model "Omni 1.2 Flash" --flow-ingredient "Me" --scene-ref "@SAHNE_REF"

# 2b. Kişilik hakkı onayı (SEC-8): önce cümleyi göster, kullanıcı açıkça kabul ederse --confirm ile kaydet
python3 skills/video-create-orchestrator/scripts/orchestrate.py consent --dir projects/masrafo --subject "Ad Soyad" --subject-type self
python3 skills/video-create-orchestrator/scripts/orchestrate.py consent --dir projects/masrafo --subject "Ad Soyad" --subject-type self --confirm
python3 skills/video-create-orchestrator/scripts/orchestrate.py consent --dir projects/masrafo/masrafo_video-1 --status

# 3a. Aşama 2 — Google Flow Browser Agent iş paketi üret
python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir projects/masrafo/masrafo_video-1 --provider google_flow_browser

# 3b. Aşama 2 — Higgsfield CLI (önce maliyet tahmini, onay sonrası --execute)
python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir projects/masrafo/masrafo_video-1 --provider higgsfield_cli --dry-run
python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir projects/masrafo/masrafo_video-1 --provider higgsfield_cli --execute

# 4. İndirilen klipleri al + doğrula + kurgula + >=90 virallik + kapalı döngü auto-refine (Tek Komut)
python3 skills/video-create-orchestrator/scripts/orchestrate.py run --dir projects/masrafo/masrafo_video-1 --from ~/Downloads --max-refine-rounds 2

# 5. Self-Learning Kalkanları, Telemetri & Gerçek Yayın Kalibrasyonu
python3 skills/video-create-orchestrator/scripts/orchestrate.py lint --dir projects/masrafo/masrafo_video-1 --fix
python3 skills/video-create-orchestrator/scripts/orchestrate.py repair-prompt --dir projects/masrafo/masrafo_video-1 --part 2 --reason POLICY_REJECTED
python3 skills/video-create-orchestrator/scripts/orchestrate.py learn --category policy_risk --pattern "riskli_ifade" --replacement "guvenli_ifade" --reason "Flow politika filtresi kalkanı" --test-sample "ornek cumle"
python3 skills/video-create-orchestrator/scripts/orchestrate.py log-metrics --dir projects/masrafo/masrafo_video-1 --platform instagram_reels --views 48200 --avg-watch-s 22.4 --retention-3s 74 --comments 310 --shares 540 --saves 420
python3 skills/video-create-orchestrator/scripts/orchestrate.py calibrate --apply
python3 skills/video-create-orchestrator/scripts/orchestrate.py telemetry

# 6. SSOT Skill Senkronizasyonu (skills/ -> ai-video-create-skills/, git dışı yerel kopya)
python3 scripts/sync_skills.py --target portable --check
python3 scripts/sync_skills.py --target portable --apply
```

---

## 🧠 6b. Kapalı Döngü Self-Learning & Kalibrasyon Mimarisi (v4.2)

1. **Makine-Okunabilir Kalkan Sözleşmesi ([references/guardrails.json](references/guardrails.json)):** `self-learning-log.md` içindeki öğrenmelerin makine-okunabilir tek kaynağıdır. `generate_prompt.py`, `generate_script.py`, `analyze_video.py` ve `orchestrate.py lint` / `orchestrate.py repair-prompt` bu dosyadan otomatik beslenir; yeni bir hata yakalandığında `orchestrate.py learn` tek komutla hem `guardrails.json`'a kural ekler hem `self-learning-log.md`'ye özet işler.
2. **Otomatik Koşu Telemetrisi (`telemetry/runs.jsonl`):** `plan`, `verify-part`, `audit`, `auto-refine`, `repair-prompt`, `learn` ve `performance` olayları otomatik kaydedilir. `orchestrate.py telemetry` tekrarlayan hataları (`>= 2×`) yeni kalkan adayı olarak önerir.
3. **Kapalı Döngü Auto-Refine & Prompt Onarımı:** `orchestrate.py run --max-refine-rounds 2`, `audit < 90` durumunda deterministik teşhis kodlarına (`SPEECH_ONSET_LATE`, `INTERNAL_SILENCE_GAP`, `LOW_PACING`, `AUDIO_LOUDNESS_OFF`) göre başlangıç sessizliği kırpma, `--tighten-gaps` ve EBU R128 kalkanlarını otomatik uygulayıp yeniden derler. Etkisi zaten geçerli olan her kalkan (ör. `video_config.json`'da `tighten_gaps: true`, ses hedefi zaten -14 LUFS / -1.5 dBTP, konuşma başlangıcı zaten ≤0.15s) mesajla atlanır ve boşa yeniden render yapılmaz; etkili kalkan kalmazsa döngü durur. Bu durumda `next` komut önermez, `manual_review_audit_diagnostics` eylemi ve `auto_refine_remedies_in_effect` uyarısı döner; yalnız ses/başlangıç kalkanı etkiliyse `run` (`auto_refine_and_reassemble`) önerilir. Başarısız Flow klipleri için `orchestrate.py repair-prompt` `verify_partN.json` veya `POLICY_REJECTED` kodlarına göre promptu deterministik onarır. `lint --fix` yalnızca lint'in işaretlediği sorunları onarır (eksik zorunlu cümle, politika/halüsinasyon riskli diyalog, yasaklı aksiyon), diyaloğu ikinci kez eklemez, promptun kendi zoom talimatıyla çelişen kilit eklemez, lint sonucunu kötüleştiren onarımı uygulamaz ve idempotenttir (ikinci çalıştırma hiçbir şey değiştirmez); uzun promptları kısaltmaz.
4. **Yayın Sonrası Gerçek Performans & Bayesian Kalibrasyon:** `orchestrate.py log-metrics` (veya `--import-csv`) gerçek sosyal medya metriklerini `<proje>/performance.json` içine kaydeder. `orchestrate.py calibrate --apply` tahmin-gerçek korelasyonuna (Pearson/Spearman) göre Bayesian daraltmalı ağırlıkları `skills/video-virality-predictor/references/calibrated_weights.json` dosyasına yazar; `analyze_video.py`, `generate_script.py` ve `decide_edit_style.py` kanal kazananlarını otomatik bağlama alır.

---

## 📋 7. Alt Skill ve Kalite Sözleşmeleri (Değişmez Kurallar)

1. **`video-script-architect` (v1.2+):** Üretim öncesi **8 Altın Kanca & Metin Kapısı** (`generate_script.py --audit-script`): ilk 2 saniyede sıfır teknik jargon (`/komut`, `API`, `CLI`, `repo` yasak), önleyici dürüstlük (`"ekstra para harcamadan"`), doğal konuşma dili, **Arzu Odaklı CTA kelimesi** (`REELS` / `JARVIS` > `REPO`/`FLOW`), parça başı `18–20` kelime + hece takas denkliği, HUD aynalaması, semantik sonsuz döngü dilbilgisi (`Böylece--` / `Çünkü--`), **Yasa 8 (2–5s Post-Hook Merak + Orta-Video Etkileşim)** ve **Yasa 13 (`#55` Tüm Konuşma Yüz Yüze Prosodisi `:` / `—` / ikili soru `delivery_cue`)**.
2. **`ai-video-prompt-generator` (v2.9):** Her parça 8–10s (`Omni 1.2 Flash` = 8.04s), 18–20 kelime (150–155 WPM), ilk 2s sıfır jargon & telaffuz koruması, 00:00 Zero Dead Air, Part 1 sonu retorik pivot köprüsü, **`#55` Tüm Konuşmada Açı-Kilitli 2-Vuruşlu (`Beat 1 -> Beat 2`) Göğüs Hizası Koreografi + `@Me` Vokal Duygu Akışı (`<= 1030` char)** ve `prompts.json` + `prompts.md` eş zamanlı üretimi.
3. **`video-edit` (skill v6.7: Universal Viral Engine + 3-Layer Sound Director + `threejs_diorama`):** **Sıfır Hardcoding Yasası**, `0.00–2.16s` Tek Dikey Odak Sütunu & Banner-Blindness Kalkanı (`#top-ribbon` gizli), Anti-Cheap-Zoom Tavanı (`<= 2–3/30s`), Görsel Dikkat Rehberleri (SVG ok/vurgu), **3 Katmanlı Hibrit Ses Yönetmenliği** (`audio_catalog.json` → ajan `<proje>/sound_plan.json` → `--plan` veya `--auto-plan` fallback → eksik özel niş sesinde on-demand Mixkit kazanımı), EBU R128 (`-14.0 LUFS`, `TP <= -1.5 dBFS`, `lowpass=12200`) ve varsayılan `De-AI v3.2`.
4. **`video-virality-predictor` (v3.0.0):** Kompozit virallik skoru $\ge 90/100$, **Instagram 3s Skip Rate $\le 35\%$ (`LOW_SKIP_RISK`, `EMPTY_HOOK_FOCAL_ZONE` = 0)**, konuşma başlangıcı $\le 150\text{ms}$, tam zaman çizelgesi güvenli alan + kanvas kenar kesilmesi $= 0$, **40 noktalı tutundurma** + Testere Dişi Re-Hook ve dinamik ses kontrastı denetimi.
5. **Doğrudan Gemini Vision Karakter & Halüsinasyon Kapısı (`orchestrate.py verify-part --vision on`):** Kişilik hakkı onayı (`vision_verify` kapsamı) varsa her Google Flow klibi indikten hemen sonra `gemini-3.8-flash` referans sahne fotoğrafıyla klibin karelerini doğrudan kıyaslar (`character_identity_match >= 70`, `drift=false`, `bg >= 65`); `@Me` avatarından yüz/saç/çene sızıntısı (`CHARACTER_IDENTITY_DRIFT_OR_VISION_FAIL`) veya halüsinasyon yakalanırsa `exit 2` ile sonraki parçayı durdurur.
6. **Format-Özel Kurgu & HyperFrames Kuralları (`self-learning-log.md` #28–#37):** Hangi format seçildiyse yalnızca **`/video-edit-type-decide`** altındaki ilgili tek format kılavuzuna (`references/formats/<format>.md`) uyulur; `MasterPostProcessor.finalize(..., crf=19)` (Motion/Hibrit için `--low-memory-mode` disk `< 10 GB` ise; `threejs_diorama` için temiz CGI `de_ai_noise_default: false`) zorunludur.
7. **Kılavuz & Matrisler:** Edit tipi seçimi için [`../video-edit-type-decide/SKILL.md`](../video-edit-type-decide/SKILL.md), makine sözleşmesi için [`../video-edit-type-decide/references/edit_styles.json`](../video-edit-type-decide/references/edit_styles.json), Google Flow için [references/google-flow-browser-protocol.md](references/google-flow-browser-protocol.md) ve aşama matrisi için [references/workflow-orchestration-matrix.md](references/workflow-orchestration-matrix.md) dosyalarına başvurun.


## 🆕 Modern Story Arc & Split-Graphic Talking-Head Desteği (#50)
- **`split_graphic_talking_head` Yönlendirmesi:** Referans videoda konuşmacı + üst tarafta kodlanmış/SVG grafik eğrisi (ekran kaydı olmadan) varsa stil `hybrid_talking_head_motion`, `recommended_visual_preset: "split_graphic_talking_head"` ve `recommended_block: "video-edit/motion/blocks/story-arc-chart/story-arc-chart.html"` olarak seçilir.
- **`screen_record.mp4` Koruması:** `hybrid_talking_head_motion` / `split_graphic_talking_head` / `split_graphic_bottom` projelerinde `screen_record.mp4` zorunlu kullanıcı girdisi olarak sorulmaz.
- **`real_camera` + 1–12 Parça:** `orchestrate.py plan --parts 1..12 --source-mode real_camera --closing-mode clean_cta` ve `check-raw` tek parça uzun kamera videolarını (`raw_talk.mp4`, `>=5s`) Omni 10s üst sınır hatası vermeden doğrular; starter `video_config.json` içine `style.max_zooms_per_30s: 3` (#43) eklenir.
