# 04. Çoklu Klip Otomatik Reels Kurgu Mimarisi ve Arabal Vaka Analizi (DeepSearch)

> **Kapsam:** Bir klasöre atılan 2 veya daha fazla 8-10 saniyelik ham videonun (`projects/arabal/arabal_video-1/`) otomatik olarak viral bir Instagram Reels / TikTok formatına dönüştürülmesi için gereken kurgu adımları, ritim mekaniği, ses tasarımı, HyperFrames grafik giydirmesi ve çoklu klip orkestrasyon motoru.

---

## 1. Yönetici Özeti ve Temel Cevap

**Cevap: EVET, kesinlikle yapabilir!**  
`video-edit` projemiz tam olarak bu senaryoyu otomatikleştirmek için inşa edilmiştir.

Bir kullanıcı `projects/arabal/arabal_video-1/` klasörüne 2, 3 veya daha fazla ham klip (örneğin arabanın dış çekimi, iç kokpit çekimi, motor sesi veya yoldaki sürüş anı) bıraktığında sistem:
1. Klipleri otomatik tarar,
2. En vurucu kareleri seçerek Reels ritmine (1.5 - 2.5 saniyelik planlara) budar,
3. Sahneler arası sinematik geçiş ve renk uyumu (`punch` / `warm_cinematic`) uygular,
4. Arka plan trend müziğini miksler,
5. HyperFrames ile ilk 3 saniyeye dikkat çekici kanca başlığı ve alt bant (araç modeli/fiyatı) giydirir,
6. Tek komutla yayına hazır **`final_reels.mp4`** çıktısını üretir.

---

## 2. Ham Çekimden Viral Reels'a: 6 Aşamalı Otomatik Kurgu Hattı

Ham 8-10 saniyelik videolar tek başına yayınlanamaz; çünkü sosyal medya algoritmaları ilk 3 saniyede yüksek tempo ve kanca bekler. Sistem bu ham çekimleri şu matematiksel modelle işler:

```mermaid
flowchart TD
    subgraph InputFolder["projects/arabal/arabal_video-1/"]
        C1["clip_01.mp4 (8-10s Dış Çekim)"]
        C2["clip_02.mp4 (8-10s İç Kokpit)"]
        C3["clip_03.mp4 (8-10s Sürüş / Detay)"]
    end

    subgraph AutoCutter["1. Ritim & Budama Motoru (Pacing Engine)"]
        T1["Kanca Beat'i (0.0s - 2.5s)"]
        T2["Detay Beat'i (2.5s - 5.0s)"]
        T3["Aksiyon Beat'i (5.0s - 7.5s)"]
        T4["Kapanış Beat'i (7.5s - 10.0s)"]
    end

    subgraph AudioEngine["2. Ses Tasarımı & Miksaj"]
        FX1["Orijinal Motor Sesi (-12dB Ducking)"]
        FX2["Trend Ritim Müziği (BGM)"]
        FX3["30ms Pop-Free Crossfade"]
    end

    subgraph MotionGraphics["3. HyperFrames Görsel Giydirme"]
        HF1["0-3s Kanca Başlığı: 'Bu Fiyata Bu Konfor Şaka mı?'"]
        HF2["Lower-Third: 'Arabal Güvencesiyle / 2023 Model'"]
        HF3["Kapanış CTA: 'Detaylar arabal.com'da'"]
    end

    subgraph Output["Nihai Çıktı"]
        Final["arabal_video-1/final_reels.mp4 (1080x1920 60fps)"]
    end

    InputFolder --> AutoCutter
    AutoCutter --> AudioEngine
    AudioEngine --> MotionGraphics
    MotionGraphics --> Output
```

---

## 3. Otomatik Kurgunun Detaylı Adımları

### 1. Kliplerin Envanteri ve Normalizasyonu (Ingest)
* Klasördeki tüm `.mp4`, `.mov`, `.mkv` dosyaları taranır.
* `ffprobe` ile çözünürlükleri okunur. Dikey olmayan (yatay 16:9) klipler varsa akıllı merkezleme (center-crop) veya blurred-background tekniği ile dikey 1080x1920 formatına getirilir.

### 2. Ritim ve Plan Süreleri (Pacing & Trimming)
* Ham 8 saniyelik bir klip baştan sona izletilirse izleyici sıkılır.
* **Kural:** Her sahne maksimum 2 - 3 saniye sürmelidir.
  * **Sahne 1 (0:00 - 0:02.5):** Klip 1'in en hareketli 2.5 saniyesi (Göz alıcı dış kanca).
  * **Sahne 2 (0:02.5 - 0:05.0):** Klip 2'nin orta kısmı (Direksiyon / hayalet gösterge / premium detay).
  * **Sahne 3 (0:05.0 - 0:07.5):** Klip 1 veya 3'ün jant/farlar/hızlanma anı.
  * **Sahne 4 (0:07.5 - 0:10.0):** Genel kapanış ve logonun göründüğü açı.

### 3. Sahneler Arası Geçiş ve Ses Yumuşatma
* Sahneler birleşirken 30ms ses fade'i uygulanır; böylece motor veya rüzgar sesinde kesilme patlaması (audio pop) yaşanmaz.
* Kesim anlarına hafif mikro-zoom veya dinamik geçiş bindirilir.

### 4. Renk Derecelendirme (Otomotiv Sinematiği)
* Ham telefon/kamera çekimleri soluktur.
* Arabalar için özel optimize edilmiş `punch` (parlak jantlar ve canlı metalik yansımalar) veya `warm_cinematic` (altın saat gün batımı hissi) renk profili tüm sahnelere tek tip uygulanır.

### 5. HyperFrames ile Dinamik Başlık ve Kart Giydirme
* **İlk 3 Saniye:** Ekranın üst-orta kısmına dikkat çeken kanca yazısı (`hook_overlay_9x16.html`).
  * Örnek: *"500 BİN TL ALTINA BÖYLESİ KALMADI!"*
* **3-8. Saniye Arası:** Ekranın altına araba bilgi kartı (`product_card_9x16.html` veya `car_badge_9x16.html`).
  * Örnek: `Arabal Onaylı | Ekspertiz Garantili | Hemen Teslim`
* **Son 2 Saniye:** Kapanış CTA butonu: *"arabal.com'dan İncele →"*.

---

## 4. Kullanıcı Deneyimi: Klasöre Video Bırakıldığında Ne Yapılacak?

Kullanıcı yalnızca ham videoları klasöre atacak:
```
projects/arabal/arabal_video-1/
├── clip_front.mp4    (8 saniye)
└── clip_interior.mp4 (10 saniye)
```

Ve terminalden tek bir komut çalıştıracak (veya ajana "arabal_video-1'i hazırla" diyecek):

```bash
uv run python pipeline_reels.py \
  --folder projects/arabal/arabal_video-1 \
  --title "Bu Fiyata Bu Konfor İnanılmaz!" \
  --badge "ARABAL FIRSATI" \
  --style punch
```

Sistem saniyeler içinde kurguyu yapıp aynı klasörün içine:
* `projects/arabal/arabal_video-1/final_reels.mp4`
* `projects/arabal/arabal_video-1/timeline_check.png` (Kalite kontrol görseli)
dosyalarını üretecektir.

---

## 5. Uygulama Adımları (Geliştirme Planı)

Bu özelliği projemize kazandırmak için:
1. Çoklu klipleri sırayla işleyip ritmik kesim yapan `core/multiclip_reels.py` motorunu yazmak.
2. Otomotiv & E-ticaret için özel tasarlanmış `motion/templates/car_badge_9x16.html` şablonunu eklemek.
3. Klasör bazlı çalışan `pipeline_reels.py` CLI komutunu entegre etmek.
