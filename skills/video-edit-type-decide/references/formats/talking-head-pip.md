# Format 2: `talking_head_pip` (Kanıt Koridoru / PiP-Split)

- **Takma Adlar:** `pip`, `evidence`, `split`, `pip_hud`, `split_vertical`
- **Motor:** `viral_engine` (`UniversalViralEngine v6.5` + `Evidence Video Corridor` / `UniversalFramingEngine`)
- **Oran & Ses:** `%100` Konuşmacı + Sol/Split Kanıt veya Uygulama Ekranı · Konuşmacı dudak senkronu
- **Referans Örnekler:** `projects/ALPEREN/video-23-proof-hallucination-gate`, `video-26-live-zero-code-setup`, `video-30-faceless-channel-creators`

## Ne Zaman Seçilir?
- Anlatılan ürün, kod veya sonucun **aynı anda ekranda görsel kanıtla** desteklenmesi gerektiğinde.
- Kullanıcının elinde `screen_record.mp4` veya `evidence/` klipleri varsa (`orchestrate.py next` eksikse kullanıcıdan ister).

## Alt Modlar & Kurgu Kuralları
1. **Sol Kanıt Koridoru (`Video 23 / 26 / 30`):** Konuşmacı ana kadranda kalırken Part 2–3 boyunca sol kenarda (**`X: 28..308`**, yüz koridoru $X: 300\text{–}780$ ile çakışmadan) mini video/ekran kaydı PiP kartı akar.
2. **Dairesel PIP (`--framing pip_facecam`):** Uygulama ekran kaydı tam sahne (`1080×1920`) oynarken sağ üstte `320×320` antialias maskeli konuşmacı (`X=700, Y=220`).
3. **50/50 Split-Vertical (`--framing split_vertical`):** Üst `%50` konuşmacı (`1080×960`), alt `%50` uygulama/kanıt (`1080×960`) ve arada `4px` bölücü çizgi.
4. **Yüzsüz AI Kanıt Klibi:** `evidence/` için Google Flow'dan ek klip üretilecekse `ZERO avatar / ZERO on-screen UI chips` kuralıyla saf B-Roll üretilip `video-de-ai` ile sterilize edilir.
5. **Final Kodlama:** `MasterPostProcessor.finalize(..., crf=14, enable_de_ai=True)`.
