# AI Video Prompt Architecture Guide (Google Flow & Higgsfield v2.5)

Bu rehber, herhangi bir ürün (mobil uygulama, fiziksel ürün, SaaS, moda vb.) için Google Flow (Veo 3.1) ve Higgsfield AI motorlarında profesyonel reklam promptu derlemenin kurallarını açıklar.

---

## 1. Google Flow / Veo 3.1: 6 Katmanlı Prompt Mimarisi

Veo 3.1, doğal dil yerine film seti direktiflerine duyarlıdır. Prompt daima şu hiyerarşiyle kurulmalıdır:

```text
[1. KAMERA/RİG] + [2. LENS/OPTİK] + [3. DONANIM/ÖZNE] + [4. EYLEM/JEST] + [5. IŞIK/ATMOSFER] + [6. METAFOR & FİZİK] + [7. YEREL SES & DÖNGÜ KÖPRÜSÜ]
```

1. **Kamera & Sanal Teçhizat (Virtual Rig):** İlk 10 kelimede kamera dönüşüm matrisi kilitlenmelidir (`Over-the-shoulder extreme close-up`, `Low-angle 360-degree orbital arc`, `First-person POV`, `Dolly zoom vertigo zolly`).
2. **Lens ve Filtreler:**
   * `CPL Circular Polarizing Filter`: Mobil uygulama ekranlarında ve cam ambalajlarda parlamayı sıfırlar, yazıları netleştirir.
   * `50mm / 100mm Macro Prime Lens`: Sıfır geometrik distorsiyon, pikselsel netlik.
   * `85mm Portrait Telephoto Lens`: Kremsi dairesel bokeh (f/1.8), arka plan sıkıştırması.
3. **Ekran & Donanım:** `2000-nit Super Retina OLED display`, `true OLED emissive luminescence`.
4. **Işık Sıçraması (Bounce Light):** Ekran veya ürün ışığının çevreye vuran renkli yansıması.
5. **UI'dan Gerçek Dünyaya Nedensellik Metaforu:** Ekrana dokunulduğu an gerçek dünyada fiziksel bir dönüşüm gerçekleşmesi (`tap triggers an instantaneous holographic light grid sweeping outward`).
6. **Veo 3.1 & Google Flow Seslendirme & Türkçe Diyalog Kuralı (Zorunlu Katman):**
   - `[SCENE & CAMERA]`: Sahne, kamera açısı, lens, aydınlatma ve karakter aksiyonu.
   - `[TURKISH VOICEOVER & SPOKEN DIALOGUE (LIP-SYNC)]`: Söylenecek tam Türkçe replik, konuşmacı ses profili, duygu/ton ve tam dudak senkronizasyonu direktifleri.
   - `[AUDIO & FOLEY]`: Mekanik sesler, UI sesleri ve ortam ambiyansı.

---

## 2. Higgsfield AI: MCSLA Formülü

Higgsfield promptları metin kalabalığından (prompt crowding) arındırılmalı, ayrık katmanlar prensibine uymalıdır:

$$\text{Higgsfield Prompt} = \mathbf{[M]} \text{odel} + \mathbf{[C]} \text{amera} + \mathbf{[S]} \text{ubject} + \mathbf{[L]} \text{ook} + \mathbf{[A]} \text{ction}$$

* **[M] Model:** `WAN 2.1` (Kamera kontrolü), `Seedance 2.5` (Yüksek hareket), `Soul 2.0` (Karakter).
* **[C] Camera:** Kesin matematiksel kamera fiilleri (`Slow dolly-in`, `Crash zoom`, `360 orbit`, `Crane up`).
* **[S] Subject:** Kimlik katmanı Soul ID ile kilitlenmiş özne referansı.
* **[L] Look:** Aydınlatma ve atmosfer (`Kodak Vision3 500T`, `Chiaroscuro`, `Golden hour 3200K`).
* **[A] Action:** Tekil ve net hareket eylemi.

---

## 3. Kusursuz Sonsuz Döngü Mühendisliği (Seamless Infinite Loop v2.5)

Kısa dikey videolarda izleyicinin videoyu fark etmeden ikinci kez izlemesini sağlayarak **Ortalama İzlenme Yüzdesini (APV) %115 - %145** bandına çıkaran 3 ayaklı döngü kuralı:

```
[Son Parça Kapanışı (16-19s)]                               [Part 1 Açılışı (00:00.00)]
"Peki satıcı sorun yok derse?" ─────(DÖNGÜ KÖPRÜSÜ)─────> "Sakın inanmayın! Ekspertiz..."
           ▲                                                               │
           └──────────────── Algoritmik Döngü (APV > %115) ────────────────┘
```

1. **Sentaktik / Lirik Ulama (Linguistic Loop Bridge):**
   - Son parçanın son repliği bir soru veya açık uçlu merak bağlacıyla biter. Video başa sardığı mikrosaniyede Part 1 açılış kancası bu soruya doğrudan yanıt verir.
2. **Optik Duruş Sıfırlama (Visual SSIM >= 0.85 Posture Reset):**
   - Promptun son 1.5 saniyesine şu emir enjekte edilir:
     `"In the final 1.5 seconds, subject smoothly resets posture, arms, and camera eye-contact to the exact center-framed neutral position of Part 1 Frame 0 (SSIM >= 0.85 loop anchor)."`
3. **Akustik Dikiş (30ms Anti-Pop Audio Ramp):**
   - Ses miksi son 30ms'de sıfır geçişli yumuşak rampa ile biter; video başa sardığı anda Frame-0 sub-bass darbesine dijital patlama/klik olmadan dikişsiz bağlanır.
4. **İşitsel Bağlam Zincirleme & Askıda Kalan Tonlama (Audio Context Chaining & Suspended Intonation):**
   - **Neden Gerekli:** Yapay zeka ses/video modelleri (Google Flow, Gemini Omni, Veo, Gemini TTS), metnin sonuna geldiğinde düşen tonlama (falling intonation / full-stop cadence) uygulayarak "video bitti" tonlamasına geçer.
   - **Çözüm:**
     - Son parçadaki son cümlenin noktası kaldırılır, yerine `--` konur.
     - Modele Part 1'in ilk cümlesi bağlam olarak verilir:
       `CRITICAL AUDIO CONTEXT & INTONATION RULE: This clip forms an INFINITE LOOP. The final words "[LAST_WORDS]--" DO NOT END THE SENTENCE. They are an unfinished dependent clause directly connected to Part 1 opening line: "[PART1_FIRST_LINE]".`
     - Yükselen/askıda tonlama emredilir:
       `Vocal Cadence: On "[LAST_WORDS]", DO NOT DROP PITCH. Maintain a rising, suspended comma intonation with high energy and anticipation, as if about to immediately deliver the next sentence without concluding breath.`
5. **Klon Ses Kilidi & Jenerik Ses Çakışması Kalkanı (Strict Avatar Voice Lock):**
   - Prompt içerisine jenerik ses tarifleri (`energetic Turkish male voice...`) yazıldığında model `@Me` etiketini ezer.
   - Klon ses kullanıldığında prompttaki jenerik ses tarifleri temizlenir ve ses doğrudan etiketlenen kaynağa kilitlenir:
     `Voice Source (STRICT RULE): MANDATORY USE of @Me avatar voice clone. Dialogue by @Me: '...'`

---

## 4. 40 Noktalı Tutundurma & Mikro-Kanca Mimarisi (40-Point Retention Engine Entegrasyonu)

Her yeni senaryo ve çok parçalı prompt üretiminde (`ai-video-prompt-generator`), izleyici kaybını sıfırlamak için 40 teknikten **4 zorunlu istasyon** (+ hook sonrası `#39` merak tırmandırması & `#40` orta-video etkileşim kesmesi) seçilip prompt yapısına kilitlenmelidir:

1. **Açılış İstasyonu (Part 1 Frame 0, 0.0s - 1.5s):**
   * **Grup I'den Zorunlu Seçim:** `#1 Soru`, `#4 Somut Kanıt`, `#7 Karşılaştırma`, `#9 Öncesi/Sonrası`, `#10 Acil Uyarı`, `#11 Sayısal Spesifiklik` veya `#12 Meydan Okuma`.
   * *Kural:* İlk kelime 00:00.00'da başlamalı, ekranda yüksek kontrastlı anahtar kelime yer almalıdır.

2. **Orta Pivot İstasyonu (Part 1 Sonu, 8.0s - 10.0s):**
   * **Grup II'den Zorunlu Bilişsel Döngü:** `#2 Problem Ekleme` (*"Ama tek bir sorun var..."*), `#13 Cevabı Geciktirme` (*"Nedenini söylemeden önce..."*), `#16 Bahsi Yükseltme` (*"Ve daha da kötüsü..."*) veya `#20 Ekstra Fayda` (*"Ama en iyi kısmı bu bile değil..."*).
   * *Kural:* Part 1 asla bir çözümle bitmez; mutlaka Part 2'ye zorunlu geçiş sağlayan retorik merak köprüsüyle bağlanır.

3. **Görsel/Optik Sıfırlama İstasyonu (Part 2 İçi, her 2.0s):**
   * **Grup IV'ten Sinematografik Reset:** `#21 Açı Değişimi`, `#22 B-Roll / Yüz Kırıcı Kart`, `#24 Punch-Zoom 1.18x`, `#26 Format Hibritleme (PIP Facecam + SaaS Ekranı)`.

4. **Kapanış ve Sonsuz Döngü İstasyonu (Part 2 Sonu):**
   * **Grup V'ten Kapanış Köprüsü:** `#28 Sonuç Öncesi Mikro-Duraklama`, `#29 Giriş Kancasına Referans` veya `#30 Yeni Açık Soru` (*"Peki bu nasıl mı oluyor? Çünkü...--"*) $\to$ Part 1 Frame 0 açılışına dikişsiz bağlanır.

---

## 5. Kademeli Değer-Döngü Senaryo Şablonu (The 8-Step Cascading Value-Loop Blueprint)

Kısa dikey videolarda tek kanca yetersizdir; izleyici her bilgi bloğunu aldığında ayrılmak ister. Bu 8 adımlı şablon, her düşüş noktasının önüne bir açık döngü yerleştirerek APV'yi zirveye taşır:

1. **Step 1 - The Hook (0.0s - 1.5s):** Kaydırmayı anında durdurur (Örn: Zaman sıkıştırmalı otorite *"Bunu öğrenmem 10 yılımı aldı ama sana 60 saniyede öğreteceğim"* veya savunma kırıcı *"Bana kodlama yapmanın çok zor olduğunu sakın söylemeyin"*).
2. **Step 2 - The Promise (1.5s - 3.0s):** İzleyicinin videoda ne elde edeceğini netleştirir (*"İşte viral içerik üretmenin adım adım algoritma formülü"*).
3. **Step 3 - Value 1 (3.0s - 8.0s):** İlk hap bilgi/değer paketi hızla sunulur.
4. **Step 4 - Pre-Drop Open Loop 1 (8.0s - 10.0s):** Tam kullanıcı ayrılacakken çıkış kapısı kapatılır: *"Ama bir şey daha var..."* (Part 1 bitiş köprüsü).
5. **Step 5 - Value 2 (10.0s - 18.0s):** İkinci ve daha derinlemesine değer katmanı açıklanır.
6. **Step 6 - Pre-Drop Open Loop 2 (18.0s - 20.0s):** İkinci terk etme eşiğinde en büyük tuzak öne sürülür: *"Ama insanların %90'ının çuvalladığı yer tam olarak burası..."*.
7. **Step 7 - Final Value (20.0s - 28.0s):** Kritik çözüm ve büyük payoff teslim edilir.
8. **Step 8 - CTA / Infinite Loop (28.0s - 30.0s):** DM otomasyonu için tek kelimelik yorum tetiklenir (*"Yorumlara 'formül' yaz, ücretsiz kılavuzu göndereyim"*) ya da Frame 0 kancasına dikişsiz bağlanır.

---

## 6. Sektörel Norm İhlali ve Desen Kesintisi (Niche-Contrast Pattern Interrupt Directives)

Veo 3.1 / Gemini Omni promptları derlenirken izleyicinin otomatik pilotunu (DMN) kırmak için **Sektörel Zıtlaşma (Niche-Contrast)** uygulanmalıdır:

* **Mekansal Kontrast:** Sektörün standart üreticileri masa başında veya ofiste konuşuyorsa, prompt sahnesi beklenmedik bir dış mekan, endüstriyel stüdyo veya 75 derecelik sıra dışı zemin/tavan açısından kurulmalıdır (`low-angle ground-level Dutch angle framing`).
* **Akustik / Ritim Kontrastı:** Sektör aşırı gürültülü ve bağıran müzikle başlıyorsa, Frame 0'da 0.8 saniyelik odaklanmış fısıltı veya mikro-sessizlik ardından ani bir punch-in patlaması emredilmelidir.
* **Görsel Kırılma (Smash Cut / Glitch):** Cümle ortasında veya 2. saniyede beklenmedik bir B-Roll veya glitch geçişiyle görsel tahmin edilebilirlik yok edilmelidir.



