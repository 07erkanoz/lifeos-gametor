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
| Macera (Mario tarzı, ormanda) | maceraOyunu | `ornekler/cinar` |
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

### Telefonda hız ölçmek
`gametor telefon [--kur] [--q "bench=1&q=high"]`: altı durakta kare hızı. Yeniden kurmadan denemek için sorguya ekle: `nogov&olcek=1` (çözünürlük sabit), `sn=2.5` (durak süresi), `t.<alan>=<değer>` (kademe alanı: `t.ms`, `t.refl`, `t.moss`, `t.px`...). Isınan telefon %20-30 yavaşlar: karşılaştırmada ilk ayarı sonda bir daha ölç. Otomatik ayar 60-72 kare/sn'yi tutmak için çözünürlüğü indirip çıkarır.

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
- **Şehir merkezi:** oyun.json `"cepheler": true` (ambientCG CC0 fotoğraf cepheler, `paketle` indirir; yalnızı `paketle cephe`) ve harita seçeneği `merkez: 0..1` ya da `(x, z) => 0..1`: fotoğraf cepheli kuleler, ışıklı çatı kenarı, reklam panosu, neon tabela. `panolar: ['AD', ...]` pano adları (gerçek marka yazma). Yeni cephe: `pipeline/cepheler.json` satırı (`sutun`, `kat` karodaki pencere sayısı, `h` kat yüksekliği, `kay` .5 ise hücre yarım kayık). Yan yana binalar aynı biçemi almaz; alçak biçem eklemek için `BICEM` (en çok 16).
- **Dükkân ve ev içleri:** `gametor ic` (bir kez, Blender; bütün oyunlar `motor/ortak/ic` paylaşır), sonra oyunda `gametor paketle ic`. Vitrinlerin ve pencerelerin ardında derinlikli gerçek oda görünür; dükkân türü tabelayla uyuşur (`sehirciz.js` `TABELA_IC`). Yeni oda: `blender/ic_mekan.py`, modelleri `pipeline/ic.json`. Paket yoksa camlar düz çizilir.
- **Lekeli/tekrarı belli yüzey:** `maps.py` `AYAR = dict(duzle={'foto_white_plaster_02': .85}, ...)` iri lekeyi açar, ince dokuyu korur; sonra `paketle zemin`.
- **Sokak eşyası:** `ESYA` tablosundaki adlar `gametor kaynak al <ad>` ile projeye alınırsa kaldırıma dağılır; elle koymak için `B.esyaKoy(ad, x, z, yaw)`. Alınmayanlar çizilmez.
- `gok.hava('yagmur')` havayı yumuşak değiştirir: acik, yaz, tul (ince tül bulut), parcali, kapali, yagmur, firtina, yagmursonu (gökkuşağı), sisli; ikinci değer `true` ise hemen. `new Gok({ degisken: 3 })` havayı yaklaşık üç dakikada bir kendisi değiştirir (`HAVA_AKIS`: hangi havadan hangisine). `gok.adim(dt)` her karede.
- Gökyüzü: bulutlar hacimlidir (`bulut.js`), örtü/kalınlık/tür/tül hava değerlerinden gelir (`HAVA` alanları `bulut kalin tur tul kusak`), yere gölgeleri düşer, güneş ve ay ışığını alır. Kademe alanı `bulut: [harita boyu, karo, 3B gürültü, karede kaç karo]`. Fotoğraf gök koyma: saatle ve havayla değişmez.
- Güneş ışıması, huzme ve mercek izi kendiliğinden vardır; sahnede `mercek: [ışıma, yıldız ışını, mercek izi]` ile kısılır, `[0, 0, 0]` kapatır.
- **Gerçek yer (OpenStreetMap):** oyun klasöründe `gametor semt <ad> --merkez enlem,boylam --en 760 --boy 760` → `harita/<ad>.json`. Komut OSM'de eksik binaları Microsoft bina izlerinden, gerçek ağaç ve çalıları Meta/WRI taç yüksekliğinden kendisi ekler (`pipeline/acik.py`; sunucuya ulaşılamazsa uyarır, yalnız OSM kalır). `ag = new SemtAgi(H, { plaj, doldur, maki })` yolları, evleri, kıyıyı, antik duvarı ve parkı kurar; `Shell({ map: { ag, gok }, cizici: SehirCizici })`. `maki` (0-1) evlerden uzak boş araziyi makilik yapar; `doldur` (0-1) boş arsalara UYDURMA ev koyar, gerçek yerde kullanma; kat sayısı ve cephe haritada yoktur, tahmindir. Hazır parçalar: `antikSutun`, `orenKur`, `bazilikaKur`, `tiyatroKur`, `palmiye`, `begonvil`, `semsiye`, `tekne`, `kaya`. Haritadaki `kaynak` metninin tamamı oyunun künyesinde ŞART: OSM ve Microsoft (ODbL), Meta/WRI (CC BY 4.0). Google Haritalar yalnız gözle karşılaştırmak içindir, ondan çizim ya da koordinat alınmaz. Örnek: `ornekler/side`.
- **Kalabalık çeşitliliği:** `Kalabalik` her kişiye `KUMAS` renklerinden üst giysi ve alt parlaklığı verir (`new Kisi(rd, ad, { kumas: [r, g, b, alt] })`; `null` dokudaki hâli). Üst ve alt kumaşın rengi `paketle karakter` sırasında ölçülür; ayırt edilemeyen model boyanmaz. Kişi modeli başına APK'ya ~7,5 MB gelir: 20 model + renk yeterlidir.
- **Telefona hızlı kurulum:** `python3 ../../motor/pipeline/telefon_kur.py <yeni.apk> <kurulu apk'nın kopyası> <paket>` yalnız değişen baytları gönderir (kod değişikliği ~0,4 MB, 20 sn). Kurduktan sonra APK'nın kopyasını sakla.
- **Adreno tuzağı:** köşe gölgelendiricisinde 1/32767 gibi çok küçük çarpan sıfıra yuvarlanabilir; ölçeği normalize öznitelikle ver. Dal içinde türev alma, `textureGrad` kullan. Telefonda ayıklama: `?tanim=AD` her programa `#define AD` ekler.
- **Gerçek insanlar (önce bunu kullan):** `gametor insanlar [süz]` 115 hazır karakteri listeler (Microsoft Rocketbox, MIT). Adı `oyun.json` "karakterler"e ve `Shell({ karakterler })` içine yaz, `gametor karakter <ad>` + `gametor paketle karakter`; indirme kendiliğinden, pişirme yok. Fotoğraf dokulu, gerçek insandan kayıtlı yürüyüş, koşu ve bekleme (`hareket/insan.json`, yeni klip: `hareket/insan-klipler.json`). `kisi.hal('konus'|'dinle'|'bekle'|'bak')`; `new Yayalar(ag, { adet, duran })` duran ve konuşanları ekler. Künyeye "Microsoft Rocketbox, MIT © 2020 Microsoft" yaz.
- **Birinci şahıs elleri ve silah (önce bunu kullan):** `oyun.json` `"elsetleri": ["tabanca", "durbunlu"]`, sonra `gametor elseti` + `gametor paketle karakter` (Blender gerekmez). `const kol = new ElSeti(rd, 'tabanca')`; `kol.tak(ad)`, `kol.ates({ surgu })` (dönen: yeniden atışa kadar sn), `kol.doldur(bosMu)`, `kol.indi(hiz)`, `kol.mesgul|doluyor|durbun|gez`. Karede `kisiler.push(...kol.ciz(dt, cam, { hiz, v, on, gez, kos, bak, fov, zemin }).kisiler)`. Ses ve mermi sayısı `kol.olay = (ad, k) =>` ile klipten gelir (`shell mag_out mag_in ammo bolt_back bolt_forward slide_release kovan`); sayaçla tahmin etme. His ayarı `EL_SILAH` ya da üçüncü parametre. Bakış tepmesi `cam.tepme(yukarı, yana)`, `cam.pitch`'e ekleme. Kendi setin: `gametor elseti dosya.glb ad` (tek GLB: iskeletli kol + parçaları ayrı düğümlü silah + Idle/Fire/Reload klipleri; Muzzle, SightRear, SightFront, Eject boş düğümleri). Künye: "FPS kolları ve silahlar: Valle Morta, MIT © 2026". `Kollar` + `kavra` yalnız başka eşya (kürek, fener) içindir.
- **Hazır nişancılık (önce bunu kullan):** her haritaya (şehir, üs, zindan) girer. `ns = new Nisanci({ sh, world, me, silahlar, hedefler: () => [...], olay })`; düğmeler `Shell({ buttons: { ..., ...NISANCI_DUGME }, look: (x, y) => ns.acik ? ns.bak(x, y) : cam.look(x, y) })`; `ns.ac(yaw)`, `ns.kapat()`, `ns.sonraki()`; adımda `ns.step(dt, i)` (yürümeyi de yapar), karede `const n = ns.ciz(dt); kisiler.push(...n.kisiler); dyn.push(...ns.dyn(dt)); return { ...sahne, ...n.sahne }`. Hasar, can, mermi, nişangâh, tepme, dürbün ve dokunmatik düzen hazır. Hedef: `{ g: Kisi, p, sag, vuruldu(zarar, v) }`. Silah ayarı `NISANCI_SILAH`. Olaylar: `ates adim duvar oldu ceteBitti`.
- **Silahlı grup:** `cete = new Cete({ ns, merkez: [x, z], uyeler: [{ ad: 'Male_Adult_02', silah: 'tabanca' }], zorluk: 'kolay'|'orta'|'zor' })`; `cete.step(dt)`, `const q = cete.ciz(dt, eye)` (kisiler, dyn), hedeflere `...cete.uye` ekle, `cete.ses(p, R)` gürültüyü duyurur. Yol ağını yalnız çevresi için kurar. Çalışan örnek: `ornekler/sehir` (X silah).
- Silahsız `Kisi` ve `Kalabalik` yürüyüşünü `js/yuruyus.js` üretir (karakterin boyuna, hızına ve tarzına göre; basan ayak kaymaz). Tarz karakter tarifinden gelir (`erkek`, `kadin`, `yasli`); elle: `new Kisi(rd, ad, { stil: { ...STIL.erkek, egim: 6 }, tohum: 3 })`. Hazır klip istersen `yuru: 'yuruResmi'` ver.
- `Trafik` ve `Yayalar` yürütür, `AracCizer` ve `Kalabalik` çizer. `trafik.al(c)` aracı trafikten çıkarır, `new Vehicle(world, otoTarif(ad))` sürülür yapar.
- **Hazır araçlar (önce bunu kullan):** `blender/assets.py` içinde `from arac_paketi import FILO; ASSETS = {..., **FILO}`, `oyun.json` `"araclar": true`, sonra `gametor varlik` + `paketle shared`. 15 gerçek model (sedan, hatchback, SUV, station, minivan, pikap, panelvan, iki kamyon, ambulans, otobüs, taksi, polis, çöp kamyonu; adlar `f_sedan` …). Oyunda `new Trafik(ag, { tur: FILO })`, `new AracCizer(ag, { world, filo: FILO })`, sürmek için `otoTarif('f_sedan')`. CC BY 4.0: künyeye `FILO_KUNYE` ekle. Yeni model: `pipeline/araclar.json` satırı (dosya, ön yönü `on`, `boy`, boyanacak malzeme `boya`; tekerler ve iç kısım kendiliğinden ayrılır), pişirince `node pipeline/filo.mjs <oyun>/work/assets`. Kendi üretimimiz sade araçlar: `from hazir_arac import ARACLAR`.
- **Sokak kiri:** `oyun.json` `"cop": true` + `gametor paketle cop`. Oluğa ve kaldırıma çöp, yaprak, izmarit birikir; rüzgârla gazete ve poşet sürüklenir, geçen araç yaprağı ve tozu kaldırır; asfaltta yağ, kaldırımda sakız lekesi. Harita seçeneği `kir: 0` tertemiz, `1` olağan, `2` bakımsız. Araçların etkisi için sahneye `ruzgarci: trafik.arac` ver. Görüntüler `pipeline/cop.py`, türler `js/kir.js` `COP`. Hazır insanlar: `sivil1`..`sivil9`, `oyuncu`.
- Giysi rengi: `boya={'parça': dict(ust='#..', alt='#..', cizgi='#..', kareli='#..')}`. CC0 olmayan giysi parçası üretimi durdurur.
- `gametor zemin` dokuları indirir; sonra `varlik`, `karakter`, `paketle`.

## Hazır platform oyunu (tarifle, kodsuz)
Yandan görünen bir oyun istenirse önce bunu kullan: `gametor yeni <klasör> "<ad>" --tur platform`. Yazacağın iki şey var: harita (`src/harita.js`) ve tarif (`src/main.js`). Kural kodu yazma; eksik olan ve başka oyunlara da yarayacak davranışı motora ekle.
```js
platformOyunu({
  ad: 'Yerebatan', giris: '...', yazi: 'yazi/X.ttf', harita: SATIRLAR, tema: 'sarnic', su: 4,          // tema: 'sarnic' | 'magara' | (A, b, R) => {...}
  bolum: { karanlik: .85, kemer: 13.2, esya: ['wine_barrel_01'], kuyu: 27, sis, ortam, isikRenk },                    // esya: motorun boş yerlere serpeceği modeller; kuyu: tavandaki ışık ağızlarının aralığı
  oyuncu: { kisi: 'saye', siluet: 1, parla: 5, takilar: [...] },                                         // siluet 0-1: gövde kapkara, kırmızı kumaş ve parlayan yerler kalır
  bekci: { kisi: 'kandilci', takilar: [{ tur: 'asa', id: 'asa', asili: 'fener', uc: [0, .825, -.27], isik: { renk, guc: 30, r: 12.5 } }], renkler: { sakin, suphe, dal } },
  sozler: { 1: ['anlatim/a.mp3', 'metin'], kapi: [...] }, hatiralar: [[ses, metin]], yerler: ['ad'], sesler: { ad: ['step_1.wav'], ortam: 'su.ogg' },
  adlar, ipuclari, modeller, kamera, ayarlar, kur(oyun), adim(oyun, dt, giris), sahne(S, dt, oyun), olay(ad, veri, oyun) })
```
- Harfler: `P` başlangıç, `E` çıkış, `K` kontrol, `C` sandık, `L` kol, `H` kapı (alt alta; kol en yakınını açar), `G` nöbetçi, `F` yem ışığı, `1-9` söz, `M` hatıra, `p` yer adı, `D` damla, `I` saklanma sütunu, `|` zincir, `=` tahta, `#` taş. Zincirin üst ucunun hemen yanında `#` kenar olsun; oyuncu oraya geçer.
- Motorun kendi yaptıkları: kandil/kristal yerleşimi, kuyu ışıkları, arka mimari, eşya serpme, ilk gerektiği anda ipucu, kamera, kontrol noktası, ölüm, sonuç, sesler (`step`, `jump`, `land`, `chain`... adlı dosya varsa çalar), gölge.
- `bolum.karanlik` (0-1): 0 her yer kandilli, .85 ışık yalnız oyuncunun çevresinde ve ince eğik huzmelerde (gizemli hava). Basılacak kenarlar karanlıkta da okunur kalır.
- Kamera: `boy` 21 m, en az 37 m genişlik; `on` 1'den küçükse kadraj payıdır (.23: oyuncu geride durur, ilerisi görünür). Önüne sütun koyma (`onde` 0): oyun alanını kapatır.
- Çizgi film/tasvir başı: gerçek yüz yerine `k.yonta(r, f(az, e), yer, malzeme)` ile tek parça yont (saye3d/blender/karakterler.py `bas`); siluette yüzü profil anlatır.
- Takılar (`Takilar`): `orgu` (boğum dizilen ip), `serit` (atkı, flama), `fener` (elde taşınan ışık; el meşgulken belde), `asa` (ucunda sallanan yönlü fener). Platform dışında da çalışır: `new Takilar(kisi, liste).ciz(S, dt, { p, q, v, yon })`.
- Gölge perdesi kendiliğindendir: her kişinin gölgesi onu en çok aydınlatan iki gerçek ışıktan arkaya düşer. Eşyada `golge: 'perde'`; kapatma `S.perde = false`.
- Eşya: `from sahne_esya import SAHNE` (kapı, kol, kandil, kristal, sandık, fener, asa, kavanoz, örgü). Yeni tema: `TEMA.ad` ve havası `TEMA_HAVA.ad`; ışık `b.isiklar`, süs `b.susler`; hazır parçalar `tasOrgu`, `sutun`, `kemer`, `galeri`, `sarkik`, `serp`.

## Hazır macera oyunu (Mario tarzı, dış mekân)
Orman, vadi gibi gerçek ışıklı bir dış mekânda koş-zıpla oyunu istenirse bunu kullan. Örnek: `ornekler/cinar` (hikâye ve tarif `src/main.js`, düzen `src/bolum.json`, manzara `blender/maps.py`).
```js
maceraOyunu({ ad, giris, harita: 'vadi', bolum, oyuncu: { kisi: 'cinar', stil: 'erkek' },
  hikaye: { giris: [{ x, y, uzak, metin }], yol: [[x, metin]], tohum: [metin], son: [metin], sonEksik: [metin] }, ipuclari: { buyu, fener },
  kural: { can: 3, buyuk: 1.24, canPalamut: 50 }, hava: 'orman', kamera: { dist: 17.5 }, kur, adim, sahne, olay })
```
- `bolum.json` tek kaynaktır: `maps.py` sabit parçaları (`tablalar`, `kutukler`, `son`) haritaya pişirir, oyun gerisini canlı çizer. Kutuları, düşmanları, palamutları değiştirince yeniden pişirme yok; sabit parça ya da dere değişirse `harita` + `paketle`.
- Alanlar: `kutular [[x, y, tur]]` (`k` büyükken kırılır, `?` palamut, `m` büyüten mantar, `t` taş), `zipzip`, `tablaOynar {a, b, sure}`, `curuk` (basınca düşer), `dusmanlar {tur: bocek|tirtil|salyangoz|kutukcuk|kurbaga|kirpi|ari, x, gez, y}` (kirpi dikenli, ezilmez; kurbağa zıplar, salyangoz yavaştır; aynı türü art arda dizme, yeni tür: `maceraDusman.js` + `blender/macera_dusman.py`), `palamutlar`, `tohumlar`, `fenerler` (kontrol noktası). y'ler ilk durağın kotuna göre metre; kutu altı 2,6 en rahat yükseklik.
- Varlıklar `from macera_esya import MACERA`; ağaç taçları `AYAR['tac'] = TAC`. `serit=(y0, y1)` bitkiyi yalnız kameranın gördüğü kuşağa serper: uzun ve dar bölümde aynı sayıyla sık orman.
- `gorus=.27`: kamera tarafındaki bitki ve kaya oyun hattını örtmeyecek boyda kalır (kamera yüksekliği / uzaklığı). `kenar=2`: tepeler harita sınırına kadar yüksek durur; ufuk düzlemi görünmesin diye arkaya ve iki uca `hills` ile sırt koy.
- Uzak pus `WEATHER.orman`; sahne `sisBas` alanı pusun başladığı uzaklıktır (macera türü bunu oyun hattının arkasına koyar).
- Kalın gövdeli ağaçta taç kapkara çıkarsa ışık örneği gövdenin içindedir: `AYAR['isik_yuksek'] = dict(dev0=(yükseklik, güneşe doğru kayma))`.
- Orman fonu: `AYAR = dict(dunya='acik', gok=dict(resim='<Poly Haven orman gökyüzü>', dag=0, tepeler=0))`.
- Bölüm bitirilebilir mi: `ornekler/cinar/tests/bolum.test.mjs` demet aramasıyla oynar (tarayıcı gerekmez). Bölümü her değiştirdiğinde çalıştır.
- Zıplama 3,9 m yüksek, ~5,5 m uzun; mantar ~6,3 m fırlatır.

## Canlı deniz ve su altı (haritasız, pişirmesiz)
Deniz, sualtı, balık, köpek balığı, dalış oyunu istenirse bunu kullan. Örnek: `ornekler/lokma` (bütün oyun `src/main.js` tarifinden ibaret).
```js
oburOyunu({ ad, giris, kisiler: ['yuzucu1'], deniz: { x0, x1, taban: [[x, y]...], serpme: [...], esya: [...] }, fon: [...],
  kural: { baslangic, canlilar: [{ tur: 'hamsi', adet: 420, grup: 60, x: [a, b], y: [a, b] }], insanlar, coplar, altinlar, sandiklar, inciler, bolgeler, gorevler }, kur, adim, sahne, olay })
```
- Başka tür bir deniz oyunu: `const D = new Deniz({...}); new Shell({ map: D, cizici: DenizCizici, scene: () => ({ eye, target, fov, toplu, kisiler, ... }) })`. Hareketli her şey `Toplu.ekle(id, p, q, boy, faz, genlik, cene, egil, r, g, b, parla)` ile verilir, tür başına tek çizim çağrısı olur.
- Yüzey y = 0, oyun düzlemi z = 0, kesit camı z = `on` (4 m): camın önü hava, arkası su; kamera z+ yönünde durur, su altı ve su üstü aynı karede görünür. `taban` eğrisi oyun hattınındır, arkadaki sırtlar kendiliğinden yükselir ve yüzeye çıkmaz. `D.taban(x)`, `D.yuk(x, z)`, `D.su(x, t, z)` çizimdeki dalgayla aynı yüksekliği verir.
- Kendiliğinden gelenler: derinlikle soğuyan ışık, tabandaki kostik, güneş huzmesi, su yüzünün alttan (Snell penceresi) ve üstten görünüşü, kıyı köpüğü, ıslak kum, asılı zerrecik, gölge. Su altında kırılma dalgası ve kenar koyuluğu. Ayar: `renk: { sig, derin, isik, gorus, kalin (suyun asgari kalınlığı, m), onKostik, zerreBoy }`, sahnede `huzme`, `kostik`, `zerre`, `suRenk`, `kirilma`, `suKenar`, `pus`.
- Keskin fotoğraf göğü: `gametor kaynak al <gökyüzü> --coz 16k`, sonra `maps.py` `gok=dict(resim, gunes, dilim=dict(resim='<ad>_16k', alt=(1, 61), en=112, olcek=1.55))`. Kameranın baktığı parça ayrı dokuya (`gokd`) girer, bulutlar ağır ağır kayar; `olcek` dar açılı kameraya daha geniş gök sığdırır, `mor` mora kaçan maviyi düzeltir.
- `serpme`: `{ id, adet, x, z, y: [kot aralığı], boy, obek: 0-1 (kümelenme), one: öne yığılma, egim, gom, sal: salınım, yat: yüzeye yaslanma, sabit }`. Kademe sıklığı kendisi ayarlar.
- Kıvrılma ekran kartında yapılır, iskelet gerekmez: `modeller: { ad: KIVRIM.balik | yunus | kanat | kus | can | bitki | kol }` ya da `{ kiv: [tür, dalga sayısı, baş payı, gövde payı, kanat eşiği], cene: { y, z, aci } }`. Model düz duruşta, baş +Y, boyu 2, merkezi orijinde olmalı.
- Dokunmatik: `Shell({ dokunma: { topuz: 'sol', yari: 'hizlan' } })` sol yarıda parmağın altında beliren topuz, sağ yarının tamamı tek düğme verir (ekranda düğme çizilmez); oburOyunu bunu kullanır. `Yuzucu.adim(dt, { x, y, hizlan, dumen: 1 })` y yukarı artıdır (Shell'in `ctl.read().y`'si aşağı artıdır, çevir); `dumen` yatay kilit verir. Topuz tabanını parmağın peşinden kaydırma ve dümeni ava doğru kırma: ikisi de denendi, yön kullanıcının elinden çıktı. `gorevYeri()` görev okunun hedefidir.
- Fizik ve davranış çizimsizdir, tek başına kullanılır ve node'da sınanır: `Yuzucu` (yüzme, kaldırma, sudan sıçrama), `Suru` (boids), `OburSim`. Kabarcık/ışıltı/mürekkep parçacığı: `parts.emit(p, v, boy, renk, ömür, g, tur)`; tur 1 kabarcık, 2 ışıltı, 3 mürekkep.
- Gökyüzü: `maps.py` `AYAR['gok'] = dict(resim='<gametor kaynak al ile alınan puresky>', gunes=(x, y, z), boy=4096, guc=2.1)`; aynı güneş yönü `deniz.gunes`. Zeminler sırayla kum, kaya, çakıl, mercan döküntüsü.
- Sınama: `node --test motor/tests/deniz.test.mjs`; otomatik oyuncu `oburOtomatik(sim)`; telefonda `?bench` bununla oynar.

## Kapalı mekân ve 2.5B platform (yazılı haritadan, pişirmesiz)
Bölüm bir ASCII haritadan açılışta kurulur (171×20 kare ~0,25 sn), ışık canlıdır; Blender yalnız karakter ve eşya için çalışır. Harita değişince yeniden pişirme yok: `derle --dev` yeter. Çalışan örnek: `saye3d` (motorun yanındaki ayrı depo).
```js
const B = new Bolum(HARITA, { tema: 'sarnic', su: 4 });            // eşit uzunlukta satırlar; işaretleri B.bul('G') ile al
B.isiklar.push({ p: [5, 9, -4], renk: [1, .47, .13], guc: 6, r: 11, titre: .2, hava: .5, golge: true }); // durağan
new Shell({ map: B, cizici: SahneCizici, karakterler: ['saye'], audio: sesPaketi({ ad: ['step_1.wav'], ortam: 'su.ogg', yanki: 2.4 }), ... });
const me = new Platformcu(B), b = new Bekci(B, 88, 6), s = new Sandik(B, 28.5, 6), atki = new Serit({ n: 12, boy: .6, renk: [.15, .008, .006] });
// scene(): { dyn, kisiler, isiklar: [...], seritler: [atki], halkalar: [[x, z, an, guc]], sis, ortam, huzme: .045 }
```
- `Platformcu`: koşu, geç/erken zıplama payı, zincir, kenara tutunma, yuvarlanma, çömelme, sandık itme; `hal` yer | zincir | gec | asili | cik; `kisi.platform(dt, me)` hepsinin hareketini verir. Zincir sarkaçtır: sağ/sol sallar, bırakınca hız oyuncuda kalır. `Bekci`: devriye → bak → kovala, `duy()`, `gorur()`.
- Işık: en çok 16 canlı (yakın ve `oncelik`li olan seçilir), 4'ü gölge haritalı. `koni` + `yon` fener ışını olur; `hava` ışığın havadaki parlaklığıdır, yüksek olursa kare solar.
- Görünüm: ön yüz karanlık, arka pus parlak kalsın (siluet okunur); ışık gücünü değil rengin doygunluğunu artır.
- Sesler `public/ses`, yazı tipi `public/yazi`: paketleyici `public` içindeki her şeyi alır. `public/` git dışıdır.
- Çizgi film oranı: `karakterler.py` içinde `kafa` (ör. 1.75) ve `boy`.
- `SahneKamera`: yandan bakış kamerası. `boy` kadrajın metre olarak yüksekliği (varsayılan 21; 17 bile 10-11 kullanıcıya "çok yakın" geldi). Gidilen yöne boşluk bırakır, düşerken aşağıyı gösterir, `tehlike` listesindeki yakın düşmanı kadraja alır; doğunca `don: true`. Sis başlangıcını kameraya bağla: `sis: { bas: cam.d + 1.4 }`.
- `Shell({ ayarlar: [{ ad: 'Kamera', anahtar: 'kamera', secenek: [[1, 'Normal'], [1.25, 'Geniş']], varsayilan: 1 }] })`: ayarlar ekranına oyunun kendi seçeneği; değer `sh.save.kamera`.
- Örgü, kuyruk, zincir gibi sallanan parça: `Serit`i çizmeden ip olarak kullan (`serit.p` noktaları), üstüne küçük modeller diz; hazırı `Takilar` `orgu`.
- `karakter ad --onizle` önden, yandan ve arkadan üç kare çıkarır; pişirmeden önce bunlara bak.

### Doku takımı: bölüm başına yüzey, ışık, su (pişirmesiz)
Aynı harita ve tema, takım adı değişince başka bir dünya olur. Oyun klasöründe `dokular.json`:
```json
{ "magara": { "baslik": "Buz Mağarası", "ozet": "...", "isik": ["#d5e4ff", "#26365e"], "ortu": 0.8,
  "hava": { "sis": ["#3a5580", "#121c38", 0.034], "ortam": ["#1a2748", "#34507c"], "isik": "#ffc07a", "karanlik": 0.3, "su": ["#0f3a30", 0], "tirman": "halat", "sarmasik": 0.4 },
  "yuzey": { "tugla": "rock_wall_08", "blok": "Rock050", "tas": "Rock013", "tahta": "rough_wood", "demir": "Metal060C", "doseme": "snow_field_aerial", "kirik": "dark_rock_02", "yosun": "snow_02",
             "ip": { "doku": "Rope001", "boy": 4 }, "yaprak": { "doku": "Moss002", "renk": "#3f5c2a" }, "lav": { "doku": "Lava001", "isi": 2.5 } } } }
```
- Sekiz görev (`tugla` ... `yosun`) zorunlu, ekler serbest (toplam 16); ek yüzey kodda `{ k: b.yuzey('lav') }`. `renk` yüzeyin ortalamasını o renge çeker (ayrıntı kalır), `metal` 0-1, `isi` kendi ışıması, `boy` karonun metresi (yazılmazsa taranan gerçek boy).
- `ortu` (0-1): üste bakan her yüzeyi `yosun` katmanı kaplar; o katmana kar, ot ya da kum ver. `hava.su` ikinci sayı ışımadır: 1.6 lav, 0.35 zehirli ırmak. `isik[0]` yukarıdan inen huzmenin rengi, `hava.isik` kandillerinki.
- `hava.tirman`: `|` harfi `zincir`, `halat` ya da `sarmasik` olur; üçü de aynı sallanır. Karışık istersen `Bolum({ tirman: (z) => (z.x < 40 ? 'halat' : 'sarmasik') })`. `sarmasik` 0-1: taş kenarlarından sarkar, sütunlara dolanır.
- `gametor dokuseti [ad,ad]` indirir ve paketler (Blender açılmaz, takım başına ~10 sn); `gametor dokuseti pano [ad] --cikti work/pano` ışık altında örnek levhası çizer: önce ona bak. Kullanım: `new Bolum(HARITA, { doku: 'magara', ... })` ya da tarifte `bolum: { doku: 'magara' }`; oyunun `Bolum` seçenekleri takımdan önceliklidir.
- Dokular `gametor kaynak ara doku <kelime>` ile bulunur: Poly Haven (`rock_wall_08`) ve ambientCG (`Rock050`), ikisi de CC0.

### Yer biçimleri: peri bacası, karlı dağ, gemi içi, gök adası (pişirmesiz)
`new Bolum(HARITA, { tema: 'peri' | 'dag' | 'ada' | 'gemi' })`: aynı yazılı harita, başka yer. Açık havada haritanın kenarını `#` ile çevirme: kenar sütunları kendiliğinden sürer, `#` duvar dev bir kayaya dönüşür. Tema takımın havasından da gelebilir (`hava.tema`).
- `peri`: oyulmuş tüf evler (kapı, pencere, güvercinlik kendiliğinden), şapkalı bacalar, uzakta düz tepeli kaya. `dag`: yuvarlak kaya, kar yastığı, sarkıt, çam, koni dağ ve küçük kardeşi; `agac: 0` çamsız, `sarkit: false`. `ada`: altı köklü asılı kara parçaları, bulut denizi, balonlar. `gemi`: eğri kalas gövde, kaburga, lomboz, çit, saman, fener.
- `gok: { ufuk, tepe, gunYon, gunBoy, gunRenk, hale, ay, isikYon, isikRenk, isikGuc, yildiz, bulut, bulutRenk, bulutDeniz (kot), denizRenk, ruzgar, pus }`: verilince bölüm açık havadır; yönlü ışık yanar, kişi ve eşya gölgesi düşer, uzak dağlar pusa girer. `gunYon` diskin gökteki yeri, `isikYon` sahneyi aydınlatan yön: arkadaki ay önü karanlık bırakmasın diye ayrıdır. Eksikler `GOK`'tan dolar; kare başına `S.gok` ile değişir (gün batımı). dokular.json'da renk `'#rrggbb'` ya da `['#rrggbb', güç]` yazılır.
- `yagis: { tur: 'kar' | 'kor' | 'toz' | 'yaprak', guc, iri, renk, isi }`. `basamak: 'tahta' | 'bulut' | 'buz'`: `=` harfinin görünüşü.
- Ağın `isi` değeri 1 ise yüzey ardında ışık yanan camdır (kandil rengi), .97 dışarının ışığını geçiren cam (`gunRenk`). `ton` 0'a yakınsa üstüne kar/yosun oturmaz.
- Parçalar tek başına: `yuzeyAg` (f(u,v) → nokta; normali kendi bulur), `kayaYuz` (yüzün ön noktasını veren işlev döndürür), `ustOrtu`, `altKok`, `periBacasi`, `pencere`, `fener`, `cam`, `balon`, `arazi`, `uzakDag({ tur: 'volkan' | 'sira' | 'mesa' })`, `bulutBasamak`. Kendi teman: `tema: (A, b, R) => { ... }`.
- Koddan eşya: kurulumda `const kizak = rd.esyaAg((A) => A.kutu(...))`, karede `S.esya.push({ ag: kizak, mat: M.trs(...) })`. Blender gerekmez, ışığı ve gölgesi vardır.

### Kayak ve çığ (hazır oyun türü)
`kayakOyunu({ ad, yamac: { boy: 640, ucurum: 5, kutuk: 3, kaya: 6, kapi: 5, tohum: 4, doku }, oyuncu: { kisi, takilar }, cig: { bas: 60 } })`. Boşluk ya da sağ yarı: zıpla, havada basılı tut: geriye takla; eğil: hızlan. `kapi` fenerli geçit ve kontrol noktasıdır. Kendi yamacın: `yamac: { yukseklik: [40, 39.7, null, ...], kutukler: [{ x0, x1, y }], kayalar: [{ x, r }], kapilar: [{ x }] }` (metre başına kot, `null` uçurum).
Parçaları: `YamacBolum` (`at(x)`, `egim(x)`), `Kayakci`, `Cig`; üçü de tarayıcısız çalışır. Yeni yamacı `kayakOtomatik(b, me)` ile baştan sona kaydırıp geçilebilirliğini sına (`test/yamac.test.mjs`).

## Yarış (drift ve nitro)
Çalışan örnek: `ornekler/nitro` (`src/pist.js` pist, `src/main.js` oyun). Şehir üstünde kurulur (`SehirCizici`).
- `YarisAraci(world, spec)`: oyunlaştırılmış sürüş; `step({ x, gaz, fren, drift, nitro })` 120 Hz. Ayarlar `YARIS` tablosunda (son hız, tutuş, drift açısı, nitro yakımı). `a.olay` okunup boşaltılır: driftBas, driftBit (puan), nitroBas, nitroBit, carp (guc, p, n). Gerçekçi araç isteniyorsa `Vehicle`.
- `Yaris(world, Y, { tur, rakip: [{ ad, guc, boya }], trafik, serit })`: ızgara, geri sayım, tur, sıralama, rakipler, pistteki sivil trafik, kıl payı ödülü. `basla(arac)`, her adım `adim(dt, giris)` (oyuncuyu da yürütür), `sira()`, `olay` (say, tur, kil, bitti). `seyirci(yaris, [[metre, adet, taraf]])` → `Kalabalik`'a verilecek liste.
- Uçuş: araç zemini `world.top`'tan okur, zemin altından çekilince uçar (`uc`, `in` olayları); havada drift düğmesi tam dönüştür. Rampa: `map.rampa: [{ x, z, yaw, en, boy, yuk }]` yüksekliği, `ek: (B) => rampaCiz(B, r)` görüntüyü ekler; yer için `yaris.yer(metre, pay)`.
- `AracHasari`: `h.vur(arac, carpOlayi)`, `ciz.parca(c, dyn, { hasar: h })` → göçük, çizik, çatlak cam, sönen lamba; her araçta çalışır, modelde iş gerekmez.
- Renk işleme: `scene()` içinde `renk: [karşıtlık, doygunluk, gölge/ışık ayrımı]`, `ortam: [r, g, b]` (gölgelerin aydınlığı), `tonDenge: 0..1`. Düz ve soluk görünen sahnede önce bunlara ve alçak güneşe bak. Hava `yagmursonu`: ıslak yol, açık gök.
- `YarisKamera`: driftte yana kayar, hızla ve nitroda açılır. `yarisPilot(a, Y, d)`: kapalı çizgiyi `[[x, z], ...]` drift ve nitroyla sürer (rakip ve sınama için). `yolaDon(a, Y, d, dt)`: takılanı piste koyar.
- `pistBariyeri(B, Y)`: ışıklı bariyer, çarpışma ve viraj okları; harita seçeneğine `ek: (B) => pistBariyeri(B, Y)` yazılır. `bos: (x, z) => true` o yere sokak eşyası (çöp kutusu, tabela) koydurmaz. `ek(B)` şehre her türlü ek yapı koymak için de kullanılır.
- Sürüş yardımı: `step({ ..., yol: yolBilgi(a, Y, d, güç) })`. Parmak bırakılınca araç yola döner, bariyerden uzak durur; yönsüz drift düğmesi viraja doğru kaydırır. `d`, `yolaDon` ile ortaktır.
- `Shell({ kunye: '...' })`: ayarlar ekranının altına kaynak ve lisans satırı yazar; CC BY varlık kullanıyorsan zorunlu.
- Topuz: `dokunma: { topuz: 'sol', eksen: 'x', egri: 1.15 }` yalnız sağ-sol okur; yarışta bunu kullan ('xy'de parmak yukarı kayınca direksiyon zayıflar).
- Islak yol ve boya: `yolKot` (yolun yüksekliği, düz pist ister) verilince ıslak havada yol düzlem aynası olur; `cevre: [x, y, z]` araç boyasına gerçek zamanlı çevre küpü verir. Kademe alanları `ayna`, `cevre` (0 kapatır), sahnede `ayna: 0` kapatır. `lambaRenk: [r, g, b]` harita seçeneği sokak lambasının rengini değiştirir.
- `Izler`: lastik izi, sahnede `izler`. Sahne alanları: `hizBulanik` 0-1, `kamHiz` (yağmur öne eğilir), `ses.oto.nitro`.
- Teker ve kaliper: araç kaydında `teker` dönen parça, isteğe bağlı `kaliper` direksiyonla dönen ama tekerle dönmeyen parçadır (`kaliper_spor`). Teker açısını kareler arasında `a.prev.rot` ile yumuşat.
- Başka örneğin modelini kullanan oyun `modeller.json` içinde onun dosyasını gösterir (`"../../sehir/blender/modeller/x.glb"`); yalnız `paylasilan` yetmez, çünkü `work/` git dışında.
