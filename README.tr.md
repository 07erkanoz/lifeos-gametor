# LifeOS GameTor

[English](README.md)

**Fotoğrafa yakın dünyaları Blender'da pişirip telefonda, tarayıcıda ve masaüstünde oynatan küçük bir 3B oyun motoru. Bir yapay zekâ ajanı onunla oyun yapabilsin diye kuruldu.**

![Lokma, GameTor ile yapılmış köpek balığı oyunu](docs/img/lokma.jpg)

GameTor; Unity, Unreal ya da Godot üstüne kurulu değildir. Çizim, fizik, kumanda, ses ve varlık üretimi kendi kodudur: modelleri ve haritaları Blender Python üretir, dokuları ve ışığı Cycles pişirir, oyunu WebGL2 ile gerçek zamanlı çizer.

## Bu motorla yapılan oyunlar

| Oyun | Ne |
|---|---|
| **Yosun Postası** (deponun kökü) | Maket dünyada kamyonla teslimat: 2 harita, 14 görev, 5 hava durumu |
| **Nitro** (`ornekler/nitro`) | Şehirde sokak yarışı: drift, nitro, rampalar, üç rakip, sivil trafik, ezilip çizilen araçlar |
| **Lokma** (`ornekler/lokma`) | Hiç doymayan köpek balığı: mercanlar, batık gemi, balık sürüleri, yüzen insanlar, kumsal |
| **Çınar** (`ornekler/cinar`) | Ormanda hikâyeli macera: soru sandıkları, yedi tür düşman |
| **Zemberek** (`ornekler/zemberek`) | 3B platform |
| **Fener Yolu** (`ornekler/fener-yolu`) | 2.5B platform |
| **Böcek Avı**, **Karakol** (`ornekler/bocek-avi`, `ornekler/karakol`) | Birinci şahıs nişancı |
| **Gülle** (`ornekler/gulle`) | Açık çölde fizikle yıkım |

| Nitro | Lokma |
|---|---|
| ![Nitro yarışı](docs/img/nitro.jpg) | ![Lokma, su yüzü](docs/img/lokma-yuzey.jpg) |
| ![Nitro, rampadan uçuş](docs/img/nitro-ucus.jpg) | ![Lokma, resif](docs/img/lokma-resif.jpg) |

Öteki ekran görüntüleri [İngilizce sayfada](README.md#games-made-with-it).

## Motorda neler var

- **Çizim:** pişmiş ışık haritaları, hareketli güneş, temas gölgesi, su yansıması, bitki örtüsü, alan derinliği. Doku biçimi telefonda ASTC, masaüstünde BC7, yedekte WebP.
- **Fizik:** kutu, küre, kapsül ve dışbükey gövdeler; menteşe, yay, ip; patlama, yüzdürme, ışın sorgusu. Saniyede 120 sabit adım, tekrarlanabilir sonuç.
- **Canlı deniz:** su altı ve su üstü aynı karede. Derinlikle solan ışık, dipteki ışık oyunları, güneş huzmesi, köpük, sallanan yosun, kabarcık; yüzme ve sıçrama fiziği, balık sürüleri, yüzen insanlar ve 72 deniz modelinin üretim kodu.
- **Yarış takımı:** drift ve nitrolu araç, sürüş yardımı, rampadan uçuş ve havada tam dönüş; rakipler, tur, sıralama, geri sayım, çarpınca savrulan trafik, kıl payı ödülü, seyirciler (`YarisAraci`, `Yaris`, `seyirci`).
- **Araç hasarı:** çarpılan yer göçer, boya çizilir, cam çatlar, lamba söner; her araçta çalışır, modele ek iş gerekmez (`AracHasari`).
- **Islak yol ve boya:** gerçek zamanlı yol aynası, araç boyasında çevre yansıması, yağmur, lastik izi, hız bulanıklığı, renk işleme.
- **Tek tarifle hazır oyun:** bölümü, canlıları ve görevleri yazarsın, gerisini motor yürütür: `platformOyunu`, `maceraOyunu`, `oburOyunu`.
- **Kapalı mekân:** yazıyla çizilen bölüm, pişirme beklemeden geometriye, çarpışmaya ve ışığa dönüşür.
- **Karakter ve araç:** ortak iskelet, yürüyüş ve koşu, kaymayan ayaklar, serbest düşen gövde; süspansiyonlu dört tekerli araç.
- **Oyun kabuğu:** menü, ayarlar, kayıt, ses, dokunmatik, klavye, fare ve oyun kolu. Dokunmatikte sabit topuz ve düğmeler ya da bir yarı yön, öteki yarı tek düğme.
- **Hazır model alma:** glb, obj, fbx, stl, ply ve blend dosyaları (`gametor al`).

## Deniz oyunu yapmak

`oburOyunu` bütün oyunu tek tariften yürütür: deniz tabanı, bitkiler, canlılar, görevler. Harita pişirmek gerekmez, yalnız deniz modelleri pişer. Tam örnek: [`ornekler/lokma/src/main.js`](ornekler/lokma/src/main.js).

```js
import { oburOyunu } from 'gametor';
oburOyunu({
  ad: 'Resif', giris: 'Yüz, ye, büyü.',
  deniz: { x0: -120, x1: 120, tohum: 4, taban: [[-140, 5], [-110, 0], [-80, -8], [0, -18], [120, -14]],
    serpme: [{ id: 'mercan_dal', adet: 200, x: [-90, 60], z: [-34, -1.2], boy: [.7, 1.6] }], esya: [] },
  kural: { baslangic: [-70, -4], canlilar: [{ tur: 'hamsi', adet: 300, grup: 60, x: [-90, 100], y: [-10, -2] }] },
});
```

## Yarış oyunu yapmak

![Nitro, yağmurlu gece](docs/img/nitro-gece.jpg)

Kapalı bir çizgi çizersin; motor onu bariyerli, viraj oklu, rampalı, rakipli ve trafikli bir şehir pistine çevirir. Çizim ve kumanda dışında parçalar:

```js
const Y = pist();                                    // [[x, z], ...] kapalı orta çizgi
const yaris = new Yaris(world, Y, { tur: 3, rakip: [{ ad: 'Kaya', guc: .03, boya: [.6, .05, .03] }], trafik: 8 });
const arac = new YarisAraci(world), hasar = new AracHasari({ ...YARIS });
yaris.basla(arac);                                      // ızgara ve geri sayım
yaris.adim(dt, { x, gaz: 1, fren, drift, nitro });     // 120 Hz: oyuncu, rakipler, trafik, turlar
yaris.sira();                                          // kaçıncı olduğun
for (const e of arac.olay.splice(0)) if (e.tur === 'carp') hasar.vur(arac, e);   // çarptığı yer göçer
```

Tam örnek: [`ornekler/nitro`](ornekler/nitro). `src/pist.js` pist, `src/main.js` oyundur. Adrese `?gece` eklersen yağmurlu gece açılır. Ayrıntılı rehber: [`motor/AGENTS.md`](motor/AGENTS.md).

## Kurulum

Linux, Node.js 20+, Python 3 (`numpy`, `Pillow`), `curl`, `git` ve `cmake` gerekir.

```bash
git clone https://github.com/07erkanoz/lifeos-gametor.git
cd lifeos-gametor
npm install
bash motor/bin/araclar.sh blender astc etcpak   # Blender 4.5 LTS ve doku sıkıştırıcılar
```

Pişmiş varlıklar depoda yoktur. Bir örneği pişirip oynamak için:

```bash
cd ornekler/gulle
npx gametor uret
npx gametor sun
```

Yeni oyun:

```bash
npx gametor yeni oyunum "Oyunum"
cd oyunum && npm install
npx gametor uret && npx gametor sun
npx gametor apk          # Android paketi (JDK 21 ve Android SDK ister)
```

## Yapay zekâ ile kullanma

Depoda bir MCP sunucusu vardır (`.mcp.json`). Claude Code ve öteki MCP istemcileri proje açabilir, pişirebilir, fiziği deneyebilir, oyunu oynatıp karelere bakabilir. Başlangıç noktası [motor/AGENTS.md](motor/AGENTS.md), türler [motor/index.d.ts](motor/index.d.ts).

## Yosun Postası

Kumanda: sol topuz direksiyon, sağda Gaz ve Fren (dururken basılı tutunca geri). Klavye: ok ya da WASD, R yola döndürür, P mola.

```bash
npm run derle && npm run sun   # tarayıcıda oyna
npm test                       # testler (yaklaşık 1 dk)
npm run apk                    # imzalı APK
```

Ayrıntılar: [Mimari](docs/mimari.md) · [Varlık üretimi](docs/varlik-uretimi.md) · [Test ve performans](docs/test-ve-performans.md) · [Motor altyapısı](motor/ALTYAPI.md)

## Durum

Sürüm 0.2, erken aşama. Üst sınıf bir telefonda (Adreno 840) saniyede 60 kare ölçüldü; orta ve alt sınıf telefonlar ölçülmedi. Dikişsiz büyük açık dünya ve çevrim içi çok oyunculu henüz yok.

## Kaynaklar ve lisans

Aşağıda lisansı ayrıca yazılanlar dışında alınan her şey CC0 1.0: modeller ve dokular [Poly Haven](https://polyhaven.com), sokak feneri Khronos glTF örnekleri, hareket klipleri [Quaternius](https://quaternius.com), insan gövdeleri [MakeHuman](http://www.makehumancommunity.org). Büyük taramalar depoda yoktur; indirme komutları ilgili oyunun `blender/assets.py` ya da `modeller.json` dosyasındadır.

Lisansı farklı olanlar:

- `ornekler/nitro` yarış arabası: "Car Concept" © 2024 Darmstadt Graphics Group GmbH, Eric Chadwick, değiştirildi, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- `motor/hareket/insan.*` klipleri: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), MIT, © 2020 Microsoft ([bildirim](motor/hareket/ROCKETBOX-LICENSE.txt)). Kullanan oyun bu bildirimi taşımalı.
- `ornekler/side/harita/side.json`: © OpenStreetMap katkıcıları ve Microsoft bina izleri, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Ağaç yerleri: Meta ve WRI, CC BY 4.0.
- Araç paketi (depoda yok, indirilir): DanielZhabotinsky, own.guest, comrade1280, CC BY 4.0, değiştirildi. Kullandığın aracın yazarını künyeye yaz.
- Silah takımı (depoda yok, indirilir): MIT, © 2026 Valle Morta contributors.

Bunların dışında motor ve örnekler [MIT](LICENSE) lisanslıdır; ücretsiz ya da ticari oyunlarda kullanabilirsin.
