# 🌐 Google Flow Browser Agent Execution Protocol (Live-Verified Nov 2026)

Bu kılavuz, Antigravity'nin dahili `browser` alt ajanını (`Model: "flash"`) kullanarak **Veo 3.1 API ücreti ödemeden** kullanıcının mevcut Google AI Pro / Ultra aboneliğindeki **Google Flow** kredileriyle Aşama 2 (`part1.mp4 .. partN.mp4`) kliplerini yarı-otonom / tam-akış üretmesi için canlı doğrulanmış çalışma protokolüdür.

---

## 1. Ön Koşul & İş Paketi
Tarayıcı ajanını çağırmadan önce orkestratör şu komutu çalıştırarak `<proje>/flow_browser_job.json` dosyasını üretir:

```bash
python3 skills/video-create-orchestrator/scripts/orchestrate.py generate \
  --dir projects/<marka>/<proje> \
  --provider google_flow_browser
```

Eğer `prompts.json` içinde yerel referans görseller (`reference_images`) tanımlıysa:
- Eksik dosya varsa **tarayıcıyı açmadan önce** kullanıcıdan iste.
- Mevcut yerel görselleri tarayıcı ajanının yükleyebilmesi için `<Artifact Directory Path>/browser_sandbox/uploads/<dosya_adi>` altına kopyala ve alt ajana yalnızca `<dosya_adi>` adını ilet.

---

## 2. Güvenlik, Oturum ve Kredi Kapıları (Zorunlu Kurallar)
1. **Kredi Harcama Onayı:** Kullanıcı bu tur için açıkça *"sormadan üret"* demediyse, ilk üretim düğmesine (`Start generation`) basmadan önce kaç parça üretileceğini ve model adını (`Omni 1.2 Flash` / `Veo 3.1 - Lite`) kullanıcıya onaylat.
2. **Korumalı Giriş (`accounts.google.com`) ve CAPTCHA Kuralı:**
   - `https://flow.google.com` açıldığında oturum kapalıysa veya `accounts.google.com` / reCAPTCHA doğrulaması çıkarsa **asla atlatmaya çalışma**.
   - Alt ajan anında `NEEDS_LOGIN` veya `NEEDS_CAPTCHA` ile durur.
   - Orkestratör kullanıcıya açık tarayıcı panelinde girişi/doğrulamayı tamamlamasını söyler.
   - Kullanıcı *"hazır / giriş yaptım"* dediğinde **yeni alt ajan açılmaz**; mevcut `conversationId` üzerine `send_message` gönderilerek aynı oturum sekmesinden devam edilir.

---

## 3. Canlı Doğrulanmış Google Flow UI Adımları (Kasım 2026 Arayüzü)

1. **Giriş & Proje Açma:**
   - `https://flow.google.com` adresine git.
   - Yeni proje oluştur (**"New project"**) veya bu video için mevcut açık proje sekmesinde kal.
   - **Bilinen Modal Kurtarma:** Yeni proje açılışında boş koyu mavi iframe içeren bir `"What's new"` modalı ekranı kilitlerse **sayfayı bir kez yenile (`reload`)** — modal temizlenir.
2. **Model ve Oran Kalibrasyonu (Sağ Panel — Agent Settings):**
   - Güncel Google Flow arayüzünde eski alt-bar `Text to Video` menüsü yerine sağda birleşik **Flow Agent paneli (`Untitled session`)** bulunur.
   - Sağ panel üst çubuğundaki **Agent settings** (dişli ikonu) → **Video defaults** yolunu aç:
     - **Model:** **`Omni 1.2 Flash`** *(varsayılan)* — yedek olarak **`Veo 3.1 - Lite`** *(Not: `Omni 1.1 Flash`, `Veo 3.1 - Fast`, `Veo 3.1 - Quality` 5 Aralık 2026'da kaldırılıyor)*.
     - **Aspect Ratio:** **`9:16`** (mutlaka `16:9` varsayılanından `9:16`'ya çevir).
     - **Outputs:** **`x1`** (kullanıcı çoklu varyasyon istemedikçe kredi tasarrufu için `x1`).
   - **Confirm before generating:** `Always` ayarlıysa, `Start generation` sonrası Flow Agent sohbet alanında ekstra onay isteyebilir — kullanıcı üretim onayı verdiyse Flow Agent'ın onay adımını da onayla.
3. **Zorunlu `@` Rol Ayrımı, `generate_video_with_references` & Sıfır Tekrar Kuralı (Anti-Hallucination Dual-Tag Law):**
   - **Araç Seçimi Kuralı:** Google Flow'da `generate_video_with_first_frame` (Start Frame) aracı `@Me` avatar ses klonuyla birlikte çalışmaz. Hem referans sahne fotoğrafını hem `@Me` ses klonunu kullanmak için daima **`Reference-to-Video` (`generate_video_with_references`)** kullanılır.
   - **KRİTİK MÜHENDİSLİK KURALI (Çift Halüsinasyon Önleyici):** Bir referans görselde zaten bulunan nesneleri (mikrofon, piyano, raf, tişört, klavye vb.) prompt metninde uzun uzun tekrar tarif etmek **Omni 1.2 Flash'ın aynı nesneyi iki kez çizmesine (çift mikrofon/ikinci klavye vb.) yol açar!**
   - Bu yüzden Google Flow promptlarında **`@` etiketleriyle keskin rol ayrımı** ve **kompakt ~850–950 karakter** disiplini uygulanır:
     1. **Arka Plan Oda, Eşyalar, Kıyafet & Karakter Kilidi (`@<SahneRef>`, ör. `@KARAKTER_VE_ODA_REFERANSI.png`):** Referans sahne görseli tüm oda detayları, duvar/raf/mobilya, kıyafet logosu ve aynalanmamış (non-mirrored) yerleşim kilidi olarak atanır.
     2. **Yalnızca Ses Klonu Kilidi (`@Me` / `MeAvatar`):** Yalnızca ses klonu / vokal tınısı (**VOICE CLONE ONLY**) için kullanılır; oda, eşya veya kıyafet detaylarını değiştirmesine izin verilmez.
     3. **Metnin Geri Kalanı Sadece Hareket + Diyalogdur:** Prompt gövdesinde yalnızca `00:00.00` eylem başlangıcı, doğal el/mimik jestleri (kadrajı bozan aşırı eğilme/ekran kenarına işaret etme tarifleri yok), fonetik telaffuz çapaları ve birebir Türkçe diyalog yer alır.
   - **Prompt Kutusunda Seçim & Çip Sırası:** `+` *Add ingredients* menüsünden (veya `@` ile) **BİRİNCİ sırada** referans sahne görselini (`Images` → `KARAKTER_VE_ODA_REFERANSI.png`), **İKİNCİ sırada** ses klonu avatarını (`Avatars` → `Me`) bağla. Önce `@Me` seçmek bazı turlarda `@Me` avatarının akustik-panel arka planını sahneye sızdırabilir. Yerel bir görsel kullanılacaksa önce `<Artifact Directory Path>/browser_sandbox/uploads/<dosya>` üzerinden `Upload media` ile yükle.
   - **Her parça öncesi kontrol & Taze Sohbet Kuralı:** Flow bir üretim gönderildikten sonra ekli ingredient'ları temizleyebilir; Part 2, 3, 4'ü göndermeden önce iki referansın da bağlı olduğunu mutlaka doğrula. **Çok turlu sohbette kadraj/yakınlaştırma kaymasını önlemek için her parça (veya en fazla 2 parça) arasında Flow Agent sağ panel üstündeki `New chat` (yeni sohbet) butonuna basıp `NEVER zoom into a tighter shot` kilidini koru.**
4. **Prompt Girme, Tek-Klip-Per-Tur Kuralı & Anlık QA:**
   - **ZORUNLU TEK-KLİP KURALI (`max_clips_per_browser_turn = 1`):** Tarayıcı alt ajanına tek `send_message` içinde **ASLA 2–4 uzun prompt birden yollama** (bağlam sıkıştırması 2. ve 3. promptu kesebilir). Her `send_message` turunda **yalnızca 1 klip** ve **kompakt (~850–950 karakter)** prompt gönder.
   - **Ekranda Sıfır AI Yazısı & Aksiyon Kuralı:** Prompt içine her zaman `STRICTLY NO on-screen text, NO subtitles, NO captions.` ekle ve `Action:` bölümünde tırnak içinde Türkçe replik alıntılama (tişörte/ekrana yazı basılmasını önler).
   - **8.04s Süre Kalibrasyonu:** `Omni 1.2 Flash` tam **8.04s** üretir; 19–20 kelime ve `150-155 WPM finishing cleanly before 07.5s` direktifi kullan.
   - `"What do you want to create?"` (`contenteditable="true"`) kutusuna tam promptu yapıştır, `Start generation` (`→`) tıkla ve tamamlanmasını bekle (~1.5–2 dk).
5. **İndirme & ZORUNLU Parça Bazlı Oda/Eşya/Karakter Kapısı (Hard Part-N Gate + Kamera Açısı İstisnası):**
   - Üretilen klibi `720p Original size` MP4 olarak indir (**upscale yapma**, kredi tasarrufu + post-prodüksiyonda Lanczos 1080×1920 yapılır).
   - **KAMERA AÇISI İSTİSNASI (RESMİ KURAL):** Parçalar arasında **kamera açısı / plan ölçeği değişebilir** (ör. Part 1–2 yüksek çapraz masa açısı → Part 4 samimi göz hizası yakın plan CTA; bu Reels temposu için olumludur). **ANCAK** arka plandaki **oda detayları (duvar rengi, raflar, ışık), eşya detayları (piyano, tek mikrofon, masa/klavye/mouse, sıfır ekstra/çift obje, aynalama yok) ve referans karakter (yüz, saç, kıyafet/logo)** kesinlikle referans fotoğraf ile **%100 aynı** olmalıdır!
   - **MUTLAK KURAL — PART N GEÇMEDEN PART N+1'E ASLA GEÇME:**
     Klip iner inmez bir sonraki parçayı göndermeden önce orkestratör şu 3 denetimi zorunlu çalıştırır:
     1. **Nicel Oda/Eşya & Aynalama Kapısı (`orchestrate.py verify-part`):**
        ```bash
        python3 skills/video-create-orchestrator/scripts/orchestrate.py verify-part \
          --clip <indirilen_partN.mp4> --ref <referans_foto.jpg> --camera-lock flexible --json
        ```
        Sol/sağ arka plan LAB tutarlılığını, oda ışık polaritesini, yatay aynalama durumunu ve fiziksel VAD ses başlangıcını ölçer *(birebir sabit tripod açısı şartsa `--camera-lock strict` verilir)*.
     2. **Görsel Kare Denetimi (`fps=1,tile=4x2` 8-kare contact sheet + `read_file`):** Referans fotoğraf ile üretilen klibin tüm saniyeleri yan yana açılıp **obje-obje fark denetimi (OBJECT-BY-OBJECT DIFF)** yapılır:
        - Arka planda referans fotoğrafta **OLMAYAN tek bir eşya** (ekstra raf, Marshall hoparlör, monitör, ses kartı, ikinci klavye/masa, dikey kitap, tavan kartonpiyeri vb.) var mı? Varsa **ANINDA RED!**
        - Arka plandaki oda detayları ve eşyalar birebir aynı ve aynalanmamış mı?
        - Referans karakter ve kıyafet/logo birebir aynı mı? (Tişört/ekran üstünde yapay AI yazısı YOK mu?)
        - *(Kamera açısı değişimi yukarıdaki 3 şart %100 sağlandığı sürece SERBESTTİR.)*
        - **Sıfır Oda-Kelimesi Kuralı (Diyalog Dahil `"stüdyo"` Yasağı):** Prompt metninde `"dark wall"`, `"floating LED shelves"` gibi arka plan nesnelerinin adını anma **VE** Türkçe konuşma metninin içinde dahi `"stüdyo çekimi"` gibi oda-çağrışımlı kelimelerden kaçın (`"stüdyo"` kelimesi Flow'u dikey YouTube kitaplığı ve plaket uydurmaya itebilir → Video 24 Part 1'de `41.8/100`; `"çekim ve ajans"` ile **`93.7/100`**). Yalnızca `@KARAKTER_VE_ODA_REFERANSI.png` görseline referans ver.
     3. **Whisper Konuşma Doğrulaması:** Kelimelerin eksiksiz ve 8.04s sınırından önce bitip bitmediği kontrol edilir.
   - **Kök Neden Teşhisi & Kendi Kendini İyileştirme Döngüsü (`block_next_part: true`):**
     Eğer arka plan oda detayları, eşyalar veya referans karakter referans fotoğraftaki gibi **DEĞİLSE**:
     1. **Sonraki parçaya (Part N+1) GEÇME!**
     2. Önce **neden saptığını teşhis et** (ör. prompt şişmesi >1.100 karakter, gereksiz nesne tekrarı, `@Me` oda ezmesi, `Action:` içinde tırnaklı Türkçe kelime veya kadrajı bozan jest tarifi).
     3. Promptu kök nedene göre kompaktlaştırıp düzelt, öğrenmeyi `self-learning-log.md` içine kaydet ve **Part N'i yeniden üret** (en fazla 2 otonom deneme; 2 denemede de halüsinasyon sürerse durup kullanıcıya görsel kıyasla danış).
     4. Ancak Part N tüm oda/eşya/karakter şartlarını sağladığında Part N+1 üretimine geçilir.

---

## 4. İndirme Sonrası Otomatik Teslim Zinciri

Tarayıcı ajanı indirdiği `.mp4` dosyalarının yollarını raporladığında orkestratör tek komutla kalan tüm süreci bitirir:

```bash
python3 skills/video-create-orchestrator/scripts/orchestrate.py run \
  --dir projects/<marka>/<proje> \
  --from <indirilen_dosyalar_veya_klasor>
```

Bu komut sırasıyla:
1. `ingest` → indirilen klipleri kronolojik olarak `part1.mp4`, `part2.mp4`... diye proje klasörüne yerleştirir,
2. `check-raw` → `ffprobe` ile 8–10s süre, 9:16 oran ve ses akışını doğrular,
3. `assemble` → `video_config.json` ile `/video-edit` (veya `/hyperframes`) kurgusunu çalıştırır,
4. `audit` → `/video-virality-predictor` ile $\ge 90/100$ virallik kapısını doğrular ve `virality_report.json` kaydeder.
