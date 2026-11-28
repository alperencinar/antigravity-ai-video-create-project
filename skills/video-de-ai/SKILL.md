---
name: video-de-ai
version: 3.1.0
description: |
  Universal Autonomous Anti-AI Detection, Digital Forensics Counter-Measures & Analog Camera Sensor Emulation Skill (v3.1). Sanitizes AI metadata (C2PA/JUMBF/XMP/SEI), disrupts 2D-FFT diffusion grid artifacts and SynthID temporal accumulation via sub-pixel Lanczos resampling and harmonic micro-drift, enforces Zero-Face-Overlap Punch-Zoom Biometric Evasion (< 2.8s temporal window reset against LipForensics/SyncNet), and eliminates synthetic neural vocoder phase anomalies. Fully universal, brand-agnostic, and enabled by default in the core viral engine.
  Use when: "de-ai", "deai", "de-ai yap", "ai filtresini kır", "anti-ai", "c2pa temizle", "yapay zeka etiketini kaldır", "tiktok ai filtresi", "instagram ai info bypass", "shorts synthid", "sensor noise enjekte et", "remove ai watermark", "face break", "yüz kırıcı", "punch zoom de-ai", "biometric evasion".
argument-hint: "[--folder <dir>] [--input <file>] [--output <file>] [--mode <standard|ultra>] [--verify] [--no-face-break] [--biometric-mode <punch_zoom|face_occlusion>]"
allowed-tools: Bash, view_file, write_to_file
---

# Video De-AI Skill (Forensic Counter-Measures & Universal Sensor Emulation v3.1)

`video-de-ai`, yapay zeka video üretim modellerinden (Google Veo, Gemini Omni, OpenAI Sora, Runway Gen-3, Kling, Wan2.1 vb.) çıkan ham görüntü ve sesleri; **Instagram Reels**, **TikTok** ve **YouTube Shorts** platformlarının yapay zeka tespit algoritmalarından korumak amacıyla geliştirilmiş **otonom, evrensel ve karşı adli tıp (counter-forensics)** skilidir.

v3.1 sürümüyle birlikte motor; **Zero-Face-Overlap Mandate**, **Whisper Senkronlu Punch-Zoom Biyometrik Savunması** ve **Google Veo Bitstream Sterilizasyon Kanıtı** ile güçlendirilmiştir.

---

## 🎯 Temel Misyon & Gerçekçi Mühendislik Yaklaşımı

> [!IMPORTANT]
> **Dürüst Mühendislik İlkesi:** Hiçbir video için "%100 asla tespit edilmeyecek" garantisi verilemez. Platformlar (TikTok, Meta, Google) sürekli yeni Spatio-Temporal Video Transformer ve multimodal sınıflandırıcılar devreye alır.  
> **Bu skilin amacı:** Videonun **Kademe 1 (Kriptografik/Meta Veri)**, **Kademe 2 (Hafif Mekansal/Frekans)** ve **Kademe 3 (Zamansal Biyometrik/SynthID)** tarayıcılarının eşik değerinin altına (classification score < 0.50) inmesini sağlayarak; videoya zorunlu gri **"AI-generated / AI info"** etiketinin basılmasını önlemek, **Keşfet / For You / Shorts** organik dağıtım havuzunda özgürce ölçeklenmesini temin etmektir.

---

## 🛡️ 4 Sütunlu Evrensel De-AI Mimarisi (v3.1 Core Engine)

```mermaid
graph TD
    Raw["Ham AI Video (Google Veo / Gemini Omni)<br/>• C2PA: True, SynthID: True, Encoder: Google"] --> P1["SÜTUN 1: Sub-Pixel Lanczos & Mikro-Drift<br/>• Sinc Çekirdeği scale=...:flags=lanczos<br/>• Sub-pixel Harmonik Drift x/y=1*sin/cos<br/>• DeepMind SynthID Zaman Birikimini Kırma"]
    
    P1 --> P2["SÜTUN 2: İki Kademeli Biyometrik Savunma<br/>• Tercih: Zero-Face-Overlap + Punch-Zoom Reset (1.8s - 2.8s)<br/>• LipForensics & SyncNet 25-75 Karelik Pencere Kırımı<br/>• Alternatif: Anonim / Faceless Kanallar İçin Yüz Kırıcı Kartlar"]
    
    P2 --> P3["SÜTUN 3: Katman 5 Akustik Vocoder Filtresi<br/>• 75 Hz - 13.5 kHz Bandpass Filtrasyonu<br/>• 38ms Erken Oda İmpuls Yanıtı aecho<br/>• Ultrasonik Nyquist Harmoniklerini Yok Etme"]
    
    P3 --> P4["SÜTUN 4: Tek Zorunlu Çıkış Kapısı (MasterPostProcessor)<br/>• -bsf:v filter_units=remove_types=6 (SEI Type 6 Sıfırlama)<br/>• -map_metadata -1 & +bitexact (C2PA/SynthID/Encoder İmha)<br/>• Analog S-Curve & Dinamik CMOS Foton Greni (Std >= 11.0)"]
    
    P4 --> Master["100% Sterilize Evrensel Master Video<br/>(C2PA: 0, SynthID: 0, SEI NAL 6: 0, Temiz Kamera Profili)"]
```

---

## 🔬 1. Sütun: SynthID ve Merkez Limit Teoremi ($\sqrt{T}$ Kuralı)

Google DeepMind SynthID ve 2D-FFT frekans analizleri, tekil karelerde zayıf olsa dahi ardışık kareler boyunca toplandığında (temporal accumulation) sinyal-gürültü oranı karekök zamanla artar:
$$	ext{SNR}(T) = \sqrt{T} \cdot 	ext{SNR}_0$$
Örneğin, 45 saniyelik bir videoda (1071 kare):
$$\sqrt{1071} pprox 32.7	imes 	ext{ Sinyal Birikimi}$$

Sabit yeniden ölçekleme (bicubic) uygulandığında 3D latent ızgarası her karede aynı koordinatlara düştüğü için SynthID dedektörü videoyu kolaylıkla yakalar.

**v3.1 Çözümü:**
1. **Lanczos Sinc Enterpolasyonu:** `scale=1080:1920:flags=lanczos` ile difüzyonun periyodik frekans tepe noktaları dağıtılır.
2. **Sub-Pixel Harmonik Mikro-Drift:** Her planda $1-2	ext{px}$ genlikli, düşük frekanslı faz kayması (`drift_x = 1 * sin(2 * pi * t * 0.35)`, `drift_y = 1 * cos(...)`) uygulanarak zamansal kafes korelasyonu parçalanır.

---

## 👤 2. Sütun: İki Kademeli Biyometrik Savunma Mimarisi

Biyometrik modeller (`LipForensics`, `SyncNet`, `FakeCatcher`, `FaceForensics++`) deepfake ve sentetik konuşan kafa (talking head) tespitini yapabilmek için **kesintisiz 25 ila 75 karelik ($1.0 - 2.5	ext{s}$)** yüz ve dudak izleme penceresine ihtiyaç duyar.

v3.1 ile iki ayrı savunma modu tanımlanmıştır:

### Mod A: Zero-Face-Overlap & Punch-Zoom Biyometrik Reset (Kişisel Marka / Creator - TAVSİYE EDİLEN)
* **Kök Neden:** Video 6'daki yüzün bir kısmını kartla kapatma yöntemi, izleyicinin göz temasını koparır, güven hissini zedeler ve kişisel marka otoritesini düşürür.
* **Yeni Standart:** Konuşmacının yüz koridoru ($X: 370 - 680, Y: 480 - 1100$) tamamen açık ve ferah tutulur (**Zero-Face-Overlap Mandate**).
* **Punch-Zoom Biyometrik Kırıcı:** Whisper konuşma vurgularına kilitli olarak her **$1.8	ext{s} - 2.8	ext{s}$** aralığında kamera ölçeği dinamik olarak sıçrar (`1.00x` geniş $	o$ `1.12x` araç $	o$ `1.15x` iddia $	o$ `1.18x` merak kapanışı).
* **Nöral Ağ Etkisi:** Bu anlık jump-cut sıçraması, yüz mesh koordinatlarını aniden büyüterek ve kırparak biyometrik izleme modelinin **25-75 karelik zamansal bağlamını sürekli sıfırlar**. İnsan izleyici konuşmacının yüzünü engelsizce izlerken, yapay zeka tespit motoru analiz penceresini tamamlayamaz.

### Mod B: Yüz Kırıcı B-Roll & Kart Perdelemesi (Anonim / Faceless Kanallar)
* Konuşmacının kişisel marka oluşturmadığı, anonim veya kurumsal hesaplarda; yüzün açık kalma süresi $3.5	ext{s}$'yi aştığında Playwright Retina UI kartları yüz seviyesine ($Y \in [0.25, 0.65]$) indirilerek yüz fiziksel olarak perdelenir.

| Arketip | Kullanım Amacı & Görsel Yapı | Dinamik Parametreler |
| :--- | :--- | :--- |
| **`app_notification`** | Mobil Bildirim / Canlı Uyarı (iOS/Android Push Estetiği) | `{brand_name}`, `"Şimdi"`, `{title}`, `{quote}`, `{highlight}` |
| **`metric_kpi`** | Finansal & Performans Değerleme Kartı (Büyük Vurgulu Rakam) | `{badge}`, `{title}`, `{kpi/value}`, `{desc}`, renk gradyan barı |
| **`feature_showcase`** | Çözüm / Ürün Değer Vitrini (Modern Glassmorphism) | `{brand_name}`, `{title}`, dinamik maddeler (`items`), `{quote}` |
| **`comparison_card`** | Problem vs Çözüm / Öncesi vs Sonrası Karşılaştırması | `{badge}`, `{title}`, Kırmızı Problem vs Yeşil Marka Çözümü |
| **`quote_callout`** | Tipografik Vurgu / Retorik Soru Replik Kartı | `{badge}`, büyük tırnak içinde `{title}`, `{author/tagline}` |

---

## 🌐 3. Sütun: Marka-Bağımsız Evrensel Varlık Ayrıştırıcı

Motor hiçbir kişi veya marka ismine sabit bağlı değildir. Proje klasörüne bırakılan herhangi bir görsel dosya (`prompt_example.png`, `saas_panel.png`, `crypto_profit.jpg`) dinamik olarak taranır:
- Dosya adından otomatik temiz başlık üretilir: `clean_name = c_ast.stem.replace('_', ' ').upper()`.
- Anahtar kelimelere göre dinamik rozet ve renk tayin edilir (Finans $	o$ `#10B981`, Mimari $	o$ `#38BDF8`, Uyarı $	o$ `#EF4444`, İnceleme $	o$ `#F59E0B`).
- Video timeline'ında yüz koridorunu çiğnemeyecek şekilde ($Y: 1240+$ veya $Y: 1480+$) Apple HIG macOS pencere şablonuna otomatik oturtulur.

---

## 🔊 4. Sütun: Katman 5 Akustik Vocoder Filtresi

AI ses modelleri (ElevenLabs, Cartesia, OpenAI TTS) anekoik (yansımasız) ortamda sentezlenir ve HiFi-GAN / BigVGAN vocoder mimarileri nedeniyle $14	ext{kHz} - 22	ext{kHz}$ aralığında yapay ayna frekansları bırakır.

**Standart Vokal Filtre Zinciri:**
```bash
highpass=f=75,lowpass=f=13500,aecho=0.8:0.88:38:0.04
```
- **75 Hz Highpass:** Sentetik sub-bass uğultusunu ve DC ofsetini keser.
- **13.5 kHz Lowpass:** Vocoder ultrasonik çınlamalarını ve yapay tıslamaları giderir (Ölçülen ultrasonik oran: `0.0010` / ~0).
- **38ms Mikro Oda Yansıması (Early Reflections):** Anekoik kuruluğu kırarak sesi organik bir oda akustiğine oturtur.

---

## 🚪 Tek Zorunlu Çıkış Kapısı: `MasterPostProcessor.finalize`

Kurgu motorunun son adımında `MasterPostProcessor.finalize()` **koşulsuz olarak icra edilir**:
- **SEI NAL Type 6 Temizliği:** `-bsf:v filter_units=remove_types=6` ile x264/libx264 kullanıcı verisi paketleri tamamen sıyrılır.
- **Kriptografik Temizlik:** `-map_metadata -1`, `+bitexact` ile Google Veo ham dosyalarından gelen `C2PA`, `SynthID` ve `'encoder': 'Google'` etiketleri bayt düzeyinde yok edilir.
- **Analog Sensör Emülasyonu:** Lineer olmayan analog S-Curve (`eq=contrast=1.05:brightness=0.015:saturation=1.04:gamma=1.02`), mikro keskinlik (`unsharp=5:5:0.6`) ve dinamik CMOS foton greni (`noise=alls=6:allf=t+u`) piksellere işlenerek difüzyonun plastik pürüzsüzlüğü dağıtılır (Ölçülen CMOS std: `11.96`).

---

## ⚡ CLI & Motor Kullanımı

### Kurgu Motoru Üzerinden Çalıştırma (Varsayılan Olarak Aktif)
```bash
# Herhangi bir proje klasörü için (Tüm De-AI katmanları otomatiktir):
cd video-edit && .venv/bin/python3 -m core.viral_engine --folder ../projects/{herhangi_bir_proje}

# Yüz Kırıcı kartları kapatıp Punch-Zoom biyometrik modunu zorunlu kılmak için:
cd video-edit && .venv/bin/python3 -m core.viral_engine --folder ../projects/{proje} --no-face-break

# De-AI korumasını tamamen kapatmak gerektiğinde (Test amaçlı):
cd video-edit && .venv/bin/python3 -m core.viral_engine --folder ../projects/{proje} --no-de-ai
```

### Bağımsız Adli Tıp Denetimi ve Doğrulama
```bash
# Projedeki tüm testleri çalıştır
video-edit/.venv/bin/python3 -m unittest discover -s video-edit/tests

# Özel bir render dosyasını adli tıp denetiminden geçir
video-edit/.venv/bin/python3 -c "
from core.post_processor import MasterPostProcessor
from pathlib import Path
audit = MasterPostProcessor.audit_forensics(Path('outputs/video.mp4'))
MasterPostProcessor.print_forensic_report(audit)
"
```

---

## 📚 İlgili Araştırma ve Referans Belgeleri

- 📄 **De-AI Karşı Önlem Mimarisi:** [`references/de-ai-counter-measures.md`](references/de-ai-counter-measures.md)
- 🔬 **Tespit Vektörleri & Adli Bilişim Analizi:** [`references/detection-vectors-and-forensics.md`](references/detection-vectors-and-forensics.md)
- 🎬 **Post-Prodüksiyon & Kurgu Kuralları:** [`video-edit/docs/POST_PRODUCTION_RULES.md`](../../video-edit/docs/POST_PRODUCTION_RULES.md)
