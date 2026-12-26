# Gök, gece/gündüz, hava ve su: GameTor için araştırma ve karar

Tarih: 25 Aralık 2026. Hedef: orta sınıf Android telefon (WebView, WebGL2) ve masaüstü, 60 kare/sn, tek ileri geçiş.

İşaretler: **[K]** kaynağını açıp okudum. **[Ö]** bu araştırmada kendim ölçtüm. **[T]** tahminim, telefonda ölçülmedi. İşaretsiz öneriler tasarım kararıdır.

---

## 1. Karar (kısa)

1. **Pişmiş ışığı "güneşli hâl" olarak değil, "ışığa verilen yanıt" olarak pişir.** Her yüzey noktasında dört şey saklanır: gök görünürlüğü, beyaz gökten seken renk, dört anahtar saatte güneş sekmesinin parlaklığı, gece lambalarının ışığı. Çalışırken bunlar o anki gök ve güneş rengiyle çarpılır.
2. **Doğrudan güneş pişmez.** Statik binalar da gölge haritasına girer: iki kademeli yakın gölge ve seyrek yenilenen bir uzak gölge.
3. **Gök**: Hillaire 2020 yöntemi, küçük tablolarla. Hazır ve lisansı uygun GLSL karşılığı Babylon.js içinde var (Apache-2.0).
4. **Bulut**: telefonda 2,5B gürültü katmanı. Hacimsel bulut yalnız masaüstü "yüksek" katmanında, en son iş.
5. **Yağmur**: tepeden derinlik haritasıyla çatı altı kuru kalır; ıslaklık malzemede; damla halkaları tek küçük ortak dokuda.
6. **Su**: köşe gölgelendiricide 4 Gerstner dalgası, kayan normal dokuları, küçük bir düzlemsel yansıma. FFT telefonda gereksiz.

**Bellek**: 128 m'lik karo başına bugün 3,58 MB (ASTC); yeni düzen 5,10 MB. 3×3 karo yüklüyken 32,2 → **45,9 MB**. Sekiz saatlik ayrı ışık haritası takımı 258 MB olurdu.

---

## 2. Motorun bugünkü durumu (koddan)

| Konu | Bugün | Gece/gündüz için sorun |
|---|---|---|
| `lm` ışık haritası | RGB = ortam (√ kodlu, ×4), A = güneş görünürlüğü | İkisi de tek güneş yönüne bağlı. Ortamın içinde güneşin sekmesi de var |
| Güneş yönü | `map.sun`, haritada sabit | Her kare değişmeli |
| `dynShadow` | Tek harita, yarıçap ~7 m, yalnız hareketliler | Güneş dönünce binaların gölgesi yok |
| Küp sondalar | 128², 6 mip, RGB9_E5, tek saatte pişmiş | Gece de gündüz yansıtır |
| `sky.frag` | Pişmiş 4096×2048 gök, piksel başına `atan`/`asin` | Saat değişmez |
| `fog` | Tek renk, üstel | Ufuk ile gök rengi ayrışır |
| `weather.js` | Altı ayar kümesi, yumuşak geçiş | Korunur; saatten bağımsızlaşmalı |
| `terrain.frag` | Islaklık ve su birikintisi zaten var | Çatı altı da ıslanıyor |
| `water.frag` | İki fazlı akış, köpük, sığlık, düzlemsel yansıma (1/3 çözünürlük) | İyi temel; deniz dalgası yok |
| `asset.frag` | Atlas alfasının alt yarısı "ışıyan" kanal | Gece pencereleri için hazır |
| Boyut sınırı | Örnek konumu `SHORT/256` → ±128 m; kamera uzağı 400 m | Şehir karolara bölünmeli (bu raporun dışında) |

---

## 3. EN ÖNEMLİ KONU: pişmiş ışıkla değişen saat

### 3.1 Başkaları nasıl çözmüş

- **Ghost of Tsushima** [K]: sondalarda gök görünürlüğünü küresel harmonik olarak saklar, çalışırken göğün harmoniğiyle çarpar. Dünya "tekdüze beyaz gökle" ikinci kez aydınlatılıp *seken gök görünürlüğü* de saklanır. Güneş sekmesi aynı veriden, hayalî bir zemin ve duvar yansımasıyla tahmin edilir. Tam aktarım verisi 9 kat bellek istediği için bırakılmış. Düzgün ızgara 12,5 m aralıklı, 3 yükseklikte. Yansıma sondaları da yeniden aydınlatılır: 235 sonda, albedo + normal + derinlik, kare başına bir tane. Konuşmacı zayıf yanı da söylüyor: güneş sekmesi yer yer fazla ya da eksik çıkıyor. ([sunum](https://www.advances.realtimerendering.com/s2021/jpatry_advances2021.pdf))
- **Lightspeed (Tencent), GDC 2025** [K]: `Işık = SH + GökGörünürlüğü × OrtamIşığı`, sonda başına 8 bayt. Birden çok saat pişirince veri saat sayısı kadar katlanıyor; sinir ağıyla sıkıştırıyorlar. ([sunum](https://media.gdcvault.com/gdc2025/Slides/Cao_Luyan_DecodingLightNeural.pdf))
- **Far Cry 5** [K]: GI "anahtar kareleri" arasında saatle geçiş yapar; güneş ve ay hiçbir an birlikte yanmaz, parlak olan seçilir. Ay ışığı maviye boyanır. ([sunum](https://www.advances.realtimerendering.com/s2018/The%20Challenges%20of%20Rendering%20an%20Open%20World%20in%20Far%20Cry%205%20(With%20Notes).pdf))
- **GTA San Andreas** [K]: köşe başına ikinci bir "gece rengi" (4 bayt), saatle harmanlanır. En ucuz çözüm bu. ([GTAMods](https://gtamods.com/wiki/Extra_Vert_Colour_(RW_Section)))
- **GTA V** [K]: uzaktaki her ışık, 32×32 dokulu bir dörtgendir; arabaların uzak farları da öyle. Yansıma küpü her kare 128² çizilir. ([inceleme](https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study-part-2/))

### 3.2 Denedim: hangi veri ne kadar doğru? [Ö]

Blender Cycles ile 4×4 yapı adalı küçük bir şehir kurdum (14 m sokak, 9–27 m binalar, üç duvar rengi). Yedi güneş konumunda gerçek ışığı pişirip ucuz yöntemlerle karşılaştırdım. Hata, basit ton eşlemeden sonra 0–255 ölçeğinde. Güneş/gök oranı ~12 (3.4'teki açık hava modeli).

| Yöntem | Ort. hata | %95 | Gölgede ort. | Karo başına ek veri (ASTC) |
|---|---|---|---|---|
| Sabit öğle ortamı × parlaklık (bugünküne benzer) | 5,8 | 22,5 | 9,9 | 0 |
| Yalnız gök görünürlüğü + tek seken renk (Tsushima'nın sade hâli) | 5,6 | 20,9 | 10,2 | 0 |
| **Seken renk × 4 anahtar saatin parlaklığı** | **1,4** | **6,6** | **2,7** | **0,89 MB** |
| 4 anahtar saat, tam renkli | 1,1 | 4,7 | 2,0 | 14,3 MB (4 adet 2048²) |

Ayrıca sekme hiç konmazsa hata 14,3'e çıkıyor (parlaklık ölçüsüyle): **yalnız gök görünürlüğü yetmez**, sokaklar kararır.

Sonuç: bekleneni bulmadım. "Tek seken renk" bu açık havada bugünkü yöntemden belirgin iyi değil. Dört parlaklık kanalı eklemek farkı yaratıyor ve tek bir RGBA dokuya sığıyor.

Sınırlar: tek sahne, iç mekân yok, tekdüze gök varsayımı. Yedi saatin dördü anahtar saatle aynı; arada kalan saatlerde hata ortalamadan yüksek olur (en kötü ihtimalle 7/3 katı, yani ~3,3). Tek dokulu yöntemin katsayısı da aynı sahneden uyduruldu.

### 3.3 Önerilen veri düzeni

128 m'lik karo başına:

| Doku | Boyut | Kanallar | ASTC | ETC2/BC7 |
|---|---|---|---|---|
| `lmA` | 2048², 5×5 | RGB = B (beyaz gökten seken renk), A = V (gök görünürlüğü) | 3,58 MB | 5,59 MB |
| `lmK` | 1024², 5×5 | RGBA = 4 anahtar saatte güneş sekmesi parlaklığı | 0,89 MB | 1,40 MB |
| `lmG` | 1024², 6×6 | RGB = gece lambaları ve vitrinler, A = boş (bükük normal ya da iç mekân işareti) | 0,62 MB | 1,40 MB |
| **Toplam** | | | **5,10 MB** | **8,39 MB** |

Mip'ler dahildir. Hesap: piksel × bit/8 × 4/3.

| 3×3 karo yüklü | ASTC | ETC2/BC7 |
|---|---|---|
| Bugünkü tek doku | 32,2 MB | 50,3 MB |
| **Önerilen** | **45,9 MB** | **75,5 MB** |
| 4 saatlik tam takım | 128,8 MB | 201 MB |
| 8 saatlik tam takım | 257,7 MB | 403 MB |

"Düşük" katmanda ilk mip atlanırsa bellek dörtte bire iner: 11,5 MB. Bu ayar (`skip: 1`) ortak dokularda var, ışık haritalarına bugün uygulanmıyor; eklenmeli.

**Hareketliler ve uzak binalar için sonda ızgarası**: 8 m aralık, 3 yükseklik (1,5 / 10 / 30 m), 12 bayt (gök görünürlüğü L1 = 4, seken renk + pay = 4, gece = 4). 1 km² için **0,56 MB**. Üç adet RGBA8 `TEXTURE_3D`, donanım süzmesiyle. Karakterler, araçlar ve ağaçlar buradan örneklenir. Uzak karolar ışık haritası yerine köşe rengi kullanır (San Andreas usulü, köşe başına 8 bayt).

### 3.4 Çalışma anı formülü

```glsl
// yeni tekdüzeler: uGok (gök ışınımı/π, rgb), uGunes (güneş rgb/π), uSaat (4 anahtar ağırlığı), uGece (rgb)
vec4 a = texture(tLA, uv), k = texture(tLK, uv);
vec3 B = a.rgb*a.rgb;  float V = a.a;               // √ kodlu
float K = dot(k*k*uKOlcek, uSaat);                  // güneş sekmesi parlaklığı
vec3 renk = B / max(dot(B, vec3(.2126,.7152,.0722)), 1e-3);
vec3 amb = V*gokYonlu(N) + B*uGok + renk*K*uGunes + lmG*uGece;
vec3 isik = amb*ao + uGunes*max(dot(N,uSun.xyz),0.)*golge*bulutGolge;
```

- `gokYonlu(N)`: göğün 2. derece küresel harmoniği, 9 × vec3 UBO. Düşük katmanda L1 (4 × vec3).
- `uSaat`: anahtarlar sabah 8°, sabah 45°, akşam 45°, akşam 8°. Güneşin yayı harita başına sabit olmalı; anahtar pişirme bunu varsayar. Mevsim değişirse sekme yanlış olur, gölgeler doğru kalır.
- Kapalı havada `uGunes → 0`, `uGok` grileşir. Aynı veri bütün hava durumlarına yeter; bugünkü `WEATHER` çarpanları sadeleşir.
- Ay: güneşin yerine geçer (aynı gölge haritası). Sekmesi ihmal edilir. İkisi birlikte yanmaz; geçişte ikisi de sıfırdayken yön değiştirilir.
- İç mekân: V ≈ 0 olduğu için kendiliğinden kararır; `lmG` benzeri "her zaman açık" lamba gerekiyorsa `uGece` yerine karo başına ayrı çarpan.

**Pişirme** (`build_map.py` → `light()`): yedi hafif geçiş.

1. Beyaz gök (şiddet 1), güneş kapalı: `DIFFUSE {DIRECT}` → V. Denememde açık alanda tam 1,0 çıktı [Ö].
2. Aynı gök: `DIFFUSE {INDIRECT}` → B.
3. Gök kapalı, güneş enerjisi π, dört yön: `{INDIRECT}` → K (yalnız parlaklık).
4. Gök ve güneş kapalı, lambalar ve ışıyan pencereler açık: `{DIRECT, INDIRECT}` → `lmG`.

Güneş `DIRECT` geçişi (yüksek örnekli görünürlük) artık gerekmez. Mevcut gürültü giderme aynen kullanılır.

### 3.5 Güneş gölgeleri

| Kademe | Alan | Boyut | Yenileme | Bellek |
|---|---|---|---|---|
| 0 | 0–25 m | 1024² | Her kare: statik önbellek + hareketliler | 2 × 4 MB |
| 1 | 25–110 m | 1024² | 4 karede bir, ya da güneş 0,25° dönünce | 4 MB |
| Uzak | 512 × 512 m | 1024² (0,5 m/teksel) | Kare başına bir karo, ~1 sn'de tam tur | 4 MB (+4 MB çift tampon) |

- Statik önbellek: durağan nesneler ayrı derinlik dokusuna çizilir; her kare `blitFramebuffer(DEPTH)` ile kopyalanıp üstüne hareketliler çizilir. Kaynak ve hedef biçimi aynı olmalı. Kademe teksele oturtulmalı (motorda zaten var).
- `DEPTH_COMPONENT16` ile bütün bellek yarıya iner: 20 → **10 MB**.
- Güneş sürekli değil, 0,25°'lik adımlarla döner. 48 dakikalık bir oyun gününde bu 2 saniyede bir adım demek. 20 m yükseklikteki kenarın gölgesi öğlen adım başına ~9 cm kayar; yumuşak kenar gizler. Güneş alçakken adım küçültülmeli.
- Piksel başına en çok iki kademe örneklenir. Kademe seçimi `vD` ile.
- Bulut gölgesi: güneş yönünde kaydırılmış tek bulut dokusu örneği; araç sürerken dünyayı canlı gösteren en ucuz etki.
- `three.js` `csm/` klasörü (MIT) kademe bölme ve sınır harmanı için örnek.

### 3.6 Yansıma sondaları

Bugünkü sondalar tek saatlik. Öneri: sonda başına **iki küp**.

- `gündüz`: sahne beyaz gökle pişer, gök pikselleri siyah, **alfa = göğün göründüğü oran** (GGX ile birlikte süzülür). RGBA8, √ kodlu.
- `gece`: lambalar ve pencereler. RGB9_E5.

```glsl
vec4 p = textureLod(tProbeA, r, l);
vec3 spec = p.rgb*p.rgb*(uGok + uGunes*kSekme) + p.a*textureLod(tGokKup, r, l).rgb + gece*uGece;
```

`tGokKup`: 64² gök küpü, 6 yüz, RGBA16F, mip'li: 0,26 MB. Kare başına bir yüz yenilenir. Sonda başına 128² iki küp: **1,05 MB** (bugün 0,52). Yakındaki iki sonda için toplam doku birimi artar; WebGL2 en az 16 garanti eder. `terrain.frag` sınıra yaklaşıyor (11. bölüm, 6. madde); gece küpü düşük katmanda kapatılmalı.

Eksik kalan: güneşli/gölgeli cephe ayrımı yansımada görünmez. Tsushima'nın tam yeniden aydınlatması (albedo + normal + derinlik) bunu çözer ama telefonda ilk sürüm için pahalı.

### 3.7 Gece şehri, piksel başına bedel ödemeden

1. **Sokak lambaları**: ışığı `lmG`'de pişmiş. Binlerce lamba, sıfır ek döngü. Hareketliler sonda ızgarasındaki gece kanalını alır. Bir karodaki lambalar birlikte yanıp söner; tek tek kırılan lamba ancak ampul söndürülerek "kısmen" gösterilir.
2. **Pencereler**: atlas alfasının ışıyan kanalı + karma. `h = karma(floor(pencereUV), binaNo)`; `yanik = step(h, doluluk(saat))`. Sıcaklık `mix(2700K, 5000K, karma2)`. Tek doku örneği bile eklemez. Uzakta `fwidth` ile ortalama değere geçmeli, yoksa kıpırdar.
3. **Uzak ışıklar**: GTA V usulü örneklenmiş dörtgenler. 4000 ışık × 16 bayt = 64 KB, tek çizim çağrısı. Yakında haleye, uzakta 1–2 piksellik noktaya döner.
4. **Islak yolda lamba yansıması**: aynı dörtgen listesinin su düzlemine göre aynası, dikey uzatılmış, eklemeli; şiddet = ıslaklık × Fresnel. Yalnız yakın ~60 lamba.
5. **Araç farları**: en yakın 4 araç için gölgesiz koni; öbürleri için yola yatırılmış yumuşak dörtgen. Bugünkü `headlight()` tek ışık, 4'e çıkar.
6. **Gökte şehir parıltısı**: gece ufka eklenen tek renkli eğim, `exp(-8·y)`. Bulut altına da vurur.

---

## 4. Atmosfer, güneş, ay, yıldız

### 4.1 Seçenekler

| Yöntem | Bellek | Maliyet | Karar |
|---|---|---|---|
| Hillaire 2020 | ~0,25 MB | iPhone 6s'te tablolar 0,53 + 0,27 + 0,11 + 0,12 ms; Fortnite'ta toplam ~1 ms [K] | **Seç** |
| Bruneton (2017 sürümü) | Büyük 4B/3B tablo; ön hesap 250 ms [K] | Örnekleme ucuz | Atmosfer sabitse olur; hava değişiminde yeniden hesap pahalı |
| Preetham (`three.js` Sky) | 0 | Çok ucuz | Alacakaranlık zayıf; yalnız yedek |
| Hazır HDR gök fotoğrafları | Saat başına 5 MB (ASTC 4096×2048) | Ucuz | Sabit saatli oyunlar için kalsın |

Hillaire'in ölçtüğü boyutlar [K] ([makale](https://sebh.github.io/publications/egsr2020.pdf), Tablo 2):

| Tablo | PC | Telefon (iPhone 6s) |
|---|---|---|
| Geçirgenlik | 256×64, 40 adım | 256×64, 40 adım, 0,53 ms |
| Gök görünümü | 200×100, 30 adım | 96×50, 8 adım, 0,27 ms |
| Hava perspektifi | 32³, 30 adım | 32²×16, 8 adım, 0,11 ms |
| Çoklu saçılma | 32², 20 adım | 32², 20 adım, 0,12 ms |

### 4.2 GameTor uyarlaması

- **Geçirgenlik ve çoklu saçılma tabloları güneş yönünden bağımsızdır** (güneş açısı eksendir). Derlemede bir kez üretilip dosya olarak gelir: RGBA16F 131 KB + 8 KB. Çalışırken bu iki tablonun bedeli sıfır.
- **Gök görünümü**: 128×64 RGBA16F = 65 KB, 8–12 adım. Yalnız güneş ya da hava değişince, en çok 4 karede bir. Ufka yoğunlaşan karekök eşlemesi alınmalı.
- **Hava perspektifi**: ilk sürümde 3B tablo YOK. Karo tabanlı GPU'da 16 ayrı hedef değişimi demek. Yerine sis rengi gök tablosunun ufuk satırından, bakış yönüne göre örneklenir:
  `sis = 1 - exp(-yoğ·d·(1-exp(-h·Δy))/(h·Δy))`, `renk = mix(c, gokTablo(yön, ufuk), sis)`.
  Bu tek değişiklik uzak binaların göğe erimesini sağlar.
- **Güneş rengi ve gök harmoniği CPU'da** hesaplanır; `readPixels` yok, boru hattı beklemesi yok. Denememde 64 yön × 12 adım 0,34 ms sürdü (yüklü masaüstü, Node) [Ö]. Telefonda ~1–2 ms olabilir [T]; kare başına 8 yön yapılırsa fark edilmez.

Katsayılar (deniz seviyesi, 1/km) [K]: Rayleigh saçılma (5,802; 13,558; 33,1)·10⁻³, ölçek 8 km. Mie saçılma 3,996·10⁻³, soğurma 4,40·10⁻³, ölçek 1,2 km. Ozon soğurma (0,650; 1,881; 0,085)·10⁻³, 25 km merkezli, ±15 km üçgen. Yer 6360, üst 6460 km. Çoklu saçılma `Ψ = L₂/(1−f_ms)`.

Bu katsayılarla yazdığım denemenin çıktısı [Ö] (güneş ışınımı 1):

| Yükseklik | Güneş rengi | Gök ışınımı |
|---|---|---|
| 0° | 0,068 0,006 0,000 | 0,009 0,008 0,011 |
| 5° | 0,527 0,245 0,064 | 0,019 0,026 0,041 |
| 20° | 0,831 0,660 0,455 | 0,029 0,052 0,101 |
| 65° | 0,932 0,854 0,742 | 0,040 0,078 0,163 |

Kızıl gün batımı ve mavi gök kendiliğinden çıkıyor. −6°'nin altında gök sıfıra iner; **gece tabanı elle eklenmeli** (~0,002; 0,003; 0,006 ve ay).

### 4.3 Gök geçişi

- Yön → tablo UV hesabı pahalı `atan` ister. Çözüm: gök ayrı küçük bir hedefe değil, `tGokKup`'tan çizilir (128² yeter; güneş diski ve yıldızlar üstüne eklenir). Çizim zaten `LEQUAL` ile en sonda; bu korunur, örtülen pikseller bedava.
- **Güneş diski**: 0,53°, kenar kararması `1-0.6(1-√(1-r²))`. HDR değer, bloom halleder.
- **Ay**: NASA CGI Moon Kit renk haritası, 512²'ye indir (ASTC ~0,16 MB). Evre `dot(kureNormali, güneş)`. Konum ve evre için `suncalc` ya da basitçe güneşin karşısı.
- **Yıldızlar**: 1500 noktalık `gl.POINTS` (24 KB). Rastgele üret; gerçek takımyıldız gerekirse `d3-celestial` verisi (depo BSD-3; veri dosyalarının ayrı kaynağı doğrulanmadı). Parlaklık × `smoothstep(-4°, -12°, güneş)` × (1−bulut) × küçük titreme.
- **Pozlama**: hava kümesindeki sabit yerine `EV = log2(toplamIşık)`'tan eğri. Far Cry 5 de otomatik pozlamayı bir eğriyle hedefler [K]. Gece asla gündüz kadar aydınlanmamalı.

---

## 5. Bulut, fırtına, şimşek

| Yaklaşım | Kanıt | Karar |
|---|---|---|
| Hacimsel, çeyrek çözünürlük + geçmişten taşıma | Horizon: saf hâli ~20 ms; 4×4 blokta karede 1 piksel güncelleyerek PS4'te ~2 ms, 20 MB [K]. `three-clouds`: iPhone 13'te "Düşük" ayarda 36–53 kare/sn; yazarı bu yetmezse gök kutusu öneriyor [K] | Telefonda hayır. Masaüstünde sonra |
| **2,5B katman**: taban ve tepe kabuğu, iki örnek arası ışık farkı | `three.js` `Sky.js` bunu yapıyor: pişmiş 512² gürültü, önce 2 örnekle boş göğü eleme [K] | **Seç** |
| Pişmiş bulut panoları | Aynı ışığa bağlı kalır; 6 yönlü ışık haritasıyla çözülür | Ufuktaki kümülüs için ikinci adım |

**Tarif**: 512² RGBA8 döşenebilir gürültü (mip'li, 1,4 MB; ASTC 6×6 0,16 MB). R = taban Perlin-Worley, G = ayrıntı, B = tüy bulut, A = büyük ölçekli hava deseni.

```glsl
vec2 p = yon.xz/(yon.y+.12);                       // eğri kabuk yaklaşığı
float d  = orten(tex(p*s + ruz*t), kap);           // yoğunluk
float dl = orten(tex(p*s + ruz*t + gunes.xz*.03), kap);
float isik = exp(-3.*max(dl-d*.3,0.));             // güneş yönünde kalınlık
vec3 c = uGunes*isik*faz + gokAlt*(.6+.4*yon.y);
alfa = (1.-exp(-d*k))*smoothstep(.02,.12,yon.y);
```

- Çizim yeri: **küp dokuya**, kare başına bir yüz (256² × 6, RGBA8 + mip = 2,1 MB), iki küp arasında yavaş harman. Böylece bulutlar yansımada ve suda da görünür, tam ekran bedeli tek küp örneğine iner. Bedeli: 90°'ye 256 piksel yumuşak görünür; yüksek katmanda 512² (8,4 MB) ya da doğrudan ekrana çiz.
- **Fırtına**: `kap` 1'e, taban koyu mor-gri, ayrıntı hızı 3 kat, ufukta yağmur perdesi (tek dikey eğim dokusu), `uGunes` → 0,03.
- **Şimşek**: (a) 80–200 ms içinde 2–3 darbeli `uGok` ve bulut çarpanı; (b) orta nokta kaydırmayla üretilen 40–60 parçalı çatal şerit, eklemeli; (c) gök gürültüsü `mesafe/343` sn sonra, uzaklığa göre alçak geçiren süzgeç. Gölge yönü değiştirilmez. Işığa duyarlı oyuncular için kapatma ayarı şart.
- **Masaüstü hacimsel**: `three-geospatial` bulut gölgelendiricileri (MIT) ve `TileableVolumeNoise` (MIT) alınabilir. 128³ + 32³ gürültü RGBA8 mip'siz 8,5 MB.

---

## 6. Yağmur, ıslaklık, kar, sis, rüzgâr

### 6.1 Çatı altı kuru kalsın: tepeden derinlik

- 256² derinlik, 64×64 m, oyuncunun biraz önünde ortalı (0,25 m/teksel), rüzgâra göre hafif eğik dik izdüşüm. `DEPTH_COMPONENT16` = **128 KB**. Yalnız statikler. Oyuncu 8 m ilerleyince yeniden çizilir, yani çoğu kare bedeli sıfır.
- Lagarde aynı fikri 256² ve 20×20 m ile kullanmış; PS3'te harita 0,32 ms, sıçramalar 0,33 ms [K] ([yazı](https://seblagarde.wordpress.com/2012/12/27/water-drop-2a-dynamic-rain-and-its-effects/)).
- Üç yerde kullanılır: (1) damlanın köşe gölgelendiricisinde altı kapalıysa at, (2) yüzeyde `acik = karşılaştırma` ile ıslaklığı çarp, (3) sıçramayı bulunan yüksekliğe koy. Tekselleri CPU'ya okumaya gerek yok; köşe gölgelendiricide doku okunur.
- 64 m dışında ıslaklık `smoothstep(.2,.6,V)` ile (gök görünürlüğü) belirlenir; ek veri istemez.

### 6.2 Islak yüzey

Lagarde'ın denklemi [K] ([3b](https://seblagarde.wordpress.com/2013/04/14/water-drop-3b-physically-based-wet-surfaces/)), pürüzlülüğe çevrilmiş:

```glsl
float goz = clamp((rough-.5)/.4,0.,1.)*(1.-metal);  // gözeneklilik
float k = mix(1.,.2,goz);
alb *= mix(1.,k,islak);                              // yalnız gözenekli koyulaşır
rough = 1.-mix(1.,1.-rough,mix(1.,k,.5*islak));
// birikinti
float su = clamp((seviye - yukseklik)/.1,0.,1.)*acik*step(.9,n.y);
rough = mix(rough,.04,su); N = mix(N, halkaNormali, su); f0 = mix(f0,vec3(.02),su);
```

Bugünkü `asset.frag` bütün metal dışı yüzeyi aynı oranda koyulaştırıyor; bu düzeltme plastik ve cilalı yüzeyleri doğru bırakır. Birikinti yüksekliği zemin dokusunun alfasından (var) + yol eğiminden gelir. Islanma ~20 sn, kuruma ~90 sn; birikinti daha geç kurur.

### 6.3 Damla halkaları

Tek 256² RG8 hedef (128 KB), yağarken her kare yenilenir; bütün dünya bunu örnekler. Lagarde'ın yöntemi: dokuda R = uzaklık, GB = yön, A = zaman kayması; 4 kat üst üste, ağırlıklar yağmur şiddetine bağlı [K]. Bugünkü `rip()` su pikselinde 2 kez karma hesaplıyor; ortak dokuya geçince hem su hem yol ucuzlar.

### 6.4 Havadaki yağmur ve kamera

- Yakın: mevcut örneklenmiş çizgiler (`fx.vert` tür 1), 26 m kutu. 600–1500 çizgi; genişlik ekranda en az 1 piksel, alfa ona göre azalır.
- Uzak: kameraya bağlı koni üzerinde 2 kayan doku katmanı. Lagarde 4 katman kullanmış, PS3'te 1,69 ms [K]; telefonda 2 yeter.
- Lamba altında damla parlaklığı: sonda ızgarasının gece kanalıyla çarp. Gece yağmurunu gerçek gösteren ayrıntı budur.
- **Kamera damlası**: 20–40 dörtgen, 128² RG8 kırılma hedefine; `final.frag` UV'yi kaydırır (`uL.y` "damla" yeri ayrılmış). Kapalı yerde ve kamera aşağı bakınca yeni damla üretilmez.
- **Araç camı**: cam malzemesinde kayan iki katmanlı damla normali, silecek için açı-zaman maskesi. Arka plan kırılması yok; yalnız yansıma ve alfa.

### 6.5 Kar, sis, rüzgâr

- **Kar**: `k = smoothstep(.55,.8,n.y + gurultu*.2)*acik*birikme`; albedo 0,85, pürüzlülük 0,8. Tepeden derinlik aynen kullanılır. Kar tanesi, yağmurun yavaş ve yalpalı türü. Tekerlek izi 256² kayan hedef; sonraya.
- **Sis**: 4.2'deki yükseklikli formül. Güneş çevresinde ışıma: `pow(max(dot(v,s),0.),8.)`. Hacimsel ışık telefonda yok; lamba konileri eklemeli dörtgen.
- **Rüzgâr**: tek vektör + esinti `g = gurultu(xz*.02 - ruz*t)`. Ağaç, ot, bulut, yağmur eğimi, dalga boyu, tente ve ses hep aynı değerden beslenir.

---

## 7. Su

### 7.1 Deniz

| | Gerstner (4 dalga) + normal dokusu | FFT 256² |
|---|---|---|
| Telefon maliyeti | Köşe işi, ~0,1 ms [T] | Kare başına yaklaşık 16 geçiş × 2–3 alan, 32F/16F hedef; karo GPU'da çok sayıda hedef değişimi |
| Yüzdürme | Aynı formül JS'te | GPU'dan okuma gerekir |
| Karar | **Seç** | Yalnız istenirse masaüstü |

GPU Gems 1. bölüm de geometriyi 4 dalgayla sınırlıyor ve gerçekçiliği ince normal dalgaların taşıdığını söylüyor [K].

```
P.x += Σ Q·A·D.x·cos(w·D·xz + φt);  P.y += Σ A·sin(...);  w = 2π/L, φ = √(9,81·w),  Q ≤ 1/(w·A·4)
```

L = 60, 31, 17, 9 m; A = 0,01–0,02·L × rüzgâr. Ağ: kamera merkezli 3 halka, ~12 bin üçgen; uzakta dalga boyu üçgenden küçükse sönümle.

**Orta yol**: FFT'yi derlemede numpy ile hesapla, döngülü 128² × 32 kare normal dizisi yap. ASTC 6×6 yaklaşık 0,3 MB, çalışırken 2 örnek. FFT görünümü, sıfır FFT maliyeti.

### 7.2 Göl, nehir, kıyı

- **Akış haritası**: Valve yöntemi: iki faz yarım dönem kayık, `|2f−1|` ile harman [K] ([Vlachos 2010](https://advances.realtimerendering.com/s2010/Vlachos-Waterflow%28SIGGRAPH%202010%20Advanced%20RealTime%20Rendering%20Course%29.pdf)). `water.frag` bunu zaten yapıyor. Eksik: atımı kıran faz gürültüsü (`t + gurultu(xz)`).
- **Kıyı köpüğü**: derinlik köşeden geliyor (`vDp`), derinlik dokusu okumaya gerek yok. Kıyıya yürüyen dalga: `sin(vDp*k + t)*exp(-vDp*2.)`. Köpük = eşik(gürültü, kıyı + Gerstner tepe sıkışması).
- **Araç izi**: oyuncu çevresinde 256² kayan hedef, ya da kuyruk şeridi. Önce şerit.

### 7.3 Yansıma ve kırılma, karo tabanlı GPU

- **Kırılma dokusu yok.** Ana hedefi ortada okumak geçişi böler, 1,5 MP RGBA16F'yi belleğe yazıp geri okutur. Bugünkü derinliğe bağlı alfa doğru seçim.
- **Yansıma**: düşük ve orta katmanda `tGokKup` + bulutlar + sonda; şehir silüeti sondadan gelir. Yüksek katmanda bugünkü düzlemsel geçiş, uzak ayrıntı düzeyi ve yalnız büyük yapılarla. GTA V'de bile bu harita yalnız **240×120** [K].
- Ekran uzayı yansıma yok: çözülmüş renk ve derinlik ister.
- `WEBGL_shader_pixel_local_storage` Chrome ve Android WebView 158'de görünüyor [K] ([MDN verisi](https://github.com/mdn/browser-compat-data/blob/main/api/WEBGL_shader_pixel_local_storage.json)); deneysel sayılıyor, Firefox ve Safari'de yok. İleride fırsat, bugün temel alınmaz. `EXT_shader_framebuffer_fetch` WebGL'de reddedilmiş [K].
- `invalidateFramebuffer`'ı MDN özellikle karo tabanlı GPU'lar için öneriyor [K]. Motorda yalnız MSAA çözümünden sonra var. Yansıma ve ara hedeflerin derinliği için de eklenmeli.

---

## 8. Kare sırası ve bütçe

Orta katman, 1,5 MP, 60 kare/sn. Süreler **tahmindir [T]**; hedef GPU'da `EXT_disjoint_timer_query_webgl2` ile (motorda alınıyor) ölçülmeden karar verilmemeli.

| Sıra | Geçiş | Hedef | Ne sıklıkta | Tahmin |
|---|---|---|---|---|
| 1 | Gök görünümü tablosu | 128×64 RGBA16F | 4 karede 1 | 0,1–0,3 ms |
| 2 | Gök + bulut küpü | 1 yüz, 128–256² | Karede 1 yüz | 0,2–0,4 ms |
| 3 | Tepeden yağmur derinliği | 256² D16 | 8 m'de bir | ~0 |
| 4 | Damla halkası | 256² RG8 | Yağarken | 0,1 ms |
| 5 | Gölge 0 | 1024² | Her kare | 0,6–1,0 ms |
| 6 | Gölge 1 / uzak (dönüşümlü) | 1024² | Karede biri | 0,5–0,8 ms |
| 7 | (Yüksek) düzlemsel yansıma | 1/3 | Su görünürse | 1–2 ms |
| 8 | Ana geçiş: opak → gök → su → yağmur, ışık dörtgenleri | RGBA16F + MSAA | Her kare | 7–9 ms |
| 9 | Son işleme | | Her kare | 2–3 ms |

Ana geçişteki artış opak pikselde: +2 ışık haritası örneği, +1 gölge kademesi, +1 bulut gölgesi, 9 terimli harmonik. Tahminen %10–20 [T]. Yansıma hariç toplam orta katmanda ~11–15 ms; pay dar. Düşük katman: 30 kare/sn, tek kademe + V'den gölge, gece küpü kapalı, L1 harmonik.

**Yeni bellek toplamı (orta, ASTC, 3×3 karo)**

| Kalem | MB |
|---|---|
| Işık haritaları | 45,9 (bugünkü düzen 32,2) |
| Gölgeler (D16) | 10 |
| Sonda ızgarası (1 km²) | 0,6 |
| 8 yansıma sondası (yüklü) | 8,4 |
| Gök tabloları + gök küpü (64²) | 0,5 |
| Bulut gürültüsü + küp 256² | 2,3 |
| Yağmur, halka, ay, yıldız, ışık listesi | 0,6 |
| **Toplam** | **~68** |

Pişmiş gök (`env`, ASTC 5,0 MB) bu oyunlarda yüklenmez.

---

## 9. Yapım sırası (ucuz ve etkili olan önce)

| # | İş | Bittiğini nasıl anlarız | Etki / zorluk |
|---|---|---|---|
| 1 | **Sis rengi gökten** + yükseklikli sis | Uzak bina ufukta erir, renk dikişi yok | Çok yüksek / küçük |
| 2 | **Gece**: pencere karması, uzak ışık dörtgenleri, `lmG` | Sabit geceyle çalışan sokak; ek ışık döngüsü yok | Çok yüksek / küçük-orta |
| 3 | **Tepeden yağmur derinliği** + gözenekli ıslaklık + ortak halka dokusu | Saçak altı kuru; asfalt koyu, cam değil | Yüksek / küçük |
| 4 | **Dinamik gök**: iki tablo derlemede, gök görünümü çalışırken, CPU'da güneş rengi ve harmonik | `saat` değişince gök, sis, güneş birlikte değişir | Çok yüksek / orta |
| 5 | **Statik gölgeler**: kademe 0 + 1, önbellek | Güneş dönerken bina gölgesi titremez | Yüksek / orta |
| 6 | **Yeni pişirme**: `lmA` + `lmK`; `light()` ve `shade()` | 3.2'deki deneme gerçek haritada tekrarlanır: ortalama hata < 4/255 | En kritik / orta-büyük |
| 7 | 2,5B bulut + bulut gölgesi + fırtına + şimşek | | Yüksek / orta |
| 8 | Sonda yenileme: iki küp + gök küpü; ızgara | Gece araçta gündüz yansıması kalmaz | Yüksek / orta |
| 9 | Deniz: Gerstner, kıyı, JS'te yüzdürme | Tekne dalgayla aynı yükseklikte | Orta / orta |
| 10 | Kamera damlası, araç camı, kar | | Orta / küçük |
| 11 | Uzak gölge haritası | 110 m ötesinde gölge | Orta / orta |
| 12 | Masaüstü hacimsel bulut, FFT | | Düşük / büyük |

4, 5 ve 6 birlikte anlam kazanır. Aralarında çalışan ara hâl: eski haritalarda `map.isik !== 2` ise bugünkü yol sürer; `LM2` tanımıyla iki gölgelendirici çeşidi. Var olan beş oyun bozulmaz.

**Araçlara yansıması** (yalnız motor değil): `oyun.json` → `"gok": {"saat": 17.5, "gunDakika": 48, "enlem": 41}`; `hava.gecis('firtina', 30)`; harita tanımında lamba ve pencere işareti; `gametor_dene` altı saat × üç havayı tek levhada göstersin. Kullanıcı ışık haritası bilmeden gece/gündüz almalı.

---

## 10. Açık kaynak: ne alınır, lisansı ne

Depolar GitHub API'siyle, 25.12.2026'da denetlendi.

**Kod alınabilir**

| Depo | Lisans | Son itme | Ne alınacak |
|---|---|---|---|
| [BabylonJS/Babylon.js](https://github.com/BabylonJS/Babylon.js) `packages/dev/addons/src/atmosphere` | Apache-2.0 | 24.12.2026 | **Başlıca kaynak.** Hillaire'in parça gölgelendiricili GLSL hâli: `atmosphereFunctions.fx` (811 satır), `skyView`, `transmittance`, `multiScattering`. Boyutları 256×64, 32², 128². İçinde sebh MIT bildirimi var; ikisini de taşı |
| [sebh/UnrealEngineSkyAtmosphere](https://github.com/sebh/UnrealEngineSkyAtmosphere) | MIT (Epic) | 11.09.2022 | Özgün HLSL; başvuru, UV eşlemeleri |
| [JolifantoBambla/webgpu-sky-atmosphere](https://github.com/JolifantoBambla/webgpu-sky-atmosphere) | MIT | 06.04.2025 | WGSL; güneş + ay birlikte |
| [ebruneton/precomputed_atmospheric_scattering](https://github.com/ebruneton/precomputed_atmospheric_scattering) | BSD-3 | 05.10.2025 | Doğrulama; WebGL2 örneği içinde |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) `examples/jsm` | MIT | 24.12.2026 | `objects/Sky.js` bulut katmanı, `csm/`, `objects/Water.js` düzlemsel yansıma |
| [takram-design-engineering/three-geospatial](https://github.com/takram-design-engineering/three-geospatial) | MIT | 27.05.2026 | Masaüstü hacimsel bulut; `localWeather.frag`, `tileableNoise.glsl` |
| [clayjohn/godot-volumetric-cloud-demo](https://github.com/clayjohn/godot-volumetric-cloud-demo) | MIT | 21.11.2023 | Tek dosyalık sade bulut yürütme |
| [sebh/TileableVolumeNoise](https://github.com/sebh/TileableVolumeNoise) | MIT | 18.06.2020 | Derlemede bulut gürültüsü |
| [mourner/suncalc](https://github.com/mourner/suncalc) | BSD-2 | 10.11.2026 | Enlem/tarihe göre güneş, ay, evre |
| [stegu/webgl-noise](https://github.com/stegu/webgl-noise) | MIT | 27.04.2025 | GLSL gürültü |
| [martinRenou/threejs-water](https://github.com/martinRenou/threejs-water) | BSD-3 | 22.10.2021 | Havuz: küçük etkileşimli su |
| [evanw/webgl-water](https://github.com/evanw/webgl-water) | MIT (LICENSE dosyası yok; `main.js` ve `water.js` başlığında yazıyor) | 31.12.2022 | Havuz suyu, ışık kırılması deseni |
| [jbouny/fft-ocean](https://github.com/jbouny/fft-ocean) | MIT | 12.11.2015 | Yalnız masaüstü FFT; eski |
| [wwwtyro/glsl-atmosphere](https://github.com/wwwtyro/glsl-atmosphere) | Unlicense | 20.05.2020 | Tablosuz yedek |

**Kod alınamaz, yalnız fikir**

| Depo | Neden |
|---|---|
| [codrops/RainEffect](https://github.com/codrops/RainEffect) | Kendi lisansı; olduğu gibi yeniden dağıtım yasak |
| [rocksdanister/rain](https://github.com/rocksdanister/rain) | CC BY-NC-SA 3.0 |
| [hoffstadt/pl-sky](https://github.com/hoffstadt/pl-sky) | Kökte lisans dosyası yok |
| [FarazzShaikh/three-volumetric-clouds](https://github.com/FarazzShaikh/three-volumetric-clouds) | Lisans yok, arşivlenmiş |
| [ARM-software/opengl-es-sdk-for-android](https://github.com/ARM-software/opengl-es-sdk-for-android) | GitHub lisansı tanımıyor; ayrıntısı okunmadı |
| Lagarde, Valve, Guerrilla, Sucker Punch, Tencent yazıları | Yöntem alınır, kod parçası kopyalanmaz; denklemler yeniden yazılır |

Doku: ay için [NASA CGI Moon Kit](https://svs.gsfc.nasa.gov/4720). NASA içeriği ABD'de genelde telifsiz; kaynak belirtilmeli, onay izlenimi verilmemeli [K].

Kapsam dışı ama değerli: `three.js` `examples/jsm/generators/city/` altında gökdelen, araba, sokak lambası, kaldırım ve ağaç üreticileri var (MIT; WebGPU/TSL malzemeli, geometrisi taşınabilir).

---

## 11. Riskler

1. **Dolgu bedeli.** `highp` ağırlıklı parça gölgelendirici zaten yüklü. Hiçbir süre hedef telefonda ölçülmedi; 5. adımdan önce gerçek cihazda ölçüm şart.
2. **Sekme yaklaşığı.** 3.2 tek sahne. İç mekân, tünel ve dar avlu denenmeli. Anahtar pişirme sabit güneş yayı varsayar.
3. **Statik gölge çizimi.** Şehirde 110 m içindeki binalar kademe başına yüzlerce çizim çağrısı olabilir. Gölge için karo başına tek birleşik ağ üret.
4. **Sığ gölge açısı.** Gün doğumu ve batımında gölgeler çok uzar, kademeler yetmez. 6°'nin altında güneşi `smoothstep` ile söndür, gölge yönünü 6°'de tut.
5. **Işık sızması.** Sonda ızgarası ince duvardan sızar. Örneği normal boyunca 0,5 m kaydır; iç mekânlara ayrı sonda.
6. **Doku birimi sınırı** (16). Zemin gölgelendiricisi bugün yedi doku birimi kullanıyor (gölge, iki sonda, ışık haritası, renk ve normal dizisi, karışım). Öneri en az altı daha ekler: `lmK`, `lmG`, ikinci gölge kademesi, gök küpü, bulut gölgesi, yağmur derinliği. Gece küpleriyle 15 olur; pay kalmıyor.
7. **Pişirme süresi.** Geçiş sayısı artar, fakat gürültülü doğrudan güneş geçişi kalkar. Denemem 256²'de 16 geçişi 1 dakikada bitirdi; 2048² karoda ölçülmedi.
8. **ASTC 5×5 ve √ kodlama** gece çok karanlık bölgelerde bant yapabilir. Gerekirse `lmG`'ye ayrı ölçek.

## 12. Doğrulanamayanlar

- Android WebView'de PLS desteği MDN'in "Chrome ile aynı" varsayımına dayanıyor; cihazda bakılmadı.
- Hiçbir mobil oyunun (Genshin vb.) gece/gündüz çözümü için birincil kaynak bulamadım.
- Arm'ın mobil GI yazısı erişime kapalıydı; kullanılmadı.
- 48 dakikalık gün yalnız örnek değer.
- Bruneton tablolarının güncel boyutunu ölçmedim.

Deney dosyaları: `/tmp/gok-arastirma/deney/` (`t.py` pişirme, `a3.py` karşılaştırma, `gok.mjs` atmosfer). Geçicidir; 6. adımda kullanılacaksa taşınmalı.
