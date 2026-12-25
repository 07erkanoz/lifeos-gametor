# LifeOS GameTor: ajan rehberi

Fotoğraf gerçekliğinde minyatür sahneli 3B oyun motoru. Işık Blender'da (Cycles) pişer, oyun WebGL2 ile çalışır; Android, Linux, Windows ve iOS kabuğu vardır. Sen kaynak dosyaları yazarsın, gerisini komutlar yapar.

## Çalışma sırası
1. `gametor_yeni` (ya da `npx gametor yeni <klasör> "<ad>"`): çalışan en küçük oyun.
2. Dosyaları düzenle: `src/main.js` (kurallar), `blender/assets.py` (modeller), `blender/maps.py` (haritalar), `oyun.json` (kimlik).
3. `gametor_denetle`: her değişiklikten sonra. `hatalar` boşalmadan pişirme.
4. `gametor_uret`: kod → `derle` (1 sn). Model → `varlik` sonra `paketle` hedef `shared`. Harita → `harita` sonra `paketle` hedef harita adı (dakikalar sürer; denerken `taslak: true`).
5. `gametor_dene`: oynat, ölç, kareye BAK. Modeli tek başına görmek için `gametor_vitrin`.
6. Bir şeyi "çalışıyor" saymadan önce onu oynatıp ölç. Paket (`gametor_paket`) yalnız kullanıcı isteyince.

MCP yoksa aynı işler: `npx gametor denetle | dene senaryo.json | varlik | harita | paketle | derle`.

## Oyun kodu
`new Shell({...}).boot()` menüyü, ayarları, dokunmatik düzeni, klavyeyi, oyun kolunu, havayı ve sesi kurar. Sen `setup`, `start`, `step(dt, i)`, `scene(dt)`, `hud()` yazarsın. Tipler: `index.d.ts` (`gametor_rehber` konu=`Physics` gibi adla sorulur).

- Kural `step` içinde (120 Hz sabit adım), çizim `scene` içinde. Hareketliyi `sh.app.pose(o.prev, o.p, o.q)` ya da `body.mat(sh.app)` ile çiz, yoksa titrer.
- `scene` menüde de çağrılır; `setup` sonunda her şey çizilebilir olmalı.
- `start` durumu tamamen sıfırlar. Fizik kullanıyorsan `fiz.clear()`.
- Eksenler: oyunda +Y yukarı, ileri -Z. Blender'da +Z yukarı, ileri +Y. Harita noktası `(x, y)` oyunda `[x, kot, -y]` olur.
- Oyuncu başlangıcı: `sh.app.map.pads` (maps.py `duraklar`). Kot için `world.top(x, z)`.
- Sınanabilirlik: `sh.boot().then(() => sh.expose({ get me() { return me; } }))`. Alanları `get` ile ver, yoksa ilk değer donar.

| Oyun türü | Parçalar | Örnek |
|---|---|---|
| Platform | Character, Mover, OrbitCamera | `ornekler/zemberek` |
| 2.5B yandan bakış | Character `lane`, SideCamera, Body `lock: 'plane'` | `ornekler/fener-yolu` |
| Birinci şahıs | Character, FirstPerson, raycast, Entities | `ornekler/bocek-avi` |
| Araç | Vehicle, ChaseCamera, world.route, minimap | kök `src/main.js` |
| Fizik bulmacası, yıkım | Physics, eklemler, tetikler | `ornekler/gulle` |

## 2.5B (oyun 2B, çizim 3B)
Oyun x boyunca tek hatta geçer; ışık, gölge ve malzeme 3B kalır. Üç ayar yeter: `new Character(world, { lane: 0 })` karakteri z = 0 hattında tutar, fizik cisimlerine `lock: 'plane'` ver, kamera `new SideCamera({ dist, up, min, max })` olsun (`cam.update(dt, { p, vx, on }, world)`). Kamera z = +dist'ten bakar: haritada y = -dist..-2 arasına yüksek nesne koyma, arka planı +y tarafına kur, yolu y = 0 boyunca çiz.

## Yere basma ve gölge
- `Feet`: basan ayak yerinde kalır, öteki yay çizer, eğime oturur. `feet.update(dt, karakter, { p, q })` her çizimde bir kez; dönen her ayak için `{ id: 'bacak', mat: f.leg }` (kökten aşağı boy 1) ve `{ id: 'ayak', mat: M.trs(f.foot, f.q) }` çiz. Doğuşta ve ışınlanınca `feet.reset()`.
- Temas karartması `dyn` modellerinden kendiliğinden üretilir (en yakın 12). Uçan, asılı ya da küçük parçaya `blob: false` ver.
- Güneş gölgesi `heroP` çevresinde 7 m'dir. Geniş sahnede `shadowR` (11-14) ve `shadowP` ver; büyüdükçe gölge kenarı yumuşar.

## Fizik
```js
const fiz = new Physics({ world, every: 2 }).bind();      // bind: karakter ve araç cisimleri iter
const kutu = fiz.add({ id: 'kutu', size: [1, 1, 1], p: [0, 5, 0], mass: 20 });
fiz.joint({ type: 'hinge', a: 'kapi', at: [0, 1, 0], axis: [0, 1, 0], limit: [-1.5, 1.5] });
// step içinde bir kez: fiz.step(dt); çizimde: { id: 'kasa', mat: kutu.mat(sh.app, [0, -.5, 0]) }
```
- `p` kütle merkezidir; model kökü tabandaysa `mat`'a `[0, -boy/2, 0]` ver. `size` tam ölçüdür.
- Şekiller: box, sphere, capsule, cylinder, hull; `shapes: [...]` bileşik cisim. Eklemler: ball, hinge (motor, limit), fixed, spring, rope; `break` ile kopar.
- Durum değiştiren sahne öğesi (sandık, kapı, top) fizik cismi olsun; haritaya pişen `props` hareket edemez.
- Düzeneği önce `gametor_fizik` ile çizimsiz dene: `hepsiDuruyor` ve son konumlar sayıyla gelir.
- Hatırla: `density` varsayılanı 500'dür, cisim suda yüzer; batsın istersen 1000 üstü ver. Hızlı küçük mermi için cisim değil `raycast` kullan (sürekli çarpışma yok; 0,1 m cisim 10 m/s üstünde ince duvardan geçebilir).

## Modeller (blender/assets.py)
`ASSETS = {'ad': (doku boyu, işlev, hedef üçgen[, pay])}`; işlev `k` kurucusunu alır: `k.box(ölçü, merkez, dönüş, mat=, bevel=)`, `k.cyl(r, boy, merkez, dönüş, mat=)`, `k.ball(r, merkez, mat, ölçek)`, `k.lathe([(r, z)...], dilim, merkez, dönüş, mat)`, `k.tube([noktalar], r, mat)`, `k.grid(f, nu, nv, mat, thick=)`. Malzemeler: `wood paint metal glow rubber fabric bark`. İşlev `dict(cyl=[(x, y, r)])` ya da `dict(boxes=[(x, y, yarıx, yarıy)])` döndürürse haritada katıdır; `kalin=` altından geçilebilen platform yapar. `**DOGA` hazır doğa varlıklarını ekler. Zemin z = 0, yüz +Y.

### Hazır model almak
`gametor al model.glb ad --boy 2 --lisans CC0-1.0 --kaynak <adres>` (MCP: `gametor_al`) glb, obj, fbx, stl, ply ve blend alır; ölçekler, üçgenini azaltır, dokusunu oyunun ışığına göre pişirir. Kayıt `blender/modeller.json`. `k.model(dosya, boy, yon)` ile kendi parçalarınla birleştirebilirsin. Kaynaklar: Blender eklentileri, MakeHuman/MPFB (insan), Infinigen (doğa, iç mekân), Poly Haven ve Khronos örnekleri, görüntüden model üretenler (TRELLIS.2, TripoSG; NVIDIA ekran kartı ister). Her modelin lisansını kaynağından doğrula; bilinmeyen lisanslı modeli koyma. İskelet ve animasyon alınmaz.

## Haritalar (blender/maps.py)
`MAPS = {'ad': dict(title, seed, size, tone='moss'|'autumn', engebe, density, stream, stream_w, level, pond, hills, roads, places, duraklar, props)}`. `duraklar=[dict(id, at=(x, y))]` oyuncu başlangıcıdır: verildiği yerde durur, çevresi düzleştirilir. Yol, dere ve gölet isteğe bağlıdır. `AYAR = dict(dunya='acik', zeminler=['kum', 'kaya', 'kaya', 'kum'], gok=...)` masa üstü yerine gökyüzlü açık arazi kurar (örnek: `ornekler/gulle`); hazır zeminler: kum kaya kar beton asfalt parke cim. `kumul=(yükseklik, dalga)`, `serp=[(varlık, adet, enküçük, enbüyük)]`. `props`: `(varlık, x, y, yaw, ölçek[, kot])`; kot verilirse nesne ilk durağa göre o yükseklikte durur. Alanların örneği: `ornekler/*/blender/maps.py`.

## Deneme senaryosu (`gametor_dene`)
```json
[{"oyna": true}, {"girdi": {"y": -1}, "sure": 1}, {"girdi": {"y": -1, "jump": 1}, "sure": 0.3},
 {"birak": true, "olc": "__g.me.p", "kare": "zipladi"}, {"olunca": "__g.state === 'res'", "enfazla": 20}]
```
`girdi` bırakılana dek basılı kalır. `kur` sahneyi hazırlayan JS'dir (`__g.sh`, `__g.app` ve `expose` alanları). `bekle_deger` ile beklenen değeri yaz; tutmazsa `hatalar`a düşer. `dokunmatik: true, w: 412, h: 915` telefon düzenidir.

## Yapma
- `motor/` içini tek oyun için değiştirme; oyuna özgü olanı oyunda tut.
- `oyun.json` `adres` ve `kimlik` alanlarını yayımlanmış oyunda değiştirme: kayıtlar silinir.
- Aynı anda iki pişirme başlatma. `public/`, `work/`, `build/` üretilmiş dosyalardır, elle düzenleme.
- Dış ağa istek atma; oyunlar çevrimdışıdır.

## Sınırlar
Harita tek yükseklik katmanıdır: mağara tavanı ve çok katlı iç mekân yok. Harita bütün yüklenir (~100-150 m); parça parça yüklenen büyük dünya yok. Ağ üzerinden çok oyunculu yok. Fizikte dışbükey olmayan gövde ve sürekli çarpışma yok; telefonda ~60 uyanık cisim hedefle. Windows paketi yalnız Wine'da açıldı ve 3B alan siyah kaldı; gerçek Windows ve iOS cihazda sınanmadı.

## Açık dünya şehri
Harita pişirilmez; şehir açılışta plandan kurulur. Çalışan örnek: `ornekler/sehir` (`src/plan.js` planı, `src/main.js` oyunu).

```js
const p = new SehirPlani({ tohum: 7 }).kesit('ana', { serit: 2, en: 3.25, kaldirim: 3.4, hiz: 14, isik: true });
p.izgara({ xs: [-80, 0, 85], zs: [-50, 35], ana: { x: [1], z: [0] }, boz: 6 }); const ag = p.kur(); ag.arsala();   // kesit 'ara' da tanımlı olmalı
new Shell({ map: { ag, gok: new Gok({ saat: 9, hava: 'parcali' }) }, cizici: SehirCizici, audio: SehirSes, karakterler: ['sivil1', 'oyuncu'], ... });
```

Görünüm (hepsi hazır gelir, ek kod gerekmez):
- **Kademeler:** `low`, `mid`, `high`, `ultra` (`SEHIR_KADEME`). Ultra masaüstü içindir: yaprak yaprak ağaç, 4096 gölge, uzun görüş, kare hızı sınırı yok. Yeni özellik yazarken telefona göre kısma; kademe değeri ekle.
- **Işık:** `IsikHacmi` seken ışığı ve gök görünürlüğünü 3B dokuda tutar; şehirde renk eğrisi AgX'tir, temas gölgesi derinlikten gelir (`ao`, low'da kapalı).
- **Ağaç ve ot:** oyun.json `"agaclar": ["tree_small_02", ...]` (en çok 3, Poly Haven CC0). `gametor agac`, sonra `gametor paketle agac`. Yeni tür için `blender/taranmis.py` içindeki `TUR` tablosuna satır ekle. Dosyalar yoksa çizilmiş ağaca düşer ve konsola uyarı yazar.
- **Zemin çözünürlüğü:** oyun.json `"zeminBoy": 2048` masaüstü (bc7) dokularını tam boy pişirir, telefon en çok 1024 alır; yalnız zemini yenilemek için `gametor paketle zemin`.
- **Bina biçemi:** `BICEM` satırında `cikma` (kapalı çıkma), `sove` (pencere sövesi), `silme`, `balkon`, `dukkan`, `cati`.
- **Sokak eşyası:** `ESYA` tablosundaki adlar `gametor kaynak al <ad>` ile projeye alınırsa kaldırıma dağılır; elle koymak için `B.esyaKoy(ad, x, z, yaw)`. Alınmayanlar çizilmez.
- `gok.hava('yagmur')` havayı yumuşak değiştirir: acik, parcali, kapali, yagmur, firtina, sisli. `gok.adim(dt)` her karede.
- Silahsız `Kisi` ve `Kalabalik` yürüyüşünü `js/yuruyus.js` üretir (karakterin boyuna, hızına ve tarzına göre; basan ayak kaymaz). Tarz karakter tarifinden gelir (`erkek`, `kadin`, `yasli`); elle: `new Kisi(rd, ad, { stil: { ...STIL.erkek, egim: 6 }, tohum: 3 })`. Hazır klip istersen `yuru: 'yuruResmi'` ver.
- `Trafik` ve `Yayalar` yürütür, `AracCizer` ve `Kalabalik` çizer. `trafik.al(c)` aracı trafikten çıkarır, `new Vehicle(world, otoTarif(ad))` sürülür yapar.
- Hazır araçlar: `blender/assets.py` içinde `from hazir_arac import ARACLAR`. Hazır insanlar: `sivil1`..`sivil9`, `oyuncu`.
- Giysi rengi: `boya={'parça': dict(ust='#..', alt='#..', cizgi='#..', kareli='#..')}`. CC0 olmayan giysi parçası üretimi durdurur.
- `gametor zemin` dokuları indirir; sonra `varlik`, `karakter`, `paketle`.

## Kapalı mekân ve 2.5B platform (yazılı haritadan, pişirmesiz)
Bölüm bir ASCII haritadan açılışta kurulur (171×20 kare ~0,25 sn), ışık canlıdır; Blender yalnız karakter ve eşya için çalışır. Harita değişince yeniden pişirme yok: `derle --dev` yeter. Çalışan örnek: `saye3d` (motorun yanındaki ayrı depo).
```js
const B = new Bolum(HARITA, { tema: 'sarnic', su: 4 });            // eşit uzunlukta satırlar; işaretleri B.bul('G') ile al
B.isiklar.push({ p: [5, 9, -4], renk: [1, .47, .13], guc: 6, r: 11, titre: .2, hava: .5, golge: true }); // durağan
new Shell({ map: B, cizici: SahneCizici, karakterler: ['saye'], audio: sesPaketi({ ad: ['step_1.wav'], ortam: 'su.ogg', yanki: 2.4 }), ... });
const me = new Platformcu(B), b = new Bekci(B, 88, 6), s = new Sandik(B, 28.5, 6), atki = new Serit({ n: 12, boy: .6, renk: [.15, .008, .006] });
// scene(): { dyn, kisiler, isiklar: [...], seritler: [atki], halkalar: [[x, z, an, guc]], sis, ortam, huzme: .045 }
```
- `Platformcu`: koşu, geç/erken zıplama payı, zincir, kenara tutunma, yuvarlanma, çömelme, sandık itme; `hal` yer | zincir | asili | cik. `Bekci`: devriye → bak → kovala, `duy()`, `gorur()`.
- Işık: en çok 16 canlı (yakın ve `oncelik`li olan seçilir), 4'ü gölge haritalı. `koni` + `yon` fener ışını olur; `hava` ışığın havadaki parlaklığıdır, yüksek olursa kare solar.
- Görünüm: ön yüz karanlık, arka pus parlak kalsın (siluet okunur); ışık gücünü değil rengin doygunluğunu artır.
- Sesler `public/ses`, yazı tipi `public/yazi`: paketleyici `public` içindeki her şeyi alır. `public/` git dışıdır.
- Çizgi film oranı: `karakterler.py` içinde `kafa` (ör. 1.75) ve `boy`.
- `SahneKamera`: yandan bakış kamerası. `boy` kadrajın metre olarak yüksekliği (1,1 m'lik kahraman için 10-11; daha dar kadraj kullanıcıya "çok yakın" geldi). Gidilen yöne boşluk bırakır, düşerken aşağıyı gösterir, `tehlike` listesindeki yakın düşmanı kadraja alır; doğunca `don: true`. Sis başlangıcını kameraya bağla: `sis: { bas: cam.d + 1.4 }`.
- `Shell({ ayarlar: [{ ad: 'Kamera', anahtar: 'kamera', secenek: [[1, 'Normal'], [1.25, 'Geniş']], varsayilan: 1 }] })`: ayarlar ekranına oyunun kendi seçeneği; değer `sh.save.kamera`.
- Örgü, kuyruk, zincir gibi sallanan parça: `Serit`i çizmeden ip olarak kullan (`serit.p` noktaları), üstüne küçük modeller diz (saye3d/src/main.js: `orgu`).
- `karakter ad --onizle` önden, yandan ve arkadan üç kare çıkarır; pişirmeden önce bunlara bak.
