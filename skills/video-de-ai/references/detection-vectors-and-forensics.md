# Sosyal Medya Yapay Zeka Adli Tıp ve Tespit Vektörleri Kılavuzu (v3.0)

Bu referans dokümanı; TikTok, Instagram Reels ve YouTube Shorts platformlarının yapay zeka video ve ses içeriklerini yakalamak için kullandığı teknik, kriptografik, mekansal ve biyometrik adli tıp (digital forensics) vektörlerini detaylandırır.

---

## 1. Kriptografik ve Konteyner Meta Veri Vektörleri

### 1.1. C2PA (Coalition for Content Provenance and Authenticity)
* **Konteyner Kutusu:** ISO/IEC 19566-5 JUMBF spesifikasyonu gereği MP4/QuickTime konteynerinde `uuid: d8fec3d3-1a24-4123-b67e-e5e84e4a3800` veya doğrudan `c2pa` kutusu olarak yer alır.
* **Manifest İçeriği:** Model üreticisi (OpenAI, Runway, Google, Kling vb.), üretim zamanı, kullanılan yazılım sürümü ve kriptografik X.509 dijital imza zinciri.
* **Platform Reaksiyonu:** TikTok ve Meta, video yükleme anında (0-5 ms) bu kutuyu ayrıştırır; geçerli bir C2PA manifestinde AI eylemi gördüğü an videoyu kalıcı olarak gri **"AI-generated / AI info"** etiketiyle damgalar.

### 1.2. H.264 / H.265 SEI (Supplemental Enhancement Information) NAL Birimleri
* Birçok video kodlayıcı ve yapay zeka aracı, kullanıcı tanımlı verileri (User Data Unregistered SEI Type 5 veya Type 6) video bitstream'inin içine NAL birimi olarak gömer.
* **Kritik Zafiyet:** Standart metadata temizleyiciler (`-map_metadata -1`) bitstream içine müdahale etmediği için SEI Type 6 paketleri canlı kalır ve platform kod çözücüsü tarafından okunabilir.
* **Çözüm:** FFmpeg `-bsf:v filter_units=remove_types=6` ile bitstream seviyesinde sıyırma.

---

## 2. Zamansal Birikim ve SynthID Frekans Vektörleri

### 2.1. DeepMind SynthID ve Merkez Limit Teoremi ($\sqrt{T}$ Kuralı)
* Google Veo ve Imagen tarafından latent uzay örnekleme aşamasında piksel matrisine kazınan frekans filigranıdır.
* **Zaman Boyutunda Birikim:** Tekil bir karede SynthID filigranı tespit eşiğinin altında olsa bile, kare sayısı ($T$) arttıkça dedektörün sinyal-gürültü oranı (SNR) Merkez Limit Teoremi uyarınca $\sqrt{T}$ kat büyür:
  $$\text{SNR}(T) = \sqrt{T} \cdot \text{SNR}_0$$
* 45 saniyelik bir videoda (1071 kare):
  $$\sqrt{1071} \approx 32.7\times \text{ Sinyal Güçlenmesi}$$
* Statik yeniden boyutlandırma (bicubic) uygulandığında koordinat ızgarası her karede aynı konuma denk geldiği için SynthID filigranı sızar.

### 2.2. Mekansal ve Spektral Frekans Vektörleri (2D-FFT)
* **Transposed Convolution Izgara Artefaktları:** DiT ve U-Net mimarileri pikselleri büyütürken periyodik örtüşmeler (checkerboard artifacts) üretir.
* 2D-FFT analizi yapıldığında doğal görüntüler $1/f^\alpha$ güç spektrumuna uyarken; AI videoları ortogonal eksenlerde belirgin simetrik yüksek frekans tepe noktaları (spectral spikes) sergiler.

### 2.3. PRNU (Photo-Response Non-Uniformity) Eksikliği
* Fiziksel kamera sensörlerinde (CMOS/CCD), silikon kristallerinin üretim kusurlarından kaynaklanan sabit bir parmak izi (PRNU) bulunur:
  $$I = I_0 + I_0 \cdot K + \Theta$$
* AI videoları tensör matrislerinden üretildiği için PRNU korelasyonu $PCE \approx 0$ seviyesindedir. Difüzyonun pürüzsüzleştirme (denoising) adımları yüzeylerde plastik bir homojenlik bırakır.

---

## 3. Biyometrik ve Talking-Head Tespit Vektörleri

Sosyal medya platformlarının en gelişmiş sınıflandırıcıları doğrudan konuşan insan yüzlerine odaklanır:

### 3.1. LipForensics ve SyncNet
* **Fonem-Visem Uyumu:** Konuşulan sesin fonemleri ile dudak hareketlerinin (visem) zamansal senkronizasyonunu inceler.
* **Gerekli Pencere:** Modelin sentetik uyumsuzluğu yakalaması için **25 ila 75 kesintisiz kare ($1.0 - 2.5\text{s}$)** boyunca açık ve engelsiz bir yüz görüntüsüne ihtiyacı vardır.
* Yüz aralıksız 40-50 saniye boyunca kameraya konuştuğunda biyometrik sınıflandırıcı puanı hızla 0.99 seviyesine tırmanır.

### 3.2. FakeCatcher ve PPG (Remote Photoplethysmography)
* Doğal insan yüzlerinde kan akışı mikro-renk değişimleri (PPG sinyalleri) yaratır.
* Yapay zeka avatarlarında biyolojik kan dolaşımı sinyali bulunmadığından, optik PPG dalga boyu analizinde sentetik tespit tetiklenir.

---

## 4. Akustik ve Nöral Vocoder Vektörleri

* **Ultrasonik Çınlamalar:** HiFi-GAN, BigVGAN ve Vocos nöral vocoder modelleri, $14\text{kHz} - 22\text{kHz}$ Nyquist bölgesinde yapay ayna frekansları ve faz süreksizlikleri bırakır.
* **Anekoik Kuruluk (Room Impulse Response Yokluğu):** AI sesleri yansımasız dijital ortamda üretilir; gerçek mekanların duvar yansımaları, foley dip gürültüsü ve doğal mikrofon mesafesi dinamiğini barındırmaz.
