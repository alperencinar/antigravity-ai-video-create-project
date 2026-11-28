# 🚀 5 Adımda "FLOW" Hızlı Başlangıç Rehberi

Instagram'dan **"FLOW"** yazarak geldiysen hoş geldin! Aşağıdaki 5 adımı sırasıyla uygulayarak **kamera açmadan, tek kuruş Veo API ücreti ödemeden** yalnızca mevcut **Gemini Pro (Google AI Pro)** üyeliğin + **Google Antigravity** + **Google Flow** ile kendi viral Reels videolarını otonom üretebilirsin.

---

## Adım 1 — Cihazında Kurulu Olması Gereken Teknolojiler (1 dk)
- **Google Antigravity** (yerleşik tarayıcı ajanı ve skill desteği)
- **Python `3.10+`** ve **Git**
- **FFmpeg & FFprobe:**
  ```bash
  brew install ffmpeg   # macOS (Ubuntu/Linux: sudo apt install ffmpeg)
  ```
- **Playwright Chromium:** Adım 2'deki `./scripts/setup.sh` betiği otomatik indirir *(atlamak istersen kutusuz altyazı motoru yerel Pillow yedeğiyle çalışmaya devam eder)*.
- **Üretim Hesabı:** Google Flow kullanacaksan **Gemini Pro (Google AI Pro / Ultra)** aboneliğin yeterlidir (**\$0 ek API maliyeti**). Alternatif olarak Higgsfield MCP / CLI da desteklenir.

---

## Adım 2 — Repoyu Tek Komutla Kur (1 dk)
```bash
git clone https://github.com/alperencinar/antigravity-ai-video-create-project.git
cd antigravity-ai-video-create-project
chmod +x scripts/setup.sh
./scripts/setup.sh
```
Bu komut `video-edit/.venv` ortamını kurar, Playwright Chromium'u indirir, **8 otonom skilli (`video-create-goal` dahil)** Antigravity'ye (`~/.gemini/config/skills/`) otomatik bağlar ve testleri doğrular.

---

## Adım 3 — Sistemi Kendi Amacına Göre Ayarla (`/video-create-goal`)
Bu klasörü **Google Antigravity** içinde aç ve sohbete sadece şunu yaz:

```text
/video-create-goal
```

Ajan sana teknik detaylara girmeden birkaç kısa soru sorar *(hangi alanda video üreteceksin, Google Flow mu Higgsfield mı kullanacaksın, karakter/ses stratejin ne, kutusuz altyazı mı kapsül mü, marka rengin ve CTA'n ne?)* ve onayının ardından **üretime başlamadan önce tüm skilleri ve kurgu motorunu senin hedefine göre otomatik düzenler!**

---

## Adım 4 — Google Flow İlk Giriş & Referans Varlıklar (1 dk)

> [!IMPORTANT]
> **Google Flow İlk Giriş Kuralı (Higgsfield MCP yerine Google Flow kullananlar için):**
> Antigravity'nin yerleşik tarayıcı ajanı ilk kez `https://flow.google.com` adresini açtığında oturum kapalı olacağı için **durup senden giriş yapmanı ister**. Açık tarayıcı panelinde **Gemini Pro (Google AI Pro / Ultra)** hesabına manuel olarak giriş yap (varsa CAPTCHA'yı tamamla) ve sohbete **`"giriş yaptım, devam et"`** yaz. Ajan güvenlik gereği şifre girmez; giriş sonrası **aynı açık sekmeden** tüm sahneleri otonom üretip indirir.

Kendi yüzün ve odanla tutarlı videolar üretmek için Google Flow'a 1 kez şunları yükle:
1. **Referans Sahne Fotoğrafı:** Stüdyondan/odandan net 9:16 dikey bir fotoğrafı Flow'a yükle (ör. `SAHNE_REFERANS.png`) ve bir kopyasını proje klasörüne `scene_reference.jpg` olarak koy.
2. **Ses Klonu Avatarı (`Me`):** Flow içinde kendi **Avatar (`Me`)** profilini oluştur (sistem bu avatarı **yalnızca ses klonu** için kullanır; oda/eşya/kıyafet referans fotoğraftan kilitlenir).

---

## Adım 5 — İlk Viral Reels'ini Otonom Üret!

`/video-create-goal` kurulumu bittikten sonra ajan seni otomatik yönlendirir; istersen doğrudan şu promptla da başlatabilirsin:

```text
/goal Hazırladığımız workspace profiline göre [KONUN / ÜRÜNÜN] hakkında ilk 2 saniyede
izleyiciyi yakalayan, sonsuz döngülü 4 parçalık (30 sn) viral Instagram Reels üret.
Her parçayı verify-part kapısından geçir, halüsinasyon varsa en fazla 2 kez yenile,
kutusuz altyazı + De-AI + >= 90/100 virallik puanıyla teslim et.
```

---

### 💡 Ek İpuçları
- **Rakip / Referans Viral Videoyu Klonlama:** Beğendiğin bir Reels'i `reference-videos/ornek.mp4` içine koyup `orchestrate.py analyze --input reference-videos/ornek.mp4 --output blueprints/ornek` çalıştırabilirsin (`yt-dlp` kuruluysa `--url` ile link de verebilirsin).
- **Müzikli & Müziksiz Master:** Kurgu bitince proje klasöründe hem müzikli `final_reels.mp4` hem de Instagram/TikTok'ta trend ses ekleyebilmen için müziksiz temiz sesli master üretilir.
