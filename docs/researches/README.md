# AI Destekli Viral Video Üretim Kılavuzu ve Araştırma Kütüphanesi

Bu dizin, **Higgsfield AI**, **Google Flow / Google Veo 3.1**, **Text-to-Video (T2V)** ve **Image-to-Video (I2V)** teknolojileri kullanılarak Instagram Reels, TikTok ve YouTube Shorts üzerinde viral olabilecek videoların nasıl üretileceğini adım adım açıklayan araştırma, mimari, prompt şablonları ve uygulama dökümanlarını içerir.

---

## 📚 Araştırma Dökümanları ve Kılavuzlar

| Döküman | Konu Başlığı | Açıklama |
| :--- | :--- | :--- |
| [**01. Kısa Video Algoritmaları & İzlenme Tutundurma**](01_viral_shortform_algorithms_and_retention_mechanics.md) | Algoritmalar, Kanca Psikolojisi & Ses Kurgusu | TikTok tamamlanma oranları, Reels "Sends per Reach" (DM paylaşımı), YouTube Shorts VVSA (%75+ kuralı), 4 kanca arketipi, ElevenLabs ses mimarisi, Foley SFX ve kusursuz döngü (infinite loop) mühendisliği. |
| [**02. Higgsfield AI Prodüksiyon & Hareket Kılavuzu**](02_higgsfield_ai_production_and_motion_playbook.md) | Higgsfield AI, DoP, Soul ID & Shorts Studio | Shorts Studio 40+ preset (Bold Urban, Claymation vb.), DoP kamera kontrolleri (dolly, orbit, crash zoom), Soul ID ile sıfır yüz kayması, I2V üstünlüğü ve katmanlı MCSLA prompt formülü. |
| [**03. Google Flow & Veo Sinematik Kılavuzu**](03_google_flow_and_veo_cinematic_workflows.md) | Google Flow, SceneBuilder & Veo 3.1 | Google Flow kreatif çalışma alanı, Gemini Omni ajanı, Veo 3.1 akışkan ve materyal fiziği, yerel 4K ve senkronize ses, ilk/son kare (Start/End Frame) enterpolasyonu ve "Ingredients to Video" tutarlılık mimarisi. |
| [**04. Uçtan Uca Viral AI Video Pipeline'ı & Promptlar**](04_end_to_end_viral_ai_video_pipeline.md) | 6 Aşamalı Üretim Hattı & Hazır Şablonlar | Fikirden yayına üretim fabrikası (Script -> Hero Asset -> Motion -> Audio -> Post-Production -> A/B Scale), I2V vs T2V karşılaştırma matrisi, 5 farklı niş için kopyala-yapıştır hazır promptlar. |
| [**06. Higgsfield MCP Araçları & Yetenekleri**](06_higgsfield_mcp_skills_and_capabilities.md) | Sistem Skilleri, MCP Araçları & Otomasyon | Higgsfield MCP araçları (50+ fonksiyon), sistemde kurulu 8 Higgsfield skili (`higgsfield-generate`, `soul-id`, `product-photoshoot` vb.), Virality Predictor, Marketing Studio ve TikTok entegrasyonu. |
| [**07. Nöral Viralite Tahmini & Derin Denetim**](07_neural_virality_prediction_and_deep_auditing.md) | Nöro-Tahminleme, TRIBE v2 & ByteDance RAD | Higgsfield `brain_activity` kortikal haritalaması, Varsayılan Mod Ağı (DMN) sıkılma tespiti, basit kuralların hata modları ve 5 ileri tahmin boyutu (optik akış, EBU R128, safe-zone, SSIM döngüsü). |
| [**09. Viral Video Formatları & AI Prodüksiyon**](09_viral_video_formats_and_ai_production_playbook.md) | 8 Büyük Format & Yapay Zeka Fabrikası | UGC, Fake Podcast (SM7B mikrofon stabilite hilesi), Sokak Röportajı (Vox Pop), Green Screen, FOOH 3D sürrealizm, ASMR Unboxing ve ürün tipine göre format eşleme matrisi. |

---

## 🛠️ Sistemdeki Özel Ajan Becerileri (Agent Skills)

1. [**`ai-video-prompt-generator`**](../../skills/ai-video-prompt-generator/SKILL.md)
   * Herhangi bir ürün için **Google Flow (Veo 3.1)** 6 katmanlı promptları, **Higgsfield MCSLA** komutları, **FLUX 4K** hero görsel promptları ve 4 aşamalı SceneBuilder storyboard'ları derler.
   * CLI: `python3 skills/ai-video-prompt-generator/scripts/generate_prompt.py --product-name "..." --product-type "..." --value-prop "..."`

2. [**`video-virality-predictor`**](../../skills/video-virality-predictor/SKILL.md)
   * Yayın öncesi bitmiş videoları veya senaryoları analiz eder; Farneback optik akış, EBU R128 (-14 LUFS) ses ve safe-zone denetimiyle izleyici düşüş (drop-off) noktalarını tespit eder.
   * CLI: `python3 skills/video-virality-predictor/scripts/analyze_video.py /path/to/video.mp4`
