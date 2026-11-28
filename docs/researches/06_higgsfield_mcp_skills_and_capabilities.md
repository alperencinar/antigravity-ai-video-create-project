# 06. Higgsfield MCP Araçları, Yetenekleri ve Sistem Skilleri Kılavuzu

> **Kapsam:** Higgsfield MCP (Model Context Protocol) sunucusunun sunduğu yerel araçlar, ortamda kurulu 8 adet Higgsfield uzmanlık skili (Skills), Viralite Tahmincisi (Virality Predictor), Marketing Studio, Shorts Studio, TikTok entegrasyonu ve uçtan uca otomatikleştirilmiş iş akışı reçeteleri.

---

## 1. Yönetici Özeti: Higgsfield MCP & Skill Ekosistemi

Sisteminizde Higgsfield AI hem **tam teşekküllü bir MCP Sunucusu** hem de `~/.gemini/config/skills/` altında yapılandırılmış **8 adet özel uzmanlık skili (Agent Skills)** olarak mevcuttur.

```mermaid
graph TD
    A[Higgsfield Ekosistemi] --> B[Higgsfield MCP Sunucusu: 50+ Araç]
    A --> C[Higgsfield Sistem Skilleri: 8 Modül]
    
    B --> B1[Viral Video: virality_predictor, shorts_studio_*]
    B --> B2[Kamera & Hareket: motion_control, reframe, dubbing]
    B --> B3[TikTok Dağıtım: tiktok_music_trending, tiktok_publish]
    B --> B4[Marketing Studio: show_marketing_studio]
    
    C --> C1[higgsfield-generate: Video & Reklam Motoru]
    C --> C2[higgsfield-soul-id: Dijital İkiz / Yüz Tutarlılığı]
    C --> C3[higgsfield-product-photoshoot: 4K Hero Ürün Görselleri]
    C --> C4[higgsfield-video-explainer: 10s Bloklu Anlatımlı Video]
    C --> C5[higgsfield-youtube-thumbnail: Kapak & Thumbnail]
```

Bu araç seti; bir ürünün URL'sinden veya tek bir kurucu fotoğrafından başlayarak **senaryo, 4K ürün karesi, kamera hareketi, yapay zeka avatarı, seslendirme, viralite skorlaması ve doğrudan TikTok'a yayınlamaya** kadar tüm döngüyü otonom olarak yürütecek yeteneğe sahiptir.

---

## 2. Sistemde Bulunan Higgsfield Skilleri (Skills)

Higgsfield skills kütüphanesi (`higgsfield-skills`), CLI ve MCP araçlarını mantıksal prodüksiyon iş akışlarına bağlayan üst düzey yönergelerdir:

| Skill Adı | Dosya Yolu | Temel Görevi & Kullanım Senaryosu |
| :--- | :--- | :--- |
| **`higgsfield-generate`** | `skills/higgsfield-generate/SKILL.md` | **Ana Üretim Motoru:** Video (`Seedance 2.0`, `Kling 3.0`), görsel (`GPT Image 2`), ses (`Seed Audio 1.0`), Marketing Studio UGC reklamları, unboxing, TV spotları ve `brain_activity` (Virality Predictor) analizleri. |
| **`higgsfield-soul-id`** | `skills/higgsfield-soul-id/SKILL.md` | **Karakter & Yüz Tutarlılığı:** Kullanıcının 5-20 fotoğrafından 3-5 dakikada `reference_id` üretir. Yüz kayması olmadan tüm videolarda aynı dijital aktörü/kurucuyu kullanmayı sağlar (`--soul-2`, `--soul-cinematic`). |
| **`higgsfield-product-photoshoot`** | `skills/higgsfield-product-photoshoot/SKILL.md` | **4K Hero Ürün Çekimleri:** I2V için başlangıç karesi üretir. 10 farklı mod: `product_shot`, `lifestyle_scene`, `closeup_product_with_person`, `conceptual_product`, `ad_creative_pack`, `virtual_model_tryout`. |
| **`higgsfield-video-explainer`** | `skills/higgsfield-video-explainer/SKILL.md` | **Anlatımlı Hikaye / Açıklayıcı Video:** Bir dokümanı veya konuyu 10 saniyelik senkronize bloklara (Seed Audio + Gemini Omni video) bölerek sunucu tarafında (`explainer_video`) montajlar. |
| **`higgsfield-youtube-thumbnail`** | `skills/higgsfield-youtube-thumbnail/SKILL.md` | **Kapak & Thumbnail Tasarımı:** YouTube Shorts kapağı, Instagram Reels video kapağı ve YouTube 16:9 thumbnail üretimini optimize eder. |
| **`higgsfield-brandkit`** | `skills/higgsfield-brandkit/SKILL.md` | **Görsel Marka Kimliği:** Logo, renk paleti, tipografi, ambalaj, afiş ve kurumsal kimlik rehberini (brandbook) oluşturur. |
| **`higgsfield-marketplace-cards`** | `skills/higgsfield-marketplace-cards/SKILL.md` | **Pazaryeri Kartları:** E-ticaret ürün listeleme görsellerini infografik formatında hazırlar. |
| **`higgsfield-websites`** | `skills/higgsfield-websites/SKILL.md` | **Web Sitesi Üretimi & Dağıtımı:** Yapay zeka ile oluşturulan ürünün açılış sayfasını (landing page) kodlar ve canlıya alır. |

---

## 3. Higgsfield MCP Sunucusundaki Özel Viral Video Araçları

Higgsfield MCP sunucusu, sosyal medya odaklı video üretimini doğrudan destekleyen 50'den fazla özel fonksiyona sahiptir:

### A. Viralite ve Kanca Analizi (Virality & Hook Scoring)
* **`virality_predictor` (Arka Planda `brain_activity`):**
  * Üretilen veya yüklenen videoyu nöral dikkat modelleriyle analiz eder.
  * **Çıktı:** 0-100 arası viralite skoru, ilk 3 saniyelik kanca (hook) gücü, izleyici tutundurma (retention) düşüş noktaları ve düzeltme tavsiyeleri içeren metin raporu sunar.
* **`video_analysis_create` / `video_analysis_status`:**
  * Videonun kompozisyonunu, ritmini ve sahne geçişlerini analiz eder.

### B. Shorts Studio ve Dikey Format Motoru
* **`shorts_studio_list_presets`:** 40'tan fazla hazır dikey video stil presetini listeler (örneğin *Bold Urban, Claymation, Marker Scribble, Monochrome, 3D Papercut*).
* **`shorts_studio_create_preset`:** Markanın 1-10 adet referans videosundan sıfır maliyetle özel görsel stil preseti eğitir.
* **`shorts_studio_create`:** Ham görüntüleri otomatik kurgu, ritmik kesmeler ve stil filtreleriyle dikey (9:16) viral klibe dönüştürür.

### C. Kamera ve Hareket Kontrolü (Motion & Post)
* **`motion_control`:** Kamera yörüngesini (dolly, orbit, crane, zoom) parametrik olarak yönlendirir.
* **`reframe`:** Yatay (16:9) veya kare (1:1) bir videoyu nesne takibi yaparak dikey (9:16) formata akıllıca yeniden kadrajlar.
* **`dubbing` & `voice_change`:** Videodaki konuşmacının sesini klonlar veya başka bir dile dudak hareketleriyle (lip-sync) uyarlar.

### D. TikTok Doğrudan Entegrasyon Araçları
* **`tiktok_music_trending`:** TikTok'ta o an yükselişte olan viral müzikleri ve sesleri anlık olarak çeker.
* **`tiktok_music_tune`:** Üretilen videonun temposunu seçilen trend TikTok müziğinin vuruşlarına (beats) göre senkronize eder.
* **`tiktok_prepare_publish` & `tiktok_publish`:** Hazırlanan videoyu başlık, etiketler ve kapak resmiyle doğrudan bağlı TikTok hesabına yükler.

### E. Marketing Studio (Otonom Reklam Fabrikası)
* **`show_marketing_studio` / `marketing-studio products fetch`:**
  * Bir e-ticaret veya web sitesi URL'sini (Shopify vb.) vererek ürün başlığını, açıklamasını ve 4K görsellerini otomatik içeri aktarır.
  * Tek komutla 4 farklı reklam modunda paralel video üretir:
    1. `ugc`: Telefonla çekilmiş organik kullanıcı deneyimi.
    2. `ugc_unboxing`: Kutu açılışı ve ilk tepki kancası.
    3. `product_review`: Sunucu/influencer ürün incelemesi.
    4. `tv_spot`: Yüksek prodüksiyonlu televizyon/lansman kalitesi.

---

## 4. Higgsfield Skill Cookbook: 4 Kritik Viral Video Reçetesi

Higgsfield kütüphanesindeki yerleşik tarifler (Cookbook Recipes) viral video üretiminde şu şekilde uygulanır:

---

### Reçete 1: Ürün URL'sinden 4 Farklı Viral Reklam Üretme (UGC Ad Batch)

* **Hedef:** E-ticaret linkinden sıfır çekim maliyetiyle TikTok ve Reels için 9:16 reklam seti oluşturmak.
* **Kullanılan Skiller:** `higgsfield-generate` (Marketing Studio).

```bash
# 1. Adım: Ürünü URL'den çek (Görsel ve metinleri otomatik parse eder)
higgsfield marketing-studio products fetch \
  --url https://siteniz.com/urun-sayfasi \
  --wait

# 2. Adım: Marka sesine uygun spor/dinamik bir avatar seç
higgsfield marketing-studio avatars list --json | jq '.[] | select(.tags | contains(["sporty"]))'

# 3. Adım: 4 farklı reklam modunu paralel olarak üret (9:16 dikey format, 15 saniye)
for mode in ugc ugc_unboxing product_review tv_spot; do
  higgsfield generate create marketing_studio_video \
    --prompt "Viral problem-solution hook: Stop wasting money on bad alternatives" \
    --avatars @"avatars.json" \
    --product_ids @"products.json" \
    --mode $mode \
    --duration 15 \
    --resolution 720p \
    --aspect_ratio 9:16 \
    --output-dir ./ads/$mode \
    --wait &
done
wait
```

---

### Reçete 2: Kurucu / Influencer Yüzü ile Tutarlı Marka Kampanyası

* **Hedef:** Kurucunun tek bir vesikalık fotoğrafından yüzü hiç bozulmayan 5 yaşam tarzı görseli ve 2 viral video klibi üretmek.
* **Kullanılan Skiller:** `higgsfield-soul-id` $\rightarrow$ `higgsfield-product-photoshoot` $\rightarrow$ `higgsfield-generate`.

```bash
# 1. Adım: Kurucunun yüzünü eğit (Soul ID - 3 dakika, tek seferlik)
higgsfield soul-id create --name "founder" --soul-2 \
  --image headshot1.png --image headshot2.png ... \
  --max-train-steps 1000
# Dönen referans ID: ref_soul_123

# 2. Adım: Kurucunun elinde ürünle 5 farklı Instagram lifestyle karesi üret
higgsfield product-photoshoot create \
  --mode lifestyle_scene \
  --prompt "founder using product in modern creative workspace, morning sunlight" \
  --image urun.jpg \
  --count 5 \
  --output-dir ./photos

# 3. Adım: En iyi kareyi Kling 3.0 veya Seedance 2.0 ile videoya dönüştür (I2V)
higgsfield generate create kling3_0 \
  --prompt "Slow dolly push-in toward founder holding the product, founder delivers a confident smile" \
  --start-image ./photos/lifestyle-01.jpg \
  --duration 5 \
  --aspect_ratio 9:16 \
  --wait
```

---

### Reçete 3: Tamamlanmış Videonun Viralitesini Ölçme (Virality Predictor)

* **Hedef:** Videoyu yayına almadan önce ilk 3 saniyelik kancanın ve tutundurma eğrisinin algoritma testinden geçip geçmeyeceğini doğrulamak.
* **Kullanılan Araç:** `higgsfield-generate` (`brain_activity` / Virality Predictor).

```bash
# Videoyu Virality Predictor modeline gönder
higgsfield generate create brain_activity \
  --video ./final_render.mp4 \
  --wait
```
* **Çıktı Raporu:**
  * *Hook Strength Score (0-100)*: Kancanın başparmak durdurma gücü.
  * *Attention Curve*: İzleyicinin hangi saniyede sıkılacağı tahmini.
  * *Advocacy Multiplier*: DM paylaşımı ve kaydetme potansiyeli analizi.

---

### Reçete 4: Trend TikTok Müziği Eşleme ve Otomatik Yayınlama

* **Hedef:** Üretilen videoyu o anki en popüler TikTok müziğiyle vuruş vuruş senkronize edip hesaba göndermek.
* **Kullanılan MCP Araçları:** `tiktok_music_trending` $\rightarrow$ `tiktok_music_tune` $\rightarrow$ `tiktok_publish`.

```bash
# 1. TikTok'ta trending olan ilk 5 sesi listele
higgsfield tiktok_music_trending --limit 5

# 2. Videonun kesmelerini seçilen sesin vuruşuna göre miksle
higgsfield tiktok_music_tune --video ./final_clip.mp4 --music_id <trending_audio_id>

# 3. Hazır videoyu başlık ve etiketlerle TikTok'a zamanla/yayınla
higgsfield tiktok_publish \
  --video ./tuned_clip.mp4 \
  --caption "Bunu bilmek resmen hile gibi... #yapayzeka #marketing #ai #viraltiktok" \
  --privacy_level public
```

---

## 5. Özet Değerlendirme ve Tavsiye

Higgsfield MCP ve kütüphanenizdeki skiller bu alandaki **en eksiksiz ve üretim odaklı (production-ready) altyapıyı** sunmaktadır:

1. **Görsel Kalite için:** `higgsfield-product-photoshoot` ile 4K sabit hero görsel üretilir.
2. **Karakter Devamlılığı için:** `higgsfield-soul-id` ile yüz kayması sıfırlanır.
3. **Hareket & Animasyon için:** `higgsfield-generate` (Seedance 2.0 / Kling 3.0) veya DoP kamera kontrolleri kullanılır.
4. **Hızlı Reklam Üretimi için:** `Marketing Studio` (URL'den 4 varyantlı UGC reklamı) kullanılır.
5. **Kalite Kontrol için:** `virality_predictor` ile yayın öncesi A/B skorlaması yapılır.
6. **Dağıtım için:** `tiktok_*` araçlarıyla trend sesler eşlenip tek tıkla yayınlanır.
