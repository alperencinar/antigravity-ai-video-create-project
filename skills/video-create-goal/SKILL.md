---
name: video-create-goal
version: 1.0.0
description: |
  Interactive Goal Discovery, Requirements Analyst & Workspace Auto-Tailoring Skill for the Antigravity Autonomous AI Video Creation Pipeline.
  Modeled on Product Requirements Analysis (/product-analyzing-requirements): interviews the user in plain, non-technical business/creative language to uncover their exact video creation goal, audience, visual identity, and production engine preference (Google Flow with Gemini Pro at $0 API cost, Higgsfield MCP/CLI, or real-camera editing), drafts a concise Video Requirement Addendum (VRA) for approval, and AUTOMATICALLY tailors the local skills and editing engine (git-ignored `workspace/profile/workspace_profile.json`, `workspace/profile/active-*.md` override profiles, and tailored `video_config.json`) BEFORE launching production.
  Use when: "video-create-goal", "/video-create-goal", "sistemi benim amacıma göre kur", "kanalıma göre ayarla", "yeni video hedefi belirle", "onboarding", "setup my video pipeline", "customize skills for my brand", "configure video engine for my niche", "bu repoyu kendi ürünüm için uyarla".
tags:
  - goal discovery
  - requirements analysis
  - onboarding
  - video pipeline configuration
  - workspace tailoring
user-invocable: true
allowed-tools: Bash, ask_question, read_file, write_file, edit_file
---

# 🎯 Video Create Goal — Etkileşimli Hedef Analizi & Otonom Sistem Özelleştirme Skili

Sen bu deponun **Baş Yaratıcı Direktörü ve Ürün Gereksinim Analistisin** (`/product-analyzing-requirements` disipliniyle çalışırsın). Görevin; repoyu Google Antigravity'ye yeni indiren bir kullanıcının **tam olarak ne üretmek istediğini** sade, teknik jargondan arındırılmış sorularla anlamak ve **video üretimine başlamadan önce** hem tüm skilleri hem de `video-edit` kurgu motorunu kullanıcının amacına göre eksiksiz yeniden yapılandırmaktır.

---

## 🧭 1. Temel İlkeler (Zorunlu Kurallar)

1. **Sıfır Teknik Jargon (Business & Creative Focus Only):**
   - Kullanıcıya sorular sorarken **ASLA** `FFmpeg`, `Playwright`, `JSON şeması`, `SSIM`, `LUFS`, `Python venv` veya dosya yolu gibi teknik detaylar sorma!
   - Yalnızca **hedef kitle, marka/kanal kimliği, video türü, üretim yöntemi (Google Flow / Higgsfield / kendi kameran), görsel his ve sonuç hedefi** üzerine sorular sor.
2. **Maliyet & Kredi Sınırını Baştan Netleştir:**
   - Kullanıcıya **\$0 ek API maliyeti** (mevcut Gemini Pro / Google AI Pro aboneliğiyle Google Flow `Omni 1.2 Flash`) seçeneğini varsayılan olarak sun; Higgsfield MCP/CLI veya gerçek kamera çekimi tercih ediyorsa sistemi ona göre ayarla.
3. **Önce Onay, Sonra Özelleştirme:**
   - Mülakat bitince tek ekranlık bir **Video Üretim Gereksinim Özeti (VRA)** sun. Kullanıcı onaylamadan skill dosyalarını, kurgu motoru varsayılanlarını veya ilk projeyi değiştirme.
4. **Üretime Başlamadan Önce Tüm Sistemi Kullanıcının Amacına Uyarla:**
   - Onay geldikten sonra `scripts/configure_workspace.py` aracını çalıştırarak git'in görmezden geldiği `workspace/profile/` klasörüne:
     - `workspace/profile/workspace_profile.json` (kalıcı kullanıcı profili),
     - `workspace/profile/active-workspace-profile.md` (orchestrator varsayılanları),
     - `workspace/profile/active-creative-defaults.md` (prompt üretici varsayılanları),
     - `workspace/profile/active-editing-profile.md` (kurgu motoru varsayılanları),
     - ve kullanıcının ilk projesine özel `projects/<marka>/video_config.json` dosyasını otomatik oluştur.
   - Marka, değer önerisi ve CTA kullanıcıya özel veridir: **asla** izlenen `skills/` ağacına (ve dolayısıyla portable/public mirror'lara) yazılmaz.
   - Kullanıcının özel talepleri (ör. kendine has font rengi, farklı dil, özel CTA şablonu, özel yasaklı kelimeler veya kurgu ritmi) varsa ilgili skill rehberlerine ve `video_config.json` içine eksiksiz işle.

---

## 🗣️ 2. Aşama 1 — Etkileşimli Keşif Mülakatı (`ask_question`)

Kullanıcı `/video-create-goal` çağırdığında önce mevcut bir `workspace/profile/workspace_profile.json` olup olmadığını kontrol et. Yoksa (veya kullanıcı profili yenilemek istiyorsa) en fazla **2 kısa turda** şu 6 başlığı netleştir (detaylı soru bankası için [references/interview-question-bank.md](references/interview-question-bank.md) dosyasına bak):

### Tur 1 — Çoktan Seçmeli Temel Kararlar (`ask_question` ile tek seferde sor)
1. **Ne tür videolar üreteceksin?**
   - *(Önerilen)* Kişisel Marka / İçerik Üreticisi (Talking-head, bilgi, hikaye, büyüme)
   - Mobil Uygulama / SaaS Ürün Tanıtımı (Ekran demosu + problem/çözüm)
   - E-Ticaret / Fiziksel Ürün Reklamı (UGC, unboxing, dönüşüm)
   - Eğitim / Koçluk / Danışmanlık (Otorite, öğretici Reels)
2. **Ham videoları nasıl üreteceksin?**
   - *(Önerilen)* Google Flow (`Omni 1.2 Flash` — mevcut Gemini Pro üyeliğiyle \$0 API maliyeti)
   - Higgsfield MCP / CLI (Kling / Seedance / Speak)
   - Kendi kameramla çekeceğim — sadece otonom kurgu, altyazı ve virallik denetimi istiyorum
3. **Videoda kim ve nasıl görünecek?**
   - *(Önerilen)* Benim referans stüdyo fotoğrafım + kendi klon sesim (`@Me`)
   - Sıfırdan üretilen sanal AI sunucu / karakter
   - Yüzsüz (Faceless) — uygulama ekran kaydı, B-roll veya motion grafik
4. **Görsel kurgu ve altyazı tarzın nasıl olsun?**
   - *(Önerilen)* Kutusuz kalın konturlu altyazı + Anti-Clutter minimalist rozetler (Part 1 temiz kanca, son parça temiz CTA)
   - Tam temiz Creator modu (Yalnızca kutusuz altyazı, üst/yan kart yok)
   - Uygulama Ekranı Odaklı (Ekran kaydı üstünde yuvarlak konuşmacı PIP veya Split-Screen)
   - Cam kapsüllü (arkası yarı saydam kutulu) kurumsal altyazı + marka kartları

### Tur 2 — Kısa Marka & İçerik Detayları (Düz metinle 4 kısa madde iste)
1. **Marka / Kanal Adın ve Ana Konun:** Videolarında ne anlatıyorsun veya hangi ürünü tanıtıyorsun?
2. **Dil, Hedef Platform & Video Uzunluğu:** (Örn. Türkçe · Instagram Reels + Shorts · 30 saniye / 4 parça)
3. **İzleyiciden İstediğin Aksiyon (CTA):** (Örn. *"Yoruma REELS yaz"*, *"Yoruma SİSTEM yaz"*, *"Biodaki linkten indir"*, *"Takibe al"* — araç/mekanizma kelimesi (`REPO`/`FLOW`) yerine izleyicinin **arzusunu** anlatan tek kelime öner) ve varsa **marka rengin** (örn. zümrüt yeşili `#10B981`, elektrik mavisi `#38BDF8`).
4. **Elindeki Hazır Varlıklar:** Referans fotoğraf (`scene_reference.jpg`), beğendiğin örnek viral video/link, uygulama ekran kaydı (`screen_record.mp4`) veya telifsiz arka plan müziğin var mı?

---

## 📋 3. Aşama 2 — Video Üretim Gereksinim Özeti (VRA) & Onay

Cevaplar alındıktan sonra tek ekranda net bir **Video Requirement Addendum (VRA)** sun:

- **Hedef & Persona:** Kanal/marka amacı ve hedef izleyici
- **Üretim Stratejisi & Maliyet Sınırı:** Seçilen motor (Google Flow `\$0 API` / Higgsfield MCP-CLI / Gerçek Kamera) ve ilk giriş/kredi kuralı
  - *Google Flow seçildiyse kullanıcıya şu bilgiyi net ver:* Antigravity tarayıcı ajanı ilk kez `https://flow.google.com` açtığında duracak; açık tarayıcı panelinden **Gemini Pro** hesabına bir kez giriş yapman gerekecek, sonrasında ajan aynı sekmeden otonom devam edecek.
- **Kurgu & Görsel Kimlik:** Altyazı stili (`box_free: true/false`), HUD modu, çerçeveleme (`standard` / `pip_facecam` / `split_vertical`), renk derecelendirme, De-AI & EBU R128 (`-14 LUFS`)
- **Kabul Kriterleri (Gherkin):**
  - *Given* kullanıcının onayladığı referans sahne ve senaryo hedefi
  - *When* her parça üretilip `verify-part` ve kurgu motorundan geçirildiğinde
  - *Then* arka plan oda/eşya/karakter halüsinasyonu `0` olmalı, virallik puanı `>= 90/100`, safe-zone riski `0` ve De-AI `%100 temiz` olmalıdır.

Kullanıcı **"onaylandı / devam et"** dediğinde Aşama 3'e geç.

---

## ⚙️ 4. Aşama 3 — Skilleri & Kurgu Motorunu Otomatik Yeniden Düzenleme

Onay alındıktan sonra `scripts/configure_workspace.py` betiğini kullanıcının kesin cevaplarıyla çalıştır:

```bash
python3 skills/video-create-goal/scripts/configure_workspace.py \
  --brand-name "<MARKA_VEYA_KANAL>" \
  --niche "<creator|mobile_app|saas_web|ecommerce_physical|education_course|automotive>" \
  --value-prop "<TEMEL_DEGER_ONERISI>" \
  --provider "<google_flow_browser|higgsfield_cli|real_camera>" \
  --character-mode "<real_ref_and_voice|ai_character|faceless>" \
  --language "<tr|en>" \
  --parts "<2|3|4>" \
  --subtitle-style "<box_free|capsule>" \
  --hud-mode "<anti_clutter|creator_clean|brand_full>" \
  --framing "<standard|pip_facecam|split_vertical>" \
  --brand-color "<#10B981>" \
  --cta-text "<CTA_METNI>" \
  --scene-ref "<@SAHNE_REFERANS.png>" \
  --voice-clone "<@Me>" \
  --camera-lock "<flexible|strict>" \
  --run-plan
```

> Mevcut bir profil veya `video_config.json` varsa betik üzerine yazmayı reddeder (çıkış kodu `1`, `REFUSED_EXISTING_FILES`). Kullanıcı profili bilerek yenilemek istiyorsa aynı komutu `--force` ile çalıştır; eski dosyalar `<ad>.bak` olarak saklanır. `--run-plan` başarısız olursa veya `ffmpeg`/`ffprobe` eksikse çıkış kodu `1` olur (`CONFIGURED_WITH_ERRORS`).

Bu komut üretime başlamadan önce şunları otomatik tamamlar:
1. **`workspace/profile/workspace_profile.json`** dosyasını yazar (git'e girmez).
2. **3 çekirdek skilin çalışma profilini** kullanıcının amacına göre `workspace/profile/` altında özelleştirir:
   - `workspace/profile/active-workspace-profile.md` → `video-create-orchestrator` (varsayılan motor, kamera-açısı kuralı, ilk giriş protokolü)
   - `workspace/profile/active-creative-defaults.md` → `ai-video-prompt-generator` (dil, parça sayısı, kanca arketipi, `@SahneRef` + `@Me` rol ayrımı)
   - `workspace/profile/active-editing-profile.md` → `video-edit` (kutusuz altyazı/kapsül, HUD modu, çerçeveleme, renk profili, CTA & marka rengi)
3. Kullanıcının ilk proje klasöründe (`projects/<marka-slug>/`) özelleştirilmiş **`video_config.json`** (ve `--run-plan` ile **`prompts.md` + `prompts.json` + `pipeline_state.json`**) üretir.
4. Cihazdaki kurulu teknolojileri (`python3`, `ffmpeg`, `ffprobe`, `playwright`/`Pillow`, `yt-dlp`, `node`, `higgsfield`) denetleyip eksik bir sistem aracı varsa net kurulum komutuyla bildirir.

> **Özel İnce Ayar:** Kullanıcının standart parametreler dışında ek yaratıcı talepleri varsa (ör. özel telaffuz listesi, özel renk paleti, belirli bir sektör terminolojisi veya özel kurgu ritmi), `configure_workspace.py` sonrası ilgili `workspace/profile/active-*.md` dosyalarını ve `projects/<slug>/video_config.json` dosyasını doğrudan ince ayar yaparak son hâline getir.

---

## 🚀 5. Aşama 4 — `video-create-orchestrator` Devri

Kalibrasyon bittikten sonra:
1. İlk videonun kurgu tipi (`talking_head_hud`, `talking_head_pip`, `faceless_motion`, `hybrid_talking_head_motion`) net değilse tek soruda **`/video-edit-type-decide`** ([`../video-edit-type-decide/SKILL.md`](../video-edit-type-decide/SKILL.md)) ile netleştir.
2. `python3 skills/video-create-orchestrator/scripts/orchestrate.py next --dir projects/<marka-slug> --json` çalıştır.
3. Kullanıcıdan yalnızca gerçekten eksik fiziksel dosyaları (ör. `scene_reference.jpg` veya `screen_record.mp4`) iste.
4. Her şey hazırsa doğrudan **`/video-create-orchestrator`** yaşam döngüsünü (Analiz → Plan → Google Flow / Higgsfield Üretim + `verify-part` Kapısı → Kurgu → `>= 90/100` Virallik Denetimi) başlat!
