---
name: video-virality-predictor
version: 3.0.0
description: |
  Analyze, score, and predict the virality, Instagram 3s skip-rate, hook retention, and audience drop-off points of short-form videos (TikTok, Instagram Reels, YouTube Shorts) or draft video scripts.
  Use when: "analyze video virality", "score my video", "predict retention drop-off", "evaluate hook", "why is my video not going viral", "check pacing and cuts", "audit video before posting", "viral video review", "check TikTok/Reels retention", "infinite loop analysis", "skip rate audit", or "run virality predictor".
  Integrates v3.0 Honest 4-Channel Skip-Rate Audit (0-1s Upper-Center Focal Zone saliency -> EMPTY_HOOK_FOCAL_ZONE, Verbal Hook Compression <=12w, Sawtooth Re-Hook Cadence, 0.5s RMS Audio Dynamic Contrast & heuristic predicted_skip_rate_pct), EBU R128 (-14 LUFS) loudness normalization, Farneback optical flow motion energy, static retention sink detection, 9:16 platform safe-zone occlusion checks, Multi-Modal Infinite Loop Engine, 40-Point Semantic Retention + guardrails.json Copy Guard, machine-readable diagnostic_codes, and Bayesian calibration of the weights once real metrics are logged. Scores and percentages are heuristics, not calibrated forecasts.
argument-hint: "[video-file-path or script-text] [--weights auto|default|calibrated] [--output-dir <path>]"
allowed-tools: Bash
---

# Video Virality Predictor (v3.0.0 Skip-Rate, 4-Channel Hook, Edge-Clip & Heuristic Retention Engine)

Higgsfield `virality_predictor` (`brain_activity`) eşdeğeri; kısa dikey videoları (TikTok, Instagram Reels, YouTube Shorts) ve video senaryolarını yayın öncesinde denetleyen, sezgisel (heuristic) tutundurma skorlaması, optik akış dinamikleri, **Tam Zaman Çizelgesi Safe-Zone + Kanvas Kenar Kesilme Denetimi (`RIGHT_EDGE_CLIP`/`LEFT_EDGE_CLIP`)** ve **Çok Modlu Sonsuz Döngü (Multi-Modal Infinite Loop)** analiziyle **izleyicilerin videonun tam olarak hangi saniyesinde sıkılıp kaydıracağını (drop-off points)** ve **algoritmik APV potansiyelini (%100+)** tespit eden otonom denetim skilidir.

---

## 🚀 Hızlı Başlangıç

### 1. Video Dosyası Analizi (.mp4, .mov, .webm)

```bash
# Sadece video dosyasıyla analiz
python3 "$SKILL_ROOT/scripts/analyze_video.py" "/path/to/video.mp4" --output-dir "/tmp/virality_eval"

# Video + Senaryo/Metin ile 40 Noktalı Tutundurma & Mikro-Kanca Denetimi
python3 "$SKILL_ROOT/scripts/analyze_video.py" "/path/to/video.mp4" --script "/path/to/script.txt" --output-dir "/tmp/virality_eval"
```

Bu script şunları otomatik olarak yürütür:
* **40 Noktalı Semantik Tutundurma & Mikro-Kanca Denetimi (40-Point Retention Framework v2.8):**
  - Senaryo veya konuşma metnindeki açılış kancalarını (#1 Soru, #4 Kanıt, #10 Uyarı, #11 Sayı, #12 Meydan Okuma), bilişsel açık döngüleri (#2 Problem, #5 Ters Köşe, #13 Cevabı Geciktirme, #16 Bahsi Yükseltme, **#39 Hook Sonrası Erken Merak Tırmandırması**, **#40 Orta-Video Beğeni & Re-Watch Kancası**) ve döngü köprülerini (#29 Kanca Hatırlatma, #30 Yeni Soru) regex tabanlı tarar ve puanlar.
* **Optik Akış Hareket Enerjisi (Farneback Optical Flow):** 60+ FPS hızında kareler arası piksel hareket vektörlerini hesaplar. İlk 1.5 saniyedeki "başparmak durdurma" (Thumb-stopping) hareket sıçramasını doğrular ve $\ge 2.0\text{s}$ süren tüm hareketsiz planları **"Statik İzleyici Kayıp Noktası (Static Sink)"** olarak işaretler.
* **EBU R128 Profesyonel Ses Denetimi:** -14 LUFS hedefi, Dinamik Ses Aralığı (LRA) ve Dijital True Peak kırpılmalarını ölçer.
* **Kanca Ölü Sessizlik Tespiti:** İlk 0.35 saniye içinde konuşmanın veya ses efektinin gecikip gecikmediğini ($t_0$ gecikmesi) milisaniyelik doğrulukla saptar.
* **9:16 Platform Safe-Zone & Kanvas Kenar Kesilme Denetimi (v2.7.0 Full-Timeline):** Videonun tamamında (`0% → 100%`, 17 kilit kareye kadar) OpenCV morfolojik gradyan ile altyazı ve grafiklerin TikTok/Reels sağ butonları ($X > 81\%$), alt açıklama kutusu ($Y > 75\%$) tarafından perdelenip perdelenmediğini ve `_detect_canvas_edge_clips()` ile sol/sağ kanvas kenarından kesilen metinleri (`RIGHT_EDGE_CLIP` / `LEFT_EDGE_CLIP`) denetler.
* **Çok Modlu Sonsuz Döngü (Multi-Modal Infinite Loop v2.7):**
  - **Optik SSIM:** Tam kare ve CTA-Maskeli gövde bölgesinde ($0.05 \le Y \le 0.60$) Yapısal Benzerlik İndeksini ($\text{SSIM}$) ve HSV renk korelasyonunu hesaplar.
  - **Akustik Sınır Dikişi (Acoustic Tail Ramp):** Son 250ms ile ilk 250ms arasındaki ses enerjisini ve dikiş kalitesini ölçer.
  - **Algoritmik APV Bonusu:** Başarılı döngülerde ($\ge 60$ puan) sezgisel APV tahminine (ByteDance / Shorts APV kavramından esinlenen) $\times 1.15$ ila $\times 1.30$ bonus çarpanı uygulayarak **%100 - %135 APV** tahminini açar.
* **2.8s Statik Boğulma & Punch-Zoom Ritim Denetimi (Punch-Zoom Cadence Audit):**
  - Kamera ölçeğinin (`1.00x` ile `1.18x` arasında) her $1.8\text{s} - 2.8\text{s}$ aralığında değişip değişmediğini denetler.
* **Tam Zaman Çizelgesi Kilit Kareler (Keyframes):** `0.0s`, `0.8s`, `1.5s`, `3.0s`, `4.0s`, `5.0s`, `8.0s` … video sonuna kadar (`17` kareye kadar) `/tmp/virality_eval/keyframes/` altına JPEG olarak çıkarır.

---

## 📊 Puanlama Modeli ve Ağırlıklar

$$\text{Virality Score (0-100)} = (0.30 \times H) + (0.20 \times P) + (0.15 \times A) + (0.10 \times L) + (0.10 \times S) + (0.10 \times R) + (0.05 \times F)$$

* **$H$ - Kanca Hızı ve Gücü (%30):** İlk 1.5s içinde başparmak durdurma gücü, hareket enerjisi sıçraması ($E_{\text{hook}} \ge 1.20\times$) ve sıfır ölü sessizlik.
* **$P$ - Kurgu ve Optik Akış Temposu (%20):** 1.4s–2.4s ortalama plan süresi ve sıfır statik boğulma ($\ge 2.0\text{s}$ donukluk olmaması).
* **$A$ - EBU R128 Ses Dinamikleri (%15):** -14 LUFS standart uyumu, LRA dengesi ve sıfır dijital kırpılma.
* **$L$ - Çok Modlu Sonsuz Döngü (%10):** Optik SSIM (CTA-Masked), renk korelasyonu ve akustik kuyruk dikişinin bileşkesi.
* **$S$ - Platform Safe-Zone Uyumu (%10):** TikTok ve Reels arayüz engellerinden arındırılmış görsel kompozisyon.
* **$R$ - 40 Noktalı Tutundurma & Mikro-Kanca Skoru (%10):** Açılış kancası, hook-sonrası erken merak açık döngüleri (`#39`/`#40`) ve döngü köprüsünün metinsel ve retorik varlığı.
* **$F$ - 9:16 Dikey Format (%5):** Dikey çözünürlük doğrulaması.

---

## 📋 Standart Çıktı Raporu Formatı

```markdown
==================================================
🚀 AI VIDEO VIRALITY PREDICTOR - DEEP AUDIT REPORT (v2.6.0)
==================================================
🏆 Composite Virality Score: [XX] / 100
📊 Platform Forecasts:
   - YouTube Shorts VVSA:       XX% (Viral Benchmark: >75%)
   - TikTok Completion:         XX% (Viral Benchmark: >70%)
   - Predicted Retention (APV): XX% (Algorithmic Loop Bonus Applied)
   - Instagram DM Share:        [HIGH / MODERATE / LOW]
--------------------------------------------------
🎯 Hook Velocity Score: XX/100
✂️ Pacing & Motion Score: XX/100
🔊 Audio Loudness (EBU R128): XX LUFS (OPTIMAL)
🔄 Infinite Loop Score: XX/100 ([PERFECT_SEAMLESS_LOOP / THEMATIC_ACOUSTIC_LOOP / HARD_CUT_NO_LOOP])
   - Optical SSIM: 0.XX (Core CTA-Masked: 0.XX)
   - Acoustic Tail Ramp: XX/100 (SEAMLESS_AUDIO_BRIDGE)
🛡️ Safe-Zone Occlusions: 0 risks detected
🧠 40-Point Retention Framework: XX/100 (ANALYZED)
   - Detected Cues (X): #1 Ask a Question, #2 Add a Problem, #10 Warn Them...
--------------------------------------------------
📄 Full JSON Report: /path/to/virality_deep_report.json
🖼️ Keyframes Saved in: /path/to/keyframes
```


## 🆕 Çift Dilli (EN/TR) Sawtooth Denetimi & Sürekli Motion-Graphic Pacing
- **`first_sentence` Satır Birleştirme:** Çok satıra bölünmüş transkriptlerde ilk cümle kelime sayımı (`SLOW_VERBAL_HOOK`) artık tüm satırlar birleştirilerek eksiksiz ölçülür.
- **EN/TR Sawtooth & Retention (`RETENTION_PATTERNS` + `rehook_pat`):** Türkçe kalıpların yanında Modern Story Arc İngilizce işaretçileri (`instead`, `very soon`, `boom`, `over and over`, `contrast moment`, `contrarian`, `actually starts`, `the secret to`) tanınır.
- **Sürekli Motion-Graphic Adaleti:** `avg_cut > 2.4s` iken video içinde hiç donuk sahne yoksa (`static_retention_sinks == 0`) ve medyan piksel hareketi yüksekse (`median_motion_energy >= 0.35`), animasyonlu split-grafik videolar haksız pacing cezası almaz (`76–82` taban puanı) ve uzun `STRONG_SAWTOOTH` videolarda APV çarpanı `0.85` olarak ayarlanır.
