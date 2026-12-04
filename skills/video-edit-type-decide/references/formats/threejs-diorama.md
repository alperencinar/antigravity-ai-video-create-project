# Format 5: `threejs_diorama` — 3D Voxel Diorama + Çift Maskot + Diegetik Laptop Motion Sahnesi

> **Olgunluk (`maturity`):** `experimental` *(ilk `audit >= 90/100` + kullanıcı onayı sonrası `promote-style` ile `canonical` terfi ettirilebilir)*  
> **Motor (`--engine`):** `hyperframes` (`HyperFrames 0.8.30` + Offline `Three.js` + Apple Metal WebGL2 `--browser-gpu`)  
> **Ses (`audio_mode`):** `dual_voice_dialogue` (`video-edit/tools/voiceover.py --dialogue turns.json` — 2 farklı Gemini 3.8 Flash TTS sesi + tur bazlı Whisper kelime zamanlaması)

---

## 1. Mimari & 5 Katmanlı Sahne Yapısı

1. **Katman 1 — 3D Gece Odası Dioraması (`Three.js`):** Koyu gece penceresi, bulanık sıcak şehir ışığı bokeh kutuları, `mulberry32` deterministik kar/toz parçacıkları ve üstte sıcak peri ışıkları (emissive küreler + yumuşak halo).
2. **Katman 2 — 3D Laptop Sahnesi:** Hafif eğimli koyu mat ekran çerçevesi + mavi arka aydınlatmalı 3D tuş dizisi + trackpad.
3. **Katman 3 — Çift Karakter & Gerçek 30fps RMS Dudak Senkronu (`lip_env`):**
   - **Sol Karakter (Yaratıcı / Kullanıcı Voxel Avatarı):** `diorama_config.json` ile saç, ten, `mustache` + `goatee`, hoodie, pantolon, kupa rengi özelleştirilebilir; `neutral` / `shock` / `happy` mimikleri ve gerçek 30fps RMS `lip_env` (`closed` / `mid` / `open` diş+dil) ağız animasyonu yalnızca aktif konuşmacı (`speaker === "creator"`) iken oynar.
   - **Sağ Karakter (Kalıcı Antigravity Hover-Bot Maskotu):** Varsayılan (`--mascot-mode auto|antigravity`) olarak `assets/mascots/antigravity_hoverbot_{closed,mid,open}.png` 3-durumlu piksel-kilitli sprite düzlemi + elektrik mavi-mor neon hale + parlak kıvılcım parçacıkları yüklenir (`sprite` yoksa prosedürel 3D küp yedeğine düşer). `speaker === "mascot"` iken ses enerjisine kilitli ağız açılımı (`closed ↔ mid ↔ open`) + elastik tepki uygular.
4. **Katman 4 — Diegetik 3D Laptop Ekranı (`THREE.CanvasTexture` @ `1024×640`) & Üst HUD Hapı:**
   - Her karede deterministik 2D Canvas çizilir ve 3D ekran mesh'ine `THREE.CanvasTexture` olarak giydirilir (`texture.needsUpdate = true`); opsiyonel `hud_pill` özelliğiyle üst güvenli bölgede (`#hud-top-pill`, `top: 132px`) canlı sahne sayacı/telemetrisi gösterilir.
   - Desteklenen parametrik sahne modları: `hero_compare`, `repo_stars`, `storyboard_cards`, `timeline_editor`, `cta_social`, `jarvis_budget`, `jarvis_arch_orb`, `jarvis_setup_flow`, `jarvis_morning_scan`, `jarvis_cost_compare`, `jarvis_cta_dm`.
5. **Katman 5 — Üst/Alt Akıllı Kinetik Altyazı + 5 Açılı 3D Kamera Rig'i:**
   - Kamera `wide`, `wide_angle`, `screen_focus` (`z=9.80` büyük tam-ekran gösterimi), `closeup_left` ve `closeup_right` arasında keser; uzun (`>2.35s`) ekran-odaklı turlarda `SUB_BEAT_ALT` laptop ekranını asla gözden kaybetmez (`wide`/`screen_focus` ↔ `wide_angle`).
   - Altyazı `wide` kadrajda üstte (`212px`, HUD pill altında net hava boşluğu), `screen_focus` (`1395px`) ve `closeup` (`1320px`) anlarında karakter/ekran üstünü kapatmayacak biçimde alta yerleşir.

---

## 2. Hızlı Kurulum & Üretim Akışı

```bash
# 1. Projeye 3D Diorama şablonunu kopyala ve marka kitini özelleştir
python3 video-edit/motion/templates/threejs_diorama/scaffold_diorama.py \
  --dir projects/<marka>/<proje> \
  --brand-name "<MARKA>" --handle "@<hesabin>" --cta-keyword "<KELIME>"

# 2. Çift sesli diyalog + kesin konuşmacı/kelime zamanlaması üret
python3 video-edit/tools/voiceover.py \
  --dialogue projects/<marka>/<proje>/composition/dialogue.json \
  -o projects/<marka>/<proje>/composition/master_dialogue.wav \
  --timings-out projects/<marka>/<proje>/composition/dialogue_timings.json

# 3. HyperFrames WebGL2 (--browser-gpu) ile render + De-AI (temiz CGI, ağır grensiz) + >=90 denetim
python3 skills/video-create-orchestrator/scripts/orchestrate.py run \
  --dir projects/<marka>/<proje> --edit-style threejs_diorama --engine hyperframes
```

---

## 3. Değişmez Determinizm & Kalite Kuralları

- **Sıfır CDN / Offline `three`:** Render sırasında ağdan modül çekilmez; yerel `video-edit/node_modules/three` veya kompozisyon içi vendored `three.module.js` kullanılır.
- **Tam Kare Süresi:** `data-duration` kesinlikle `N × (1/30s)` tam kare katıdır (`safe_composition_duration`).
- **Async Timeline Kilidi:** `window.__timelines["threejs-diorama"]` yalnızca sahne + doku + veri yüklemesi tamamlandıktan sonra kaydedilir (sıfır 45s timeout).
- **Temiz CGI Sterilizasyonu:** `de_ai_noise_default: false` — metadata/Lavf temizliği + EBU R128 `-14 LUFS` uygulanır, ancak keskin 3D voxel yüzeyi bozacak ağır kamera CMOS greni basılmaz.
