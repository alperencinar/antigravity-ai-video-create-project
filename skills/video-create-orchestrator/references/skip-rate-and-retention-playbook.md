# Skip-Rate (<%35) & Retention Engineering Playbook (v3.0 SSOT)

> 7 viral içerik stratejisi videosunun çapraz analizi + gerçek Instagram Reels `>50% skip rate` teşhisinden damıtılan tek sayfalık üretim sözleşmesi (`Öğrenme #40–#44`).

## 1. 0.00–2.16s Dört Kanallı Açılış & Tek Dikey Odak Sütunu (Skip-Rate Kırıcı)
İlk 1 saniyede 4 kanal aynı anda ateşlenir ve izleyicinin gözü **köşeden köşeye sıçramadan** tek bir dar dikey eksende kilitlenir:

| Kanal | Kural | Koordinat / Ölçüt |
|---|---|---|
| **1. Görsel Kanıt** | Boş stüdyo duvarı YASAK; 0.00s'te vaadi/tehdidi gösteren canlı grafik/kanıt kartı | Üst-Orta `Y: 162..498px, X: 140..940px` (`focal_sharpness >= 0.016`) |
| **2. Metin Kancası** | Konuşmacı alnının hemen üstünde 3–6 kelimelik Instagram-natif beyaz merak hapı | `Y: 508..576px` (`#top-ribbon` ilk `0–2.16s` **GİZLİ** → banner blindness kırılır) |
| **3. Sözel Kanca** | İlk cümle `<= 10–12` kelime (`<= 2.2s`), 0 teknik jargon, 10 kanıtlanmış 280M+ şablondan biri | `speech_onset <= 0.15s`, `first_sentence_words <= 12` |
| **4. İşitsel Çapa** | Vokal maskelemeyen `<=240Hz` `hook_sub_hit.wav` (`-16 dBFS`) + tırmanan `buildup` müzik | Syntactic loop varsa `00:00` sessiz bırakılır |

- **Altyazı:** A-Roll kancasında `1–3` kelimelik hızlı ritim, göğüs hizasında (`Y: 950..1070px`); B-Roll'de `Y: 1210..1340px`.

## 2. 10 Kanıtlanmış Kanca Arketipi & Testere Dişi Re-Hook Ritmi
- **Kanca Şablonları (`generate_script.py`):** `stop_do_instead` (*"[X] yapmayı bırak, yerine şunu yap"*), `doing_it_wrong` (*"Çoğu kişi [X]'i yanlış yapıyor"*), `industry_secret` (*"Kimsenin söylemediği [X] sırrı"*), `illegal_to_know` (*"Bunu bilmek hile gibi hissettiriyor"*), `negative_hook` (*"Bunu eklemeden sakın paylaşma"*), `insider_secret`, `contrarian`, `urgency`, `result_first`, `curiosity`.
- **Testere Dişi Tutundurma (`>=20s` videoda `>=2` re-hook):** Her 4–6 saniyede *"ama asıl sürpriz..."*, *"işte fark burada..."*, *"bununla bitmiyor..."* gibi yeni bir merak basamağı açılır.
- **Ödülü Sona Sakla:** Büyük formül/karşılaştırma/bonus son 5 saniyeye saklanır; mümkünse 1.5s temiz **"Ekran Görüntüsü Al"** kartıyla kaydetme + tekrar izleme (`APV > %100`) tetiklenir.

## 3. Kurgu & 3 Katmanlı Evrensel Stüdyo Ses Yönetmenliği (`assets/audio/` + `audio_bed_engine.py` v2.2)
- **Ucuz Zoom Tavanı:** 30 saniyede en fazla **2–3 kasıtlı push-in**; mekanik `1.00x↔1.18x` sallanma yasak.
- **Görsel Dikkat Rehberi:** Yoğun B-Roll/arayüz kartlarında animasyonlu SVG yönlendirme oku (`arrow`) veya neon vurgu çerçevesi ile izleyicinin gözü tek hedefe kilitlenir.
- **Karar Hiyerarşisi (Çoklu Ekip & Evrensel Niş Uyumu):**
  1. **Katman 1 (Ajan Yönetmenliği — Varsayılan):** Antigravity `audio_bed_engine.py --list-catalog` (SSOT: `assets/audio/audio_catalog.json`) ile 20 dalga-formu doğrulanmış 48kHz SFX + **5 stüdyo kalitesinde ticari-güvenli müzik yatağını** (`neffex_free_me`, `psychology_slow`, `romantic_warm`, `mystery_suspense`, `luxury_chill`, plus `none`) inceler; videonun nişine/duygusuna göre `<proje>/sound_plan.json` yazıp `--plan` ile miksler.
  2. **Katman 2 (`--auto-plan` Yedeği):** Hızlı/toplu akışta Whisper `words.json` + kesim noktaları + 12 evrensel `--niche` profilinden biri (`tech_ai_saas`, `psychology_philosophy`, `relationships_couples`, `mystery_finance_warning`, `luxury_calm_lifestyle`, `education_tutorial`, `ecommerce_product`, `fitness_challenge`, `raw_podcast_ugc` vb.) ile anti-spam (`>=1.15s`) ses planı otomatik üretilir.
  3. **Katman 3 (On-Demand Genişleme):** Katalogda olmayan niş müzik/foley gerektiğinde ticari-güvenli parça `assets/audio/music/` veya `assets/audio/sfx/` içine eklenir ve `assets/audio/audio_catalog.json` + `assets/audio/LICENSE_AND_CREDITS.md` güncellenir.
- **Müzik, Müzikal Nefes & Mastering:** Ucuz/düz kurumsal stock müzik YASAK. Büyük kırılımlarda (yalnızca doğal drop içermeyen parçalarda ve videoda en fazla 1 kez) yumuşak `160ms/120ms` kosinüs `-16 dB` müzikal nefes uygulanır; geçiş/darbe sesleri `align="peak"` veya `align="end"` ile milisaniye hizalanır (`-14.0 LUFS`, `TP <= -1.5 dBFS`, `0` klip, `lowpass=12200`). Scott Buckley (CC-BY 4.0) parçalarında `audio_bed_engine.py` çıktısındaki 1 satırlık atıf açıklamaya eklenir.

## 4. Yayın Öncesi Zorunlu Kapılar (`video-virality-predictor v3.0`)
- `composite_virality_score >= 90/100`
- `predicted_skip_rate_pct <= 35%` (`LOW_SKIP_RISK`, `EMPTY_HOOK_FOCAL_ZONE` = 0)
- `verify_de_ai.py --strict` = **PASS**
- `hyperframes check` = **0 error, 0 layout overlap, 100% WCAG AA**
