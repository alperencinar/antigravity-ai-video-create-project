# 01. Kısa Video Algoritmaları, İzlenme Tutundurma (Retention) ve Viralite Mekanikleri

> **Kapsam:** TikTok, Instagram Reels ve YouTube Shorts platformlarının 2025/2026 yılı güncel dağıtım algoritmaları, kanca (hook) psikolojisi, mikro-tutundurma mekanikleri, ses/kurgu mimarisi ve A/B test analitiği.

---

## 1. Platform Dağıtım Algoritmaları ve Sıralama Sinyalleri (2025/2026)

Sosyal medya algoritmaları, "beğeni" veya "yorum" gibi pasif etkileşimlerden uzaklaşarak **mikro-tutundurma (micro-retention)** ve **yüksek niyetli savunuculuk (high-intent advocacy)** sinyallerini merkeze almıştır.

```mermaid
flowchart TD
    A[Video Yayına Alınır] --> B[Tohum Test Aşaması: 200-500 Gösterim]
    B --> C{İlk 1.5-3s Kanca Başarısı?}
    C -- Hayır: Düşüş >40% --> D[Dağıtım Durdurulur: Çöp Havuzu]
    C -- Evet: VVSA >75% --> E[İkincil Halka: 5.000 - 50.000 Gösterim]
    E --> F{Tutundurma & Paylaşım Oranları}
    F -- Tamamlanma ≥70% / DM Paylaşımı ≥3% --> G[Viral Dağıtım Havuzu: 100K - 10M+ FYP / Keşfet]
    F -- Yetersiz Sinyal --> H[Yavaş Dağıtım / Niş Arama İndeksi]
```

---

### A. TikTok Dağıtım Matrisi

| Metrik | Kritik Eşik (Benchmark) | Algoritmik Etki Derecesi | Açıklama |
| :--- | :--- | :--- | :--- |
| **Tamamlanma Oranı (Completion Rate)** | **≥ 70%** (15-30s videolar için) | **Hayati (Gatekeeper)** | 200-500 kişilik tohum kitleden 100K+ kitlesine geçişin anahtarıdır. |
| **Yeniden İzleme / Döngü (Rewatch Loop %)** | **≥ 15% - 20%** | **1.5x - 2.5x Çarpan** | Videonun birden fazla kez izlenmesi yüksek dopamin rezonansını işaret eder. |
| **Paylaşım (Shares - DM / Dış Bağlantı)** | **≥ 2% - 4%** | **5x Ağırlık (En Yüksek)** | WhatsApp, iMessage veya TikTok DM ile gönderim, videonun kültürel para birimi olduğunu gösterir. |
| **Kaydetme / Yer İmleri (Saves/Bookmarks)** | **≥ 3% - 5%** | **4x Ağırlık** | Videonun referans değeri taşıdığını (utility) ve tekrar açılacağını gösterir. |
| **Yorum & Beğeni** | Yorum: 2x, Beğeni: 1x | **Temel / Düşük** | Pasif sinyallerdir; tek başlarına viraliteyi tetikleyemez. |

* **Semantik ve Çok Modlu İndeksleme (Multimodal ASR & OCR):** TikTok’un arama motoru, videodaki konuşmaları (ASR), ekrandaki metinleri (OCR) ve başlık etiketlerini anlık olarak çözümler. Doğru anahtar kelimelerle yapılandırılmış videolar aylar sonra bile arama trafiği üzerinden viral olmaya devam eder.

---

### B. Instagram Reels Dağıtım Mekaniği

* **Sends Per Reach (Erişim Başına DM Paylaşımı):** Meta ve Instagram Başkanı Adam Mosseri tarafından doğrulanan **#1 viral dağıtım faktörüdür**. Meta, platform içi özel iletişimi (Meaningful Social Interactions) ödüllendirir.
  * **Hedef Oran:** Gönderi erişiminin **%3 ila %5**'i kadar DM paylaşımı alınması, videoyu doğrudan Keşfet ve Reels sekmesinin en üstüne fırlatır.
* **Kaydetmeler (Utility Multiplier):** Kullanıcının videoyu profil kütüphanesine eklemesi, algoritmaya videonun yüksek değerli bir bilgi içerdiğini iletir.
* **Orijinallik Cezası (Originality Penalty):** TikTok filigranı, CapCut şablon logosu taşıyan veya harici platformlardan doğrudan kopyalanan videolara Meta algoritması **%80'e varan erişim cezası** uygular.
* **Ses İndeksleme (Audio Velocity):** Yükselişte olan (trending) seslerle senkronize olmak veya özgün, net bir mikrofon sesiyle konuşma üretmek öncelikli dağıtım sebebidir.

---

### C. YouTube Shorts Dağıtım Mekaniği

* **Viewed vs. Swiped Away (VVSA - İzlenme / Kaydırılma Oranı):** YouTube Studio analizlerindeki en belirleyici kanca metriğidir.
  * `< 50% Viewed`: Algoritma videoyu anında rafa kaldırır.
  * `65% - 70% Viewed`: Ortalama performans.
  * `≥ 75% - 85%+ Viewed`: **Viral Lig.** Bu eşiği geçen videolar milyonluk gösterim havuzlarına taşınır.
* **Ortalama İzlenme Yüzdesi (APV - Average Percentage Viewed):**
  * `< 15 saniye videolar için`: **> 110% - 130% APV** (Kusursuz döngü zorunludur).
  * `15 - 30 saniye videolar için`: **> 85% - 100% APV**.
  * `30 - 60 saniye videolar için`: **> 70% - 80% APV**.
* **Uzun Kuyruk Ömrü (Long-tail Engine):** Shorts videoları, TikTok'tan farklı olarak "Önerilen Videolar" ve "YouTube Arama" ile entegre çalışır; doğru etiketlenen Shorts'lar 6 ay boyunca düzenli izlenme ve abone getirebilir.

---

## 2. Kanca (Hook) Psikolojisi ve Mikro-Tutundurma

Kullanıcının başparmağı ekranı kaydırmadan önce videoya karar verme süresi platformlara göre şöyledir:
* **Instagram Reels:** 0 - 1.0 saniye (En acımasız kitle; ilk 500 milisaniyede görsel kontrast şarttır).
* **TikTok:** 0 - 1.5 saniye (Hızlı kaydırma hızı; görsel özgünlük ve hikaye gerilimi beklenir).
* **YouTube Shorts:** 0 - 2.0 saniye (Başlık ve ilk kare birlikte okunur; vaat net olmalıdır).

### Kazandıran 4 Kanca Arketipi

1. **Aykırı / Ezber Bozan Kanca (The Contrarian Hook):**
   * *Formül:* "[Genel Kabul Gören Alışkanlık]'ı yapmayı derhal bırakın, çünkü [Korkutucu/Şaşırtıcı Sonuç]."
   * *Örnek:* "Herkes gibi ürün videosu çekmeyi bırakın. 2026'da bu yöntem paranızı çöpe atıyor."
   * *Psikoloji:* Bilişsel çelişki (cognitive dissonance) yaratarak kullanıcının savunduğu doğruyu tehdit eder.
2. **Spesifik Sayısal Çıktı Kancası (Numerical Specificity Hook):**
   * *Formül:* "[Belirli Süre] içinde sıfır bütçeyle nasıl [Spesifik Metrik] elde ettim?"
   * *Örnek:* "Tek bir yapay zeka videosuyla 72 saatte 14.280 TL ciroya nasıl ulaştık?"
   * *Psikoloji:* Yuvarlak rakamlar yerine net sayılar (%240 daha yüksek inandırıcılık sağlar).
3. **Açık Merak Boşluğu (Curiosity Gap Hook):**
   * *Formül:* "[Büyük Sektör/Uzmanlar] bunu asla paylaşmaz ama..." / "Bunu bilmek neredeyse yasadışı hissettiriyor."
   * *Örnek:* "Büyük e-ticaret markalarının sizden sakladığı gizli video hilesi ortaya çıktı."
   * *Psikoloji:* Bilgi boşluğunu kapatma dürtüsü (closure drive) videonun sonuna kadar izlenmesini zorunlu kılar.
4. **Organik POV / Kamera İçi Gerçekçilik (POV Realism Hook):**
   * *Formül:* "POV: [Spesifik Kriz Anı] ve elinde sadece bu araç var..."
   * *Örnek:* "POV: 5 dakikan var ve patronuna viral olacak bir reklam sunman gerekiyor."
   * *Psikoloji:* Kurumsal reklam bariyerlerini yıkar; izleyiciye arkadaşının gönderdiği bir Reels hissi verir.

### Desen Kesintisi (Pattern Interrupt) Teknikleri

* **Görsel Punch-In (Dijital Zoom):** İlk kelimede veya her 1.5 saniyede bir %100'den %125'e anlık zum geçişi.
* **Hızlı Yönsel Hareket:** Nesnenin veya karakterin kameraya doğru ani fırlaması veya 300ms içinde yapılan kamçı kaydırma (whip-pan).
* **Flaş Metin (Text Flash):** Ekranın ortasında 3-5 kare (0.1 - 0.2 saniye) beliren yüksek kontrastlı, tek kelimelik flaş başlıklar.
* **Görsel Tutarsızlık (Uncanny Gap):** Mantığa aykırı bir sahne (örneğin kahvenin tersine akması, havada asılı duran nesneler).

---

## 3. Kurgu Hızı (Pacing) ve Ses Tasarımı Mimarisi

Bir videonun ilk 3 saniyesini kurtarmak yeterli değildir; 4. saniyeden 30. saniyeye kadar olan **izleyici sızıntısını (audience bleed)** engellemek gerekir.

```mermaid
gantt
    title Viral Video Kurgu ve Ritim Haritası (30 Saniye)
    dateFormat  X
    axisFormat %s sn
    section Kurgu Akışı
    Görsel Kanca + Punch-in       :0, 2
    Giriş ve Problem Tanımı        :2, 6
    B-Roll & Dinamik Ekran Kesmesi :6, 12
    Mikro-Kanca #1 (Escalation)    :12, 15
    Çözüm / Değer Payoff           :15, 24
    Mikro-Kanca #2 (Secret Reveal) :24, 27
    Sonsuz Döngüye Bağlantı        :27, 30
```

### Kurgu Kuralları
1. **1.5s - 2.5s Kesme Kadansı (Cut Cadence):** Ekranda hiçbir statik plan 2.5 saniyeden uzun kalamaz. Kamera açısı, B-roll, metin pozisyonu veya grafik öğe mutlaka değişmelidir.
2. **Mikro-Kancalar (15s ve 30s Noktaları):**
   * *15. saniyede:* "Fakat asıl ölümcül hata tam burada yapılıyor..."
   * *25. saniyede:* "Ve son olarak, kimsenin dikkat etmediği asıl sır..."

### Ses Tasarımı ve Seslendirme (ElevenLabs Standartları)
* **Konuşma Hızı:** Doğal ritmin hafif üzerinde: **1.05x - 1.12x**. Asla nefes nefese kalmış hissi vermemeli, akıcı ve kendinden emin olmalıdır.
* **Model Parametreleri:**
  * `Stability`: **45% - 52%** (Doğal vurgu, ses kırılmaları ve heyecan için ideal aralık).
  * `Clarity + Similarity Boost`: **80% - 85%**.
  * `Style Exaggeration`: **25% - 35%**.
* **Ses Katmanlama (Audio Hierarchy):**
  * *Ana Seslendirme (Dialogue):* -3 dB ile -5 dB (Kristal netliğinde).
  * *Arka Plan Müziği (Background Track):* Konuşma varken **-18 dB ile -24 dB** arasına ördeklenir (audio ducking).
  * *Foley ve Ses Efektleri (SFX):*
    * **Riser:** Kritik açıklamadan önceki 300ms yükselen gerilim sesi.
    * **Whoosh:** Metin geçişleri ve kamera zumlarına eşlik eden rüzgar/geçiş sesi (-10 dB).
    * **Sub-Hit (Bas Vuruşu):** Vurgulanan sayılar veya can alıcı cümlelerde derin darbe sesi (-8 dB).
    * **Taktil Sesler:** Klavye tıkırtısı, mouse klik sesi, kağıt hışırtısı (dijital içeriği fiziksel gerçekliğe bağlar).

### Dinamik Kinetik Altyazı Standartları (Submagic / CapCut Stili)
* **Kelime Yoğunluğu:** Ekranda tek seferde sadece **1 - 3 kelime**.
* **Konum:** Ekranın dikey güvenli alanında (Safe Zone - yorum/beğeni butonlarının üstünde, ekranın tam göğüs hizasında).
* **Tipografi ve Renk:** Kalın display fontlar (TheBoldFont, Komika Axis, Montserrat Black). Siyah dış kontur ve gölge; beyaz zemin üzerinde fosforlu sarı (`#FFE600`) veya yeşil (`#00FF66`) kelime vurguları.

---

## 4. Sonsuz Döngü (Infinite Loop) Mühendisliği

Ortalama izlenme oranını (APV) %100'ün üzerine çıkararak platform algoritmasını manipüle etmenin en güvenilir yolu **kusursuz döngü (seamless loop)** oluşturmaktır.

1. **Sözdizimsel / Cümle İçi Döngü:**
   * *Videonun Son Cümlesi (28. sn):* "...ve bu yüzden herkesin merak ettiği tek bir soru kalıyor..."
   * *Videonun İlk Cümlesi (0. sn):* "...Yapay zeka ile nasıl tek günde viral video üretilir?"
   * *Birleştiğinde:* "...ve bu yüzden herkesin merak ettiği tek bir soru kalıyor: Yapay zeka ile nasıl tek günde viral video üretilir?"
2. **Görsel Eşleşme (Visual Match-Cut):**
   * Son karenin kamera açısı, nesne konumu ve ışığı, ilk karenin karesiyle piksel piksel örtüşür (veya bir nesnenin kamerayı karartmasıyla loop kapanır).
3. **Kesintisiz Ses Köprüsü:**
   * Müzik 4 veya 8 barlık döngüyle kesintisiz devam eder. Cümle bitişindeki nefes ilk cümlenin başlangıcına kusursuz ulanır.

---

## 5. A/B Kanca Test Çerçevesi ve Analitik Teşhis Kılavuzu

### "1 Gövde, 3 Kanca" (1 Body, 3 Hooks) Metodolojisi
Videonun 4. saniyesinden sonuna kadar olan bölümü (Gövde ve Kapanış) sabit tutulur. İlk 3 saniye için 3 farklı kanca varyantı üretilir:
* **Varyant A (Tehdit / Contrarian):** "Sakın bu hatayı yapmayın..."
* **Varyant B (Sayısal Sonuç):** "3 günde 14.000 TL kazandıran formül..."
* **Varyant C (POV Deneyimi):** "POV: Yeni video üretim asistanını keşfettin..."

### Tutundurma Grafiği Teşhis Tablosu

| Grafik Deseni | Sorun Teşhisi | Anında Uygulanacak Çözüm |
| :--- | :--- | :--- |
| **Uçurum Düşüşü (0-2s'de >%35 kayıp)** | Kanca başarısızlığı; thumbnail veya başlık beklentiyi karşılamadı, giriş çok yavaş. | "Merhaba arkadaşlar" gibi girişleri çöpe atın; ilk kareye hareket, şok edici metin ve ses efekti koyun. |
| **Sabit Sızıntı (Her saniye %1-2 düşüş)** | Kurgu ritmi zayıf; planlar ekranda çok uzun kalıyor (>3s), ses monoton. | Kesme hızını 1.8 saniyeye indirin; ekrana B-roll, animasyon ve mini-hook ekleyin. |
| **Orta Bölüm Çöküşü (10-20s'de ani basamak)** | Vaat erken tüketildi veya gereksiz teknik ayrıntıya girildi. | Ayrıntıyı kesin; çözümün can alıcı noktasını videonun son üçte birine saklayın. |
| **Yükselen Tepecikler (>%100 APV sıçramaları)** | İzleyiciler geri sarıp ekrandaki metni okumaya veya sahneyi tekrar izlemeye çalışıyor. | Bu yoğunluk formülünü kaydedin; benzer bilgi yoğunluklu tabloları şablonlaştırın. |
