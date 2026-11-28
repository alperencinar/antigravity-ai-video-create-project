# 🎣 Hook, Copy & CTA Lessons Learned (Canlı Üretimden 7 Altın Yasa)

Bu belge, gerçek viral Reels senaryo iterasyonlarında (Video 19 & Video 20 açık kaynak lansman süreci) ortaya çıkan **7 yüksek etkili senaryo, kanca ve CTA yasasını** tanımlar. Üretime ve AI video kredisi harcamaya geçmeden önce her senaryo bu 7 kapıdan geçirilmelidir.

---

## Yasa 1 — İlk 2 Saniyede Sıfır Teknik Jargon (Fayda-Öncelikli Açılış)

**Sorun:** İlk `0.0s–2.0s` (ilk ~8 kelime) içinde slash komutu (`/video-create-orchestrator`), repo adı, CLI sözdizimi veya yazılımcı kısaltması (`API`, `CLI`, `SDK`, `JSON`, `MCP`, `repo`) geçmesi, Reels izleyicisinin %80'ini oluşturan yazılımcı dışı içerik üreticileri, kurucular ve pazarlamacılarda anında *"bu teknik iş, beni aşar"* kaydırma refleksi tetikler.

**İkincil Risk (AI Video Üreticileri):** İlk 1.5 saniyede geçen İngilizce kısaltmalar (`API` → `[Ey-Pi-Ay]`), Google Flow (`Omni 1.2 Flash`) / Veo / Sora ses modellerinde videonun en kritik anında yanlış telaffuz riski doğurur ve ekstra hece yükü bindirir.

**Evrim Kanıtı:**
- ❌ Zayıf: `"/video-create-orchestrator ile kendi viral Reels sistemini kur..."` *(Sadece komutu bilenler anlar — ilk 1s'de kaydırılır)*
- ⚠️ Orta: `"Tek kuruş API parası ödemeden, kamera açmadan..."` *(Geliştiricileri yakalar ama geniş kitleyi "API" kelimesiyle eler + 00:01'de İngilizce kısaltma riski)*
- ✅ Altın: **`"Tek kuruş ekstra para harcamadan, kamera açmadan kendi viral Reels sistemini kurabilirsin..."`** *(Herkes 0.5s'de anlar, sıfır jargon, 2 hece daha kısa, sıfır telaffuz riski)*

**Kural:** İlk 2 saniyede yalnızca **evrensel insan faydası + maliyet/zahmet bariyerinin kalkması** söylenir. Teknik mekanizma (`Antigravity`, `Gemini Pro`, `GitHub`, `/video-create-goal`) izleyici kancaya yakalandıktan sonra **Part 2–4 (8s–31s)** aralığına ertelenir.

---

## Yasa 2 — Önleyici Dürüstlük & Yorum İtiraz Kalkanı (Objection-Proof Hook)

**Sorun:** Part 1'de mutlak bir iddia (*"Sıfır TL / tamamen bedava"*) atıp Part 3'te ücretli bir taban abonelik (*"sadece Gemini Pro ile"*) söylediğinde, yorumlar *"Ee Gemini Pro paralı, yalancı!"* itirazıyla dolar ve güven kırılır.

**Kural:** Part 1'deki vaat ile Part 2–4'teki ön koşullar arasında **İç Tutarlılık Denetimi** yap.
- Mevcut bir temel abonelik (Gemini Pro, ChatGPT Plus vb.) kullanılıyorsa Part 1'de **`"ekstra para harcamadan"`** veya **`"tek kuruş ek bütçe ayırmadan"`** gibi kesin, dürüst ve itiraza kapalı niteleyiciler kullan.
- Böylece kayıptan kaçınma (loss aversion) dopamin vuruşu korunurken tüm trol/şüpheci yorumlar daha doğmadan kesilir.

---

## Yasa 3 — Doğal Konuşma Dili & Kurulum Sürtünmesini Sıfırlama (Calque Temizliği)

**Sorun:** İngilizce teknik kalıpların Türkçeye motamot çevrilmesi (*"kodları bedava açtım"*, *"repoyu indirip kurulum komutunu çalıştırıyorsun"*) hem doğal Türkçe kulağına yapay gelir hem de izleyiciye *"terminal açıp kod yazacağım, zor iş"* algısı yükler.

**Evrim Kanıtı:**
- ❌ Teknik çeviri / yüksek sürtünme: `"tüm kodları bugün bedava açtım"` / `"Repoyu indirip tek kurulum komutunu çalıştırıyorsun."`
- ✅ Doğal, otoriter & zahmetsiz: **`"tüm kodları bugün bedava yayınladım!"`** / **`"Antigravity'ye repo linkini verip bunu nasıl kurarız yazınca sistem repoyu kuruyor, sana sorular sorup sana özel tüm ayarları kendi yapıyor."`**

**Kural:** Senaryoyu kilitlemeden önce **Sesli Doğallık Denetimi** yap — her cümle bir arkadaşına kahve içerken anlatıyormuşsun gibi akmalı ve kurulum adımı teknik komut yerine **gerçek kullanıcı deneyimi (UX)** üzerinden tarif edilmelidir.

---

## Yasa 4 — Arzu Odaklı Tek Kelime CTA (`REELS` > `REPO` / `FLOW`)

**Sorun:** Yorum otomasyonu (ManyChat / DM) için **`REPO`**, **`FLOW`**, **`CLI`** veya **`JSON`** gibi **Mekanizma Kelimeleri** seçmek:
1. Yalnızca teknik kitleye hitap eder,
2. İzleyicinin asıl istediği sonucu değil aracı tarif eder,
3. Mobil klavyede Türkçe otomatik düzeltmeye (`FLOW` → `FLÖW`) takılır.

**Kural — CTA Anahtar Kelime Seçim Matrisi:**
- Her zaman izleyicinin **ulaşmak istediği arzuyu/sonucu** temsil eden bir **Arzu Kelimesi (Desire-Word)** seç: `REELS`, `SİSTEM`, `FORMÜL`, `VİDEO`, `KANCA`.
- En fazla **6 harf**, tek kelime, mobil başparmakla 1 saniyede hatasız yazılabilir ve otomatik düzeltme tuzağından uzak olmalı.

---

## Yasa 5 — Kelime Bütçesi & Hece Takas Denkliği (`18–20 Kelime / 8.04s`)

**Sorun:** AI video motorlarının (`Omni 1.2 Flash` = kesin `8.04s`) sert süre tavanı vardır. Onay öncesi yapılan "ufak bir kelime değişikliği" cümleyi 22–24 kelimeye veya +4 heceye çıkarırsa son kelime klipte kesilir.

**Kural:** Her 8.04s parça **18–20 kelime** (sert üst sınır: `21`) bandında kilitlenir. Geç aşamada bir ibare değiştirilirken hem **kelime sayısı** hem **hece farkı** ölçülür:
- Örnek: `API parası ödemeden` *(3 kelime · 10 hece)* → `ekstra para harcamadan` *(3 kelime · 8 hece: 2 hece daha hızlı ve güvenli!)*

---

## Yasa 6 — Ses-Görsel HUD Aynalama Kuralı (Audio-Visual Mirroring)

**Sorun:** Konuşma kancasından teknik bir terimi çıkarıp (`API parası ödemeden` → `ekstra para harcamadan`) ekrandaki metrik rozetini eski hâlinde (`$0 API`) bırakmak, sildiğin jargonu ilk karede görsel olarak geri sızdırır ve bilişsel uyumsuzluk yaratır.

**Kural:** Konuşma metnindeki kanca ifadesi her güncellendiğinde ilgili HUD metrik rozeti ve üst başlık hapı da anında aynı sade dille aynalanır (`$0 API` → **`$0 Ekstra`**).

---

## Yasa 7 — Semantik Sonsuz Döngü Dilbilgisi & Sesli Dikiş Testi

**Sorun:** Her videonun sonuna ezbere `"Çünkü--"` koymak, Part 1 bir sonuç/fayda cümlesiyle açıldığında Türkçe dilbilgisi akışını bozar (*"Yoruma REELS yaz ve takibe al! Çünkü-- tek kuruş ekstra para harcamadan..."* mantıksal olarak zayıftır).

**Kural — Bağlaç Eşleştirme Matrisi:**
| Part 1 Açılış Yapısı | Doğru Kapanış Köprüsü | Sesli Dikiş Örneği |
| :--- | :--- | :--- |
| **Sonuç / Fayda / Eylem Vaadi** | **`"Böylece--"`** / `"Bu sayede--"` | `"...yoruma REELS yaz ve takibe al! Böylece-- tek kuruş ekstra para harcamadan kendi viral Reels sistemini kurabilirsin..."` |
| **İddia / Uyarı / Mit Yıkımı** | **`"Çünkü--"`** / `"İşte bu yüzden--"` | `"...hemen kaydet! Çünkü-- herkesin doğru bildiği bu kural..."` |
| **Açık Soru / Merak Boşluğu** | **`"Peki nasıl mı?--"`** | `"...sistemi kurduk. Peki nasıl mı?-- İşte bu 3 adımla..."` |

**Zorunlu Test:** Kapanış cümlesinin son parçası ile Part 1'in ilk cümlesini tek bir cümle gibi **yüksek sesle birleştirip oku**; tek bir yapay duraklama veya anlam kırığı varsa bağlacı değiştir.
