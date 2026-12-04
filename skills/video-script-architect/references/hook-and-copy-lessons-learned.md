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

---

## Yasa 8 — Hook Sonrası Erken Merak Tırmandırması (`2–5s`), Orta-Video Beğeni Kancası & Re-Watch Görsel Yoğunluk

**Sorun:** İlk 2 saniyelik kanca başparmağı durdursa bile izleyici 3. saniyede *"fikri anladım"* deyip çıkabilir veya videoyu beğenmeden/tekrar izlemeden kaydırabilir.

**Üçlü İzlenme Süresi (Watch-Time) Mimarisi (`Video 35` Kanıtlı — `94/100`):**
1. **Hook Sonrası Erken Merak Tırmandırması (`2.0s–5.0s` Post-Hook Curiosity Escalation):** Kancayla beraber veya kancanın hemen ardından (`8.5s`'yi beklemeden!) videonun en şaşırtıcı ödülünü/olayını açık uçlu bir **merak kancası** olarak erken at:
   - Örnek: *"Üstelik asıl sürpriz yarın sabah saat sekizde kendi kendine devreye giriyor!"* / *"Asıl tüyler ürperten özellik birazdan açılıyor!"*
2. **Orta-Video Mikro Etkileşim Kırıcısı (`%45–55` Akış — Mid-Roll Engagement Interrupt):** Değer anlatımının tam ortasında izleyiciye gülümseyerek doğrudan seslen:
   - Örnek: *"İşte asıl güzel kısım burada başlıyor — buraya kadar geldiysen videoyu beğenmişsindir bile!"* (Hem beğeni sinyali hem dikkati sıfırlama sağlar).
3. **Yeniden İzletme Görsel Yoğunluğu (`Re-Watch Visual Density`):** Ekrandaki interaktif katman (`HyperFrames` animasyonları, canlı sayaçlar, üst `#hud-top-pill` telemetrisi, terminal akışları, çift karakter mimik/dudak tepkisi) izleyicinin ilk izlemede tüm detayları yakalayamayacağı kadar zengin ama göz yormayacak şekilde kurgulanır; böylece hem tekrar izlenme (re-watch) artar hem ilk 2 saniyeden finale kadar kopukluk sıfırlanır.

---

## Yasa 9 — Sıfır Belirsizlikli Konu/Bağlam Çapası (`0–2s` Sesli + Kalıcı Görsel Başlık & Sessiz-İzleme Karar Hapı)
- **Kök Sorun (Video 36 Canlı Kullanıcı Geri Bildirimi):** Liste/Tier-List formatında doğrudan 1. maddeye (*"Her gün paylaşmak önemsiz..."*) girildiğinde ve üst panoda yalnızca sütun adları (`ÇOK ÖNEMLİ / ÖNEMSİZ / ZARAR VERİR`) yazıp videonun konusu yazmadığında, soğuk veya sesi kapalı izleyici videonun **neyin üzerine olduğunu** ilk 2 saniyede çözemeyip kaydırabilir.
- **Zorunlu 3 Kural:**
  1. **İlk 5 Kelimede Konu Çapası (Senaryo):** Tier-List ve liste videolarında konuşmanın ilk 5 kelimesi içinde konunun/platformun adı açıkça geçmelidir (*"Reels algoritmasında her gün paylaşmak önemsiz..."* gibi).
  2. **Kalıcı Üst Konu Şeridi (Görsel HUD):** `tier_list_sorting_hud` vb. panolu formatlarda 3 sütunun hemen üstünde (`Y: 90..144px`) tek satırlık yüksek kontrastlı konu başlığı (`2026 REELS ALGORİTMASI · NE İŞE YARAR?`) video boyunca sabit durur.
  3. **İki Aşamalı Soru → Karar+Sebep Hapı:** Madde açılırken soruyu gösteren orta hap, kart sütuna uçarken karar rengine dönüp **2 kelimelik net sebebi** yazar (`ZARAR VERİR · ORGANİK ERİŞİM DÜŞER`); böylece sesi tamamen kapalı izleyen biri bile içeriği %100 anlar.

---

## Yasa 10 — 4 Kanallı Eşzamanlı Hook (`0.00–1.8s`) & Tek Dikey Odak Sütunu (Skip Rate <%35 Kapısı)

**Kök Sorun (7 Referans Viral Video Çapraz Analizi + Gerçek >%50 Skip Rate Verisi):**
İzleyici ilk `0.5s–1.8s` içinde videonun değerini göz hizasında görmezse veya steril tek renk duvar + üstte büyük kurumsal şerit görünce *"reklam / eğitim satışı"* alarmı alırsa ilk cümle bitmeden kaydırır.

**Zorunlu 4 Kanal (Aynı Anda `0.00–1.8s` İçinde Ateşlenir):**
1. **Visual Hook (`Y: 165–510px` Üst-Orta Odak):** Boş duvar yerine somut görsel kanıt/kontrast (çöken grafik, canlı ekran, gerçek nesne/prop veya fiziksel aksiyon/yukarı işaret).
2. **Text Curiosity Headline (`Y: 515–595px` Alın Üstü):** `3–6` kelimelik native Instagram hap başlık (*"Kaydettiğini hiç çekmedin ❌"*, *"90 Altını Yayınlatmayan AI"*).
3. **Verbal Hook (`<= 8` Kelime / `<= 2.2s`):** İlk cümle 3.5 saniyeye yayılmaz; ilk `1.8–2.2s` içinde tek bir net soru, negatif itiraz, otorite sıkıştırması veya ezber bozan iddia patlar.
4. **Audio Hook:** `0.00s`'de konuşmayı örtmeyen `<=220Hz` temiz `hook_sub_hit.wav` (`-16.5 dBFS`, yumuşak nişlerde opsiyonel) + `assets/audio/music/` stüdyo kataloğundan nişe uygun ticari-güvenli müzik (`neffex_free_me`, `psychology_slow`, `romantic_warm`, `mystery_suspense`, `luxury_chill` veya `none`).

**Tek Dikey Odak Sütunu:** İlk `2.5s`'de tam genişlik kurumsal üst HUD şeridi GİZLENİR (reklam körlüğünü kırar); göz yalnızca `[Görsel Kanıt] → [Merak Başlığı] → [1–3 Kelimelik Hızlı Altyazı] → [Konuşmacı Yüzü]` dikey ekseninde kalır.

---

## Yasa 11 — 10 Kanıtlı 280M+ Hook Şablonu & 20 Testere Dişi Re-Hook Kütüphanesi

### 10 Kanıtlı Viral Hook Şablonu (Türkçe Uyarlı)
1. **Hatırlanacak Hack:** *"Sana asla unutmayacağın bir [X] taktiği göstereyim."*
2. **Dur + Yerine Bunu Yap (`stop_do_instead`):** *"[X] yapmayı bırak, yerine bunu yap."*
3. **Uzman Reddi:** *"Bir [uzman] olarak kendi işimde asla yapmayacağım [N] şey."*
4. **Yanlış Yapıyorsun (`doing_it_wrong`):** *"[X] işini başından beri yanlış yapıyorsun."*
5. **Çoğu Kişi Bilmiyor:** *"Çoğu kişi bunu bilmiyor ama [gizli sistem/gerçek]..."*
6. **Kimlik Hedefleme:** *"Eğer [X]'in varsa / [persona] isen, bunu kesin dinle."*
7. **Zaman Sıkıştırma:** *"[N] yıllık [X] tecrübesini 60 saniyeye sığdırdım."*
8. **Eğer Yapamıyorsan:** *"Eğer [X] yapamıyorsan, eksiğin tam olarak [Y]."*
9. **Sektör Sırrı (`industry_secret`):** *"[Sektör/Ajanslar] bu sırrı açığa çıkardığım için benden nefret edecek."*
10. **Yasak Hissi (`illegal_to_know`):** *"Bilmesi neredeyse haksız avantaj sayılan [N] [araç/taktik]."*

### 20 Testere Dişi Re-Hook Tekniği (Her 4–7 Saniyede Merakı Yeniden Yükselt)
Tek hook ile başlayan videoda merak sürekli düşer. Her 4–7s'de aşağıdakilerden biriyle merak eğrisi yukarı vurulur:
1. Bir soruyu yanıtla, hemen yeni soru sor.
2. Beklemedikleri bir şey göster.
3. Sonucu umursamaları için yeni neden ver.
4. Her adımı bir öncekinden daha büyük/zor yap.
5. Yarı yolda yeni bir problem/engel çıkar.
6. Sırada ne olacağını tahmin ettir.
7. Hedefe ne kadar yaklaştığını göster (görsel sayaç/ilerleme).
8. Gelecek olandan küçük önizleme (sneak peek) ver.
9. Yaygın bir inancı somut kanıtla çürüt.
10. İki olası sonuç sun.
11. Geri sayım veya süre sınırı ekle.
12. Fark etmedikleri bir detayı ok/highlight ile göster.
13. Kısa, doğrudan alakalı mikro hikâye anlat.
14. Şaşırtıcı bir çıktı/sonuç göster.
15. Anlatmak yerine canlı test et.
16. Hangisi daha iyi görmek için 2 şeyi yan yana kıyasla.
17. Popüler bir tavsiyenin ne zaman çuvalladığını göster.
18. Büyük sonuçtan önce küçük kazanımlar göster.
19. Cevabı tek seferde değil parça parça aç.
20. Tek seçenek kalana kadar diğerlerini ele.

---

## Yasa 12 — Payoff Sonda, Satış Son %20'de, Müzik Sessizlik Düşüşü & "Ekran Görüntüsü Al" Kilidi

- **Ödül Sonda (Payoff at End):** Ana çözüm/ödül videonun %70–85 bandında verilir; videonun ilk %65'i saf değer, merak ve kanıttır (satış/kontenjan/CTA yalnızca son `3–5s`'ye sıkıştırılır).
- **Sinematik Müzik Sessizlik Düşüşü (Silence Drop):** Büyük kırılmadan veya ana ödülden `0.6–1.0s` önce arka plan müziği `-inf dB`'ye kesilir (konuşma kesilmez!); böylece ses çıplak ve sinematik biçimde öne çıkar, ardından `cinema_boom_impact.wav` ile ödül patlar.
- **Tonal Riser & Aşırı Zoom Yasağı:** Kırılma öncesinde `tonal_riser_short.wav` gerilimi tırmandırır; dijital kamera zoomu 30s videoda en fazla `2–3` bilinçli vurguyla sınırlandırılır (mekanik zoom spam'ı videoyu ucuz gösterir).
- **"Ekran Görüntüsü Al" Kapanış Seçeneği:** Liste/şablon/kontrol listesi videolarında finalde `1.2–2.0s` temiz özet kartı (`Ekran görüntüsü al`) gösterilerek kullanıcı durdurma (pause) ve re-watch süresi maksimize edilir.


### Law 12 & 13: Modern Story Arc (70/100 -> 90/100 Testere Dişi) & Kapanış Esnekliği
- Kısa döngülü 18–35s reklamlarda **Cascading Value-Loop** (`--closing-mode loop`) geçerliyken, 45–90s eğitim/storytelling Reels videolarında izleyiciyi **0'dan yavaş ısındırma yerine ilk 4s'de `70/100` bağlam + 5–15s'de `90/100` zıtlık zirvesi + art arda `Peak / Release` döngüleri + final %20 temiz arzu CTA (`--closing-mode clean_cta`)** kullanılır.
- Gerçek kamera tek çekimlerde (`--clip-mode real_camera`), AI klip 21-kelime (`8.04s`) parça sınırı yerine kesintisiz ~150–220 WPM nefesli konuşma akışı esas alınır.

---

## Yasa 13 — Tüm Konuşmada Yüz Yüze İnteraktif Prosodi & Duygu Akışı (Video 43 `#55`)

Omni 1.2 Flash'ta yalnızca tek bir ara cümlenin (örn. Part 2 `"Şimdi bak:"`) canlı çıkıp kalan 20 saniyenin düz okunmasını önlemek için **tüm konuşma parçalarına** konuşma ritmi ve duygu vurgusu dokunur:

| Parça / Faz | Sözel Ritim & Noktalama Kalıbı | Tetiklediği Yüz/El Performansı |
| :--- | :--- | :--- |
| **Part 1 — Kanca & İtiraz** | Kısa çarpıcı açılış + virgül/ünlem kesmesi (`"...yapmadan!"` / `"ama asıl olay..."`) | Savunma kıran hızlı el itirazı → odaklı güven |
| **Part 2 — Direkt Çözüm** | İki nokta es'i (`"Şimdi bak:"`, `"Bak şuna:"`, `"Adım 1:"`) + görsel fiiller | `:` es'inde ~0.4s göz kilidi/işaret parmağı → iki elle inşaa |
| **Part 3 — Yüz Yüze Sorgu** | Doğrudan izleyiciye ikili kıyas (`"Sence A mı, yoksa B mi?"`) | Sol-sağ avuç tartma + sorgulayıcı perde yükselmesi |
| **Part 4 — Davet & Döngü** | Vurgulu CTA anahtar kelimesi + askıda `--` bağlacı (`"Böylece--"`, `"Çünkü--"`) | Sıcak açık avuç davet → Frame-0 nötr kapanış + yükselen ton |
