# 07. Nöral Viralite Tahmini, Beyin Aktivitesi Modellemesi ve İleri Video Denetim Mimarisi

> **Kapsam:** Higgsfield'ın `brain_activity` (Virality Predictor) nöro-tahminleme mimarisi, Meta FAIR TRIBE v2, ByteDance Monolith/RAD süre arındırma araştırmaları, basit kuralların (heuristics) çöküş nedenleri ve yapay zeka video analizinde yüksek doğruluk sağlayan 5 çok modlu boyut.

---

## 1. Higgsfield `brain_activity` ve Nöro-Tahmin (Neuroforecasting) Nasıl Çalışır?

Higgsfield'ın `virality_predictor` aracı (arka plandaki teknik adı: `brain_activity`), rastgele puan üreten bir yapay zeka promptu değildir. Temeli, hesaplamalı nörobilim ve Meta FAIR'ın **TRIBE v2 (TRImodal Brain Encoder)** gibi modellerine dayanan bir **dijital beyin ikizi simülasyonudur**.

```
[Video Kanalı]  ──> Vision Backbone (V-JEPA / DINOv2) ──┐
[Ses Kanalı]    ──> Audio Backbone (Wav2Vec / Whisper)  ──┼──> Çapraz Dikkat Füzyonu ──> HRF Konvolüsyonu ──> 3D Kortikal Harita (fsaverage5: 20.484 Verteks)
[Metin/Altyazı] ──> Dil Modeli (LLM / OCR / ASR)        ──┘                                                    └──> BOLD Aktivasyon Eğrisi & Viralite Skoru
```

### Beyin Bölgeleri ve Algoritmik Karşılıkları

Higgsfield modeli, videoyu izleyen sanal bir insan beyninin **20.484 kortikal noktasındaki kan oksijen seviyesine (BOLD sinyali)** dayalı aktivasyonunu simüle eder (`.glb` 3D beyin modeli ve `.bin` verteks tamponu üretir):

1. **Görsel Korteks (V1, V2, MT/V5):** Düşük seviyeli duyusal yakalamayı ölçer. Hızlı geçişler, kamçı kaydırmalar (whip-pan) ve yüksek kontrast MT/V5 bölgesini anında ateşler; statik sahnelerde sinyal hızla söner.
2. **İşitsel Korteks (A1, Üst Temporal Girus):** Ses netliğini, vuruşları (transients) ve Foley seslerini ölçer. Ani ses patlamaları (Whoosh, Sub-Hit) yüksek uyarılma üretir.
3. **Dil ve Anlam Ağı (Broca ve Wernicke Alanları):** Anlatının anlaşılırlığını ölçer. İdeal uyarılma saniyede **2.3 - 2.8 kelime (140 - 165 WPM)** bandında gerçekleşir. Daha hızlısı bilişsel darboğaza, daha yavaşı ise dikkat kaybına yol açar.
4. **Dikkat Ağları (DAN & VAN - Dorsal ve Ventral Dikkat):**
   * *İlk 0 - 1.5 saniye (Zirve Kanca):* Ventral ağın yönettiği istemsiz yönelim refleksidir (involuntary orienting reflex).
   * *1.5 - 30 saniye:* Dorsal ağın sürdürdüğü bilinçli odaklanmadır. Kanca istemsiz dikkati yakalamalı, ardından hemen dorsal ağa hikayeyi devretmelidir.
5. **Varsayılan Mod Ağı (Default Mode Network - DMN) — EN KRİTİK NEGATİF METRİK:**
   * DMN (Precuneus ve Medial Prefrontal Korteks), insanın zihni dağıldığında, hayal kurduğunda veya **sıkıldığında** aktive olan beyin bölgesidir.
   * **Algoritmik Karşılık:** Bir videoda DMN aktivasyonu yükseldiği anda, izleyicinin parmağı ekranı kaydırır (Swipe-Away). Başarılı bir viral video, tüm süre boyunca DMN'i baskı altında (suppressed) tutar.
6. **Striatum ve Dopamin Devresi (Nucleus Accumbens - NAcc):**
   * Beklenti ödülünü ve duygusal uyarılmayı temsil eder. Yüksek NAcc aktivasyonu, Instagram'da "Sends per Reach" (arkadaşına DM atma) ve videoyu tekrar izleme (Rewatch Loop) ile doğrudan korelasyona sahiptir.

---

## 2. Basit Kural Tabanlı (Heuristic) Araçlar Neden Yanılır?

Yalnızca FFmpeg ile sahne kesmelerini sayan veya sadece ses seviyesini ölçen basit araçlar, gerçek dünyada **%60'ın üzerinde yanlış pozitif veya yanlış negatif** sonuç üretir:

| Boyut | Basit Kural | Neden Çöker? (Hata Modu) | İleri Çok Modlu / Nöral Model Ne Yapar? |
| :--- | :--- | :--- | :--- |
| **Kurgu ve Kesme Hızı** | "Her 2 saniyede bir kesme yap; 3.5s üzeri planları başarısız say." | **1. Dikkat Yorgunluğu:** Anlamsız ve kaotik açılarla sürekli kesme yapmak izleyicide baş dönmesi ve kaçış yaratır.<br>**2. Güçlü Hikayeyi Cezalandırma:** Yoğun duygusal mimik içeren 12 saniyelik tek plan (single-take POV) anlatım %90 tutundurma alırken, basit kural bunu "statik plan hatası" olarak işaretler. | Görsel sürekliliği, göz bebeği odaklanma noktasını (foveal fixation) ve anlamsal gerilim yayını (narrative tension) birlikte değerlendirir. |
| **Ses Şiddeti (Loudness)** | "Ses seviyesi -15 dB civarındaysa başarılıdır." | **1. Akustik İşkence:** Cızırtılı, patlayan ve aşırı kompreslenmiş bir ses doğru dB verse bile kullanıcı 400ms içinde videoyu kapatır.<br>**2. Dramatik Sessizliği Cezalandırma:** Kancadan önce bilerek bırakılan 0.3 saniyelik dramatik duraklama "ölü sessizlik" sanılır. | EBU R128 (-14 LUFS), Konuşma/Gürültü Oranı (SNR) ve spektral pürüzsüzlüğü analiz eder. |
| **Görsel Hareket** | "Piksel değişim miktarı yüksekse video dinamiktir." | **Kamera Titremesi vs. Gerçek Hareket:** Kötü çekilmiş, sallanan bir el kamerası devasa piksel hareketi üretir ama kalitesiz durur. | Nesne hareket vektörlerini (optical flow) kamera sarsıntısından ayrıştırır. |
| **Metin & Altyazı** | "Ekranda yazı varsa tamamdır." | **Bilişsel Aşırı Yük:** Tüm ekranı kaplayan uzun paragraflar Split-Attention etkisine yol açar; kullanıcı videoyu mu izleyeceğini yazıyı mı okuyacağını şaşırır ve videoyu terk eder. | Kelime kelime kinetik teslimatı (RSVP) ve TikTok safe-zone sınırlarını denetler. |

---

## 3. Gerçek Virallik Tahmininde 5 Temel Boyut

Yüksek doğruluklu bir video denetim motoru şu 5 boyutu hesaplamalıdır:

```mermaid
graph TD
    A[Gelişmiş Video Denetimi] --> B[1. Optik Akış & Foveal Odak]
    A --> C[2. Konuşma Temposu 140-165 WPM]
    A --> D[3. Platform Safe-Zone & Tipografi]
    A --> E[4. Ses-Kurgu Ritim Eşleşmesi Beat-Sync]
    A --> F[5. Döngü Bütünlüğü SSIM & Spektrum]
```

### 1. Optik Akış ve Foveal Odak (Visual Saliency)
* Dikey ekranda (9:16) insan gözü ekranın merkezindeki elips alana (yatayda %40, dikeyde %50) kilitlenir.
* İlk 1.5 saniyedeki hareket enerjisi videonun medyan hareketinden **en az 1.3 kat yüksek** olmalıdır (Thumb-Stopping Spike).

### 2. Konuşma Hızı ve Kanca Gecikmesi
* İdeal hız: **140 - 165 WPM**.
* İlk kelime gecikmesi ($t_0$): Video başladığı andan ilk kelimenin çıktığı ana kadar geçen süre **0.40 saniyeyi geçmemelidir**. İlk 0.4s'de konuşma başlamıyorsa mutlaka bir ses efekti (Whoosh) bulunmalıdır.

### 3. Platform Safe-Zone İhlalleri
* **Alt Tehlike Bölgesi ($Y > 75\%$):** Kullanıcı adı, açıklama metni ve müzik döner bandı.
* **Sağ Tehlike Bölgesi ($X > 81\%, Y \in [32\%, 90\%]$):** Beğeni, yorum, kaydetme ve paylaşım butonları.
* Yazılar bu bölgelere taştığında okunamaz hale gelir ve anında kaydırma tetikler.

### 4. Ses-Kurgu Ritim Eşleşmesi (Beat-to-Cut Synchronization)
* İnsan beyninin çok duyusal bağlanma penceresi (Multisensory Binding Window) **-20ms ile +80ms** arasındadır.
* Sahne kesmeleri müzik vuruşlarına (beats) veya ses patlamalarına (transients) denk gelmelidir:
  $$\Delta t = |t_{\text{kesme}} - t_{\text{vuruş}}| \le 80\text{ ms}$$
* Eşleşme oranı %65'in üzerinde olan videolar %22 daha yüksek tutundurma sergiler.

### 5. Döngü Kalitesi (Visual SSIM & Seam Continuity)
* İlk kare ($F_0$) ile son kare ($F_{\text{son}}$) arasındaki Yapısal Benzerlik İndeksi:
  $$\text{SSIM}(F_0, F_{\text{son}}) \ge 0.85$$
* Son 300ms içinde sesin aniden sıfıra düşmemesi (-45 dBFS altı sessizlik olmaması) ve ilk kareye geçerken dalga boyu patlaması (pop/click) yaşanmaması gerekir.

---

## 4. Sonuç ve Geliştirme Kararı

Basit kural motorumuz, OpenCV ve NumPy kütüphaneleriyle donatılarak **optik akış hareket enerjisi (Farneback optical flow), safe-zone geometrisi, EBU R128 LUFS ses denetimi, ilk/son kare SSIM benzerliği ve ByteDance süre arındırma (duration debiasing)** katmanlarıyla SOTA seviyesine yükseltilmelidir.
