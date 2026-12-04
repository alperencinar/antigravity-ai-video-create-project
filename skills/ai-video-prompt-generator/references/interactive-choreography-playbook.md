# İnteraktif Performans, 2-Vuruşlu Koreografi & Vokal Duygu Rehberi (`#55`)

Bu kılavuz, Google Flow (`Omni 1.2 Flash`) konuşan-kafa (talking-head) kliplerinin yalnızca belirli bir kelimede (ör. *"Şimdi bak:"*) değil **tüm 4 parça boyunca (0–28s)** izleyiciyle birebir göz teması ve doğal ses duygusu kurmasını sağlar.

---

## 1. Açıya Göre Güvenli Göz Teması Kilidi (`eye_lock`)
Geçmişte tek başına `"toward camera"`, `"nodding"` veya `"warm smile"` ifadeleri yüksek açılı masa kadrajını göz hizasına kaydırıp arka plan halüsinasyonuna yol açtı ([`guardrails.json`](../../video-create-orchestrator/references/guardrails.json)). Bu nedenle koreografi **referans açısına göre** kilitlenir:

| Sahne / Kamera Açısı | Güvenli `eye_lock` Kalıbı | Neden Güvenli? |
| :--- | :--- | :--- |
| **`high_angle` / `elevated` (Tepeden Masa Stüdyosu)** | `glancing up toward the high camera, natural blinks` | Kamerayı göz hizasına indirmeden göz bebeğini yukarı lense kilitler (`NEVER level camera to eye-level` uyumu) |
| **`eye_level` / `auto` (Standart Göz Hizası)** | `direct camera eye contact, natural eye blinks` | Portre kadrajını kaydırmadan yüz yüze odak sağlar |

---

## 2. Parça Rolüne Göre 2-Vuruşlu (`Beat 1 -> Beat 2`) Göğüs Hizası Jestleri
Google Flow klipi ~`7s` olduğundan 3+ hareket eli karıştırır; statik tek hareket ise robotik görünür. Her parça gövdeye sabitli (`seated chest-level gestures`) tam **2 ardışık mikro-vuruş** taşır (`<= 95` karakter):

| Parça / Retorik Tip | Diyalog Tetikleyicisi | 2-Vuruşlu `gesture_beats` Kalıbı |
| :--- | :--- | :--- |
| **Part 1 — Kanca & İtiraz** | Açılış karşıtlığı / bariyer kırma | `seated chest-level gestures: quick open-hand contrast rejecting old habit, then confident emphasis` |
| **Part 2 / `:` Es'li Demo** | `"Şimdi bak:"`, `"Bak şuna:"`, adım/kart sayımı | `seated chest-level gestures: raised index-finger micro-pause on cue, then two-hand layered shaping` |
| **Part 3 / İkili Kıyas (`?`)** | `"Sence A mı, yoksa B mi?"`, `"X mı, Y mi?"` | `seated chest-level gestures: crisp one-hand question beat, then balanced two-palm contrast` |
| **Part 4 — Final CTA & Döngü** | `"aşağıya ... yazman yeterli"` / `"yoruma ... yaz"` | `seated chest-level gestures: open-hand step-by-step shaping, calm neutral ending posture` |

---

## 3. `@Me` Ses Klonunu Bozmayan Vokal Duygu Akışı (`vocal_emotion`)
`prompt-architecture-guide.md` #5 uyarınca **dışarıdan genel ses kimliği (`energetic Turkish male voice` vb.) YAZILMAZ** — bu ifade `@Me` ses klonunu ezer. Bunun yerine yalnızca `@Me`'nin doğal sesinde **konuşma enerjisi, nefes es'i ve entonasyon eğrisi** tanımlanır:

- **Part 1:** `vocal inflection: crisp energetic contrast turning into focused conviction`
- **Part 2 (`:` Es'li):** `vocal inflection: brief conversational pause on cue, then genuine enthusiastic delivery`
- **Part 3 (Soru / Kıyas):** `vocal inflection: curious engaging question tone contrasting the options`
- **Part 4 (CTA + Döngü — `#61`):** `vocal inflection: conversational cadence shifts stressing key emphasis smoothly` *(not: `emphasizing CTA` / `warm open-palm invite` / `inviting comments` kullanma — Flow `@Me` filtresi reddeder)*

---

## 4. Kompaktlık Bütçesi (`<= 1030` Karakter), Yüksek Açı Kilidi & Politika Güvenliği (`#58–#61`)
- **İlk Token `high_angle` Kilidi (`#58`):** Tepeden çekim referanslarında `generate_prompt.py` promptu `STATIC HIGH-ANGLE ELEVATED CAMERA SHOT looking down from above...` + `NEVER crop top headroom` ile başlatır ve `Speaker:` / `Choreography:` / `Turkish dialogue:` satırlarıyla ayırır (`FIRST attached photo`).
- **Politika Filtresi Güvenli İfadeler (`#59` & `#61`):** İngilizce vokal/aksiyon satırında `"decisive urgency"`, `"emphasizing CTA"`, `"inviting comments"`, `"warm open-palm invite"` kullanılmaz. Türkçe akışta `"kurtulurdu"` -> `"baştan düzeltirdin"`; Flow Part 4 politika uyarısı verirse `"on kişilik seçici dönemimize katılıp ... yoruma Üretim yaz!"` yerine `"kendi sistemini kurup ... aşağıya Üretim yazman yeterli! Zaten..."` kalıbına geçilir.
- **Karakter Bütçesi:** `guardrails.json` tavanı `1050` karakterdir; `<= 1030` altında kalmak Flow modellerinde raf/mikrofon/klavye çoğalmasını ve kelime kesilmesini önler.
