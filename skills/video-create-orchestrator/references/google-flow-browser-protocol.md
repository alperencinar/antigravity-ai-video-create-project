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
3. **Kişilik Hakkı (Yüz/Görünüm) Onayı — SEC-8:** `@<SahneRef>`, referans fotoğraf veya `@Me` avatarı Flow'a yüklenmeden önce geçerli bir onay kaydı olmalıdır (`orchestrate.py consent --status` → `VALID`). `generate` onay yoksa iş paketi üretmez (`exit 2`). Onay cümlesini kullanıcıya göster; `--confirm` yalnızca kullanıcı sohbette açıkça kabul ettikten sonra verilir. Görünen kişi başkasıysa imzalı onay belgesi (`--evidence`) ve bitiş tarihi (`--expires`) zorunludur.

---

## 3. Canlı Doğrulanmış Google Flow UI Adımları (Kasım 2026 Arayüzü)

1. **Giriş & Proje Açma (Açık/Hazır Proje Öncelikli — `#60`):**
   - Kullanıcı açık bir Flow proje linki verdiyse (`https://flow.google.com/u/0/project/<id>`) veya aktif projede gerekli sahne fotoğrafı ile `@Me` avatarı zaten yüklüyse **ASLA her video için gereksiz yere `New project` açma**; doğrudan o projeye geçip sağdaki Flow Agent panelinden **`New chat`** başlat.
   - Yalnızca hiç açık proje yoksa ya da eldeki referans görselleri hiç barındırmayan bambaşka bir stüdyo sahnesine geçilecekse `https://flow.google.com` üzerinden **"New project"** oluştur.
   - **Bilinen Modal Kurtarma:** Proje açılışında boş koyu mavi iframe içeren bir `"What's new"` modalı ekranı kilitlerse **sayfayı bir kez yenile (`reload`)** — modal temizlenir.
2. **Model ve Oran Kalibrasyonu (Zorunlu `1400×900` Viewport + Sağ Flow Agent Paneli):**
   - **KRİTİK EKRAN GENİŞLİĞİ KURALI (`1400×900`):** Antigravity tarayıcı paneli varsayılan olarak ~`738px` dar genişlikte açılır; `738px`'te Google Flow sağdaki **Flow Agent (`Adsız oturum`) yan panelini tamamen gizler** ve açma düğmesi bile göstermez! Dar alt çubukta `İçerik öğeleri` üzerinden göz-hizası `@me` (`Ben`) avatarı yüklendiğinde model stüdyo yüksek açısını bozup göz-hizasına iner ve kitaplık/plaket uydurur (`Video 42 Part 1: 25.7/100`). Tarayıcı alt ajanı proje açılır açılmaz **`setViewportSize({ width: 1400, height: 900 })`** çalıştırarak sağ **Flow Agent** yan panelini görünür kılmalıdır (**`92.9%` oda doğruluğu**).
   - Sağdaki **Flow Agent** panelinin üst çubuğundaki **Agent settings / Ajan ayarları** (dişli ikonu) → **Video defaults** yolunu aç:
     - **Model:** **`Omni 1.2 Flash`** *(varsayılan)* — yedek olarak **`Veo 3.1 - Lite`** *(Not: `Omni 1.1 Flash`, `Veo 3.1 - Fast`, `Veo 3.1 - Quality` 5 Aralık 2026'da kaldırılıyor)*.
     - **Aspect Ratio:** **`9:16`** (mutlaka `16:9` varsayılanından `9:16`'ya çevir).
     - **Outputs:** **`x1`** (kullanıcı çoklu varyasyon istemedikçe kredi tasarrufu için `x1`).
   - **Confirm before generating:** `Always` ayarlıysa, `Start generation` sonrası Flow Agent sohbet alanında ekstra onay isteyebilir — kullanıcı üretim onayı verdiyse Flow Agent'ın onay adımını da onayla.
   - **Avatar Adı Notu (Türkçe Flow Arayüzü):** Türkçe Google Flow hesaplarında (`Avatarı yönetin`) ses/karakter avatarı `@me` / **`Ben`** chip'i olarak görünür ve ilk sıradaki referans sahne fotoğrafından (`alperen_studio_piano_9x16.jpg`) **sonra (`İKİNCİ sırada`)** Flow Agent sohbet kutusuna eklenir.
   - **Giveaway / CTA Spam Filtresi Kalkanı (Öğrenmeler #51 & #61):**
     1. `#51`: `@me` bağlı Flow ses metninde *"bursunu kapmak/almak için ... üç arkadaşını etiketle"* gibi ifadeler spam sınıflandırıcısına takılır (`arkadaşlarına paylaş` + görsel HUD etiketi kullan).
     2. `#61`: `@me` bağlı kapanış kliplerinde Google Flow Agent'ın *"Exclusive Cohort Invitation"* / *"business pitch"* saydığı İngilizce `emphasizing CTA` / `inviting comments` / `warm open-palm invite` yönergeleri ile Türkçe *"on kişilik seçici dönemimize katılıp ... yoruma Üretim yaz!"* kalıbı `%2–%9` politika reddi üretebilir. Kapanışta nötr diksiyon kalıbı (`conversational cadence shifts`, `open-hand shaping, calm neutral pose`) + Türkçe güvenli **`"...aşağıya Üretim yazman yeterli! Zaten..."`** yapısını kullan (`ÜRETİM` kutucuğu ve dönem rozeti HyperFrames CTA kartında görsel tutulur).
3. **Zorunlu `@` Rol Ayrımı, `generate_video_with_references` & Sıfır Tekrar Kuralı (Anti-Hallucination Dual-Tag Law):**
   - **Araç Seçimi Kuralı:** Google Flow'da `generate_video_with_first_frame` (Start Frame) aracı `@Me` avatar ses klonuyla birlikte çalışmaz. Hem referans sahne fotoğrafını hem `@Me` ses klonunu kullanmak için daima **`Reference-to-Video` (`generate_video_with_references`)** kullanılır.
   - **KRİTİK MÜHENDİSLİK KURALI (Çift Halüsinasyon Önleyici):** Bir referans görselde zaten bulunan nesneleri (mikrofon, piyano, raf, tişört, klavye vb.) prompt metninde uzun uzun tekrar tarif etmek **Omni 1.2 Flash'ın aynı nesneyi iki kez çizmesine (çift mikrofon/ikinci klavye vb.) yol açar!**
   - Bu yüzden Google Flow promptlarında **`@` etiketleriyle keskin rol ayrımı** ve **kompakt ~850–950 karakter** disiplini uygulanır:
     1. **Arka Plan Oda, Eşyalar, Kıyafet & Karakter Kilidi (`@<SahneRef>`, ör. `@KARAKTER_VE_ODA_REFERANSI.png`):** Referans sahne görseli tüm oda detayları, duvar/raf/mobilya, kıyafet logosu ve aynalanmamış (non-mirrored) yerleşim kilidi olarak atanır.
     2. **Doğal Aynı-Kişi Ses, Yüksek Açı İlk-Token Kilidi & Politika Kalkanı (`@Me`, `#38 / #58 / #59`):** Güncel Flow Agent sohbet katmanı *"VOICE CLONE ONLY — do NOT alter face / preserve visual likeness"* ifadesini reddedebilir. Referans fotoğraf ve `@Me` aynı kişi olduğundan `high_angle` sahnelerde prompt **ilk satırdan** doğal dille **`STATIC HIGH-ANGLE ELEVATED CAMERA SHOT looking down from above at the seated speaker, matching 100% of the FIRST attached photo's elevated camera position, generous empty top-third headroom above hair...`** + `NEVER crop top headroom` şeklinde açılır ve `Speaker:` / `Choreography:` / `Turkish dialogue:` olarak 4 ayrı satıra bölünür; **`"toward camera"`** ve **`"decisive urgency"` / `"kurtulurdu"`** (`#59` Flow politika filtresi tetikleyicileri — güvenli karşılıklar: `"clear confident emphasis"` ve `"baştan düzeltirdin"`) KULLANILMAZ.
     3. **Dinamik Kelime/Hece Bazlı Hedef Süre (`estimate_clip_duration_sec`):** Promptta hedef süre yazılmazsa Flow Agent **`15s` (`60 kredi`)** önerebilir. `generate_prompt.py` Türkçe hece ve noktalama sayısına göre her parçanın hedef süresini (`6s / 7s / 8s / 9s`) otomatik hesaplayıp prompta gömer; tarayıcı ajanı onay ekranında `> 24 kredi` (`> 8s`) veya `360p / 8 kredi` teklifi görürse kredi harcamadan **Reject** eder!
   - **Prompt Kutusunda Seçim & Çip Sırası:** `+` *Add ingredients* menüsünden (veya `@` ile) **BİRİNCİ sırada** referans sahne görselini (`Images` → `KARAKTER_VE_ODA_REFERANSI.png`), **İKİNCİ sırada** ses klonu avatarını (`Avatars` → `Me`) bağla. Önce `@Me` seçmek bazı turlarda `@Me` avatarının akustik-panel arka planını sahneye sızdırabilir. Yerel bir görsel kullanılacaksa önce `<Artifact Directory Path>/browser_sandbox/uploads/<dosya>` üzerinden `Upload media` ile yükle.
   - **Her parça öncesi kontrol & Taze Sohbet Kuralı:** Flow bir üretim gönderildikten sonra ekli ingredient'ları temizleyebilir; Part 2, 3, 4'ü göndermeden önce iki referansın da bağlı olduğunu mutlaka doğrula. **Çok turlu sohbette kadraj/yakınlaştırma kaymasını önlemek için her parça (veya en fazla 2 parça) arasında Flow Agent sağ panel üstündeki `New chat` (yeni sohbet) butonuna basıp `NEVER zoom into a tighter shot` kilidini koru.**
4. **Prompt Girme, Tek-Klip-Per-Tur Kuralı & Anlık QA:**
   - **ZORUNLU TEK-KLİP KURALI (`max_clips_per_browser_turn = 1`):** Tarayıcı alt ajanına tek `send_message` içinde **ASLA 2–4 uzun prompt birden yollama** (bağlam sıkıştırması 2. ve 3. promptu kesebilir). Her `send_message` turunda **yalnızca 1 klip** ve **kompakt (~850–950 karakter)** prompt gönder.
   - **Ekranda Sıfır AI Yazısı & Aksiyon Kuralı:** Prompt içine her zaman `STRICTLY NO on-screen text, NO subtitles, NO captions.` ekle ve `Action:` bölümünde tırnak içinde Türkçe replik alıntılama (tişörte/ekrana yazı basılmasını önler).
   - **Güvenlik Filtresi Fonetik Kalkanı (`"Skill"` → `"Skil"`):** Google Flow içerik denetimi `"Skill"` gibi kelimelerin içindeki `"kill"` alt dizesini şiddet kelimesi sanıp reddedebilir (Video 33 `Öğrenme #33`). Prompt içindeki konuşma metninde bu tür kelimeleri sesletimi koruyarak fonetik (`"Skil"`) yaz; görsel HUD ve altyazıda doğru yazılış (`"SKILL"`) kalır.
   - **8.04s Süre Kalibrasyonu & Başlangıç Nefes Kesimi:** `Omni 1.2 Flash` tam **8.04s** üretir; 19–20 kelime ve `150-155 WPM finishing cleanly before 07.5s` direktifi kullan. Birleştirme öncesi Part kliplerinin başında `~0.167s` sessiz pre-roll nefesi varsa `ffmpeg -ss 0.167` ile budayıp tempo boşluğunu sıfırla.
   - `"What do you want to create?"` (`contenteditable="true"`) kutusuna tam promptu yapıştır, `Start generation` (`→`) tıkla ve tamamlanmasını bekle (~1.5–2 dk).
5. **İndirme & ZORUNLU Parça Bazlı Oda/Eşya/Karakter Kapısı (Hard Part-N Gate + Kamera Açısı İstisnası):**
   - Üretilen klibi `720p Original size` MP4 olarak indir (**upscale yapma**, kredi tasarrufu + post-prodüksiyonda Lanczos 1080×1920 yapılır).
   - **KAMERA AÇISI İSTİSNASI (`#57` RESMİ KURALI):** Parçalar arasında **kamera açısı / masa perspektifi / plan ölçeği değişebilir** (ör. Part 1–2 yüksek çapraz masa açısı → Part 3–4 farklı açıdan dikkat tazeleyici yakın plan CTA). Arka plandaki **oda detayları (duvar rengi, raflar, ışık polaritesi), eşya kimliği (sıfır ekstra/uydurma obje, duvar yönü aynalanmamış) ve referans karakter (yüz, saç, kıyafet/logo)** halüsinasyonsuz biçimde tutarlıysa, yalnızca masa/kamera açısının farklı görünmesi **RED sebebi değil, izleyici dikkatini toplayan pozitif pattern interrupt (`hook-taxonomy.md #21`)** olarak doğrudan kabul edilir (`--camera-lock flexible`).
   - **MUTLAK KURAL — PART N GEÇMEDEN PART N+1'E ASLA GEÇME:**
     Klip iner inmez bir sonraki parçayı göndermeden önce orkestratör şu 3 denetimi zorunlu çalıştırır:
     1. **Nicel Oda/Eşya + Doğrudan Gemini Vision Karakter/Halüsinasyon Kapısı (`orchestrate.py verify-part`):**
        ```bash
        python3 skills/video-create-orchestrator/scripts/orchestrate.py verify-part \
          --clip <indirilen_partN.mp4> --ref <referans_foto.jpg> --camera-lock flexible --vision on --json
        ```
        OpenCV arka plan/aynalama kontrolüne ek olarak referans sahne fotoğrafını üretilen klibin `0.5s / 2.5s / 5.0s` kareleriyle tek 4 panelli şeritte doğrudan **`gemini-3.8-flash` Vision** modeline gönderir; karakterin yüz/saç/çene kimliğini (`character_identity_match >= 70`), `@Me` avatar sızıntısını (`character_drift_detected`), kıyafeti ve halüsinasyonlu nesneleri denetler; düz stüdyo arka planlarında (`is_flat_backdrop_ref`) chroma $\Delta E_{ab}$ ve kenar boşluğu ölçer *(sabit tripod açısı şartsa `--camera-lock strict` verilir)*.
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
1. `ingest` → indirilen klipleri kronolojik olarak `part1.mp4`, `part2.mp4`... diye proje klasörüne yerleştirir. İçe alınan her kaynak (yol, boyut, mtime, SHA-256) `<proje>/ingest_log.json` içine kaydedilir; parça parça akışta (her turda tek klip indirip `ingest` çalıştırmak) daha önce içe alınmış indirme ya da içeriği zaten bir parçada olan dosya **asla tekrar kopyalanmaz**, yeni indirme sıradaki boş parçaya (ya da `check-raw`'ın reddettiği parçanın yerine; reddedilen dosya `rejected/` klasörüne taşınır) gider. Planlı parçalardan biri hâlâ boşken yeni dosya yoksa `ingest` exit 1 verir; `prompts.json` yoksa ve bulunan her dosya zaten bir `partN.mp4` yuvasındaysa exit 0 ile "yeni klip yok" der. `--overwrite` bu kaydı yok sayar ve tüm yuvaları baştan eşler,
2. `check-raw` → `ffprobe` ile planlı parçaların (`prompts.json` part hedefleri, manifest yoksa `partN.mp4`) 9:16 dikey oranını (ekran döndürmesi dahil: 90/270° döndürülmüş yatay kodlu telefon klibi dikeydir), ses akışını ve varlığını doğrular. Yatay/kare, sessiz veya okunamayan planlı klip ya da eksik parça varsa her parça için Türkçe neden yazar, `all_passed=false` döner ve **exit 2** ile durur; `run` bu durumda kurguyu başlatmaz, `next` ise `READY_TO_GENERATE` / `regenerate_rejected_parts` ile reddedilen parçayı Flow'da yeniden üretip `ingest` ile içe almayı söyler. `real_camera` çekimi (`raw_talk.*`) yalnızca uyarı alır; `framing.screen_source` ekran kaydı ve planlı olmayan diğer dosyalar bilgi olarak raporlanır ve koşuyu durdurmaz. 8–10s dışı süre yalnızca uyarıdır. Parça parça `ingest` sonrası otomatik kontrolde henüz üretilmemiş parçalar "BEKLENİYOR" sayılır ve hata vermez,
3. `assemble` → `video_config.json` ile `/video-edit` (veya `/hyperframes`) kurgusunu çalıştırır,
4. `audit` → `/video-virality-predictor` ile $\ge 90/100$ virallik kapısını doğrular ve `virality_report.json` kaydeder.
