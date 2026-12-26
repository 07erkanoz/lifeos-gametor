# Yaşayan dünya ve ses: araştırma raporu

Tarih: 25 Aralık 2026. Kapsam: yaya, trafik, hayvan, karakter hareketi, ses, konuşma.
Motor kodu yalnız okundu, değiştirilmedi.

**İşaretler.**
- `[ölçüldü]`: bu makinede (i7-9700F, node) motorun kendi koduyla ya da küçük bir deneme koduyla ölçtüm.
- `[kaynak]`: açtığım sayfada ya da depoda yazıyor.
- `[öneri]`: benim başlangıç değerim. Telefonda ölçülüp ayarlanmalı.
- `[doğrulanmadı]`: açıp göremedim ya da deneyemedim.

## 1. Karar

1. **Kalabalık üç kademeli olsun.** Yakındaki en çok 8 kişi bugünkü `Kisi` ile tam çalışır. Orta ve uzaktakiler tek çizim çağrısıyla, hareketi dokudan okunan kopyalar (instance) olur.
2. **Yaya ve araç aynı şehir ağını kullansın.** Ağ, yol geometrisinden üretilsin: şerit, kaldırım, yaya geçidi, kavşak, park yeri. `yol.js` (A*) yalnız yakındakiler ve kaçanlar için kalsın.
3. **Trafik kinematik olsun.** Aracı IDM hızlandırır ve yavaşlatır. Araç ancak çarpınca `Vehicle` fiziğine geçer. Aynı anda en çok 4 fizikli araç bulunur (oyuncu dahil).
4. **Karakter kalitesi için önce ucuz düzeltmeler gelsin:** atalet geçişi, ayak kilidi, yerinde dönüş, kalkış ve duruş. Hareket eşleştirme (motion matching) sonra ve yalnız oyuncu için.
5. **Ses karma olsun.** Motor, rüzgâr, yağmur ve gök gürültüsü sentezlenir. Adım, korna, kapı ve şehir uğultusu küçük bir CC0 ses paketinden gelir.
6. **Konuşma üretim anında dosyaya yazılsın.** Türkçe için Enpe (9 ses), Seda (duygu) ve Canora (kadın ve erkek); İngilizce için Kokoro. Dördü de Apache-2.0.
7. **LLM isteğe bağlı olsun.** Oyun onsuz tam çalışmalı. Anahtar yalnız geliştiricinin sunucusunda durur.

## 2. Motorun bugünkü sınırları

| Konu | Bulgu | Sonuç |
|---|---|---|
| Kişi sayısı | `renderer.js` 41-43: `slice(0, 64)`, `tBone` dokusu 156 x 64 | 64 kişi kesin sınır |
| Çizim | Her kişi ayrı çizim çağrısı, gölgede bir kez daha | 100 kişi = 200 çağrı, telefonda pahalı |
| İskelet, tek klip + matris | 13,8 µs/kişi `[ölçüldü]` | 100 kişi = 1,4 ms (masaüstü) |
| İskelet, geçiş + üst gövde + matris | 34,9 µs/kişi `[ölçüldü]` | 100 kişi = 3,5 ms (masaüstü). Telefonda 3-5 katı beklenir `[öneri]` |
| Karakter ağı (asker) | 8,9 bin / 4,0 bin / 1,4 bin üçgen, gölge 1,75 bin `[ölçüldü]` | Uzak kademe için 300-500 üçgenlik yeni bir ayrıntı düzeyi gerekir |
| Klipler | 62 klip, 30 Hz, 3045 kare. `telefon`, `konus`, `otur`, `sur`, `yaslan`, `dans`, `tirman` var | Şehir hayatının çoğu hazır |
| Eksik klipler | kalkış, duruş, 90/180 dönüş, yana yürüyüş, kapı açma, merdiven, korkuyla koşma | Bölüm 6 |
| Araç | `vehicle.js`: kayma eğrisi var (tepe yaklaşık 8°, sonra %78) | Vites, el freni, araç-araç çarpışması eklenmeli |
| Ses | `audio.js`: 3B konum, yankı, engel, ses sınırı yok | Bölüm 8 |

## 3. Kare bütçesi

Hedef: telefonda 30 fps (33 ms), masaüstünde 60 fps. Değerler `[öneri]`; ilk iş ölçüm ekranı olmalı.

| İş | Sıklık | Telefon, ana iş parçacığı |
|---|---|---|
| Yakın 8 kişi (iskelet + IK + ayak) | her kare, 4-8 arası yarı hızda | 1,5 ms |
| Yaya karar ve yön | 10 Hz, onda biri her karede | 0,6 ms |
| Trafik (60 araç) | 30 Hz | 0,3 ms |
| Kuş ve böcek | 30 Hz | 0,3 ms |
| Kopya tamponu yazma | her kare | 0,3 ms |
| Ses yönetimi | 20 Hz | 0,3 ms |
| Fizik (oyuncu, en çok 4 araç, 2 ragdoll) | 120 Hz | 4 ms |

IDM 200 araç için 18 µs, 100 kuşluk kaba kuvvet sürü 54 µs tuttu `[ölçüldü]`. Yani trafik ve kuş matematiği ucuz; asıl maliyet iskelet, çizim ve fizik.

Sabit 120 Hz adım yalnız fizik için kalsın. Kalabalık ve trafik kendi biriktiricisiyle yavaş döner, çizimde iki durum arası ara değer alınır.

## 4. Yayalar

### 4.1 Kademeler

Assassin's Creed Unity aynı fikri kullandı `[kaynak: GAME Watch, GDC 2015 haberi]`: 12 m içinde en çok 40 tam NPC, 12-40 m "kukla", 40 m ötesi yaklaşık 2.000 üçgen ve 11 kemikli kopya. Birim maliyetler: 500 µs-5 ms, 150 µs altı, 25 µs altı.

Bizim için `[öneri]`:

| Kademe | Uzaklık | Telefon / masaüstü | Hareket | Zekâ |
|---|---|---|---|---|
| K0 tam | 0-12 m | 8 / 20 | `Kisi`, IK, ayak | tepki, konuşma, A* |
| K1 kopya | 12-45 m | 30 / 80 | dokudan, 2 kare arası karışım, 4 kemik | kaldırım ağı + kaçınma |
| K2 uzak | 45-110 m | 50 / 150 | dokudan, tek kare, 2 kemik, 300-500 üçgen | yalnız çizgi üstünde ilerleme |
| K3 kayıt | ötesi | sınırsız | çizilmez | yalnız program ve konum |

Geçişte aynı klip ve aynı zaman kullanılırsa sıçrama görünmez. K1'den K0'a geçerken `Iskelet` atlas karesinden başlatılır. Titremeyi önlemek için geri dönüş eşiği 3 m daha uzak olmalı.

Sekiz yönlü (octahedral) resim-kopya ilk sürümde gerekmez. 100 kişi x 400 üçgen yalnız 40 bin üçgendir. Resim-kopya ağaçlarda daha çok kazandırır.

### 4.2 Hareket dokusu

- Doku: `RGBA16F`, genişlik 156 (52 kemik x 3 texel), her satır bir kare.
- Bütün klipler 3,8 MB tutar `[ölçüldü: hesap]`. 3045 satır, WebGL2'nin güvenceli 2048 sınırını da aşar.
- Şehir için 20 klip, 15 Hz, yaklaşık 600 satır: 0,75 MB `[öneri]`.
- Deri matrisi duruş iskeletine bağlıdır (`Iskelet.R`, `A`). Bu yüzden **her gövde için ayrı atlas** gerekir. 4 gövde = 3 MB.
- Dosya gerekmez: atlas yüklemede `Iskelet.matris()` ile pişirilir. 600 kare x 14 µs = masaüstünde yaklaşık 8 ms.
- Mevcut `skin.glsl` hemen hemen aynı kalır; `uRow` yerine kopya özniteliği gelir.

```glsl
layout(location=6) in vec4 iPos;    // x, y, z, yaw
layout(location=7) in vec4 iAnim;   // satirA, satirB, karisim, boy
layout(location=8) in uvec4 iRenk;  // ten, ust, alt, sac (palet sırası)
// K1: skin(satirA) ve skin(satirB) karışır. K2: yalnız satirA, 2 kemik.
```

Çizim: gövde x ayrıntı düzeyi başına bir `drawElementsInstanced`. 4 gövde x 2 düzey = 8 çağrı, gölge 4 çağrı. K2 gölge haritasına girmez, yere yumuşak leke çizilir.

### 4.3 Az modelden çok insan

1. Gövde: 2 kadın, 2 erkek; `boy` 0,92-1,08.
2. Renk maskesi: dokuya R üst, G alt, B ten, A saç maskesi pişir. Renk 32 renklik paletten gelir.
3. Baş: 6-8 baş ve saç parçası, aynı 52 kemikle.
4. Aksesuar: şapka, çanta, telefon, şemsiye, poşet. Bağlı kopya olarak çizilir.
5. Yürüyüş: `yuru`, `yuruResmi`, `tasi` + kişiye özel hız 1,1-1,6 m/sn ve faz.
6. Kural: 20 m içinde aynı (gövde, baş, üst renk) üçlüsü ikinci kez doğmaz.

### 4.4 Şehir ağı

Şehir üreticisinin dışa vereceği ortak dosya:

```js
sehirAgi = {
  dugum:  Float32Array,  // x, y, z
  // yol şeridi: orta çizgi örnekleri (2 m arayla), yay uzunluğuna göre
  serit:  [{ id, nokta:[bas, n], boy, hiz:13.9, sol:-1, sag:-1, sonraki:[...], kavsak:-1, tur:'araba' }],
  yaya:   [{ id, nokta:[bas, n], boy, gen:2.4, tur:'kaldirim'|'gecit'|'meydan', isik:-1, komsu:[...] }],
  kavsak: [{ id, giris:[...], cikis:[...], gecis:[{serit, cakisan:[...]}], isik }],
  isik:   [{ id, evre:[{ yesil:[seritler], yaya:[gecitler], sure:18, sari:3, tumKirmizi:1.5 }] }],
  park:   [{ p, yaw, serit, dolu:0 }],
  nokta:  [{ tur:'bank'|'durak'|'vitrin'|'kose', p, yaw, klip:'oturuyor', kap:2, saat:[8, 20] }],
  bolge:  [{ cokgen, tur:'merkez'|'konut'|'sanayi'|'park', yaya:[12], arac:[12] }]
}
```

`bolge.yaya` ve `bolge.arac` 12 değer taşır; her biri 2 saatlik dilimin yoğunluğudur. GTA'nın `popcycle.dat` dosyası da 12 dilim ve bölge kullanır (topluluk belgesi, resmî değil).

Kişi kaldırımda `(kenar, s, yan)` ile durur. `yan`, orta çizgiden sapmadır. Karşı yönler sağdan gider (`yan > 0`); bu tek kural çarpışmaların çoğunu önler.

### 4.5 Kaçınma

Sıra: önce yan kayma, sonra ORCA.

- **K2:** kaçınma yok.
- **K1:** öndeki 4 m'ye bak. Yavaşsa `yan` değiştir, yer yoksa yavaşla.
- **K0 ve sıkışık K1:** ORCA. `snape/RVO2` (Apache-2.0) içindeki `Agent.cc`'nin `linearProgram1/2/3` kısmı JS'ye çevrilir. Engel çizgileri alınmaz; duvarı `yol.js` ve kaldırım genişliği zaten verir.
- Başlangıç değerleri `[öneri]`: yarıçap 0,28 m, en çok 6 komşu, komşu uzaklığı 5 m, zaman ufku 1,5 sn, 10 Hz.
- Komşu araması: 4 m'lik kare ızgara, `Int32Array` bağlı liste.

### 4.6 Doğurma ve silme

- Halka: 45-110 m arasında ve görüş dışında doğur; köşe ve kapıdan çıkış tercih edilir.
- Görüş içinde yalnız 90 m ötede doğur, 0,5 sn noktalı belirme ile.
- Silme: 130 m ötesi, ya da 60 m ötesi ve 4 sn görülmemiş.
- Kare başına en çok 2 doğurma, 4 silme.
- Araçla 20 m/sn üstünde halka hız yönünde 1,5 kat uzar; yaya bütçesinin yarısı araca geçer.
- Kimlik tohumdan gelir: `tohum = hash(ev, sira)`. Aynı kişi aynı yerde aynı görünür, kayıt tutulmaz.
- Oyuncunun konuştuğu ya da vurduğu kişi 5 dakika kayıtta kalır.

### 4.7 Tepkiler ve günlük program

Olay veri yolu: `olay({ tur, p, r, siddet, kim })`. Türler: silah, çarpma, korna, kavga, ceset, yangın, yağmur.

| Durum | Giriş | Davranış |
|---|---|---|
| yürü | varsayılan | ağda ilerle |
| dur | `nokta` | klip oynat: telefon, sohbet, vitrin |
| bak | siddet 0,2-0,5 | baş ve gövde döner, 2-6 sn |
| izle | kaza, kavga; 8-20 m | yarım halka, telefonla çekim |
| kaç | siddet > 0,5 ya da nişan | olaydan uzağa giden kenar, 25-60 sn |
| sin | kaçış yok | çömel, `comel` |
| selamla/konuş | oyuncu 2,5 m ve bakıyor | bölüm 9 |

Kişilik iki sayı: `cesaret`, `merak`. Tepki 0,15-0,6 sn rastgele gecikir; yoksa kalabalık tek beden gibi görünür. Panik komşuya yarı şiddetle ve en çok iki halka yayılır.

Günlük program K3'te hesaplanır: `ev → iş → yemek → iş → gezi → ev`. Oyuncu yaklaşınca kişi o saatte olması gereken kenara konur. Yağmurda yaya bütçesi %50 düşer, kalanların %60'ı şemsiyeli ya da koşar.

## 5. Trafik ve araç

### 5.1 IDM

```js
// g: öndeki araca boşluk, dv: v - v_ön
const sY = s0 + Math.max(0, v * T + v * dv / (2 * Math.sqrt(a * b)));
const ivme = a * (1 - (v / v0) ** 4 - (sY / Math.max(g, .1)) ** 2);
```

| | Kaynaktaki otomobil | Kaynaktaki kamyon | Şehir önerisi |
|---|---|---|---|
| v0 | 120 km/sa | 80 km/sa | 50 km/sa, ara sokak 30 |
| T | 1,5 sn | 1,7 sn | 1,2 (0,9-1,6 kişilik) |
| s0 | 2 m | 2 m | 2 m |
| a | 0,3 m/sn² | 0,3 | 1,5 |
| b | 3,0 m/sn² | 2,0 | 2,0; acil fren 8 |

Virajda `v0 = min(v0, sqrt(2,5 / eğrilik))`. Kırmızı ışık, yaya geçidindeki yaya ve oyuncu, hızı sıfır olan sanal öndeki araçtır. Böylece tek formül hepsini çözer.

**MOBIL şerit değiştirme** `[kaynak]`: arkadaki yeni araç 4 m/sn²'den sert fren yapmayacaksa ve kazanç `p x başkasının kaybı + 0,2` değerini geçiyorsa geç. `p` 0-0,5; öneri 0,2. Denetim 2 sn'de bir, geçiş 3 sn.

### 5.2 Kavşak

- Işıklı: `isik.evre` sırayla döner. Yeşil dalga için komşu kavşağa `uzaklık / 13,9` sn kayma.
- Işıksız: geçiş rezervasyonu. Araç çizgiye 15 m kala ister; `cakisan` geçişler boşsa alır. Sağdan gelen önceliklidir.
- Çıkış şeridinde araç boyu + 2 m yer yoksa kavşağa girilmez. Kilitlenmeyi bu önler.
- 20 sn bekleyen araç korna çalar; 45 sn sonra görüş dışındaysa silinir.

### 5.3 Araç kademeleri

| Kademe | Koşul | Fizik |
|---|---|---|
| A0 | oyuncu ya da çarpmış; en çok 4 | `Vehicle`, 120 Hz |
| A1 | 60 m içinde | çizgi üstünde kinematik; tekerlek döner, gövde ivmeyle 1-2° yatar, 4 ışınla zemine oturur |
| A2 | 60-200 m | aynı, 10 Hz, gölgesiz |
| park | duran | tek kopya çizimi, engel olarak kayıtlı |

**A1 → A0:** oyuncunun aracı ya da itmesi 1,5 m/sn üstünde değince. `Vehicle.reset`, ardından `v` ve `w` kinematik hızdan alınır, dürtü uygulanır.
**A0 → A1:** hız 0,5 m/sn altında 3 sn kalmış, devrilmemiş ve şeride 3 m yakınsa. Şeride 2 sn'de geri kayar.
Havuz doluysa en uzaktaki A0 dondurulur.

### 5.4 Sürüş hissi

Mevcut lastik modeli iyi bir temel. Eklenecekler:

1. **Vites ve devir:** `devir = tekerHizi * oran * 9,55`; 5 vites, değişimde 0,18 sn çekiş kesik. Ses de bunu kullanır.
2. **El freni:** arka tekerlekte yanal tutuş x 0,55, dönüş hızı sınırı gevşer.
3. **Karşı direksiyon yardımı:** kayma açısı 6° üstündeyse direksiyona kayma yönünün %35'i eklenir. Telefonda açık, masaüstünde seçimli.
4. **Araç-araç çarpışması:** her araç 3 daire (`circles` zaten var); çift başına dürtü, kütleyle paylaşılır.
5. **Hasar:** çarpma noktasına göre 4 bölge; kapı, kaput ve tampon ayrı parça. Ağ ezme sonraya kalır.
6. **Hazır ayarlar:** `kompakt`, `sedan`, `spor`, `kamyonet`, `otobus`. Kullanıcı sayı yazmadan seçer.

**Motosiklet:** `Vehicle`'ın iki tekerlekli kopyası devrilir. Bunun yerine yatış denetimli tek iz modeli: `hedefYatis = atan(v² * eğrilik / 9,81)`, sınır 48°, yay 6-8 rad/sn. 3 m/sn altında ayak yere iner. Yatış sınırı aşılır ya da darbe 6 m/sn'yi geçerse sürücü ragdoll olur. Okunacak örnek: `zavrenn/blind-crest` (MIT, 180 Hz motosiklet benzetimi).

### 5.5 Araca binme ve inme

Araç tanımı: `kapi: [{ p, yaw, menteşe, koltuk }]`, `direksiyon: { p, r, eğim }`.

1. En yakın boş kapıya `yol.js` ile yürü; son 0,6 m'de konum ve yön 0,25 sn'de hizalanır.
2. El IK ile kapı koluna gider, kapı 0,35 sn'de açılır (`open-door`, CC0, bölüm 6).
3. Kök koltuğa eğriyle taşınır, `otur` klibi oynar; ayak IK eşiği aşar.
4. `sur` klibi + iki el direksiyona IK. Direksiyon dönünce eller 9 ve 3'ten kayar; 110°'de el değiştirir.
5. Hız 3 m/sn üstündeyse inmek atlamaktır: `yuvarlan` ya da ragdoll.
6. Dolu araç: sürücü çıkarılır, `kaç` durumuna geçer, `olay('gasp')` yayılır.
7. Kapı duvara yakınsa öteki kapı denenir; ikisi de kapalıysa tavandan çıkılır.

### 5.6 Polis

`isi` 0-100, 5 yıldız. Suçun sayılması için gören tanık ya da polis gerekir; tanık 4 sn'de telefon eder, oyuncu engelleyebilir. `zeka.js` içindeki `Ekip` paylaşılan son görülen yeri zaten tutuyor; polis onu kullanır.

| Yıldız | Tepki |
|---|---|
| 1 | yaya polis, durdurma |
| 2 | 1-2 araç takip |
| 3 | 3 araç, yol kesme, ateş serbest |
| 4-5 | barikat, zırhlı ekip |

Kaçış: arama dairesi 80 m + yıldız x 40 m; görülmeden 20 sn x yıldız geçerse düşer. Takip aracı A1 ile yaklaşır, 40 m içinde A0 olur.

## 6. Karakter hareketi

### 6.1 Sıra

1. **Atalet geçişi (inertialization).** İki klibi karıştırmak yerine eski pozla fark saklanır ve söner. Yarı ömür 0,08-0,12 sn. Geçişte tek klip örneklenir. Formül: Spring-It-On (MIT), `decay_spring_damper_exact`.
2. **Ayak kilidi.** Klipte ayak yere basıyor işareti pişirilir: yükseklik < 4 cm ve hız < 0,15 m/sn. Basınca dünya konumu kilitlenir; sapma 12 cm'yi geçerse 0,1 sn'de bırakılır.
3. **Zemine oturma.** İki ayağa ışın, pelvis alçak ayağa iner (en çok 0,35 m), ayak zemin eğimine döner. `feet.js` ve bacak IK bunun için hazır.
4. **Yerinde dönüş.** Bakış farkı 60° üstünde ve 0,25 sn sürerse `turn-left-90` / `turn-right-90` oynar.
5. **Kalkış ve duruş.** Durma uzaklığı `v² / (2 * 6)`; duruş klibi ayak fazına göre seçilir.
6. **Eğilme.** Dönüşte gövde `atan(v * dönüşHızı / 9,81) * 0,6` kadar yatar.
7. **Tırmanma ve atlama.** Önde 3 ışın (0,4 / 1,0 / 2,0 m), üstten aşağı bir ışın. Engel 0,5-1,2 m: atla; 1,2-2,2 m: tırman (`tirman`, `ledge-climb-up`). Eller kenara IK ile oturur.
8. **Etkin ragdoll.** Mevcut `Ragdoll`'a kas eklenir. Nara Motion'daki akış iyi: 0,33 sn bütün kaslar, sonra yalnız kol ve boyun; 0,2 sn boyunca 5 cm/sn altında kalınca yatış; en yakın kalkış klibine kaslarla çekilme; kalkış.

### 6.2 Hareket eşleştirme

`Mateus-Az/nara-motion`: saf JS, Apache-2.0 kod, 5 yıldız, son güncelleme 21 Aralık 2026. Bulduğum tek dolu JS örneği. Sınırlarını kendisi yazıyor: düz zemin, masaüstü, deneysel.

Alınacaklar: 27'lik özellik düzeni (`format.js`), 32 satırlık kutularla arama eleme (`search.js`), atalet geçişi, ayak kilidi, ragdoll aşamaları.
Alınmayacak: `data/`. Lisansı ayrı ve `poses.bin` 52 MB.

Maliyet: 27 özellik x 6.000 satır düz tarama 92 µs, 20.000 satır 433 µs `[ölçüldü]`. Saniyede 10 arama, tek oyuncu için telefonda da olur. Kalabalıkta kullanılmaz.
Bellek: 6.000 satır (200 sn, 30 Hz) bizim Int16 düzenimizle 2,5 MB + özellikler 0,65 MB.

### 6.3 Hareket verisi

| Kaynak | Lisans | Karar |
|---|---|---|
| Quaternius UAL 1 ve 2 | CC0; ücretsiz sürüm paketin bir bölümü | **Kullan** (zaten kullanıyoruz) |
| Mesh2Motion (insan klipleri) | varlıklar CC0, kod MIT | **Kullan**: `open-door`, `turn-left/right-90/180`, `strafe-left/right`, `walk-backwards`, `climb-ladder`, `ledge-hang`, `ledge-climb-up`, `walk-female`, `walk-relaxed`, `texting-walk`, `greeting`, `idle-listening` |
| 100STYLE | CC BY 4.0, 4 milyondan çok kare, 60 fps BVH | **Kullanılabilir**, künye şart. Yaya yürüyüş çeşitleri için çok iyi. CC BY izinli lisans listesinde yok; karar gerekir |
| CMU | ürüne konabilir, veri satılamaz (Nara'nın NOTICE dosyasından; CMU sayfası açılmadı) | Motor paketine koyma |
| ACCAD | CC BY 3.0 (aynı NOTICE'tan) | İstenirse, künyeyle |
| LaFAN1 ve yeniden çözülmüş hali | CC BY-NC-ND 4.0 | **Yasak** |
| AI4Animation | yalnız araştırma, veri CC BY-NC | Yalnız fikir |
| Bandai Namco | GitHub lisans göstermiyor | Kullanma `[doğrulanmadı]` |
| BONES-SEED | özel lisans, sayfa kapalı | Kullanma `[doğrulanmadı]` |
| Mixamo | oyunda ücretsiz; ham dosya dağıtımı yasak (Adobe forumu) | Motor paketine konamaz. Kullanıcı kendi hesabıyla ekleyebilir |
| NVIDIA Kimodo | kod Apache-2.0; model NVIDIA Open Model License, çıktıda hak istemiyor | **Eksik klipleri üretmek için denenmeli.** Metin kodlayıcı CPU'dayken 3 GB altı VRAM. `SMPLX` sürümü yalnız Ar-Ge, onu kullanma |

## 7. Hayvanlar

**Kuşlar.** Mesh2Motion kuşu: `flap, glide, hop, idle, land, take-off, walk, death`; martı ve kartal gövdesi de var. CC0. Kalabalık atlasının aynısıyla kopya çizilir.

- Durumlar: tüne → yerde gez → kalk → sürü → in.
- Sürü değerleri `[öneri]`: ayrılma 1,2 m, uyum 4 m, toplanma 6 m, en çok 7 komşu, hız 7-12 m/sn.
- Ürkme: 6 m içinde koşan kişi, 15 m içinde araç, 60 m içinde silah. Komşuya 0,05-0,2 sn gecikmeyle yayılır.
- Tüneme noktaları: çatı kenarı, tel, direk; üretimde `nokta.tur = 'tunek'` olarak çıkar.
- Bütçe: telefonda 40, masaüstünde 150 kuş.

**Kedi ve köpek.** Mesh2Motion tilki iskeletinde `dog` ve `cat` gövdesi; `walk, trot, run, sit, sleep, bark, play-bow, scratch-ear, sneak` klipleri. CC0. Bütün klipler her gövdede güzel durmayabilir `[doğrulanmadı]`. Köpek sahibini 1,5 m geriden izler. Kedi kaçar, duvar üstüne tüner. Bütçe: en çok 6.

**Balık.** Quaternius'ta balık paketleri var; tek tek lisans sayfalarını açmadım `[doğrulanmadı]`. Uzakta iskelet gerekmez: köşe gölgelendiricide `sin(z * k - t * hız)` yeter.

**Böcek.** Işık çevresinde sinek, çayırda kelebek ve ateş böceği: tek çizimde 60-200 dörtgen, hareket tamamen gölgelendiricide. CPU maliyeti sıfıra yakın.

## 8. Ses

### 8.1 Yapı

```
kaynaklar → [engel süzgeci] → [StereoPanner / Panner] → grup: arac | yaya | silah | ortam | konusma | arayuz
gruplar → ana sıkıştırıcı → çıkış;  yankı gönderimi → tek Convolver
```

- Aynı anda çalan ses: telefon 24, masaüstü 48 `[öneri]`. Puan = şiddet / uzaklık x önem; düşük puanlı susar.
- `panningModel = 'equalpower'`. HRTF evrişim kullanır, bu yüzden yalnız masaüstünde ve en çok 6 seste.
- Konuşma çalarken ortam grubu 6 dB iner.
- Ses dosyaları mono, 48 kbps. Opus eski iOS sürümlerinde sorun olabilir; AAC yedeği üretilmeli `[doğrulanmadı]`.

### 8.2 Şehir uğultusu

Dört katman, bölge ve saate göre karışır:

1. **Taban:** 60 sn döngü. Merkez, konut, park, gece, kıyı.
2. **Yakın trafik:** araç başına değil, 30 m'lik karelere toplanmış en çok 6 uğultu. Güç = araç sayısı x hız.
3. **Tekil olaylar:** korna, siren, köpek, kapı, tabak, çocuk; 4-20 sn'de bir, 20-80 m öteden.
4. **Kalabalık mırıltısı:** 15 m içindeki yaya sayısına bağlı.

### 8.3 Motor sesi

- **Oyuncu aracı:** tek `AudioWorklet`. Ateşleme frekansı `devir / 60 x silindir / 2`. 8-12 katmanlı toplamsal sentez + ateşlemeyle açılıp kapanan gürültü + iki kısa rezonatör (egzoz). Gaz bırakılınca patırtı.
- **Öteki 5 yakın araç:** üretimde aynı sentezden 3 devirde pişirilen döngüler, eşit güçte çapraz geçiş, `playbackRate`.
- Lastik: `w.slip` süzgeçli gürültü; yuvarlanma hız ve zemine göre; rüzgâr `v²`.
- Doppler: `playbackRate = 343 / (343 + uzaklaşma hızı)`.
- Kaynak: `Antonio-R1/engine-sound-generator` (MIT): dalga kılavuzu + Worklet, alınabilir. `ange-yaghi/engine-sim` (MIT, C++): fikir. `markeasting/engine-audio` (MIT): yalnız çapraz geçiş kodu. **Ses dosyalarını alma:** adları ticari oyunlardan çıkarılmış gibi duruyor, kaynağı belirsiz.

### 8.4 Adım, yankı, engel

- Adım, ayak kilidi olayından tetiklenir, süreden değil. 6 yüzey (beton, taş, çim, toprak, metal, ahşap) + ıslak katmanı; yüzey başına 4 örnek, perde ±%6, şiddet ±2 dB. Yalnız 12 m içi.
- Yankı: impuls yanıtı kodla üretilir; `adelespinasse/reverbGen` (Apache-2.0): sönümlü gürültü + kayan alçak geçiren. Sokak 0,8 sn, meydan 1,4, tünel 2,5, oda 0,4. Oyuncudan 6 ışın ortalaması hangisinin seçileceğini verir, 2 Hz.
- Engel: önemli 8 sese 5 Hz'de bir ışın. Kapalıysa alçak geçiren 700 Hz ve -8 dB, 0,15 sn'de geçiş.

### 8.5 Yağmur ve gök gürültüsü

- Yağmur 3 katman: geniş bant hışırtı, yakın damlalar (saniyede 20-60 kısa ses), yüzey (saçak, araç tavanı, şemsiye). İçeride 900 Hz alçak geçiren.
- Gök gürültüsü: şimşekten `uzaklık / 343` sn sonra. Yakında çatırtı + gövde; uzakta yalnız 120 Hz altı ve 4-8 sn kuyruk. Çakma ve ses aynı `simsek` olayından gelmeli.

### 8.6 Ses kaynakları

| Kaynak | Koşul | Karar |
|---|---|---|
| BigSoundBank | CC0 / WTFPL / kamu malı; künye gerekmez | **İlk tercih**, elle seçilip pakete konur |
| Freesound | Sesler CC0 süzülebilir: `/apiv2/search/?filter=license:"Creative Commons 0"`. Özgün dosya OAuth2 ister. **API'nin ticari kullanımı UPF ile ayrıca anlaşma ister** | Elle indir. Motor aracında yalnız kullanıcının kendi anahtarı |
| Openverse | Anahtarsız denendi, çalıştı: `api.openverse.org/v1/audio/?q=...&license=cc0`. Toplu çekme yasak, ticari kullanımda ücret istenebilir, lisansı doğrulamıyor | Tek tek arama için uygun; lisans özgün sayfada doğrulanmalı |
| Sonniss GDC | Oyunda ücretsiz, künyesiz. Tek başına dağıtım ve yapay zekâ eğitimi yasak (sürüm 2.0, 27 Ağustos 2026) | Motor paketine **konamaz**; kullanıcı oyununda kullanabilir |
| Kenney | Site otomatik isteği reddetti | CC0 olduğu biliniyor ama `[doğrulanmadı]` |

Pakete giren her ses için `kaynak.json`: adres, yazar, lisans, indirme tarihi, özet (hash).

## 9. Konuşma

### 9.1 Yerel modeller

Hiçbirini çalıştıramadım: paket kurulumunu bu oturumun güvenlik denetimi engelledi. Kaliteye dair her sayı üreticinin kendi ölçümüdür, sınama metinleri farklıdır, birbiriyle doğrudan karşılaştırılamaz. **Karar vermeden önce örnekleri dinle.**

| Model | Lisans | TR / EN | Ses | Üreticinin değeri | Karar |
|---|---|---|---|---|---|
| **Enpe AI TTS** | Apache-2.0 (eğitim verisi CC BY 4.0) | TR | 5 erkek, 4 kadın | WER %2,9; UTMOS en iyi 3,72; CPU'da 2,8x (Studio), 12x (Turbo) | **Yaya sesleri** |
| **Seda v0.1** | Apache-2.0 | TR | 1 kadın, 8 duygu + fısıltı | 1 iş parçacığında 4,5x, 194 MB | **Duygulu sahneler** |
| **Canora Turkish** | Apache-2.0 | TR | 1 kadın, 1 erkek | WER %3,4-3,9; UTMOS 4,24 / 4,04; yaklaşık 4x | **Ana karakter, anlatıcı** |
| **Kokoro-82M** | Apache-2.0 | EN (TR yok) | çok; en iyisi `af_heart` | A notu | **İngilizce** |
| Chatterbox çok dilli | MIT | TR + EN | ses kopyalama, abartı ayarı | GPU örnekleri; CPU hızı yazmıyor; her çıktıda Perth damgası | GPU varsa seçenek |
| Supertonic 3 | model OpenRAIL-M, kod MIT; GitHub deposu arşivlenmiş | TR + EN | 10 | 99M parametre, CPU | İzinli lisans listesinin dışında. Kullanım kısıtlarını kullanıcıya aktarmak gerekir. Varsayılan yapma |
| Piper | eski depo MIT ama arşiv; yenisi GPL-3.0 | tek kalan TR sesi `dfki` **CC BY-NC-SA** | 1 | - | **Kullanma** |
| XTTS v2 | Coqui kamu lisansı (`other`) | - | - | - | Kullanma |
| F5-TTS, MMS-TTS Türkçe | CC BY-NC 4.0 | - | - | - | Kullanma |
| MeloTTS | MIT | Türkçe görmedim `[doğrulanmadı]` | - | - | Gerek yok |

Notlar:
- Canora metni sese `espeak-ng` ile çevirir. O program GPL'dir; üretim makinesinde ayrı program olarak çalışır, motora ya da oyuna konmaz. Seda'nın kartı Türkçe harfleri doğrudan okuduğunu yazıyor.
- Seda için Python 3.11+ gerekir (sayı okuma için).
- Seda kartı AB Yapay Zekâ Yasası 50. maddeye göre sesin yapay olduğunun belirtilmesini istiyor. Oyun künyesine satır eklenmeli.
- Çeşit artırma: 9 ses x perde (±%6) x hız (±%8) yaklaşık 40 ayrı insan hissi verir.

### 9.2 Ücretli seçenekler

| Hizmet | Fiyat |
|---|---|
| ElevenLabs | 1.000 karakter: 0,04 $ (Flash/Turbo), 0,08 $ (v2 çok dilli, v3, v4); ses efekti dakikası 0,12 $ |
| Google Cloud TTS | 1 milyon karakter: Neural2 16 $, Chirp 3 HD 30 $; ikisinde de ayda 1 milyon ücretsiz |
| Azure | ayda 500 bin karakter ücretsiz; ücretli fiyat sayfada okunamadı `[doğrulanmadı]` |

ElevenLabs'in ücretsiz katmanda ticari hak verip vermediğini sayfada bulamadım. 20 bin karakterlik oyun, v2 ile yaklaşık 1,6 $ tutar.

### 9.3 Üretim aracı

```json
// konusma.json
{ "id": "bufeci_selam_1", "ses": "enpe:erkek3", "duygu": "neseli", "metin": "Hoş geldin abi, çay taze.", "etiket": ["selam", "sabah"] }
```

`gametor ses`: metin + ses + ayar özetine göre önbellek → sentez → sessizlik kırpma → ses düzeyi eşitleme (-18 LUFS) → sıkıştırma → `konusma.bin` + zaman çizelgesi. Ses şiddetinden 20 Hz ağız açıklığı pişirilir; karakterlerde çene kemiği yok, bu yüzden ilk sürümde baş ve el hareketi kullanılır.

İlk hedef: 9 ses x 60 kısa cümle (selam, kızma, korku, telefon, yağmur, polis). 540 x 2 sn x 48 kbps = 6,5 MB. Telefona 4 ses yeter.

### 9.4 LLM ile konuşan NPC

**Anahtar asla oyuna girmez.** APK açılabilir, tarayıcı ağı görünür.

```
oyun → geliştiricinin sunucusu (anahtar burada) → LLM
```

- Sunucu: oturum jetonu, cihaz başına dakikada 6 / günde 100 istek, aylık harcama tavanı, metin 300 karakter sınırı. İstemci sistem metnini gönderemez; yalnız `npcId`, `durum`, `metin` yollar.
- Yanıt şemalı olsun: `{ "soz": "...", "duygu": "...", "eylem": "yok|goster|kac|kavga|ver", "hedef": "..." }`. `eylem` motorun izin verdiği listeden olmalı; LLM oyun durumunu doğrudan değiştirmez.
- Bellek: NPC başına en çok 10 kısa gerçek + son 6 söz.
- 1,5 sn'de yanıt yoksa hazır cümle söylenir. Beklerken "düşünme" klibi oynar.
- Çevrimdışı oyun hazır cümlelerle tam çalışır.
- Kişisel veri gönderilmez; çocuklara açık oyunda kapalı gelir.
- **Daha iyi ilk kullanım: üretim anında.** LLM yüzlerce yaya cümlesini yazar, insan seçer, TTS dosyaya döker. Oyunda maliyet, gecikme ve risk olmaz.

Maliyet örneği, söz başına 1.500 girdi + 80 çıktı jetonu: Claude Haiku 5.5 (0,10 $ / 0,50 $ milyon jeton) yaklaşık 0,00019 $; Gemini 2.5 Flash-Lite (0,10 $ / 0,40 $) yaklaşık 0,00018 $. 1.000 söz yaklaşık 0,2 $. Gemini'nin ücretsiz katmanında içerik ürün geliştirmede kullanılır; oyuncu metni oraya gönderilmemeli.

Fikir için: `a16z-infra/ai-town` (MIT), `joonspk-research/generative_agents` (Apache-2.0): anı, düşünme, plan döngüsü.

## 10. Kod kaynakları

| Depo | Lisans | Son hareket | Ne alınır |
|---|---|---|---|
| [snape/RVO2](https://github.com/snape/RVO2) | Apache-2.0 | 2026-12-22 | ORCA doğrusal programı (JS'ye çeviri) |
| [Mugen87/yuka](https://github.com/Mugen87/yuka) | MIT | 2026-12-03 | yönelme davranışları, sürü |
| [Mateus-Az/nara-motion](https://github.com/Mateus-Az/nara-motion) | Apache-2.0 (veri ayrı) | 2026-12-21 | hareket eşleştirme, ayak kilidi, ragdoll kalkışı |
| [orangeduck/Motion-Matching](https://github.com/orangeduck/Motion-Matching) | MIT (veri LaFAN1, yasak) | 2025-02-06 | yöntem başvurusu |
| [orangeduck/Spring-It-On](https://github.com/orangeduck/Spring-It-On) | MIT | 2026-03-23 | yay ve atalet formülleri |
| [Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app) | MIT + CC0 varlık | 2026-11-29 | insan klipleri, kuş, kedi, köpek |
| [alexandephilia/JakSim](https://github.com/alexandephilia/JakSim) | MIT | 2026-12-20 | WebGL2 açık şehir; hareket dokusu, vatandaş kaydı, kavşak denetimi. Dosyalar dev (`traffic.js` 439 KB): kopyalama, oku. **Sesleri alma**, içinde NC ve SA lisanslılar var |
| [volkhin/RoadTrafficSimulator](https://github.com/volkhin/RoadTrafficSimulator) | MIT | 2017, durgun | IDM + MOBIL + kavşak yapısı |
| [Antonio-R1/engine-sound-generator](https://github.com/Antonio-R1/engine-sound-generator) | MIT | 2022, durgun | Worklet motor sesi |
| [adelespinasse/reverbGen](https://github.com/adelespinasse/reverbGen) | Apache-2.0 | 2026-05-16 | yankı üretimi |
| [zavrenn/blind-crest](https://github.com/zavrenn/blind-crest) | MIT | 2026-12-21 | motosiklet yatışı |
| [agargaro/instanced-mesh](https://github.com/agargaro/instanced-mesh) | MIT | 2026-12-15 | kopya eleme fikirleri |
| [movsim/traffic-simulation-de](https://github.com/movsim/traffic-simulation-de) | **GPL-3.0** | 2026-12-19 | yalnız fikir; formül sayfaları açık |
| [eclipse-sumo/sumo](https://github.com/eclipse-sumo/sumo) | EPL-2.0 | 2026-12-24 | yalnız fikir |

Bu depoların kodunu çalıştırmadım; lisans ve tarih GitHub'dan, içerik README ve seçili dosyalardan okundu. MIT ve Apache kodu alınırsa lisans metni `motor/LICENSE` yanına üçüncü taraf dosyası olarak eklenmeli.

## 11. Yapım sırası

Her adım tek başına oynanabilir sonuç verir ve MCP aracıyla kullanıcıya açılır.

| # | İş | Yeni dosya | Bitti sayılır |
|---|---|---|---|
| 1 | Ölçüm ekranı: bölüm başına ms, çizim çağrısı | `olcer.js` | telefonda gerçek sayılar |
| 2 | Atalet geçişi, ayak kilidi, zemine oturma | `iskelet.js`, `kisi.js` | ayak kayması < 2 cm |
| 3 | Hareket dokusu + kopya çizimi | `kalabalik.js`, `skin.glsl` | telefonda 80 kişi, en çok 12 ek çağrı |
| 4 | Renk maskesi, baş ve aksesuar çeşidi | `blender/karakter.py` | 20 m içinde ikiz yok |
| 5 | Şehir ağı biçimi + yoldan üretim + denetim | `sehirag.js`, `pipeline/` | kopuk kenar 0 |
| 6 | Yaya: yürüme, doğurma, ışık, tepki | `yaya.js` | 10 dk'da sıkışan < %1 |
| 7 | Ses yolu: gruplar, ses sınırı, engel, yankı + CC0 paket | `sesyolu.js` | 24 ses, cızırtı yok |
| 8 | Trafik: IDM, ışık, kavşak, park | `trafik.js` | 30 dk kilitlenme yok |
| 9 | Vites, el freni, araç çarpışması, A1/A0 geçişi, motor sesi | `vehicle.js` | geçişte konum sıçraması < 3 cm |
| 10 | Araca binme, inme, gasp | `binme.js` | her iki kapı ve dar alan |
| 11 | Konuşma üretimi + yaya cümleleri | `pipeline/konusma.py` | iki dil, önbellekli |
| 12 | Kuş, kedi, köpek, böcek | `hayvan.js` | bütçe içinde |
| 13 | Günlük program, bölge yoğunluğu, hava etkisi | `yaya.js` | gece ve gündüz ayrı his |
| 14 | Polis | `polis.js` | kaçış oynanabilir |
| 15 | Tırmanma, etkin ragdoll, motosiklet | - | - |
| 16 | Oyuncu için hareket eşleştirme; LLM sunucu örneği | `eslestir.js`, `sablon/` | isteğe bağlı |

3. adım en büyük kazançtır; 5. adım yaya, trafik, polis ve kuş tüneğinin ortak temelidir. Şehir üretimi başlamadan biçimi sabitlenmeli.

**Kullanıcının göreceği yüzey** (zorlanmaması için):

```js
sehir.yasam({ yaya: .7, trafik: .5, hayvan: true, saat: 18, hava: 'yagmur' });
sehir.olay('silah', p);
npc.konus('selam');
```

## 12. Riskler

1. **Telefon ısısı ve hızı.** Bütçeler tahmin; yalnız masaüstünde ölçtüm. 1. adım bu yüzden ilk sırada.
2. **Vertex doku okuma maliyeti.** K1'de köşe başına 24 okuma var. Zayıf GPU'da 2 kemik ve tek kareye düşülmeli.
3. **Hareket verisi lisansı.** En iyi kayıtlar (LaFAN1, AI4Animation) ticari kullanıma kapalı. Temiz yol: CC0 + 100STYLE (künyeyle) + üretilmiş klip.
4. **Ses lisansı.** Depo lisansı sesleri kapsamaz. Her dosya için kaynak kaydı şart.
5. **Türkçe TTS modelleri çok yeni.** Kasım-Aralık 2026 tarihli, küçük ekip işi. Sürüm sabitlenmeli, ağırlıklar yedeklenmeli.
6. **Kavşak kilitlenmesi.** Çıkış yeri denetimi ve görüş dışı silme olmadan trafik er geç durur.
7. **Kapsam.** Polis, motosiklet ve eşleştirme ilk sürüme girerse hiçbiri bitmez.

## 13. Açık kararlar

- CC BY 4.0 (künyeli) hareket verisi kabul mü? 100STYLE buna bağlı.
- Türkçe sesler dinlenip seçilmeli: Enpe, Canora ve Seda sayfalarında örnek var.
- TTS denemesi için `/tmp` altında sanal ortama paket kurma izni gerekiyor.

## 14. Kaynak sayfalar

- Kalabalık: [GAME Watch, AC Unity](https://game.watch.impress.co.jp/docs/news/20150307_691715.html) · [GDC Vault, AC Unity](https://www.gdcvault.com/play/1022141/Massive-Crowd-on-Assassin-s) (üyelik ister, izlenmedi) · [ORCA](https://gamma.cs.unc.edu/ORCA/) · [popcycle](https://red-ita.gitbook.io/traffic-plus+/learn-more/popcycle.dat)
- Trafik: [IDM](https://traffic-simulation.de/info/info_IDM.html) · [MOBIL](https://traffic-simulation.de/info/info_MOBIL.html)
- Hareket: [100STYLE](https://www.ianxmason.com/100style/) · [LaFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset) · [UAL](https://quaternius.com/packs/universalanimationlibrary.html) · [UAL 2](https://quaternius.com/packs/universalanimationlibrary2.html) · [Kimodo](https://github.com/nv-tlabs/kimodo) · [NVIDIA model lisansı](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/) · [yay formülleri](https://theorangeduck.com/page/spring-roll-call)
- Karakter ve hayvan: [Universal Base Characters](https://quaternius.com/packs/universalbasecharacters.html) (CC0, 6 gövde, 20 saç, ort. 13 bin üçgen) · [Animated Animals](https://quaternius.com/packs/ultimateanimatedanimals.html) (CC0, 12 hayvan)
- Ses: [Freesound API](https://freesound.org/docs/api/resources_apiv2.html) · [Freesound koşulları](https://freesound.org/help/tos_api/) · [Openverse koşulları](https://docs.openverse.org/terms_of_service.html) · [Sonniss](https://sonniss.com/gdc-bundle-license/) · [BigSoundBank](https://bigsoundbank.com/licenses.html)
- Konuşma: [Enpe](https://huggingface.co/Enpeai/enpe-ai-tts) · [Seda](https://huggingface.co/atasoglu/seda-tts-v0.1) · [Canora](https://huggingface.co/empiriolabsai/canora-turkish) · [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) · [Chatterbox](https://huggingface.co/ResembleAI/chatterbox) · [Supertonic 3](https://huggingface.co/Supertone/supertonic-3) · [Piper dfki kartı](https://huggingface.co/rhasspy/piper-voices/blob/main/tr/tr_TR/dfki/medium/MODEL_CARD)
- Fiyat: [ElevenLabs](https://elevenlabs.io/pricing/api) · [Google TTS](https://cloud.google.com/text-to-speech/pricing) · [Claude](https://platform.claude.com/docs/en/about-claude/pricing) · [Gemini](https://aistudio.google.com/docs/pricing)
