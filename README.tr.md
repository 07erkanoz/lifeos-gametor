# LifeOS GameTor

[English](README.md)

**Fotoğrafa yakın dünyaları Blender'da pişirip telefonda, tarayıcıda ve masaüstünde oynatan küçük bir 3B oyun motoru. Bir yapay zekâ ajanı onunla oyun yapabilsin diye kuruldu.**

![Lokma, GameTor ile yapılmış köpek balığı oyunu](docs/img/lokma.jpg)

GameTor; Unity, Unreal ya da Godot üstüne kurulu değildir. Çizim, fizik, kumanda, ses ve varlık üretimi kendi kodudur: modelleri ve haritaları Blender Python üretir, dokuları ve ışığı Cycles pişirir, oyunu WebGL2 ile gerçek zamanlı çizer.

## Bu motorla yapılan oyunlar

| Oyun | Ne |
|---|---|
| **Yosun Postası** (deponun kökü) | Maket dünyada kamyonla teslimat: 2 harita, 14 görev, 5 hava durumu |
| **Lokma** (`ornekler/lokma`) | Hiç doymayan köpek balığı: mercanlar, batık gemi, balık sürüleri, yüzen insanlar, kumsal |
| **Çınar** (`ornekler/cinar`) | Ormanda hikâyeli macera: soru sandıkları, yedi tür düşman |
| **Zemberek** (`ornekler/zemberek`) | 3B platform |
| **Fener Yolu** (`ornekler/fener-yolu`) | 2.5B platform |
| **Böcek Avı**, **Karakol** (`ornekler/bocek-avi`, `ornekler/karakol`) | Birinci şahıs nişancı |
| **Gülle** (`ornekler/gulle`) | Açık çölde fizikle yıkım |

Ekran görüntüleri [İngilizce sayfada](README.md#games-made-with-it).

## Motorda neler var

- **Çizim:** pişmiş ışık haritaları, hareketli güneş, temas gölgesi, su yansıması, bitki örtüsü, alan derinliği. Doku biçimi telefonda ASTC, masaüstünde BC7, yedekte WebP.
- **Fizik:** kutu, küre, kapsül ve dışbükey gövdeler; menteşe, yay, ip; patlama, yüzdürme, ışın sorgusu. Saniyede 120 sabit adım, tekrarlanabilir sonuç.
- **Canlı deniz:** su altı ve su üstü aynı karede. Derinlikle solan ışık, dipteki ışık oyunları, güneş huzmesi, köpük, sallanan yosun, kabarcık; yüzme ve sıçrama fiziği, balık sürüleri, yüzen insanlar ve 72 deniz modelinin üretim kodu.
- **Tek tarifle hazır oyun:** bölümü, canlıları ve görevleri yazarsın, gerisini motor yürütür: `platformOyunu`, `maceraOyunu`, `oburOyunu`.
- **Kapalı mekân:** yazıyla çizilen bölüm, pişirme beklemeden geometriye, çarpışmaya ve ışığa dönüşür.
- **Karakter ve araç:** ortak iskelet, yürüyüş ve koşu, kaymayan ayaklar, serbest düşen gövde; süspansiyonlu dört tekerli araç.
- **Oyun kabuğu:** menü, ayarlar, kayıt, ses, dokunmatik, klavye, fare ve oyun kolu. Dokunmatikte sabit topuz ve düğmeler ya da bir yarı yön, öteki yarı tek düğme.
- **Hazır model alma:** glb, obj, fbx, stl, ply ve blend dosyaları (`gametor al`).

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

Dışarıdan alınan her şey CC0 1.0: modeller ve dokular [Poly Haven](https://polyhaven.com), sokak feneri Khronos glTF örnekleri, hareket klipleri [Quaternius](https://quaternius.com), insan gövdeleri [MakeHuman](http://www.makehumancommunity.org). Büyük taramalar depoda yoktur; indirme komutları ilgili oyunun `blender/assets.py` ya da `modeller.json` dosyasındadır.

Motor ve örnekler [MIT](LICENSE) lisanslıdır; ücretsiz ya da ticari oyunlarda kullanabilirsin.
