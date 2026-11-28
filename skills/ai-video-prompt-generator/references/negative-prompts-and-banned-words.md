# Negative Prompts & Banned Words (Prompt Rot Shield)

Yapay zeka modellerinde video kalitesini düşüren en büyük etken "Prompt Kirliliği" (Prompt Rot) ve modelin iç yapısını bozan klişe anahtar kelimelerdir.

---

## 🚫 1. Asla Kullanılmayacak Yasaklı Kelimeler (Banned Buzzwords)

Aşağıdaki kelimeler 2022'den kalma eski alışkanlıklardır; modern Veo 3.1, WAN 2.1 ve Kling modellerinde plastiğimsi dokuya, over-smoothing bozulmasına ve aşırı doymuş yapay renklere yol açar:

* ❌ `photorealistic`, `ultra realistic`, `hyperrealistic` (Modeli yapay ten dokusuna zorlar).
* ❌ `4k`, `8k`, `HD` (Çözünürlük kelimelerle değil, render parametresiyle belirlenir).
* ❌ `trending on artstation`, `unreal engine 5`, `octane render` (Gerçek video yerine video oyunu grafiği üretir).
* ❌ `beautiful`, `amazing`, `cool`, `stunning`, `masterpiece` (Sıfatlar matematiksel bir kamera veya ışık bilgisi taşımaz).

---

## 🛡️ 2. Motor Bazlı Negatif Prompt Sözlüğü

### Google Flow / Veo 3.1
```text
cartoon, low resolution, blurry screen, melted text, fake gibberish typography, warped buttons, deformed fingers, extra thumbs, ceiling glare, whitewash reflections, digital noise, jerky camera, jitter, plastic skin
```

### Higgsfield AI (Cinema & Shorts Studio)
```text
face distortion, eye wandering, prompt crowding, logo melting, morphing geometry, text hallucinations, deformed hands, duplicate limbs, frame flicker, low quality compression artifacts
```

### Kling 3.0 / Seedance 2.0
```text
static frame, flickering pixels, unnatural anatomy, missing fingers, floating limbs, blurred brand name, washed out colors, chaotic camera motion, stutter
```

---

## 🎣 3. İlk 2 Saniye Konuşma Kancasında Yasaklı Jargon & Zayıf CTA Kalıpları

Yalnızca görsel prompt rot değil, **ilk 2 saniyedeki konuşma kancası kirliliği** de videonun izlenme oranını öldürür:

* ❌ **İlk ~8 kelimede slash komutu / teknik kısaltma:** `/video-create-orchestrator`, `API`, `CLI`, `SDK`, `JSON`, `MCP`, `repo`, `GitHub` → Geniş kitleyi ilk 1 saniyede kaydırtır ve Frame 0'da AI ses telaffuz hatası riskini büyütür. *(Çözüm: İlk 2s'de evrensel fayda + maliyet/zahmet kaldırma; teknik terimleri Part 2–4'e taşı.)*
* ❌ **Çeviri kokan yazılımcı kalıpları:** `"tüm kodları bedava açtım"`, `"repoyu indirip kurulum komutunu çalıştırıyorsun"` → Doğal Türkçe konuşma ve sıfır sürtünmeli UX dili kullan (`"tüm kodları bugün bedava yayınladım"`, `"repo linkini verip bunu nasıl kurarız yazınca sistem kendi kuruyor"`).
* ❌ **Mekanizma odaklı CTA anahtar kelimeleri:** `REPO`, `FLOW`, `CLI`, `JSON` → Mobil otomatik düzeltmeye takılır ve sadece geliştiriciye hitap eder. Daima kısa **Arzu Kelimesi** kullan (**`REELS`**, `SİSTEM`, `FORMÜL`).
* ❌ **Part 1 ile Part 3 çelişkisi:** Part 3'te ücretli temel abonelik (`Gemini Pro`) geçerken Part 1'de *"sıfır TL"* demek yerine **`"ekstra para harcamadan"`** de ve HUD rozetini de **`$0 Ekstra`** olarak aynala.
