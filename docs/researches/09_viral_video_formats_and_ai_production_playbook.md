# 2025/2026 Viral Video Formatları & Yapay Zeka Prodüksiyon Kılavuzu

Bu döküman; TikTok, Instagram Reels ve YouTube Shorts platformlarında en yüksek izlenme, tutundurma (retention) ve satış dönüşümü (ROAS) sağlayan **8 temel video formatını**, bunların algoritmik psikolojisini ve **Higgsfield AI, Google Flow / Veo 3.1, ElevenLabs ve LivePortrait** araçlarıyla yapay zekada nasıl uçtan uca üretileceğini açıklar.

---

## 📊 1. Büyük Karşılaştırma: 8 Temel Video Formatı Matrisi

| # | Video Formatı | Psikolojik Kanca & Dinamik | Öne Çıktığı Platform | Dönüşüm (ROAS) | Viralite / Paylaşım |
| :-: | :--- | :--- | :--- | :-: | :-: |
| **1** | **Otantik UGC / Kurucu İtirafı** | Savunmasızlık, samimiyet, reklam kalkanını kırma | **TikTok** (Spark Ads) | **9.6 / 10** | 7.2 / 10 |
| **2** | **Sahte Podcast / Stüdyo Röportajı** | Ödünç alınmış otorite, kulak misafiri olma hissi | **Reels & Shorts** (DM Paylaşımı) | **8.7 / 10** | **8.4 / 10** |
| **3** | **Sokak Röportajı (Vox Pop)** | Merak boşluğu, sokaktaki insanın tepkisini bekleme | **TikTok** (Yorum Savaşları) | 7.9 / 10 | **9.3 / 10** |
| **4** | **Green Screen / İnceleme & Haber** | Somut kanıt (tweet, makale, fatura) üzerinden ifşa | **TikTok & Shorts** | **8.9 / 10** | 8.0 / 10 |
| **5** | **CGI / FOOH (Sürreal Şehir Gösterisi)** | Görsel şok, "Gerçek mi sahte mi?" tartışması | **Instagram Reels** (Görsel PR) | 5.2 / 10 | **9.9 / 10** |
| **6** | **ASMR / Taktil Kutu Açılışı (Unboxing)** | Ayna nöron aktivasyonu, işitsel tatmin | **TikTok & Reels** | **8.5 / 10** | **8.8 / 10** |
| **7** | **POV / Bir Günüm (Day in the Life)** | Ayna hayat, hayranlık ve rutine entegre ürün | **Instagram Reels** (Kaydetme) | 7.8 / 10 | 8.5 / 10 |
| **8** | **"Biz vs Onlar" / Zıtlık Skeci** | Bilişsel kontrast, eski yöntemin acısını abartma | **Reels & TikTok** (Yeniden Hedefleme) | **9.5 / 10** | 7.6 / 10 |

---

## 🎙️ 2. Yapay Zeka ile Sahte Podcast (Fake Podcast) Üretimi

Sahte podcast formatı; izleyicinin reklamlara karşı geliştirdiği "reklam körlüğünü" delerek sanki Joe Rogan veya Diary of a CEO'dan bir kesit dinliyormuş izlenimi veren **en yüksek otorite inşa edici** formattır.

### Kritik Prodüksiyon Adımları:

1. **İkili Ses ve Konuşma Doğallığı (ElevenLabs Conversational AI):**
   * Metin asla reklam diliyle yazılmaz; doğal konuşma pürüzleri (`"Bak olay şu..."`, `[güler]`, `[derin nefes]`, `"Bekle, ciddi misin?"`) eklenir.
   * `Stability`: **%48 - %52** (Sesin robotikleşmesini önler, heyecan dalgalanması sağlar).
   * `Speed`: **1.08x** (Sosyal medya dikkat hızına uygun tempo).
   * Host ve Konuk sesleri arasına 150ms'lik karşılıklı konuşma bindirmeleri (crosstalk / audio ducking) eklenir.
2. **Karakter Tutarlılığı (Higgsfield Soul ID):**
   * Konuşmacı için `soul-id create --soul-2` ile LoRA tabanlı yüz referansı kilitlenir; açı değişimlerinde yüz bozulmaz.
3. **Shure SM7B Mikrofon Sabitleme Hilesi (The Microphone Anchor):**
   * **Psikolojik Etki:** Ağzın hemen önündeki süngerli büyük siyah Shure SM7B mikrofonu, izleyiciye anında *"Bu doğrulanmış bir podcast"* sinyali verir.
   * **Yapay Zeka Stabilite Hilesi:** Canlandırma modelleri (LivePortrait / Hedra / Kling) hızlı konuşmalarda çene ve alt dudak deformasyonuna uğrayabilir. Ajan promptunda mikrofonun ağzın 5 cm önünde sabitlenmesi istendiğinde, mikrofon alt çeneyi kısmen perdeler ve difüzyon modeline rijit bir 3D geometrik referans noktası sunarak **ağız erimesini %100 engeller**.
4. **Aktif Dinleyici B-Roll (Active Listening):**
   * Konuk konuşurken karşı tarafın başını salladığı, gözlerini kıstığı veya not aldığı 1.5 saniyelik dinleme kesmeleri yerleştirilerek gerçek bir 2 kameralı stüdyo havası verilir.

---

## 📦 3. Higgsfield Marketing Studio: 4 Farklı UGC Modu

| Mod | Senaryo Yapısı | Kamera Açısı | En Uygun Olduğu Alan |
| :--- | :--- | :--- | :--- |
| **`ugc`** | Kanca $\rightarrow$ Kişisel Problem $\rightarrow$ Keşif $\rightarrow$ Rutine Entegrasyon $\rightarrow$ CTA | Göz hizası selfie, 28mm cep telefonu kamerası | Mobil Uygulamalar, Problem Çözen Yazılımlar |
| **`ugc_unboxing`** | 1. Kapalı Kutu $\rightarrow$ 2. Yırtma/Açılış $\rightarrow$ 3. Ürün Yakın Çekim $\rightarrow$ 4. Memnuniyet | Yukarıdan tepe açısı (top-down), makro yakın plan | E-Ticaret, Kozmetik, Fiziksel Tüketici Ürünleri |
| **`product_review`** | Masada Oturan Sunucu $\rightarrow$ Rakiple Karşılaştırma $\rightarrow$ Dürüst Hüküm | 50mm stüdyo masası, bölünmüş ekran araya girmeleri | B2B SaaS, Teknoloji Cihazları, Düşünülerek Alınan Ürünler |
| **`tv_spot`** | Sinematik Kanca $\rightarrow$ 360 Kaide Dönüşü $\rightarrow$ Işık Patlaması $\rightarrow$ Lüks Bitiş | 85mm anamorfik prime lens, Chiaroscuro ışık | Lüks Tüketim, Otomotiv, Parfüm, Prestij Kampanyaları |

---

## 🏙️ 4. Google Veo 3.1 ile FOOH (Faux Out-Of-Home) ve Sürreal 3D

FOOH formatı; devasa gerçeküstü nesnelerin gerçek şehir manzaralarına yerleştirilmesidir (Örn: Boğaz Köprüsü'nün üzerinden geçen dev spor ayakkabı, gökdelenden sarkan dev çanta).

* **Neden Viral Olur?** İzleyicide *"Bu gerçek mi yoksa yapay zeka mı?"* şüphesi doğurur. Yorumlarda yoğun tartışma çıkar ve DM paylaşımı (Sends per Reach) tavan yapar.
* **Veo 3.1 Avantajı:** Akışkanlar mekaniği, rüzgar kumaş fiziği ve 4K Start/End frame enterpolasyonu sayesinde gerçek köprü ve sokak videoları üzerine dev nesneler pürüzsüz gölgelerle (`dynamic cast shadows`) oturtulur.

---

## 🎯 5. Ürün Kategorisine Göre Format Önerisi

### 1. Mobil Uygulamalar (Mobile Apps)
* **Önerilen Format:** **Hibrit UGC + Dinamik Canlı Arayüz + Pattern Interrupt**
  * `kombinlio`: Dolap krizi yaşayan kızın selfie kamerası + parmak şıklatmayla stop-motion kıyafet dönüşümü.
  * `arabal`: Ters köşe tehdit kancası (*"Ekspertize gitmeden önce şu plakayı sorgulatmayanlar..."*) + Islak asfaltta sinematik araba B-roll'u.
  * `dirim`: Sahte Podcast formatında doktorun *"Öğleden sonra 3'te gelen enerji çöküşünün asıl sebebi..."* anlatımı.
  * `iLove`: Kafede oturan çiftin birinci şahıs (POV) ilişkisel testi.

### 2. E-Ticaret ve Fiziksel Ürünler
* **Önerilen Format:** **UGC Unboxing (4 Aşamalı) + ASMR Taktil Sesler**
  * Kargo kutusunun açılma sesleri, kapağın vakumlu foley sesi ve makro ambalaj dokusu.

### 3. B2B ve SaaS Platformları
* **Önerilen Format:** **Green Screen İnceleme veya Ekran Kartlı UGC (`ugc-website-video`)**
  * Kurucunun arka planda gerçek analitik ekranını göstererek *"Haftada 14 saatimizi böyle kurtardık"* demesi.

### 4. Lüks ve Yüksek Bütçeli Hizmetler
* **Önerilen Format:** **Sinematik TV Spot (`tv_spot`) + Otoriter Yönetici Podcasti**
  * 35mm anamorfik lensler, derin tonlu seslendirme, prestij ve kıtlık psikolojisi.
