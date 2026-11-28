# 🗣️ Video Create Goal — Etkileşimli Keşif Soru Bankası

Bu soru bankası, `/video-create-goal` skilinin kullanıcıyı teknik detaylarla yormadan 2 dakikada doğru stratejiyi çıkarması için tasarlanmıştır.

---

## Tur 1 — Yapılandırılmış 4 Karar Sorusu (`ask_question`)

### 1. İçerik & İş Hedefi
- **Soru:** *"Bu sistemle ağırlıklı olarak nasıl videolar üreteceksin?"*
- **Seçenekler:**
  - `(Önerilen) Kişisel Marka / İçerik Üreticisi — bilgi, hikaye, takipçi ve DM/yorum büyütme`
  - `Mobil Uygulama / SaaS Tanıtımı — ürün demosu, problem-çözüm, indirme/kayıt`
  - `E-Ticaret / Fiziksel Ürün — UGC reklam, ürün faydası ve satış`
  - `Eğitim / Koçluk / Danışmanlık — otorite inşası ve lead toplama`

### 2. Video Üretim Motoru
- **Soru:** *"Ham sahneleri hangi yöntemle üretmek istiyorsun?"*
- **Seçenekler:**
  - `(Önerilen) Google Flow (Omni 1.2 Flash) — mevcut Gemini Pro üyeliğiyle $0 API maliyeti`
  - `Higgsfield MCP / CLI — Kling, Seedance veya Speak modelleriyle CLI/MCP üretimi`
  - `Kendi Kameram / Hazır Klipler — AI video üretmeden sadece otonom kurgu, altyazı ve virallik denetimi`

### 3. Karakter & Sahne Stratejisi
- **Soru:** *"Videolarda kamera karşısında kim ve nasıl yer alacak?"*
- **Seçenekler:**
  - `(Önerilen) Kendi Referans Fotoğrafım + Klon Sesim (@Me) — stüdyo/oda tutarlılığı korunur`
  - `Sanal AI Sunucu / Karakter — sıfırdan tutarlı yapay zeka karakteri`
  - `Yüzsüz (Faceless) — uygulama ekran kaydı, B-roll ve hareketli grafik`

### 4. Görsel Kurgu & Altyazı Tarzı
- **Soru:** *"Videolarının görsel tarzı ve altyazı görünümü nasıl olsun?"*
- **Seçenekler:**
  - `(Önerilen) Kutusuz Süzülen Altyazı + Anti-Clutter Minimalist HUD (kalın kontur + gölge, temiz kanca & temiz CTA)`
  - `Tam Temiz Creator Modu (sadece kutusuz altyazı, üst ve yan bilgi kartları kapalı)`
  - `Uygulama Ekranı Odaklı (ekran kaydı üstünde yuvarlak konuşmacı PIP veya dikey bölünmüş ekran)`
  - `Kurumsal Kapsül Modu (yarı saydam kutulu altyazı + üst marka rozeti + kapanış CTA kartı)`

---

## Tur 2 — Kısa Marka & Varlık Netleştirmesi (Tek Mesajda Düz Metin)

Kullanıcıdan yalnızca şu 4 kısa bilgiyi iste:
1. **Marka / Kanal adı ve anlatacağın temel konu (1 cümle):**
2. **Dil, hedef süre ve ana CTA:** *(Örn. Türkçe · 30 saniye / 4 parça · "Yoruma REELS yaz ve takibe al" — teknik mekanizma kelimesi yerine arzu kelimesi seç)*
3. **Tercih ettiğin marka vurgu rengi & arka plan müziği:** *(Örn. Zümrüt yeşili `#10B981`, hafif arka plan müziği açık / kapalı)*
4. **Elindeki hazır dosyalar:** *(Kendi oda/stüdyo fotoğrafın, beğendiğin referans viral video veya linki, uygulama ekran kaydı vb. — yoksa söylemen yeterli)*

---

## Nişe Göre Otomatik Varsayılan Haritası

| Niş (`--niche`) | Varsayılan Kanca | Önerilen Format | Varsayılan Renk Profili | Önerilen Çerçeveleme |
| :--- | :--- | :--- | :--- | :--- |
| `creator` (`influencer_creator`) | `contrarian` | `ugc_confession` | `warm_cinematic` | `standard` |
| `mobile_app` | `numerical_outcome` | `ugc_confession` | `neutral_punch` | `pip_facecam` *(ekran kaydı varsa)* |
| `saas_web` | `curiosity_gap` | `green_screen` | `neutral_punch` | `split_vertical` *(ekran kaydı varsa)* |
| `ecommerce_physical` | `pov_realism` | `asmr_unboxing` | `warm_cinematic` | `standard` |
| `education_course` | `contrarian` | `fake_podcast` | `warm_cinematic` | `standard` |
| `automotive` | `contrarian` | `ugc_confession` | `neutral_punch` | `standard` |
