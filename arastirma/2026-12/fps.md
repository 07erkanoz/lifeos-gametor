# FPS: neden kötü, ne yapmalı (26.12.2026)

İşaretler: **[ölçüldü]** kendi ölçümüm, **[okundu]** kod/sayfa okundu, **[hesap]** formülden, **[öneri]** benim başlangıç değerim, **[tahmin]** doğrulanmadı.
Oyun çalıştırılmadı. Kareler: `docs/img/karakol.jpg`, `/tmp/kr/*.png` (25.12). Telefonda hiçbir şey ölçülmedi.
## 1. Karar (10 satır)
1. Asıl arıza el dokusu değil, **tutuş çözücüsü**. Tüfekte sağ başparmak köşelerinin %64'ü dipçiğin içinde, tetik parmağı tetikten 42 mm uzakta; tabancada sol el silaha neredeyse hiç değmiyor [ölçüldü].
2. İkinci arıza: **silah tek parça ağ**. Kaynakta sürgü, tetik, kızak ve şarjör ayrı düğümken `tarama()` hepsini birleştiriyor. El oynuyor, silah oynamıyor.
3. Üçüncü arıza: **hareket yaysız**. Geri tepme tek karede sıçrayıp üstel sönüyor, bakış geri dönmüyor, klavyede W basılıyken silah hep koşu pozunda yana dönük.
4. Dördüncüsü: vuruşun ve merminin **izi yok** (delik, kovan yok); nişangâh sabit, oysa sapma büyük.
5. Hazır çözüm bulundu: **Valle Morta** (kod ve üretilen varlıklar MIT): 36 kemikli eldivenli iki kol, 3 silah, dolum/ateş/kurma klipleri ve bunları üreten Blender betikleri.
6. Karar: Valle'nin **kavrama + klip betiklerini** `motor/blender` hattına uyarla, sonucu `Kollar` içinde oynat. Çalışma anındaki `kavra.js` yalnız düşman ve sıradan eşya için kalsın.
7. Silah hissi için **Cordon** (MIT, TypeScript): yay sabitleri, sapma, dolum izleri, nişan yardımı. Neredeyse doğrudan JS'e geçer.
8. Düşmana GOAP gerekmez. Var olan `Zeka` yeterli iskelet; puanlı siper, kanat rolü, saklanma ve klipler eklenmeli.
9. Telefonda nişan yardımı hiç yok. Yavaşlatma + yumuşak çekme ilk sürümde açık gelmeli.
10. Sıra: (1) tutuş + parçalı silah, (2) his + iz + ses, (3) düşman + bölüm + telefon. Aşama 1 bitmeden yeni silah eklenmesin.
## 2. Bugün neden kötü (etkisine göre)
`K` = `ornekler/karakol/src/main.js`. `kisi.js` satırları bugünkü çalışma kopyasınındır; dosya bu sırada başka iş için de değişiyordu, işlev adıyla arayın.
### 2.1 Tutuş [ölçüldü]
Yöntem: motorun kendi `kavra()` + `Kisi.elle()` çözümü Node'da çalıştırıldı, derlenmiş kol ağı (`kollar.npz`) silahın en ayrıntılı ağıyla karşılaştırıldı (`/tmp/gh/olcum_fps/olc.mjs`).
Eksi = silahın içinde. İçeride testi ışın sayımıdır, açık ağda tek köşede yanılabilir; yüzdelere güvenin, tekil en derin değere daha az.

| | Tüfek | Tabanca |
|---|---|---|
| Tetik parmağı ucu ile `tetik` noktası | **42,5 mm uzak** | **37,6 mm uzak** |
| Sağ başparmak | köşelerin **%64'ü içeride**, en derin -17 mm | %18 içeride, -8 mm |
| Sağ yüzük / serçe | 7 mm / 31 mm havada | -4 mm / 2,6 mm havada |
| Sol el | işaret -16 mm, başparmak -18 mm gömülü | işaret 8, orta 4,5, yüzük 14, serçe **40 mm**, avuç 28 mm havada |
| Bilek kırılması sağ / sol | 56° / 17° | 49° / 18° |

Nedenleri kodda:
- **Eldiven kalınlığı yanlış:** `kavra.js:4` parmak yarıçapını 9,2 / 8,4 / 7,6 mm sayıyor. Gerçek eldivende işaret parmağı ortancası 13,8 / 13,4 / 10,0 mm, başparmak 12-15 mm. Parmak, eti silaha girdikten sonra "değdi" sayılıyor.
- **Başparmak karşıya dönemiyor:** `kavra.js:26` yalnız en yakın noktaya büküyor; kök için ön dönme (pronasyon) ve silahın öbür yanına nişan yok.
- **Avuç araması ilk temasta duruyor** (`kavra.js:20`, -45 mm'den başlar). Tabancada sol el -33 mm'de duruyor; olası neden sağ elin parmak kapsüllerine erken takılması [tahmin].
- **Bilek sabit ofset:** `bilek()` (`kavra.js:17`) her ele 75 mm / 28 mm varsayıyor. El yanlış yere gelince tetik ızgarası (`kavra.js:23`) hedefe ulaşamıyor ve hatayı bildirmiyor.
- **Kabul sınırı yok:** çözücü kötü sonucu da sessizce döndürüyor. `arastirma/araclar-mimari.md`'deki -3/+4 mm hedefi doğru, ama uygulanmamış.
### 2.2 El modeli
Kol MakeHuman giysisi + kısa eldivenden geliyor (`hazir_karakter.py`, `kollar`; 14.437 üçgen, 2048 doku). Üçgen sayısı yeterli. Kötü görünmesinin nedenleri: şişkin ve boğumsuz parmak, kopuk başparmak, tek renk çamursu doku, sağ elin karelerde neredeyse kara kalması.
`eldiven.py` boğum koruması ve dikiş üretiyor, ama oyun karesinde bunlar okunmuyor. Işık nedeni doğrulanmadı; ilk bakılacak yer `renderer.js` içindeki `k.kol` yolu.
### 2.3 Silahın parçaları oynamıyor [okundu]
- `lib.py:310 tarama()` bütün parçaları `join` ediyor; `hazir_silah.py:4-5` şarjörü ve mermiyi baştan atıyor.
- Kaynak GLB'lerde hazır duran düğümler: tüfekte `bolt_a`, `bolt_b`, `trigger`, `scope`, `bullet_54mm`; tabancada `slide_a`, `magazine_loaded`, `magazine_empty`, `hammer_a`, `trigger_a`. **Yeni model gerekmeden** düzelir.
- Çizimde tek `{id: silah}` var (`Kollar.ciz` sonu). Sürgü çekerken (`surgu`) el 85 mm geri gidiyor, sürgü yerinde kalıyor. Dolumda sol el boş yere inip dönüyor; parmak pozu da değişmiyor.
- Dolum yalnız bir sinüs eğrisi (`d`). Vuruş anı, ağırlık ve kesilebilirlik yok; boş/dolu dolum aynı.
### 2.4 Hareket hissi [okundu]
| Konu | Bugün | Sonuç |
|---|---|---|
| Koşu | K:46 `ileri = i.y < -.88`; klavyede W = -1, Shift yok | Yürürken bile silah 43° yana döner (`s * .75` rad). `docs/img/karakol.jpg` tam bu poz |
| Geri tepme (silah) | `geri += guc`, sonra `exp(-17t)` | Çıkış tek karede, taşma ve oturma yok |
| Geri tepme (bakış) | K:28 `cam.pitch += ...` kalıcı; yalnız `cam.kick` döner | Her atışta nişan yukarıda kalır, oyuncu elle indirir |
| Vurulma | K:19 `cam.pitch += .012` kalıcı | Her isabet nişanı kaydırır |
| Tabanca | K:47 basılı tutunca K:24 sürekli ateş eder | Yarı otomatik değil, 0,19 s'de bir atar |
| Sallanma | Tek sinüs, tek düşük geçiren | Durunca ağırlık, inişte çökme yok |
| Dürbün | `.8` eşiğinde kollar kaybolur, FOV `.24`'e sıçrar (K:53-54) | Kesik geçiş |
| Silah merceği | Dünya ile aynı FOV | Kadraj silaha göre ayarlanamıyor |
### 2.5 İsabet ve atış geri bildirimi [okundu]
- Tüfek kalçadan sapması 0,03 rad + hız x 0,0042 (K:4, K:25). 3,9 m/s'de 20 m'de en çok yaklaşık **±0,9 m** [hesap]. Nişangâh ise sabit 30 px (K:37): oyuncu "nişan aldım, vurmadı" der.
- Mermi deliği, kovan, malzemeye göre toz yok; duvarda hep aynı toz (K:22). `izler.js` yalnız lastik izi çiziyor.
- İsabet işareti 110 ms ve öldürmede aynı biçim (K:27). Alev 3 yuvarlak parçacık (K:20).
### 2.6 Ses [okundu]
`audio.js:13` tek formül: 3 gürültü + 1 sinüs. Tabanca ve tüfek yalnız `kalin` ile ayrılıyor; çeşitleme, yankı, uzak ses, duvar arkası yok. Sürgü ve şarjör kare dalga "bip" (K:25, K:30). İsabet de kare dalga (K:27).
### 2.7 Düşman [okundu]
- Var olan iyi taraf: görme, duyma, haberleşme, jeton, siper, ragdoll, bölge hasarı (`zeka.js`, `ragdoll.js`).
- Siper puanı yalnız yakınlık + 13 m (`yol.js siper()`); kanat, dağılma, atış hattı yok. Siperden kenardan bakma yok, 3,4 s'lik sabit çömel-kalk döngüsü var (`zeka.js catisma`).
- `vurulGovde`, `vurulBas`, `ates`, `doldur`, `firlat` klipleri **pakette var ama FPS kodunda çağrılmıyor**. Vurulan düşman yalnız hafif eğiliyor (`sarsil`).
- `soz` geri çağrısı motorda var, Karakol bağlamıyor: düşman hiç konuşmuyor. Oyuncu "kuşatılıyorum" bilgisini alamaz.
### 2.8 Bölüm ve ışık
- 56 x 48 m tek avlu, ortası açık, gelişen görev yok (`maps.py`). Tek hedef "hepsini öldür", iki takviye.
- Dam korkuluğu var ama merdiven `[:0]` ile listeden atılmış (`maps.py`, `B =` satırı): **dama çıkılamıyor**.
- Düz öğlen ışığı; kapı, pencere ve düşman aynı parlaklıkta. İç mekânlar kahverengi ve kontrastsız.
### 2.9 Dokunmatik
- Nişan yardımı yok. Bakış 1,35 x 0,0034 = 0,0046 rad/px, ivmesiz (`controls.js:15`, K:3).
- 6 düğme sağ altta kümeli ve silahın üstüne biniyor (`/tmp/kr/bzor*.png`). Çömel/Doldur, ateş parmağından uzak. Düğme 58-66 px; görüntüyü kapatan yazılı daireler.
- Doğru olanlar: ateş düğmesi bakış da veriyor, dokunmatikte nişan aç/kapa.
## 3. İncelenen depolar
### 3.1 Valle Morta — Leonxlnx/valle-morta (en değerli)
Lisans: MIT; README "Code and generated assets: MIT" [okundu]. Ses ayrı (CC0 / CC BY, `CREDITS.md`). Son etkinlik 15.11.2026.
- **Varlık** [GLB başlığı çözüldü]: `public/assets/m/models/{rifle,sniper,pistol}.glb`, 3,3 / 3,3 / 2,0 MB. Kollar 17.320 üçgen, 36 kemik. Tüfek 57,6 bin, keskin nişancı 53,8 bin, tabanca 15,6 bin üçgen (kolsuz).
- **Klipler:** `Idle 4 s, Fire .3, Reload 1,7-3,2, ReloadEmpty 2,1-3,7, Draw, Holster, Sprint`; keskin nişancıda `BoltCycle 1,1`. Olay zamanları ayrı `.anim.json`.
- **`tools/weapon/rig.py`:** `seat()` avucu 16 küreyle yaklaşma yönünde 1 mm adımla oturtur. `close()` her eklemi 2° adımla değene dek kapatır; başparmağı önce **karşıya yöneltir**, sonra büker. `reach()` parmak ucunu tetiğe götürür. `proxy()` ateş elini engel yapar, sol el onun üstüne kapanır. `rigdef.py` parmak yarıçaplarını eldivenden alır.
- **`anim.py`:** `Anchor` eli parçaya bağlar: şarjör oynayınca el onunla gider. Her klip için en derin temas ve bilek açısı yazılır.
- **Oyun tarafı** (`src/game/weapon.js:34-84`): silah başına tek kayıt; ayrı silah kamerası; patlama deseni `recoilStep`.
- **Sınırı:** kendi belgesi 5-8 mm kalıcı temas, dolumda 107° bilek ve "yakından yordamsal belli oluyor" diyor. Render'lara baktım: tutuş bizimkinden çok iyi, eldiven orta kalite. Tüfek AKM benzeri ve Kiril yazılı; **onu almayalım**, tabanca + keskin nişancı + kollar yeter.
### 3.2 Cordon — chaxus/cordon
MIT, 09.12.2026. Kendi WebGPU çizicisi; mantık saf TS ve sınamalı.
- `systems/handfeel.ts`: bütün his sayıları tek tabloda, oyun açıkken değiştirilebilir. **Bu düzeni kopyala.**
- `weapon/create.ts:215-226`: 11 yay. (k, c): geri itme 520/30, kalkma 380/26, yan 300/22, yuvarlanma 300/20, bakış salınımı 110/15, hareket ataleti 55/10. Sönüm oranı 0,58-0,72 [hesap], yani hafif taşma var.
- `applyHandling(kg)`: sertlik x (3,4/kg)^0,6, sönüm x karekökü. Tek "kütle" sayısı her silahı farklı hissettirir.
- Kamera: tepmenin %40'ı anında, 0,08 s bekleme, sonra 7,2 hızla geri dönüş.
- `reload-anim.ts`: Hermite anahtar izleri; `mag: gun|hand|drop` sahipliği; her vuruşta kamera dürtüsü. Dolum kesilince kaldığı aşama saklanır.
- `aim-assist.ts`: 100 satır, bölüm 6'da değerleri. `particles/decals.ts`: 4x4 atlas, malzemeye göre delik (beton 16 cm, metal 10, ahşap 10, cam 28), en eski silinir.
- `fx-synth/weapon-shots.ts`: silah başına çıt + gövde + alt ses + mekanik şakırtı, 3-4 çeşit, `tanh` sınırlayıcı. Bizim gibi dosyasız ses.
- `enemies/lurcher-tactics.ts`: atış yeri puanı = yol x 0,9 + görüş yoksa 22 + arkadaşla açı < 35° ise 14 + bakışın 25° içinde ise 6 - yarım siper 5. `BREAK`: 1,5 s'de canın %30'u giderse 1,2-2,2 s saklan, 7 s bekleme.
- Yorumların bir kısmı bozuk makine çevirisi; koda bak, yoruma güvenme.
### 3.3 Godot ve Unity
| Depo | Lisans / son | Değerli olan |
|---|---|---|
| Jeh3no/Godot-simple-FPS-weapon-system | MIT, 02.11.2026 | `camera_recoil_holder_script.gd`: hedef + izleyen iki aşamalı tepme (20 satır). `weapon_resources_script.gd`: silah alanlarının tam listesi |
| chafmere/Godot4-FPS-Template | MIT, 01.02.2026 | Sıçrama deseni ve mermi türü silahtan ayrı kaynak; pompalıda parça parça, kesilebilir dolum |
| fuchsteufelswild/Unity-FPS-Foundation | MIT, 31.08.2025 | `PhysicsSpring.cs`: adımı en çok 1/61 s'ye bölen yay (kare düşünce patlamaz). Sarsıntı profili ayrı veri |
| camgrodgers/senior-fps | MIT, 2021 | GOAP `world_state` sözlüğü; siper = "oyuncuyu görmeyen düğüm". Düğümler elle konuyor: bizim `YolAgi` daha iyi |
| crashkonijn/GOAP | Apache-2.0, 21.10.2026 | Yalnız yapısına baktım. Unity iş sistemine bağlı; 7-11 düşman için ağır |
| mohsenheydari/three-fps, StarKnightt/operation-ironhold | MIT, 2022 / 2026 | İndirildi, derin okunmadı; öndeki ikisini aşan bir şey görmedim |
### 3.4 Olgun oyunlar (GPL: yalnız fikir, kod alınmaz)
- **Xonotic** (`qcsrc/client/view.qc`, 23.12.2026): silah hızı değil **ivmeyi** izler (yüksek geçiren + alçak geçiren, 0,05 / 0,03 s). Sabit hızda silah merkeze döner, yön değişince savrulur. İsabet sesinin perdesi hasara bağlı; 0,05 s'den sık çalmaz.
- **OpenArena** (`cg_weapons.c`, `cg_playerstate.c`): silah ayrı derinlik ve asgari ışıkla çizilir (`RF_DEPTHHACK`, `RF_MINLIGHT`): el asla kara kalmaz, duvara girmez. Kovan rastgele hız ve ömürlü. Vurulma sarsıntısı yöne bağlı ve geri döner.
- Red Eclipse okunmadı.
- **İsabet durması:** taradığım üç web projesinde bulamadım. Önerim yalnız silah ve vurulan düşman için 30-50 ms; dünya ve bakış asla durmasın.
## 4. Varlıklar
Sketchfab satırları API'den lisans + açıklama okunarak yazıldı; indirme hesap istediği için ağ açılmadı.

| Kaynak | Lisans | Durum |
|---|---|---|
| Valle Morta kolları + tabanca + keskin nişancı | MIT | **Birinci seçim.** Klipli, kaynak betikli |
| [First Person hands rigged](https://sketchfab.com/3d-models/none-547a45535f0c4fe787948f7a7a6a88db) (David Fischer) | CC BY | Çıplak el, 8.152 üçgen, iskeletli, klipsiz. Yedek |
| [First Person arms](https://sketchfab.com/3d-models/none-e3c42c05b22944e5839deb8e003f0987) (DJMaesen) | CC BY | Parmaksız eldiven, 7.240 üçgen, 2K. En iyi görünen el; klipsiz |
| [FPS Female Arms](https://sketchfab.com/3d-models/none-007f5dd998ad4376943ed6fb3dfa2e15) (BAMEN) | CC BY | 38.800 üçgen, 4K, örnek pozlu; telefona azaltmak gerekir |
| [Rifle animation pack](https://sketchfab.com/3d-models/none-5f2d0ed780a94724b36ab505f7564057) (Cransh), 8 klip | CC BY | El ve silah **başkalarının** modeli: üç kişiye künye. Silah gerçek model adı taşıyor; yalnız el + klip düşünülebilir |
| [P50 Heavy Pistol](https://sketchfab.com/3d-models/none-6a11ae938e4042b798869fba60a14189) (CuiGames), 11 klip | CC BY | Kurgusal silah: marka riski düşük. Kolu ayrı pakette, lisansı okunmadı |
| [fps arms (rigged only)](https://opengameart.org/content/fps-arms-rigged-only) | CC0 | Klipsiz; kalitesine bakılmadı |
| Poly Haven `bolt_action_rifle_7_62`, `service_pistol` | CC0 | Zaten projede; parçaları ayır, kullan |
| [Free Firearm Sound Library](https://opengameart.org/content/the-free-firearm-sound-library) | CC0 | Gerçek atış kayıtları. Tür adlarını kullan, marka adını yazma |

- CC BY projenin izinli lisans listesinde yok (`arastirma/yasayan-dunya-ses.md`): **kullanıcı kararı gerekir**. İlk plan CC BY olmadan yürür.
- **Reddet:** `Hand With Gloves` (JUST). Etiketi CC BY, ama kapak görseli bilinen bir ticari oyunu andırıyor; kaynağı belirsiz [tahmin]. CC BY-SA silahlar da dışarıda.
- **Marka riski lisanstan ayrıdır.** CC0/MIT telif verir, silah üreticisinin adını ve logosunu vermez. Kural: gerçek ad, logo, seri yazısı yok; kurgusal ad; özgün siluet tercih. Bu hukuk görüşü değildir.
- Kenney/Quaternius FPS paketleri CC0, ama düşük çokgenli; gerçekçi hedefe uymaz.
## 5. Tutuşu otomatik oturtma
Pişirme anında, Blender'da çözülür; oyun yalnız sonucu okur. Çalışma anı maliyeti düşer, sonuç sınanabilir.
1. **Kalınlığı ölç:** her parmak kemiği için ağırlığı > 0,8 köşelerin kemik doğrusuna uzaklığı; ortancayı yarıçap yap. Sabit `R` kalkar.
2. **Hedefi parçaya bağla:** `sag.parca = 'govde'`, dolumda `sol.parca = 'sarjor'`. Hedef: nokta, parmak yönü, el sırtı yönü, yaklaşma yönü.
3. **Avucu oturt** (`seat`): 16 küre, 1 mm adım, dışarıdan içeri.
4. **Tetiği önce çöz** (`reach`): uç tetiğe 3 mm'den uzaksa **bileği** ±25 mm / ±20° aralığında ara. Bugünkü çözücünün yapmadığı adım budur.
5. **Başparmağı karşıla**, sonra parmakları kökten uca kapat (`close`, 2°).
6. **Sol eli** sağ elin pozlu kabuğuna karşı çöz (`proxy`).
7. **Yazdır ve reddet:** en derin batma, en büyük boşluk, tetik uzaklığı, bilek açısı. Sınır dışıysa üretim durur.
Pozlar: `kabza`, `tetikCek`, `kundak`, `sarjorTut`, `sarjorVur`, `surguTut`. Oyunda pozlar arası dörtlük karışımı yeter; iki kemikli IK (`iskelet.js`) kalır.
## 6. Tek tanımla silah
Yeni dosya: `ornekler/<oyun>/silahlar/<ad>.json`. Motor `Silah` sınıfı okur; oyun kodunda silaha özel dal kalmaz. Yalnız `model`, `parca`, `tut`, `sayi` zorunlu; gerisi `sinif` varsayılanından gelir.
```json
{ "ad": "Boz 9", "sinif": "tabanca", "kutle": 0.95,
  "model": { "dosya": "service_pistol.glb", "ucgen": 9000, "kok": [-0.005, 0, 0.035] },
  "parca": {
    "kizak":  { "dugum": "slide_a", "eksen": [0, 0, 1], "yol": 0.028, "atista": [0.017, 0.067], "bosKilit": true },
    "sarjor": { "dugum": "magazine_loaded", "cikis": [0, -1, 0.15] },
    "tetik":  { "dugum": "trigger_a", "don": 14 }, "horoz": { "dugum": "hammer_a", "don": 50 } },
  "nokta": { "namlu": [0, 0.035, -0.18], "kovan": [0.012, 0.035, -0.03], "gozArka": [0, 0.045, 0.03], "gozOn": [0, 0.045, -0.165] },
  "tut": { "sag": { "parca": "govde", "p": [0, -0.045, 0.012], "parmak": [-0.1, -0.3, -0.95], "tetik": "tetik" },
           "sol": { "parca": "govde", "sagElUstune": true } },
  "poz": { "kalca": [0.105, -0.12, -0.285], "don": [0.018, 0.088, -0.03], "fov": 54, "gezFov": 46, "goz": 0.30, "gezSn": 0.14 },
  "atis": { "kip": ["tek"], "dakikada": 320, "sacma": 1, "menzil": 60 },
  "sayi": { "hasar": 34, "carpan": { "bas": 3, "kol": 0.7, "bacak": 0.75 }, "dusus": [25, 60, 0.5], "sarjor": 12, "yedek": 48 },
  "sapma": { "kalca": 0.009, "gez": 0.002, "kos": 0.008, "hava": 0.03, "atis": 0.004, "enCok": 0.016, "toparla": 7 },
  "tepme": { "dik": [0.016, 0.020], "alisma": 3, "yan": 0.003, "gez": 0.75, "anlik": 0.4, "bekle": 0.08, "don": 7.2, "yay": 1 },
  "dolum": { "dolu": 1.7, "bos": 2.1, "klip": "tabancaDolum",
             "olay": [[0.30, "sarjorCik"], [1.34, "sarjorGir"], [1.34, "mermi"], [1.86, "kizakBirak"]] },
  "iz": { "alev": "kisa", "isik": 30, "kovan": [2.4, 2.3, -0.5], "delik": 1 },
  "ses": { "atis": "tabanca", "cesit": 4, "kuyruk": "acik" },
  "yardim": { "koni": 5.2, "cekme": 7 } }
```
- `gozArka`/`gozOn` nişan pozunu **hesaplatır** (iki nokta kameranın eksenine gelir); elle `gez` sayısı aranmaz.
- Atış başlangıcı kameradan, görünen iz namludan; namlu ile hedef arasında duvar varsa mermi duvara çarpar.
- `gametor_denetle`: düğüm yok, namlu ağ içinde, dolum olayı sürenin dışında, tutuş sınır dışı → hata.
- Düşman aynı tanımı kullanır: `tut` ve `parca` ortak, yalnız `poz` yerine `omuz`.
## 7. Telefon
Bütün değerler başlangıçtır; hedef cihazda oynanarak ayarlanmalı.

| Ayar | Cordon [okundu] | Valle [okundu] | Bizim başlangıç [öneri] |
|---|---|---|---|
| Etki alanı | 0,09 rad (5,2°), nişanda x1,35, büyütmeye bölünür | gövde 0,5 m + uzaklık x 0,012 | 5,2°; nişanda x1,35; büyütmeye böl |
| Yavaşlatma | en çok %50, merkezde | en çok %42 | %45 |
| Çekme | 0,12 rad/s (7°/s), yalnız oyuncu dönüyor/yürüyorken | yok | 7°/s; kolay 10, zor 4 |
| Kesilme | 2,5 rad/s üstü bakışta | yok | 2,5 rad/s |
| Menzil | 45 m | 90 m | 45 m; dürbünde 90 m |
| Görünürlük | tek aday için tek ışın | yok | tek ışın; duvar arkasına **asla** |
| Bakış | - | 0,0052 rad/px, hızlı kaydırmada en çok +%55 | aynısı |

- Hedef noktası göğüs; oyuncu nişanı başa getirdiyse baş. Mermiyi bükme; istenirse yalnız kolayda, 1° içinde.
- **Otomatik ateş** seçenek olsun, kapalı gelsin: nişangâh gövdede 0,12 s kalınca atar, sapmaya uyar. Tek parmakla oynayanı kurtarır.
- **Yerleşim** (915 x 412 CSS px, güvenli alan içinde): topuz solda %45 alan, yarıçap 58, sınır aşılınca taban parmağı izler. Ateş 84 px, sağdan 70 / alttan 84. Nişan 60 px, ateşin sol üstünde. Zıpla ve çömel 52 px, ateşin çevresinde yay. Doldur 48 px, sağ üstte mermi sayısının altında (sayının kendisi de düğme). Silah değiştir: aynı yerde silah simgesi. Solda ikinci küçük ateş düğmesi (seçenek).
- Yazı yerine simge, opaklık %35; basılınca %70. Boyut 0,8-1,3 ve yerler ayarlanabilsin. Topuz sonda + 0,3 s ileri = koşu; klavyede Shift.
- Titreşim: atış 8 ms, öldürme 18 ms; kapatılabilir. Silah kadrajı düğmelerin solunda kalsın.
## 8. Kazanç / iş / maliyet / risk
İş yükü: K = tek dosya, O = 2-4 dosya, B = hat değişikliği. Telefon maliyeti [tahmin].

| # | İş | Görünen kazanç | İş | Telefon | Risk |
|---|---|---|---|---|---|
| 1 | Koşuyu Shift/topuz sonuna al, bakış tepmesi geri dönsün, tabanca tek atsın | Yüksek | K | 0 | Düşük |
| 2 | Parçalı silah (kızak, sürgü, şarjör, tetik) | Çok yüksek | O | +4-6 çizim | Düşük |
| 3 | Yeni tutuş çözücüsü + sayı kapısı | Çok yüksek | B | 0 (pişmiş) | Orta: kemik eşlemesi |
| 4 | Yay takımı + kütle + ayrı silah FOV'u | Çok yüksek | O | ~0 | Düşük |
| 5 | Klipli dolum ve kurma | Çok yüksek | B | ~0 | Orta |
| 6 | Delik, kovan, malzeme tozu, namlu ışığı | Yüksek | O | 1-3 çizim | Düşük |
| 7 | Katmanlı atış sesi, mekanik ses, yankı | Yüksek | O | bellek < 3 MB | Düşük |
| 8 | Nişan yardımı + yeni düğme düzeni | Telefonda çok yüksek | O | 1 ışın/kare | Orta: ayar ister |
| 9 | Dinamik nişangâh, vur/baş/öldür ayrımı | Yüksek | K | 0 | Düşük |
| 10 | Düşman klipleri, söz, puanlı siper, kanat | Yüksek | O | düşük | Orta |
| 11 | Bölümün yeniden kurulması + ışık | Yüksek | B | aynı | Orta |
| 12 | Yeni kol dokusu/ağı | Orta (3'ten sonra) | O | aynı | Düşük |
## 9. Üç aşamalı plan ve kabul ölçütleri
**Aşama 1: El ve silah inandırıcı olsun**
- İşler: 1, 2, 3 ve sürgülü tüfek + tabanca için 5.
- Kabul: tetik ucu ≤ 3 mm; parmak batması ≤ 3 mm (köşelerin %2'sinden azı daha derin); kavrayan her parmakta boşluk ≤ 4 mm; bilek ≤ 45° (dolumda ≤ 80°).
- Kabul: dolumda şarjör elden ≤ 5 mm ayrılır, sürgü el ile birlikte gider. 24 karelik kare yaprağı saklanır.
- Kabul: kullanıcı üç kareye (kalça, nişan, dolum ortası) bakıp onaylar. **Onaysız aşama 2'ye geçilmez.**

**Aşama 2: Ateş etmek iyi hissettirsin**
- İşler: 4, 6, 7, 9; bütün sayılar `silahlar/*.json` ve canlı ayar tablosunda.
- Kabul: girdi → alev, ses, tepme aynı simülasyon adımında. Silah tepmesi 40-70 ms'de doruğa çıkar, 350 ms içinde durur; %3-12 taşma.
- Kabul: tek atışta bakış, bırakıştan 0,6 s sonra başlangıcın 0,1° yakınında. 30, 60 ve 120 karede yay eğrisi farkı < %5.
- Kabul: 100 kalça atışının ≥ %95'i nişangâh kollarının içinde. Kör dinlemede tabanca/tüfek/isabet/öldürme 10'da 9 ayırt edilir.
- Kabul: **üçüncü silah kod yazmadan**, yalnız JSON + GLB ile eklenir (sınaması yazılır).

**Aşama 3: Çatışma ve telefon**
- İşler: 8, 10, 11, 12.
- Düşman: puanlı atış yeri (3.2'deki ağırlıklar), rol dağıtımı (1 baskı, 1 kanat, kalan siper), 1,5 s'de %30 can kaybında saklanma, `vurulGovde/ates/doldur` klipleri, 6-8 kısa söz.
- Bölüm: 3 halka (dış avlu → bina içi → komuta odası), her halkada en az 2 giriş ve 1 yükseklik; merdiven geri; 3 hedef (telsiz, belge, kaçış). Siperler 4-7 m arayla. İçeride sıcak, dışarıda serin ışık.
- Kabul: 20 otomatik oyunda düşman süresinin ≥ %60'ı siperde ya da harekette; en az %50 çatışmada 60°'den geniş ikinci açı; aynı anda ateş eden ≤ jeton.
- Kabul: hedef telefonda 60 kare, p95 ≤ 20 ms, 10 dakika; 7 düşmanla. Yardım açıkken isabet oranı kapalıya göre ≥ 1,4 kat; duvar arkasına çekme 0.
- Kabul: 5 kişiden 4'ü ilk denemede yardımsız nişan alır, doldurur, siper alır.
## 10. İlk 3 iş (dosya düzeyinde)
**İş 1 — Ucuz his düzeltmeleri.** `ornekler/karakol/src/main.js`
1. K:46: `kos` için `i.kos` (Shift) ya da dokunmatikte topuz ≥ 0,96; K:38'e düğme ekle.
2. K:28 ve K:19: `cam.pitch` yerine `cam.tepme` hedefi; `camera.js FirstPerson.update` içinde %40 anlık, 0,08 s bekleme, 7,2 ile dönüş. Oyuncu aşağı çekerse önce tepmeyi tüket.
3. K:47: `kip: 'tek'` ise yeni basış iste; 0,12 s girdi belleği tut.
4. K:37: nişangâh aralığını sapmadan piksele çevir (`tan(sapma) / tan(fov/2) x yükseklik/2`).

**İş 2 — Parçalı silah.** `motor/blender/lib.py`, `hazir_silah.py`, `motor/js/kisi.js`
1. `tarama()` için `parcalar={'kizak': 'slide_a', ...}`: her parçayı aynı atlasla ayrı varlık yaz, menteşe noktasını sakla.
2. Şarjörü `at` listesinden çıkar. `Kollar.ciz` sonunda `dyn` dizisine her parçayı kendi yerel matrisiyle ekle.
3. `surgu` ve `dold` eğrilerini parçaya bağla; el hedefini parçanın matrisinden al.

**İş 3 — Tutuş çözücüsü.** Yeni `motor/blender/tutus.py`, `motor/js/kavra.js`, yeni `motor/test/tutus.test.mjs`
1. Önce sınama: `/tmp/gh/olcum_fps/olc.mjs` ölçümünü teste taşı; bugün **kırmızı** olmalı.
2. Valle `rig.py`'deki `seat/close/reach/proxy` işlevlerini 52 kemik adımıza uyarla; MIT bildirimini `LICENSE` künyesine ekle.
3. Pozları `tutus.json` olarak yaz. `kavra()` önce bunu okusun, yoksa eski yola düşsün; eski yolda da `R` ölçülmüş yarıçaptan gelsin.
4. Sınama yeşil olunca dolum kliplerine geç.
## 11. Almayacaklarımız
- **Xonotic / OpenArena kodu:** GPL. **GOAP kütüphanesi:** az düşman için fazla; hatası zor bulunur.
- **Bütün FPS'i hazır depodan almak:** çizicimiz ve üretim hattımız ayrı; değerli olan küçük, saf parçalar.
- **Valle tüfeği:** gerçek bir modele çok yakın ve ağır. **Gerçek marka adlı Sketchfab silahları.**
- **Çalışma anında parmak fiziği:** pişmiş poz daha ucuz ve sınanabilir.
- **Her atışta tam ekran sarsıntı, dünya durdurma, mermi bükme:** telefonda mide bulandırır ya da hile hissi verir.
- **Yeni el modeliyle başlamak:** çözücü düzelmeden her el modeli aynı biçimde kötü durur.
## 12. Açık kalanlar
Ellerin karanlık kalma nedeni; Sketchfab ağlarının gerçek kalitesi; Valle kollarının bizim çizicide görünüşü; bütün telefon süreleri; CC BY kararı.
