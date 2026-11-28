---
name: video-script-architect
version: 1.2.0
description: |
  Architect and write high-converting, viral short-form video scripts (TikTok, Instagram Reels, YouTube Shorts) for creators, SaaS, marketing education, and hook breakdowns.
  Specializes in the 8-Step Cascading Value-Loop Architecture, The 10 Attention Psychology Principles (@thebranding.ai), the 7 Battle-Tested Hook & Copy Quality Laws (Zero-Jargon First-2s, Preemptive Truth, Natural Speech, Desire-Anchored CTA, 18-20w Word/Syllable Parity, Audio-Visual HUD Mirroring, Semantic Loop-Bridge Grammar), 38 Hook Archetypes, 150 WPM pacing calibration, edit-ready visual cues, on-screen card overlays, and studio audio SFX directions.
  Use when: "write video script", "create viral script", "senaryo yaz", "kısa video senaryosu", "reels senaryosu", "tiktok senaryosu", "teleprompter metni", "video metni hazırla", "cascading loop script", "hook breakdown script", "senaryo hazırla", "attention psychology script", "hook kalite denetimi".
argument-hint: "[--topic <topic>] [--niche <niche>] [--hook-type <type>] [--duration 30|45] [--identity-target <persona>] [--proof-anchor <proof>] [--loop-mode dm|profile_binge|series_chain] [--series-episode <ep>] [--audit-script <path_or_text>] [--output <path>]"
allowed-tools: Bash, view_file, write_to_file
---

# Video Script Architect (Dikey Video Senaryo & Teleprompter Mimarı v1.2)

Yapay zeka video prompt karmaşasından (kamera rigleri, lens filtreleri vb.) tamamen arındırılmış; doğrudan **içerik üreticisinin (creator) kameraya okuyacağı veya seslendirmenin icra edeceği**, kurgu motorlarıyla (`video-edit` ve `talking-head-recut`) %100 uyumlu **profesyonel viral kısa video senaryoları** hazırlayan uzman mimarlık skilidir. 

**v1.2.0 Güncellemesi:** Canlı prodüksiyon iterasyonlarından çıkarılan **7 Altın Kanca, Metin ve CTA Yasası** ([references/hook-and-copy-lessons-learned.md](references/hook-and-copy-lessons-learned.md)), **`barrier_removal`** kanca arketipi ve otomatik **`--audit-script`** senaryo/kanca kalite denetleyicisi eklendi.

---

## 🚀 Hızlı Başlangıç

### 1. Komut Satırından Otomatik Senaryo Derleme

```bash
# Tam Bilişsel Kademeli Viral Senaryo (45s - 150 WPM - 100/100 Skor)
python3 skills/video-script-architect/scripts/generate_script.py \
  --topic "Viral video kurgusu ve dikkat psikolojisi" \
  --niche creator_marketing \
  --hook-type time_compression \
  --identity-target "tek başına çalışan SaaS kurucusu" \
  --proof-anchor "325K Takipçi Analitiği" \
  --novelty-interrupt "Daha çok video çekmek algoritmayı bozar" \
  --loop-mode profile_binge \
  --series-episode "Bölüm 1/3" \
  --duration 45 \
  --output "senaryo_viral_kanca.md"
```

### 2. Desteklenen Kanca Modelleri (`--hook-type`):
* `barrier_removal`: *Sıfır Jargon Maliyet & Sürtünme Bariyeri Kaldırıcı ("Tek kuruş ekstra para harcamadan, kamera açmadan...")*
* `time_compression`: *Zaman Sıkıştırmalı Otorite ("10 yılımı aldı ama 60 saniyede öğreteceğim")*
* `identity_first`: *Hedef Persona / Kimlik Çıpası ("Eğer tek başına çalışan bir yazılımcıysan...")*
* `excuse_busting`: *Önleyici Savunma Kırıcı ("Bana bunun pahalı olduğunu sakın söylemeyin")*
* `controversial`: *Ezber Bozan Mit Yıkımı ("Herkesin doğru bildiği bu kural kaslarınızı öldürüyor")*
* `paradox_question`: *Ultra-Spesifik Bilişsel Çelişki ("Hem X yapıp hem Y'den 10 günde kurtulmak...")*
* `generational_gap`: *Kültürel / Ebeveynsel Bilgi Boşluğu ("Babanın para hakkında öğretmesi gereken şey")*

### 2B. Üretim Öncesi Otomatik Senaryo & Kanca Denetimi (`--audit-script`)

```bash
python3 skills/video-script-architect/scripts/generate_script.py --audit-script projects/<marka>/script.txt --json
```

---

## 🛡️ Üretim Öncesi 7 Altın Kanca & Metin Kalite Kapısı

Her senaryo, seslendirme veya AI klip kredisi harcanmadan önce şu 7 kapıdan geçirilir *(detay ve örnekler: [references/hook-and-copy-lessons-learned.md](references/hook-and-copy-lessons-learned.md))*:

1. **İlk 2 Saniyede Sıfır Jargon:** İlk ~8 kelimede `/komut`, repo adı, `API`, `CLI`, `SDK`, `JSON` gibi teknik terimlere izin verilmez; evrensel fayda + bariyer kaldırma ile açılır *(teknik mekanizma Part 2–4'e bırakılır)*.
2. **Önleyici Dürüstlük:** Part 2–4'te temel bir ücretli abonelik (örn. Gemini Pro) geçiyorsa Part 1'de *"sıfır TL"* yerine **`"ekstra para harcamadan"`** kullanılarak yorum itirazları baştan kesilir.
3. **Doğal Konuşma & Sürtünmesiz Kurulum:** Çeviri kokan teknik jargonu (`"kodları açtım"`, `"kurulum komutunu çalıştır"`) doğal konuşmayla (`"kodları bugün bedava yayınladım"`, `"repo linkini verip nasıl kurarız yazınca sistem kendi kuruyor"`) değiştir.
4. **Arzu Odaklı CTA Kelimesi:** Yorum kelimesi daima izleyicinin **arzusunu** anlatan tek, kısa, klavye-dostu kelime olur (**`REELS`**, `SİSTEM`, `FORMÜL`) — asla araç/mekanizma kelimesi (`REPO`, `FLOW`, `CLI`) değil.
5. **Kelime & Hece Takas Denkliği:** 8.04s AI klipleri için parça başı **18–20 kelime** (sert üst sınır: `21`) korunur; geç revizyonlarda hece farkı da kontrol edilir.
6. **Ses-Görsel HUD Aynalaması:** Konuşma kancasından çıkarılan jargon, ekrandaki metrik/rozet metninden de anında çıkarılır (`$0 API` → `$0 Ekstra`).
7. **Semantik Sonsuz Döngü Dilbilgisi:** Fayda açılışına **`"Böylece--"`**, iddia/uyarı açılışına **`"Çünkü--"`** bağlanır ve `Son Cümle + Part 1 Başlangıcı` tek cümle gibi yüksek sesle test edilir.

### 3. Çıkış Döngü Modları (`--loop-mode`):
* `dm`: *ManyChat anahtar kelime tetikleyicisi ("Yorumlara FORMÜL yaz")*
* `profile_binge`: *Sayfa içi arka arkaya izletme flywheel'i ("Profildeki 2. videoya geç")*
* `series_chain`: *Episodik dizi köprüsü ("Bu serinin bir sonraki bölümünde...")*

---

## 🏗️ 8 Adımlı Kademeli Değer-Döngü Mimarisi (The Cascading Value-Loop)

Kısa videolarda izleyicinin en çok terk ettiği iki nokta vardır: **İlk bilgi paketinden hemen sonra (8. saniye)** ve **ikinci bilgi paketinden hemen sonra (18. saniye)**. `video-script-architect`, her düşüş noktasının önüne çıkışı engelleyen bir açık döngü yerleştirir:

```mermaid
flowchart TD
    H["Adım 1: The Hook (0-1.5s)<br/>Ventral Dikkati Kitle"] --> P["Adım 2: The Promise (1.5-3.5s)<br/>Net Değer Vaadi"]
    P --> V1["Adım 3: Value 1 (3.5-8.5s)<br/>İlk Pratik Hap Bilgi"]
    V1 --> L1["Adım 4: Pre-Drop Loop 1 (8.5-10.5s)<br/>'Ama bir şey daha var...' (1. Çıkış Bariyeri)"]
    L1 --> V2["Adım 5: Value 2 (10.5-18.0s)<br/>İkinci Değer Katmanı"]
    V2 --> L2["Adım 6: Pre-Drop Loop 2 (18.0-20.5s)<br/>'Çoğu kişinin çuvalladığı yer...' (2. Çıkış Bariyeri)"]
    L2 --> VF["Adım 7: Final Value (20.5-27.0s)<br/>Büyük Payoff & Kural"]
    VF --> CTA["Adım 8: CTA / Infinite Loop (27.0-30.0s)<br/>ManyChat DM Tetikleyici / Frame-0 Dikişi"]
```

---

## 📋 Senaryo Çıktı Standardı (İki Katmanlı Format)

`video-script-architect` her senaryoyu 2 ayrı formatta üretir:

### Katman 1: Teleprompter / Saf Okuma Metni
Konuşmacının veya seslendirme sanatçısının takılmadan, doğal Türkçe akışında ve tam 150 WPM hızında okuyacağı saf metin.

### Katman 2: Kurgu & Prodüksiyon Zaman Çizelgesi (Edit-Ready Blueprint)
Videonun montajını yapacak ajana (`video-edit` veya `talking-head-recut`) tam emir veren cerrahi zaman çizelgesi:

| Zaman Aralığı | Aşama / Nöro-Faz | Konuşma Repliği | Kadraj & Görsel Direktif | Ses (SFX) |
| :--- | :--- | :--- | :--- | :--- |
| **00:00 - 00:01.5** | `The Hook` | Bunu öğrenmem tam 10 yılımı aldı ama sana 60 saniyede öğreteceğim! | `[Kadraj: 1.18x Punch-In \| Rozet: ⚡ OTORİTE KANCASI]` | `whoosh_pop` |
| **00:01.5 - 00:03.5** | `The Promise` | Eğer içerik üreticiliğinde zirveye çıkmak istiyorsan, bu sistemi kopyala! | `[Kadraj: 1.00x Geniş \| Kart: 3 AŞAMALI FORMÜL]` | `clean_snap` |
| **00:03.5 - 00:08.5** | `Value 1` | İlk kural: Başparmağı 800 milisaniyede durdurmak. Monotonluğu kır. | `[Kadraj: 1.12x Hafif \| Metrik: 800ms KRİTİK EŞİK]` | `sub_click` |
| **00:08.5 - 00:10.5** | `Pre-Drop Loop 1`| İlk adımı uyguladın harika... Ama bir şey daha var! | `[Kadraj: 1.15x Punch-In \| Rozet: BEKLE! BİR ŞEY DAHA VAR]`| `tactile_pop` |
| **00:10.5 - 00:18.0** | `Value 2` | Tam kullanıcı çıkacakken araya yeni bir merak döngüsü koymalısın. | `[Kadraj: 1.00x Geniş \| Şema: DEĞER 1 -> DÖNGÜ 1 -> DEĞER 2]` | `sub_bass` |
| **00:18.0 - 00:20.5** | `Pre-Drop Loop 2`| Ama çoğu insanın çuvalladığı en büyük tuzak tam burada başlıyor! | `[Kadraj: 1.18x Smash Zoom \| Kırmızı Kart: %90 BU TUZAĞA DÜŞÜYOR]`| `glitch_zap` |
| **00:20.5 - 00:27.0** | `Final Value` | Videonun sonunda enerjiyi düşürme. Cümlenin sonunu havada bırak! | `[Kadraj: 1.15x \| Yeşil Rozet: KUSURSUZ DÖNGÜ]` | `success_chime`|
| **00:27.0 - 00:30.0** | `CTA & Loop` | Yorumlara 'FORMÜL' yaz, şablonu DM'den atayım. Peki neden mi? Çünkü...-- | `[Kadraj: 1.18x \| Buton: YORUMA 'FORMÜL' YAZ]` | `cash_chime` |

---

## 🔄 Doğrulama Kapısı (`video-virality-predictor` Uyumu)

Bu skill tarafından hazırlanan senaryolar, [`video-virality-predictor`](../video-virality-predictor/SKILL.md) motorunun 37 maddelik kontrolünden otomatik olarak **100/100 Semantik Tutundurma Puanı** ve **`has_cascading_loops: True` (+%10 APV Bonusu)** alacak şekilde kurgulanmıştır.
