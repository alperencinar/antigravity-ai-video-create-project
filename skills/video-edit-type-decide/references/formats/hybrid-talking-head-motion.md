# Format 4: `hybrid_talking_head_motion` — Talking-Head + Tactile Motion B-Roll Hibrit

- **Takma Adlar:** `hybrid`, `hibrit`, `talking_head_motion`, `aroll_broll_hybrid`
- **Motor:** `hybrid` (`Google Flow Omni 1.2 Flash A-Roll` + `3-Layer HyperFrames`) + `MasterPostProcessor (crf=19)`
- **Oran & Ses:** `~%45–55` Canlı A-Roll ↔ `~%45–55` Tam Ekran Kolaj · Konuşmacı dudak senkronu
- **Referans Örnekler:** `projects/ALPEREN/video-32-kesfetin-3-kilidi-hibrit`, `projects/ALPEREN/video-33-claude-13-skill-hibrit`, `projects/ALPEREN/video-38-viral-video-klonla` (`viral-video-klonla_v2_pro.mp4`)

## Ne Zaman Seçilir?
- En yüksek tutundurma ve en düşük `skip rate (<%35)` hedeflendiğinde: açılış ve vurguda konuşmacının gerçek yüzü + el jesti güven verir, her 2–4 saniyede ise tam ekran Tactile Paper-Cut B-Roll dünyasına kesilir.

## Skip-Rate Kırıcı v2.0 Kurgu Sözleşmesi (`Öğrenme #40–#44` — ZORUNLU)
1. **0.00–2.16s Tek Dikey Odak Sütunu & Banner-Blindness Kalkanı (Single Vertical Focal Stack):**
   - **Üst Seri/Reklam Şeridini Gizle:** `#top-ribbon` ilk `0.00–2.16s` boyunca **GİZLİ (`opacity: 0`)** tutulur; açılışta "kurs/reklam afişi" refleksi yaratılmaz (`2.18s`'te temizce kayarak gelir).
   - **Üst-Orta Görsel Kanıt (`Y: 162..498px, X: 140..940px`):** `0.00s` karesinde konuşmacının başı üstündeki boş duvar yerine, videonun vaadini/tehdidini `0.3s`'te görselleştiren yüksek kontrastlı canlı grafik / kanıt kartı (ör. düşen retention grafiği, `148 KAYDEDİLEN → 0 ÇEKİLEN`) merkezde yer alır.
   - **Instagram-Natif Merak Başlık Hapı (`Y: 508..576px`):** Görsel kanıtın hemen altında, konuşmacı alnının hemen üstünde **3–6 kelimelik** beyaz yüksek kontrastlı merak hapı (`Kaydettiğini hiç çekmedin ❌`).
   - **Kutusuz Altyazı Varsayılanı & Stagger Kuralı (`#56`):** Konuşmacı + B-Roll Hibrit akışta altyazılar varsayılan olarak **kutusuzdur** (`background: transparent; border: none; paint-order: stroke fill; -webkit-text-stroke: 8px..9px #091814`), `.sub-line` `gap >= 20px` ve JS vurgu ölçeği `<= 1.07` tutulur (arka planlı `.sub-box` hapı yalnızca açık kullanıcı isteğiyle konur). GSAP `stagger` ile açılan chiplerde başlangıç CSS `opacity: 0; visibility: hidden` verilip `immediateRender: false` eklenmez.
   - **Hızlı 1–3 Kelimelik Göğüs Altyazısı (`Y: 950..1070px` A-Roll / `Y: 1210..1450px` B-Roll):** İzleyicinin gözü `Üst Görsel → Merak Hapı → Yüz → Altyazı` arasında yalnızca tek bir dar dikey eksende kalır; köşeden köşeye göz sıçraması sıfırlanır.
   - **A-Roll & B-Roll 2-Vuruşlu Jest Pası (`#55`):** A-Roll kapanışlarındaki direkt hitap + 2-vuruşlu el jestleri (`"Şimdi bak:"`, `"Sence X mı, yoksa Y mi?"`) B-Roll kesmeleriyle eşzamanlı planlanır.
2. **Ucuz Zoom Spam Yasağı (Anti-Cheap-Zoom Cap):**
   - 30 saniyelik bir videoda en fazla **2–3 kasıtlı push-in** kullanılır. Konuşmacı A-Roll'de mekanik `1.00x ↔ 1.18x` sallanma yerine sakin kadraj (`1.00x → 1.07x` doğal nefes) + gerçek görsel kanıt ve B-Roll kesmeleriyle ritim kurulur.
3. **Görsel Dikkat Rehberleri (Visual Attention Guides):**
   - Çok öğeli B-Roll ve arayüz kartlarında izleyicinin nereye bakacağı şansa bırakılmaz: animasyonlu SVG yönlendirme oku (`arrow`), neon vurgu çerçevesi (`highlight glow`), veya diğer alanları hafif karartma (dimming) kullanılır.
4. **Stüdyo Ses Yatağı & 3 Katmanlı Ses Yönetmenliği (`assets/audio/` + `video-edit/core/audio_bed_engine.py`):**
   - Ucuz/düz kurumsal fon müziği **YASAKTIR**. `assets/audio/audio_catalog.json` (`--list-catalog`) içinden videonun duygusuna uygun stüdyo parçası (`neffex_free_me`, `psychology_slow`, `romantic_warm`, `mystery_suspense`, `luxury_chill` veya `none`) seçilir; `2400Hz -3.5dB` vokal cebi EQ + dinamik gerçek-LUFS kalibrasyonu + yumuşak `-1.8dB` tutkal ducking uygulanır.
   - **Doğal Drop veya Yumuşak Müzikal Nefes:** `neffex_free_me` gibi doğal Chorus Drop içeren parçalarda suni sessizlik kesintisi yapılmaz; diğer parçalarda büyük ifşa/CTA öncesi en fazla 1 adet yumuşak `160ms/120ms` kosinüs `-16 dB` müzikal nefes + `align="peak"`/`align="end"` dalga-formu doğrulanmış SFX kullanılır. `0.00s` anında vokal maskelemeyen `<=220Hz` **`hook_sub_hit.wav`** (`-16.5 dBFS`) kullanılabilir.
5. **Aşama-1 Proaktif Prop Denetimi & Motor Şeffaflığı (Öğrenme #48):**
   - Kurgu planı sunulurken `assets/props/` taranır; konseptin merkez metaforuna özel prop eksikse `image-generator` (Nano Banana Pro) ile 1–2 yeni şeffaf PNG + `#FAF6EC` `*_diecut.png` üretimi baştan planlanır.
   - Planda React/Remotion yerine neden **3 Katmanlı HyperFrames (HTML/CSS 3D + GSAP + SVG)** kullanıldığı ve her B-Roll/A-Roll sahnesindeki ana animasyon mekanikleri açıkça özetlenir.

## Battle-Tested Üretim & Kurgu Sözleşmesi (`Öğrenme #33–#35`)
1. **Editoryal 9:16 Fon, Vision Kapısı & Flow `"Skill"` Kalkanı:**
   - B-Roll krem kağıdı (`#F3EEE4`) ile ton uyumlu editorial fon (`assets/photos/alperen_editorial_cream_9x16.png`) seçilir. Her `partN.mp4` sonrası `orchestrate.py verify-part --vision on` (`gemini-3.8-flash`) kapısı zorunludur.
   - `"Skill"` kelimesi `"kill"` alt dizesi taşıdığı için `generate_prompt.py` otomatik olarak Flow promptunda fonetik `"Skil"` yazar; ekrandaki HUD/altyazıda normal `"SKILL"` kalır.
2. **Pre-Roll Trim (`~0.167s`) + `-g 30` Birleştirme + Tam Kare Loop Kilidi:**
   - Başlangıçtaki dijital sessizlik/nefes boşluğu `ffmpeg -ss 0.167` ile budanır; tüm klipler `-g 30 -keyint_min 30 -pix_fmt yuv420p` ile `composition/assets/aroll_stitched.mp4` içine birleştirilir.
   - Kompozisyon süresi `edit_style_registry.safe_composition_duration(dur, fps=30, nb_frames=...)` ile (`N * 1/30s`) kilitlenir (`ceil` YASAK; son kareye `#loop-frame0-img` konmaz; CTA son `0.55s`'te suni gizlenmez).
3. **3 Katmanlı Sahne, `#FAF6EC` Die-Cut Kontur & Ankraj:**
   - **Layer 1 (`#aroll-stage`):** Konuşmacı kamerası + punch-in + Segment 1 `0.06s` giriş enerjisi (`>= 1.20x`).
   - **Layer 2 (`#aroll-overlays`):** Sabit güvenlik slotlarında `prop_*.png` sticker'ları (`assets/props/`), belden kesik insan cutout'u mutlaka önündeki bilet/kart arkasında (`z < kart`).
   - **Layer 3 (`#broll-world`):** Koyu zeminde silüet kaybını ve `duplicate_media_discovery_risk` çakışmasını önlemek için `#FAF6EC` krem konturlu **`prop_*_diecut.png`** varlıkları kullanılır.
4. **Senkron Geçişler (`z: 44–45`), Pre-Staged Doluluk & `#beat-glaze`:**
   - Jump-cut `addFlash` yerine eşzamanlı el değiştirme geçişleri (*Vertical Sheet Push-Up*, *Horizontal Push*, *2-Block Wipe*, *Elastic Peel*, *Circle Iris*) uygulanır ve `#top-ribbon` (`z:60`) / `#subtitle-rail` (`z:70`) **altında** (`z: 44–45`) tutulur (`72/72` kontrast).
   - Pano/kartlar `0.42–0.55` taslak opaklıkta önden hazır bekler + kilit kare dışı `65ms` `#beat-glaze` ışık vuruşlarıyla ritim `~1.65s` / shot bandına çekilir.
5. **SVG, Reverse-Seek & Damga Hijyeni + Final Render:**
   - `<svg>` öğeleri `drawStroke` anına kadar `opacity: 0` tutulur (`round` uç nokta hatasını önler); renkli çapraz çizgiler `grayscale()` dışına taşınır; sayaç/cetvel metni saf `onUpdate(tl.time())` ile hesaplanır; döndürülmüş damgalar `display:flex; flex-direction:column; gap:10px` içine alınır (`content_overlap: 0`).
   - Disk `< 10 GB` ise `--low-memory-mode` + `MasterPostProcessor.finalize(..., media_type=MediaType.SYNTHETIC_AI, crf=19, preset="medium")`.


## Preset 2: `split_graphic_talking_head` / `story_arc_dark_split` (Üst Grafik + Alt Konuşmacı Kutusu)
- **Ne Zaman Kullanılır:** 45–90s öğretici / hikaye kurgusu videolarında koyu tuval (`#06070a`) animasyonlu SVG eğri/grafik ile alt konuşmacı kadrajını birleştirirken (`screen_record.mp4` gerektirmez).
- **Kompozisyon Geometrisi (1080×1920):**
  - **Üst ~%68–70 Grafik Alanı (`Y: 150..1160`):** `video-edit/motion/blocks/story-arc-chart/story-arc-chart.html` başlangıç bloğu (70/100 → 90/100 Testere Dişi eğri karşılaştırması, segment bar).
  - **Orta 1–2 Kelime Altyazı (`Y: 1230`):** Sağ kenar ikonları (`X > 900`) ve üst bannerlardan uzak yüksek kontrastlı kelime vurgusu.
  - **Alt Yuvarlatılmış Konuşmacı Kutusu (`64, 1320, 952x520`, `border-radius: 28px`):** `framing.mode: "split_graphic_bottom"` (FFmpeg/HyperFrames) veya tam ekran A-Roll kesmeleriyle dönüşümlü kullanım.
