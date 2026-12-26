# Açık dünyada insanlar (26.12.2026)

İşaretler: **[ölçüldü]** bu incelemede dosyadan ölçüldü. **[kod]** kaynak okundu. **[tahmin]** ölçülmedi. Telefonda hiçbir şey ölçülmedi.
Hareket verisi (madde e) kapsamdan çıkarıldı; `/tmp/gh/hareket.md` dosyasına bakın.

## 1. Karar

1. **Şehirdeki insanların ana kaynağı Microsoft Rocketbox olsun.** 115 giyinik avatar, kod ve varlık MIT. Aynı ışıkta bizimkilerden belirgin biçimde daha gerçek: `/tmp/gh/cik/kars.jpg` (1. ve 3. bizim, 2. ve 4. Rocketbox).
2. Rocketbox **daha az üçgenle** daha iyi görünüyor: 7.364-8.288'e karşı bizim 14.000. Fark ağda değil; fotoğraf dokuda, kıvrımlı normalde ve göz ile yüz oranlarında.
3. MakeHuman'ı silmeyin. Oyuncu, özel kıyafet ve Rocketbox'ta olmayan tipler için kalsın.
4. Depoda bu iş başlamış: `motor/blender/rocketbox.py`. Okudum, yaklaşım doğru. Üç eksiği var: başın doku payı yarıya iniyor, göz ve yüz kemikleri siliniyor, saç kenarı uzakta bozulacak (bölüm 4).
5. Yalnız model değiştirmek yetmez. Donuk yüzü **göz kırpma ve bakış** çözer; köşe biçimindeki boş 2 bayt buna yeter.
6. Ten bugün renkten tahmin ediliyor (`asset.frag`). Koyu tende etki sönüyor, kahverengi kumaşı ten sanabiliyor. Malzeme maskesi dokudan gelmeli.
7. 150 kişi için yol: kemik dokusu ve `drawElementsInstanced`. Bugün tavan 36 kişi (çizicide 64) ve kişi başına ayrı çizim var. Resim-kopya (impostor) ilk sürümde gerekmez.
8. Taranmış, giyinik, iskeletli ve **CC0** olan gerçekçi bir insan kitaplığı bulamadım.
9. Microsoft'un öteki insan veri kümeleri işe yaramaz: üçü ticari kullanıma kapalı, dördüncüsü (SynthHuman) model değil görüntü.
10. SMPL, SMPL-X ve Anny'nin `smplx` topolojisi NC'dir; kullanmayın.

## 2. Neden manken gibi? (etki sırası)

Baktıklarım: `/tmp/dz/s_0..3.png`, `sivil3` atlası, beş önizleme, `karakter.py`, `asset.frag`, `sokak.js`, `kisi.js`, `trafik.js`. Sıra benim yargımdır, A/B ile sınanmadı.

| # | Neden | Kanıt |
|---|---|---|
| 1 | **Yüz ve göz ölü.** Kırpma, bakış, ağız hareketi yok | 52 kemikte göz, kapak, çene yok (`kemik.py AGAC`); hepsi `head`'e iner. Göz `low-poly`: iki göz toplam 86 yüz. Kornea parlaması yok |
| 2 | **Kumaşta kıvrım yok** | `male_elegantsuit01` klasöründe yalnız `_diffuse.png` var, normal haritası yok [ölçüldü]. Pişen `sivil3_normal.png` geniş, yumuşak dalgalardan ibaret. Rocketbox'ın dirsek, bel ve diz kıvrımları çizilmiş |
| 3 | **Herkes aynı şeyi yapıyor** | `Yayalar.tik` yalnız kaldırımda yürütür. Durma yalnız kırmızı ışıkta. `klipler.json`'daki `konus`, `telefon`, `oturuyor`, `yaslan`, `kolKavustur` kalabalıkta çağrılmıyor |
| 4 | **Saç plastik kabuk** | `pisir_gruplar` saç normalini %30'a indirir, `pisir` köşe normalini başın dışına çevirir, `kes` dokusu 0/1'dir. Sonuç: tek parça kütle, testere dişi alın çizgisi (`s_1.png`). Saça özel parlama yok |
| 5 | **Az çeşit** | 9 sivil; dört kadından üçü aynı `female_casualsuit01`. Görüşteki 36 kişide her model ortalama 4 kez |
| 6 | **Renk çarpanı teni de boyuyor** | `Kalabalik.kisi`: `tint` her kanalda ayrı 0,86-1,06; shader bütün albedoya uygular. Yüz yeşile ya da mora kayabilir |
| 7 | **Deri ışığı** | Sarılı ışık (wrap) var ve doğru fikir. Ama `ten` maskesi renkten; `smoothstep(.09,.20,alb.r)` koyu teni dışlar. Tek parlama lobu, yağlı T bölgesi yok |
| 8 | **Kumaş ışığı** | Genel GGX ve `kn` kenar tüyü var. Takım elbise yakında satene benziyor |
| 9 | **Duruş ve adım** | `s_1.png`'de diz öne hamle yapıyor, eller açık, gövde dik. Hareket raporunun konusu |

Düzeltme: **bütün yüz dokusu kötü değil.** Atlastan düz ışıkla çizdiğim başlar (`/tmp/gh/cik/bas.jpg`) kabul edilebilir. Oyundaki kötülüğün büyük bölümü göz, saç, ışık ve hareketsizlikten geliyor.
Ek hata: `sivil9`'da saç rengi alna taşıyor (kahverengi bant); `pisir_gruplar` içindeki saç dibi boyası.

## 3. Rocketbox: doğrulanan bilgiler

Depo: `github.com/microsoft/Microsoft-Rocketbox`, son kayıt 2022-10-02, inceleme klonu `/tmp/gh/kod/rocketbox`.

**Lisans.** `LICENSE.md` düz MIT, "Copyright (c) 2020 Microsoft". README "November 2020 License Update: *The library of avatars is now released under MIT License*" der; yani varlıklar açıkça kapsanıyor. Depoda ikinci bir lisans dosyası yok. Dikkat:
- Microsoft'un daha eski duyurusu "araştırma ve akademik kullanım" der. README'deki güncelleme bundan yenidir.
- Hareket dosyaları için 24 numaralı sorun kaydı (01.08.2026) açık ve Microsoft yanıt vermemiş. README onları da depo içeriği olarak duyuruyor; depo lisansı kapsar diye okuyorum, ama ayrı bir beyan yok.
- MIT gereği bildirim oyunun künyesinde ve pakette durmalı.
- Modellik izni ya da marka hakkı hakkında beyan bulmadım. Armalı üniforma ve baskılı tişörtleri kullanmadan önce bakın.

**İçerik** (4 avatarın FBX'i Blender 4.5'te açıldı) [ölçüldü]:

| | Rocketbox | Bizim sivil |
|---|---|---|
| Üçgen (en ayrıntılı) | 7.440 / 8.288 / 7.364 / 7.810 | 13.941-14.000 |
| Alt ayrıntı düzeyi | bu FBX'lerde **yok**, yalnız `hipoly` (README dört düzey anlatır) | 6.300 / 2.239 |
| Doku | gövde ve baş ayrı: renk, normal, parlaklık; saç: RGBA. Hepsi 2048² | tek 2048² atlas |
| Baş doku yoğunluğu | 35-39 teksel/cm | 16-19 |
| Gövde doku yoğunluğu | 10,5-11,3 | 9-10 |
| İskelet | 80 kemik (Biped), köşe başına en çok 4 etki, yüzde 28 kemik | 52 kemik |
| Normal yönü | OpenGL (+Y), bizimkiyle aynı (rotasyonel testi, 8 Rocketbox dokusu) | OpenGL |
| Yüz şekilleri | `_facial.fbx`: 175 (15 ağız sesi, 52 ARKit, FACS, Vive, HeadBox) | yok |

- 40 yetişkin, 4 çocuk, 71 meslek = 115. Her birinin yüz şekilli FBX'i de var (Assets altında 117 dosya; `Female_Party_01/02` iki klasörde yineleniyor).
- Giysi: ceket, gömlek, etek, kapüşonlu, şort, takım, entari, üniformalar. Örnek: `/tmp/gh/cik/rbcesit.jpg`.
- `_facial.fbx` köşe sayısı sade dosyayla aynı (`Male_Adult_01`: 4.025); köşe sırası eşitliğini sınamadım.

**Zayıf yanları:** giysi gövdeye yapışık, kıyafet değiştirilemez. Kaynaklar 2010 dolayı tarz, ten dokusunda pişmiş ışık var. Avrupa tipi ağırlıkta. Pürüzlülük haritası yok, parlaklıktan türetilir. Başörtülü kadın önizlemelerde görmedim (12'sine baktım).

**Karar:** 20-24 avatar seçin. Bellek (ASTC 6x6, 2048², mip'li): doku başına 2,49 MB; avatar başına 5 MB; 20 avatar **100 MB**. Bugün 10 karakter 50 MB. `low` kademedeki `skip: 1` bunu dörtte bire indirir.

## 4. `rocketbox.py` incelemesi (öneri; dosyaya dokunmadım)

1. **Baş yarıya iniyor.** Üç doku 1024'lük karelere konuyor, sağ alt kare boş. Baş 36'dan 18 teksel/cm'ye, gövde 10,5'ten 5,3'e düşer; gövde bugünkünden bulanık olur. Çözüm: boş kareyi kullanın (gövdeyi 1024x2048 iki yarıya bölmek gerekir), ya da yakın plandaki oyuncu ve konuşan kişi için `doku=4096` verin; kod bunu şimdiden destekliyor.
2. **Yüz kemikleri `head`'e gidiyor.** Silinmeden önce köşe başına iki bayt çıkarın (madde 5, adım 2). Gözde 121-197, üst kapakta 26-68 köşe var [ölçüldü].
3. **Saç kesimi 0,42'de ikiliye çevriliyor, shader 0,045'te atıyor.** Mip küçülünce saç kalınlaşıp miğfere döner. Alfayı gri bırakın, eşiği `gurultu.glsl` içindeki hazır `kesim()` ile verin.
   Alpha-to-coverage kullanılamaz: çıkışın alfası derinlik taşıyor (`o = vec4(..., vD)`).
4. UV taşması sorunu yok: dört avatarda karo sınırını aşan yüz 0 [ölçüldü].
5. Biped parmak adları eskiden eşleşmiyordu (30 kemik eksikti). `kemik.py`'deki yeni satırla 52/52 [ölçüldü].

## 5. Öteki insan kaynakları

| Kaynak | Lisans (dosyadan) | Son etkinlik | Sonuç |
|---|---|---|---|
| **MPFB2** | kod GPLv3, varlık CC0, çıktı serbest (`LICENSE.md` C, D) | 20.12.2026 | **Kalsın.** Yeni: `haircardservice.py`, `hairbakeservice.py` (saç telinden kart ve doku). Önbellekteki kurulumda bu iki dosya yok, sürüm numarası aynı (2.0.18) olduğu hâlde; depodan yenilenmeli. Aracı Blender'da çalıştırmak sorun değil, kodunu almayın |
| MakeHuman paketleri | CC0 ve CC BY bölümleri sayfada ayrı | 24.10.2026 | CC0: skins01/02, shirts01, pants01, skirts01, dress01, suits01, glasses01, bodyparts05 (sakal), haireditor, faceunits01 (ARKit). hair02/03, shirts02/03, shoes02/03 **CC BY** |
| **Anny** (NAVER) | kod Apache-2.0; `data/mpfb2` ve `faceunits01` CC0; `soma` Apache-2.0 | 04.11.2026 | Gövde çeşitliliği iyi (çocuktan yaşlıya), ama aynı MakeHuman ağı; giysi ve saç yok. `smplx` topolojisi ayrı NC zip indirir (`paths.py download_noncommercial_data`) |
| **MHR** (Meta) | Apache-2.0 | 24.12.2026 | Yalnız çıplak gövde ve yüz ifadesi; README'de doku, saç, giysi yok. Varlık zip'i ayrı iner, içindeki lisansı doğrulamadım |
| **CharMorph** | kod GPLv3; MB-Lab kökenli veriler **AGPLv3**; Reom CC BY | 16.11.2026 | Almayın |
| Renderpeople, Human Alloy | CC0 değil, kendi şartları | - | Yalnız arama sonucundan: Human Alloy gerçek zamanlı uygulamada dağıtımı kapsamıyor. Şart metnini okumadım |
| Lee Perry-Smith başı | CC BY 3.0 | - | Tek baş; shader denemesi için iyi |

**Microsoft'un öteki kümeleri** (lisansları depolarından okundu):

| Küme | Lisans | Sonuç |
|---|---|---|
| FaceSynthetics, DigiFace-1M, SynthMoCap | R-UDA 1.0: yalnız ticari olmayan araştırma | **Yasak**; SynthMoCap ayrıca SMPL-H parametreli |
| SynthHuman (DAViD) | veri CDLA-Permissive-2.0, model MIT | Yaklaşık 300 bin **görüntü**; 3B model ya da UV dokusu değil |
| HeadBox | şekiller Rocketbox içinde (MIT); Unity demosu OpenFace (NC) ve Oculus'a bağlı | Şekilleri alın, demoyu almayın |

Kullanıcının sözünü ettiği "ücretsiz gerçek insan dokuları" büyük olasılıkla Rocketbox'tır; ticari kullanıma uygun başka bir Microsoft insan dokusu bulamadım.

## 6. Okunan çizim kodu

**Kumaş: Filament** (Apache-2.0), `shaders/src/surface_shading_model_cloth.fs`, `surface_brdf.fs`. `D_Charlie` ve `V_Neubelt` yaklaşık on satır. `asset.frag` SKIN yolunda GGX lobunun yerine kumaşta bu ikisi, `f0` yaklaşık 0,04-0,08. Takım elbisedeki saten parlamayı giderir.

**Deri: Filament** `surface_shading_model_subsurface.fs` ucuz geri saçılma verir; bizdeki wrap terimi buna denk. **Separable SSS** (Jimenez, BSD benzeri, ikili dağıtımda "Uses Separable SSS" yazısı ister), `SeparableSSS.h`: `SSSSTransmittance` kulak için, `SSSSBlurPS` ekran uzayında iki geçiş. Telefonda ekran geçişini önermem [tahmin]: karo belleğini böler, sokakta yüz 70 piksel. Bunun yerine: doğru maske, wrap, iki parlama lobu (pürüz 0,55 ve 0,35).

**Saç:** hazır alınacak küçük bir WebGL2 saç kodu bulamadım. Kajiya-Kay iki lob bilinen formüldür, kendimiz yazalım: `T` zaten `dFdx/dFdy` ile hesaplanıyor; iki kaydırılmış `sqrt(1-dot(T,H)^2)` lobu yeter. Yalnız yakın kademede.

**Göz:** Rocketbox'ta iris ve ak dokuda hazır. Eklenecekler: göz köşelerine pürüz 0,08, güneş ve çevre parıltısı, kapak altına 0,6 gölge. Kırılma (parallax) telefonda görünmez, gerek yok [tahmin].

## 7. Kalabalık: 50-150 kişi

**Bugün** [kod]: `Kalabalik` en çok 36 kişi, `kemikler/kisiCiz/kisiGolge` `slice(0, 64)`, kişi başına bir çizim ve en çok iki gölge kademesi. 36 kişi = 36 renk, en çok 72 gölge çağrısı ve 36 iskelet hesabı. `main.js` 150 yaya istiyor; yine 36'sı çizilir. Yani adedi artırmak ekrana insan eklemez.

| Depo | Lisans, tarih | Değerli dosya | Bize |
|---|---|---|---|
| **Babylon.js** | Apache-2.0, 26.12.2026 | `BakedVertexAnimation/vertexAnimationBaker.ts`, `ShadersInclude/bakedVertexAnimation.fx` | **Asıl örnek.** Kare başına satır, kemik başına 4 teksel, kopyaya `(ilk, son, kayma, hız)`. Kareyi `floor` ile seçer, ara değer yok; biz iki satırı karıştırmalıyız. RGBA16F seçeneği var |
| **three.ez/instanced-mesh** | MIT, 15.12.2026 | `core/feature/Skeleton.ts`, `LOD.ts`, `instanced_skinning_pars_vertex.glsl` | Kopya başına kemik bloğu, CPU'da hesap, her karede yükleme. Yakındaki 8-12 kişi için; bizde benzeri `uRow` ile var |
| octahedral-impostor (aynı yazar) | MIT, 03.11.2025 | `octahedral_impostor_shader_vertex.glsl`, `createTextureAtlas.ts` | Yalnız yarım küre; tam küre `TODO`. Hareket yok. Ağaç ajanı için, insan için değil |
| Godot-Octahedral-Impostors | MIT, 2021 | - | Eski, atlayın |
| instanced-skinned-mesh, GPUSkinning-Unity | lisans dosyası yok | - | Yalnız fikir |

**Tasarım** (`arastirma/yasayan-dunya-ses.md` 4.1-4.2'yi doğrular, iki düzeltme):
- K0 0-12 m, 8 kişi: bugünkü `Kisi`. K1 12-45 m, 40 kişi: kopya, iki satır karışımı, yaklaşık 3.300 üçgen. K2 45-110 m, 100 kişi: tek satır, 1.000-1.200 üçgen.
- Üçgen: 8x7.500 + 40x3.300 + 100x1.100 = yaklaşık 300 bin [hesap]. `mid` bütçesindeki 50 bine sığmaz; orada K2 400 üçgen, K1 12 kişi olmalı.
- **Düzeltme 1:** kopya çizimde her karakterin ayrı dokusu çağrıyı böler. 20 avatar x 2 düzey = 40 çağrı. Uzak düzey için avatar başına 256² küçük karoyu tek `sampler2DArray`'e koyun: 24 katman, renk ve normal toplam 2 MB'ın altında. Ağlar ayrı kaldığı için K2 yine avatar başına bir çağrıdır; 20 çağrı, 100 kişi.
- **Düzeltme 2:** gövde başına ayrı atlas pahalılaşır: 600 satır RGBA16F 0,75 MB, 20 avatar 15 MB. Rocketbox'ta kadınların ve erkeklerin duruşları yakın görünüyor; iki ortak iskelet denenmeli. `kemik` ve `hiza` farkını ölçmeden varsaymayın.
- Köşe dokusu (VAT) almayın: 4.000 köşe x 600 kare x 8 bayt = 19 MB, avatar başına. Kemik dokusu 25 kat küçük.

## 8. Sıralı tablo

| # | İş | Görünen kazanç | Emek | Telefon maliyeti | Risk |
|---|---|---|---|---|---|
| 1 | Rocketbox siviller (20-24) | çok yüksek | az, içe aktarıcı var | +50 MB doku, daha az üçgen | düşük; MIT künyesi |
| 2 | Kırpma, bakış, ağız | yüksek | orta | köşe başına birkaç işlem | düşük |
| 3 | Duran, konuşan, oturan insanlar | yüksek | orta | yok denecek kadar | klip kalitesi (öteki rapor) |
| 4 | Malzeme maskesi; ten, saç, kumaş, göz ışığı | orta-yüksek | orta | birkaç on ALU [tahmin] | eski karakterler yeniden paketlenir |
| 5 | Kemik dokusu ile kopya çizim | kalabalıkta yüksek | yüksek | CPU düşer, köşe yükü artar | orta |
| 6 | `tint` yalnız giysiye | orta | çok az | yok | madde 4'e bağlı |
| 7 | MPFB saç kartı | yalnız oyuncuda | orta | saç dokusu | yeni özellik, olgun değil |
| 8 | Ekran uzayı SSS, impostor | düşük | yüksek | yüksek | almayın |

## 9. İlk üç iş

**İş 1. Rocketbox'ı şehre bağla** (`rocketbox.py`, `ornekler/sehir/oyun.json`, `sokak.js`)
1. `oyun.json` "karakterler": 20 ad. Başlangıç: Female_Adult_01/03/05/08/12/15, Male_Adult_01/03/06/08/11/15/20, Business_Female_02, Business_Male_03 (hepsinin önizlemesine baktım) ve beş ad daha.
2. `main.js` `SIVIL` listesini buna çevir; `oyuncu` için `doku=4096` dene.
3. Bölüm 4'teki 1 ve 3. maddeleri düzelt.
4. `Kalabalik.kisi`: Rocketbox'ta (`foto`) renk çarpanını kapat; aynı avatar 20 m içinde ikinci kez seçilmesin.
5. MIT metnini pakete ve künyeye ekle.
Kabul: `s_1.png` ile aynı açıda yeni kare; telefonda bellek ve kare süresi ölçülür.

**İş 2. Yüzü canlandır** (`rocketbox.py`, `meshes.mjs`, `asset.vert`, `kisi.js`)
1. Köşe biçiminde konumdan sonraki **2 bayt boş** (`meshes.mjs` "boş2", 24 bayt sabit). 6. bayt kapak kapanması (0-255), 7. bayt tür: 0 yok, 1 sol göz, 2 sağ göz, 3 çene.
2. `rocketbox.py`: kapak payını `EyeBlinkTop/Bottom` ağırlığından ya da `_facial.fbx`'teki `AK_09/10_EyeBlink` farkından yaz.
3. `asset.vert`: kemik dönüşümünden önce kapağı aşağı indir; göz köşelerini göz merkezi çevresinde `uYuz.xy` kadar döndür.
4. `kisi.js`: 2-6 sn'de bir 0,15 sn kırpma, küçük göz sıçramaları, 4 m içindeki oyuncuya bakış (önce göz, sonra baş). `depth.vert` değişmez.
Not: LOD0'da kapak köşeleri sadeleştirmeyle birleşmemeli; LOD0 zaten tam ağ.

**İş 3. Malzeme maskesi ve ışık** (`karakter.py`, `rocketbox.py`, `textures.py`, `asset.frag`)
1. Yeni `KIMLIK` tanımı altında renk dokusunun alfasını malzemeye ayır: 0 boşluk, 0,3 saç, 0,55 kumaş, 0,8 göz, 1 ten. Bu kanal bugün metal ve parlama taşır; siviller ikisini de kullanmıyor. Zırhlı ve parlayan karakterler eski yolda kalır.
2. Rocketbox'ta ten: `head` dokusunun saçsız bölümü ve `body`'de eller; ilk sürümde renk ve UV adasıyla pişerken ayır, çalışma anında değil.
3. Kumaşta `D_Charlie` + `V_Neubelt`, saçta iki lob, tende iki parlama lobu, gözde düşük pürüz.
4. `uTint` yalnız kumaşta.
Kabul: koyu tenli (`Male_Adult_15`) ve açık tenli avatar yan yana, güneşte ve gölgede.

Dördüncü iş kemik dokusudur: `js/kalabalik.js`, `skin.glsl`'de `uRow` yerine kopya özniteliği, atlas yüklemede `Iskelet.matris()` ile.

## 10. Almayacaklarımız

- SMPL, SMPL-H, SMPL-X ve türevleri; Anny `smplx`: NC.
- FaceSynthetics, DigiFace-1M, SynthMoCap: yalnız ticari olmayan araştırma.
- CharMorph ve MB-Lab: AGPL veri.
- MakeHuman CC BY paketleri: atıfla olur, ama `karakter.py` bilerek yalnız CC0 alıyor; Rocketbox varken gerek yok.
- MPFB2 kodunu motora kopyalamak: GPLv3.
- Köşe dokusu, insan için impostor, ekran uzayı SSS: bellek ya da telefon maliyeti kazancı aşar.
- Daha çok üçgen: sorunumuz üçgen değil.
