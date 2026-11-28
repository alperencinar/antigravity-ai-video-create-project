# 05. Çok Parçalı (Multi-Part 8-10s) AI Video Üretimi ve Video Create Orchestrator Mimarisi

> **Kapsam:** Gemini Omni Video / Veo ve modern AI video motorlarının 8-10 saniye üretim kısıtlamasını aşan, parçalı (Part 1, Part 2...) prompt mühendisliği ve bu süreci uçtan uca yöneten `/video-create-orchestrator` üst kurgu mimarisi.

---

## 1. Problem ve Kısıt Analizi

Modern üretken yapay zeka video modelleri (Gemini Omni Video, Google Veo 3.1, Kling, Seedance vb.), tek bir üretim çağrısında:
- **Minimum Süre:** 8 saniye
- **Maksimum Süre:** 10 saniye

uzunluğunda çıktı üretebilmektedir. Ancak viral bir Instagram Reels, TikTok veya YouTube Shorts videosunun tutundurma ve değer aktarma süresi **15 - 30 saniye** arasındadır.

Tek seferde 30 saniyelik prompt üretmeye çalışmak model halüsinasyonuna, kare donmalarına ve anlatı kopukluklarına yol açar. Çözüm: **Parçalı Üretim ve Dikişsiz Kurgu Hattı (Part-by-Part Generation & Seamless Stitching Pipeline)**.

---

## 2. Parçalı Prompt Mimarisi (Part 1, Part 2, Part 3)

Her video parçası kesin olarak **8 ila 10 saniye** aralığında olacak şekilde modüler olarak tasarlanır:

```mermaid
flowchart LR
    A["Part 1 (8-10s)<br/>Kanca & Problem<br/>18-24 Kelime"] -->|Süreklilik Çapası| B["Part 2 (8-10s)<br/>Çözüm & arabal Arayüzü<br/>18-24 Kelime"]
    B -->|Süreklilik Çapası| C["Part 3 (8-10s)<br/>Kanıt & Mağaza CTA<br/>18-24 Kelime"]
    C --> D["video-edit Motoru<br/>30ms afade + Punch Grade + Altyazı"]
    D --> E["Nihai Reels / TikTok<br/>16s - 28s Paylaşıma Hazır"]
```

### Her Parçada Bulunması Zorunlu Süreklilik Çapaları (Continuity Anchors):
1. **Subject & Face Seed (Karakter Tutarlılığı):** Karakterin yüz hatları, saç stili, sakal yoğunluğu ve yaşı her part'ta birebir kilitlenir.
2. **Kıyafet & Donanım:** Koyu gri polo tişört, arka plan workshop/araba içi sabit tutulur.
3. **Işık & Kamera Açısı:** 35mm lens, göz hizası (eye-level), chiaroscuro/doğal stüdyo ışığı.
4. **Eylem Devri (Action Handoff):** Part 1'in bittiği el ve kafa pozisyonu, Part 2'nin başladığı ilk kare ile eşleştirilir (Match-Cut uyumu).

---

## 3. Video Create Orchestrator (`/video-create-orchestrator`) Mimarisi

Kullanıcının tüm bu alt skilleri koordine etmesini sağlayan hiyerarşik orkestratör mimarisi:

```mermaid
graph TD
    User["Kullanıcı İsteği / Ürün"] --> Orchestrator["/video-create-orchestrator"]
    
    Orchestrator --> S1["1. Prompt Üretimi<br/>/ai-video-prompt-generator"]
    S1 --> S1_Out["Part 1 (8-10s)<br/>Part 2 (8-10s)<br/>Part 3 (8-10s)"]
    
    S1_Out --> Gen["Kullanıcı Gemini Omni / Veo ile Üretir"]
    Gen --> RawVideos["projects/ Klasörüne Kayıt"]
    
    RawVideos --> S2["2. Viralite & Tutundurma Denetimi<br/>/video-virality-predictor"]
    
    S2 --> S3["3. Otomatik Kurgu & Montaj<br/>/video-edit"]
    
    S3 --> Output["outputs/final_reels.mp4 + timeline_check.png"]
```

### Aşama Görevleri:
1. **`/ai-video-prompt-generator`:** 8-10 saniyelik Part 1, Part 2 ve Part 3 promptlarını, seslendirme metinlerini ve süreklilik çapalarını derler.
2. **`/video-virality-predictor`:** Senaryoyu ve ham video çıktısını EBU R128 (-14 LUFS), Farneback optik akış ve kanca tutundurması açısından önceden denetler.
3. **`/video-edit`:** Ham klipleri alır, ölü sessizlikleri budar, 30ms ses geçişiyle jump-cut birleştirir, dinamik çok satırlı altyazı ve App Store/Google Play CTA kartlarını giydirir.
