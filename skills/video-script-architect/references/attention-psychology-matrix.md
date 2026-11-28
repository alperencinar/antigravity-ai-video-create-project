# The 10 Attention Psychology Principles for Short-Form Scriptwriting
*(Based on @thebranding.ai Cognitive Retention Architecture)*

Bu referans belgesi, dikey kısa videolarda (Reels, TikTok, Shorts) izleyicinin videodan ayrılmasını imkansız kılan ve profil düzeyinde **Binge-Watching (arka arkaya tüketim)** bağımlılığı yaratan 10 bilişsel psikoloji ilkesini ve bunların senaryodaki teknik uygulamalarını tanımlar.

---

## 1. İlkelerin İki Temel Katmanı

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ 1. MİKRO KATMAN (Tekil Video İçi İzletme & Retansiyon)                      │
│    01. Curiosity    04. Tension    05. Payoff    06. Novelty    08. Authority │
├─────────────────────────────────────────────────────────────────────────────┤
│ 2. MAKRO KATMAN (Sayfa Bağımlılığı & Takipçi Ekosistemi)                   │
│    02. Recognition  03. Expectation 07. Identity 09. Consistency 10. Loops   │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. İlkelerin Senaryo ve Kurgu Entegrasyon Kılavuzu

### 01. CURIOSITY (Merak / Bilgi Boşluğu)
* **Prensip:** `START ➔ ? ➔ PAYOFF`. İnsan beyni açıkta kalan bir soruyu kapatmadan (closure) rahatlayamaz.
* **Senaryo Kuralı:** Hook ve vaat aşamasında cevabın kendisi asla erken söylenmez. Bilinmeyen bir denklem tanımlanır.
* **Örnek Replik:** *"Viral olmanın tek bir matematiksel formülü var ve 18. saniyede ne olduğunu göstereceğim."*

### 02. RECOGNITION (Görsel İmza / Bilişsel Akıcılık)
* **Prensip:** `SAME STYLE ➔ INSTANT RECOGNITION`. İzleyici kullanıcı adını okumadan önce ekranın genel stilinden üreticiyi tanımalıdır.
* **Senaryo & Kurgu Kuralı:** Kurgu direktiflerinde sabit font (Inter/Satoshi), sabit renk vurguları (Neon Lime veya Cyan), standart karanlık bento UI kartları ve aynı punch-zoom açıları belirtilmelidir.

### 03. EXPECTATION (Beklenti / Dizileme)
* **Prensip:** `POST 01 ➔ POST 02 ➔ POST 03 ➔ ?`. İçeriği tek seferlik tüketimden çıkarıp bir sonraki içeriğe sabırsızlık yaratan diziye dönüştürür.
* **Senaryo Kuralı:** `--series-episode` parametresiyle video açılışında bölüm numarası belirtilir ve video sonunda bir sonraki bölümün çözümü vaat edilir.
* **Örnek Replik:** *"Bu 3 bölümlük serinin 1. adımı. Yarın 2. adımda bu hatanın bütçenizi nasıl erittiğini göstereceğim."*

### 04. TENSION (Tırmanan Gerilim Eğrisi)
* **Prensip:** `TENSION ↑ (Tırmanan Eğri) ➔ PAYOFF`. Zeigarnik etkisi ile çözülmemiş gerilim korunmalıdır.
* **Senaryo Kuralı:** 8.5s ve 18.0s noktalarında `Pre-Drop Loop` tetiklenerek gerilim yukarı taşınır: *"Ama çoğu üreticinin batmasına neden olan asıl tuzak şimdi başlıyor!"*

### 05. PAYOFF (Ödül / Tatmin Edici Çıktı)
* **Prensip:** `TENSION ➔ PAYOFF`. Clickbait suçlamasından kaçınmak için izleyicinin harcadığı süre net ve somut bir değerle ödüllendirilmelidir.
* **Senaryo Kuralı:** Video sonuna doğru (20-27s) izleyicinin ekran görüntüsü alabileceği veya tek cümleyle uygulayabileceği somut bir kural/formül teslim edilir.

### 06. NOVELTY (Yenilik / Kalıp Bozma - Pattern Interrupt)
* **Prensip:** `PATTERN INTERRUPT (8 Halka Arasında 1 Üçgen)`. Beyin alışık olduğu şeyleri yok sayar (habituation); sıra dışı olana odaklanır.
* **Senaryo Kuralı:** Sektörün genel kabul gören ezberlerine ters açıdan vurulur.
* **Örnek Replik:** *"Daha fazla video çekmek sayfanızı büyütmüyor, aksine algoritmanın gözünde değerinizi düşürüyor."*

### 07. IDENTITY (Kimlik / Kabileleşme Çağrısı)
* **Prensip:** `HEDEF PERSONA ➔ "That's for me."`. Genel konuşan kimseyi yakalayamaz. Spesifik bir kimliğe seslenildiğinde dönüşüm ve sadakat tavan yapar.
* **Senaryo Kuralı:** İlk 3 saniyede doğrudan hedef persona çağrılır (`--identity-target`).
* **Örnek Replik:** *"Eğer gündüz kurumsal çalışıp geceleri tek başına SaaS kodlayan bir kurucuysan, bu tam senin için."*

### 08. AUTHORITY & PROOF ENGINE (İddia ➔ Canlı Kanıt)
* **Prensip:** `CLAIM ➔ PROOF ➔ TRUST ↑`. İnternetteki iddialara güven sıfırdır. İddianın hemen ardından canlı kanıt sunulduğunda güven üstel artar.
* **Senaryo & Kurgu Kuralı:** İddia cümlesinin peşinden kurgu tablosunda zorunlu `[Kanıt: 0.8s Canlı Dashboard / Terminal / Stripe Ekranı]` yönergesi yerleştirilir.

### 09. CONSISTENCY (Tutarlılık / Kazanan Şablonu Klonlama)
* **Prensip:** `REPEAT ➔ RECOGNITION`. Tutmuş 1 video formatı (150 WPM hız, 8 adımlı kademeli döngü, bento kartlar) sonraki 30 videoda disiplinle tekrarlanmalıdır.

### 10. BINGE LOOPS (Profil İçi Dairesel Tüketim Flywheel'i)
* **Prensip:** `ONE POST ➔ ANOTHER ➔ ANOTHER`. Kullanıcı videoyu bitirince uygulamayı kapatmamalı, profildeki diğer bağlantılı videoya atlamalıdır.
* **Senaryo Kuralı:** CTA aşamasında `--loop-mode profile_binge` seçilirse, izleyici doğrudan profildeki sabitlenmiş (pinned) diğer videoya yönlendirilir.
* **Örnek Replik:** *"Bu sistemin ikinci kritik ayağını profildeki sabitlenen 2. videoda adım adım anlattım, hemen oraya geç!"*
