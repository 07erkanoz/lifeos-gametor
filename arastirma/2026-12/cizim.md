# Çizim ve ışık: görüntü neden yapay duruyor, ne yapılmalı

26 Aralık 2026. **[K]** kodunu/kaynağını okudum · **[Ö]** bu çalışmada ölçtüm · **[T]** tahmin; telefonda ölçülmedi (bu makinede `adb` yok).
Satır numaraları d210ee0 sürümüne göredir. Çalışma sırasında depoda başka bir ajan değişiklik yapıyordu (aşağıda "gorunum").

## 1. Karar
1. **Asıl eksik yeni bir efekt değil, ışığın oranı.** Gök ışığı motorun kendi atmosferine göre 2,5 kat fazla; parçalı bulutta güneş iki kez kısılıyor; ton eşlemeden önce gölge açılıp parlaklar bastırılıyor. Üçü birden kontrastı siliyor.
2. Bu üçünü düzeltince ("fizik") şehir karesinin aydınlık aralığı renk işlemesi olmadan 2,1'den 2,9 durağa çıktı **[Ö]**. Nitro'daki `ortam: .62` da aynı hatayı elle telafi ediyormuş: 2,3 × 0,62 = 1,43.
3. **İkinci eksik yere basma.** Araç altı kararmıyor; araba asfaltta yüzüyor. TAA'dan, SSGI'dan önce bu.
4. **Üçüncü eksik gölgedeki yön.** Gölgedeki sokakta ortam ışığı yalnız normalin yüksekliğine bakıyor; güneş tarafı ile karşı taraf aynı. Çare: göğün küresel harmoniği (SH). Doku örneği gerektirmez.
5. Gölge yumuşaklığı metreyle değil tekselle ölçülüyor. Metre tabanlı yarı gölge ve bakış uzayında kısa temas gölgesi eklenmeli.
6. AO bütün renge, doğrudan güneşe ve sise de çarpılıyor. Yalnız ortam ışığına uygulanmalı; GTAO'ya geçiş bundan sonra.
7. TAA + yükseltme dördüncü sırada: yaprak ve ince çizgi titremesini giderir, solukluğu gidermez. Önce tek geçişli SGSR1, sonra PlayCanvas'ın zamansal yükseltmesi.
8. SSR, SSGI, DDGI, kümelenmiş ışık şimdi alınmamalı. Düzlem aynası ve ışık hacmi bugün aynı işi daha ucuza görüyor.
9. **WebGPU'ya geçiş gerekli değil.** Yukarıdaki işlerin hepsi WebGL2'de yapılır.
10. Işık düzelince kalan yapaylığın çoğu **malzeme ve geometriden** gelir: düz cam, girintisiz pencere, tek tip cephe. Çizici bunu gizleyemez.

## 2. Bugünkü ışık hattı [K]
`gok.js` güneş/gök rengi → 128² gök küpü (karede bir yüz) → ışık hacmi (160×160×12, karede bir kat) → 2-4 gölge kademesi → ıslaksa düzlem aynası, araç için çevre küpü → ileri çizim (RGBA16F, alfada uzaklık, MSAA 0/2/4) → çözme → yarım çözünürlük AO → alan derinliği, parıltı, pozlama → `final.frag`: keskinleştirme, AO, parıltı, pozlama, `tonDenge`, AgX, renk işleme.
Sağlam olanlar: GGX + Smith, Fresnel, AgX katsayıları, parıltı eşiği, ışık hacmi fikri, teksele oturan gölge. Bunlara dokunma.

### Hatalar ve eksikler
| # | Yer | Bulgu | Etki |
|---|---|---|---|
| H1 | `light.glsl:23` `gk*2.3*(.5+.5*y)`, `:90` `*1.1` | Birimler π'yi zaten içeriyor (`gok.js:16`, `20/π`); yatay yüzey için beklenen çarpan ~1, uygulanan **2,53** | Güneş/gök oranı çöker, gölge dolar |
| H2 | `light.glsl:23` `v.rgb*(2.6-y)` | `hacim.frag:12` tam küre ortalaması yazar. Alt yarıküre tekdüze varsayılırsa duvar çarpanı 1, tavan 2 olmalı; uygulanan (×1,1 ile) 2,9 ve 4,0. Ayrıca `hacim.frag:11` 1,25 "ikinci sekme" ekler | Sekme ışığı duvarları düzleştirir |
| H3 | `gok.js:15-16` `acik` × `light.glsl:13` `bulutGolge` | `parcali` havada güneş her yerde 0,57 ile çarpılır, bulut altında bir daha 0,30 ile. Bulut aralığında güneş tam olmalı | Varsayılan hava hep soluk |
| H4 | `final.frag:15-24` `tonDenge`, varsayılan 1 (`renderer.js:130`) | Gölgeye +%46 kazanç, 0,8 üstüne sıkıştırma; ardından AgX **bir daha** sıkıştırır | 0,01 → 0,138 yerine 0,104; 4 → 0,92 yerine 0,95 [Ö, formülden] |
| H5 | `pozlama.frag:3`, `final.frag:66` `*1.42` | Hedef `pozK` 0,28, sonra ×1,42 = 0,40. Orta gri 0,18'e göre ~1,1 durak yukarıda; AgX çıktısı ~0,6 | Her saat aynı orta-açık parlaklık |
| H6 | `pozlama.frag:2` | 8×8 nokta, gök dahil, uç değer atılmıyor | Gök kadraja girince sokak kararır/titrer |
| H7 | `final.frag:57` | AO bütün renge çarpılır: güneş, yansıma, ışıyan tabela, sis | Güneşli yerde kir, gölgede yetersizlik |
| H8 | `ao.frag:5`, `final.frag:57` | 9 örnek, 4 örnekli ortalama; derinliğe bakan süzme yok. Derinlik, MSAA çözümünde kenarda ortalanmış alfadan | Kenarda hale, gren |
| H9 | `light.glsl:14` | 4 örnek, sabit teksel yarıçapı. `high`: kademe tekseli **1,4 / 4,2 / 11,9 / 32,7 cm** [Ö, formülden]. Güneşin gerçek yarı gölgesi ≈ engel uzaklığı × 0,0093 (10 m'de 9 cm) | Yakında fazla keskin, uzakta fazla bulanık; kademe değişince yumuşaklık atlar |
| H10 | `sehirciz.js:59` | Kişi gölgesi yalnız 2, araç gölgesi 3 kademede | `mid`te 60 m ötede yaya gölgesiz |
| H11 | `light.glsl:45-47`, `renderer.js:79` | Araç altı **iki küre**. Ölçülen taksi: yarıçap 0,95, yükseklik 0,87 m. Araç kenarında ortam yalnız ~%30-45 azalır; `sehir.frag` `alt` çarpanı eşiğine (0,05) hiç inmez. 12 küre bütçesini iki yaya tek başına yarılıyor | **Araç havada** |
| H12 | `light.glsl:20,23`, `gok.js:17` | Ufuk rengi 6 yönün ortalaması; yön bilgisi atılıyor | Gölgedeki cepheler birbirinin aynı |
| H13 | `light.glsl:95` `min(il*.9+.15,1.)` | Yansıma, yüzey **parlaklığıyla** kısılıyor; görünürlük değil. Hacimdeki `v.a` kullanılmalı | Saat değişince yansıma gücü kayar |
| H14 | `sehirciz.js:21` | Gök küpünün mip'leri kutu ortalaması, GGX süzmesi değil; küpte şehir yok | Pürüzlü yüzey yanlış, cam "sütlü" |
| H15 | `isikhacmi.js:9` | Ağaç yalnız renk yazar, yükseklik yazmaz | Ağaç altı kararmaz |

**Suçlu olmayanlar.** Sis: `parcali` yoğunluğu 0,0005; 100 m'de ~%5 [Ö, formülden]; yakın sokağın solukluğunu açıklamaz. Eğri seçimi: AgX yumuşaktır ama sorun ona giren ışık.

### Güneş / gök oranı [Ö, `gok.js` çalıştırılarak, yatay yüzey]
| Hava, saat | Motorun kendi göğüne göre | Uygulanan |
|---|---|---|
| açık 12:36 | 10,3 | 4,1 |
| açık 17:48 | 4,0 | 1,6 |
| parçalı 9:00 | 3,1 | 1,2 |
| **parçalı 17:48 (`s_2`)** | **1,9** | **0,75**: gök güneşten güçlü |

Dürüst sınır: gök tek saçılmalıdır (`atmosfer.glsl:1`), gerçekten biraz karanlık çıkar. Açık öğlede gerçek oran kabaca 5-6 [T]. Yani 2,3 büsbütün keyfî değil; hedef çarpan 1,0 değil **~1,5**.

### Deneme [Ö]
Depoya dokunmadan `game.js` ağdan geçerken yamalandı; aynı kamera, 1280×720, `high`. EV = %95/%5 doğrusal parlaklık oranı.
| Hâl | Üst kamera 17:48 parçalı | Sokak 9:30 parçalı | Sokak 17:48 açık |
|---|---|---|---|
| Eski ayar | 2,13 EV, doygunluk 0,12 | 2,14, 0,14 | 2,65, 0,21 |
| **H1+H2+H3+H4 düzeltmesi, renk işleme yok** | **2,92**, 0,14 | **2,70**, 0,15 | **3,58**, 0,23 |
| Aynısı + hafif renk (0,35/0,10/0,4) | 3,48, 0,18 | 3,24, 0,18 | 4,28, 0,29 |
| Depodaki yeni `gorunum()` (renk + ortam kısma) | 3,38, 0,19 | 3,31, 0,20 | 4,29, 0,32 |

- `gorunum()` sayıca aynı yere varıyor ama hatayı renkle örtüyor. Düzeltmeyle **birlikte** kullanılırsa ortam iki kez kısılır: H1 düzelince `ortam` [1,1,1]'e, `renk` yarıya inmeli.
- EV aralığı güzellik ölçüsü değildir. Gözle: tuğla, tente ve taksi belirgin iyileşti; yol ve cam hâlâ düz, taksinin altı hâlâ boş.
- Kareler: `/tmp/gh_deney/hepsi2.jpg` (sol eski, sağ düzeltilmiş), `a_son.png`.

## 3. Depolar
Lisanslar dosyasından, tarihler son işlemeden. Hiçbirinin kodu çalıştırılmadı.

**PlayCanvas** · MIT · 25.12.2026 · en doğrudan kaynak, GLSL ES 3.0
- `src/extras/effects/taa/glsl/resolve-ps.js`: derinlikten yeniden izdüşüm, 3×3 komşu kırpma, `TAA_UPSCALE` ile düşük çözünürlükten biriktirme. Hız tamponu istemez. **TAA için bunu al.** Uyarlama: derinlik bizde alfada (`vD`) hazır; izdüşüme titreşim ve önceki `vp` eklenir. Hareketli araç ve yaya yalnız kırpmayla korunur, hafif iz bırakabilir.
- `effects/ssao/glsl/ssao-ps.js`: Filament SAO'nun WebGL karşılığı; `snapToDepthTexelCenter` yarım çözünürlük bantlanmasını çözer. `passes/render-pass-depth-aware-blur.js` H8'in çaresi.
- `render-passes/`: `SSAOTYPE_LIGHTING` AO'yu ön derinlik geçişiyle ışığa uygular (H7).
- `effects/auto-exposure/`: `auto-exposure-metering.js` histogramın iki ucunu atar; `glsl/histogram-ps.js` hesaplama gölgelendiricisi istemez (H6).
- `chunks/lit/frag/lighting/shadowPCSS.js`: Vogel diski ve engel arama; 16+16 örnek telefona ağır.

**Filament** · Apache-2.0 · 23.12.2026 · mobil doğruluk ölçütü
- `shaders/src/surface_light_indirect.fs` `Irradiance_SphericalHarmonics`: göğün yönlü ortamı (H12). 9 vektör, UBO'ya sığar.
- `surface_ambient_occlusion.fs` `SpecularAO_Lagarde`: bizde zaten var (`light.glsl:91`); eksik olan girdinin görünürlük olması (H13). `multiBounce*`: açık yüzeyde AO'nun fazla kararmasını önler.
- `filament/src/materials/ssao/ssct.fs`: baskın ışık için ekran uzayı koni izleme; temas gölgesinin en iyi kaynağı. `gtaoImpl.fs`: ufuk tabanlı GTAO, tam sayı bit maskeli seçenek WebGL2'de derlenebilir; yalnız masaüstü.
- `materials/sgsr/`, `materials/fsr/ffx_fsr1_mobile.fs`: `textureGather` yerine geçen `filament_textureGatherFetch` (`common_graphics.fs`) ile.

**Snapdragon GSR** · BSD-3 · 16.10.2025
- `sgsr/v1/include/glsl/sgsr1_shader_mobile.frag`: tek geçiş. **Olduğu gibi WebGL2'de çalışmaz**: `textureGather` ES 3.1'dir. Filament'in dört `texelFetch` karşılığı gerekir; yayımlanan hız o zaman geçerli olmaz.
- Üreticinin sayıları (gather'lı, yerel): v1 SD 8 Gen 2'de 0,29 ms; v2 iki geçişli **parça** sürümü SD 8 Gen 3'te 2 katta 0,91 ms, hesaplama sürümü 1,80 ms. Yani Adreno'da zamansal yükseltme için WebGPU şart değil.
- `sgsr/v2/.../glsl_2_pass_fs`: `sgsr2_convert.fs` gather ve hız dokusu ister; PlayCanvas yolu bize daha yakın.

**three.js** · MIT · 24.12.2026
- `examples/jsm/lighting/LightProbeGridWebGL.js` ve `lightprobes_pars_fragment.glsl.js`: açılışta pişen L2 SH sonda ızgarası, tek 3B atlas, CPU'ya geri okuma yok. Işık hacmimizin yönlü hâli için birebir örnek; piksel başına 7 örnek, telefonda L1'e indirilmeli.
- `tsl/display/` altındaki `GTAONode`, `TRAANode`, `TAAUNode`, `SSSNode`, `FSR1Node`: TSL düğümleri; kopyalanmaz, yöntem okunur. `SSSNode` da temas gölgesini ≤1 m ile sınırlamayı öğütlüyor.

**Babylon.js** · Apache-2.0 · 26.12.2026
- `Lights/Clustered/clusteredLightContainer.pure.ts`: WebGL2'de ışık maskesini toplamalı kayan nokta karışımıyla kuruyor; telefonda kesinlik sorunu yüzünden küme boyunu düşürüyor. Uyarı niteliğinde. `taa.fragment.fx` PlayCanvas'tan basit.

**N8AO** · CC0 · 17.12.2026: `src/EffectShader.js`, `PoissionBlur.js`, `DepthDownSample.js`. GLSL, serbestçe alınır. Yarım çözünürlükte 2-4 kat hız kendi iddiası.
**Godot** · MIT · 22.12.2026: `drivers/gles3/shaders/effects/post.glsl` AO'yu son geçişin içinde 2 örneğe kadar indiren kademeler sunuyor; `low` için iyi fikir. SDFGI, SSIL hesaplama ister.
**Wicked** · MIT · 25.12.2026: `ddgi_*CS.hlsl`, `ssgiCS.hlsl`, `ssr_*CS.hlsl`, `luminancePass2CS.hlsl` hep hesaplama, dalga işlemi ve yazılabilir tampon ister; WebGL2'ye taşınmaz.
**realism-effects** · MIT · 03.02.2024: SSGI için çok hedefli G-tampon ve gürültü giderme zinciri. Yaklaşık üç yıldır durgun, telefona ağır. Alınmaz.
**three-gpu-pathtracer** · MIT · 26.12.2026: yalnız doğru kare üretip karşılaştırmak için; bizde Cycles bunu zaten yapar.

## 4. Sıralı tablo
Telefon maliyeti sütununun tamamı [T].
| # | İş | Kazanç | Yük | Telefon | WebGL2/Adreno | Risk |
|---|---|---|---|---|---|---|
| 1 | Işık oranı: H1-H5 | Çok yüksek | 1 gün | 0 | Evet | Bütün saat ve havalar yeniden ayarlanır; Nitro etkilenir |
| 2 | Araç/yaya temas gölgesi: H11 | Çok yüksek | 1 gün | ~0 | Evet | Yokuşta hizalama |
| 3 | Gök SH ortamı, yansıma görünürlüğü: H12, H13 | Yüksek | 1-2 gün | ~0 | Evet | Düşük |
| 4 | AO yalnız ortama, derinlik duyarlı süzme: H7, H8 | Orta-yüksek | 2 gün | 0,3-0,6 ms | Evet | Önceki karenin AO'su kullanılırsa iz |
| 5 | Metre tabanlı yarı gölge: H9 | Orta-yüksek | 1-2 gün | 0,2-0,5 ms | Evet | Gren; TAA yokken 8 örnek |
| 6 | Bakış uzayı temas gölgesi (≤0,5 m, 8 adım) | Orta | 1-2 gün | 0,3-0,6 ms | Evet | Ekran kenarı |
| 7 | Uçları atan pozlama: H6 | Orta | yarım gün | ~0 | Evet | Düşük |
| 8 | Gök küpüne GGX süzme, kaba şehir silueti: H14 | Orta | 1-2 gün | karede bir yüz | Evet | Düşük |
| 9 | SGSR1 (gather'sız) | Orta (hız) | 1 gün | kazandırır | Evet, uyarlamayla | İnce yazıda kenar |
| 10 | TAA + yükseltme | Yüksek (hareketli, yaprak) | 4-6 gün | 0,8-1,5 ms; MSAA kalkarsa kısmen geri gelir | Evet | Hayalet, bulanıklık |
| 11 | L1 yönlü ışık hacmi | Orta | 3 gün | 2-3 ek 3B örnek | Evet | 16 doku sınırı: `sehir.frag` bugün 13 kullanıyor |
| 12 | GTAO | Orta | 2 gün | 1 ms+ | Masaüstü | 4. iş yeterliyse gereksiz |
| 13 | SSR | Düşük-orta | 4 gün | 1,5 ms+ | Masaüstü | Düzlem aynası var |
| 14 | Kümelenmiş ışık | Gece orta | 5 gün | ? | Kısmen | Lamba haritası yetiyor |

## 5. İlk üç iş
**İş 1: ışık bütçesi**
1. `light.glsl:23`: `2.3` → `1.5`; `(2.6-1.*y)` → `(1.5-.75*y)` (denenen değerler). `:36` ağaç yolundaki `1.1` ile `sehir.frag` cam ve perde katsayılarını (`uYukari*.32`, `*.40`) aynı oranda gözden geçir.
2. `gok.js:15`: bulut aralığında güneş tam: `acik = 1 - clamp((bulut-.6)/.35,0,1)*.95`. Bulut gölgesi tek kaynak kalır; `kapali` ve `yagmur` değişmez.
3. `renderer.js:130`: `tonDenge` varsayılanı şehirde 0. `gorunum()` içinde `ortam` → [1,1,1], `renk` → yaklaşık [.25,.10,.35].
4. `pozK` 0,28 → 0,20 dene. Hafif renkle birlikte denendi, fark küçüktü; ayrı ölçülmedi. Üs 0,72 ve hedef çarpanı farkın bir kısmını yutar.
5. Kabul: 9:30, 12:30, 17:48 ve gece × açık/parçalı/kapalı; aynı kamera, eski-yeni yan yana. Saf siyah ve patlak oranı %1'in altında, parçalı gün ışığında EV ≥ 2,7. Nitro kareleri de yeniden çekilsin.

**İş 2: yere basma**
1. `renderer.js:79` `blobs`: araçlar kürelerden çıkarılsın; 12 küre yayalara kalsın.
2. Her araç modeli için Blender'da bir kez 64×128 tek kanallı "alt karartma" dokusu pişir (zemindeki gök görünürlüğü). `iz.vert/iz.frag` yolundan yere yatırılmış dörtgen olarak, **çarpma** karışımıyla çiz; araç yüksekliği arttıkça silinsin.
3. Ara çözüm doku olmadan: `light.glsl:41` `heroAO` zaten kutu karartmasıdır; en yakın 6 araca genelle.
4. Yaya için iki ayak küresi kalsın; `mid`te yaya gölgesi 3. kademeye de girsin.
5. Kabul: gölgede duran takside tekerlek arası asfalt, açık yolun ≤ %25'i parlaklıkta; kenardan 30 cm sonra ≥ %80.

**İş 3: gölgede yön**
1. `gok.js hesap()`: `gokRenk`i 32 yönde örnekle, L2 SH'ye izdüşür, kosinüsle katla. Kapalı hava grisini aynı yere kat. Saat değişmedikçe yeniden hesaplama.
2. `sehirciz.js:15,78`: `gokU` 128 kayan sayı ve dolu; 9 × vec4 ekle. `light.glsl:4` `Gok` bloğunu aynı sırayla büyüt.
3. `gokAmbY`: `gk` yerine `max(SH(n),0.)*v.a`; sekme terimi kalsın.
4. `light.glsl:95`: `min(il*.9+.15,1.)` yerine `v.a`'dan türeyen görünürlük; `gokAmbY` bunu dışarı versin.
5. Kabul: günbatımında gölgedeki doğu ve batı cephe arasında gözle görülür sıcak/soğuk farkı.

## 6. WebGPU
| Ortam | Durum | Kaynak |
|---|---|---|
| Android Chrome | 121'den beri; Android 12+, Qualcomm/ARM/Intel | [uygulama durumu](https://github.com/gpuweb/gpuweb/wiki/Implementation-Status) |
| Android WebView | MDN verisi `webview_android`i Chrome Android'in **aynası** sayıyor, ayrı ölçüm değil. ES 3.1 uyum kipi WebView 146'da. Uygulama kapatabilir, varsayılan açık | [MDN](https://github.com/mdn/browser-compat-data/blob/main/api/GPU.json), [uyum kipi](https://groups.google.com/a/chromium.org/g/blink-dev/c/N3RlLGCOTJ4), [Chrome 157-160](https://developer.chrome.com/blog/new-in-webgpu-157-160) |
| Vulkan 1.1'siz Android | Kullanıcıların %23'ü, uyum kipine düşer | aynı bildirim |
| Linux Chrome | Intel Gen12+ (144), NVIDIA 535+ Wayland (147); AMD "bayrak arkasında" | uygulama durumu |
| Bizim Electron 45.8.2 | Chromium 156 | [sürümler](https://releases.electronjs.org/releases.json) |

**[Ö]** Bu makinede (AMD RX 590, Wayland) Electron 45.8.2 **bayraksız** bağdaştırıcı döndürdü (`amd/gcn-4`); tablodaki "AMD bayrak arkasında" sözüyle uyuşmuyor. Yalnız `requestAdapter` denendi; aygıt açılmadı, çizim yapılmadı. X11 + ANGLE Vulkan bayraklarıyla ise bağdaştırıcı ve WebGL2 birlikte kayboldu. Hedef telefonun WebView'ı denenmedi.

- **Kazandırır:** hesaplama (GPU eleme, histogram, DDGI, parçacık), dolaylı çizim, `textureGather`, 16 örnekleyici darlığından daha esnek bağlama, 16 bit kesirli sayı (varsa).
- **Bozar:** bütün gölgelendiriciler WGSL'e çevrilir, iki çizici birlikte yaşar, `lib.mjs` ve GL hata yakalama yeniden yazılır. Yapaylığın nedeni olan H1-H15'in hiçbirini çözmez.
- **Aşamalar:** (0) `report()` içine bağdaştırıcı bilgisi ekle, gerçek telefonda gör. (1) `gl.*` çağrılarını `gl.js` arkasına topla, geçişleri girdi/çıktı tablosu yap. (2) Darboğaz CPU'da çizim hazırlığı çıkarsa tek bir işi (eleme) dene; WebGL2 ile WebGPU arasında doku paylaşımı kopya ister, melez kullanım pahalıdır [T]. (3) Tam çizici ancak hedef telefonların %80'inde ölçülmüş destekle.
`YOL-PLANI.md`deki "geçme" kararı doğru, değişmesin.

## 7. İki kare: `nitro.jpg` ve `s_2.png`
| | nitro.jpg | s_2.png |
|---|---|---|
| Parlaklık %5 / %50 / %95 [Ö] | 0,14 / 0,33 / 0,62 | 0,35 / 0,45 / 0,69 |
| Aralık, doygunluk [Ö] | 4,1 EV, 0,36 | **2,1 EV, 0,13** |

**Nitro iyi:** tek baskın sıcak ışık, koyu ön plan, derinlik katmanları, boyada yansıma, okunan siluet. İlk bakışta "oyun" gibi duruyor.
**Nitro kötü:** turuncu perde her malzemeyi aynı renge boyuyor, sağdaki cephe çamur; araçların altı burada da zayıf, ön plandaki mavi araç ıslak yola tam oturmuyor; ıslak yol gri ve dumanlı; ağaçlar kâğıt gibi; cepheler tekrar ediyor. Hız bulanıklığı ve renk, eksikleri saklıyor. Orta bütçeli mobil oyun düzeyi; Asphalt düzeyi değil.
**s_2 kötü:** en karanlık %5 bile 0,35, yani karede siyah yok; güneşin nereden geldiği anlaşılmıyor; sol cephe tek düz gri yüzey, pencereler yapıştırma; yaya ve ağaç yere basmıyor; boş yol karenin üçte birini kaplıyor. Mimari maket ön izlemesi gibi.
**s_2 iyi:** renkleri daha tarafsız, dükkân ve tabela okunuyor, gök inandırıcı. Temeli bozuk değil.
**Sonuç:** farkın çoğu ışık oranı, saat ve kadraj; motor aynı. Kareler aynı sahne olmadığından bu sayılar birebir karşılaştırma değildir. s_2'yi Nitro'nun turuncusuna boyamak yerine H1-H5 + yere basma yapılmalı.

## 8. Almayacaklarımız
- **SSGI, DDGI, yüzey öğeli GI:** hesaplama ya da ağır gürültü giderme ister; ışık hacmi işi görüyor.
- **SSR:** düzlem aynası yolda daha kararlı. Cam için küp yeterli.
- **FSR2, SGSR2 hesaplama sürümleri:** WebGL2'de çalışmaz. **FSR1:** iki geçiş; Adreno'da önce SGSR1.
- **VSM/EVSM:** ışık sızması, ek bulanıklaştırma ve bellek; Vogel PCF yeter.
- **LUT ile daha güçlü renk işleme:** ışık düzelmeden eklenirse hatayı gizler.
- **postprocessing / three.js bağımlılığı:** çizicimiz ayrı, yalnız GLSL alınır.

Açık kalan: bütün telefon süreleri; H9 ve H7 düzeltmeleri denenmedi, yalnız koddan çıkarıldı; hedef telefonda WebGPU bağdaştırıcısı.
