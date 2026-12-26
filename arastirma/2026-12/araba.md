# Arabalar, sürüş ve yaşayan trafik (26.12.2026)

İşaretler: **[okudum]** kaynak kod ya da sayfa, **[ölçtüm]** bu makinede Node ile çalıştırdığım kendi kodumuz, **[tahmin]** ölçülmedi. Telefonda hiçbir şey ölçülmedi.

## 1. Karar

1. Eksik olan önce **cam ve iç mekân**, sonra **model ayrıntısı ve çeşit**, sonra **kamera**. Boya modeli kötü değil; şehirde kapalıydı.
2. Çalışırken `ornekler/sehir/src/main.js` değişti (ben değiştirmedim): sahneye `cevre:` eklendi, boya cilası ancak o zaman açıldı. Yeni kare belirgin daha iyi. Bu satır kalmalı.
3. **"Gerçekçi, markasız, sürülebilir araç yok" bulgumuz (`sehir-akis.md` 6.3) eskidi.** CC BY ile ticari kullanıma açık iki kaynak var: *comrade1280* (20 markasız araç, 6-13 bin üçgen) ve *DanielZhabotinsky* (uydurma adlı, çoğu 11-28 bin üçgen).
4. İkisi de Sketchfab'de; indirme **kullanıcının hesabıyla** yapılır. Dosyaları açamadım; üçgen ve lisans bilgisi sayfa kaydındandır.
5. Cam: trafikte **gölgelendiricide hesaplanan kabin** (saydamlık ve sıralama yok), yalnız oyuncunun aracında gerçek saydam cam + iç ağ.
6. Hazır fizik motoruna geçme. `vehicle.js` lastiği Rapier/cannon ışın aracından daha iyi; eksiği yumuşak süspansiyon, el freni, savrulma denetimi ve kamera.
7. Deneme kopyamda 5 küçük değişiklik ölçüldü: yatma 1,1° → 2,7°, slalomda kayma 8,5° → 4,3°, el freniyle 1 sn'de 42° yerine 102° dönüş.
8. Trafikte IDM, ışık, geçiş hakkı zaten var. Olmayan: **şerit değiştirme, sinyal lambası, korna, park etme, engelin yanından geçme**. `sinyal` hesaplanıyor ama çizilmiyor; `korna()` yazılmış ama hiç çağrılmıyor.
9. Çeşit arttıkça çizim çağrısı sorun olur: şehirde kare başına ortanca 246, en çok 380 araç çağrısı [ölçtüm]. Uzak araç için tekerli tek ağ ve toplu çizim şart.
10. Sıra: (1) cam + ışıklar, (2) 6-8 yeni model, (3) sürüş + kamera, (4) trafik davranışı.

## 2. Bugünkü durum
### 2.1 Arabaları yapay gösterenler (önem sırasıyla)

Kareye (`/tmp/dz/s_3.png`, 09:34 hâli) ve koda bakarak:

| # | Görünen | Koddaki nedeni | Çözüm |
|---|---|---|---|
| 1 | Camlar koyu, opak; ön camda bulanık lekeler | `hazir_arac.py` `camm()` + `_cam`: koltuk silueti **dokuya boyanmış** (`ton`), bakış açısıyla kaymıyor | 5.1 kabin |
| 2 | Yan yüzey tek parça plastik kalıp | Kapı aralığı yalnız doku çizgisi (`DERZ`, gövde renginin koyusu); cam çevresinde fitil/çıta, kapı altında ayrı parça az | LOD0'da gerçek oluk (8-12 mm), siyah fitil, çamurluk içi |
| 3 | Beyaz ayna "top" gibi, ızgara/plaka boş, sis farı düz siyah leke | `ayna`, `plaka`, `alt_izgara`: tek renkli kutular | Yeni modeller; uydurma plaka dokusu |
| 4 | Her yerde aynı 4 gövde | `OTO`: kompakt, sedan, kamyonet, otobüs. Park edenlerde yalnız ilk üçü, %50 kompakt | En az 10 gövde; mahalleye göre dağılım |
| 5 | Işıklar canlı değil | Tek `glow`; sinyal, geri vites, park lambası ayrımı yok | 5.3 |
| 6 | Hepsi yeni yıkanmış | `boya()` kir üretiyor ama araç başına değişmiyor; çizik/kir yalnız `hasar` verilirse. Şehir `hasar` vermiyor | Araç başına kir + toz tohumu; şehirde `AracHasari` |
| 7 | Yatmayan, yaylanmayan gövde | Trafikte yalnız öne-arkaya eğim (en çok 2°), yana yatma yok; oyuncuda 1,1° | 4.2 ve `parca()` |
| 8 | Boş sürücü koltuğu | İç yok | 5.1 kutu sürücü; yakında `Kisi` oturma pozu |

Sayılar [ölçtüm]: gövde 5.200-5.330, teker 1.510 üçgen; tam araç yaklaşık 11.200. Üçgenin yarıdan çoğu tekerlerde. Gövde atlası 1024².

### 2.2 Sürüş ölçümü (kuru asfalt, bizim `otoTarif`)

| | 0-100 | 100-0 | tam direksiyon 14 m/sn | yatma | fren dalışı |
|---|---|---|---|---|---|
| kompakt | 15,6 sn | 38,6 m | 0,95 g | 1,2° | 1,1° |
| sedan | 10,3 sn | 38,7 m | 0,94 g | 1,1° | 1,0° |
| kamyonet | 12,4 sn | 39,0 m | 0,94 g | 1,0° | 0,7° |
| otobüs | yetişmiyor | 40,2 m | 0,61 g | 1,0° | 0,6° |

- **Hız ve fren gerçekçi; sorun orada değil.** Otobüs fren ve tutuşta fazla iyi (gerçekte ~0,6-0,7 g fren beklerim [tahmin]).
- **Gövde neredeyse kıpırdamıyor.** Sıradan araçta 1 g'de yaklaşık 4-6° beklenir [genel bilgi, kaynak okumadım]. Sebep: denge çubuğu `kS*.55` ve kuvvetin temas noktasının 12 cm üstüne uygulanması.
- 22 m/sn'de tam direksiyonda dönüş hızı önce kalıcı değerin **1,49 katına** fırlıyor: "sinirli" his.
- Hava direnci 1,1·v²; sıradan binekte ~0,4·v² [hesap: ½·1,2·0,3·2,2].
- **Kamera asıl eksik:** şehirde araçta da yaya kamerası `OrbitCamera` kullanılıyor. Görüş açısı sabit, hız/ivme/darbe etkisi yok. Yarıştaki `YarisKamera` bunların hepsini yapıyor.
- Vites yalnız seste (`sehirses.js`, `vites`); çekişte kesinti yok, bu yüzden ses ile hareket kopuk.

## 3. Model kaynakları
### 3.1 Alınabilecekler

| Kaynak | Lisans (doğrulama) | Üçgen | Görünüş | Marka/tasarım riski |
|---|---|---|---|---|
| [Generic passenger car pack](https://sketchfab.com/3d-models/20f9af9b8a404d5cb022ac6fe87f21f5), comrade1280 | **CC BY 4.0** (sayfa kaydı: "Commercial use is allowed") | sedan 7.122, station 6.982, hatchback 6.808, kompakt 7.257, coupe 6.022, minivan 7.450, spor 6.268, pikap 6.918, SUV 7.951, arazi 6.502 | Orta; 6 renk dokusu, metal/pürüz/saydamlık haritası | **En düşük.** Sahibi gerçek araçlara benzerliğin "en az ya da hiç" olduğunu yazıyor (kendi beyanı) |
| [Generic civil service pack](https://sketchfab.com/3d-models/8ff2a13f30914932a70c7950cfa58465), comrade1280 | **CC BY 4.0** (aynı yol) | ambulans 9.404, otobüs 9.062, itfaiye 12.110, çöp 12.747, polis 8.454, posta 6.031, okul 11.472, taksi 7.306, çekici 7.955, servis 8.216 | Orta; içi **sahte**, koyu cam arkasında | Gövde düşük; **üstündeki yazı/arma temizlenmeli** (polis, posta, otobüs, ABD görünümlü) |
| [DanielZhabotinsky](https://sketchfab.com/DanielZhabotinsky), ~130 araç | Model başına **CC BY 4.0**; ayrıca metinde koşulsuz izin. **Üçü "Free Standard"**: Suggan '53, Milano '95 Racemod, Car material System → alma | aşağıda | **En iyi görünüş**: ~20 doku, bir kısmında dokulu iç | Adlar uydurma, ama siluetler gerçek arabalardan esinli; **model model seçilmeli** |
| Khronos [Car Concept](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept) (elimizde) | **CC BY 4.0**, Eric Chadwick / DGG (`LICENSE.md` okundu); **Khronos logoları lisans dışı** | 213.347 ham [ölçtüm]; silecekler 24.336, her tekerin en büyük parçası 12.176 | Çok iyi, gerçek iç mekân | Kavram araba; `Khronos_C` ve plaka dokusu silinmeli |
| [kayquer/rally-cars](https://github.com/kayquer/rally-cars-low-poly-3d-models) | **CC0** (`LICENSE` okundu) | 89 araç, 2.844-4.506, ortanca 3.642 | Eski konsol tarzı | Düşük, uydurma marka. Yalnız çok uzak (LOD2) |
| Gazebo Fuel [Hatchback/SUV/Pickup/Bus](https://app.gazebosim.org/OpenRobotics/fuel/models/Hatchback) | **CC0** (Fuel API) | 1.576 / 3.028 / ölçülmedi / 2.080 [ölçtüm] | Küçük dokulu, eski | **Yüksek:** SUV açıkça H2'ye, pikap bir Ford'a benziyor (gözle). Alma |

DanielZhabotinsky'den önerilen ilk seçim (sayfadaki üçgen): `Kiri '10` sedan 13.035, `Kiri '94` sedan 14.646, `Murphy '92` sedan 16.447, `Milano '95` hatchback 18.064, `Conquer '89` pikap 21.130, `Shvan '92` panelvan 23.045, `French delivery van` 6.963 (sahibi tekerleri değiştirmeyi öneriyor), `Olympic '95` coupe 11.841.
**Ayrı tutulacaklar:** `Compact '07` (Smart'a çok benziyor), `Urban '10` (Duster'a çok benziyor): karelere bakarak benim yargım.

### 3.2 Marka ve tasarım hakkı (hukuki görüş değil)

- CC BY yalnız modelcinin telif hakkını verir. **Marka ve tasarım hakkı vermez**; Khronos dosyası bunu açıkça yazıyor.
- Temizlik listesi: arma, model adı, ızgara imzası, jant göbeği, plaka, kapı/kamyon yazısı, dosya ve doku adları.
- Arma silmek silueti değiştirmez. Seçilen her gövdede **ön yüz, far ve stop biçimi** bizim `hazir_arac.py` parçalarıyla değiştirilsin; risk ve tek tiplik birlikte azalır.
- AB'de tescilli tasarım en çok 25 yıl korunur [genel bilgi]; 80-90'lar gövdesi yenisinden az riskli. Marka hakkı süresizdir. Mağaza yayını öncesi hukukçuya sorulmalı.
- Atıf ekranı zorunlu: ad, sahip, bağlantı, "CC BY 4.0", "değiştirildi". `modeller.json` `kaynak`/`lisans` alanı zaten var; oyunda "Emeği geçenler" sayfasına otomatik dökülsün.

### 3.3 Telefon bütçesi [tahmin]

LOD0 (<14 m) 12-16 bin (tekerler dahil), LOD1 (14-45 m) 4-5 bin, LOD2 (45 m+) 900-1.500 tekerli **tek ağ**. `sehir-akis.md` araç bütçesi 45 bin üçgen: 2 LOD0 + 3 LOD1 buna sığar, fazlası sığmaz; LOD0 en yakın 2 araca verilsin. Teker 1.510 → LOD1'de 300.

## 4. Sürüş fiziği: okunan depolar

| Depo | Lisans / son etkinlik | Dosya ve nasıl çalıştığı | Bize |
|---|---|---|---|
| [JoltPhysics](https://github.com/jrouwe/JoltPhysics) | MIT, 24.12.2026 | `WheeledVehicleController.cpp`: boyuna ve yanal ayrı eğri (0,06 kaymada ve 3°'de 1,2; sonra 1,0). Motor-debriyaj-teker **örtük Euler** ile matris olarak çözülür. Varsayılan sınırda **sürtünme çemberi yok**, geri çağrıyla eklenir | Kilitli diferansiyel, `VehicleTransmission.cpp` vites durum makinesi (kayarken ya da devir düşerken vites büyütmez) |
| [Rapier](https://github.com/dimforge/rapier) | Apache-2.0, 10.10.2026 | `ray_cast_vehicle_controller.rs`: Bullet kökenli; yanal hızı tek adımda sıfırlayan dürtü, sabit `friction_slip`, `fwd_factor .5`. Kayma açısı eğrisi yok | Almaya değmez; bizimki daha ileri |
| [cannon-es](https://github.com/pmndrs/cannon-es) | MIT, 06.01.2024 | `RaycastVehicle.ts`: aynı yöntem | Aynı |
| [Godot-Advanced-Vehicle](https://github.com/Dechode/Godot-Advanced-Vehicle) | MIT, 17.12.2026 | `tire_models/`: Pacejka, fırça ve eğri. İki kayma normalize edilip bileşke alınır, kuvvet oranla bölünür. `calculate_slip_ratio` 1 m/sn altını yumuşatır. Ackermann ve yüke duyarlılık var | **En yararlı.** Birleşik kayma ve düşük hız harmanı |
| [icurtis1/raycast-vehicle](https://github.com/icurtis1/raycast-vehicle) | MIT, 05.07.2026 | `src/Vehicle.js` `_applyAssists`: yanal tutuş durağan yükün 2 katıyla sınırlı; inişten sonra 0,35 sn'de %40'tan tama çıkar; duvardan kaydırma yardımı | İniş sonrası tutuş ve duvar yardımı: ucuz, hissedilir |
| [Sketchbook](https://github.com/swift502/Sketchbook) | MIT, 10.10.2024 | `Car.ts`: direksiyon yaylı; sınır hızla küçülür ama **kayma açısı kadar karşı kırmaya hep izin verir** | Aynı fikir 4.2'de denendi |
| [VDrift](https://github.com/VDrift/vdrift) | **GPL-3**, 06.12.2026 | `cartire3.cpp`: fırça modeli, tutunma/kayma sınırı için 4. derece denklem | Yalnız fikir; oyunumuz için fazla |
| [SuperTuxKart](https://github.com/supertuxkart/stk-code) | **GPL-3**, 20.12.2026 | `skidding.cpp`: kayma durum makinesi; gövdenin **görsel** dönüşü fizikten ayrı | Yalnız fikir; `YarisAraci` zaten benzer |

### 4.1 `vehicle.js` ile karşılaştırma

Bizde var: 6 eksen, yay + ayrı sıkışma/açılma sönümü, dip vurma, denge çubuğu, kayma açısı eğrisi (tepe 8,6°, sonra %78), yük duyarlılığı, sürtünme çemberi, zemin/ıslaklık. Bizde yok:
- **Gerçek teker hızı.** `w.w` görsel; kilitlenme, patinaj, ABS, vites çekişi buradan doğar.
- El freni, savrulma denetimi, karşı direksiyon, vites kesintisi. (`yasayan-dunya-ses.md` 5.4 el freni, vites ve karşı direksiyonu önermişti; hâlâ yok.)

### 4.2 Denenmiş değişiklikler [ölçtüm]

Çalışan kopya: `/tmp/gh/olcum/p/vehicle.js` (depo dosyasına dokunulmadı), ölçüm: `/tmp/gh/olcum/{v,el}.mjs`.

1. Direksiyon sınırı tutuştan: `mx = min(steer[0], atan(2*WB * mu*.92*G / v²) + .105)`; dönme hızı 2,6 → 28 m/sn'de 1,1 rad/sn.
2. Karşı direksiyon: kayma 0,10 rad'ı geçince `-0,6 × kayma`.
3. Denge çubuğu `.55 → .05`, kuvvet kolu `.12 → .02`.
4. El freni: arka tutuş ×0,62 + ek fren.
5. Savrulma denetimi: dönüş hızı `v·tan(st)/L` ve `mu·g/v` sınırını aşarsa ters moment; el freninde kapalı.
6. Hava direnci `1,1 → 0,42`; fren payı ön .32 / arka .18.

| Sedan | Eski | Yeni |
|---|---|---|
| Yatma (14 m/sn tam dönüş) | 1,1° | 2,7° |
| Slalom 22 m/sn: kayma / son hız | 8,5° / 19,6 | 4,3° / 21,9 |
| Frenle kaçış: kayma | 7,5° | 4,4° |
| Dönüş hızı aşımı, 22 m/sn | 1,49 | 1,31 |
| Direksiyon bırakınca düzelme | 0,34 sn | 0,19 sn |
| El freni + direksiyon 1 sn (15 m/sn) | 42°, kayma 3° | 102°, kayma 47° |
| 100-0 | 38,7 m | 39,6 m |

Uyarı: otobüste bu ayar **kötü** (8 m/sn'de kayma 16°, tutuş 0,46 g). `denge`, `kol`, `esc` araç tarifinde olmalı; otobüs eski değerleri korusun. Pacejka'ya geçmek ölçülebilir kazanç getirmez; mevcut eğri aynı biçimde. Oyuncu denemesi yapılmadı.

### 4.3 Kamera

`camera.js` içine `AracKamera` (`YarisKamera` temel alınır, değerler başlangıç önerisi):
- Yön: hız yönü %65 + gövde yönü %35, yumuşatma 3,5/sn; geri viteste 1 sn sonra arkaya döner.
- Uzaklık `boy*1,15+1,6`; ivmeyle ±0,5 m. Görüş 0,82 → 30 m/sn'de 1,0 rad.
- Bakış noktası dönüşün içine 0-1,2 m kayar. Darbede `sarsinti(guc/12)`; bozuk zeminde 1-2 cm titreşim.
- Kullanıcı bakınca 1,5 sn serbest (`free` zaten var), `duvar()` denetimi korunur.

## 5. Çizim önerisi (telefonda)

### 5.1 Cam ve kabin

Okunanlar: [three-interior-mapping](https://github.com/mohsenheydari/three-interior-mapping) (MIT, 2022; ışını kutunun en yakın duvarına götüren üç satır), [three-fenestra](https://github.com/codedgar/three-fenestra) (MIT, 2026; bina penceresi için). İkisi de oda içindir; araç için kutular eklenir.

**A. Trafik ve park (ek çizim yok).** `asset.frag` `CILA` içinde `cam` maskesi zaten hesaplanıyor. `vHas.xyz` araç uzayındaki noktayı veriyor.
- `asset.vert`: `flat out vec3 vKam = transpose(mat3(uModel))*(uCam.xyz-uModel[3].xyz);`
- `asset.frag` (taslak, derlenmedi):
```glsl
uniform vec4 uKab, uKol;  // uKab: yarı en, taban y, tavan y, gösterge z; uKol: ön koltuk z, arka koltuk z, sürücü 0/1, arka cam z
float kutu(vec3 p, vec3 iv, vec3 c, vec3 h){ vec3 m=(c-p)*iv, k=abs(iv)*h, a=m-k, b=m+k; float n=max(max(a.x,a.y),a.z), f=min(min(b.x,b.y),b.z); return f>max(n,0.) ? max(n,0.) : 1e3; }
vec3 kabin(vec3 p, vec3 d, out float acik){ vec3 iv=1./(d+sign(d)*1e-4+step(abs(d),vec3(0.))*1e-4); /* gösterge, 2 ön koltuk, arka sıra, sürücü: en yakını; çarpmazsa kabin kutusundan çıkış */ ... }
```
- Çıkış noktası cam yüksekliğindeyse (`y > bel çizgisi`) `acik=1`: karşı camdan **`tCevre` küpü** görünür. Aracın "içinden bakılıyor" hissini bu verir.
- Renk = kabin × tavan gölgesi (0,25-0,5) × cam rengi (0,55-0,7) + mevcut Fresnel yansıması. Güneşte yansıma baskın, gölgede iç görünür.
- `camm()` siluet tonu kaldırılır (sabit koyu). Yalnız LOD0-1; LOD2 eski koyu cam. Otobüste koltuk sırası `mod(z, .8)` ile tekrarlanır.
- Maliyet [tahmin]: yalnız cam pikselinde 5 ışın-kutu; ekranın küçük bölümü. Kapı: Adreno'da ≤0,3 ms fark.

**B. Oyuncunun aracı.** Camsız gövde + `*_ic` (koltuk, gösterge, direksiyon, 2,5-4 bin üçgen) opak; `*_cam` gökten sonra, `BLEND` açık bölümde: `sehirciz.js` `render()` içinde `S.izler?.ciz`'den hemen önce, `depthMask(false)`. Ön çarpımlı karışım zaten kurulu: renk = yansıma, alfa = 0,25-0,45. Önce arka yüz, sonra ön yüz. Kırılma (sahne kopyası) **yapma**: telefonda kare belleğini ana belleğe taşır, bozuk maliyet.
Direksiyon ve sürücü (`Kisi`) aynı çizimde döner; cam çatlağı dokusu (`hasar`) B'ye taşınır.

### 5.2 Boya

Mevcut iki kat boya (pul + cila + damla) yeterli. Eklenecek:
1. Araç başına `kir` (0-1): `l.y` alt bandı, çamurluk çevresi ve arka yüzde toz; `rough` artar, cila azalır. Yeni uniform yok: `uTint.a` yerine ayrı `vec4 uArac` (kir, sinyal, geri, park).
2. Renk türü: düz (beyaz, sarı, kırmızı) pul 0; metalik (gri, mavi) pul 1. Bugün hepsi pullu, plastik/sedef hissinin bir nedeni.
3. `tCevre` **oyuncunun** konumundan çekiliyor (`kupYon` 15 m küre). 30 m ötedeki araçta yanlış; orada `lod` +1,5 ve gök küpüne geçiş.
4. Gövde altı için pişmiş AO var; yere temas gölgesi aracın boyunda dikdörtgen olsun (`heroAO` kutusu gibi).

### 5.3 Lambalar

`em` zaten doku alfasından, renk dokudan geliyor. Araç uzayı ile ayrım **ek doku istemez**: turuncu = sinyal, kırmızı = stop, beyaz = ön/geri; sol/sağ = `vHas.x`, ön/arka = `vHas.z` işareti.

| Lamba | Koşul | Parlaklık (başlangıç) |
|---|---|---|
| Park/kuyruk | `gece > .3` ya da yağmur | 1,2 |
| Fren | `c.fren` (0,1 sn'de yükselir) | 7 (bugünkü) |
| Sinyal | `c.sinyal`, 1,5 Hz, %50 açık; park ederken dörtlü | 5 |
| Kısa far | gece/yağmur/sis | 6 + yakın 8 araçta mevcut `farIsik` |
| Geri | `v < -.2` | 3 |

Uzakta (>45 m) lamba 1 pikselden küçülür: kameraya dönük küçük parlak dörtgen (tek toplu çizim, ön 2 + arka 2). Yan yüzü bakış açısıyla sönsün. CARLA `VehicleLightStage.cpp` (MIT) aynı kuralı kullanıyor: yol üstündeki ilk kavşak dönüşü sinyali, fren > 0,5 stop lambasını yakar.

### 5.4 Çizim çağrısı

[ölçtüm] 64 hareketli + 262 park eden araçta, görüş süzgecinden önce: liste ortanca 246, %95 346; gövde ortanca 84. Ayna ve küp yüzü `dynCiz`'i yeniden çağırıyor. `LOD2 = gövde+teker tek ağ` ve tür başına toplu çizim (`vInst` benzeri, örnek başına matris + renk + lamba) ile ~60'a iner [tahmin]. Yeni modeller **bundan sonra** şehre girmeli.

## 6. Trafik yapay zekâsı

| Depo | Lisans / son etkinlik | Okunan ve değeri |
|---|---|---|
| [HighwayEnv](https://github.com/Farama-Foundation/HighwayEnv) | MIT, 25.12.2026 | `vehicle/behavior.py` `mobil()`, `change_lane_policy()`: 1 sn'de bir karar; yeni arkadakine >2 m/sn² fren yaptırma; geçiş sürerken **iki şeridin öndekine göre küçük ivme**; aynı yere giren varsa vazgeç |
| [traffic-microsim](https://github.com/SaintPepsi/traffic-microsim) | MIT, 01.06.2026 | `index.html` `mobilDecision` (316. satır): düz JS, sürücü tipleri (sakin, atak...). **Taşıması en kolay** |
| [CityFlow](https://github.com/cityflow-project/CityFlow) | Apache-2.0, 19.08.2025 | `lanechange.cpp` `insertShadow`: geçiş boyunca hedef şeride **gölge araç** konur, arkadaki ona göre yavaşlar; kavşağa <30 m kala geçiş yok |
| [CARLA](https://github.com/carla-simulator/carla) trafficmanager | kod MIT, 21.12.2026 (varlıkları ayrı) | `CollisionStage.cpp` `NegotiateCollision`: iki aracın önündeki yol koridorları kesişirse, yolu ötekine uzak olan geçer; eşitlikte açı. 90 sn takılan araç silinir (kırmızıda 180) |
| [RoadTrafficSimulator](https://github.com/volkhin/RoadTrafficSimulator) | MIT, 25.04.2015 | `trajectory.coffee`: şerit değiştirme iki şerit arasında Bezier; eski şerit 2 araç boyu sonra bırakılır |
| [traffic-simulation-de](https://github.com/movsim/traffic-simulation-de), [movsim](https://github.com/movsim/movsim) | **GPL-3** | IDM/MOBIL'i geliştirenlerin çevresi; yalnız fikir. Kod kopyalanmaz |

Bizim `trafik.js` [ölçtüm, 10 dk benzetim]: 40 araçta ortalama 17,8 km/sa, %16'sı duruyor, en uzun takılma 54 sn; 70 araçta 15,3 km/sa, %22, 64 sn. Adım 0,05-0,07 ms: **işlemci bütçesi bol**. 78 yol şeridinin 32'sinde komşu şerit var, `l.sol/l.sag` hazır ama kullanılmıyor. 436 park yeri var.

**Şerit değiştirme** (`#serit(c)`, 1 sn'de bir, `id`'ye göre kaydırmalı):
- Aday `l.sol`, `l.sag`; koşul `l.boy - c.s > 30`, `v > 3`, `rez < 0`, son geçişten 6 sn sonra.
- Güvenlik: yeni arkadakinin IDM ivmesi > -2,5; boşluk ≥ boy + 2.
- Kazanç: `(benSonra - benÖnce) + 0,2*(arkadakilerin farkı) > 0,3`. Sağ şeride +0,1.
- Önce 1 sn sinyal, sonra 3 sn geçiş: `#yaz` iki şeridin noktasını `smoothstep` ile karıştırır. Araç bu süre **iki `dizi`'de de** bulunur (gölge). Bitince `#sec(c)` yeniden (dönüş hakkı değişir).

**Acil fren ve kaçınma:** `engel` testi bugün düz ileri dikdörtgen; virajda yanlış. `iz(c, 4/8/14/22)` noktalarına uzaklıkla değiştir. Çarpışma süresi <1,2 sn → -8 m/sn² + korna. Engel duruyor ve şerit kenarında ise 1,2 m'ye kadar yana kay (`c.kay`), hız 4 m/sn; sığmıyorsa bekle.

**Korna:** öndeki 4-7 sn kıpırdamıyor ve ışık yeşil; acil fren; oyuncu yolu kesti. Araç başına 8 sn, şehirde 1,5 sn bekleme. `sehirses.korna(g, yan)` hazır; `trafik.olay` listesiyle bağlanır.

**Park etme:** `ag.park[i].serit` bağı hazır. *Girme:* boş yer + arkasındaki yer de boş, 25 m kala sinyal, 3 m/sn, Bezier ile öne girer; `AracCizer.park` listesine geçer ve `kati` olur. *Çıkma:* 2 sn sinyal, şeritte arkadan gelene `3v + 6` m varsa çıkar. Aynı anda en çok 2 araç. Geri geri paralel park yapma: iş çok, kazanç az.

**Kişilik:** `huy`, `T`, `a` zaten rastgele; tipe bağla (sakin %35, normal %50, atak %15). **Yana yatma:** `parca()` içinde `yat` gibi `-v·dönüş·0,004` rad, en çok 0,05.

## 7. Sıralı tablo

| Sıra | İş | Görülen kazanç | İş yükü [tahmin] | Telefon maliyeti [tahmin] | Risk |
|---|---|---|---|---|---|
| 1 | Kabin gölgelendiricisi (5.1 A) | Çok yüksek | Orta | Düşük | Dar açıda kutu görünümü |
| 2 | `cevre` açık kalsın | Yüksek | Yapıldı | Orta: karede ek küp yüzü | Telefonda ölçülmedi |
| 3 | Araç kamerası + 4.2 ayarları | Yüksek (his) | Küçük | Yok | Otobüs ayrı ayar |
| 4 | 6-8 yeni gövde + LOD | Çok yüksek | Büyük | Bellek; doku dizisi gerekir | Tasarım hakkı, atıf |
| 5 | LOD2 tek ağ + toplu çizim | Dolaylı (hız) | Orta | **Kazandırır** | Çizici değişikliği |
| 6 | Sinyal, park, geri lambası | Yüksek (gece) | Küçük | Çok düşük | Turuncu doku payı gerek |
| 7 | Şerit değiştirme, korna, kaçınma | Yüksek | Orta | Çok düşük | Kilitlenme; uzun benzetim testi |
| 8 | Kir ve şehirde hasar | Orta | Küçük | Düşük | - |
| 9 | Oyuncu aracı gerçek cam + iç | Yüksek (yakın) | Büyük | Orta (üst üste çizim) | Sıralama |
| 10 | Park etme/çıkma | Orta | Orta | Yok | - |
| 11 | Gerçek teker hızı, vites çekişi | Orta | Orta | Yok | 120 Hz'de sertlik; örtük çözüm |

## 8. İlk yapılacak 3 iş

**1. Cam ve lambalar**
1. `asset.vert`: `vKam` ekle. `asset.frag`: `kabin()`, `cam` dalında albedo yerine kullan; lamba maskesi `vHas` ile.
2. `sokak.js` `OTO`: her türe `kabin: [...]`; `parca()` `D.push` içine `kabin` ve `lamba: [kir, sinyal, geri, park]`. `sehirciz.js` `dynCiz`: iki uniform gönder.
3. `hazir_arac.py` `camm()`: siluet tonunu kapat; ön/arka köşeye turuncu parça; araçları yeniden pişir.
4. Kapı: aynı karede eski/yeni; yandan bakınca karşı pencereden sokak görünmeli; telefonda ms farkı ölçülmeli.

**2. Sürüş ve kamera**
1. `/tmp/gh/olcum/p/vehicle.js` farkını `vehicle.js`'e al; `denge`, `kol`, `hava`, `esc` varsayılanı **eski davranış** olsun (Yosun bozulmasın), yeni değerleri `otoTarif` versin; otobüs hariç.
2. `camera.js`: `AracKamera`; `ornekler/sehir/src/main.js` `bin()`/`in_()` içinde kamera değişsin. "Fren" düğmesi `elfreni` olsun (joystick geri zaten fren).
3. `motor/tests/surus.test.mjs`: 100-0 m, yatma, slalom kayması, el freni dönüşü için aralık denetimi.

**3. Yeni araç filosu**
1. **Kullanıcı** Sketchfab'den iki comrade1280 paketini ve 3.1'deki 4-5 modeli indirir (hesap girişi ister). Lisans sayfasının tarihli görüntüsü saklanır.
2. `motor/blender/hazir_arac.py` yanına `disari_arac.py`: ölçekle (ön +Y), gövde/teker/cam/iç ayır, armayı sil, ön yüz + plaka + lambayı bizimkilerle değiştir, boyayı beyaza çek, mevcut 1024 atlasa pişir, 3 LOD.
3. Önce LOD2 tek ağ + toplu çizim (`sehirciz.js` `dynCiz`). Sonra `OTO` ve `ARAC_TUR` kaydı; `denetle`: üçgen sınırı, dingil ölçüsü, lisans alanı.
4. Kapı: bir kavşak karesinde en az 6 farklı gövde; çizim çağrısı bugünkünden az.

## 9. Almayacaklarımız

- **openx-assets** (MPL-2.0 + CC BY 4.0): iyi ayrılmış ağaç yapısı ama hepsi gerçek marka/model (Audi, BMW, Tesla...). Yalnız düğüm düzeni (`Grp_Exterior/Interior/Wheel`) fikir olarak alınır.
- Sketchfab'deki BMW, Mercedes, Toyota, Renault, Tofaş modelleri: lisans CC olsa da marka/tasarım riski; birçoğu yüz binlerce ila milyonlarca üçgen.
- "Free Standard" lisanslı modeller; dosyanın motorla yeniden dağıtımı için uygun saymıyorum.
- rgsdev paketi: sayfa etiketi CC BY, metni CC0 diyor; ayrıca oyuncak görünümlü. Kenney aynı nedenle yok.
- Gazebo Fuel araçları: CC0 ama gerçek araç silueti ve eski doku.
- GPL kod (VDrift, SuperTuxKart, movsim, traffic-simulation-de).
- Jolt/Rapier aracına geçiş: bugünkü modelden daha iyi his vermiyor; Jolt'un değeri ragdoll ve yığınlar için ayrı konu.
- Tam Pacejka, lastik ısısı/aşınması, ekran uzayı kırılmalı cam, her araca gerçek iç mekân.

**Açık kalanlar:** telefonda maliyet ölçülmedi; GLSL taslağı derlenmedi; model dosyaları açılmadı (iç mekân, parça ayrımı, doku boyu bilinmiyor); sürüş ayarları sayıyla denendi, elle oynanmadı.
