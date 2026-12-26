# Binalar, sokak ayrıntısı ve ağaçlar

İşaretler: **[kod]** dosyadan okundu, **[sayım]** kendi betiğimle bizim şehir kurucusundan sayıldı, **[kare]** ekran görüntüsünde görüldü, **[tahmin]** denenmedi. Kare hızı hiç ölçülmedi.

## 1. Karar
1. En büyük eksik köşe sayısı değil. Cephede kat düzeni yok, kir bir nedene bağlı değil, sokak boş.
2. İlk iş yerleşime bağlı kir: denizlik, balkon ve zemin izleri. Yöntem 3DSceneRenderer'dan (MIT). Ek çizim çağrısı istemez.
3. İkinci iş cephe planı ve modül takımı: kapalı balkon, kepenk, parmaklık, çamaşır, klima, çatı güneş kazanı.
4. Modül kaynağı ProceduralBuildingsThreeJS'in CN takımı (depo MIT). Görünüşü Türkiye apartmanına en yakın bulunan kaynak.
5. Üçüncü iş ağaç: dolu dal kartı, örtü koruyan mip, 6-8 tür, sekizyüzlü (oktahedral) uzak görüntü.
6. Poly Haven'da çınar, ıhlamur, atkestanesi yok. SeedThree'de var; baktığım 11 yaprak/kabuk tarifinin kaynak fotoğrafı CC0 yazıyor.
7. Pencere arkası oda **bizde zaten var** (`sehir.frag` `oda()`). three-fenestra'dan yalnız fotoğraf atlası, cam kiri ve perde kayması alınmalı.
8. Kir için ambientCG `Leaking001-019` (CC0) hazır; sıfırdan üretmek şart değil.
9. Sokak eşyası çoğalmadan önce örneklemeli çizime geçmeli; bugün her eşya ayrı çağrı [kod].
10. Yakın üçgenlerin %35'i düz renkli ince parçalarda (korkuluk, klima, boru). Yeni ayrıntının bütçesi buradan çıkar [sayım].

### Görev metninde düzeltilmesi gerekenler
- "Düz kutu": geometri tam kutu değil. Pencere girintisi 0,19-0,24 m, söve, denizlik, cumba, balkon, silme var; bina başına yaklaşık 1.440-7.160 üçgen. Kutu hissi tek pencere ölçüsü, aynı katlar ve temiz yüzeyden geliyor.
- "Foto cepheler": `ornekler/sehir` karelerinde görünmüyor; `kule.js` yalnız `merkez` ayarında çalışıyor.
- "Yapraklar seyrek" taramadan gelmiyor: kaynak ağaçlarda 44-86 bin yaprak var, oyundaki kart ağacında 144 kart.

## 2. (a) Yapaylığın nedenleri, etkisine göre
| # | Neden | Kanıt |
|---|---|---|
| 1 | Kir ve aşınma yerleşimden habersiz; `kir`/`ak` yalnız gürültü. Denizlik altında akıntı, balkon altında is, zeminde nem çizgisi yok | [kod] sehir.frag, [kare] |
| 2 | Her katta aynı pencere, aynı aralık; zemin, birinci kat, ara kat, çatı katı ve merdiven kovası ayrımı yok. Yan ve arka cephe de aynı | [kod] sehir3b.js `duvar()` |
| 3 | Yaşam izi yok: kapalı balkon, kepenk, parmaklık, çamaşır, çanak, kablo | [kod] |
| 4 | Sokak boş: 134 parsele 408 eşya; duba, motosiklet, durak, levha, dolap, yama ve rögar yok | [sayım], [kare] |
| 5 | Vitrin gündüz bej ve düz; içerisi fazla aydınlık, ortada yatay bant var | [kare]; `ic*=mix(.42,1.,gece)` [kod] |
| 6 | Ağaç tacı seyrek, kopuk yaprak adaları görünüyor; yol ağaçları hep `tur: 0` | [kod], [kare] |
| 7 | Bina köşeleri jilet gibi; köşe ışığı ve kırığı yok | [kare] |
| 8 | Çatı çizgisi boş, komşu binaların tonu birbirine yakın | [kare] |
| 9 | Kaldırım ve bordür tek ton; leke, yama, kot farkı yok | [kare] |

## 3. (b) Bina depoları

### vladi21k/3DSceneRenderer: MIT, son etkinlik 2026-10-20, 16 yıldız. En değerlisi
- `src/world/buildings/grime.js`: `grimeAtlas()` 512² RGBA doku üretir (r akıntı, g leke, b is), 4×8 m'de yinelenir. `bgTrails()` her çıkıntının ucundan 1-3 ince iz indirir. `FRAG_STONE` balkon isi, denizlik lekesi, sıva yaması (3,1×2,3 m hücre, %26), denizlik köşesinden kılcal çatlak ve 0,35-1,2 m nem çizgisi ekler. Hepsi `fwidth` ile uzakta söner.
- `shade.js`: `runItem/slabRun/runAttr` her köşeye "üstümdeki çıkıntının kenarına uzaklık, altında kaç metre, ne kadar kirli" bilgisini yazar. Denizlik izi 3,4 m, balkon izi 3,8 m sürer. `FaceShade` köşe başına kapanma ve kir tablosu tutar.
- `facadePlan.js`: `facadePlan(lot)` önce saf bir plan döndürür (kat, aks, açıklık, balkon, silme, çatı). Her ek özelliğin ayrı rastgele akışı var; yenisi eklenince eski binalar değişmez. Komşu tonları ayıran tablo burada.
- `mouldings.js`: profil süpürme ile korniş, diş, köşe taşı. `openings.js`, `infill.js`: açıklık ve doldurma.
- `facades/interior.js`: konut odası 4 m, dükkân 7 m. Gündüz vitrin malı gölgedeki sokağın 1/5-1/4'ü, arka duvar 1/10'u parlaklıkta. Piksel 6-11 cm'yi geçince mobilya atlanır.
- Sayılar [kod/doküman]: cephelerin yaklaşık %15'i hiç temizlenmemiş, canlı renk sokak bandının %6-10'u, tabela yazısı pano yüksekliğinin %56-66'sı.
- Uyarı: hedefi RTX 4060 Ti; bütünü telefona göre değil. Görünüşü de biraz çizgisel; yöntem alınmalı.
- **Bize:** `sehir3b.js` duvar köşelerinde `ek` 4 baytı boş, fakat `sehir.vert` onu `ivec4 vE` olarak **düz** geçiriyor. Bu yüzden iz konumu köşeden köşeye karıştırılmaz: düz `vE` çıkıntının ölçülerini (genişlik, merkez, alt kot, kir) taşır, uzaklık metre cinsinden `vUV`den hesaplanır. Duvar dörtgeni pencere sütununa göre bölünmeli.

### achrefelouafi/ProceduralBuildingsThreeJS: MIT, 2026-09-28, 176 yıldız
- `public/assets/cn/kit.json + kit.bin` (7,1 MB): 103 parça, 58.614 üçgen. Okuyucu `src/nyc/kit.ts`: `[bayt başı, adet]` dilimleri, f32 konum, i32 yüz/köşe/malzeme.
- İşe yarayan parçalar (üçgen): kapalı balkon 1.224, açık korkuluklu 1.246, klima 1.482-1.766, pencere 110-234, parmaklık 256-920, tente 204, çamaşır 92-160, kepenk 84/338, güneş kazanı 1.110, su deposu 840-880, çanak 264, motosiklet 1.582, elektrik dolabı 476, duba 332, kir çıkartması 2.
- `src/generator.ts`: 3 m aks, 4,2 m zemin kat, 3,2 m ara kat. `src/interiors.ts`: oda seçimi örnek konumundan karma.
- **Bize:** bir Python betiği (`-I`) kit'i okur, Blender'da sadeleştirir (balkon ≤300, klima ≤60, motosiklet ≤500 üçgen; hedef). Çince yazılar atılır.
- Risk: ağların ayrı lisans notu yok; yazarın kendi `.blend` dosyaları depo MIT'i altında. `interiors.jpg`, `apartmentinterios.jpg`, `businesses.jpg` kaynağı belirsiz, **alınmaz**.

### codedgar/three-fenestra: MIT, 2026-06-18, 86 yıldız. Pencere arkası oda
- `src/shader/chunks.ts` → `imRoomBoxUV(camLocal, localXY, depth, backScale)`: ışının oda kutusundan çıktığı noktayı tek fotoğrafa geri izdüşürür. `camDist = bs·depth/(1-bs)`, `scale = camDist/(camDist-hit.z)`. Beş yüz için tek örnekleme yeter.
- Perde ve çerçeve cam kalınlığı kadar kaydırılan ikinci katman; cam kiri kırılmayı, pürüzü ve lekeyi birlikte sürer; `uLod` uzakta düz renge iner.
- **Bizim gölgelendiriciye girişi:**
  1. `oda()` içindeki kutu-ışın kesişimi, oda tohumu ve gece ışığı kalır.
  2. Duvar ve mobilya renk hesabı yerine kesişim noktası `imRoomBoxUV` ile `tOda` atlasına çevrilir: 4×4 oda, 2048², 8 konut + 8 dükkân.
  3. Duvar birleşiminde türev sıçrar; `textureGrad` ile dış yüz UV türevi verilmeli.
  4. Hücre kenarına mip payı bırakılır ya da `TEXTURE_2D_ARRAY` kullanılır (tercihim dizi).
  5. 16 doku birimi sınırı var: atlas ayrı örnekleyici değil, var olan bir diziye katman olmalı. Dizinin boyutu aynı olmak zorunda.
  6. `oda()` `fwidth(uv)` ile uzakta ortalama renge iner; telefonda asıl kazanç budur [tahmin].
- `starter/rooms.webp` kaynağı yazmıyor: alınmaz. Atlası Cycles'ta kendimiz pişiririz.

### mrdoob/three.js `examples/jsm/generators/city/`: MIT, 2026-12-24
- `SkyscraperGenerator.js` (1.799 satır): taban + pah → yüz çerçevesi → ayak, parapet, korniş, dükkân. Tek birleşik ağ, köşe başına `partId`. Derz çizgisi piksel izinden ince çizilmez, solarak enerjisini korur; cam dibinde kir birikir.
- `StreetTreeGenerator.js`: yaprak normali %45 küme, %55 taç küresi. `Bench/Hydrant/Trashcan/Streetlight/Trafficlight/Sidewalk` üreteçleri de var.
- Geometri taşınabilir; TSL malzemeleri WebGL2 GLSL'e elle yazılmalı.

### Kısa notlar
- **hec-ovi/glb-buildings-skill**: MIT, 2026-08-10. `boxes/facade/grid.ts` cepheyi 10 cm hücrelere böler, iki öğe aynı hücreyi alamaz. Plan denetimi için iyi fikir.
- **ranjian0/building_tools**: MIT, 2026-09-24. Önceki raporda var; Blender'da modül çizmeye yarar.
- **hxtnv/citygen**: MIT, 2026-11-29. `src/core/frontage.ts`, `kit.ts`; derin okunmadı.
- **tordanik/OSM2World**: MIT, 2026-12-23. Biçem deposu CC0 (README'den), dokularının çoğu ambientCG.
- **Trim sheet:** okuduğum depolarda hazır, lisansı temiz bir trim sheet bulmadım. Söve, silme ve korniş için 1024×512 şeridi kendimiz pişirmeliyiz.
- **Kenar aşınması:** okunabilir örnek lisanssız depoda (ProceduralWeathering). Bizde yol: köşeye 3-4 cm pah şeridi, normali iki yüzün ortası, `ao` ile açık ton.

## 4. (c) Varlıklar
| Kaynak | Lisans (doğrulama) | Alınacak | Not |
|---|---|---|---|
| Poly Haven | CC0 (lisans sayfası) | `rollershutter_door/window_*` ~1,1 bin; `painted_wooden_bench` 630; `plastic_monobloc_chair_01` 3.356; `security_light` 4.668; `water_manhole_cover` 6.301 | Az sadeleştirme yeter |
| Poly Haven | CC0 | `modular_urban_apartments_facade` 118 bin; `modular_factory_facade` 175 bin; `exterior_aircon_unit` 19 bin; `modular_electric_cables` 42 bin | Yüksek; normal haritaya pişirilir |
| Poly Haven doku | CC0 | `damaged_plaster`, `worn_plaster_wall`, `peeling_painted_wall`, `plastered_wall_02..05`, `interlocking_concrete_pavers`, `worn_asphalt`, `road_damaged*` | 3-4 sıva, 2 kaldırım yeter |
| ambientCG | CC0 (lisans sayfası, yeniden dağıtım açık) | `Leaking001-019`, `ManholeCover001-011`, `RoadLines*`, `GraffitiSet001`, `SurfaceImperfections017-020`, `TactilePaving001-003`, `LeafSet001-030`, `Sign001-032` | Kir ve çıkartma için ilk kaynak |
| CARLA | Kod MIT, varlık CC BY (README) | Sokak eşyası | Atıf gerekir; tek tek dosya bakılmadı |
| kayquer/kit-cidade-lowpoly | CC0 (LICENSE) | yok | 207 GLB, oyuncak görünüş |

Fotogerçekçi, eksiksiz ve CC0 bir **Türkiye apartmanı** paketi bulmadım. Çözüm CN modülleri + Poly Haven dokusu + kendi planımız.

## 5. (d) Ağaçlar

### Bizdeki durum [kod]
- Kart ağacı 288 üçgen yaprak + ~1.500-1.800 gövde; uzak ağaç 3 çapraz kart (6 üçgen).
- 2048 atlasta 72 küme, hücre ~146 piksel, gözle yaklaşık yarısı boş. Yandan bakılan kart atılıyor (`kk<.08+.22*gu`), mipler örtüyü korumuyor.
- Normal yalnız taç küresi; yaprak kabartması yok. Rüzgâr bütün ağacı tek sinüsle eğiyor.

### SkyeShark/SeedThree: MIT, 2026-12-02, 140 yıldız. En değerlisi
- `src/core/coverage-mips.js`: renk alfa ağırlıklı ve doğrusal ışıkta ortalanır, boş texel kaba düzeyden doldurulur, her mipin alfası örtü 0. düzeye eşit olana dek ölçeklenir. **Uzakta kelleşmenin doğrudan ilacı.**
- `branch-cards.js`: rastgele küme yerine her uç dal karta pişirilir (renk, normal, pürüz, geçirgenlik); kart gerçek dalın yerine, en yakın boydaki örnekle konur. Yandan kart 0,1-0,3 arasında titreşimle söner.
- `leaf-cards.js`: gölgede kartın kendi yönü kullanılmaz. Normal = taç kubbesi (+0,45 yukarı) + normal haritasının farkı; çapraz kartların biri aydınlık biri karanlık kalmaz.
- `impostor-layout.js`, `impostor-material.js`: 12×12 yön, 128 piksel kare, 1536² iki atlas (renk+örtü; normal+derinlik+geçirgenlik). Üç yakın görüntüden piksel başına biri seçilir, derinlikle kaydırılır.
- `wind.js`: evre dalın bağlandığı noktadan, `sin(1.15t+φ)·.72 + sin(2.63t+1.9φ)·.28`; kart dalından kopmaz.
- Türler: çınar, ıhlamur (iki tür), atkestanesi, zeytin, dişbudak, akçaağaç, incir, nar. `scripts/texture/recipes/*.json` içinde baktığım 11 dosyada kaynak fotoğraf CC0; depodaki öteki türlerin bir bölümü yapay zekâ üretimi doku kullanıyor.
- **Bize:** kod WebGPU/TSL, doğrudan girmez. Mip ve yerleşim matematiği saf JS; Python/GLSL'e taşınır.

### Ötekiler
- **dgreenheck/ez-tree**: MIT, 2026-07-16, 1.881 yıldız. `src/lib/tree.js`: iskelet ile ağ ayrı, `defaultLODLevels` (~%40, %20), `#meshLeaf` yuvarlatılmış normal. 15 hazır ayar (dişbudak, kavak, meşe, çam, çalı). Çevrimdışı gövde ve çalı üretimi için iyi.
- **agargaro/octahedral-impostor**: MIT, 2025-11-03, 74 yıldız. `src/shaders/impostor/*.glsl` WebGL GLSL; yön kodlaması doğrudan `sehir.vert`e taşınır. Üç görüntü karışımı 3-6 doku okuması; kaydırma bölümü kapatılmış.
- **wojtekpil/Godot-Octahedral-Impostors**: MIT, 2021-06-24, 321 yıldız; eski, derin okunmadı.
- **SamG-Coder/SmartImposter**: MIT, 2026-12-12, 334 yıldız. Donanım ışın izleme ister, varlıkları Quixel; yalnız fikir.

### `agac.js`e göre kazanç
| Konu | Bugün | Sonra (hedef) |
|---|---|---|
| Kart | 144 rastgele küme kartı | 250-400 dal kartı, gerçek dal yerinde |
| Atlas | ~yarısı boş | Sıkı yerleşim, 256 piksel hücre, aynı bellek |
| Normal | Yalnız küre | Kubbe + yaprak kabartması |
| Uzak | 3 çapraz kart | 2 üçgen, 144 yön, derinlik |
| Tür | 3, yolda 1 | 6-8, yol başına bir tür + ayna ve ölçek farkı |
| Rüzgâr | Tek salınım | Gövde + dal evresi + yaprak titremesi |

## 6. (e) Telefon bütçesi
Bugünkü şehir [sayım]: yakın düzey bütün şehirde 445.747 üçgen (duvar 253.206, düz renkli parça 155.804, cam 23.708), 40 parça, 21,3 MB; uzak düzey 33.345 üçgen, 1,5 MB. Hepsi aynı anda çizilmez. Görüş dışı elemeden sonraki sayı ölçülmedi.

Hedefler (`mid`, ölçüm değil; `sehir-akis.md` toplamı 350 bin üçgen, 250 çağrı, 320 MB):
| Kalem | Üçgen | Çağrı | Doku (ASTC) |
|---|---|---|---|
| Binalar + modüller | ≤150 bin | ≤60 | +5-8 MB (kir, oda, trim) |
| Sokak eşyası | ≤40 bin | ≤30, örneklemeli | +3-5 MB |
| Ağaç, yakın + orta | ≤60 bin | ≤25 | Bugünkü 14,6 MB içinde |
| Uzak ağaç | ≤2 bin | ≤8 (tür başına 1) | Tür başına ~2,8 MB (iki 1536² atlas, 6×6, mipli) [tahmin] |

- Uzak görüntü 8 türde ~22 MB eder. Telefonda 4 tür ya da 8×8 yön/1024² seçilmeli.
- Gölge geçişinde yaprak kartlarının %30'u atlanabilir (3DSceneRenderer'ın yaptığı); 20 m ötesinde balkon korkuluğu tek alfa kartı olmalı.
- Adreno'da asıl risk üçgen değil, alfa kesmeli yaprakta üst üste çizim. Kart sayısı artınca `gametor_dene` ve telefonda ölçmeden varsayılan yapılmamalı.

## 7. Öncelik tablosu
| Sıra | İş | Görünür kazanç | İş yükü | Telefon maliyeti [tahmin] | Risk |
|---|---|---|---|---|---|
| 1 | Yerleşime bağlı kir, nem, yama | Çok yüksek | Orta | 1-2 doku okuması, 0 çağrı | Aşırı kir; %15 kirli, gerisi hafif |
| 2 | Cephe planı (kat düzeni) | Çok yüksek | Orta-yüksek | ~0 | Kurulum süresi (bugün 443 ms, masaüstü) |
| 3 | Modül takımı | Çok yüksek | Yüksek | Örnekleme şart | Ağ sadeleştirme |
| 4 | Örtü koruyan mip + dolu atlas | Yüksek | Düşük-orta | 0 | Düşük |
| 5 | Dal kartı + yeni türler | Yüksek | Yüksek | Üst üste çizim | Ölçüm gerek |
| 6 | Örneklemeli eşya + sokak kuralları | Yüksek | Orta | Çağrı azalır | Çarpışma, yaya yolu |
| 7 | Vitrin parlaklığı | Orta-yüksek | Çok düşük | 0 | Yok |
| 8 | Oda atlası | Orta | Orta | 1 okuma, işlem azalır | Doku birimi sınırı |
| 9 | Sekizyüzlü uzak ağaç | Orta | Orta-yüksek | Bellek +11-22 MB | Geçiş sıçraması |
| 10 | Pahlı köşe, trim şeridi | Orta | Orta | Az üçgen | Düşük |

## 8. İlk üç iş

### İş 1: Kir ve vitrin
1. `motor/pipeline/`: ambientCG `Leaking*` ve `SurfaceImperfections*`ten 512² RGBA `kir` maskesi (r akıntı, g leke, b is, a çatlak).
2. `sehir3b.js` `duvar()`: pencere altı ve balkon altı duvar parçasını ayrı dörtgen yap; `ek` = [yarı genişlik, merkez kayması, çıkıntının alt kotu, kir gücü]. Kot u8'e sığsın diye parça başına görece yazılır.
3. Zemin kat duvarına +5, +18, +40 cm köşe sıraları; `ao` burada koyulaşır.
4. `sehir.frag` tür 0 ve 14: `vE` ile akıntı, 0,35-1,2 m nem çizgisi, 3,1×2,3 m hücrede yama. Tür 5'te (uzak) aynı etkinin ortalama tonu. Bina tohumu %15'i çok kirli yapar.
5. Vitrin: gündüz mal parlaklığı sokağın 1/5-1/4'ü, arka duvar 1/10; bandı kaldır.
6. Denetim: aynı kameradan önce/sonra kare (gündüz, gece, 5/30/150 m) ve telefonda kare süresi.

### İş 2: Cephe planı ve modüller
1. Yeni `motor/js/cepheplan.js`: `cephePlan(parsel, tohum)` → {katlar, akslar, açıklıklar, balkonlar, silmeler, çatı}. Zemin, birinci, ara ve son kat ayrı kural; merdiven kovası sütunu; arka ve yan cephe ayrı. Özellik başına ayrı rastgele akış.
2. `sehir3b.js` `bina()` planı okuyup duvar örer; kendi pencere döngüsü kalkar.
3. Yeni `motor/blender/moduller.py`: CN kit parçalarını sadeleştirip `moduller.bin/json` yazar; lisans atfı `KAYNAKLAR`a.
4. `sehirciz.js`: modül ve eşya için parça başına örneklemeli çizim; `esyaEkle` tek tek çağrı yerine tampon doldurur.
5. Balkon korkuluğu 20 m ötesinde alfa kartı. Köşelere 3-4 cm pah.
6. Sokak kuralı: duba (köşe ve kaldırım kenarı), motosiklet (dükkân önü), çöp, elektrik dolabı, A tabela, durak, rögar ve yama çıkartması. Yayaya en az 1,5 m boş şerit.
7. Denetim: aynı tohumla aynı şehir; üçgen ve çağrı sayımı bütçe tablosuna göre.

### İş 3: Ağaç
1. `coverage-mips.js` yöntemini `motor/pipeline` ağaç dokusu paketine Python olarak yaz; önce **mevcut** atlasla dene. En ucuz kazanç bu.
2. `taranmis.py`: rastgele küme yerine uç dal alt ağacı; sıkı yerleşim; renk + normal + geçirgenlik. Kopuk yaprak adaları atılır.
3. `sehir.frag`/`sehir.vert`: yandan kartı titreşimle söndür; normal = kubbe + kabartma; rüzgâr evresi dal bağlantı noktasından.
4. Çınar, ıhlamur, atkestanesi, zeytin için SeedThree tür ölçüleriyle Blender'da gövde üret; doku yalnız CC0 fotoğraf tarifli olanlardan.
5. `sehir3b.js`: `tur: 0` yerine yol başına tür; ardışık ağaçta aynı şablon yok, ayna ve ±%15 ölçek.
6. Son adım: `agac.js` `uzak` düzeyi sekizyüzlü görüntü; telefonda tek görüntü okuması, titreşimle seçim.
7. Denetim: 10/45/90/200 m karelerinde taç örtüsü oranı; telefonda ağaçlı sokakta kare süresi.

## 9. Almayacaklarımız
- **thomashollier/Haussmanniac**, **JesseYang1017/ProceduralWeathering**: lisans dosyası yok, yalnız fikir.
- **egenbearo1986/patinel-shader** (GPL-3.0), bcga, blosm: GPL, kod alınmaz.
- **SmartImposter/Quixel varlıkları**: Quixel koşulları CC0 ya da CC BY değil.
- **three-fenestra `rooms.webp`**, CN deposunun üç iç mekân fotoğrafı: kaynağı belirsiz.
- **SeedThree'nin yapay zekâ dokuları**: CC0 fotoğraflı türler yeter.
- **Kayquer kit** ve benzer low-poly paketler: görünüş hedefe ters.
- **`gn.ts` düğüm yorumlayıcısı**, WebGPU/TSL malzemeleri: taşıması kazancından pahalı.
- **MooPuu/Axis-Building-Generator**: MIT, Unreal varlığı; indirme tamamlanmadı, değerlendirilmedi.
- Telefonda çok adımlı parallax occlusion: gereksiz piksel yükü.

## 10. Açık kalanlar
- Hiçbir öneri motorda denenmedi; bütçeler hedef, bellek artışları hesap.
- `citygen`, Godot impostor ve CARLA'nın tek tek varlıkları derin okunmadı.
- CN modüllerinin MIT kapsamı yayından önce yazara sorulursa risk kapanır; bu dış iletişim, kullanıcı kararı.
