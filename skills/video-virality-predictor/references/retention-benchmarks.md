# 2025/2026 Short-Form Platform Retention Benchmarks

Bu referans belgesi, algoritma dağıtım eşiklerini ve platform bazlı başarı hedeflerini içerir.

---

## 1. Platform Bazlı Algoritmik Kapı Eşikleri

| Metrik | TikTok | Instagram Reels | YouTube Shorts |
| :--- | :--- | :--- | :--- |
| **Kanca Değerlendirme Süresi** | 0 - 1.5 saniye | 0 - 1.0 saniye | 0 - 2.0 saniye |
| **Ölümcül Kaydırma Eşiği** | İlk 2s'de >%35 kayıp | İlk 1s'de >%40 kayıp | VVSA < %60 |
| **Viral Lig Eşiği** | Tamamlanma $\ge \%70$ | Sends per Reach $\ge \%3-\%5$ | VVSA $> \%75-\%85$ |
| **Ortalama İzlenme (APV)** | $\ge \%90 - \%110$ | $\ge \%85$ | $\ge \%100 - \%130$ (<15s) |
| **Algoritma Çarpanı** | Rewatch Loop ($1.5\times-2.5\times$) | DM Paylaşımı ($5\times$) | Uzun Kuyruk Arama Trafiği |

---

## 2. Tutundurma Eğrisi (Retention Curve) İdeal Hedefleri

```text
100%  ┌───\
      │    \
 85%  │     \───────\
      │              \─────────\
 70%  │                         \───────\
      │                                  \───────┐
 50%  │                                          │ (Payoff & Loop)
  0%  └──────┬──────────┬──────────┬──────────┬──┴─────
     0.0s   1.5s       5.0s       15.0s      30.0s
```

* **0.0s - 1.5s (Kanca Bölgesi):** Kayıp %15'in altında tutulmalıdır.
* **1.5s - 15.0s (Gövde & Problem):** Kayıp saniyede %1'i geçmemelidir (düz veya yavaş eğimli çizgi).
* **15.0s (Mikro-Kanca):** İkinci bir ilgi sıçraması (mini-hook) ile dikkat tekrar yükseltilmelidir.
* **28.0s - 30.0s (Sonsuz Döngü Bağlantısı):** Eğri aniden düşmemeli, ilk saniyeye akmalıdır.
