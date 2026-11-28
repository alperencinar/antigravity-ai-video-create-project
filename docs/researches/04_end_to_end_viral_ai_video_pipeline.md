# 04. Uçtan Uca Viral Yapay Zeka Video Üretim Pipeline'ı ve Hazır Prompt Şablonları

> **Kapsam:** Fikirden yayına 6 aşamalı AI video üretim fabrikası (Script -> Hero Asset -> Motion Generation -> Sound Design -> Post-Production -> A/B Scale), I2V vs T2V mimari karşılaştırması ve Higgsfield / Google Veo için kopyala-yapıştır prompt kütüphanesi.

---

## 1. 6 Aşamalı Viral Video Üretim Fabrikası (The Assembly Line)

Viral bir yapay zeka videosu tek bir komutla rastgele üretilmez. Profesyonel pazarlama ekipleri modüler bir üretim hattı (production pipeline) işletir.

```mermaid
flowchart LR
    A[1. Fikir & Kanca<br/>LLM / Senaryo] --> B[2. Hero Asset<br/>FLUX / Midjourney]
    B --> C[3. Hareket & Animasyon<br/>Higgsfield / Google Veo]
    C --> D[4. Ses Mühendisliği<br/>ElevenLabs & Foley SFX]
    D --> E[5. Post-Prodüksiyon<br/>CapCut / Submagic / Kurgu]
    E --> F[6. Dağıtım & A/B Test<br/>1 Gövde, 3 Kanca]
```

---

### Adım 1: Viral Kanca ve Senaryo Üretimi (LLM Katmanı)
* **Kullanılan Araçlar:** Claude 3.7 / ChatGPT-4o / DeepSeek.
* **Uygulama:** "1 Gövde, 3 Kanca" kuralına göre metin yazılır.
  * 0:00 - 0:03 sn: 3 farklı psikolojik kanca varyantı (Contrarian, Spesifik Sayı, POV).
  * 0:03 - 0:15 sn: Sorunun büyümesi ve bilişsel gerilim.
  * 0:15 - 0:25 sn: Ürün/Çözüm sunumu ve değer aktarımı.
  * 0:25 - 0:30 sn: Kapanış ve ilk kancaya bağlanan sonsuz döngü cümlesi.

### Adım 2: Hero Asset ve Başlangıç Karesi Üretimi (Görsel Katmanı)
* **Kullanılan Araçlar:** FLUX.1 Pro, Midjourney v6.1 veya Ideogram (metin/logo gereken yerler için).
* **Kritik Kural:** Video difüzyon modeline asla sıfırdan ürün veya insan çizdirilmez. Ürünün ambalajı, stüdyo aydınlatması ve kadrajı bu aşamada 4K olarak kilitlenir. Dikey format için `9:16` veya `3:4` oranında üretilir.

### Adım 3: Hareket ve Kamera Animasyonu (Video Difüzyon Katmanı)
* **Kullanılan Araçlar:**
  * **Higgsfield AI (Shorts Studio / DoP):** UGC tarzı videolar, hızlı ritimli sosyal medya akışları, insan odaklı kancalar ve karakter tutarlılığı (Soul ID).
  * **Google Flow (Veo 3.1):** Lüks sinematik B-roll, karmaşık akışkan/materyal fizikleri, 4K master kalitesi ve iki sabit görsel arası (Start/End Frame) dönüşümler.
* **Kritik Kural:** Image-to-Video (I2V) modu seçilir. Sadece kamera vektörü ve mikro-eylemler tanımlanır.

### Adım 4: Ses Tasarımı, Dublaj ve Foley Katmanı (İşitsel Katman)
* **Kullanılan Araçlar:** ElevenLabs (Seslendirme), Udio / Suno (Özgün Arka Plan Ritmi), Splice / FreeSFX (Foley).
* **Uygulama:**
  * ElevenLabs hızı `1.08x` yapılır.
  * Konuşmanın arkasındaki müzik `-20 dB` seviyesine çekilir (Ducking).
  * İlk saniyedeki kamera zumuyla senkronize `Whoosh` ve bas vuruşu (`Sub-Hit`) eklenir.

### Adım 5: Post-Prodüksiyon ve Kurgu (Pacing & Typography)
* **Kullanılan Araçlar:** CapCut Desktop, DaVinci Resolve veya Submagic.
* **Uygulama:**
  * Plan süreleri 1.5 - 2.2 saniyeye kırpılır.
  * Dinamik kinetik altyazı (kelime başına 1-2 kelime, fosforlu renk vurgusu) eklenir.
  * 15. saniyede ekran üzerine grafik veya B-roll punch-in atılır.
  * Videonun son karesi ile ilk karesi arasında sıfır atlama olacak şekilde döngü kapatılır.

### Adım 6: Dağıtım ve A/B Kanca Testi
* Aynı video gövdesi 3 farklı ilk 3 saniyelik kanca klibiyle 3 ayrı video olarak paketlenir ve TikTok / Reels / Shorts'a yüklenir.
* İlk 2 saatteki "Viewed vs Swiped Away" (%75 üzeri hedef) verisine bakılarak kazanan varyant belirlenir ve reklam bütçesi ona aktarılır.

---

## 2. Text-to-Video (T2V) vs. Image-to-Video (I2V) Karşılaştırma Matrisi

| Kriter | Text-to-Video (T2V) | Image-to-Video (I2V) | Ticari Etki |
| :--- | :--- | :--- | :--- |
| **Görsel Kalite Kontrolü** | Düşük (Yapay zekanın rastgele kararına bağlı) | **%100 Kontrol Edilebilir** (Hero görsel önceden onaylanır) | Marka kimliği korunur |
| **Tipografi ve Logo Kararlılığı** | %90 Başarısız (Harfler erir, deforme olur) | **%95 Başarılı** (Görseldeki logo ve etiket sabit kalır) | Ürün net anlaşılır |
| **Üretim Maliyeti (Kredi İsrafı)** | Çok Yüksek (İstenen kare için 15-20 render) | **Çok Düşük** (1-2 denemede ticari sonuç) | %300 Bütçe Tasarrufu |
| **Kamera Yörüngesi Hassasiyeti** | Tahmin edilemez kamera kaymaları | **Net Vektör** (DoP veya Veo koordinatları) | Profesyonel sinema hissi |
| **Önerilen Kullanım Alanı** | Soyut rüya sahneleri, konsept B-roll | **Ürün lansmanı, UGC reklamı, e-ticaret, mobil uygulama** | Standart İş Akışı |

---

## 3. Hazır Prodüksiyon Prompt Şablonları (Copy-Paste Kütüphanesi)

Aşağıdaki şablonlar, Higgsfield DoP ve Google Veo 3.1 motorlarının en yüksek verimle çalıştığı teknik parametrelerle optimize edilmiştir.

---

### Şablon 1: E-Ticaret Lüks Ürün Lansmanı (Parfüm, Kozmetik, İçecek)

* **Önerilen Motor:** Google Flow / Veo 3.1 (I2V Modu)
* **Başlangıç Karesi (Hero Asset):** Siyah mermer kaide üzerinde duran, üzerinde su damlacıkları olan lüks ürün şişesi.
* **Video Üretim Promptu:**
```text
Slow 360-degree orbital camera rotation around the product, shot on 85mm anamorphic lens, shallow depth of field. Soft volumetric lighting highlighting specular glass reflections and delicate condensation droplets slowly trickling down the bottle surface. Elegant atmospheric micro-mist floating in the background, sharp focus locked on the product label. Native audio: crisp sound of mist atomizing and subtle ambient low-frequency luxury tone.
```
* **Kamera Ayarı:** `Orbit 360`, Hız: `Slow`, Odak: `Locked Center`.

---

### Şablon 2: Viral UGC Problem-Çözüm Reklamı (Mobil Uygulama / SaaS)

* **Önerilen Motor:** Higgsfield AI (Soul ID + Shorts Studio 9:16)
* **Başlangıç Karesi (Hero Asset):** Elinde akıllı telefon tutan, kameraya şaşkınlıkla bakan 20'li yaşlarında yaratıcı/influencer (Soul ID ile eğitilmiş).
* **Video Üretim Promptu:**
```text
Crash zoom into subject's face at 0.5s, subject's expression shifts from frustrated to amazed, eyes widening as they glance down at the illuminated smartphone screen. Handheld dynamic smartphone camera movement, natural daylight bedroom lighting, sharp eye contact with the viewer. Maintain exact facial geometry, high kinetic momentum.
```
* **Kamera Ayarı:** `Crash Zoom` -> `Handheld Shake (Minimal)`.
* **Kanca Metni (Altyazı):** "Bunu bilmek resmen hile gibi..."

---

### Şablon 3: Otomotiv & Araç Tanıtımı (B-Roll ve Detay)

* **Önerilen Motor:** Google Veo 3.1 veya Higgsfield DoP (I2V)
* **Başlangıç Karesi:** Gün batımında ıslak asfaltta duran spor bir aracın 3/4 ön profili.
* **Video Üretim Promptu:**
```text
Low-angle tracking dolly push-in toward the front grille and aerodynamic carbon fiber splitter. Twilight golden hour 3200K lighting reflecting across the metallic paint finish and wet asphalt reflections. Subtle exhaust steam rising, dramatic anamorphic horizontal lens flare across frame. Cinematic 35mm lens, Kodachrome color grading. Native audio: low guttural engine rumble and tires gripping damp road.
```
* **Kamera Ayarı:** `Low-angle Pedestal Dolly In`.

---

### Şablon 4: Moda & Kombin Dönüşümü (Stop-Motion / Claymation Stili)

* **Önerilen Motor:** Higgsfield Shorts Studio (Preset: `Claymation` veya `Bold Urban`)
* **Başlangıç Karesi:** Sade bir kıyafetle sokakta duran model.
* **Video Üretim Promptu:**
```text
Rapid snap-cut transition, subject executes a micro-jump in place, wardrobe instantly morphs into high-fashion streetwear with textured claymation physics. Camera maintains locked tripod frontal framing, high-speed 1.5s visual transformation, vibrant high-contrast urban background with subtle chromatic aberration.
```
* **Kurgu Hilesi:** Tam zıplama anında 0.1 saniyelik flaş efekti ve bas vuruşu (Sub-Hit).

---

### Şablon 5: Şok Edici Görsel Kanca (Pattern Interrupt / Uncanny Physics)

* **Önerilen Motor:** Google Veo 3.1 (T2V veya I2V)
* **Başlangıç Karesi:** Ahşap masa üzerinde duran kahve fincanı.
* **Video Üretim Promptu:**
```text
Defying gravity, freshly brewed dark espresso droplets levitate upward in slow motion from the porcelain cup into the air, coalescing into glowing floating spheres. Macro extreme close-up at 100mm, intense morning directional sunlight creating caustic light patterns. Camera slowly tilts upward following the ascending liquid particles. Native audio: reversed liquid dripping sound followed by a deep acoustic riser.
```
* **Kullanım Amacı:** İlk 1 saniyede kaydırmayı %90 oranında durduran görsel illüzyon.

---

## 4. Viral Kurgu Zaman Çizelgesi Şablonu (30 Saniyelik Master Formül)

| Zaman Aralığı | Ekran Durumu | Kamera / Efekt | Ses Katmanı |
| :--- | :--- | :--- | :--- |
| **00:00 - 00:01.5** | Şok Edici Kanca Görseli / Flaş Metin | Crash Zoom / Punch-in | Yüksek Sesli Whoosh + Bas Vuruşu + Kanca Cümlesi |
| **00:01.5 - 00:04** | Problem Tanımı (İzleyicinin Acı Noktası) | Dolly-in / El Kamerası | Konuşma (1.08x) + Hafif Riser |
| **00:04 - 00:09** | Geleneksel Yöntemin Neden İşe Yaramadığı | Hızlı B-Roll Kesmesi (1.8s) | Arka Plan Müziği (-22 dB) |
| **00:09 - 00:16** | Çözümün Açıklanması / Ürünün İlk Görünümü | 360 Orbit veya Jib Çekimi | Tatmin Edici Mekanik Ses / ASMR Efekti |
| **00:16 - 00:23** | Somut Kanıt / Sayısal Çıktı / Arayüz Demosu | Ekran Kaydı + Dinamik Grafik | "Bunu yaptığınız an..." vurgusu |
| **00:23 - 00:28** | Çözümün Can Alıcı Sırrı (Payoff) | Makro Yakın Plan | Müzik doruk noktası |
| **00:28 - 00:30** | Sonsuz Döngüye Ulanan Kapanış Cümlesi | İlk Kareye Match-Cut | Cümle bitişi doğrudan 00:00'daki kancaya akar |
