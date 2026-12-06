---
name: video-edit-type-decide
version: 1.2.0
description: |
  Single source of truth for video edit formats, open-set style discovery, and selection inside the video-create-orchestrator council.
  Explains available canonical edit styles (`talking_head_hud`, `talking_head_pip`, `faceless_motion`, `hybrid_talking_head_motion`) plus newly discovered formats (`threejs_diorama` — 3D Voxel Diorama + Dual Mascot + Diegetic Laptop), runs Open-Set Novel Style Discovery (`NOVEL_EDIT_STYLE_DETECTED`) from `blueprint.json` (`visual_dna`), and manages the `experimental -> canonical` promotion lifecycle (`register-style`, `promote-style`, `add-preset`).
  Use when: "edit tipleri neler", "hangi edit tipi", "format seç", "kurgu türü", "video-edit-type-decide", "talking head mi motion mı", "hibrit mi motion mı", "3d diorama", "yeni edit tipi ekle", or whenever the council resolves `--edit-style`.
argument-hint: "[list | decide | register-style | promote-style | add-preset] [--goal <text>] [--has-face true|false|auto] [--has-screen-record true|false|auto] [--broll-level none|pip|full|auto] [--dir <path>] [--blueprint <path>] [--include-experimental] [--json]"
tags:
  - edit-style
  - format-router
  - open-set-discovery
  - video-production
  - progressive-disclosure
user-invocable: true
allowed-tools: Bash, ask_question, read_file
---

# 🎛️ Video Edit Type Decide (Edit Tipi Seçim, Açık-Küme Keşif & Format Kataloğu v1.2)

Bu skill, video konseyindeki **tüm edit tiplerinin tek resmi tanım, açık-küme keşif (`Open-Set Discovery`) ve karar merkezidir** ([references/edit_styles.json](references/edit_styles.json)). Diğer konsey skilleri (`video-create-orchestrator`, `video-script-architect`, `ai-video-prompt-generator`, `video-edit`) format detaylarını kopyalamaz; ihtiyaç duyduğunda yalnızca bu skile ve seçilen **tek formatın** referansına başvurur.

> **`/video-create-goal` ile Farkı:** `/video-create-goal` kanal/hesap kurulumunu (`workspace/profile/workspace_profile.json`) tek seferde yapar; **`/video-edit-type-decide`** ise *"Elimdeki bu video konusu, referans videonun `visual_dna`'sı ve eldeki materyaller için hangi edit tipi seçilmeli — yoksa katalogda olmayan yepyeni bir kurgu formatı mı keşfedildi?"* sorusunu yanıtlar ve kuralları verir.

---

## 📊 1. Mevcut Edit Tipleri Kataloğu (4 Canonical + 1 Experimental Format)

| Format ID (`--edit-style`) | Olgunluk | Takma Adlar | A-Roll / B-Roll Dengesi | Kurgu Motoru (`--engine`) | Ses Kaynağı | İdeal Durum & Örnekler |
| :--- | :---: | :--- | :---: | :--- | :--- | :--- |
| **`talking_head_hud`** | `canonical` | `hud`, `broadcast`, `video20_30` | `%100` Konuşmacı / `%0` Tam B-Roll | `viral_engine` (`PIL + FFmpeg`) | Flow / Kamera dudak senkronu | Kişisel otorite, günlük uzmanlık, hızlı duyuru (`video-20..31`) |
| **`talking_head_pip`** | `canonical` | `pip`, `evidence`, `split` | `%100` Konuşmacı + Sol/Split Kanıt | `viral_engine` (`PIL + PiP/Split`) | Flow / Kamera dudak senkronu | Uygulama ekranı demosu, kanıt klibi, yazılım kurulumu (`video-23, 26, 30`) |
| **`faceless_motion`** | `canonical` | `motion`, `faceless`, `paper_cut` | `%0` Kamera / `%100` Kağıt-Kolaj | `hyperframes` (`HTML/CSS/GSAP`) | `Gemini 3.8 Flash TTS` / dış ses | Kamera/yüz olmadan mekanizma anlatımı (`video-32-kesfetin-3-kilidi-motion`) |
| **`hybrid_talking_head_motion`** | `canonical` | `hybrid`, `hibrit`, `talking_head_motion` | `~%45–55` A-Roll ↔ `~%45–55` Kolaj | `hybrid` (`Flow + 3-Layer HyperFrames`) | Flow dudak senkronu (`Omni 1.2 Flash`) | En yüksek tutundurma: gerçek yüz güveni + tam ekran kağıt-kolaj (`video-32/33`) |
| **`threejs_diorama`** | `experimental` | `voxel_diorama`, `diorama`, `3d_diorama` | `%0` Kamera / `%100` 3D Voxel Diorama | `hyperframes` (`Three.js WebGL2 --browser-gpu`) | `voiceover.py --dialogue` (Çift ses diyalog) | 3D Voxel gece odası, çift maskot/avatar reaksiyon, diegetik 3D laptop ekranı (`video-34`) |

> **Ek Yetenekler (Format Değil Yardımcı Motorlar):** Dış ses veya çift karakter diyalogu gerekiyorsa **`Gemini 3.8 Flash TTS`** (`video-edit/tools/voiceover.py` — tek ses veya `--dialogue turns.json` çift ses + kelime hizalama), canlı React/Expo UI bileşenleri render edilecekse **`Remotion`** devreye alınır.

---

## 🧭 2. Karar Ağacı & Açık-Küme Keşif Protokolü (Open-Set Discovery)

1. **Referans Video (`--blueprint`) Varsa Önce `visual_dna` Okunur:**
   - `video-analyze` (`deconstruct_video.py --vision auto`) 6 karelik temas sayfasını analiz edip `blueprint.json -> visual_dna` üretir.
   - `decide_edit_style.py decide --blueprint <path> --json` çalıştırıldığında:
     - Bilinen bir stile yüksek güvenle eşleşirse (`match_confidence >= 75`; `threejs_diorama` için `>= 70`) `status: "MATCHED"` ile doğrudan o format önerilir.
     - Katalogda olmayan bir görsel kurgu tespit edilirse (**`status: "NOVEL_EDIT_STYLE_DETECTED"`** ve `novel_style_detected: true`):
       - **Sadece estetik/tema farkıysa** (ör. neon cyberpunk HUD, koyu gazete kolajı): `discovery_action: "add_visual_preset"` döner → yeni format açma, `add-preset` ile mevcut kanonik stile görsel tema ekle (katalog şişmesini önler).
       - **Yapısal motor/sahne farkıysa** (ör. 3D diorama, stop-motion, 2D karakter diyalogu): `discovery_action: "research_and_register_experimental"` döner → Antigravity internetten tekniği araştırır, teknik yapılabilirlik + şablon/araç gereksinimini **kullanıcıya onaylatır**, onay gelince `register-style` ile **`experimental`** olarak sisteme kaydeder.
2. **Yeni Keşfedilen Formatların Olgunlaşma Kapısı (`experimental -> canonical`):**
   - `register-style` her yeni stili daima `maturity: "experimental"` olarak ekler (bozuk/denenmemiş formatlar varsayılan kanonik listeyi kirletmez).
   - En az **1 canlı uçtan uca render + görsel kare QA + `virality_score >= 90/100`** kanıtlandıktan sonra `promote-style --id <style_id> --project-dir <proje>` (veya `--virality-score <skor>`) ile **`canonical`** seviyesine terfi ettirilir.

```bash
# 1) Referans blueprint'ten otomatik format & yeni stil keşfi
python3 skills/video-edit-type-decide/scripts/decide_edit_style.py decide \
  --blueprint blueprints/ref/blueprint.json --json

# 2) Tüm formatları (experimental dahil) listele
python3 skills/video-edit-type-decide/scripts/decide_edit_style.py list --include-experimental

# 3) Onaylı yeni formatı experimental olarak kaydet / kanoniğe terfi ettir / tema ekle
python3 skills/video-edit-type-decide/scripts/decide_edit_style.py register-style \
  --id isometric_explainer --label "Isometric 2.5D Explainer" \
  --engine hyperframes --audio-mode single_voice --alias isometric
python3 skills/video-edit-type-decide/scripts/decide_edit_style.py promote-style --id threejs_diorama
python3 skills/video-edit-type-decide/scripts/decide_edit_style.py add-preset --style faceless_motion --preset neon_editorial
```

---

## 📂 3. Sadece Seçilen Formatın Kurallarını Yükle (Progressive Disclosure)

Karar verildikten sonra **yalnızca seçilen tek formatın** referans dosyasını oku; diğer formatların kurallarını bağlama yükleme:

- **`talking_head_hud`** → [references/formats/talking-head-hud.md](references/formats/talking-head-hud.md)
- **`talking_head_pip`** → [references/formats/talking-head-pip.md](references/formats/talking-head-pip.md)
- **`faceless_motion`** → [references/formats/faceless-motion.md](references/formats/faceless-motion.md)
- **`hybrid_talking_head_motion`** → [references/formats/hybrid-talking-head-motion.md](references/formats/hybrid-talking-head-motion.md)
- **`threejs_diorama`** → [references/formats/threejs-diorama.md](references/formats/threejs-diorama.md)
- **Makine Sözleşmesi (Tek Kaynak JSON v1.2)** → [references/edit_styles.json](references/edit_styles.json)


## 🆕 Split-Graphic Story Arc Routing (`split_graphic_talking_head`)
- **Ne Zaman Tetiklenir?** `mixed_hybrid` (konuşmacı + üst karanlık SVG/grafik veya story-arc eğrisi) sinyali olup `has_diegetic_screen == false` olduğunda ve `screen_record.mp4` mevcut değilse `talking_head_pip` yerine `hybrid_talking_head_motion` seçilir; çıktı `recommended_visual_preset: "split_graphic_talking_head"` ve `recommended_block: "video-edit/motion/blocks/story-arc-chart/story-arc-chart.html"` döndürür.
- **Aliaslar:** `split_graphic_talking_head`, `split_graphic`, `story_arc_split` -> `hybrid_talking_head_motion` (4 kanonik stil şeması v1.2 korunur).
