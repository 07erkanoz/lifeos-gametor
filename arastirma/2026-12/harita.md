# Harita ve doğa dünyası: arazi, orman, çöl, nehir, şelale
İşaretler: **[okundu]** kaynak dosyadan; **[ölçtüm]** kendi yazdığım kodla bu masaüstünde; **[yazar]** depo sahibinin ölçümü; **[tahmin]** doğrulanmadı. İndirilen hiçbir kod çalıştırılmadı. Telefonda hiçbir şey ölçülmedi.

## 1. Karar (10 satır)
1. Bugün gerçek bir açık arazi sistemimiz **yok**: ~96-150 m'lik, Blender'da pişen tek harita var (`motor/blender/world.py`); şehir ise tamamen düz.
2. Arazi **pişirilmeden, açılışta kodla** üretilsin: 1024 m bölge, masaüstünde ~0,6-0,8 s [ölçtüm, parçaların toplamı]. 2048 m'yi pişirmek ~16,6 saatti (arastirma/sehir-akis.md).
3. Üretici temeli: **komorebi** (MIT, WebGL2). Akarsu aşınması, dere yatağı, yol kazısı, orman serpme ve şelale aynı depoda ve küçük dosyalarda.
4. Çizim temeli: **island** deposunun CDLOD'u (MIT, ~215 satır). Önceki plandaki "64 m etekli parça" yerine bunu öneriyorum: tek ızgara, tek örneklemeli çağrı, etek ve çatlak derdi yok.
5. Gerçek ormanın sırrı ağaç modeli değil: **değişken aralık + fidan + çalı + eğrelti + ölü odun + tepe örtüsü altında karanlık**. Bizde bunların hiçbiri bir sistem olarak yok; iğne yapraklı ağacımız da yok.
6. Şelale için akışkan benzetimi gerekmez. **Doku koordinatı = dudaktan beri geçen süre**; desen düşerken kendiliğinden hızlanır ve uzar. İki perde + sprey + köpük + ıslak kaya yeter.
7. Telefonda pahalı olan üçgen değil **saydam doldurma**: şelale, sis ve yaprak kartları. Bütçeyi buna göre koydum (§4.3).
8. Çöl: Werner kumul modeli denememde dudaklı, kıvrımlı kumul verdi [ölçtüm, baktım]; lisanslı hazır kod bulamadım, kısa olduğu için kendimiz yazarız.
9. Harita tarifi ~50 satır JS verisi olsun (§6); koordinat yığını değil sırt, dere, biyom ve bakış noktası yazılsın.
10. İlk gösterim: **köknar vadisinde 12 m iki kademeli şelale, havuz, dere, patika** (§7). Çöl ikinci.

## 2. Bizde ne var, ne yapamıyor [okundu]
| Parça | Var olan | Yapamadığı |
|---|---|---|
| `blender/world.py` | 481² ızgara, fbm + tepecik, tek dere ve gölet, köprü, 4 zemin yuvası, serpme | Aşınma, havza, biyom, şelale yok. `kumul` basit testere profili |
| `js/world.js` | Int16 yükseklik, 4 m çarpışma ızgarası | Tek harita bütün yüklenir; akıtma yok |
| `js/sehir3b.js` | Şehir zemini | `height()` = kaldırım ya da .015: tepe, yokuş, vadi yok |
| `shaders/terrain.frag` | 4 katman yükseklik harmanı **var** | Üç düzlem yok (dik yüzde doku uzar). Döşeme kırma yalnız ana katmanda. Pişmiş ışık haritası ister |
| `shaders/water.frag` | İki fazlı akış, kıyı köpüğü, yağmur halkası, yansıma | Perde ve çarpma yok; hız düşüşe bağlı değil |
| `js/agac.js`, `blender/taranmis.py` | Taranmış ağaç: 72 kart kümesi, uzak 3 kart | En çok 3 tür; hepsi geniş yapraklı/sokak. Yönlü impostor yok |
| `js/ot.js` | 8 m parçalı çim, yükseklik geri çağrısı alıyor | Orman altı örtüsü (eğrelti, dal, yaprak) yok |
| `js/isikhacmi.js` | 3B dokuda seken ışık + gök görünürlüğü | Orman tepe örtüsü beslenmiyor |

`ornekler/cinar` "orman" diye geçiyor ama sabit yan kamera, ~100 elle konmuş ağaç ve arkada HDRI fotoğrafı; içinde gezilen orman değil.

**Önceki raporlara düzeltme**
- Copernicus için "© DLR e.V." kısa atfı eksik; tam metin §3.4'te.
- dandrino/terrain-erosion-3-ways son commit 2021-06-15 (2022 değil). martini son commit 2025-07-15 (24 Haz 2026 bir gönderim tarihi olabilir, commit değil).
- `S.orman(... siklik=.035)` gibi sabit sıklık gerçek orman vermez; aralık bölge gürültüsüyle değişmeli (§4.1).
- gok-hava-su.md §7.2'deki iki fazlı akışa **faz gürültüsü** eklenmeli; yoksa bütün yüzey aynı anda nabız gibi atar.

## 3. Depolar
Kod yolları `/tmp/gh/kod/<ad>` altında.
### 3.1 Alınacaklar
**h-komorebi** (Leonxlnx/komorebi) MIT; son commit 23.12.2026; three.js/WebGL2; bütün varlıkları kodda üretiyor. En değerli depo.

| Dosya (satır) | Nasıl çalışıyor | Bize |
|---|---|---|
| `src/world/layout/erosion.js` (72) | `erode()`: çukur doldurma + örtük akarsu gücü + sürünme; 9 adım, 4 m ızgara; **drenaj alanını döndürür** | Doğrudan. Drenaj alanı ıslaklığı ve alt örtüyü sürer |
| `layout/terrain.js` (275) | Tasarlanmış sırtlar → aşınma → 4 m'den 1 m'ye kübik B-spline → `carveCreek` (dış kıyı dik, iç kıyı sığ) → `raiseRim` (kenarı yamaçla kapatır) → `gradeLanes` (yol kazı/dolgu) | Sıra aynen; dünya kenarı sorununu da çözer |
| `layout/creek.js` (62) | Hep aşağı akan profil; tek `drop` sayısı şelale yapar: `fall:{lip,foot,drop,top,pool}` | Doğrudan |
| `layout/scatter.js` (362) | `Discs`: yarıçapı yere göre değişen Poisson. Geçişler: ağaç → fidan → çalı/eğrelti → ot → taş → kütük → dal → kök | Doğrudan; bizim türlerle |
| `core/scatter.js` (147) | 16 m hücre, `Horizon` ile tepe arkası eleme, LOD listeleri, geçişte çözülme | `js/orman.js` temeli |
| `core/skyvis.js` (48) | 512²×12 kat gök görünürlüğü; taçlar yoğunluk elipsoidi | `isikhacmi.js`'ye taç yoğunluğu olarak |
| `world/terrain/surface.js` | Altıgen döşeme kırma, üç düzlem yerine en iyi **tek eksen**, en ağır 3 katman, uzakta 2 | `arazi.frag` |
| `world/cascade.js` (115) | Çatlaklı kaya basamağı, iki kademede 11 su teli, düşüş süreli UV, sprey, ıslak kaya | `js/selale.js` temeli |
| `world/water.js` (72) | `foamMap`: taşların arkasında köpük izi dokusu (0,2 m) | `water.frag`'a ek doku |
| `assets/trees/conifer/impostor.js` | 8 yön, 96×384 kare; albedo/normal/derinlik; komşu iki görünüm derinlikle düzeltilip harmanlanır; 14 üçgen | Uzak ağaç |

Uyarı: README'deki tümleşik grafik ölçümü (1920×1080) High 92, Medium 82, Low 56 ms/kare [yazar]. **Bütün çizim hattı telefona sığmaz**; üretici ve yöntemler alınır, ardıl işlem hattı alınmaz. Tanıtım görseli 4K çevrimdışı çizim, oyun görüntüsü daha sade.

**island** kod MIT; son commit 06.12.2026; WebGPU+TSL, yani gölgelendiriciler GLSL'e elle çevrilir. Varlıkları ayrı lisanslı (Poly Haven CC0, Rocketbox MIT).
- `src/world/Terrain.ts` (~215): 32×32 ızgara, 16 m yaprak, 8 düzey, 2048 m; aralık 48 m×2^i; biçim değişimi aralığın %60-98'inde; min/max ağacıyla eleme.
- `TerrainMaterial.ts`: 8 katman, `(w*(a*1.4+.3))^2.2` yükseklik harmanı, kayada bant, uzakta orman zemini koyulaşır.
- `src/water/fallsPath.ts` + `River.ts`: balistik su yolu (V0 = 2,2 m/s), gövde + tül iki perde, dipte 3,6 m "kaynama tamburu", eğimden hız `clamp(.4+drop*25,.35,2.8)`, sprey 210+110, düşük kademede 80+48.
- Yazar notu: 20,6 m şelale görünümü ilk turda 53-57 kare/s ile darboğazdı [yazar, masaüstü].
- `veg/Vegetation.ts`: LOD 50/150/270/800 m; 270 m sonrası taç vekili elipsoitler, 800 m sonrası örtü kabuğu.

**h-t3d** (Terrain3D) MIT; 15.12.2026; Godot C++. Kod değil formül: `main.glsl` tek yükseklik dokusunu `texelFetch` ile **elle çift doğrusal** okur; uint32 denetim haritası (iki doku kimliği, harman, açı, ölçek, delik); uzakta tek örnek kısayolu.
### 3.2 Başvuru olarak
| Depo | Lisans / son commit | Değeri |
|---|---|---|
| h-nvcdlod (nickyvanurk/cdlod) | MIT, 15.07.2026 | GLSL CDLOD, 8 düzey, 16 km; `src/terrain_common.glsl` alan bükme + sırt gürültüsü. Köşe başına gürültü telefonda pahalı; biz dokudan okuruz |
| h-nanites | MIT, 03.12.2026 | `src/webgl/forest.ts` WebGL2 yedeği: 4 yükseliş açılı impostor, kapsama düzeltmeli mip alfa. Tepeden bakış gerekirse |
| h-ctk (ctkrug/erosion) | MIT, 18.07.2026 | 141 satır damla aşınması; pişirmede kullanılabilir |
| h-lague, h-uero, h-ero3, h-orogeny | MIT | Damla, sığ su + ısıl, Delaunay nehir ağı. orogeny ayrıntılı okunmadı |
| h-wero (WebGPU-Erosion) | BSD-3 | Akarsu gücü WGSL'i "not in use" diye işaretli; komorebi'ninki daha hazır |
| h-pterr (ProceduralTerrains) | MIT, 21.12.2026 | JSON yapılandırmalı sonsuz clipmap + gerçek yükseklik sağlayıcısı. Yalnız belge/API okundu |
| h-vivarium | MIT, 13.12.2026 | `src/world/water/brook.ts`: uçuş süresiyle parametreli çok kollu küçük çağlayan |
| h-bayou | kod MIT, bazı varlık Fab | Worker'da dörtlü ağaç akıtma, 7,2 km; dünya >2 km olursa |
| h-waterworld, h-weeds, h-gaia, h-tterrain | MIT | Şelale/lagün, ot, eski usul üretici; ayrıntılı okunmadı |
### 3.3 Hazır CC0 varlıklar (Poly Haven; üçgen/çokgen sayısı API'den)
| Kullanım | Varlık (sayı) |
|---|---|
| Yakın iğne yapraklı | `fir_sapling_medium` 2,31M; `pine_sapling_medium` 9,78M; `fir_sapling` 433K; `pine_sapling_small` 398K |
| Uzun ağaç (yalnız pişirme kaynağı) | `fir_tree_01` 7,85M, 487 MB; `pine_tree_01` 17,4M, 958 MB |
| Alt örtü | `fern_02` **6.232**; `shrub_03` 16.955; `nettle_plant` 46K; `weed_plant_02` 17K; `moss_01` 246K |
| Ölü odun, kök | `tree_stump_01` 41K; `dead_tree_trunk` 102K; `dry_branches_medium_01` 17K; `pine_roots` 163K |
| Kaya, uçurum | `rock_moss_set_01` 63K; `boulder_01` 124K; `rock_face_01` 20K, `_02` 30K; `mountainside` 288K |
| Çöl | `namaqualand_cliff_01` 177K; `namaqualand_boulder_02-06`; `quiver_tree_02` 154K; `dead_quiver_trunk` 34K; `wild_rooibos_bush` 77K |
| Doku: orman | `forest_floor`, `forest_ground_04`, `leaves_forest_ground`, `mud_forest`, `pine_bark`, `mossy_rock` |
| Doku: çöl, nehir | `sand_01-03`, `aerial_sand`, `mud_cracked_dry_03`, `ganges_river_pebbles`, `river_small_rocks` |

- Ek CC0: Sketchfab ffish.asia/floraZia gerçek eğrelti taramaları (Holly Fern 315.809 yüz, Bracken 314.980 yüz). İndirme öncesi her modelin lisansı yeniden bakılmalı.
- Aynı yerde CC0 "orman taraması", "uçurum", "şelale", "palmiye" aradım; işe yarar sonuç çıkmadı. **Hazır CC0 palmiye bulamadım**; vaha palmiyesi yordamla üretilir.
### 3.4 Gerçek yükseklik verisi
| Kaynak | Koşul |
|---|---|
| Copernicus GLO-30 (30 m) | Ücretsiz; dağıtma ve uyarlama serbest. Uyarlanmış ürüne iki zorunlu not (aşağıda) |
| SRTM, 3DEP, GMTED | Kamu malı; USGS atıf rica ediyor |
| AWS Terrain Tiles | **Karışık**: Avrupa EU-DEM, Avusturya CC BY 3.0, Norveç/Avustralya CC BY 4.0, İngiltere OGL + Mapzen atfı. Bölgeye göre atıf ister |

- Copernicus notu 1: "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved".
- Copernicus notu 2: "The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30".
- 30 m aralık, ağaç ve bina tepeleri dahil: ayak altında işe yaramaz. **Yalnız uzak dağ silueti ve kaba biçim** için.

## 4. Nasıl yapılacak
### 4.1 Gerçek orman
- **Aralık değişken**: komorebi 2,3-17 m arası bölge ağırlığı kullanıyor. Açıklık, sık küme ve yaşlı ağaç kendiliğinden çıkıyor.
- **Tür karışımı** (köknar vadisi, [tahmin], gözle ayarlanır): köknar %60, çam %20, geniş yapraklı %12, kuru gövde %8. Dere boyunda geniş yapraklı artar.
- **Boy dağılımı**: olgun 18-24 m, orta 8-14 m, fidan 1-4 m. Tek boy ağaç "fidanlık" gibi durur.
- **Alt örtü koloniyle**: eğrelti nemli ve gölgeli yerde öbek; kütük, dal, kök, düşmüş yaprak. Zemin boş kalırsa orman inandırıcı olmuyor.
- **Işık**: tepe örtüsü maskesi göğü keser, patika ve açıklık aydınlık kalır. Huzme için mevcut `huzme.frag`, yalnız açıklıkta.
- **Yaprak geçirgenliği**: `foliage.frag`'daki kaba terim güneşe bakan karede güçlendirilir, taç içine doğru koyulaşır.
- **Çarpışma**: ağaç ve taş daire, kütük kapsül; mevcut 4 m ızgaraya yazılır.
### 4.2 Arazi yüzeyi
- **Biyom ayrı harita değil ağırlıktır**: kot, eğim, drenaj alanı ve tepe örtüsünden hesaplanan maske.
- **Sanal doku yerine**: 6-8 katmanlı ASTC doku dizisi + 1 m maske + geniş ölçekli renk değişimi. Piksel başına en çok 3 katman, 60 m sonrası 2.
- **Dik yüz**: eğim >~40° ise yandan tek eksen; yalnız eksen sınırında 2 örnek.
- **Yükseklik dokusu**: R32F/R16I + `texelFetch` ile elle çift doğrusal. R32F doğrusal süzme WebGL2 çekirdeğinde yok; R16F 100 m civarında ~6 cm basamak yapar.
- Aşınmayı atlamayın: sade denememde çukur doldurma ve yön bozma olmayınca eksen hizalı ızgara izleri çıktı [ölçtüm]. komorebi'deki `fillPits`, `wander` ve B-spline adımları süs değil.
### 4.3 Telefon bütçesi (hepsi [tahmin]; önceki `mid` 350 bin üçgen sınırına göre)
| Kalem | Üçgen | Not |
|---|---|---|
| Arazi (CDLOD) | 50-60 bin | tek çağrı |
| Ağaç 0-15 m | ~6 × 3-4 bin | gövde + iğne kümesi |
| Ağaç 15-35 m / 35-70 m | ~900 / 150-200 | geçişte çözülme |
| Ağaç 70-450 m | 14 | 8 yönlü impostor |
| 450 m ötesi | 0 | arazi üstünde orman rengi + silüet |
| Alt örtü | 60-80 bin | 25-35 m menzil |
| Şelale + dere | 6-8 bin | **üst üste ≤2 saydam katman**, 48-80 sprey |
### 4.4 Şelale ve nehir
1. Dudak ve ayak kotu dereden gelir; yol balistiktir: `t = f*tDüşüş`, `y = üst - ½gt²`.
2. Gövde perdesi (opağa yakın) + tül perdesi; **uv.y = t**. Dudakta loblar, aşağıda parçalanma.
3. Dipte köpük tamburu ve havuzda dışa açılan halka; taş arkasında `foamMap` izi.
4. Islak kaya: perde çevresinde pürüzlülük düşer, renk koyulaşır (komorebi `uWet` .85).
5. Gökkuşağı: güneşin karşı noktasına ~42° açıda ince yay, yalnız sprey alfası kadar görünür. Depolarda hazırını görmedim; birkaç satır.
6. Ses: `dogases.js` üstüne uzaklıkla filtrelenen geniş bant gürültü + yakında damla.
### 4.5 Çöl
- **Kumul (Werner 1995)**: kum dilimi rüzgâr yönünde taşınır, kumul gölgesinde kesin çöker, ~34° aşılınca kayar. Hücre atlaması 5, gölge 15°, çökme olasılığı 0,6/0,4 yaygın değerler; **özgün makaleyi açamadım, doğrulanmadı**.
- 256², 120 tur ≈1 s masaüstü [ölçtüm]. Döşenebilir tek kare olarak önceden üretilebilir.
- **Rüzgâr dalgacığı**: iki yönlü normal, eğim ve rüzgârla karışır; uzakta söner. **Işıltı**: seyrek tane normali + dar parlama, uzakta kapalı. Kaynak fikir: Journey GDC 2013. Lisanslı GLSL bulamadım.
- **Ayak izi**: mevcut `izler.js`; kumda kenar kabarması eklenir. **Isı titremesi**: `final.frag`'da ufuk bandında küçük kaydırma.
- **Kaya**: Namaqualand seti. **Vaha**: çukurda su + ıslak kum halkası + yordamsal palmiye + saz.

## 5. Sıralı tablo
| # | İş | Gözle görülen kazanç | İş yükü | Telefon maliyeti [tahmin] | Risk |
|---|---|---|---|---|---|
| 1 | Bölge üreticisi + CDLOD arazi | Çok yüksek: ilk kez gerçek vadi | Büyük | Düşük-orta | Pişmiş ışık yerine canlı ışık gerekir |
| 2 | Orman: serpme + iğne yapraklı + impostor | Çok yüksek | Büyük | **Yüksek** (yaprak doldurma) | Ağaç dönüştürmenin kalitesi |
| 3 | Şelale + havuz + dere | Çok yüksek | Orta | Orta-yüksek (saydam) | Yakından "bez" gibi durması |
| 4 | Alt örtü ve ölü odun | Yüksek | Orta | Orta | Tekrar belli olur |
| 5 | Tepe örtüsü karanlığı | Yüksek | Küçük-orta | Düşük | Fazla karanlık |
| 6 | Eğimle eksen seçen kaya dokusu | Orta-yüksek | Küçük | Düşük | Eksen sınırında iz |
| 7 | Çöl: Werner + dalgacık + ışıltı | Yüksek | Orta | Düşük | Boş görünmesi |
| 8 | Gökkuşağı, ısı titremesi | Orta | Küçük | Düşük | Abartı |
| 9 | Gerçek yükseklikten uzak dağ | Orta | Küçük | Düşük | Atıf unutulması |

Üretim süreleri [ölçtüm; i7-9700F, node, tek iş parçacığı, makine yüklüyken]:

| Adım | ms |
|---|---|
| Gürültü 257² / 513² / 1025² | 13-20 / 39-51 / 143 |
| Akarsu aşınması 257², 9 adım (1024 m, 4 m) | 85-124 |
| Akarsu aşınması 513², 12 adım | 265-302 |
| Damla aşınması 513², 60 bin damla | 1280-1344 |
| Ağaç dağılımı 1024 m, 5 m aralık, 16.480 ağaç | 83-89 |
| Eğrelti 256 m, 0,9 m aralık, 26.450 adet | 184-204 |

Telefonda 2-4 kat sürer [tahmin]; Worker'da, yükleme ekranı arkasında yapılır. Damla aşınması açılışa konmaz.

## 6. Editörsüz harita tarifi (öneri; henüz yok)
```js
export default bolge({
  ad: 'koknar-vadisi', tohum: 71, boyut: 1024,
  sekil: {                                  // [x, z, yükseklik, en] metre
    sirt: [[-380,-300,150,170],[-300,120,120,150],[330,-220,165,180],[360,200,110,160]],
    vadi: [[40,-420],[10,-120],[-30,140],[20,480]],
    kenar: 'yamac', kabarti: .6,
  },
  asinma: { adim: 9, guc: 1 },
  dere: { en: [3,7], noktalar: [             // [x, z, düşüş m, havuz yarıçapı]
    [40,-420], [18,-190], [10,-120,8,5], [4,-104,4,14], [-30,140], [20,480] ] },
  patika: [{ en: 1.6, yol: [[60,460],[22,220],[-8,40],[-22,-78]] }],
  biyom: [
    { ad: 'koknar', kot: [0,140], egim: [0,38], ara: [2.6,14],
      tur: { koknar:.6, cam:.2, yaprakli:.12, kuru:.08 },
      alt: { egrelti:.7, cali:.25, kutuk:.05, dal:.3 }, zemin: ['orman','yaprak','yosun'] },
    { ad: 'dereboyu', nem: [.6,1], ara: [5,16], tur: { yaprakli:.7, koknar:.3 },
      alt: { egrelti:1, tas:.8 }, zemin: ['cakil','camur','yosun'] },
    { ad: 'kaya', egim: [38,90], zemin: ['ucurum'] },
  ],
  acik: [[-20,-70,26,18],[30,250,20,14]],    // ağaçsız elips
  yer: [ ['kaya_buyuk',-14,-92], ['devrik_govde',6,-60,40], ['pinar_tasi',22,225] ],
  basla: { x: 58, z: 440, bak: [10,-110] },
  gorus: [ { ad:'selale', x:-20, z:-64, bak:[8,-114], acik:true },
           { ad:'tepe', x:-210, z:60, bak:[10,-110] } ],
  hava: { saat: 9.5, sis: .25, ruzgar: [.6,.2] },
});
// Çöl: sekil.kumul = { yontem:'werner', ruzgar:[1,.2], kum:14 }, biyom 'kum' | 'kaya' | 'vaha'
```

- **Aynı üretici node'da ve tarayıcıda çalışır.** YZ telefona yüklemeden, tek komutla kuş bakışı kabartma + eğim + ağaç haritası PNG'si alır; deneme turu saniyeler sürer. Token kazancının asıl yeri burası.
- Denetleyici kuralları: dere hiçbir yerde yukarı akmaz; patika eğimi ≤%30; başlangıç su/ağaç içinde değil; `gorus` hattı ağaçla kapanmıyor; tür adı varlık listesinde var; üçgen tahmini bütçede.

## 7. İlk gösterim: köknar vadisinde şelale
Oyuncu patikanın alt ucunda başlar, sık ormandan yürür, sesi duyar, açıklığa çıkınca şelaleyi görür. Oynanan alan ~300 m, bölge 1024 m. Tek yerde arazi, orman, su ve ışığın hepsini sınar.

**Kabul ölçütleri** (süre ve kare hedefleri amaçtır, vaat değil)
1. Beş sabit kamera (patika, orman içi, açıklık, şelale dibi, tepeden vadi) gerçek fotoğrafla yan yana konur; kullanıcı beşini de onaylar.
2. Telefonda beş noktada `high` ya da `mid` kademesinde 60 kare/s; şelale dibinde 5 dakika sonunda da.
3. Üretim masaüstünde ≤1,5 s, telefonda ≤5 s; aynı tohum aynı haritayı verir.
4. Kare başına ≤350 bin üçgen, ≤250 çizim çağrısı.
5. Dik kayada doku uzaması yok; 20 m yürüyüşte ağaç sıçraması göze çarpmıyor; arazide çatlak yok.
6. Orman içinde her karede en az 3 boy ağaç ve en az 4 çeşit alt örtü; çıplak zemin parçası 2 m'yi geçmez.
7. Şelalede su aşağı doğru hızlanır; dipte köpük, havuzda halka, çevrede ıslak kaya; 2 m'den bakınca düz bez görünmez.
8. Oyuncu ağaca, kayaya, kütüğe çarpar; havuza girince suyu algılar; bölgenin kenarı boşluk göstermez.
9. Bölge tarifi ≤60 satır; üretilen dosya elle düzeltilmemiş.

## 8. İlk yapılacak 3 iş
**İş 1: Arazi (önce bu)**
1. `motor/js/bolge.js`: DOM'suz, saf JS. komorebi `terrain.js`, `erosion.js`, `creek.js` sırası; çıktı 1025² yükseklik, drenaj, maske, dere profili.
2. `motor/js/arazi.js` + `shaders/arazi.vert/.frag`: island CDLOD'unun WebGL2 karşılığı; `texelFetch` yükseklik; 3 katman sınırı.
3. `World` ile aynı arayüz: `height`, `type`, `ground`, `water`; oyunlar değişmeden çalışsın. Yeni dosya ekleyin, `world.js`/`terrain.frag` yolu karakol için kalsın.
4. Node önizleme komutu + denetleyici kuralları.
5. Kabul: çıplak vadi telefonda ölçülür; bütçe tutmuyorsa ormana geçilmez.
**İş 2: Şelale ve dere**
1. `motor/js/selale.js`, `shaders/selale.vert/.frag`: komorebi `cascade.js` + island balistik yolu.
2. `water.frag`'a köpük izi dokusu, eğimden hız, faz gürültüsü.
3. Sprey sayısı kademeye bağlı: 48 / 80 / 160.
4. Ormandan önce tek başına ölçülür; saydam doldurma riski erken görünür.
**İş 3: Orman**
1. `blender/taranmis.py` `TUR` listesine `fir_sapling_medium` ve `fir_tree_01`; iğneler kart kümesine, 8 yönlü impostor pişirme. **Önce tek köknar** yapılıp kullanıcıya gösterilir.
2. `motor/js/orman.js`: `Discs` serpme, 16 m hücre, `Horizon` eleme, çözülmeli LOD.
3. Alt örtü: `fern_02`, `shrub_03`, `tree_stump_01`, `dead_tree_trunk`, `rock_moss_set_01` sadeleştirilir.
4. Taç yoğunluğu `isikhacmi.js`'ye; ağaç/kütük çarpışması `world` ızgarasına.

## 9. Almayacaklarımız
| Ne | Neden |
|---|---|
| nanites'in DAG ve yazılım çizicisi | WebGPU ister; bizde WebGL2 |
| free-unife/threejs-waterfall, terrain-sandbox (GPL-3), dragon-tiger-hill (AGPL) | Lisans; yalnız fikir |
| a-sea-of-sand ve Werner depoları | Lisanssız; modeli kendimiz yazarız |
| h-medieval | Kod ve varlık lisansını doğrulamadım |
| komorebi'nin çizim/ardıl işlem hattı | Low'da bile 56 ms [yazar, tümleşik grafik] |
| Terrain3D ikilisi | Godot'ya bağlı |
| Şelalede akışkan benzetimi | Telefonda pahalı, kazancı küçük |
| Sanal doku | Akıtma karmaşıklığı; doku dizisi yeter |
| `pine_tree_01` / `fir_tree_01`'i doğrudan çizmek | 17,4M / 7,85M çokgen; yalnız pişirme kaynağı |
| Gerçek yükseklik verisini oynanan zemin yapmak | 30 m aralık, ağaç/bina tepeleri dahil |

## 10. Açık kalanlar
- Telefon kare süresi ve üretim süresi ölçülmedi; İş 1 ve 2'nin sonunda ölçülmeli.
- İğne yapraklı taramanın kart kümesine iyi dönüp dönmeyeceği denenmedi; ormanın en büyük belirsizliği bu.
- Pişmiş ışık olmadan arazinin mevcut ışık hattıyla nasıl duracağı görülmedi.
- Werner sayıları birincil kaynaktan doğrulanmadı.
