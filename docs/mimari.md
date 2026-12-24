# Mimari

| Dosya | Görev |
|---|---|
| `src/main.js` | Oyun akışı, görevler, palamutlar, dokunmatik giriş, kamera, arayüz, kalite denetleyicisi |
| `motor/js/vehicle.js` | 120 Hz araç fiziği: 4 ışınlı süspansiyon, sürtünme çemberi, yükle kayan ağırlık merkezi, engeller |
| `motor/js/world.js` | Yükseklik/zemin türü sorguları, köprü, engel ızgarası, yol çizgesi (Dijkstra) |
| `motor/js/renderer.js`, `motor/js/gl.js` | WebGL2 çizim, doku biçimi seçimi, bellek sayaçları |
| `src/missions.js` | Yükler, hava durumları, görevler (`via` = ara duraklar, `t` = üç yıldız süresi) |
| `motor/js/pilot.js` | Test ve ölçüm için otomatik sürücü; oyuncuyla aynı girdi arayüzünü kullanır |
| `motor/android/` | WebView kabuğu (ağ izni yok, varlıklar paketten) |

## Bir karenin çizimi
1. Araç çevresinde 1024² (düşükte 512²) dinamik gölge haritası
2. Örnek eleme: 12 m'lik hücreler, görüş konisi ve mesafe; kalanlar akış tamponuna yazılır
3. Yüksek kalitede, su yakındaysa düzlemsel yansıma (1/3 çözünürlük)
4. Opak geçiş (RGBA16F, alfa = derinlik, MSAA): ışık haritası + küp prob + tek dinamik güneş/far
5. Su, yağmur, polen, toz, yol okları ve teslim halkası
6. Yarım çözünürlük alan derinliği, bloom, ACES

Alan derinliği `S.far = [ek net mesafe, çarpan]` ile yönetilir. Oyunda varsayılan "Hafif"; menü ve referans kareleri tam maket bulanıklığı kullanır.

## Kalite düzeyleri
Düşük (0.85 MP, 30 FPS), Orta (1.5 MP, MSAA 2×), Yüksek (2.4 MP, MSAA 4×, yansıma). Otomatik seçim GPU adına bakar; kare süresi hedefi aşarsa önce çözünürlük, sonra düzey düşer.

## Adres parametreleri
`q=low|mid|high`, `map`, `m` (görev), `all` (kilitler açık), `auto` (otomatik sürüş), `bench`, `perf`, `fmt`, `nogov`. Android'de: `am start -n com.yosunpostasi.oyun/.Oyun -e q "bench=1"`. Otomatik sürüş ilk dokunuşta biter; ölçüm bitince menüye dönülür.
