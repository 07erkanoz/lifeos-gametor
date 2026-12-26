# Açık şehir: kurma ve akıtma araştırması

Tarih: 25 Aralık 2026. Kapsam: GameTor ile yol, bina, orman, dağ ve kıyıdan oluşan, telefonda akarak yüklenen şehir.

Güven işaretleri:
- **[ölçüldü]** bu makinede ya da motorun kendi çıktısında okundu
- **[okundu]** resmî sayfası, deposu ya da API yanıtı açılıp bakıldı
- **[hedef]** benim önerdiğim bütçe; telefonda henüz ölçülmedi
- **[doğrulanmadı]** kaynağı açılamadı ya da denenmedi

## 1. Karar

1. **Şehir Blender sahnesi olarak pişmez.** Blender yalnız tekrar kullanılan parçaları (cephe modülü, sokak eşyası, araç, ağaç, kapalı mekân) pişirir. Yol ağı, arsa, bina kabuğu, zemin ve uzak görünüm Node/numpy tarafında üretilip 64 m'lik parça dosyalarına yazılır.
2. **Yol ağı kendi üretecimizden gelir.** Başlangıç noktası `hxtnv/citygen` çekirdeği (MIT): kavşak, bordür, kaldırım, şerit çizgisi, dönüş şeridi, trafik şerit çizgesi ve ada bulma hazır. OpenStreetMap ikinci seçenektir, çünkü ODbL yükümlülüğü getirir.
3. **Binalar 3 m'lik cephe modüllerinden dizilir.** Yakında modüller tek ağda birleşir, ortada düz cephe olur, uzakta 256 m'lik tek ağ kalır. Pencere arkası sahte iç mekân gölgelendiricisidir. Girilebilen bina ayrı dosyadır.
4. **Malzemeler doku dizisine geçer.** Parça başına çizim sayısı 1-3'e iner; tek 4096 atlas şehirde yalnız eşyalar için kalır.
5. **Güneş gölgesi haritaya pişmez.** Gece-gündüz istendiği için parça yalnız gökyüzü görünürlüğünü taşır, güneş gölgesi canlı hesaplanır.

İlk hedef: 2048 × 2048 m dünya, içinde iki mahalle (yaklaşık 600 × 400 m merkez, 400 × 400 m sırt), çevrede dağ, orman ve kıyı.

## 2. Bugünkü motor neden doğrudan büyümez

| Bulgu | Bugün | 2048 m'de | Gereken |
|---|---|---|---|
| Arazi üçgeni [ölçüldü: karakol] | 96 m'de 253.400 / 92.000 / 23.000 (üç ayrıntı) | yaklaşık 115 milyon | 1 m aralık, 64 m parça, uzaklığa göre ayrıntı |
| Arazi ışık pişirme [ölçüldü: karakol] | 131 s | aynı yoğunlukta yaklaşık 16,6 saat | Gökyüzü görünürlüğü yükseklik alanından hesaplanır |
| `YolAgi` ızgarası | 0,4 m kare | 26,2 milyon kare | 64 m parça başına 25.600 kare |
| Serpme konumu `iPos/256` (asset.vert) | ±128 m | taşar | Parçaya göre konum + `uParca` kaydırması |
| Yükseklik `int16/1024` | ±32 m | dağ sığmaz | Parça başına taban + ölçek |
| Uzak kesme düzlemi 400 m (renderer.js) | yeterli | ufuk kesilir | 3000 m; uzak kuşak ayrı derinlik aralığında |
| `props`: nesne başına tek `drawElements`, tüm liste her karede süzülür | 117 nesne | binlerce çağrı | Parça ağı + örnekleme |
| `World.near` anahtarı `a*1000+b`, 4 m kare | güvenli | ±2 km'ye kadar güvenli | Parça sözlüğüne geçince konu kapanır |
| `vis` güneşi tek yöne pişirir | güzel | gece-gündüzle çelişir | Madde 5.6 |

Android kabuğu (`Oyun.java`) dosyaları `shouldInterceptRequest` ile APK'dan verir ve her zaman tam 200 yanıtı döner; `Range` desteği yoktur. Bu yüzden **parça başına bir dosya** doğru seçimdir; büyük tek pakette aralık okumak için kabuğun değişmesi gerekir.

## 3. Yol ağı

### 3.1 Yöntemler

| Yöntem | Artısı | Eksisi | Karar |
|---|---|---|---|
| Plan kuralı (ana cadde, ızgara, kıvrımlı ara yol, çıkmaz) | Oynanabilir, denetlenebilir | Çeşit kural kadar | **Temel yöntem** |
| Tensör alanı (Chen ve ark. 2008) | Kıyıya ve yamaca uyan doğal akış | Kavşak temizliği zor | 2. aşama, `bicim='akis'` |
| L-sistemi (Parish ve Müller 2001) | Klasik | Ayarı zor | Kullanma |
| OSM içe aktarma | Gerçek şehir | ODbL, kirli kavşak verisi | İsteğe bağlı komut |

### 3.2 Projeler

| Kaynak | Lisans | Etkinlik | Ne alınır |
|---|---|---|---|
| [hxtnv/citygen](https://github.com/hxtnv/citygen) | MIT | 29 Kasım 2026, 30 yıldız; README "bakımı yapılmıyor" diyor | `src/core` (yaklaşık 6.400 satır, three.js istemiyor): `network.ts`, `lanes.ts`, `blocks.ts`, `road-sections.ts`, `town-plan.ts`. `mesh/roads-geometry.ts` yalnız `BufferAttribute`, `BufferGeometry`, `ShapeUtils`, `Vector2` için three kullanıyor; earcut ile değişir |
| [a-b-street/osm2streets](https://github.com/a-b-street/osm2streets) | Apache-2.0 | 2 Ekim 2025 | OSM → şerit ve kavşak çokgeni. Rust; npm'deki `osm2streets-js` 0.1.4, 2023'ten kalma |
| [StrandedKitty/streets-gl](https://github.com/StrandedKitty/streets-gl) | MIT | 21 Ağustos 2025, 1.141 yıldız | `src/lib/road-graph`, OSM bina etiketlerinden çatı ve kat çıkarma. README ayrı masaüstü ekran kartı öneriyor; çizim hattı örnek alınmaz |
| [t-mw/citygen](https://github.com/t-mw/citygen) | MIT | 8 Nisan 2026 | Yol büyütme fikri; citygen (hxtnv) varken gerekmez |
| [ProbableTrain/MapGenerator](https://github.com/ProbableTrain/MapGenerator) | **LGPL-3.0** | 9 Mayıs 2024 | Yalnız fikir: tensör alanı uygulaması |
| [phiresky/procedural-cities](https://github.com/phiresky/procedural-cities) | **AGPL** | 2020 | Yalnız fikir: yöntem özeti |
| [josauder/procedural_city_generation](https://github.com/josauder/procedural_city_generation) | **MPL-2.0** | 2023 | İzinli listemizde değil, yalnız fikir |
| [pageldev/libOpenDRIVE](https://github.com/pageldev/libOpenDRIVE) | **GPL-3.0** | 23 Aralık 2026 | Yalnız fikir: şerit modeli |
| [Chen ve ark. 2008](https://www.sci.utah.edu/~chengu/street_sig08/street_project.htm) | Kaynak kodda lisans yazmıyor | - | Makaleden kendimiz yazarız, kodu alınmaz |
| [mapbox/earcut](https://github.com/mapbox/earcut), [delaunator](https://github.com/mapbox/delaunator) | ISC | 22 Aralık 2026 | Kavşak ve ada üçgenleme |

citygen'in "tam şehir 100 ms altında" sözü yazarının iddiasıdır. **Üreteci çalıştırıp üçgen ve süre ölçmek istedim, ortamın izin denetimi komutu engelledi; ölçülmedi.** Yukarıdakiler kod ve belge okumasına dayanır.

### 3.3 Yol ağı kuralları

- Düğüm, yol, kesit. Yol orta çizgisi 2 m'de bir örneklenir, virajda 0,75 m'ye iner.
- Kavşakta her yol geri kesilir, boşluk tek çokgenle dolar, bordür köşesi 4-8 m yarıçapla yuvarlanır.
- Bordür 0,14 m yüksek; yaya geçidinde 0,02 m'ye iner. Üst kenara 2 cm pah verilir; ışığı bu yakalar.
- Enine eğim %2 (su kenara akar, yağmurda ıslaklık maskesi bununla çıkar).
- **Yol ile arazi birleşmesi:** arazi yolun altında 0,25 m aşağı iner, yol eteği araziye 0,3 m gömülür. "Yere oturmuyor" sorununun yapısal çözümü budur.
- Şerit çizgisi geometriden ayrı, 5 mm yukarıda ince ağdır; aşınma maskesi aynı doku dizisinden gelir. Üst üste çizim titrerse `polygonOffset` kullanılır.
- Çukur kapağı, ızgara, yama, çatlak: parça başına 10-30 çıkartma dörtgeni.
- Aynı veriden üç çıktı: çizim ağı, fizik yüzeyi, trafik şerit çizgesi.

### 3.4 OpenStreetMap ve ODbL

[okundu: [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), [OSMF üretilmiş eser](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Produced_Work_-_Guideline), [atıf](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines), [önemli miktar](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Substantial_-_Guideline)]

- Atıf zorunlu. Oyunda açılış ekranı, oyun içi, jenerik ya da menü olabilir; ODbL de belirtilmelidir.
- Görsel sonuç "üretilmiş eser" sayılabilir, ama OSMF sayfası oyunlardan ve 3B'den söz etmiyor.
- Trafik çizgesi ve bina listesi oyunla dağıtılırsa **türev veritabanı** sayılma riski yüksek (benim yorumum, hukuki görüş değil). O durumda veritabanı ODbL ile sunulur; 4.6 uyarınca internette ücretsiz verilir.
- 100 öğeden az ya da en çok 1.000 nüfuslu alan önemsiz sayılıyor; bir mahalle bunu kolayca aşar.
- Uygulama: `gametor sehir osm` gelirse kullanıcıyı uyarsın, `osm_turev.geojson` dosyasını ve atıf metnini kendisi üretsin. Büyük istekler için Overpass yerine bölge dökümü kullanılsın.

## 4. Binalar

### 4.1 Yapı

```
taban çokgeni → cepheler → katlar → 3 m açıklıklar → modül (duvar, pencere, kapı, dükkân, balkon)
              → köşe ve ayak → kat silmesi, saçak → çatı → çatı eşyası
```

CGA'nın `böl / yinele / bileşen` fikri 200-300 satır Python veya JS ile yazılır; genel dil gerekmez.

| Ayrıntı | Uzaklık [hedef] | İçerik | Bina başı üçgen [hedef] |
|---|---|---|---|
| B0 | 0-60 m | Modüller, gerçek pencere girintisi, balkon, saçak | 2.500-6.000 |
| B1 | 60-250 m | Düz cephe + doku dizisi + sahte iç mekân (120 m'ye kadar), saçak silueti | 80-300 |
| B2 | 250-3000 m | 256 m'lik karede birleşik kutular, tek çizim | 12-40 |

B0 dosyada modül listesi olarak durur (modül başına 16 bayt); işçi iş parçacığı bunu yüklerken tek ağa açar. Böylece dosya küçük kalır, çizim parça başına 1 olur ve çoklu çizim eklentisine bağımlılık kalkar.

### 4.2 Pencere arkası (sahte iç mekân)

Joost van Dongen'in 2008 yöntemi [[yazarın yazısı](https://joostdevblog.blogspot.com/2018/09/interior-mapping-real-rooms-without.html), okundu]: bakış ışını odanın altı düzleminden yalnız bakan üçüyle kesişir.

- [codedgar/three-fenestra](https://github.com/codedgar/three-fenestra): MIT, 18 Haziran 2026, 86 yıldız. `src/shader/chunks.ts` (14 KB) alınır: pencere tohumuyla oda seçimi, perde katmanı, gece yanan pencere, uzakta düz görüntüye geçiş. Başlangıç atlası (`rooms.webp`, 118 KB) MIT deposunda, ancak görüntülerin kökeni ayrıca yazmıyor; **kendi oda atlasımızı pişirmek daha temiz.**
- [Gaxil/Unity-InteriorMapping](https://github.com/Gaxil/Unity-InteriorMapping): MIT, 2018. İkinci başvuru kaynağı.
- Telefon kuralı [hedef]: parçacık başına 1 oda örneği + 1 perde örneği; 120 m sonrasında kapalı; `low` kademede yalnız 40 m içinde.
- Gece: pencere tohumu × saat → yanıyor/sönük, 2700-4000 K. Şehre "yaşıyor" hissini en ucuza veren parça budur.

### 4.3 Girilebilen binalar

- Kabukta kapı boşluğu gerçek; camlar yakında saydam değil, sahte iç mekân.
- İç mekân `ic_<ad>.prk`: ayrı pişmiş ışık (güneşten bağımsız olduğu için burada pişirme doğru), çarpışma, yol ağı.
- Kapıya 40 m kala yüklenir, 80 m'de boşalır. Kapı eşiği görüş geçididir: dışarıdayken iç mekân yalnız kapı açık ve görüşteyse çizilir, içerideyken dışarı yalnız geçitten.
- İlk sürümde 3 mekân: bakkal, apartman girişi ve bir daire, garaj. Oran: her 10-15 binada bir.

### 4.4 Blender eklentileri ve üreteçler

| Kaynak | Lisans | Durum | Karar |
|---|---|---|---|
| [ranjian0/building_tools](https://github.com/ranjian0/building_tools) | MIT | 24 Eylül 2026, 1.567 yıldız; README Blender 4.0 uyumu diyor, 4.5 denenmedi | Pencere, kapı, balkon, merdiven, çatı geometrisi fikir ve kod kaynağı. Operatör tabanlı; başsız kullanım için işlevler ayrılmalı |
| [vladi21k/3DSceneRenderer](https://github.com/vladi21k/3DSceneRenderer) | MIT | 20 Ekim 2026, 16 yıldız | **En değerli görsel örnek:** `facadePlan.js` (cephe planı), `interior.js`, `streaming.js`. Hedefi 1080p'de RTX 4060 Ti, karede yaklaşık 10 milyon üçgen; telefona taşınamaz, plan mantığı alınır |
| [vvoovv/bcga](https://github.com/vvoovv/bcga) | **GPL-3.0** | 16 Eylül 2026 | Yalnız fikir: Python ile CGA |
| [vvoovv/blosm](https://github.com/vvoovv/blosm) | README GPL diyor; dağıtım Gumroad'dan | 10 Aralık 2026, 2.253 yıldız | Yalnız fikir |
| [domlysz/BlenderGIS](https://github.com/domlysz/BlenderGIS) | **GPL-3.0** | 20 Aralık 2025 | Motora girmez |
| [H7artistcc/Advanced-Procedural-Building-Generator](https://github.com/H7artistcc/Advanced-Procedural-Building-Generator) | MIT | Depoda yalnız LICENSE ve README var | Kullanılamaz, kod yok |
| Buildify | Lisansı bulunamadı | 2022 | [doğrulanmadı], kullanma |
| [StrandedKitty/straight-skeleton](https://github.com/StrandedKitty/straight-skeleton) | MIT | 24 Mart 2026 | Eğik çatı (düz iskelet) |
| [twak/campskeleton](https://github.com/twak/campskeleton) | Apache-2.0 | 11 Şubat 2025, Java | Ağırlıklı iskelet, başvuru |
| [Botffy/polyskel](https://github.com/Botffy/polyskel) | **LGPL-3.0** | 2020 | Kullanma |

Blender çıktısının ve `bpy` betiklerinin lisans durumu için blender.org sayfası 403 verdi [doğrulanmadı]. Motor MIT olduğu için bilinen bir çelişki görmüyorum; yayımdan önce bakılmalı.

### 4.5 Çatı

Düz çatı: parapet, 1-3 klima, havalandırma borusu, su deposu, merdiven kulesi, anten, zift dokusu. Eğik çatı: düz iskelet, kiremit, oluk, baca. Çatı eşyası yaya bakışında az görünür; araçtan ve tepeden bakışta kutu hissini kıran şey odur. Bina başı en çok 6 örnek.

## 5. Akıtma

### 5.1 Halkalar

| Halka | Yarıçap [hedef] | Birim | İçerik |
|---|---|---|---|
| Etkin | 96 m | 64 m parça | Çarpışma, yaya yolu, fizik, yapay zekâ |
| Yakın | 160 m | 64 m parça (en çok 25) | B0/B1, yol, eşya, serpme |
| Orta | 450 m | 64 m parça, sade | B1, yol, yalnız büyük eşya, ağaç kartı |
| Uzak | 3000 m | 256 m kare, hep bellekte | B2 kutular, arazi, orman örtüsü |

- **Neden 64 m:** bir şehir adası (60-95 m) 1-2 parçaya düşer; serpme biçimi parça merkezine göre ±128 m'ye rahat sığar; yol ağı parça başına 25.600 karedir. 128 m'de yük 4 kat olur ve takılma riski artar; 32 m'de çizim ve dosya sayısı 4 katına çıkar.
- **Başvuru:** 3DSceneRenderer 40 m parça, 200 / 680 / 1400 m kademe, karede en çok 2 MB GPU yüklemesi ve yaklaşık 7 ms kurulum kullanıyor; tek karede 9 MB yüklemenin 90-100 ms takılma verdiğini yazıyor [okundu, masaüstü].
- **Hız sınavı:** 180 km/s = 50 m/s, yani 1,28 s'de bir parça sınırı. Yakın halkada bir sıra 5 parça × 600 KB = 3 MB; gereken okuma yaklaşık 2,4 MB/s.
- Yükleme sırası: gidiş yönündeki parçalar önce (`konum + hız × 2 s`), sonra yakınlık. Boşaltma yükleme yarıçapından 32 m dışarıda olur; sınırda gidip gelme takılmaz.
- Telefon yükleme bütçesi [hedef]: karede en çok 512 KB GPU, 2 ms ana iş parçacığı. Açma ve ağ kurma `Worker`'da.
- Değişen parça önce kurulur, sonra 0,3 s noktalı geçişle yer değiştirir.

### 5.2 Dosyalar

```
public/assets/sehir/
  sehir.json            boyut, parça boyu, halka ayarları, malzeme sırası, parça tablosu (var/yok, bayt, min-maks kot)
  uzak.bin              bütün 256 m kareler (B2 + arazi)
  serit.bin             trafik şerit çizgesi
  p/12_07.prk           bir 64 m parça
  ic/bakkal.prk         kapalı mekân
  <astc|bc7|etc2|webp>/malzeme_a.tex, malzeme_n.tex    doku dizileri
```

`.prk`: `'PRK1'`, u32 başlık boyu, JSON başlık, 4 bayta hizalı bölümler.

| Bölüm | Biçim | Boy [hedef] |
|---|---|---|
| `arazi` | 65 × 65 int16, parça başına `taban` + `olcek` (1 m aralık) | 8,3 KB |
| `yuzey` | 129 × 129 u8 zemin türü (0,5 m) | 16,3 KB |
| `yol` | meshopt; 16 bayt tepe | 60-120 KB |
| `kabuk` | B1 ağı, meshopt | 20-60 KB |
| `modul` | B0 listesi: i16×3 konum, u8 dönüş, u8 malzeme, u16 modül, u16 tohum, u8×4 renk/yaş = 16 bayt | 15-40 KB |
| `esya` | bugünkü 16 baytlık örnek biçimi, parça merkezine göre | 5-20 KB |
| `gok` | 256 × 256 iki kanal: gökyüzü görünürlüğü, sekme | 64 KB |
| `kati` | kutu, silindir, eğimli yüz; int16, 1/256 m | 5-20 KB |
| `yaya` | `YolAgi` ızgarası, önceden hesaplı, sıkışık | 20-60 KB |
| **Toplam** | sıkışmış | **250-450 KB, tavan 600 KB** |

Bina ve yol tepesi (16 bayt): `konum i16×3` (1/256 m) + `katman u8` + `ao u8`, `normal i8×3` + `renk u8`, `uv i16×2` (1/256 m, `REPEAT`). Adım boyu bugünkü `models` ile aynı kalır.

2048 m için 1.024 parça vardır; şehir dışındaki parçalar küçük olur. Kaba toplam 150-250 MB [hedef]. Play'in 200 MB üstü için asset pack önerdiği okundu; güncel üst sınır sayfası ayrıca açılmadı. İlk sürümde 1024 m şehir + uzak arazi daha güvenli.

APK içinden okurken ayrı bir disk önbelleği gerekmez. Tarayıcı sürümünde Cache API yeterlidir; tarayıcı yer daralınca siler.

### 5.3 Telefon bütçesi (`mid` kademe) [hedef]

Google'ın Arm kaynaklı [geometri rehberi](https://developer.android.com/games/optimize/geometry) (okundu): Armies gösterimi 30 fps'te karede yaklaşık 210.000 üçgen; üçgen 10 pikselden büyük kalmalı; her ayrıntıda %50 azaltma. Rehber evrensel bir tavan vermiyor. Aşağıdakiler ölçülerek düzeltilecek başlangıç değerleridir.

| | low | mid | high |
|---|---|---|---|
| Ana geçiş üçgen | 180 bin | 350 bin | 800 bin |
| Gölge üçgen | 40 bin | 120 bin | 300 bin |
| Çizim çağrısı | 150 | 250 | 450 |
| GPU belleği tavanı | 180 MB | 320 MB | 600 MB |
| JS belleği | 120 MB | 180 MB | 300 MB |
| Kare | 30 fps | 30 fps sabit; 60 ancak ölçüm izin verirse | 60 fps |

`mid` 350 bin üçgenin dağılımı: arazi + yol 60, yakın bina 110, orta/uzak bina 35, araç 45, insan 50, bitki 40, eşya 10.

`mid` GPU belleği:

| Kalem | MB |
|---|---|
| Malzeme dizisi: 40 katman × 1024² × 2 harita (ASTC 6x6, 0,62 MB/katman) | 50 |
| Eşya atlası 4096² × 2 | 20 |
| Araç dizisi 8 katman × 2 | 10 |
| Karakterler (bugünkü boyutlarla) | 15 |
| Bitki, zemin, gök, oda atlası | 21 |
| Uzak ağaç kartları | 10 |
| `gok` dizisi 64 katman × 256² | 4 |
| Parça ağları (havuz) + ortak modeller | 45 |
| Çizim hedefleri + 3 gölge haritası | 80 |
| **Toplam** | **yaklaşık 255; tavan 320** |

Sistem belleği azalırsa WebView çizim süreci öldürülebilir. Android [belgesi](https://developer.android.com/develop/ui/views/layout/webapps/handle-termination) `onRenderProcessGone` ile yakalamayı ve yeni WebView kurmayı anlatıyor; kabuğa eklenmeli ve oyun son kayıttan bir alt kademede açılmalı.

### 5.4 WebGL2 yetenekleri

[web3dsurvey, okundu: [genel](https://web3dsurvey.com/webgl2), [çoklu çizim](https://web3dsurvey.com/webgl2/extensions/WEBGL_multi_draw), [ASTC](https://web3dsurvey.com/webgl2/extensions/WEBGL_compressed_texture_astc)]

| Özellik | Destek | Sonuç |
|---|---|---|
| `WEBGL_multi_draw` | Android %96,4; iOS %99,99; Windows %93; Linux %67,8 | Yalnız hızlandırıcı; yokken döngüyle aynı sonuç |
| `..._base_vertex_base_instance` | Genel %0,17 | **Güvenme** |
| ASTC | Android %99,65; Windows %5,8 | Bugünkü astc + bc7 ayrımı doğru |
| `MAX_ARRAY_TEXTURE_LAYERS` ≥ 512 | %100 | Doku dizisi güvenli |
| `MAX_TEXTURE_SIZE` ≥ 8192 | %98 | 4096'da kal |

Bu oranlar siteyi ziyaret edenlerin tarayıcılarıdır; WebView ve ucuz telefon payı ayrı verilmiyor.

`baseInstance` olmadığı için çoklu örnekli çizimde her çizim aynı örnek aralığından başlar. Çözüm: `gl_DrawID` ile küçük bir veri dokusundan başlangıcı okumak (gölgelendiricide `#extension GL_ANGLE_multi_draw : require`, [Khronos](https://registry.khronos.org/webgl/extensions/WEBGL_multi_draw/)). İlk sürümde buna gerek yok.

**Sanal doku yapma:** geri okuma ve sayfa yükleme telefonda pahalı, 40 malzeme dizisi yeter. **Doku dizisi, atlasa üstün:** `REPEAT` çalışır, mip sızması olmaz.

### 5.5 Uzak görünüm ve ağaç kartları

- B2: bina kutusu + çatı rengi + cephe malzemesinin ortalama rengi, gece rastgele pencere ışığı. Köşe başına gökyüzü görünürlüğü.
- Ağaç: 0-35 m ağ, 35-120 m sade ağ, 120 m+ kart. Kart: yarım küre sekizyüzlü yerleşim, 8 × 8 kare, 1024², renk + normal/derinlik. İlk sürümde 8 yönlü dikey kart yeterli.
- Kaynaklar: [Godot-Octahedral-Impostors](https://github.com/wojtekpil/Godot-Octahedral-Impostors) (MIT, 2021), [agargaro/octahedral-impostor](https://github.com/agargaro/octahedral-impostor) (MIT, 3 Kasım 2025, yarım iş). [Blender-Impostor-Baker](https://github.com/Pandrodor/Blender-Impostor-Baker) GPL-3.0, yalnız fikir; pişirme kendi Cycles hattımızda kısa bir betiktir.
- [agargaro/instanced-mesh](https://github.com/agargaro/instanced-mesh) (MIT, 15 Aralık 2026): örnek başına eleme ve ayrıntı seçimi için okunacak kod.

### 5.6 Işık

- `gok` haritası: 1 m'lik "arazi + bina" yükseklik alanında 16 yönde ufuk açısı. Güneşten bağımsız olduğu için gece-gündüzle çelişmez. numpy ile yapılır, Cycles gerekmez.
- Güneş: 3 kademeli gölge haritası (0-15, 15-60, 60-200 m), her biri 1024². Uzak kademe 4 karede bir çizilir. 200 m ötesinde bina gölgesi aynı ufuk verisinden yaklaşık çıkar.
- Gece: sokak lambası ışığı parça başına en çok 8 lamba; ızgarada saklanır, yakın 4 araç farı ayrıca.
- Yansıma: mahalle başına 1-2 küp, ışık değişince dört saat dilimi arasında karışım.

### 5.7 Hassasiyet ve başlangıç noktası

2 km'de `float32` adımı yaklaşık 0,1 mm; tam kayan başlangıç noktası **gerekmez**. Yine de titreşimi önlemek için gölgelendiriciye `parça başlangıcı - kamera` farkı verilir; fark JS'de `double` ile hesaplanır. Dünya 8 km'yi geçerse fizik de 1024 m'de bir kaydırılır.

### 5.8 Çarpışma ve yaya yolu

- `World` tek dizi yerine `Map<parça, {H, T, obs, yaya}>` tutar; `height`, `ground`, `near`, `top` imzaları aynı kalır. Oyun kodu değişmez.
- Etkin halka yüklenmeden araç o parçaya giremez: görünmez duvar yerine hız kademeli düşer; ölçümde hiç tetiklenmemesi gerekir.
- `YolAgi` parça başına önceden hesaplanır; komşu parçaların kenar kareleri yüklenirken bağlanır. Uzak yayalar ızgara değil kaldırım çizgesi izler.
- Yedek seçenek: [navcat](https://github.com/isaac-mason/navcat) (MIT, saf JS, 24 Aralık 2026, `addTile`/`removeTile` var). [recast-navigation-js](https://github.com/isaac-mason/recast-navigation-js) (MIT, WASM). Kendi ızgaramız siper ve çok katı zaten bildiği için ilk tercih o.
- Trafik: şerit çizgesinde `s` boyunca ilerleyen araçlar; 60 m içinde gerçek `Vehicle`, dışında kinematik. [volkhin/RoadTrafficSimulator](https://github.com/volkhin/RoadTrafficSimulator) (MIT, 2017) kavşak sırası için fikir. [movsim/traffic-simulation-de](https://github.com/movsim/traffic-simulation-de) GPL-3.0, yalnız fikir.

## 6. Hazır varlıklar

### 6.1 Kaynak değerlendirmesi

| Kaynak | Lisans | Gerçekçilik | Otomatik indirme |
|---|---|---|---|
| [Poly Haven](https://polyhaven.com/our-api) | CC0 | Çok yüksek | **Evet**, bağlı. Koşul: adımızı taşıyan User-Agent ve görünür "Poly Haven" yazısı. 522 model, 877 doku |
| [ambientCG](https://docs.ambientcg.com/license/) | CC0 | Dokular çok yüksek | **Evet**, `api/v2/full_json`, v3 de açık. Tek kişinin sitesi; önbellek ve düşük istek hızı şart |
| [Quaternius Downtown City MegaKit](https://quaternius.com/packs/downtowncitymegakit.html) | CC0 (sayfada) | Orta-yüksek, hafif stilize; 315 model, dokulu, glTF | API görmedim; elle indirilir. **Pakete göre lisans değişir:** SSS bazı paketlerin yeniden satışı yasaklayan QAL olduğunu söylüyor |
| [Kenney şehir](https://kenney.nl/assets/city-kit-commercial), [yol](https://kenney.nl/assets/city-kit-roads), [araç](https://kenney.nl/assets/car-kit) | CC0 | Düşük, oyuncak görünüm | Belgelenmiş API görmedim. Yalnız taslak/engelleme için |
| [KayKit City Builder](https://kaylousberg.itch.io/city-builder-bits) | CC0 | Düşük, stilize | itch sayfası; kullanma |
| [kayquer/rally-cars](https://github.com/kayquer/rally-cars-low-poly-3d-models) | CC0 | Düşük-orta (64 bit konsol tarzı) | **Evet**, git. 89 araç, 2.844-4.506 üçgen, ayrı kapı, kaput ve teker, uydurma marka |
| [Sketchfab](https://sketchfab.com/developers/download-api) | Model başına | Karışık | İndirme **hesap girişi ister** (anahtarsız istek 401 verdi). CC0 aramasında işe yarar şehir modeli neredeyse yok; CC-BY'de var |
| [OpenGameArt](https://opengameart.org/content/faq) | Model başına, GPL ve CC-BY de var | Çok karışık | API yok; robots.txt yapay zekâ botlarını listeliyor. Otomatikleştirme |
| [ShareTextures](https://www.sharetextures.com/p/license) | "Özel CC0": yeniden dağıtım ve otomatik indirme **yasak** | Yüksek | **Hayır, kullanma** |
| [3dtextures.me](https://3dtextures.me/about/) | CC0 | Orta-yüksek | Tek tek elle |
| cgbookcase | Lisans sayfasını doğrulayamadım | Yüksek | [doğrulanmadı] |
| Fab, BlenderKit | Standart / royalty-free | Yüksek | Ham varlık dağıtımı kısıtlı olabilir; motora girmez |

GitHub'da "World Machine 2024 Pro" adını taşıyan yeni depolar da çıktı. Ticari bir programın kopyası gibi duruyorlar; indirilmemeli.

### 6.2 İlk alınacaklar

**Poly Haven modelleri** (üçgen sayısı ham haldir, hepsi azaltılmalı):

| Kimlik | Ham üçgen/çokgen | Not |
|---|---|---|
| `modular_urban_apartments_facade` | glTF'de 270.045 üçgen, 147 parça | **3,0 × 3,0 m modül.** Tuğla görünümlü apartman; duvar, pencere, kapı, silme, saçak, ayak, köşe. 1k paket 16 MB |
| `modular_factory_facade` | 175.014 | Sanayi mahallesi |
| `modular_fire_escape` | 11.322 | Yangın merdiveni |
| `rollershutter_door`, `rollershutter_window_01..03` | yaklaşık 1.100 | Dükkân kepengi |
| `street_lamp_01`, `street_lamp_02` | 30.610 / 20.338 | Eski tip; modern direk kendimiz |
| `modular_street_seating`, `painted_wooden_bench` | 25.156 / 630 | Bank |
| `fire_hydrant`, `utility_box_01`, `power_box_01` | 86.316 / 4.404 / 21.272 | Kaldırım |
| `metal_trash_can`, `trashbag`, `standing_chalkboard_01` | 13.960 / 4.482 / 2.372 | Kaldırım |
| `exterior_aircon_unit`, `modular_airduct_rectangular_01` | 18.986 / 45.090 | Çatı ve cephe |
| `modular_electricity_poles`, `concrete_road_barrier_02`, `modular_chainlink_fence` | 200.610 / 42.578 / 89.232 | Kenar mahalle |
| `covered_car` | 12.592 | Tek araç; branda örtülü, yalnız dekor |

Apartman kitinde düz duvar panelleri bile 2.900-9.200 üçgen. Hedef: düz duvar 2-20, pencereli modül en çok 60 (B0), kapı/dükkân 120. Ayrıntı normal haritasına pişer.

**Dokular** (Poly Haven): `clean_asphalt`, `asphalt_02`, `asphalt_04`, `brick_pavement_03`, `brick_crosswalk`, `concrete_panels`, `rectangular_facade_tiles`, `clay_roof_tiles_02`, `bitumen`, `grey_roof_01`.
**Dokular** (ambientCG): `Road007` (çizgili), `Road012A` (düz), `ManholeCover001-011`, `TactilePaving001-003`, `Facade018A`, `Facade021A`, `Facade009` (gece), `Sign031A/B`, `Sign032A/B`, `RoofingTiles*`, `PaintedPlaster*`. Bazı cephe kayıtlarında API ölçüyü 0 veriyor; gerçek boy elle girilmeli. `Facade001`'de yansıma renge gömülü görünüyor, alınmamalı.

### 6.3 Eksikler

1. **Gerçekçi, CC0, sürülebilir araç yok.** Seçenekler: kendi 4-6 gövdemizi Blender'da üretmek (**önerim**; markasız, iç mekânlı, 8-15 bin üçgen), rally paketini yalnız uzak trafikte kullanmak, CC-BY modeli elle seçip atıf vermek. Gerçek marka adı ve logosu taşıyan modellerden kaçınılmalı.
2. Trafik ışığı ve tabela: Poly Haven aramasında çıkmadı; kendimiz üretiriz, basit geometri.
3. Hafif ağaç: Poly Haven ağaçları 150 bin - 17 milyon çokgen. Kendi üretecimiz gerekir.
4. Dükkân tabelası ve afiş: uydurma adlarla kendi atlasımız.

## 7. Arazi, dağ, orman, kıyı

- **Yakın arazi:** 1 m aralık, 64 m parça, 3 ayrıntı (1 / 2 / 4 m) + 1 m etek. Parça başı en çok 8.192 üçgen; yol ve bina altı kesilir.
- **Uzak dağ:** 8-32 m aralıklı, 256 m kareler; toplam 60 bin üçgen altı [hedef].
- **Aşınma:** [dandrino/terrain-erosion-3-ways](https://github.com/dandrino/terrain-erosion-3-ways) (MIT, 2022, Python). `simulation.py` (su aşındırması) ve `river_network.py` (akarsu ağı) numpy tabanlı; pişirme hattımıza en kolay giren kaynak. [SebLague/Hydraulic-Erosion](https://github.com/SebLague/Hydraulic-Erosion) (MIT, 2024) damla yöntemi. `weigert/SimpleHydrology` lisanssız, yalnız fikir.
- **Ayrıntı seçimi:** [mapbox/martini](https://github.com/mapbox/martini) (ISC, 24 Haziran 2026) uzak arazi ağı için uygun.

| Yükseklik verisi | Koşul | Karar |
|---|---|---|
| [USGS National Map / 3DEP](https://www.usgs.gov/faqs/what-are-terms-uselicensing-map-services-and-data-national-map) | Kamu malı, kaynak yazısı rica ediliyor | **İlk tercih** (ABD dağları, kıyıları) |
| [Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/) | Ücretsiz; "© DLR e.V." atfı ve değişiklik bildirimi gerekli; 30 m; hesapsız erişim | Türkiye dahil uzak dağ silueti; atıf dosyaya yazılmalı |
| [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) | Kaynağa göre karışık [atıf](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) | En kolay API; Türkiye üstünden örnek kare anahtarsız 200 döndü. Kod: `(R*256 + G + B/256) - 32768` |

30 m veri yalnız uzak silüet içindir; oynanan alana yordamsal ayrıntı eklenmelidir.

- **Ağaç:** [ez-tree](https://github.com/dgreenheck/ez-tree) (MIT, 16 Temmuz 2026, 1.875 yıldız). `src/lib` 1.620 satır; ayrıntı seviyelerini kendisi üretiyor (yaklaşık %40 ve %20). three.js bağımlılığı var; üretim anında Node'da çalıştırılıp yalnız dizi olarak alınır. Kabuk dokuları ambientCG, CC0; yaprak dokuları depo lisansıyla MIT. Hedef: 3.000 / 900 / kart. Sapling ve tree-gen GPL, motora girmez.
- **Orman:** parça başı Poisson dağılımı, eğim ve kota göre tür. 120 m ötesi kart, 450 m ötesi arazi üstünde örtü dokusu.
- **Kıyı:** `deniz` kotu sabit; kıyı çizgisine uzaklık alanı `yuzey` içinde saklanır, köpük ve ıslak kum bundan çıkar. Su konusu ayrı araştırılmalı.

## 8. Önerilen Python arayüzü

`blender/sehir.py`; söz dizimi derlenerek denetlendi, `sehir` modülü henüz yok.

```python
from sehir import Sehir, Malzeme as M

S = Sehir('liman', baslik='Liman', tohum=7, boyut=2048, parca=64, deniz=0.0)
S.arazi(kaynak='yordam', dag=dict(yon='kuzey', yukseklik=180, asinma=60), kiyi=dict(yon='guney', kumsal=25))
S.saat(baslangic=9.0, gun_dakika=24)

ana = S.kesit('ana', serit=2, serit_en=3.25, orta='cizgili', kaldirim=3.0, park=True, lamba=28, hiz=14)
ara = S.kesit('ara', serit=1, serit_en=3.0, kaldirim=2.0, park=True, lamba=34, hiz=8)
kir = S.kesit('kir', serit=1, serit_en=3.4, kaldirim=0, banket=1.2, korkuluk='virajda', hiz=22)

cadde = S.yol(ana, [(-600, 0), (0, 20), (600, 0)])
S.yol(kir, [(600, 0), (820, 260), (560, 620), (0, 760)], ad='dag_yolu')

merkez = S.mahalle('merkez', bicim='izgara', alan=[(-320, -160), (320, -160), (320, 240), (-320, 240)],
                   omurga=cadde, ada=(70, 95), bozukluk=.35, ic_yol=ara)
sirt = S.mahalle('sirt', bicim='organik', merkez=(-420, 380), yaricap=220, cikmaz=.3, ic_yol=ara)

apt = S.bina('apartman', kat=(4, 7), kat_boy=3.0, modul=3.0, zemin='dukkan', cephe=[M.tugla, M.siva_krem],
             pencere=.75, balkon=.3, cati='duz', cati_esya=('klima', 'havalandirma', 'su_deposu'), sahte_ic=True)
ev = S.bina('ev', kat=(1, 2), cephe=[M.siva_beyaz, M.tas], cati='besik', bahce=True)
bakkal = S.bina('bakkal', kat=1, girilir='blender/icler/bakkal.py', kapi='onden')

merkez.doldur({apt: .85, 'park': .1, 'otopark': .05}, on_cekme=0)
sirt.doldur({ev: .9, 'park': .1}, on_cekme=(3, 6))
S.koy(bakkal, yol=cadde, metre=310, taraf='sag')
S.orman(alan='dag', tur=('cam', 'koknar'), siklik=.035, yoldan=6)
S.nokta('baslangic', yol=cadde, metre=280, taraf='sag')
S.trafik(arac=14, yaya=24)
SEHIRLER = {'liman': S}
```

Kurallar: her nesne `(tohum, parça, sıra)` ile türetilir, bu yüzden bir binayı değiştirmek öbürlerini oynatmaz. Yer, dünya koordinatı yerine **yola göre** verilebilir (`yol, metre, taraf`); kullanıcı bordüre elle hizalamaz. `gametor_denetle` şu hataları söyler: bina yola taşıyor, kavşak açısı 25°'den dar, eğim %12'den dik, kapı kaldırıma ulaşmıyor, parça bütçeyi aşıyor.

Hat:

```
sehir.py ──(python, bpy yok)──> work/sehir/plan.json
plan.json ──(node pipeline/sehir.mjs)──> yol ağı, ada, arsa, bina, modül listesi, çarpışma, yaya, gok
modüller ve eşya ──(Blender, bir kez, önbellekli)──> models.bin, malzeme dizileri
hepsi ──(node)──> p/*.prk, uzak.bin, serit.bin, sehir.json, önizleme PNG (kuş bakışı)
```

Parça karması değişmeyen dosya yeniden yazılmaz. Kuş bakışı PNG Blender açmadan çıkar; yapay zekâ ve kullanıcı planı önce orada düzeltir.

## 9. Yapım sırası

Her adım oynanabilir bir sonuçla ve sayıyla biter.

| # | İş | Bitti sayılma ölçüsü |
|---|---|---|
| 0 | Telefonda sınır ölçümü: 350 bin üçgen, 250 çağrı, 40 katmanlı dizi, sahte iç mekânlı boş sahne | Kademe bütçeleri gerçek sayıyla güncellendi |
| 1 | `World` ve çizici parça sözlüğüne geçer; karakol haritası 64 m parçalarla aynı görünür | Eski oyunlar değişmeden çalışır, kare farkı yok |
| 2 | Akıtma: Worker, öncelik, karede bayt bütçesi, boşaltma | 50 m/s sürüşte 5 dakika; en uzun kare 50 ms altı; bellek düz |
| 3 | Yol ağı + ağ + `sehir.py` + kuş bakışı PNG | Araçla bütün yollar gezilir; tekerlek kaldırımda, kavşakta sıçramaz |
| 4 | Doku dizisi, asfalt, bordür, çizgi, çıkartma, ıslaklık | Yaya göz hizasından fotoğraf karşılaştırması |
| 5 | Bina kabuğu B1 + B2 + sahte iç mekân | 1 km uzak görünüş, `mid` bütçede |
| 6 | B0 modüller, çatı, dükkân, sokak eşyası | 60 m geçişinde göze çarpan sıçrama yok |
| 7 | Güneş gölgesi kademeleri + `gok` + gece ışıkları | 24 saat hızlı döngüde kopma yok |
| 8 | Arazi, dağ, orman, kıyı | Şehirden dağa kesintisiz sürüş |
| 9 | Trafik ve yaya | 14 araç, 24 yaya, `mid` bütçede |
| 10 | Girilebilen 3 mekân | Kapıdan giriş takılmasız |
| 11 | MCP: `gametor_sehir` (plan, önizleme, denetim), `kaynak` komutuna ambientCG | Yeni kullanıcı 30 satırla şehir kurar |

**İlk dikey kesit:** 3 × 3 parça (192 m), bir kavşak, 8 bina, 1 girilebilen dükkân, 1 araç. Görsel kalite burada kabul edilmeden alan büyütülmemeli.

## 10. Riskler

| Risk | Etki | Önlem |
|---|---|---|
| Telefon bütçeleri tahmin; ısınınca kare düşer | Yüksek | Adım 0 ve 15 dakikalık sıcaklık denemesi |
| Kademeli gölge + çok kat boyama `mid` telefonda pahalı | Yüksek | 30 fps sabit, uzak kademe seyrek, ışık karartma önce derinlik geçişi olmadan ölçülür |
| WebView bellekten öldürülür | Yüksek | 320 MB tavan, `onRenderProcessGone`, düşük kademeyle geri açılış |
| Gerçekçi araç kaynağı yok | Yüksek | Kendi araç üretecimiz erken başlar |
| Gece-gündüz, bugünkü pişmiş ışık kalitesini düşürür | Orta | `gok` + sekme; sabit saatli oyunlarda eski yol kalır |
| Şehir "kopya kutu" görünür | Orta | Kat, renk, yaş, çatı ve dükkân çeşitliliği; dikey kesit kabulü |
| citygen bakımsız; kendi verimizle denenmedi | Orta | MIT kodu depoya alınır, sınanır; three bağı koparılır |
| OSM verisinin ODbL yükü | Orta | Varsayılan yordamsal; OSM ayrı komut ve uyarı |
| Uygulama boyu | Orta | İlk sürüm 1024 m; Android'e yalnız ASTC + yedek biçim |

## 11. Doğrulanmayanlar

- citygen, ez-tree, navcat ve three-fenestra **çalıştırılmadı**; kod, belge ve lisans okundu.
- Bölüm 5'teki üçgen, bellek ve dosya boyları hedeftir; şehir verisiyle ölçülmedi.
- Spider-Man'in akıtma karesi boyu gibi sık anılan sayılar için birincil kaynak bulunamadı, kullanılmadı.
- `shaderbits.com` sekizyüzlü kart yazısının gövdesi ve blender.org lisans sayfası açılamadı.
- Quaternius ücretsiz sürümünün içeriği indirilip bakılmadı; "315 model" sayfa bilgisidir.
- ODbL değerlendirmesi hukuki görüş değildir.
