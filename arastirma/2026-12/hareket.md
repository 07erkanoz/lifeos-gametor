# İnsan iskeleti, hareketi ve beden fiziği (26.12.2026)

İşaretler: **[ölçüldü]** bu incelemede kendi betiğimle ölçüldü (`/tmp/gh/olcum-hareket/`, Node ve Blender 4.5.18, masaüstü i7-9700F). **[kod]** kaynak okundu. **[tahmin]** ölçülmedi. **Telefonda hiçbir şey ölçülmedi.**
Not: Ben çalışırken depo değişti (`rocketbox.py`, `insan.bin`, `Kisi` içinde `foto`). Eski sorunları eski haliyle, Rocketbox sayılarını yeni haliyle ölçtüm.

## 1. Karar

1. **"İskelet yanlış kuruluyor" kısmen doğru.** Eklem yerleri ve dirsek ekseni sağlam. Asıl hata ağda, ayak kilidinde, klip hızında ve geçişlerde.
2. **En kötü tek hata ayak kilidi** (`kisi.js bas()`): ayak bileğini kilitliyor, oysa yerde duran nokta parmak köküdür. Kaymayı azaltmıyor, üretilen yürüyüşte 8 cm'den 21 cm'ye **çıkarıyor**; gerçek kayıtta dizi 1142°/sn savuruyor. Parmak kökünü kilitleyince 0 cm ve 383°/sn [ölçüldü].
3. **Kaynak hareket: Rocketbox.** Seçiminiz doğru. Üretilen yürüyüş gerçek kayda göre yaklaşık iki kat hızlı diz savuruyor; yalnız yedek kalsın.
4. **Yeni kliplerin evresi uyumsuz.** Erkek yürüyüşlerinin yarısı sol adımla, yarısı sağ adımla başlıyor; geçişte bacaklar yarım çevrim ters düşer. Dışa aktarırken hizalayın.
5. **Yalnız klip hızı** (`Hareketler.hiz`) eski kliplerde 1,2-3,3 kat yanlış. Silahlı ve çömelen karakterler bu yüzden kayıyor.
6. **Rocketbox avatarları kendi eklem yerleriyle, ortak 52 kemik adıyla** kullanın. Ayrı iskelet sistemi gerekmez; yaptığınız yol bu ve doğru.
7. **Hareket sistemi:** oyuncuya evre eşlemeli klip + atalet geçişi + kalkış/duruş/dönüş klipleri + parmak kökü kilidi. Yayalara aynı kliplerin kemik dokusu. **Motion matching şimdi değil.**
8. **Bacak ve gövde ağı** bizim karakterlerde aşırı kaba: 14.000 üçgenin %84-92'si baş ve elde. Diz çevresinde 8-13 karışık köşe var.
9. **Fizik:** düşme için bugünkü `Ragdoll` yeterince ucuz (33 µs). Etkin ragdoll'u ona kas ekleyerek kurun, `physics.js` ile değil; orada yay-motorlu küresel eklem yok.
10. **Sayısal sınama** şart. Yukarıdaki dört hata da gözle değil sayıyla bulundu; eşikler bölüm 7'de.

## 2. Bizim koddaki hatalar (a)

### 2.1 Doğrulanan hatalar, önem sırasıyla

| # | Hata | Yer | Kanıt [ölçüldü] |
|---|---|---|---|
| 1 | Kilit bileği tutuyor; topuk kalkarken bilek doğal olarak ileri gider, kilit onu geri çeker, parmak kökü kayar | `kisi.js` 42-46: `f = I.p('foot_')`, `K.k = [x, z]` | Aşağıdaki tablo |
| 2 | Kilit eşiği gevşek: `v < .9 + .35 * hız`, yani 1,35 m/sn yürürken 1,37 m/sn giden ayak "basılı" sayılır | aynı yer | Topuk vururken erken kilit |
| 3 | `hiz()` bütün çevrimin ortalamasını alıyor; havadaki evre ve ayak değişimi de içinde | `iskelet.js` 19 | `yuru` 0,84 yerine 1,28; `kos` 2,61 yerine 6,71; `depar` 3,16 yerine 10,3; `comelYuru` 0,53 yerine 1,01 m/sn |
| 4 | Üçgen bütçesi baş ve ellere gidiyor | `karakter.py` 261-267, `_az` ağırlığı ve `DECIMATE` | sivil1: baş 7.388, el 5.404, iki kol 269, iki bacak 416, gövde 335. Bacakta ortalama kenar 7,3 cm |
| 5 | Büküm kemiği yok, deri doğrusal harmanlanıyor | `skin.glsl` `skinMat()`, `kemik.py AGAC` | Bölüm 2.3 |
| 6 | Başlangıç, duruş, yerinde dönüş yok; gövde döner, ayak sürtünür | `kisi.js guncelle()`, `trafik.js tik()` | Yerinde 90° dönüşte ayak başına 17-61 cm kayma |
| 7 | Gövde yönü yalnız sol ayaktan alınıyordu | `karakter.py kur()` | Gövde 1,1-3,5° yan dönük. **Siz bu arada düzelttiniz**; eski karakterler yeniden pişmeli. `hareket.py`'de aynı satır duruyor |
| 8 | Üretilen yürüyüşte bacak %99,9 açık | `yuruyus.js` `fazla`, `.998` | Topuk vuruşunda ayak hedefe yetişemiyor, diz kilitleniyor |

**Ayak kilidi: adım başına parmak kökü kayması (ortanca) ve en yüksek diz hızı**

| Karakter, hareket | Kilitsiz | Bugünkü kilit | Parmak kökü kilidi (denemem) |
|---|---|---|---|
| sivil1, üretilen 1,35 m/sn | 8,0 cm, 643°/sn | **21,1 cm**, 781°/sn | 0,0 cm, 534°/sn |
| sivil1, üretilen koşu 3,6 | 1,6 cm, 2134°/sn | **13,5 cm**, 2134°/sn | 0,0 cm, 2132°/sn |
| sivil1, `yuru` klibi | 20,6 cm | 7,6 cm | 8,8 cm; `hiz` da düzelince 0,0 |
| Rocketbox erkek 1,35 | ölçmedim | 1,8 cm, **1142°/sn** | 0,0 cm, **383°/sn** |
| Rocketbox kadın 1,35 | ölçmedim | 2,0 cm, 850°/sn | 0,0 cm, 375°/sn |

Sınır: denemem düz zeminde ve eğim uyumu olmadan yapıldı. Kilitli noktanın 0 çıkması beklenen sonuçtur; asıl kanıt diz hızının da düşmesidir. `hiz` düzeltilmiş eski `yuru` klibinde ise diz hızı 1527°/sn'ye çıktı; yani o klip yine elden geçmeli.

### 2.2 Sandığımız ama yanlış çıkanlar

- **Kemik ekseni (roll) çizimi bozmuyor.** Motor kemik eksenini kullanmaz; her kemiğin duruşa göre dönmesini saklar (`kemik.py`, `S = D * A`). Dirsek menteşesi hizalamadan sonra olması gerekenden yalnız 0,7-5,6° sapıyor.
- Diz menteşesi 2-17° sapıyor. Duruşta diz neredeyse düz olduğu için (6-8°) bu ölçüm gürültülüdür.
- **Dinlenme duruşu makul:** kol yatayın 47-49° altında, dirsek 39-47° bükülü. Kötü yanı: düz kol bile duruştan 45° uzakta, dirsek kumaşı hep biraz ezik.
- **Bilek burulması duruşta yok** (en çok 3°); sorun kliplerde.
- Oranlar insan sınırında: üst kol/ön kol 0,89-1,11, uyluk/baldır 0,88-1,04.

### 2.3 Hacim kaybı

Ölçü: karışık köşelerde harmanlanmış 3x3 matrisin determinantı (1 = hacim korunur, 0 = çöker). Sayı, en kötü %10'un sınırı; sivil1.

| Duruş | Omuz | Bilek | Kalça | Diz |
|---|---|---|---|---|
| Yürüyüş | 0,92 | 0,99 | 0,98 | 0,99 |
| Oturma | 0,93 | 0,79 | **0,58** | **0,60** |
| Çömelme | 0,91 | 0,95 | **0,41** | **0,37** |
| Nişan alma | **0,63** | **0,54** (bilekte 78° burulma) | 0,99 | 0,97 |

Sonuç: yürüyen yayada doğrusal harmanlama yeterli. Oturma, çömelme ve silah tutmada bozuk.

**Çözüm sırası:**
1. Ağ: gövde, kol ve bacağa taban bütçe (14.000'in en az %45'i); diz ve dirsekte en az 3 halka.
2. Büküm kemiği: `lowerarm_twist` ve `upperarm_twist` (4 kemik). Kliplere girmez; `matris()` içinde el burulmasının yarısı verilir. `ik()` bugün yalnız silah tutarken yarısını ön kola veriyor, klipte vermiyor.
3. Çift kuaterniyon yalnız yakın ayrıntı düzeyinde. Kemik başına 3 yerine 2 teksel okur. Kısalma olmaz ama dirsek ve dizde dışa şişme yapar; ölçekli kemik (`kafa`) desteklenmez. Önce 1 ve 2'yi yapıp yeniden ölçün.

Kod: `NB = 52` sabiti ve `texStorage2D(..., 156, 64)`, `i * 624` büküm kemiğiyle değişir (56 kemik: 168 ve 672).

## 3. Microsoft Rocketbox: iskelet ve animasyon

- **Lisans:** `LICENSE.md` MIT, (c) 2020 Microsoft. README 4/2022'de "417 animations" yayınını aynı depoda duyuruyor. Animasyona özel **ayrı lisans beyanı yok**; depo lisansı kapsar diye okuyorum. `insan.md` ajanı, bunu soran 24 numaralı kaydın yanıtsız olduğunu bildirdi. MIT metni ve telif satırı oyunda durmalı.
- **İskelet:** 3ds Max Biped, `Bip01`. Avatarda 80, animasyon dosyasında 121 kemik; fark uç (`Nub`) kemikleri. Yüzde göz, kapak, çene, dudak var. 3 omur, 3'er boğumlu 5 parmak, tek ayak ucu [ölçüldü].
- **Büküm kemiği yok.** Bilek ve omuz sorununu tek başına çözmez.
- **Ağ dağılımı bizden iyi:** erkek avatarda bacak 586, kol 578, gövde 768 yüz (dörtgen dahil); dizde 45 karışık köşe (bizde 8-13).
- **Dosyalar:** 471 (326 `static`, 71 `xy`, 74 `xyz`), 30 kare/sn; README 417 der, listede 471 ayrı ad saydım. Kök hareketi `Bip01` nesnesinde. `xy` ve `xyz` kökte çıkarılan eksenleri anlatır.
- **Eylemler:**
  - Yürüme: nötr, yavaş, hızlı, gezinti, yaralı, sarhoş; `walk_start`, `walk_stop`.
  - Koşma: yavaş, nötr, hızlı; `run_start`, `run_stop`, `walk_to_run`, `run_to_walk`.
  - Dönme: sol ve sağ 60/90/120/180, ayrıca 60/120/180 `_to_walk`.
  - Oturma: sandalye ve masada otur, kalk (düz, sol, sağ), bekle, kaşın, esne.
  - Sosyal: konuşma, dinleme, omuz silkme, gülme, el sallama, alkış, dans.
  - Eşyayla: telefon, içecek, çanta, şemsiye, gazete, pazar arabası, kapı çalma ve açma, fotoğraf çekme, çömelme.
- **Olmayanlar:** silah, düşme, vurulma, ayağa kalkma, zıplama, tırmanma, yan ve geri yürüme. Bunlar Quaternius ve Mesh2Motion'dan gelir.

**Aktarım denendi** [ölçüldü]: yedi klip bizim iskelete müdahalesiz geçti; yürüyüş, bekleme, oturma ve konuşma pozuna baktım, doğru (`olcum-hareket/b1.png`). Dönüş ve duruş klibine gözle bakmadım.
Tuzak: animasyon dosyasındaki "duruş" hareketin ilk karesidir, avatarınkinden 38°'ye kadar sapıyor. Duruş **avatar dosyasından** alınmalı; `rocketbox.py` böyle yapıyor.

**Evre hatası** (sol ayağın en önde olduğu an, çevrim yüzdesi) [ölçüldü]:

| | ~%25 (19-29) | ~%70 (67-74) |
|---|---|---|
| Erkek | walk_neutral, _02, _03, slow_01 | walk_neutral_01, cool_01, fast_01, stroll_01, bütün koşular |
| Kadın | hepsi | yok |

`Kisi.guncelle` geçişte `q.t = f * q.k.sure` ile aynı yüzdeden sürdürüyor; %28'den %73'e geçişte bacaklar ters düşer. Kliplerin dikişi temiz (en çok 1,5°).
İkinci sorun: `Male_Adult_01` için seçilen hızlar 1,01 / 1,05 / 1,50; ilk ikisi neredeyse aynı. Hız basamağı 0,25 m/sn olsun.

**Doğrudan mı, aktararak mı?** İkisi birden: ağ, bağlama duruşu ve eklem yerleri avatarın kendisinden; klip ortak 52 kemikten. Böylece Quaternius silah klipleri de bu avatarlarda oynar. Göz ve çene kemiği ek kanal olarak eklenir. Ayrı 80 kemikli yol, kişi başı kemik verisini %54 artırır ve klip paylaşımını bitirir.

## 4. Hareket verisi (b)

| Kaynak | Lisans ve doğrulama | İçerik | Karar |
|---|---|---|---|
| Rocketbox | MIT, dosyadan | Bölüm 3 | **Ana kaynak** |
| Quaternius UAL 1 | CC0, paketteki `License.txt` | silah, vurulma, ölme, kalkma, zıplama, yüzme, oturma | **Kullan**; hız ve ayak düzeltilsin |
| Quaternius UAL 2 | CC0, ürün sayfası | yakın dövüş, engel aşma, tarım, zombi; ücretsiz sürüm bir bölümü | **Kullan** |
| Mesh2Motion | Varlık CC0, kod MIT (README, iki lisans dosyası) | tüfekle yürü/koş/ateş/doldur, yana adım, geri yürüme, 90/180 dönüş, 4 ölüm, kapı, merdiven | **Kullan**, Rocketbox boşluğu için ilk tercih |
| 100STYLE | CC BY 4.0, sayfadan | 100 tarzda ileri, geri, yan; yürü, koş, bekle, geçiş; 60 kare/sn BVH | Künyeyle olur; ikinci aşama |
| ACCAD Open Motion | CC BY 3.0, sayfadan | Male 1/2, Female 1: yürü, koş, dön, dövüş | Künyeyle olur |
| CMU | Site iki denemede yanıt vermedi. Nara'nın notu: üründe serbest, veri satılamaz | çok geniş, temizlik ister | **Doğrulanmadı**, motor paketine koyma. 4TU'daki FBX çevirisi CC BY-NC |
| LaFAN1 | CC BY-NC-ND 4.0, README | yürü, koş, engel, düş-kalk | **Yasak** |
| Bandai Namco 1 ve 2 | **CC BY-NC 4.0**, README | günlük, dövüş, dans | **Yasak** (eski araştırmadaki "doğrulanmadı" kapandı) |
| Mixamo | Adobe SSS 403 verdi; arama özeti ve Adobe forumu: oyunda ücretsiz, ham dosya dağıtımı yasak | çok geniş | Motora koyma; kullanıcı kendi hesabıyla |
| Rokoko ücretsiz 263 | Sayfa "for commercial use" der, dağıtım koşulu yazmaz | sayfada liste yok | Motora koyma |
| Truebones | Koşul sayfasının metni okunamadı | - | **Doğrulanmadı**, kullanma |

## 5. Yeniden hedefleme (c)

Bugünkü yöntem (duruşa göre dönme + yön hizalama) doğru ve ücretsiz. Eksik kalanlar:

1. **Ayak onarımı.** Bacak oranı değişince ayak yolu sapar (Rocketbox yürüyüşü bizim iskelette kilitsiz ortalama 7-8 cm/sn kaydı [ölçüldü]). Aktarımdan sonra `ball` yolu hedef kalça boyuna ölçeklenip iki kemikli IK ile geri çözülmeli.
2. **Temas izi.** Kare başına 2 bit: parmak kökü yerde ve hızı 0,15 m/sn altında. Çalışırken tahmin gerekmez.
3. **Evre hizalama.** Döngülü klibi sol topuk vuruşu 0 olacak biçimde kaydır.
4. **Topuklu ayakkabı.** `f_walk_neutral` bizim ayakta yerden yukarıda kaldı; klip başına en alçak ayak 0'a çekilmeli.

**Mesh2Motion `Retargeter.ts`** (MIT, son itme 29.11.2026): zincirde önce yönü, sonra burulmayı eşler (260-335. satırlar). Bizim `_en_kisa` yalnız yönü eşliyor; burulma için bu alınabilir. `BoneAutoMapper.ts` ad eşlemede `eslestir()`'e fikir verir. GPL Blender eklentisi gerekmiyor.

## 6. Hareket sistemi (d) ve fizik (e)

### 6.1 Okunan depolar

**orangeduck/Motion-Matching** (MIT, son itme 06.02.2025; içindeki LaFAN1 kaynaklı veri **yasak**)
- `spring.h`: `decay_spring_damper_exact`, `inertialize_transition`, `inertialize_update`. Eski poz ile yeni klip arasındaki fark saklanır ve sönümlenir. 40 satırda JS'e geçer.
- `controller.cpp` 773-870 `contact_update`: temas izinden kilit, `unlock_radius` ile bırakma, farkı aynı yayla söndürme.
- `ik_two_bone`: `max_length_buffer` bacağı tam açtırmaz. Bizde `ik()` 0,999'a kadar açıyor.
- `database.h`: 27 özellik, 16 ve 64 karelik kutularla arama elemesi.

**Mateus-Az/nara-motion** (kod Apache-2.0, son itme 21.12.2026; `data/` ayrı lisanslı, **alma**)
- `motion/feet.js`: başlığı aynen şunu söylüyor: "A locked ball of the foot stays put". Taban 8 cm'nin altına inince kilitler, 11 cm'ye kadar tutar, yatayda 22 cm sapınca bırakır. Kopan kilit yeni adıma kadar yeniden tutmaz; titreme böyle önleniyor.
- `motion/format.js` `reach()`: bacak %96,5'ten sonra yumuşak açılır. Diz sıçramasının ilacı bu.
- `motion/braking.js`, `turning.js`: duruş ve dönüş. 959 satır; bizde Rocketbox klipleri aynı işi ucuza görür.
- `ragdoll/`: 1/600 sn adımlı XPBD, eklem sınırı ve kas; `body.js` kütle payları (de Leva 1996) ve eklem açıları işe yarar tablodur.

**orangeduck/Spring-It-On** (MIT, 23.03.2026): aynı yay formülleri, daha düzenli.

### 6.2 Telefonda 1 oyuncu + 100 yaya

| Kademe | Kişi | Yöntem |
|---|---|---|
| Oyuncu | 1 | 60 Hz: evre eşlemeli klip, atalet geçişi, kalkış/duruş/dönüş klipleri, kilit + IK, bakış, eklemeli nefes |
| Yakın yaya (0-12 m) | 8 | Aynı kod, 30 Hz; IK yalnız görünürken |
| Orta ve uzak | 90 | Kemik dokusundan kare okuma, kişi başına yalnız zaman; IK yok |

- Maliyet: 100 `Kisi` ayak IK ile 2,08 ms, IK'sız 1,39 ms, **masaüstünde** [ölçüldü]. Telefonda 3-5 kat olması beklenir [tahmin]; 100 tam kişi bütçeye sığmaz, 8 + 1 sığar.
- **Motion matching:** arama ucuz (eski araştırma: 92 µs), sorun veri. Temiz lisanslı uzun kayıt yalnız 100STYLE. Oyuncu için klip sistemi oturduktan sonra yeniden değerlendirin.
- **Blend space:** iki komşu hızı aynı evrede karıştırmak, bugünkü "en yakın klibi hızlandır"dan iyidir. Evre hizalama ön koşuldur.
- **Dönüş kuralı:** hız < 0,2 ve bakış farkı > 45° ise en yakın `turn_*` klibi oynar; gövde yönü klipten gelir. Yaya durup dönüyorsa `turn_*_to_walk`.
- **Duruş:** `walk_stop` klibinin yolu hedefe ölçeklenir; kaldırım kenarı önceden bilindiği için yayada kolaydır.
- **Bakış:** baş ±70°, göğüs payı %30; hedef 0,3 sn'de yumuşar. **Nefes:** göğüste ±0,8°, omuzda ±0,4°, 0,25 Hz, kişi başına ayrı evre.

### 6.3 Düşme ve çarpma

Bugünkü `ragdoll.js`: 15 nokta, 40 denemede yere varış 0,72 sn, uyku 1,93 sn, diz en çok 110°, dirsek 117° [ölçüldü]. Eksikleri [kod]:
- Kemik burulması yok; el ve ayak alt kemikle katı gider.
- Kas yok, ilk karede gevşer. Bu "çuval" izlenimi verir.
- Gövde parçaları birbirine çarpmaz, kol gövdeye girer.
- `kalk()` pozu sıfırlıyor; ayağa kalkma klibine geçiş yok.

`physics.js` ile kurulabilir mi? 11 parçalı beden denedim: 120 Hz'de 0,16 ms, eklem ayrılması 0,7 cm, menteşe sınır aşımı 7°; üç beden 0,34 ms [ölçüldü, masaüstü]. Ancak `ball` eklemde koni/burulma sınırı ve hedef açıya çeken motor **yok**; `hinge` motoru yalnız hız bilir.

**Öneri:** `Ragdoll` kalsın, dört ek:
1. **Kas:** her adımda noktayı klip pozuna `k = kas * (1 - exp(-h / 0,08))` kadar çek. Kas 0,03-0,34 sn arasında 1'den 0'a; kollarda 1,3 sn'ye kadar 0,6'dan 0'a (süreler Nara `giveWay`'den).
2. **Çarpma tepkisi (düşmeden):** ragdoll'u 0,35 sn yalnız üst gövdede çalıştır, sonucu klibe ekle. Bugünkü `sarsil()` yerine geçer.
3. **Gövde kapsülleri:** pelvis-göğüs ile el, dirsek, diz arasında küre-kapsül itmesi.
4. **Ayağa kalkma:** yüz üstü mü sırt üstü mü, gövde ön ekseninden; 0,6 sn kasla klibin ilk pozuna çek; `kalk` klibini atalet geçişiyle başlat. Sırt üstü için `kalk` var, yüz üstü klibi eksik.

`physics.js`'e `swing` ve hedef açılı motor ancak araçtan düşme ya da bedenin başka cismi itmesi istenirse eklenmeli.

## 7. Otomatik denetim (f)

`motor/test/hareket.test.mjs`: ekransız, saniyeler içinde. Her karakter × klip için düz zeminde; kapalı çevrimde sabit hız, dur-yürü-dur, yerinde 90°, yürürken 90°.

| Ölçü | Eşik | Bugün |
|---|---|---|
| Adım başına parmak kökü kayması (yere < 1 cm, en az 5 kare) | ≤ 1 cm; geçişte ≤ 4 cm | 21,1 / geçişte 56 |
| En yüksek diz açısal hızı, yürüyüş | ≤ 600°/sn (gerçek kayıt 370-443) | 1142-1413 |
| Aynı, koşu | ≤ 1200°/sn | 1861-2134 |
| Yere girme | ≥ -0,5 cm | -4,1 |
| Diz ve dirsek açısı | diz 0-150°, dirsek 0-150°, ters bükülme yok | uygun |
| Bilek burulması (ön kola göre) | ≤ 45° | nişanda 78-82° |
| Hacim (en kötü %10 determinant) | ≥ 0,75 | 0,37 |
| Klip hızı: `hiz()` ile basan ayağın ortanca hızı | ±%5 | %19-227 fark |
| Döngülü klipte sol temas evresi | ±%4 | iki küme |
| Döngü dikişi | ≤ 2° | en çok 1,5 |
| Bölge başına üçgen payı (gövde + kol + bacak) | ≥ %45 | %7-13 |
| Gövde yönü (omuz çizgisi) | ≤ 0,5° | 1,1-3,5 (eski pişmiş) |

Eşikleri ben seçtim; ilk temiz ölçümden sonra ayarlayın. Hazır kod: `olc.mjs`, `kapali.mjs`, `kilit-rb.mjs`, `hiz.mjs`, `faz.mjs`, `ragdoll.mjs`. Tek görüntü için `ciz.py` altı pozu yan yana basar.

## 8. Sıralı tablo

| İş | Gözle kazanç | Yük | Telefon maliyeti | Risk |
|---|---|---|---|---|
| Parmak kökü kilidi + yumuşak bacak açılması | Çok yüksek | 0,5 gün | yok | düşük; eğim ve basamakta yeniden sına |
| Klip evresi, temas izi, hız düzeltmesi | Yüksek | 0,5 gün | yok | düşük |
| Kalkış, duruş, dönüş klipleri + atalet geçişi | Çok yüksek | 2-3 gün | küçük | orta |
| Rocketbox avatarları | Yüksek | sürüyor | bellek (`insan.md`) | animasyon lisans beyanı |
| Hareket sınaması | Dolaylı, kalıcı | 0,5 gün | yok | yok |
| Ağ bütçesi (bizim karakterler) | Orta | 0,5 gün + pişirme | yok | düşük |
| Kemik dokulu kalabalık | Orta (sayı artar) | 3 gün | düşürür | orta |
| Büküm kemikleri | Orta, FPS'te yüksek | 1 gün | %8 kemik verisi | düşük |
| Kaslı ragdoll + kalkma | Orta | 2-3 gün | küçük | orta |
| Motion matching | Orta, yalnız oyuncu | 1-2 hafta | 2,5 MB + arama | veri lisansı |

Süreler [tahmin].

## 9. İlk yapılacak 3 iş

**1. `motor/js/kisi.js bas()`**
- Kilit noktası `I.p('ball_' + s)` olsun. Temas: yükseklik < 1,2 cm (bırakma 2 cm) ve dünya hızı < 0,6 m/sn; klipte temas izi varsa onu kullan.
- Bilek hedefi = klip bileği + (kilit noktası - klip parmak kökü). Fark bırakılınca 0,08 sn yarı ömürle sönsün; sapma 20 cm'yi geçerse bırak ve yeni adıma kadar tutma.
- Eğim ve kalça indirme kodu kalsın. `iskelet.js ik()` bacakta `reach()` benzeri yumuşak sınır kullansın (%96,5 üstü).
- Çalışan taslak: `/tmp/gh/olcum-hareket/kilit.mjs` içindeki `bas2`.

**2. `motor/blender/rocketbox.py hareketler()` ve `iskelet.js hiz()`**
- Döngülü klipte `K` ve `P`'yi sol topuk vuruşu 0. kareye gelecek biçimde kaydır (son kare = ilk kare; önce onu at, sonra ekle). `insan.json`'a `temas` ekle.
- `insan-klipler.json`'a `turn_left/right_60/90/120/180`, `turn_*_to_walk`, `run_start`, `run_stop`, `sit_down_chair_*`, `sit_stand_up_*` ekle.
- `hiz()`: ortalama yerine, en alçak ayağın 2 cm yakınındaki noktaların geriye hızının **ortancası**.

**3. `motor/js/iskelet.js` atalet geçişi, `kisi.js` durum geçişleri, `motor/test/hareket.test.mjs`**
- `oynat()` yeni klipte farkı ve hızını saklasın; `ilerle()` tek klip örnekleyip farkı söndürsün (yarı ömür 0,1 sn).
- Durumlar: bekle → kalkış → yürü → duruş → bekle; yerinde dönüş. Sınama bölüm 7 eşikleriyle geçmeden iş bitmiş sayılmasın.

## 10. Almayacaklarımız

- LaFAN1, Bandai Namco, AI4Animation verisi: ticari kullanıma kapalı. Holden'ın deposundaki `resources/` da LaFAN1 kökenli.
- Nara `data/`: CMU ve CC BY karışık. Yalnız kod.
- CMU ve Truebones: koşulu kaynağından okuyamadım. Mixamo ve Rokoko: motorla dağıtım belirsiz ya da yasak.
- Öğrenilmiş motion matching (`lmm.h`): veri ve eğitim ister, kazancı yalnız bellek.
- Yalnız ragdoll için yeni fizik motoru: bugünkü çözücü yeterince ucuz.
- `yuruyus.js`'i daha çok ayarlamak: gerçek kayıt varken boşa emek. Kaydı olmayan oranlar (çizgi film, çocuk) için kalsın.
