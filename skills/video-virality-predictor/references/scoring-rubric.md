# Virality Scoring Rubric & Evaluation Framework (v2.5)

Bu döküman, `video-virality-predictor` skilinin EBU R128 ses standartları, Farneback optik akış hareket enerjisi, Çok Modlu Sonsuz Döngü (Multi-Modal Loop: Optical SSIM + CTA-Masked Core + Acoustic Tail Ramp) ve ByteDance APV algoritmik modellerine dayanan puanlama mantığını tanımlar.

---

## 1. Ağırlıklı Kompozit Viralite Skoru Formülü (0 - 100)

$$\text{Virality Score} = (0.35 \times H) + (0.25 \times P) + (0.15 \times A) + (0.10 \times L) + (0.10 \times S) + (0.05 \times F)$$

* **$H$ - Kanca Hızı ve Gücü (%35):** İlk 0 - 1.5s içindeki başparmak durdurma (thumb-stopping) gücü, hareket enerjisi sıçraması ($E_{\text{hook}} \ge 1.20\times$) ve sıfır ölü sessizlik.
* **$P$ - Kurgu ve Optik Akış Temposu (%25):** 1.4s–2.4s ortalama plan süresi, kesme sıklığı ve statik boğulma ($\ge 2.0\text{s}$ hareketsizlik) cezaları.
* **$A$ - EBU R128 Ses Dinamikleri (%15):** -14 LUFS hedefi, LRA (Dinamik Aralık) dengesi ve True Peak $< -1.0\text{ dBFS}$.
* **$L$ - Çok Modlu Sonsuz Döngü (%10):**
  - Tam kare ve CTA-Maskeli gövde bölgesinde ($0.05 \le Y \le 0.60$) Yapısal Benzerlik İndeksi ($\text{SSIM}$).
  - HSV renk dağılım korelasyonu.
  - Akustik sınır sürekliliği (son 250ms anti-pop yumuşatması ve başa bağlanma enerjisi).
* **$S$ - Platform Safe-Zone Uyumu (%10):** TikTok ve Reels arayüz (sağ butonlar $X > 81\%$, alt kutu $Y > 75\%$) çakışma kontrolleri.
* **$F$ - Dikey Format Doğrulaması (%5):** 9:16 en-boy oranı.

---

## 2. Algoritmik Döngü ve APV Bonus Modeli (ByteDance & Shorts)

Videonun sonsuz döngü skoru ($L$) belirli eşikleri aştığında Ortalama İzlenme Yüzdesine (APV) otomatik algoritmik bonus çarpanı uygulanır:

| Döngü Skoru ($L$) | Hüküm | APV Çarpanı | Beklenen Algoritmik Etki |
| :--- | :--- | :---: | :--- |
| **$\ge 80$** | **PERFECT_SEAMLESS_LOOP** | **$\times 1.30$ (Maks. %140)** | Kullanıcı videonun bittiğini anlamadan en az 1.3 kez izler. Keşfet akışına kilitlenir. |
| **$60 - 79$** | **THEMATIC_ACOUSTIC_LOOP** | **$\times 1.15$ (Maks. %120)** | Akustik ve tematik süreklilik sayesinde izleyici videoyu tekrar izleme eğilimi gösterir. |
| **$< 60$** | **HARD_CUT_NO_LOOP** | **$\times 1.00$** | Standart tek geçişli izlenme; döngü bonusu uygulanmaz. |

---

## 3. Nöral Benzerlik ve DMN Baskılama Kriterleri

| Metrik | İdeal Değer | Algoritmik Anlamı |
| :--- | :--- | :--- |
| **Kanca Hareket Sıçraması ($E_{\text{hook}} / E_{\text{median}}$)** | **$\ge 1.20\times - 1.6\times$** | İlk 800ms'de istemsiz yönelim refleksini (ventral attention) tetikler. |
| **Ölü Başlangıç Gecikmesi ($t_0$)** | **$< 0.35$ saniye** | 400ms üzeri sessizlik, kullanıcının kaydırma kararı vermesi için yeterlidir. |
| **İç Nefes ve Boşluk Süresi (Silence Gap)** | **$< 0.38$ saniye (İdeal: $0.20 - 0.25\text{s}$)** | Konuşma içi 400ms üzeri duraklamalar video bitti hissi yaratır; Pacing skorundan -8 puan düşürülür (`--tighten-gaps` gerektirir). |
| **Statik Boğulma Süresi (Static Sink)** | **$< 2.0$ saniye** | 2 saniyeden uzun hareketsiz sahneler Varsayılan Mod Ağını (DMN) tetikler; izleyici sıkılır. |
| **EBU R128 Entegre Ses** | **-14.0 LUFS ($\pm 1.0$)** | Platformların ses sıkıştırma veya kısma cezası vermesini engeller. |
| **Döngü Optik & Akustik Skoru** | **$\ge 60 - 85$** | Videonun bittiğini fark ettirmeyerek Ortalama İzlenme Yüzdesini (APV) $>\%100$'e fırlatır. |
| **Safe-Zone İhlal Yoğunluğu** | **$\le \%5$** | Sağ beğeni butonları veya alt yazı kutusunun arkasında kalan metinleri engeller. |
