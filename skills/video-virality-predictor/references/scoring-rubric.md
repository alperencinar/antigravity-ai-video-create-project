# Virality Scoring Rubric & Evaluation Framework (v2.8)

Bu döküman, `video-virality-predictor` skilinin EBU R128 ses standartları, Farneback optik akış hareket enerjisi, Çok Modlu Sonsuz Döngü (Multi-Modal Loop: Optical SSIM + CTA-Masked Core + Acoustic Tail Ramp), 40 Noktalı Tutundurma Mühendisliği (Retention Engineering), Bayesian kalibrasyon (`calibrated_weights.json`, gerçek yayın metrikleri girilene kadar pasif) ve ByteDance / Shorts APV kavramından esinlenen sezgisel (heuristic) puanlama mantığını tanımlar. Skorlar ve yüzdeler kalibre edilmiş tahmin değildir; elle belirlenmiş ağırlık ve çarpanlarla hesaplanır.

---

## 1. Ağırlıklı Kompozit Viralite Skoru Formülü (0 - 100)

$$\text{Virality Score} = \lfloor (0.30 \times H) + (0.20 \times P) + (0.15 \times A) + (0.10 \times L) + (0.10 \times S) + (0.10 \times R) + (0.05 \times F) \rfloor$$

*(Not: Kanalın gerçek yayın verileriyle `orchestrate.py calibrate --apply` çalıştırıldığında `calibrated_weights.json` içindeki Bayesian daraltmalı ağırlıklar `--weights auto` modunda bu varsayılanların yerini alır.)*

* **$H$ - Kanca Hızı ve Gücü (%30):** İlk 0 - 1.5s içindeki başparmak durdurma (thumb-stopping) gücü, hareket enerjisi sıçraması ($E_{\text{hook}} \ge 1.20\times$), ilk 3s kesim (`+10`), semantik açılış kancası (`+8`) ve sıfır ölü sessizlik (`> 0.15s` gecikmede `-30`).
* **$P$ - Kurgu ve Optik Akış Temposu (%20):** 1.4s–2.4s ortalama plan süresi (`95`), kesme sıklığı, statik boğulma ($\ge 2.0\text{s}$ hareketsizlik, `-12`/adet, tavan `-30`), iç sessizlik (`>= 0.38s` ise `-8`) ve orta-video açık döngü bonusu (`+8`).
* **$A$ - EBU R128 Ses Dinamikleri (%15):** -18.5 ile -11.0 LUFS aralığı (`+10`, hedef `-14.0 LUFS`), True Peak $\le 0.0\text{ dBFS}$ (aşarsa `-15`).
* **$L$ - Çok Modlu Sonsuz Döngü (%10):**
  - Tam kare ve CTA-Maskeli gövde bölgesinde ($Y: 0\%\text{–}60\%$) Yapısal Benzerlik İndeksi ($\text{SSIM}$).
  - HSV renk dağılım korelasyonu.
  - Akustik sınır sürekliliği (ilk/son 250ms enerji ve anti-pop) + semantik döngü köprüsü bonusu (`+8`).
* **$S$ - Platform Safe-Zone & Kanvas Kenar Uyumu (%10):** 17+ kilit karede TikTok/Reels arayüz (sağ butonlar $X \ge 81\%$, alt kutu $Y \ge 75\%$) çakışması ve 4px sol/sağ kanvas kenar kesilmesi (`RIGHT_EDGE_CLIP`/`LEFT_EDGE_CLIP`) denetimi.
* **$R$ - 40 Noktalı Tutundurma Mühendisliği (%10):** `#1–#40` kanca/merak/sosyal kanıt/döngü sinyalleri (`#39 Early Post-Hook Curiosity` ve `#40 Mid-Roll Engagement` dahil), İlk 2s Sıfır Jargon kalkanı (`-10`) ve Arzu Odaklı CTA kontrolü (`script.txt`, `prompts.json`, `composition/dialogue.json` veya `prompts.md` üzerinden otomatik yüklenir; metin yoksa `60` sabitlenir).
* **$F$ - Dikey Format Doğrulaması (%5):** 9:16 en-boy oranı (`±0.05` tolerans).

---

## 2. Algoritmik Döngü ve APV Bonus Modeli (sezgisel; ByteDance & Shorts kavramından esinlenir)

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
