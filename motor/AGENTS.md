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
İskeletli animasyon yok (parçaları kodla oynat). Harita tek yükseklik katmanıdır: mağara tavanı ve çok katlı iç mekân yok. Harita bütün yüklenir (~100-150 m); parça parça yüklenen büyük dünya yok. Ağ üzerinden çok oyunculu yok. Fizikte dışbükey olmayan gövde ve sürekli çarpışma yok; telefonda ~60 uyanık cisim hedefle. Windows paketi yalnız Wine'da açıldı ve 3B alan siyah kaldı; gerçek Windows ve iOS cihazda sınanmadı.
