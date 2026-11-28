# 03. Google Flow ve Google Veo Sinematik Prodüksiyon Kılavuzu

> **Kapsam:** Google Labs Flow Studio, SceneBuilder çalışma alanı, Gemini Omni kreatör ajanı, Google Veo 3 / 3.1 modelleri, 4K ve yerel ses mimarisi, sinematik optik kontrolleri, İlk/Son Kare (Start/End Frame) enterpolasyonu ve "Ingredients to Video" tutarlılık iş akışları.

---

## 1. Google Flow Kreatif Stüdyosu Mimarisi

Google Flow, Google Labs tarafından geliştirilen ve dağınık yapay zeka video araçlarını (metin yazımı, görsel üretimi, video difüzyonu, ses montajı) tek bir **birleşik çalışma alanında (Unified Creative Canvas)** toplayan yeni nesil film yapım platformudur.

```mermaid
graph TD
    A[Google Flow Stüdyosu] --> B[SceneBuilder: Zaman Çizelgesi & Storyboard]
    A --> C[Gemini Omni & Omni Flash: Kreatif Asistan Ajan]
    A --> D[Google Veo 3.1: Video & Fizik Motoru]
    A --> E[Ingredients Kütüphanesi: Sabit Varlık Havuzu]
    A --> F[Google Flow Music: Yerel Ses & Müzik]
    
    B --> B1[İlk/Son Kare Arası Enterpolasyon]
    C --> C1[Doğal Dille Video Düzenleme & Shot List]
    D --> D1[Yerel 4K, 9:16 / 16:9, Akışkan Fiziği]
    E --> E1[Karakter Turnaround, Ürün Packshot Sabitleme]
```

### Flow'un Temel Bileşenleri

1. **SceneBuilder (Zaman Çizelgesi ve Modüler Sahne Düzenleyici):**
   * Tek bir prompttan rastgele klip üretmek yerine, sahnelerin birbiri ardına dizildiği, kesmelerin yapıldığı ve sahneler arası görsel bellek aktarımının ("Jump To" özelliği) sağlandığı profesyonel kurgu masasıdır.
2. **Gemini Omni Destekli Kreatif Yönetmen Ajanı:**
   * Kullanıcıyla gerçek zamanlı sohbet eden çok modlu bir asistandır. Senaryoyu sahne sahne görsel promptlara dönüştürür, sinematik terminolojiye uyarlar ve doğal dille düzenleme yapar (*"Arka plandaki rengi gün batımına çevir", "Kamera açısını 35mm lens derinliğine getir"*).
3. **Ingredients (Bileşenler) Varlık Kütüphanesi:**
   * Karakter dönüşüm sayfaları (turnaround sheet), 3D ürün renderları, şirket logoları ve renk paletleri bu kütüphanede saklanır. Veo modeli sahne üretirken bu görselleri "değişmez görsel gerçekler" olarak referans alır.
4. **Hızlı Taslak (Drafting) ve 4K Masterlama:**
   * Hesaplama kredilerini tüketmemek için sahneler önce düşük çözünürlükte (360p) anlık olarak önizlenir; kurgu ve ritim onaylandıktan sonra tek tıkla Veo 3.1 ile 1080p veya 4K kalitesine yükseltilir (SynthID dijital filigranı ile kurumsal telif güvencesi sağlanır).

---

## 2. Google Veo Model Ailesi ve Teknolojik Evrim

Google DeepMind tarafından geliştirilen Veo modelleri, difüzyon ve transformer mimarisini birleştirerek video üretiminde fiziksel gerçekçilik çıtasını kökten değiştirmiştir.

| Yetenek / Özellik | Veo 1 & Veo 2 | Veo 3 | Veo 3.1 (Güncel Amiral Gemisi) |
| :--- | :--- | :--- | :--- |
| **Maksimum Çözünürlük** | 720p - 1080p | 1080p | **Yerel 4K (3840 x 2160)** |
| **Ses Mimarisi** | Sessiz (Harici ses gerektirir) | Senkronize Ses | **Yerel Çok Kanallı Ses (Konuşma, SFX, Müzik)** |
| **En-Boy Oranları** | 16:9 | 16:9, 9:16 | **9:16 (Dikey Shorts/Reels), 16:9, 2.39:1 Sinematik** |
| **Fizik Simülasyonu** | Temel hareketler | Gelişmiş yerçekimi | **Akışkan dinamiği, cam kırılması, kumaş aerodinamiği** |
| **Zamansal Tutarlılık** | 3-5 saniyeden sonra bozulma | 10-15 saniye stabilite | **60+ saniye sahne uzatma (Identity Drift yok)** |
| **Kamera Yönlendirmesi** | Basit anahtar kelimeler | Sinematik promptlama | **Hassas sanal kamera teçhizatı (Virtual Rig)** |

### Fizik ve Dünya Modellemesi (World Modeling)
Veo 3.1, nesnelerin dünyadaki fiziksel etkileşimlerini doğrudan modelleyebilir:
* **Akışkan Dinamiği:** İçecek bardağına dökülen sıvının köpürmesi, bardağın kenarından süzülen damlalar ve sıçrama viskozitesi gerçeğe uygundur.
* **Işık ve Malzeme Tepkisi:** Metal yüzeylerdeki yansımalar (specular reflections), camın ışığı kırması (refraction) ve rüzgarda dalgalanan kumaş kıvrımları fizik kurallarına göre hesaplanır.

---

## 3. Sinematik Prompt Mühendisliği ve Kamera Sözlüğü

Google Veo, genel sıfatlar yerine **gerçek film seti terimlerine** yüksek duyarlılık gösterir.

### Standart Veo Prompt Formülü

$$\text{Veo Prompt} = \mathbf{[Çekim/Kamera]} + \mathbf{[Lens/Optik]} + \mathbf{[Özne/Aksiyon]} + \mathbf{[Ortam/Set]} + \mathbf{[Işık/Renk]} + \mathbf{[Yerel Ses]}$$

```
[Kamera Hareketi]: Slow dolly push-in at eye level
[Lens & Optik]: shot on 35mm anamorphic lens, shallow depth of field, creamy bokeh
[Özne & Eylem]: an elegant matte black smartphone resting on marble pedestal, screen lights up displaying glowing user interface
[Ortam & Set]: minimalist architectural design studio, soft geometric shadows
[Işık & Renk]: high-contrast chiaroscuro with subtle cyan rim backlighting, 3200K warm fill
[Yerel Ses]: soft mechanical click sound when screen activates, subtle ambient atmospheric hum
```

### Sinematik Terimler Sözlüğü

#### A. Kamera Hareketleri (Virtual Camera Movement)
* **Slow Dolly Push-In:** Kameranın özneye yavaşça yaklaşması; izleyicinin odağını toplar, merak hissi yaratır.
* **Dolly Pull-Out:** Kameranın geriye açılması; sahnenin büyüklüğünü veya gizlenen bir gerçeği ifşa eder.
* **Low-Angle Pedestal / Jib Shot:** Aşağıdan yukarıya yükselen çekim; ürünü veya karakteri güçlü, prestijli ve anıtsal gösterir.
* **Tracking Steadicam Follow Shot:** Koşan veya yürüyen karakteri sarsıntısız takip eden dinamik hareket; sürükleyicilik katar.
* **360-Degree Orbital Arc:** Özne etrafında tam tur dönen sinematik kamera; lüks ürün B-roll'larının vazgeçilmezidir.

#### B. Lens ve Optik Kontroller
* **35mm Spherical Lens:** Doğal insan gözü perspektifi; sıfır distorsiyon, gerçekçi mekan algısı.
* **Anamorphic 2.39:1 Lens:** Sinematik geniş format, yatay lens parlamaları (lens flares) ve oval bokeh etkisi.
* **85mm Telephoto Lens:** Yüksek arka plan ayrımı (ultra-shallow depth of field), yüz hatlarını estetik gösteren portre lensi.
* **Rack Focus:** Netliğin ön plandaki nesneden arka plandaki özneye anlık kayması; izleyicinin gözünü yönlendirir.

#### C. Işıklandırma ve Renk Derecelendirme (Color Grade)
* **Rembrandt Lighting:** Yüzün gölgede kalan yanağında üçgen ışık alanı bırakan klasik sinematik aydınlatma.
* **Chiaroscuro:** Işık ve karanlığın sert kontrastı; gizem, teknoloji ve lüks algısını tetikler.
* **Subtle Rim / Kicker Light:** Nesnenin veya karakterin arkasından vuran ve kenarlarını arka plandan ayıran ince parlak ışık çizgisi.
* **Kodak Vision3 500T Stock:** 35mm sinema filmi dokusu, sıcak gren yapısı ve zengin gölge detayları.

---

## 4. İlk Kare ve Son Kare (Start/End Frame) Kontrolü

Yapay zeka videolarında en büyük sorun sahnelerin "nereye gideceğinin kestirilememesidir". Google Flow, iki ucu sabitlenmiş **anahtar kare enterpolasyonu (Keyframe Interpolation)** sunar.

```mermaid
sequenceDiagram
    autonumber
    participant K1 as İlk Kare (Start Frame)
    participant V as Veo 3.1 Enterpolasyon Motoru
    participant K2 as Son Kare (End Frame)
    
    Note over K1: Kullanıcı 4K Başlangıç Görselini Yükler
    Note over K2: Kullanıcı Hedef Bitiş Görselini Yükler
    K1->>V: Başlangıç Geometrisi & Işık Bilgisi
    K2->>V: Hedef Geometri & Kamera Açısı
    V->>V: Fizik Kurallarına Uygun 4 Saniyelik Ara Hareket Üretilir
    V-->>K2: Sıfır Halüsinasyonla Tam Hedefe Varış
```

### Bu Özelliğin Viral Videolardaki Avantajları
1. **Kusursuz Dönüşüm (Morph/Transformation):** Bir araba modelinin eski kasasından yeni kasasına, veya ham bir kumaştan dikilmiş elbiseye geçişi piksel kayması olmadan üretilir.
2. **Kusursuz Sonsuz Döngü (Infinite Loop):** İlk kare görseli son kare görseli olarak tekrar seçildiğinde, video sonunda başa dönerken sıfır atlama olur.
3. **Senaryo Garantisi:** Yönetmen kameranın nerede başlayıp tam olarak nerede duracağını bildiği için reklam kurgusu milisaniyelik doğrulukla yapılabilir.

---

## 5. "Ingredients to Video" ile Marka ve Karakter Tutarlılığı

Geleneksel promptlamada karakterin yüzü veya ürünün logosu ikinci sahnede mutlaka değişir. Google Flow bu sorunu "Ingredients" mimarisiyle çözer:
* **Çok Açılı Karakter Dosyası (Turnaround):** Karakterin önden, profilden ve arkadan çekilmiş fotoğrafları sisteme tek bir "varlık" (asset) olarak yüklenir.
* **Ürün Packshot Sabitleme:** Ürünün ambalajı ve logosu 4K olarak sisteme verilir.
* **Çoklu Çekim Kapsaması (Coverage Workflow):**
  * *1. Çekim (Geniş Plan):* Karakter odaya girer.
  * *2. Çekim (Orta Plan):* Masadaki ürüne uzanır.
  * *3. Çekim (Makro Yakın Plan):* Ürünün kapağını açar.
  Bu 3 ayrı çekim üretilirken Veo aynı "Ingredients" havuzundan beslendiği için ne karakterin yüzü ne de ürünün logosu değişir.

---

## 6. Ticari Reklam ve Viral B-Roll Üretim Stratejisi

Google Flow ve Veo 3.1 ile yüksek bütçeli reklam ajansı kalitesinde B-roll üretme reçetesi:
1. **Ürün Çevresinde Makro Dünya:** Ürünü hareket ettirmek yerine etrafındaki ortamı canlandırın (örneğin donmuş buz parçalarının kırılması, kahve çekirdeklerinin havada patlaması).
2. **ASMR ve Dokunsal Ses Entegrasyonu:** Veo'nun yerel ses üretimi sayesinde cam şıngırtısı, kapağın açılma "tık" sesi veya araba motorunun gürlemesi ilk 1.5 saniyelik kancada izleyiciyi hipnotize eder.
3. **Yüksek Hızlı Taslak - 4K İhracat:** Ekibinizle saniyeler içinde 20 farklı konsepti düşük çözünürlükte test edin; en yüksek kanca puanı alan versiyonu 4K render alarak doğrudan yayına gönderin.
