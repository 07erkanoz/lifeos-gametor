# Test ve performans (24 Aralık 2026)

`npm test` koşut çalıştırır: iki haritada bütün görevler (fizik simülasyonu), yol denetimi, üç ekran biçiminde **gerçek dokunma olaylarıyla** oynanan 1. görev. Son koşu: 7/7 geçti.

Telefon ölçümü: `npx gametor telefon --kur`. Ölçüm 36 sn otomatik sürer, sonra menüye döner.

## Galaxy Z Fold (SM-F976B, Adreno 840), Yüksek kalite, 1472×1632
| Ölçü | Değer (6 ölçüm) |
|---|---|
| FPS | 59.7–60 |
| Kare süresi p50 / p95 / en kötü | 16.7 / 16.8 / 25.1 ms |
| CPU | 1.65–2.17 ms |
| Çizim çağrısı | 53–138 |
| Üçgen | 55–118 bin |
| Doku / hedef / tampon belleği | 41 / 145 / 10 MB |
| Yükleme (JS başlangıcından) | 314 ms |

## Blender referansıyla karşılaştırma (vadi, bulanıklaştırılmış ortalama fark, 0–255)
posta 15.0, fener 18.8, gölet 20.5, köprü 37.0. Köprünün giriş kotu referans çekildikten sonra değişti; o referans kare eski, sayısı geçerli değil. Yenilemek için: `npx gametor harita vadi` (~12 dk).

## Bilinen sınırlar
- Yalnız bir üst sınıf telefonda ölçüldü. Orta ve alt sınıf telefon ölçülmedi.
- Telefonda GPU süresi okunamıyor (WebView zamanlayıcı uzantısını vermiyor).
- ETC2 dokular üretiliyor ama destekleyen cihazda denenmedi; APK'ya girmiyor. WebP yedeği tarayıcıda çalışıyor, bellekte sıkıştırılmamış olduğundan ~310 MB doku kullanıyor.
- Vadi 8. görevde otomatik sürücü fener durağında dönemeyip bir kez yola döndürülüyor.
- APK deneme anahtarıyla imzalı, 92 MB; mağaza sürümü için ayrı imza ve düzgün ikon gerekir.
