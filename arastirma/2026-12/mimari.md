# Açık dünya oyunları ve motor yapısı

26.12.2026. İşaretler: **[ölçüldü]** bu makinede ölçtüm · **[okundu]** kodda ya da belgede okudum · **[tahmin]** benim yargım. Önceki `arastirma/araclar-mimari.md` ve `sehir-akis.md` yinelenmedi; düzeltilen yerler belirtildi.

## 1. Karar

1. **Bizi en çok tutan şey çizici değil, ölçüt.** `/tmp/dz/s_3.png` (güneşli kavşak) iyi; aynı motor, aynı saat, gölgeli sokakta (`s_0`, `s_2`) cansız. Çizici yapabiliyor, her kareyi o düzeye zorlayan bir düzen yok.
2. İyi görünen küçük projelerin ortak yanı motor değil: **sabit kameralar + gerçek fotoğraf başvurusu + kodu görmeyen eleştirmen + tur tur düzeltme**. Ocean Drive ve Island bunu görev metnine yazmış [okundu].
3. **Kendi çizicimizle sürelim, ama koşullu.** PlayCanvas denemesi bir şehir bloğuyla sınırlı tutulmalı; geçiş koşulları bölüm 5'te. Motor değiştirmek insanları düzeltmez.
4. **İlk iş kalite kapısı.** Beş sabit kare iki ayrı açılışta %0,01-0,75 fark verdi [ölçüldü]; yani düzen bugün kurulabilir.
5. Şehirde sınama yok: `sehirciz`, `renderer`, `sehir3b`, `sehirag`, `vehicle`, `camera` hiçbir sınama dosyasında geçmiyor [okundu].
6. Tek satıra sıkışmış kod gerçek bir engel: `sehirciz.js` satır başına ortalama 374, en uzun satır 1.955 karakter [ölçüldü]. Bir kez biçimlendirilmeli.
7. **Dar ve bitmiş, geniş ve yarım olandan iyi.** Ocean Drive 680 m tek cadde; şehri büyütmeden önce tek bir bloğu bitirmeliyiz.
8. Akıtma şimdilik ikinci sırada: şehir küçük. Büyütme kararı verilince Bogotown'ın kare bütçesi örnek alınmalı.
9. **Hedef ile ayar çelişiyor:** brifing telefonda 60 kare diyor, `SEHIR_KADEME.low/mid` `fps: 30` [okundu]. Önce telefonda ölçüp biri seçilmeli.
10. İncelenen iyi projelerin hiçbirinde yayımlanmış bir telefon ölçümü bulmadım; ölçülenler RTX 4060 ya da M1 Max. Görüntülerini telefona birebir vaat etmeyelim.

## 2. İncelenen depolar

Hepsi `/tmp/gh/kod/` altında; ağır varlıklar indirilmedi, hiçbiri çalıştırılmadı. Görünüş yargım kendi yayımladıkları karelerden (`/tmp/gh/img/hepsi.jpg`).

| Depo | Kod lisansı | Son iş | Görünüş (benim yargım) |
|---|---|---|---|
| [StarKnightt/ocean-drive](https://github.com/StarKnightt/ocean-drive) | MIT | 06.12.2026 | **Çok iyi**; en yakın hedefimiz |
| [StarKnightt/island](https://github.com/StarKnightt/island) | MIT | 06.12.2026 | **Çok iyi**; doğa |
| [juliannunezbarrero/bogotown](https://github.com/juliannunezbarrero/bogotown) | MIT; veri ODbL / CC BY | 26.12.2026 | İyi; ölçek olağanüstü (371 km²) |
| [eric15342335/dragon-tiger-hill](https://github.com/eric15342335/dragon-tiger-hill) | **AGPL: yalnız fikir** | 26.12.2026 | İyi, tutarlı; sınama düzeni en iyisi |
| [alexdevmotion/grand-theft-austerity-open-world](https://github.com/alexdevmotion/grand-theft-austerity-open-world) | MIT | 05.09.2026 | İyi hava, sıradan nesne |
| [bridge-mind/leonida](https://github.com/bridge-mind/leonida) | MIT | 02.09.2026 | **Zayıf** (kutu insan); görev yapısı iyi |
| [pranshuparmar/neon-mayhem](https://github.com/pranshuparmar/neon-mayhem) | Apache-2.0 | 22.12.2026 | Basit çokgen; oynanış çok zengin |
| [swift502/Sketchbook](https://github.com/swift502/Sketchbook) | MIT, arşivli | 10.10.2024 | Oyun alanı; karakter durumları temiz |
| [Open World Database](https://github.com/DigitallyTailored/Godot-Open-World-Database) (Godot) | MIT | 01.12.2026 | Eklenti; akıtma |
| [godotengine/tps-demo](https://github.com/godotengine/tps-demo) (Godot) | Kod MIT, varlık CC BY 3.0 | 31.08.2026 | Resmî üçüncü kişi örneği |

**Yıldız sayısı görüntüyü göstermiyor:** en çok yıldızlı şehir oyunu Leonida (753) karelerinde en zayıflardan; Ocean Drive'ın 31 yıldızı var. Leonida'nın kendi `docs/PROGRESS.md` dosyası o oturumda hiçbir sistemin tarayıcıda çalıştırılmadığını yazıyor.

### 2.1 Ocean Drive: tek caddeyi bitirmek
- **Nasıl:** `PROMPT.md` sırayı veriyor (ışık → otel → palmiye → araç → …). Kodu okumamış eleştirmen beş kameradan kare alıp gerçek fotoğrafla yan yana koyuyor; "iyi görünüyor" yasak, yalnız somut fark listesi.
- **`tools/shots.mjs`:** beş kamera, `?shot=1` kipi, `report.json`. Yeni özellikler bu kipte kapalı; kareler turlar arasında karşılaştırılabilir kalıyor.
- **`src/renderer/post.js`:** gölgeyi soğuk, ışığı sıcak boyayan ayrım, güneş parlaması, S eğrisi, kenar karartma. Ucuz; bizim gölgeli sokağın cansızlığına doğrudan uyar.
- **`src/world/traffic-sim.js`:** çizimden ayrı saf matematik, Node'da sınanıyor. Yayaya yol verme, irkilme kornası, engelin çevresinden geçme `trafik.js` için iyi liste.
- **`src/renderer/batched-cull.js`:** 32'lik öbeklerle örnek eleme; ağaç sayımız artarsa.
- **Sınırı:** `src/world/lod.js` yalnız z eksenine bakıyor; tek caddeye özel. İnsanlar Mixamo: ham dosyaları depoya koymak koşullarla çatışabilir, **almayalım**.

### 2.2 Island: bütünlük ve ölçüm
- **`src/debug/harness.ts`, `TESTING.md`:** `stage({spot, tod, weather, camera, worldTime})` tek çağrıyla sahne kuruyor, yüklenme bitene dek bekliyor. **En değerli alınacak parça bu arayüz.**
- **`scripts/shots.ts`:** 6 yer × 5 koşul (gün doğumu, öğle, gün batımı, gece, yağmur). **`scripts/perf.ts`** aynı ızgarada p50/p95/p99, CPU, GPU, çizim, üçgen; oyuncu yürürken, sınırlı ve sınırsız iki kez.
- **`src/core/quality.ts`:** kademe tablosu, adresten tek ayar ezme. Bizde de var (`?t.ao=0`).
- **Işık:** yönlü ışık, 3 gölge kademesi, GTAO, AgX, değişince yenilenen ortam küpü. Bizde karşılıklarının çoğu **var**.
- **İnsan:** Microsoft Rocketbox (MIT) ağı + Quaternius (CC0) hareketi.
- **Ders:** ilk karede 248 boru hattı derlemesi yüklemeyi 16 saniyeye çıkarmış; malzemeleri birleştirip 106'ya indirmişler.

### 2.3 Bogotown: akıtma ve kare bütçesi
- **`dist/planificador.js`** (yaklaşık 70 satır, MIT): ekran tazelemesini son 128 kareden ölçer, sabit işi izler, kalan süreyi bekleyen işlere dağıtır. Tavan `min(10, max(6, 0,72 × kare süresi))` ms. **Neredeyse olduğu gibi alınabilir.**
- **`dist/ciudad.js` `sectores()`:** 256 m hücre; istek, iptal, 20 s zaman aşımı, yeniden deneme, önbellek. Kurulum `function*` + `yield` ile karelere bölünüyor. Üç ayrıntı: 2 yakın, 1 orta, 0 uzak.
- **`dist/nivelGrafico.js`:** bütün uzaklıklar tek dosyada. Telefonda 406 m yükleme, 88 m tam ayrıntı; masaüstünde 1.500 / 400 m. Tam bir blok yaklaşık 15 MB.
- **`source/medir_tirones.mjs`:** yolu 25 m/s ile gidip her uzun kareye neden bağlıyor (doku yükleme, derleme, ağ).
- **`source/probar.mjs`:** her sınamanın okuduğu dosyaların özetini tutar, değişmeyeni koşmaz. 438 sınama dosyası var.
- **Kötü örnek yanı:** `dist/` içinde 768 öğe, her semte ayrı modül. Elle yapılmış yer çok; ölçeklenen yapı değil.

### 2.4 Dragon Tiger Hill (AGPL, yalnız fikir)
- **Kural çekirdeği ayrı:** `src/logic` saf ve başka klasörden içe almıyor; satır kapsaması eşiği %95, kasıtlı bozma (mutasyon) sınaması %88.
- **Türe özgü denetçiler:** `clipping` (15 tür yerleşim hatası), `poses` (iki el silahta mı), `crowd` (zıplayan ya da olduğu yerde dönen yaya), `playthrough` (bot hikâyeyi bitiriyor). Önceki rapordaki yerleşim denetimi önerisinin çalışan kanıtı.
- **İki çizici yolu:** telefonda yüzey başına kısa gölgelendirici, masaüstünde tam PBR.
- **Dürüstlük:** `docs/performance.md` "hiçbir telefon ölçülmedi" diyor.

### 2.5 Oynanış yapıları
- **Görev, `leonida/src/missions/types.ts`:** `Objective {text, target, start, update → running|done|failed, skip, stop}` + `MissionDef.build(ctx)`. `skip` hata ayıklama ve sınama için adımı bitmiş duruma getirir; `onCleanup` artıkları toplar. **Bizim için doğru boy.**
- **NPC, `CivilianBrain.ts`:** gezin, grupta dur, sin, kaç, polis çağır, dövüş, yere düş; "beyin" ile hareket ayrı. `PedSpawner.ts` bölge ve saate göre sayı seçer, kamera görüşü içinde yaya doğurmaz.
- **Karakter, `Sketchbook/src/ts/characters/character_states/`:** her durum bir sınıf (yürümeye başla, dur, koşarak zıpla, yuvarlanarak düş, kapı aç, otur). Bizde eksik olan geçişlerin tam listesi. Hız ve dönüş yaylı.
- **Kamera ve kök hareket, `tps-demo/player/player.gd`:** nişanda gövde kameraya, yürürken harekete döner; adım hızı animasyonun kök hareketinden gelir, ayak kaymaz.
- **Akıtma, OWDB `chunk_manager.gd`, `batch_processor.gd`:** nesne boyuna göre ayrı ızgara, karede 5 ms sınır. Kendi uyarısı: düğüm silebilir.
- **Sistem sınırları, Austerity `docs/ARCHITECTURE.md`:** sistemler birbirini içe almaz, `services.ts` arayüzüyle konuşur; sıra ve duraklama açık yazılır. `docs/VISUAL_TARGET.md` tek başvuru karesini kurallara çevirir ("gölge asla gri değil", "boş kare yok"), 8 eksende 0-10 puan, 7 altı kalır.
- **Hata sınaması, `neon-mayhem/test/regressions.js`:** düzeltilen her hataya, düzeltmeden önce kalan bir sınama.

**HLOD:** incelediğim tarayıcı projelerinde otomatik HLOD ağacı görmedim. Yapılan şey elle iki üç kademe ve uzakta birleşik kabuk (Island `veg/Canopy.ts`, Bogotown düzey 0). Bizde `parca.yakin/uzak` aynı düşünce; 1-2 km için yeterli başlangıç.

**Kapsam dışı kalan:** Bevy ve Unreal için incelemeye değer, tamamlanmış açık kaynak şehir oyunu bulamadım (arama sınırlıydı; "yoktur" demiyorum). Babylon ve PlayCanvas'ta oyun değil, çizici modüllerinin varlığı kontrol edildi.

## 3. Onları iyi yapan ne, bizde ne eksik?

| İyi yapan yapı | Bizde | Boşluk |
|---|---|---|
| Sabit kamera × saat × hava ızgarası | `tests/compare.mjs` var, eşik yok, şehri kapsamıyor | **Yüksek** |
| Gerçek fotoğraf başvurusu | Yok | **Yüksek** |
| Yapan ile eleştiren ayrı | Rehberde öneri; zorlayan bir kapı yok | **Yüksek** |
| Tek sanat yönü (gölge rengi, boşluk kuralı) | `gok.js` ışığı üretiyor; yazılı hedef yok | **Yüksek** |
| Sokak yoğunluğu | Eşya az; kavşaklar geniş boş yüzey | Yüksek |
| İnsan: ağ + ten + saç + geçiş hareketi | `s_1`: saç sınırı tırtıklı, el kütük, kumaş ıslak gibi | **Çok yüksek** |
| Kural çekirdeği çizimden ayrı | `trafik`, `sokak`, `sehirag` `gl.*` çağırmıyor: iyi taban | Orta |
| Görev sistemi | Açık dünyada yok; `src/main.js` 35 satırda her şey | Yüksek (oynanış) |
| Güneş kademeleri, AO, AgX, ıslak yansıma, sıklık denetçisi | **Var** | Düşük |

## 4. Bizim motorun dürüst değerlendirmesi

**Boyut [ölçüldü]:** `motor/js` 4.869 satır, 795 KB; gölgelendiriciler 111 KB. Çizim tarafı (çiziciler, `gl`, gök, ağaç, gölgelendiriciler) 283 KB: toplamın yaklaşık %31'i. Oyun paketi 564 KB, sıkışmış 187 KB: küçük ve hızlı, gerçek üstünlük.

**Sıkışık kod: zararlı.** 4.869 satırın 1.335'i 200 karakterden uzun.
- Git farkı okunmuyor: tek sayı değişince yüzlerce karakterlik satırın tamamı değişmiş görünüyor. Yan yana çalışan iki ajan aynı satırda çakışıyor.
- Hata yığını satır gösteriyor, yer göstermiyor. Kapsama da yanılıyor: `kisi.js` %56 satır görünüyor ama **%0 işlev** [ölçüldü].
- Ajan bir işlevi okumak için bütün satırı almak zorunda.
- Kazancı yok: yayım paketini zaten esbuild üretiyor.

**`SehirCizici` ile `Renderer`: ayrım kalıtımla yapılmış, yanlış yerden.** `Renderer`; model yükleme, insan, gölge, orman zemini, su, son işlemeyi birlikte taşıyor. `SehirCizici`, `SahneCizici`, `DenizCizici` üçü de `progs`, `resize`, `loadShared`, `render` işlevlerini baştan yazıyor. Sonuç: ışık ya da insan düzeltmesi dört yerde ayrı sınanmalı. `SehirCizici` üstelik şehir ağı, ağaç üretimi, tabela yazısı ve dağ arazisini de kuruyor. Doğrusu: ortak **geçiş listesi** (gölge → sahne → saydam → AO → son) ve ona takılan içerik modülleri.

**Sınama:** 57 birim sınaması geçiyor [ölçüldü]. Kapsama raporu %84 diyor, ama yalnız **yüklenen** dosyaları sayıyor; şehir dosyaları tabloda hiç yok. Bu sayı güven vermemeli. CI, biçim denetimi ve tip denetimi yok.

**Görüntü gerilemesi:** `tests/compare.mjs` kare alıyor, puanlamıyor. `gametor_dene` iyi bir taşıyıcı; sabit ızgara, onaylı temel kare ve eşik eksik.

**Editör:** yok. Şehir `plan.js` içinde kodla (9 satır) kuruluyor; tek bir bankı elle taşımanın yolu yok. Önceki rapordaki `dunya/*.json` + `?duzenle` önerisi geçerli.

**Veri ve akıtma:** şehir açılışta bütünüyle kuruluyor (`sehirYukle` → `sehirKur`), parça boşaltma yok. `mid` kademede **353 MB doku** (masaüstü BC7) [ölçüldü]; önceki raporun telefon tavanı toplam 320 MB idi. ASTC paketi küçük (diskte 125 MB, BC7 377 MB), telefonda ayrıca ölçülmeli.

**Başarım, RX 590, 1280×720 [ölçüldü]:**

| Kademe | Çizim | Üçgen | GPU ms | CPU ms | Not |
|---|---|---|---|---|---|
| mid | 152-391 | 402-589 bin | 2,3-3,1 | 1,9-13,4 | 30 kare sınırında |
| high | 228-425 | 630-783 bin | 3,0-4,3 | 2,4-4,3 | |

GPU süresi motorun kendi sayacından; bağımsız doğrulanmadı. `mid` üçgeni önceki bütçenin (350 bin) üstünde. CPU sıçraması ikinci koşuda görüldü, nedeni araştırılmadı. **Telefon ölçülmedi.** Ölçüm sırasında depoda başka bir çalışma `gok.js`, `sehirciz.js` ve şehir örneğini değiştiriyordu (o değişiklikler benim değil); sayılar o andaki `public/` paketine ait.

**En çok engelleyen, sırayla:**
1. "Bitti"nin ölçütü yok; en iyi kare gösteriliyor, en kötü kare kaçıyor.
2. İnsan varlığı ve hareket geçişleri zayıf; hiçbir çizici bunu örtmez.
3. Kod sıkışık ve çizici kalıtımla çoğalmış; her düzeltme pahalı.
4. Genişlik: dokuz örnek oyun, hiçbiri Ocean Drive kadar cilalı değil [benim yargım].

## 5. Kendi çizicimiz mi, hazır alt katman mı?

| | Kendi çizicimiz | PlayCanvas 2.25 (MIT) | Babylon 9.40 (Apache-2.0) | Godot 4.x (MIT) |
|---|---|---|---|---|
| Kazanç | Tam denetim, küçük paket, pişirme hattı hazır | Kademeli gölge, kümelenmiş ışık, SSAO, WebGL2 + WebGPU, denenmiş telefon yolu | Benzer; çok geniş araç takımı | Yerel Vulkan, editör, animasyon ağacı, gezinme ağı, kapanma elemesi |
| Bedel | Her sürücü hatası ve efekt bizim | 283 KB'lık çizim tarafının çoğu yeniden bağlanır | Aynı | JS oyun kodunun da büyük bölümü yeniden yazılır |
| Paket | 187 KB sıkışmış (oyunla) | Tam yapı 776 KB sıkışmış | Ölçülmedi | Ölçülmedi; belirgin büyük [tahmin] |
| Android | WebView | Yine WebView | Yine WebView | **WebView'sız**; asıl fark bu |
| Ajanla çalışma | `gametor_dene` hazır | Korunur | Korunur | Sınama ve MCP yeniden kurulur |
| Düzeltmediği | – | İnsan, eşya, sanat yönü | Aynı | Aynı |

**Kendi motorumuza karşı en güçlü sav:** incelediğim iyi tarayıcı projelerinin hepsi three.js kullanıyor; yazarları emeğini sahneye vermiş. Biz emeğin bir bölümünü `gl.*` yazmaya veriyoruz.
**Kalmaktan yana en güçlü sav:** `s_3` karesi bugünkü çiziciden çıkıyor. Eksik listemizin başındaki işler (insan, yoğunluk, gölge tonu, ölçüt) hazır motorla kendiliğinden gelmiyor; geçiş süresince ise görünür ilerleme durur.

**Karar:** kal; geçişi ucuzlat (`gl.*` bugün 10 dosyada, tek klasöre toplansın; oyun yalnız sahne nesnesi versin). Aşağıdakilerden **ikisi** gerçekleşirse geç:
- 3. adımın sonunda aynı kareler, aynı eleştirmenle hâlâ 7/10 altında **ve** eksikler çizici kaynaklı.
- Telefonda hedef kare, çözünürlük %70'e inmeden tutmuyor **ve** bir blokluk PlayCanvas denemesi aynı varlıkla en az %25 hızlı.
- Son 10 düzeltmenin yarısından çoğu sürücü ya da çizici hatası.
- WebGPU zorunlu hâle gelir (önceki rapordaki %80 destek koşulu).

Yön: tarayıcı kalacaksa **PlayCanvas** (oyun ve sınama JS'te kalır). Hedef yalnız Android + Linux olur ve WebView'ın kendisi darboğaz çıkarsa **Godot**. Deneme bir blok, bir araç, üç insanla sınırlı kalmalı; ikinci motor olarak büyümemeli.

## 6. Kalite kapısı

**Izgara:** 8 kamera (gölgeli kaldırım, güneşli kavşak, yüz 1,5 m, araç 3 m, ağaç altı, cephe dibi, çatıdan bakış, sürüş) × 4 koşul (09:30 açık, 17:48 açık, 22:00, yağmur) = 32 kare. **En kötü kareler zorunlu:** `s_0` ve `s_2` açıları listede kalmalı.

| Kat | Ölçüt | Başlangıç eşiği [öneri] | Araç |
|---|---|---|---|
| 0 Kural | Birim sınaması, biçim, tip | Hata 0 | `node --test`, oxfmt/oxlint |
| 1 Yerleşim | Havada, gömülü, iç içe | Yeni hata 0 | `denetle` genişletilir |
| 2 Kare sağlığı | Siyah/patlamış piksel; gölgeli karede parlaklık sapması | Patlamış < %1; sapma ≥ 0,17 | `sharp` (kurulu) |
| 3 Gerileme | Onaylı kareye göre fark | Gürültünün 2 katı; aşarsa **insan onayı** | [pixelmatch](https://github.com/mapbox/pixelmatch) 8 (ISC), [FLIP](https://github.com/NVlabs/flip) |
| 4 Bütçe | p95, CPU, GPU, çizim, üçgen, MB | Bir önceki + %5 | `report()`, Playwright |
| 5 Bakış | Fotoğrafla yan yana, 8 eksende puan | Hiçbir eksen < 7 | Kodu görmeyen ikinci ajan |
| 6 Telefon | Aynı rota, ısınmış cihaz | Hedef karenin p95'i | adb + [Perfetto](https://github.com/google/perfetto) (Apache-2.0) |

Parlaklık sapması [ölçüldü]: `s_0` 0,156 · `s_2` 0,140 · `s_3` 0,189 · Ocean Drive 0,199 · Dragon 0,193. Yalnız altı kare; cansızlığa ipucu, kalite puanı **değil**.

**Belirlenimcilik:** aynı kare iki açılışta %0,01 (kaldırım) ile %0,75 (ufuk) farklı çıktı [ölçüldü, %4 tolerans]. Olası neden trafiğin gerçek zamanla ilerlemesi [tahmin]. `kur({kamera, saat, hava, tohum, t})` dünyayı sabit adımla `t` anına getirip durdurmalı; hedef < %0,05. `motor/js` içinde 36 satırda `Math.random` var; dünyayı biçimlendirenler tohumlu olmalı.

**"Bitti" kuralı:** her görsel değişiklik şunu taşır: önce/sonra yaprağı, bütçe farkı, eleştirmenin somut fark listesi. Temel kareyi ajan kendisi onaylamaz.

**Öteki araçlar:** [odiff](https://github.com/dmtrKovalenko/odiff) (MIT) hızlı seçenek; [glTF-Validator](https://github.com/KhronosGroup/glTF-Validator) (Apache-2.0) varlık girişi. `lost-pixel` **arşivlenmiş**, alma. Yazılımla çizen CI'da piksel karşılaştırılabilir, **hız ölçülemez**.

## 7. Yol haritası

| Adım | Oyuncunun gördüğü | Kabul ölçütü |
|---|---|---|
| **1. Kapı ve biçim** | Oyun aynı; bozulan kare artık kaçmıyor | 32 kare tek komutla; gürültü < %0,05; biçimlendirme sonrası fark sıfıra yakın; telefonda ilk ölçüm yazılı |
| **2. Tek blok, tek ışık** | Gölgeli kaldırım da güneşli kavşak kadar canlı; vitrin, eşya, yol lekesi, dolu kavşak | `s_0` ve `s_2` açıları 8 eksende ≥ 7; hiçbir yerden 15 m boş kaldırım; bütçe +%10 içinde |
| **3. İnsanlar** | 1,5 m'den bakılabilir yüz ve el; kalkış, duruş, dönüş; kaymayan ayak | Yüz karesi ≥ 7; ayak kayması < 2 cm/adım; el hatası 0; telefonda 24 yaya bütçede |
| **4. Araç ve sürüş** | İç mekânı görünen araç, kapıyı açıp binme, yayadan kaçınan trafik | Araç karesi ≥ 7; 10 dk bot sürüşünde takılma 0; 100 binişte ışınlanma 0 |
| **5. Yaşayan oyun** | Üç kısa görev, tepki veren halk, polis | Bot üç görevi 20/20 bitirir; görüş içinde yaya doğmaz; kayıt/yükleme geçer |
| **6. Büyüyen şehir** | 1-2 km, yükleme ekransız gezi | 50 m/s ile 5 dk; en uzun kare < 50 ms; bellek düz; telefonda ısınmış 15 dk hedef kare |

5. bölümdeki geçiş kararı **3. adımın sonunda** verilir. Aynı anda yalnız bir adım açık olmalı.

## 8. Kazanç sırası

| İş | Gözle görülen kazanç | İş yükü | Telefon maliyeti [tahmin] | Risk |
|---|---|---|---|---|
| Kalite kapısı | Dolaylı, en yüksek çarpan | K-O | 0 | Düşük |
| Gölge tonu, sıcak-soğuk ayrımı, gölgede dolgu | Yüksek | K | ~0 | Aşırı renk; kapı yakalar |
| İnsan ağı, ten, saç, geçişler | **Çok yüksek** | B | Orta | Varlık lisansı, bellek |
| Sokak yoğunluğu | Yüksek | O | Orta (çizim sayısı) | Tekrar hissi |
| Kod biçimlendirme | Yok; her işi hızlandırır | K | 0 | Açık dallarla çakışma |
| Çizici geçiş listesi | Yok | O-B | 0 | Gerileme; önce kapı |
| Görev yapısı | Yüksek (oynanış) | O | ~0 | Düşük |
| Akıtma + kare bütçesi | Orta; dünya büyüyünce yüksek | B | Bellek kazancı | Takılma |
| Hazır motora geçiş | Belirsiz, uzun süre eksi | Çok B | Belirsiz | **Yüksek** |

## 9. İlk üç iş

**İş 1: kare ızgarası.** Yeni `motor/ai/kare.mjs` ve `ornekler/sehir/kareler.json`.
- `shell.js`: `__g.kur({kamera, saat, hava, tohum, t})`. `src/main.js` içindeki `window.__kam` buraya taşınır; `gok.adim`, `trafik.adim`, `yaya.adim` sabit adımla ilerler, sonra durur.
- `kare.mjs`, `motor/test/lib.mjs` `open()` işlevini kullanır; `report()` çıktısını `rapor.json` yazar. Hazırlık için örnek betiğim: `/tmp/gh/olcum/k.mjs`.
- `gametor kare` (çek, karşılaştır) ve `gametor kare-onayla` (temel yap; yalnız kullanıcı isteyince).
- Bitti: arka arkaya iki koşu < %0,05; bilerek kapatılan AO (`?t.ao=0`) yakalanıyor.

**İş 2: tek seferlik biçimlendirme.** Açık işler birleştikten **sonra**, tek başına bir kayıt.
- `oxfmt` ya da Prettier (120 sütun) `motor/js`, `motor/ai`, `ornekler/*/src`; `.git-blame-ignore-revs`.
- Önce/sonra küçültülmüş paket ve 57 sınama karşılaştırılır; mantık değişikliği yok.
- `motor/AGENTS.md`: "satır başına tek deyim, işlev en çok 60 satır". Ardından `trafik.js`, `sokak.js`, `sehirag.js` için ilk şehir sınamaları.

**İş 3: gölgeli sokağı canlandır.** İş 1'in `s_0` ve `s_2` kareleriyle ölçülür.
- `shaders/final.frag`: `SehirCizici.sonAyar` üzerinden gölge/ışık renk çarpanı ve hafif S eğrisi (Ocean Drive `GradeShader` düşüncesi, MIT).
- `shaders/sehir.frag`: gölgede gökyüzü dolgusunun yönlü olması ve AO'nun yalnız dolguyu karartması **denetlensin**; `isikhacmi.js` zaten sekme veriyor, önce katkısı ayrı ayrı görüntülensin.
- 17:30 karelerimde güneşli asfalt bej, gölgeli asfalt koyu mavi çıkıyor (`/tmp/gh/olcum/m.jpg`); pozlama ve asfalt albedosu birlikte ayarlanmalı.
- Bitti: iki karede sapma ≥ 0,17, patlamış piksel < %1, GPU artışı < 0,2 ms, `s_3` gerilemiyor.

## 10. Almayacaklarımız

- **Dragon Tiger Hill kodu:** AGPL. Düzeni örnek, kodu değil.
- **Mixamo insanları (Ocean Drive) ve gerçek marka araçlar (Bogotown):** kod lisansı bunları kapsamıyor.
- **Bogotown haritası:** OSM türevi, ODbL; paylaşım koşulu getirir. Bir ses dosyası CC BY-SA.
- **Leonida ve Neon Mayhem görselleri:** düzeyimizin altında. Ticari oyunların yer, kişi ve marka adları da alınmamalı.
- **Sızmış ya da tersine mühendislik ürünü oyun kodu:** açılmadı.
- **Hazır motora hemen geçiş, WebGPU çizici, genel HLOD ağacı:** bugünkü şikâyeti çözmüyor.
- **"Bütün şehir" yarışı:** Bogotown ölçeği binlerce elle işlenmiş veri istiyor. Önce bir blok.
