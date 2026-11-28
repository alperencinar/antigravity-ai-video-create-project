# Visual Cues & Audio SFX Mapping Guide for Video Scripts

Bu doküman, `video-script-architect` tarafından yazılan senaryolardaki her bir görsel ve işitsel direktifin kurgu motoruna (`video-edit` / `talking-head-recut`) nasıl komut verdiğini tanımlar.

---

## 1. Kamera Kadraj & Zoom Seviyeleri (Punch-Zoom Hierarchy)

| Direktif | Yakınlaşma Oranı | Senaryodaki Tetikleyici An | Bilişsel Etki |
| :--- | :---: | :--- | :--- |
| `[Kadraj: 1.00x Geniş]` | 1.00x | Vaat teslimi, normal anlatım, B-Roll geçişleri | Gözü dinlendirir, rahatlatır. |
| `[Kadraj: 1.12x Hafif]` | 1.12x | Bilgi aktarımı, araç veya ekran anlatımı | Odağı kademeli daraltır. |
| `[Kadraj: 1.15x Punch-In]` | 1.15x | *"Ama bir şey daha var..."*, kriz uyarısı | Çıkış bariyeri kurar. |
| `[Kadraj: 1.18x Smash Zoom]` | 1.18x | İlk Frame-0 Kancası, *"Çoğu kişinin çuvalladığı yer"* | Ventral dikkat refleksini kilitler. |

---

## 2. Ekrana Gelecek Kart Direktifleri (Overlay Cards)

Senaryo metninde `[Kart: ...]` veya `[Rozet: ...]` şeklinde belirtilen direktifler kurgu esnasında `video_config.json` içine doğrudan eşlenir:

1. **`[Rozet: KANCA TÜRÜ]`:** Konuşmacının hemen üstünde veya sol üst köşede beliren neon/kontrastlı mini etiket (`⚡ OTORİTE KANCASI`, `⚠️ SAVUNMA KIRICI`, `🔥 VİRAL FORMÜL`).
2. **`[Kart: comparison_card]`:** Ekranın sağında veya altında "A vs. B" veya "Eski Usul vs. Yeni Formül" kartı.
3. **`[Kart: metric_kpi]`:** Sayısal kanıtların ekranda belirmesi (`%3`, `10 YIL -> 60 SN`, `1.200 KULLANICI`).
4. **`[Kart: quote_callout]`:** İzleyiciye verilen tek cümlelik aforizma veya kural.

---

## 3. Ses ve SFX Tetikleyicileri (Studio Foley)

* `SFX: -50ms whoosh`: Kadraj açılışında veya hızlı kart girişlerinde -50ms pre-roll ile patlar.
* `SFX: pop / tactile_pop`: Rozet veya bilgi baloncuğu ekrana fırladığında çalar.
* `SFX: cash_chime`: Değer, para, tasarruf veya kazanç kelimelerinde tetiklenir.
* `SFX: glitch_zap`: *"Hata"*, *"Tuzak"*, *"Çuvalladıkları yer"* anında CRT glitch ile senkron çalar.
* `SFX: clean_snap`: Kamera açısı veya konu değiştiğinde temiz bir ritim vuruşu sağlar.
