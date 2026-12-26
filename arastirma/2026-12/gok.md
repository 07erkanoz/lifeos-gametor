# Gökyüzü ve doğa olayları: kod incelemesi ve karar

Tarih: 26.12.2026. Önceki rapor `arastirma/gok-hava-su.md`; oradaki bilgi yinelenmedi. İşaretler: **[Ö]** bu incelemede ölçtüm (masaüstü, AMD Ellesmere / RX 470-590 ailesi). **[K]** kaynak kodunda okudum. **[T]** tahmin; telefonda hiçbir şey ölçülmedi.

## 1. Karar

1. **Asıl eksik bulut hacmi.** Bugünkü bulut düz bir gürültü tabakası. Bu, önceki raporun seçtiği 2,5B katmandır; kullanıcı onu yetersiz buluyor. O kararı değiştiriyorum.
2. **Yeni seçim: hacimsel bulut, ama ekrana değil göğe pişirilir.** Bulut yarım küre oktahedral dokuya (1024²) yürütülür, karede yalnız 1/64'ü yenilenir. Ekran tek doku okur.
3. Denedim: tam doku masaüstünde **6,2 ms**, yani 64 kareye bölününce hesapla **~0,1 ms/kare** [Ö]. Görüntü: `/tmp/gh/gokd/p2.jpg`; bugünkü gök: `/tmp/gh/gokd/hepsi2.jpg`.
4. **Öğle ufku yanlış renkte (sarı).** Neden sayısal bir hata; birkaç satırlık düzeltmesi var (2.1). İlk iş bu.
5. Atmosfer ardından Hillaire tablolarına geçer: çoklu saçılma ve gerçek ozon katmanı "mavi saati" getirir.
6. Kod kaynağı: **PlayCanvas `dynamic-sky`** (MIT, GLSL) ve **3DSceneRenderer `clouds.js`** (MIT, WebGL). İkisi de önceki raporda yoktu.
7. Fotoğraf gök (Poly Haven, CC0) sabit saatli oyunlarda kalır. Saat değişen dünyada iki fotoğrafı karıştırmak çift bulut gösterir; orada yalnız renk ölçütü olur.
8. Doğa olayları tek `Iklim` nesnesinden beslenir: yönlü rüzgâr, ıslaklık, kar, toz, şimşek listesi. Bugün rüzgârın yönü bile yok.
9. Olaylarda sıra: şimşek + doğru gecikme, çatı altı kuru + rüzgârlı yağmur, yer sisi, kar, kum fırtınası, yaprak, gökkuşağı, kuzey ışığı, duman, hortum.
10. Fırtına denizinde FFT telefona girmez; masaüstü "yüksek" seçeneği olur.

## 2. Bugünkü gök: ne zayıf, kanıtı ne

Kareleri `ornekler/sehir/public` derlemesinden kendim çektim (kamera 190 m, 9 saat/hava): `/tmp/gh/gokd/u0..u8.png`. `s_0..3.png` ve `docs/img` karelerinde gök binaların arasında kaldığı için kusurlar az görünüyor.

| Konu | Görülen | Koddaki neden |
|---|---|---|
| Ufuk rengi | Öğlen ufuk bej: `u0` pikseli 178,170,137 | `atmosfer.glsl`: 14 düz adım, adım içi sönüm hesaba katılmıyor (2.1) |
| Alacakaranlık | 19:36'da tepe gri (43,43,50), mavi saat yok | Çoklu saçılma `+.028` sabiti; ozon 25 km katmanı yerine Rayleigh yüksekliğine bağlı |
| Bulut biçimi | Tek yöne çekilmiş, bulanık lekeler; taban ve kule yok | `gok.frag` `bul()`: 2B, 256² gürültü, 4 okuma; yükseklik profili yok |
| Bulut ışığı | Kenar parlak, gövde düz; kendi gölgesi zayıf | Güneş yönünde 2 kaydırılmış 2B örnek; derinlik yok |
| Bulut ufku | Uzakta küçülüp sıralanmıyor | `r.xz/(r.y+.09)` düzlem yaklaşığı; yer eğriliği yok |
| Kapalı hava | Düz gri levha (134,137,140 → 139,141,145); birkaç beyaz delik | `mix(c,gri,BLT³·.92)` + tek eşik |
| Yağmurlu gök | Uzak yağmur perdesi, alçak yırtık bulut yok | Böyle bir terim yok |
| Güneş | Yarıçap ~0,45–0,63°, gerçeği 0,27° | `smoothstep(.99994,.99997)` |
| Ay | Yarıçap ~0,8–1,0°, gerçeği 0,26°; hep dolunay | `ay = -güneş`; evre ve yüzey dokusu yok |
| Yıldız | Hücre başına kare örnek, seyrek, Samanyolu yok | `floor(r*190)` + `step(.9965)` |
| Gece yeri | Tepeler gece karlı gibi parlıyor (`u6`) | Ay ışığı + `gorunum()` gece ortamı; albedo zaten açık |
| Gök/yer uyumu | Şehirde iyi: sis ve ortam ışığı aynı gökten | `gokSis` küpten okuyor; korunmalı |
| Sis | Yükseklikle çok yavaş azalıyor (250 m ölçek); vadi sisi yok | `exp(-(wp.y+uCam.y)*.004)` yolun tümlevi değil, tek noktanın değeri |
| Bulut gölgesi | Yerde yok | `gunesRenk` bütün dünyada tek sayıyla kısılıyor (`acik`) |
| Rüzgâr | Yön yok; bulut, yağmur ve ot ayrı ayrı oynuyor | `h.ruzgar` tek sayı; bulut `vec2(.0022,.0009)`, yağmur `1.2` sabit |
| Gök gürültüsü | Şimşekle uzaklığı bağsız | `gok.simsek?.()` hiç bağlanmamış; `sehirses.js` `gurle(Math.random())` |
| Kar | Hiç yok | `uHava.w` "kar" diye ayrılmış ama hep 0 yazılıyor |

Karşılaştırma: `docs/img/lokma-yuzey.jpg` (Poly Haven göğü) hedef niteliktir: üç boyutlu gövde, koyu düz taban, uzakta küçülen sıra.

### 2.1 Sarı ufkun nedeni ve düzeltmesi [Ö]

Hillaire denklemlerini bağımsız yazdım (`/tmp/gh/gokd/atm.mjs`) ve motorun işlevini adım adım karşılaştırdım (`duz.mjs`). Güneş 60°, ufkun 2° üstü, en parlak kanal 1:

| Hesap | R / G / B |
|---|---|
| `gok.frag` bugün (14 adım) | 0,95 / 1,00 / **0,71** |
| `gok.js` bugün (10 adım; ortam ve sis rengi) | 1,00 / 0,97 / **0,57** |
| Aynı kod, 64 adım | 0,79 / 0,98 / 1,00 |
| **Aynı kod, 14 adım, korunumlu tümlev** | **0,67 / 0,88 / 1,00** |
| Hillaire (çoklu saçılma) | 0,55 / 0,82 / 1,00 |

Neden: ufka bakan ışında bir adım ~80 km. Kod, adımın tüm sönümünü o adımın kendi ışığına uyguluyor ve mavi siliniyor. Düzeltme `atmosfer.glsl` ve `gok.js` içinde aynı anda yapılmalı:

```glsl
// bugün: odR += hr; odM += hm;  at = exp(-tau)
vec3 e = (BR+OZ*1.2)*hr + vec3(bm*1.1)*hm;                  // bu adımın sönümü (hr, hm zaten *ds)
vec3 at = exp(-((BR+OZ*1.2)*(odR+lR) + vec3(bm*1.1)*(odM+lM))) * (1.-exp(-e))/max(e,vec3(1e-6));
tR += at*hr; tM += at*hm;  odR += hr; odM += hm;            // birikim sonra; örnek noktası i+.5
```
`continue` olan (gölgede) adımda da `odR/odM` artmalı. Ek maliyet adım başına bir `exp`.

## 3. İncelenen kodlar

| Depo | Lisans (dosyadan) | Son itme | Değer |
|---|---|---|---|
| playcanvas/engine | MIT | 25.12.2026 | **Bulut, gök, pus; en temiz kaynak** |
| vladi21k/3DSceneRenderer | MIT | 20.10.2026 | **Sokaktan görünen kümülüs biçimi** |
| takram three-geospatial | MIT | 27.05.2026 | Zamana yayma, bulut gölge haritası |
| Token-Gremlin/natural-disasters | MIT | 31.08.2026 | WebGL2: şimşek, hortum, yağmur, FFT deniz |
| clayjohn/godot-volumetric-cloud-demo | MIT | 21.11.2023 | PlayCanvas bulutunun atası; sade |
| TokisanGames/Sky3D | MIT (Samanyolu görseli CC BY 4.0) | 19.12.2026 | Ay evresi, yıldız haritası, ucuz kümülüs |
| BabylonJS, sebh, webgpu-sky-atmosphere | Apache-2.0 / MIT / MIT | önceki raporda | Hillaire tabloları |
| alexandephilia/JakSim | MIT | 20.12.2026 | Tek rüzgâr saati, yerel yağmur hücreleri |
| directed-games/directed-desert | MIT | 20.12.2026 | Kum savrulması (TSL; elle çevrilir) |
| Vheissu/emerald-bayou | MIT | 24.11.2026 | Gökkuşağı |
| gamespice-platform/weather | MIT | 10.12.2026 | Tohumlu şimşek takvimi, ışığa duyarlılık |
| zees-games/natural-disasters | MIT | 24.12.2026 | Hortumun fizik alanı |
| achrefelouafi/ProceduralBuildingsThreeJS | MIT | 28.09.2026 | Kar kabuğu, ıslak yüzey |
| Lexpartizan/Godot_rain_shader | MIT | 28.06.2023 | Cephede akan damla, çatı maskesi |
| MonsterOne1/seasons-lake | MIT (kod) | 26.09.2026 | Kütüphanesiz WebGL2 kar/yaprak/yağmur parçacığı |

**PlayCanvas** `src/extras/effects/dynamic-sky/glsl/` [K]
- `clouds-ps.js` `dynamicSkyCloudsVolumetric`: yer eğriliğiyle katman kesişimi; boşlukta kaba adım, bulutta geri dönüp ince adım; 6 boş adımdan sonra yeniden kaba. Kalite 0 / 0,5 / 1 için 24 / 48 / 64 adım ve 1 / 2 / 4 ışık örneği.
- 3B gürültü `sampler2DArray` (64 biçim + 32 ayrıntı katmanı). `dynSkyHeightGradient` tür karıştırır (stratus → stratokümülüs → kümülüs).
- `haze-ps.js` `dynamicSkyHazeAmount`: üstel yükseklik sisinin yol tümlevi. **`gokSis` yerine doğrudan alınmalı.**
- `cloud-buffer-ps.js`: bulutu RGBA8'e aralık sıkıştırarak yazar; belleği yarılar.

**3DSceneRenderer** `src/env/clouds.js` [K]
- `cloudDensity`: eşik yükseklikle artar (`1-cov*sqrt(1-hf)`): düz taban, kubbe tepe. Aşındırma tabanda az, tepede çok. İki hücre boyu ve 30 km'lik bölge örtüsü tekrarı kırar.
- `cloudMarch`: tek saçılma + iki ucuz çoklu saçılma katı; 4 ışık örneği (60, 200, 480, 1000 m). `sky.js` ayrıca 2B tüy bulut katmanı çizer (A kanalı 1:8 uzatılmış lif).
- Bulutu "sonsuzda" sayar, geçmişi yalnız kamera dönüşüyle taşır. Bizim pişirme fikrini haklı kılan gözlem bu.

**takram** `packages/clouds/src/` [K]
- `cloudsResolve.frag`: 4×4 Bayer, karede piksellerin 1/16'sı, gerisi hız vektörüyle geçmişten + varyans kırpma. En düşük ayarda bile 200 adım sınırı. README: iPhone 13, 780×1326, Low → 36–53 kare/sn. **Ekran uzayında bu yol telefonda bize uymaz.**
- `shadow.frag`: güneşten bulut derinliği haritası. Bizde tek 256² bulut gölgesi yeter (4. bölüm).

**natural-disasters (ABYSSAL)** [K]
- `Clouds.js`: 128³ + 32³ gürültü, 4×4 zamana yayma. En düşük ayarda 34 adım ve TAA zorunlu; bizde TAA yok, alınmaz. Ama `weatherAt`'ın taban yüksekliği kaydırması kapalı havayı düz levha olmaktan çıkarır: **alınacak fikir**.
- Şimşek, hortum ve yağmur 5. bölümde.

**Godot**: motorun gök geçişi yarım/çeyrek çözünürlük ve küp geçişi sunar (`AT_HALF_RES_PASS`, `AT_CUBEMAP_PASS`; bulut demosu kullanıyor) [K]. Sky3D README'si kümülüsü 1,3–1,5 ms veriyor ama GPU'yu yazmıyor; 10 adımlı 2B/3B gürültüdür.

**Fotoğraf gök** [Ö, Poly Haven API]: 1.087 HDRI'nin 59'u "puresky", tümü CC0, en az 16k. 4k dosya 20,7 MB, 16k 262 MB (kloofendal_48d). `qwantani_*` dizisi aynı yerin şafak, sabah, öğle, akşamüstü, gün batımı, alacakaranlık ve gece halini veriyor; çoğu bulutsuz. İki kullanım:
- Sabit saatli tür: bugünkü `gok=dict(resim, dilim)` yolu, değişmeden.
- Gün döngüsü: iki fotoğraf arasında çapraz geçiş yalnız **bulutsuz** dizide temiz olur. Bulutlu iki karede bulutlar üst üste biner, güneş de sıçrar. Bu yüzden hacimsel bulut + `qwantani` renkleriyle ayar öneriyorum.

## 4. Telefonda gerçekçi seçim

### 4.1 Neden göğe pişirme
Yerdeki oyuncu için bulut 1.400 m+ yukarıda; birkaç metrelik hareket paralaks yaratmaz. Çözünürlük ve kare hızı ekrandan bağımsızlaşır, TAA gerekmez, aynı doku yansımaya, suya ve sise girer.

| Yol | Telefon | Not |
|---|---|---|
| Ekran uzayı yürütme + geçmiş | Hayır | Hız tamponu ve TAA ister; dönüşte iz bırakır |
| Küp doku, yüz yüz | Olur | Bugünkü 128² küp çok yumuşak; alt yarı boşa gider |
| **Yarım küre oktahedral, karo karo** | **Seç** | Tek doku, tüm pikseller gökte, `atan` yok |
| 6 yönlü ışıklı bulut kartı | Düşük kademe | Blender'da pişer; hattımıza uygun, biçim sabit |
| 2B tüy bulut | Her kademe | Yüksek katman için hacim gerekmez |

### 4.2 Deneme [Ö]
`/tmp/gh/gokd/proto.html`: kendi yazdığım WebGL2 denemesi. 96³ gürültü, ışık için 3 örnek, atmosfer texel başına yeniden hesaplanıyor (tablo yok; gerçek uyarlama daha ucuz olmalı).

| Doku | Adım | Tam pişirme | 64 karoda kare başı (hesap) |
|---|---|---|---|
| 1024² | 48 | 6,2 ms | 0,10 ms |
| 1024² | 24 | 4,9 ms | 0,08 ms |
| 512² | 24 | 1,5 ms | 0,02 ms |

- 512² / 24 adımda kenarlar nokta nokta; 1024² / 48 temiz. Görüntüler 4 titreşimli geçişin ortalaması: gerçek düzende tam netlik ~4 turda (4 sn) oluşur, ilk tur daha taneli olur.
- Karoya bölmeyi ayrıca denemedim; 0,10 ms basit bölmedir, karo değiştirme bedeli hariç.
- Bugünkü `gok.frag` 720p'de ~0,07–0,09 ms. Rastgele dokuyla kaba ölçüm; yine de göğe bugün neredeyse hiç bütçe harcanmadığını gösteriyor.
- Kusur: kapalı hava ayarı (`p.jpg`, sol alt) bozuk; taban kaydırma ve stratus profili gerekir.

### 4.3 Önerilen kademeler [T]

| | Düşük | Orta | Yüksek (Adreno 8xx) | Masaüstü |
|---|---|---|---|---|
| Doku | 512², 6 yönlü kart ya da 24 adım | 768² | 1024² | 2048² |
| Adım / ışık örneği | 24 / 1 | 32 / 2 | 48 / 3 | 64 / 4 |
| Karo / tam tur | 64 / 2 sn (30 kare) | 64 / 1 sn | 64 / 1 sn | 16 |
| Bellek (2 × RGBA8 + 64³ gürültü) | 3 MB | 5,6 MB | 9,4 MB | 34 MB |
| Beklenen kare bedeli | <0,3 ms | 0,2–0,5 ms | 0,2–0,6 ms | <0,5 ms |

- **Kayma**: tur bitene dek eski doku, bulut düzleminde rüzgâr ve kamera yer değişimi kadar kaydırılarak okunur. Bitince iki doku 0,5 sn'de harmanlanır.
- **Sıçrama** (saat atlama, şimşek): çakış dokuyu yeniletmez. Dördüncü kanalda geçirgenlik var; şimşek ışığı ekranda `(1-T)*yakınlık*flaş` diye eklenir.
- **Okuma**: 4 örnekli bikübik (denemede var). 1024²'de ufuk boyunca ~0,09°/texel, dikeyde ~0,18°; 1080p'de dikey yumuşaklık kalır.
- **Bulut gölgesi**: aynı yoğunluktan 256² R8, 12 km alan, bulut kaydıkça ofset. Yüzeyde tek okuma. `gunesRenk` içindeki `acik` çarpanı o zaman kaldırılmalı, yoksa iki kez kararır.
- **Atmosfer**: geçirgenlik 256×64 ve çoklu saçılma 32² derlemede; gök görünümü 128×64 güneş 0,25° dönünce. Boyutların gerekçesi önceki raporda.
- **Sınır**: buluta giren uçuş oyunu bu yolla olmaz. Drone yüksekliği (≤300 m) sorun değil [T].

## 5. Doğa olayları

| Olay | Ucuz çizim | Kod / dosya | Telefon [T] |
|---|---|---|---|
| Yağmur | Bugünkü çizgi kutusu + rüzgâr eğimi + yavaş "perde" gürültüsü; uzakta 2 kayan katman | ABYSSAL `Precipitation.js`: genişlik 1 pikselin altına inmez, saydamlık o oranda düşer (bizde benzeri var); `curtain` yeni | +0,2 ms |
| Çatı altı | 256² tepeden derinlik; damla, ıslaklık ve kar ortak kullanır | Önceki rapor 6.1; Lexpartizan `roof_depth.shader` | ~0 |
| Birikinti, halka | Var (`sehir.frag` `halka`). Ortak 256² dokuya alınır; ıslanma hızlı, birikinti geç kurur | Önceki rapor 6.3 | Kazanç |
| Cam damlası | 128² RG kırılma dokusu, 20–40 dörtgen; araç camında silecek maskesi | Kendimiz. codrops/RainEffect alınamaz | 0,1 ms |
| Kar birikmesi | Yüzeyde `n.y` + gürültü + açıklık → beyaz albedo; yakında ince kabuk | ProceduralBuildings `snowAccum.ts` (kabuk geometriyi ikinci kez çizer: yalnız masaüstü) | 0,1 ms |
| Kar izi | 256² kayan hedef, yalnız oyuncu çevresi | Kendimiz | 0,1 ms |
| Rüzgâr | Tek 128² "esinti" dokusu, dünya xz, rüzgârla kayar | JakSim `stepWindClock`: hız değişince sıçramasın diye **evre biriktirir**, zamanı hızla çarpmaz | 1 köşe okuması |
| Bez, tente | Aynı alan + kenar sabitleme ağırlığı (köşe alfası) | Kendimiz | ~0 |
| Şimşek | Orta nokta kaydırmalı çatal, örneklenmiş şerit; 1–3 darbe | ABYSSAL `Lightning.js` `_grow`, `strike` (2.048 parça; bize 200 yeter) | ~0 |
| Gök gürültüsü | `uzaklık/343` sn; çakış ve ses aynı kayıttan | gamespice `gs_weather_schedule.gd`: tohum + zamandan saf işlev; kayıt/geri sarma tutarlı | 0 |
| Kum fırtınası | Yaklaşan duvar: 8–12 yumuşak dev kart + sis rengi/yoğunluğu geçişi; yerde akan ince kum | directed-desert `dune-wind.js`: tepeden savrulma ve zemin akıntısı | 0,5–1 ms (saydam dolgu) |
| Hortum | Tek kutuda 24–32 adım yürütme, yarım çözünürlük; düşükte dönen koni ağı | ABYSSAL `Waterspout.js` (`axisAt`, `radiusAt`); fizik `gs_disaster_tornado.gd` `flow_at` | 0,5–1,5 ms |
| Gökkuşağı | Göğe iki yay: ~40–42,5° ve ~50–53,5°, ikincide renk ters; arası hafif koyu | emerald-bayou `src/sky.js` 301–317. Koşul: yağmur + güneş görünür + yükseklik <42° | ~0 |
| Kuzey ışığı | Gök dokusuna gece 12–16 katman perde; ekran bedeli yok | Lisansı uygun, okunmuş kod bulamadım: kendimiz | ~0 |
| Yer sisi | Yol tümlevli yükseklik sisi + su/vadi çevresinde yatay kartlar, derinlikle yumuşar | PlayCanvas `haze-ps.js` | 0,1–0,3 ms |
| Uçuşan yaprak | 100–200 örnek; köşede kapalı biçim, rüzgâr alanından; yere inince solar | seasons-lake `lake.js` parçacık bölümü. Serenity'ninki JS'te 35 yaprak: almıyoruz | ~0 |
| Orman yangını | Seyrek ızgarada yayılma (rüzgâr yönü, yakıt, ıslaklık); alev kartı + 6 yönlü ışıklı duman + kor; sönen ağaç kömür dokusu | Yayılma için uygun depo bulamadım: kendimiz. Uzak duman bulut dokusuna sütun olarak | 0,5–1 ms |
| Fırtına denizi | Gerstner genliği ve yönü rüzgârdan; köpük eşiği; tepe serpintisi | Masaüstü: ABYSSAL `OceanFFT.js` (parça gölgelendiricili, WebGL2). GodotOceanWaves compute ister | Gerstner ~0 |

Yangın, kum duvarı ve hortum aynı anda açılmamalı: üçü de saydam dolgudur, telefonda asıl risk budur.

### 5.1 Tek hava verisi: `Iklim`

`Gok` korunur, içine alınır; eski `gok.hava('yagmur')` çalışmaya devam eder.

```js
const iklim = new Iklim({ saat: 9, enlem: 40, tohum: 7, iklimTuru: 'iliman', gunDakika: 24 });   // 'col' | 'karli' | 'tropik'
iklim.gecis('firtina', 40);                       // 40 sn'de; bulut önce, yağmur sonra, ıslaklık en son
iklim.olay('hortum', { p: [120, -300], yon: .6, sure: 75 });  // kumFirtinasi | yangin | gokkusagi | kuzeyIsigi
iklim.takvim([[6, 'sisli'], [9, 'parcali'], [15, 'firtina'], [17, 'yagmursonu']]);
iklim.adim(dt, goz);
iklim.ruzgarda(x, z, y);   // [vx, vz], m/sn: ses, araç, parçacık, yangın, hortum hepsi buradan
iklim.on('simsek', ({ p, uzaklik, guc, t }) => ses.gurle(uzaklik, guc));
```

| Alan | Birim | Kim okur |
|---|---|---|
| `bulut, bulutTur, bulutTaban, tuyBulut` | 0–1, 0–1, m, 0–1 | bulut dokusu, bulut gölgesi |
| `pus, sis, sisYuk, sisTaban, toz, tozRenk` | -, 1/m, m, m, 0–1, rgb | atmosfer, `gokSis` |
| `ruzgar [x,z], esinti, evre` | m/sn, 0–1, birikmiş yol | bulut, yağmur, ot, ağaç, bez, dalga, ses |
| `yagmur, kar` | 0–1,6 | parçacık, ses, yaya davranışı |
| `islak, birikinti, karOrtu` | 0–1, **yavaş** | yüzey, yol tutuşu (`v.wet` zaten var), adım sesi |
| `simsek[]` | konum, an, güç | gök, bulut, ses |
| `sicaklik` | °C | yağmur/kar seçimi, donma |

GPU tarafı: tek UBO bloğu `uIklim[6]`. Bugünkü `uHava` (bulut, ıslak, zaman, kar) ilk satırı olur. `sicaklik < 1` iken yağmur kendiliğinden kara döner. `gorunum()` pozlama ayarı aynı veriden türemeye devam eder.
Erişilebilirlik: `flas: 0..1` ayarı; saniyede en çok 3 çakış (gamespice'ın uyguladığı sınır).

## 6. Ses (kısa)

- `sehirses.js` `gurle(uz)` zaten var; tek eksik gerçek uzaklık. `gecikme = d/343`, süzgeç `700·exp(-d/1200)+90 Hz`, kuyruk `1,5 + d/900` sn [T].
- Rüzgâr: `iklim.ruzgarda(oyuncu)` → gürlük ve bant; ağaç yakınsa hışırtı, tel/direk yakınsa ıslık.
- Yağmur: çatı altında (aynı derinlik haritasının CPU karşılığı ya da `world.top`) 900 Hz alçak geçiren + çatıya vuran damla.
- Kar: ortam sesini kıs, adım sesini gıcırtıya çevir. Kum: 1–3 kHz bant gürültüsü, esintiyle. Yangın: çıtırtı + 80 Hz uğultu. Hepsi sentezle olur; yeni ses dosyası gerekmez.

## 7. Sıralama

| # | İş | Görünen kazanç | İş yükü [T] | Telefon | Risk |
|---|---|---|---|---|---|
| 1 | Korunumlu tümlev, güneş/ay boyu, yol tümlevli sis | Yüksek | Çok küçük | ~0 | Öteki oyunların rengi değişir; kare karşılaştır |
| 2 | Pişmiş hacimsel bulut + tüy bulut | **Çok yüksek** | Orta | 0,2–0,6 ms | Kapalı hava biçimi, tur dikişi |
| 3 | `Iklim` + yönlü rüzgâr alanı | Yüksek | Orta | ~0 | Çok dosyaya dokunur |
| 4 | Çatal şimşek + doğru gürültü | Yüksek | Küçük | ~0 | Işık duyarlılığı |
| 5 | Bulut gölgesi | Yüksek | Küçük | ~0,1 ms | Çift kararma |
| 6 | Hillaire tabloları | Orta-yüksek (alacakaranlık) | Orta | ~0,1 ms | Pozlama yeniden ayarlanır |
| 7 | Tepeden derinlik: kuru saçak, kar örtüsü | Yüksek | Orta | ~0,1 ms | Doku birimi sınırı (16) |
| 8 | Yer sisi, yaprak, gökkuşağı, kuzey ışığı, ay evresi | Orta | Küçük | ~0,3 ms | - |
| 9 | Kum fırtınası | Çöl için çok yüksek | Orta | 0,5–1 ms | Dolgu |
| 10 | Yangın/duman, hortum | Oyuna bağlı | Büyük | 0,5–1,5 ms | Dolgu |
| 11 | Masaüstü FFT fırtına denizi | Orta | Büyük | Yok | Bakım |

## 8. İlk üç iş

**A. Renk düzeltmesi.** (1) `atmosfer.glsl` + `gok.js` `gokRenk`: 2.1'deki değişiklik ikisinde birden. (2) `motor/test/atmosfer.test.mjs`: "güneş 60°, 2° yükseklikte B ≥ R" sınaması. (3) `gok.frag`: güneş `smoothstep(.999985,.999991)`, ay aynı boyda + küre normaliyle evre. (4) `light.glsl` `gokSis`: PlayCanvas yol tümlevi, `sisYuk` ile. (5) `cek2.mjs` ile 9 kareyi önce/sonra karşılaştır; nitro da çekilsin.

**B. Bulut dokusu.** (1) `motor/js/bulut.js`: 64³ gürültü (`TEXTURE_3D`, `isikhacmi.js`'teki gibi katman katman), iki 1024² oktahedral hedef, `scissor` ile 128² karo, Bayer sırası. (2) `shaders/bulut.frag`: PlayCanvas yürüyüşü + 3DSceneRenderer biçimi + ABYSSAL taban kaydırması; MIT bildirimleri dosya başında. (3) `gok.frag`: `bulutlar()` yerine bikübik okuma, kaydırma ve şimşek terimi; `KUP` dalı aynı dokudan. (4) Önce açık/parçalı, sonra kapalı/fırtına ayarı. (5) **Telefonda `EXT_disjoint_timer_query_webgl2` ile ölç**; 0,8 ms'yi aşarsa 768² / 32 adım.

**C. `Iklim` çekirdeği.** (1) `motor/js/iklim.js`: 5.1'deki alanlar, evre birikimi, tohumlu şimşek listesi; `Gok`'u sarar. (2) `fx.vert` tür 1: sabit `1.2` yerine rüzgâr; `ot.vert`, `sehir.vert` ağaç: ortak esinti dokusu. (3) `shaders/simsek.vert/.frag`: ~200 parçalı şerit. (4) `sehirses.js:29`: `gurle(Math.random())` yerine olaydaki uzaklık. (5) Sınama: aynı tohum + aynı zaman = aynı şimşek; hız değişince evre sıçramaz.

## 9. Almayacaklarımız

- **Ekran uzayı hacimsel bulut** (takram, ABYSSAL): telefonda pahalı, TAA ister.
- **Preetham gök** (three.js, PlayCanvas): bizimkinden geri. **dragon-tiger-hill**: AGPL-3.0. **codrops/RainEffect**: yeniden dağıtım yasak. **MisterPrada/tornado**, **ShivankXD/wall-cloud**, **three-volumetric-clouds**: lisans yok. **OtanoStudio/stylized-tornado**: GPL-3.0. Hepsi yalnız fikir.
- **Shadertoy kuzey ışığı/yağmur kodları**: siteye özgü varsayılan lisans ticari olmayan türdendir; her birinin başlığına bakılmadan alınmaz.

## 10. Doğrulanmayanlar

- Telefonda hiçbir süre ölçülmedi; 4.3 ve 5'teki milisaniyeler tahmindir. En kritik bilinmeyen bulut karosunun Adreno'daki bedeli.
- Prototip kendi yazdığım kısa koddur; PlayCanvas ya da 3DSceneRenderer çalıştırılmadı.
- Hillaire karşılaştırmam 64 yönlü küçük bir tümlevdir; oranlar güvenilir, mutlak parlaklık yaklaşıktır.
- Yıldız, kuzey ışığı ve yangın yayılması için kaynak taraması kısa sürdü (GitHub arama sınırı); daha iyi depo olabilir.
