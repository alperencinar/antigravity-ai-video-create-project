# De-AI Karşı Tedbirler ve Sensör Emülasyonu Kılavuzu (v3.0)

Bu referans dokümanı; sosyal medya yapay zeka tespit radarlarını (C2PA, SynthID, 2D-FFT, LipForensics, vocoder anomalileri) kırmak için geliştirilen matematiksel ve pratik karşı tedbirleri detaylandırır.

---

## 1. Lanczos Sinc Faz Kaydırması & Harmonik Mikro-Drift

### 1.1. Lanczos Alt-Piksel Yeniden Örnekleme
* **Prensip:** Sinc çekirdeği ($L(x) = \text{sinc}(x)\text{sinc}(x/a)$) kullanan Lanczos enterpolasyonu, piksel matrisini alt-piksel düzeyinde yeniden örneğe tabi tutar.
* **Etki:** Transposed convolution'ın yarattığı simetrik 2D-FFT tepe noktalarını dağıtır ve Fourier spektrumunu doğal fiziksel kamera dağılımına yaklaştırır.
* **FFmpeg Parametresi:** `scale=1080:1920:flags=lanczos`

### 1.2. Harmonik Sub-Pixel Mikro-Drift (Anti-SynthID)
* **Prensip:** 1000'den fazla kare içeren videolarda SynthID filigranının Merkez Limit Teoremi ($\sqrt{T}$) uyarınca birikmesini önlemek için piksellere zaman değişkenli harmonik kayma enjekte edilir:
  $$\Delta x(t) = A \cdot \sin(2\pi \cdot f_x \cdot t), \quad \Delta y(t) = A \cdot \cos(2\pi \cdot f_y \cdot t)$$
  Burada $A = 1\text{px}$, $f_x = 0.35\text{Hz}$, $f_y = 0.25\text{Hz}$.
* **Etki:** Her karede piksel koordinatları sub-pixel düzeyinde kaydığı için SynthID dedektörünün kareler arası korelasyonu çöker.

---

## 2. Otonom Yüz Kırıcı Motor (Face-Break Engine)

* **Prensip:** `LipForensics`, `SyncNet` ve `FakeCatcher` biyometrik modelleri, sentetik yüz dinamiklerini ve fonem-visem uyumsuzluğunu kanıtlamak için kesintisiz 25-75 kare ($1.0 - 2.5\text{s}$) yüz görünürlüğüne ihtiyaç duyar.
* **Karşı Tedbir Kuralı:** Kesintisiz açık yüz süresi **asla 3.5 saniyeyi geçemez**.
* **Uygulama:**
  - Kurgu motoru video süresince yüzün açık kaldığı pencereleri hesaplar.
  - Açık kalan aralık $3.5\text{s}$ sınırını aştığı anda, konuşulan içerikle eşleşen yüksek kaliteli Playwright Retina UI kartları (Neural Dashboard, Geleneksel Çekim Çilesi, VAD Spektrumu, Glitch Uyarısı vb.) konuşmacının yüz bölgesine ($Y \in [0.25, 0.65]$) yerleştirilir.
  - Kart ekranda 2.2 - 3.4 saniye kalarak biyometrik takip kuyruğunu sıfırlar.

---

## 3. Zamansal ve Üniform CMOS Sensör Greni (Photon Noise Injection)

* **Prensip:** Işığın kuantum doğası gereği fiziksel kamera sensörlerine (CMOS/CCD) çarpan fotonlar Poisson dağılımına uyar. AI difüzyon modellerinin pürüzsüzleştirme (denoising) adımları ise yüzeylerde plastik bir homojenlik bırakır.
* **Etki:** Zamana bağlı (`t`) ve üniform (`u`) fotonik gürültü enjekte ederek difüzyon modelinin plastik pürüzsüzlük platosu kırılır.
* **FFmpeg Parametresi:** `noise=alls=6:allf=t+u`

---

## 4. Analog S-Curve Pozlama ve Gamut Kalibrasyonu

* **Prensip:** Fiziksel kamera sensörleri ve analog film emülsiyonları doğrusal olmayan (non-linear) ışık tepki eğrilerine (S-Curve) sahiptir. AI modelleri ise sıklıkla doğrusal dinamik aralıkta kalır.
* **Etki:** Kontrastı 1.05x, parlaklığı +0.015EV, doygunluğu 1.04x ve gamayı 1.02 ayarlayarak organik bir ton eğrisi oturtulur.
* **FFmpeg Parametresi:** `eq=contrast=1.05:brightness=0.015:saturation=1.04:gamma=1.02`

---

## 5. Katman 5 Akustik Vocoder Arındırma (Acoustic Sanitization)

* **Prensip:** İnsan sesinin doğal enerjisi 85 Hz - 8 kHz arasındadır. Nöral vocoder'lar ise 14 kHz üstünde ayna frekansları bırakır ve ses anekoik dijital ortamda yapay şekilde kurudur.
* **Etki:**
  - `highpass=f=75`: Sentetik sub-bass uğultusunu ve DC ofsetini keser.
  - `lowpass=f=13500`: Vocoder ultrasonik çınlamalarını yok eder.
  - `aecho=0.8:0.88:38:0.04`: 38 ms gecikmeli, %4 ıslak erken oda yansıması (Room Impulse Response) enjekte ederek kuru yapaylığı giderir.
* **FFmpeg Filtresi:** `highpass=f=75,lowpass=f=13500,aecho=0.8:0.88:38:0.04`

---

## 6. H.264 SEI NAL Type 6 Sıyırma

* **Prensip:** Video kodlayıcıların bitstream içine gömdüğü kullanıcı verisi paketlerini temizler.
* **FFmpeg Bitstream Filtresi:** `-bsf:v filter_units=remove_types=6`
