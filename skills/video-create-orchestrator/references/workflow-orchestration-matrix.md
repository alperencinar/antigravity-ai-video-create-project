# İş Akışı Orkestrasyon Matrisi v4.0 (Autonomous Workflow Orchestration Matrix)

> **Kapsam:** Referans video tersine mühendisliğinden format seçimine (`/video-edit-type-decide` — 4 format ve karar ağacı), Google Flow (`Omni 1.2 Flash`) / Higgsfield CLI üretimine, çok motorlu kurguya (`UniversalViralEngine` + `HyperFrames`/`Hybrid`) ve $\ge 90/100$ virallik kapısına kadar tam otonom 6 aşamalı boru hattı sözleşmesi.

---

## 1. Durum Makinesi & Aşama Geçiş Matrisi

| Aşama | Adı | Sorumlu Skill / Araç | Girdiler | Çıktılar | Kalite Kapısı & İnsan Müdahalesi |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **0** | **Tersine Mühendislik** *(Opsiyonel)* | `/video-analyze` (`orchestrate.py analyze`) | Yerel `.mp4`, klasör (`--batch`) veya `--url` (`yt-dlp`) | `blueprints/<slug>/blueprint.json`, `META_SYNTHESIS.md` | Sahne kesimleri, WPM ve SFX zirveleri çıkarıldı mı? |
| **1** | **Format & Otonom Plan** | `/video-edit-type-decide` + `/ai-video-prompt-generator` (`orchestrate.py plan --edit-style ...`) | Brief + `--edit-style` + opsiyonel `--blueprint` | `prompts.md`, `prompts.json` (`editing.edit_style`), `video_config.json`, `pipeline_state.json` | Format netleştirildi mi, 8–10s / parça, 18–24 kelime tamam mı? **İnsan Kapısı:** Kredi öncesi plan & format onayı. |
| **2** | **AI Video Üretimi** | `orchestrate.py generate` + Browser Agent (`Google Flow`) veya `higgsfield` CLI *(`faceless_motion` / `threejs_diorama` ise atlanır)* | `prompts.json` + `@SahneRef` (`--vision on` uyumlu) / `@Me` | `flow_browser_job.json` → indirilen ham `.mp4` klipleri *(dış sesli formatlarda Gemini 3.8 Flash TTS seslendirme)* | `verify-part --vision on` (`gemini-3.8-flash` kimlik + arka plan kapısı). **İnsan Kapısı:** Google login/CAPTCHA, `--dry-run` onayı ve gerçek kişi yüzü/görünümü varsa kişilik hakkı onayı (`orchestrate.py consent`, SEC-8). |
| **3** | **Otomatik İçe Alma & Doğrulama** | `orchestrate.py ingest` + `check-raw` + `verify-part --vision on` *(A-Roll gerekiyorsa)* | İndirilen `.mp4` dosyaları + referans görsel | `part1.mp4`, `part2.mp4`, ... (`prompts.json` `verified`; geçmeyen parça `rejected`) | Planlı parçalar için 9:16 dikey (ekran döndürmesi dahil), ses akışı ve eksiksizlik (geçmezse `check-raw` exit 2, `run` kurguyu başlatmaz, `next` parçayı yeniden üretip `ingest` etmeyi söyler); süre 5.8–10.5s (uyarı); Gemini Vision karakter skoru $\ge 70$ ve `drift=false`. |
| **4** | **Çok Modlu Post-Prodüksiyon** | `orchestrate.py assemble` (`--engine viral_engine \| hyperframes \| hybrid`) | `part*.mp4` veya `composition/index.html` + `video_config.json` + `master_audio.wav` | `<icerik-slug>.mp4` (`De-AI v3.2`, HyperFrames/Hibrit için `--low-memory-mode` + `crf=19`, `threejs_diorama` için `--browser-gpu`) | Auto-VAD (`<50ms`), `-50ms` Foley, EBU R128 (`-14 LUFS`), hibrit `-g 30` keyframe stitch + 0 safe-zone ihlali. |
| **5** | **Virallik & Yayın Kapısı** | `orchestrate.py audit` (`/video-virality-predictor`) | `<icerik-slug>.mp4` | `virality_report.json`, `pipeline_state.json` (`COMPLETE`) | Kompozit skor $\ge 90/100$, `+faststart`, 1080×1920, 16/17-kare görsel tarama. |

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
└── <icerik-slug>.mp4       ← Yayına hazır 9:16 Master Reels (örn. reels-klonla-3d-diorama.mp4)
```

---

## 3. Otonom Hata Kurtarma ve Eksik Girdi Politikası

| Durum / Engel | Otonom Tepki |
| :--- | :--- |
| **Eksik `screen_record.mp4` (`pip_facecam` / `split_vertical`)** | `orchestrate.py next` bunu `missing_user_inputs` içine yazar; ajan kullanıcıdan ekran kaydını ister veya `standard` moda geçme seçeneği sunar. |
| **Eksik `reference_images`** | `generate` kredi harcamadan `NEEDS_USER_INPUT` döner; kullanıcıdan görseli ister. |
| **Kişilik hakkı onayı yok (`likeness_consent`)** | `next` → `ask_user_for_likeness_consent`; `generate` ve `verify-part --vision on` `exit 2` ile durur. Ajan onay cümlesini gösterir, `consent --confirm` komutunu yalnızca kullanıcı açıkça kabul ederse çalıştırır. |
| **Google Flow oturum / CAPTCHA** | Tarayıcı ajanı durur (`NEEDS_LOGIN` / `NEEDS_CAPTCHA`); kullanıcı panelde giriş yaptıktan sonra aynı `conversationId` üzerinden `send_message` ile devam edilir. |
| **Google Flow `"What's new"` modalı** | Sayfa bir kez yenilenerek temizlenir, akış kesilmez. |
| **`--url` verildi ama `yt-dlp` yok** | Temiz hata mesajıyla `brew install yt-dlp` veya yerel `.mp4` bırakma seçeneği sunulur. |
| **Yatay video / >10.5s klip** | `video-edit` otomatik 9:16 merkez kırpma ve dinamik dilimleme uygular. |
| **Virallik skoru `< 90/100`** | Drop-off raporu okunur; `--tighten-gaps`, kanca/altyazı veya geçiş ayarı güncellenip en fazla 2 kez yeniden render + audit yapılır. |
