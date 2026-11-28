# İş Akışı Orkestrasyon Matrisi v4.0 (Autonomous Workflow Orchestration Matrix)

> **Kapsam:** Referans video tersine mühendisliğinden Google Flow (`Omni 1.2 Flash`) / Higgsfield CLI üretimine, çift motorlu kurguya (`UniversalViralEngine v6.4` + `HyperFrames`/`Remotion`) ve $\ge 90/100$ virallik kapısına kadar tam otonom 6 aşamalı boru hattı sözleşmesi.

---

## 1. Durum Makinesi & Aşama Geçiş Matrisi

| Aşama | Adı | Sorumlu Skill / Araç | Girdiler | Çıktılar | Kalite Kapısı & İnsan Müdahalesi |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **0** | **Tersine Mühendislik** *(Opsiyonel)* | `/video-analyze` (`orchestrate.py analyze`) | Yerel `.mp4`, klasör (`--batch`) veya `--url` (`yt-dlp`) | `blueprints/<slug>/blueprint.json`, `META_SYNTHESIS.md` | Sahne kesimleri, WPM ve SFX zirveleri çıkarıldı mı? |
| **1** | **Otonom Plan & Manifest** | `/ai-video-prompt-generator` (`orchestrate.py plan`) | Brief + opsiyonel `--blueprint` | `prompts.md`, `prompts.json`, `video_config.json`, `pipeline_state.json` | 8–10s / parça, 18–24 kelime, 0 hardcoded timestamp. **İnsan Kapısı:** Kredi öncesi plan onayı. |
| **2** | **AI Video Üretimi** | `orchestrate.py generate` + Browser Agent (`Google Flow`) veya `higgsfield` CLI | `prompts.json` + opsiyonel `reference_images` / `MeAvatar` | `flow_browser_job.json` → indirilen ham `.mp4` klipleri | **İnsan Kapısı (yalnızca gerekirse):** `accounts.google.com` oturum / CAPTCHA devri veya Higgsfield `--dry-run` maliyet onayı. |
| **3** | **Otomatik İçe Alma & Doğrulama** | `orchestrate.py ingest` + `check-raw` | İndirilen `.mp4` dosyaları | `part1.mp4`, `part2.mp4`, ... (`prompts.json` `verified`) | Süre 7.5–10.5s aralığında mı? Dikey 9:16 ve ses akışı geçerli mi? |
| **4** | **Çift Motorlu Post-Prodüksiyon** | `orchestrate.py assemble` (`/video-edit` veya `/hyperframes`) | `part*.mp4` + `video_config.json` + opsiyonel `icon.png` / `screen_record.mp4` | `outputs/final_reels.mp4` + `timeline_check.png` | Auto-VAD (`<50ms`), `-50ms` Foley pre-roll, EBU R128 (`-14 LUFS`), `De-AI` sterilizasyonu, 0 safe-zone ihlali. |
| **5** | **Virallik & Yayın Kapısı** | `orchestrate.py audit` (`/video-virality-predictor`) | `final_reels.mp4` | `virality_report.json`, `pipeline_state.json` (`COMPLETE`) | Kompozit skor $\ge 90/100$, `+faststart`, 1080×1920. Skor `< 90` ise max 2 otonom iyileştirme turu. |

---

## 2. Standart Proje Klasörü Hiyerarşisi (`projects/{brand}/{slug}/`)

```text
projects/{brand}/{slug}/
├── prompts.md              ← İnsan-okunabilir senaryo ve prompt paketi
├── prompts.json            ← Makine-okunabilir v4.0 otonom üretim manifesti
├── video_config.json       ← Sıfır-hardcoded marka, çerçeveleme, geçiş ve Foley direktifleri
├── flow_browser_job.json   ← Google Flow Browser Agent icra paketi (Aşama 2)
├── pipeline_state.json     ← Canlı aşama durumu, eksik kullanıcı girdileri ve next_command
├── part1.mp4               ← Omni 1.2 Flash / Veo 3.1 - Lite / Higgsfield Kanca klibi (8–10s)
├── part2.mp4               ← Çözüm / Ürün Sihri klibi (8–10s)
├── part3.mp4               ← (Opsiyonel) Kanıt / CTA / Sonsuz Döngü klibi (8–10s)
├── icon.png                ← (Opsiyonel) Uygulama logosu
├── screen_record.mp4       ← (Opsiyonel) pip_facecam / split_vertical için ekran kaydı
├── virality_report.json    ← /video-virality-predictor denetim kaydı
└── final_reels.mp4         ← Yayına hazır 9:16 Master Reels (kopyası video-edit/outputs/ içinde)
```

---

## 3. Otonom Hata Kurtarma ve Eksik Girdi Politikası

| Durum / Engel | Otonom Tepki |
| :--- | :--- |
| **Eksik `screen_record.mp4` (`pip_facecam` / `split_vertical`)** | `orchestrate.py next` bunu `missing_user_inputs` içine yazar; ajan kullanıcıdan ekran kaydını ister veya `standard` moda geçme seçeneği sunar. |
| **Eksik `reference_images`** | `generate` kredi harcamadan `NEEDS_USER_INPUT` döner; kullanıcıdan görseli ister. |
| **Google Flow oturum / CAPTCHA** | Tarayıcı ajanı durur (`NEEDS_LOGIN` / `NEEDS_CAPTCHA`); kullanıcı panelde giriş yaptıktan sonra aynı `conversationId` üzerinden `send_message` ile devam edilir. |
| **Google Flow `"What's new"` modalı** | Sayfa bir kez yenilenerek temizlenir, akış kesilmez. |
| **`--url` verildi ama `yt-dlp` yok** | Temiz hata mesajıyla `brew install yt-dlp` veya yerel `.mp4` bırakma seçeneği sunulur. |
| **Yatay video / >10.5s klip** | `video-edit` otomatik 9:16 merkez kırpma ve dinamik dilimleme uygular. |
| **Virallik skoru `< 90/100`** | Drop-off raporu okunur; `--tighten-gaps`, kanca/altyazı veya geçiş ayarı güncellenip en fazla 2 kez yeniden render + audit yapılır. |
