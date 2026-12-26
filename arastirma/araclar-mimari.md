# Araçlar ve mimari: hayali olan kişi oyunu nasıl bitirir?

Tarih: 25 Aralık 2026. Kapsam: başka motorlar, yapay zekâ ile oyun yapımı, tarayıcı içi editör, fizik, WebGPU, telefonda görüntü kalitesi, otomatik kalite sınaması.
Gök/su `gok-hava-su.md`, şehir ve akıtma `sehir-akis.md`, yaya/trafik/ses `yasayan-dunya-ses.md` dosyalarındadır; burada tekrar edilmedi.

İşaretler: **[ölçüldü]** bu makinede ölçtüm · **[okundu]** özgün sayfa, depo ya da makale metni açıldı · **[ikincil]** yalnız arama özeti ya da üçüncü taraf · **[öneri]** benim kararım · **[doğrulanmadı]** sınanmadı.
Lisans ve etkinlik bilgileri 25.12.2026'da GitHub ve npm arayüzünden alındı.

---

## 1. Karar

1. **En değerli iş yeni bir efekt değil, yerleşim denetimi.** Ajanlar kod derlemekte değil, nesneleri doğru yere koymakta zorlanıyor (bölüm 3). Kullanıcının şikâyeti de aynı: yapı kuma, parmak silaha oturmuyor. Motor bunu geometriyle ölçüp düzeltmeli.
2. **Sahne tek bir metin dosyası olsun** (`dunya/*.json`): ajan, editör ve pişirici aynı dosyayı okusun. Editör ayrı bir dünya biçimi üretirse iki gerçek oluşur.
3. **Fizik: `Physics` arayüzü kalsın, çözücü değişsin.** İlk aday Jolt (MIT). Kendi çözücümüz küçük sahnede yeterli, kalabalıkta 10-120 kat yavaş [ölçüldü]. Geçişe telefon ölçümü karar versin.
4. **Editör oyunun içinde açılan bir kip olsun**, ayrı uygulama değil. Dokunmatik öncelikli, küçük, kendi çizicimizle.
5. **WebGL2'de kal.** WebGPU'yu yalnız çizici sınırını temizleyerek hazırla, şimdi yazma.
6. **Görüntüde sıra:** doğru yerleşim ve malzeme → gölge kademesi → çıkartma (decal) → doku tekrarını kırma ve ayrıntı dokusu → ton eğrisi. TAA ve ekran uzayı yansıma telefonda sona kalsın.

---

## 2. Öncelik tablosu

Emek: **K** küçük (tek dosya, birkaç işlev), **O** orta (birkaç dosya, sınama ister), **B** büyük (biçim ya da çok parçalı değişiklik).

| # | Özellik | Değer | Emek | Bağımlılık |
|---|---|---|---|---|
| 1 | `denetle` için yerleşim ölçümü: havada, gömülü, iç içe, ulaşılmaz | Çok yüksek | O | Pişmiş model kutuları, `World.height` |
| 2 | Yerleşim fiilleri: `yere_oturt`, `yasla`, `ustune_koy`, `arasina` (ajan koordinat uydurmasın) | Çok yüksek | O | 1 |
| 3 | Kare yaprağı: `gametor_dene` 4 yön + kuş bakışı + ızgara + nesne adı; hareket için kare dizisi | Yüksek | K | Yok |
| 4 | Sahne dosyası `dunya/*.json` + şema + kalıp (prefab) + üzerine yazma | Çok yüksek | B | Yok; 5, 7, 8 buna dayanır |
| 5 | Canlı sahne sorgusu: MCP `gametor_sahne` (süz, oku, toplu değiştir, geri al) | Yüksek | O | 4 |
| 6 | Hızlı önizleme: pişirmeden kaba ışıkla açma; `gametor sun` dosya izleyip kod, malzeme ve yerleşimi yenilesin | Çok yüksek | O | 4 kısmen |
| 7 | Tür şablonları: FPS, açık dünya, platform, parkur, blok, yarış, korku; her biri baştan oynanır ve sınamalı | Çok yüksek | B | 1, 4 |
| 8 | Oyun içi editör, 1. aşama: seç, taşı, döndür, yere oturt, ekle, sil, geri al, oyna | Yüksek | B | 4, 6 |
| 9 | Jolt uyarlayıcısı, aynı `Physics` arayüzü | Yüksek | O-B | Telefon ölçümü |
| 10 | Görsel gerileme sınaması: sabit kamera, sabit saat, piksel + algısal fark | Yüksek | K | Playwright zaten var |
| 11 | Güneş gölgesi kademeleri (bugün tek harita, 7 m) | Yüksek | O | `gok-hava-su.md` 3.5 |
| 12 | Çıkartma: kurşun izi, çatlak, leke, yol çizgisi, dip kiri | Yüksek | O | Yok |
| 13 | Doku tekrarını kırma + ayrıntı normali (yakın 6 m) | Yüksek | K | Zemin dizisi hazır |
| 14 | Profil ekranı: geçiş başına GPU ms, çizim sayısı, bellek, en pahalı 10 nesne | Orta-yüksek | K-O | `EXT_disjoint_timer_query_webgl2` alınıyor |
| 15 | Bitirme yolu: "oyunun eksikleri" listesi (menü, kayıt, bitiş, simge, ses, telefon) | Yüksek | K | 7 |
| 16 | Arazi fırçası: yükselt, düzle, boya, serp | Orta-yüksek | O | 8 |
| 17 | Işık sondası ızgarası, hareketliler için | Orta | O | `gok-hava-su.md` |
| 18 | Dünya ızgarasında kümelenmiş nokta ışık | Orta (gece şehri, korku) | O | 11 |
| 19 | Kırılabilir nesne: Blender'da önceden parçala | Orta | O | 9 |
| 20 | Yarım çözünürlükte SSAO, yalnız yüksek katman | Orta | O | Derinlik erişimi, 14 |
| 21 | Ton eğrisi seçimi (ACES yerine AgX ya da Khronos PBR Neutral) | Orta | K | 10 |
| 22 | Kumaş (bayrak, perde) köşe gölgelendiricide; gerçek kumaş yalnız Jolt sonrası | Düşük-orta | K / O | 9 |
| 23 | Yerelde görüntüden model (trellis.cpp) isteğe bağlı eklenti | Orta, belirsiz | O | Disk alanı, deneme |
| 24 | WebGPU çizici | Şimdilik düşük | B | 14 ve pazar verisi |

**İlk dilim [öneri]: 1, 2, 3, 10, 6.** Biçim değiştirmeden bugünkü oyunları iyileştirir. Sonra 4 → 5 → 7 → 8. Fizik (9) ayrı koldan yürüyebilir, çünkü arayüz değişmez.

---

## 3. Ajanlar neden başarır, neden takılır?

### 3.1 Kanıt

**UnityBench-Mini3D** ([arXiv 2610.35980](https://arxiv.org/abs/2610.35980), Ekim 2026, okundu). 77 görev, 21 model, 9 ajan kabuğu, 1.178 motor içi sınama:

- Geçme oranı kolayda %80,9, zorda %35,2, toplam %57,7.
- **En zayıf dal sahne kurma: %44,3.** Fizik %63,4, editör araçları %65,4.
- Derleme hatası bütün koşuların yalnız %2,27'si. "Asıl darboğaz derlenen kod değil, uzamsal ilişkileri doğru tutarlı sahne kurmak."
- Güçlü ajanların baş hatası **yer ve ölçü yanlışı** (hataların %34-37'si). Zayıf ajanlar işi yarım bırakıyor.
- Motora özel araçlar kaldırılınca puan 2,0-7,4 puan düştü.
- Ajanı fareyle editör kullanmaya zorlamak işe yaramadı: en iyi sonuç kolayda %38,5, zorda %9,4.
- Görüntü girişini kapatmak puanı düşürmedi (+1,0 ile +1,9). Yazarların yorumu: model görüntüden kesin konum çıkaramıyor.

**GameDevBench** ([arXiv 2602.11103](https://arxiv.org/abs/2602.11103), okundu; Godot görevleri): en iyi sonuç %53,8. Görüntü ve video geri bildirimi GPT-5.4'ü %41,1'den %52,0'a, Sonnet 4.5'i %28,8'den %34,8'e çıkardı. Tek başına ekran görüntüsü az, **video daha çok** yardım etti. Arayüz işleri en zayıf dal (%32,0).

**GameAnything** ([arXiv 2611.29238](https://arxiv.org/abs/2611.29238), okundu; [kod](https://github.com/AetherLabsAI/GameAnything) Apache-2.0, 6 Aralık 2026): yapan ajan ile oynayıp eleştiren ajan ayrı. Bir düzeltme turu sekiz düzenin hepsinde puanı artırdı; seçilen ajanlarda üç tur yapım puanını 7,6-14,8 artırdı. Davranış değişiklikleri görünüş değişikliğine göre çok daha sık başka yeri bozuyor (%14,3'e karşı %2,1).

İki çalışma görüntü konusunda ayrışıyor. Benim okumam [öneri]: **sayı önce, resim sonra.** Konum, boşluk ve ulaşılabilirlik sayı olarak; renk, stil ve hareket kare dizisi olarak verilmeli.

### 3.2 Var olan araçlar

| Araç | Lisans, etkinlik | Alınacak ders |
|---|---|---|
| [playcanvas/editor-mcp-server](https://github.com/playcanvas/editor-mcp-server) | MIT, 15.12.2026 | En yakın örnek. Şemaya uyan toplu düzenleme, geri al, `launch → girdi → kare → günlük → canlı durum`. 130 araç ≈ 43.000 belirteç: **bu kadar çok araç açma**. Araç açıklamalarındaki "ne zaman kullanma" satırı örnek alınmalı |
| [Roblox Studio MCP](https://create.roblox.com/docs/studio/mcp) | Kapalı ürün; eski [Rust deposu](https://github.com/Roblox/studio-rust-mcp-server) MIT, arşivli | `search_game_tree` (süzgeçli, derinlik sınırlı), `inspect_instance`, `character_navigation`, konum verilen `screen_capture`, gerektiğinde video, ayrı oynama ajanı |
| [Roblox Assistant](https://about.roblox.com/newsroom/2026/04/roblox-studio-going-agentic) | Kapalı | Düzenlenebilir plan → yap → plana göre oyna ve denetle; nitelikli prosedürel modeller (raf sayısı gibi) |
| [Defold: AI agents](https://defold.com/manuals/ai-agents/) | Defold Lisansı; yalnız fikir | Araçları yetkiye göre ayır: oku, doğrula, değiştir, ayrıcalıklı. Her değiştiren işlem yapılı sonuç döndürsün |
| [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp) | MIT, 24.12.2026 | Araç grupları: temel küme açık, ötekiler istenince |
| [hi-godot/godot-ai](https://github.com/hi-godot/godot-ai) | MIT, 24.12.2026 | Çalışan editöre bağlanma, sahne ağacı, sınama koşma |
| [Coding-Solo/godot-mcp](https://github.com/Coding-Solo/godot-mcp) | MIT, 16.04.2026 | Çalıştır, hata çıktısını oku; basit ama yetersiz geri bildirim |
| [htdt/godogen](https://github.com/htdt/godogen) | MIT, 21.11.2026 | Yazarı adım adım yönetimi bıraktı: modeller iyileşince uzun yönergeler gereksizleşmiş. Kalan değer: çizimsiz kayıt ve **hata vermeden bozulan tuzakların listesi** |
| [ramenvr/autopilot](https://github.com/ramenvr/autopilot) | Apache-2.0, 22.12.2026 | Oyunu öğrenerek oynayan sınayıcı; Unreal, Unity, Godot, Roblox. Bizde fikir |
| [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) (eski blender-mcp) | **GPL-3.0**, 21.12.2026 | Yalnız fikir: çok açılı bakış, tel kafes ve animasyon şeridi görünümü. **Kod alma** |
| Rosebud | Kapalı | İncelemelerde övgü: tarayıcıda anında oynanır. Yakınma: karmaşık oyunda zayıf denetim, mağazaya paket çıkmaması [ikincil, bir kısmı rakip yazısı] |
| Bezi | Kapalı, yalnız Unity | Proje dizini, fark gösterip onaylatma, geri dönme. Yakınma: kredi tüketimi öngörülemiyor [ikincil] |

Rosebud karşısındaki gerçek üstünlüğümüz elde: kaynak kullanıcıda ve Android/Linux paketi var. Windows paketinin gerçek Windows'ta sınanmamış olması bu yüzden önemli bir açık.

### 3.3 Bizde ne eksik?

Bugün `ai/mcp.mjs` 12 araç, `denetle`, `dene`, `vitrin`, `fizik` sunuyor. Araç sayısı doğru. `denetle` harita sınırı, eksik varlık ve sözdizimi yakalıyor; **nesnelerin birbirine ve zemine göre durumunu ölçmüyor** (kod okundu).

**Yerleşim ölçümü (1).** Her nesne için, pişmiş ağ ve çarpışma şekliyle:

| Ölçüm | Yöntem | Başlangıç eşiği [öneri] |
|---|---|---|
| Havada | Taban köşelerinden aşağı ışın, en küçük boşluk | > 2 cm uyarı, > 5 cm hata |
| Kısmen havada | Tabanın desteklenen payı | < %60 uyarı |
| Fazla gömülü | Zemin altında kalan hacim | > %25 uyarı (kaya, direk hariç) |
| İç içe | Yönlü kutu, sonra dışbükey parça | > 3 cm derinlik |
| Eğim uyumsuz | Taban düzlemi ile zemin normali | > 8° |
| Ölçek yanlış | Modelin gerçek boy aralığı (kapı 1,9-2,3 m) | Aralık dışı |
| Ulaşılmaz | Başlangıçtan yol ağında arama | Hedefe yol yok → hata |
| Kapı dar | Karakter kapsülünü geçir | Geçmiyor → hata |
| Malzeme şüpheli | Metal payı yüksek ama adı ahşap/beton; pürüz < 0,1 | Uyarı |

`"havada": true` gibi açık istisna olmalı (lamba, köprü), yoksa uyarı gürültüsü değerini öldürür. Çıktı yalnız hata değil, **uygulanabilir düzeltme** taşısın:

```json
{"id":"sandik_3","sorun":"havada","bosluk":0.31,"duzelt":{"z":-0.31},"yer":[12.4,3.1]}
```

Aynı fikir silah tutuşu için: parmak kemiklerinin silah yüzeyine işaretli uzaklığı (`kavra.js` yanına). Hedef her parmakta -3 ile +4 mm; değer sınamada saklansın.

**Neden resme bakan model yetmez?** [VideoGameQA-Bench](https://arxiv.org/abs/2505.15952) (okundu): modeller görüntüde hatayı en çok %82,8 doğrulukla buluyor; ama **beden duruşu ve ince iç içe geçmede hepsi zorlanıyor**. Örnekleri arasında elmaya giren parmaklar var. Bu, tam bizim sorunumuz.

**Kare yaprağı (3).** Tek resimde: oyuncu gözü, iki yan, kuş bakışı; kuş bakışında 5 m ızgara ve nesne adları. Hareket için 8 kare yan yana, altında zaman ve hız. Video çözemeyen modeller de okuyabilir.

**Yapıcı ile sınayıcıyı ayır.** Rehbere tek kural: "oyunu bitirmeden önce, kodu görmemiş ikinci bir ajan yalnız `gametor_dene` ile oynasın." Bulgular kaynak değiştirmeden rapor edilir.

---

## 4. Öteki motorlardan ne öğreniriz?

| Proje | Lisans, etkinlik | Ruhu kopyalanacak | Yakınma ya da ders |
|---|---|---|---|
| [Godot](https://github.com/godotengine/godot) 4.8 | MIT, 22.12.2026 | Metin sahne, sahne içinde sahne, [görünürlük aralığı](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html) ve noktalı (dither) geçiş, [kapanma elemesi](https://docs.godotengine.org/en/stable/tutorials/3d/occlusion_culling.html) | En çok oy alan açık istekler dilin eksikleri; ayrıca kalabalık yönetimi ([#2380](https://github.com/godotengine/godot-proposals/issues/2380), 374 oy). Kendi yazılarında büyük dünyalar için en önemli eksik **akıtma** [[yazı](https://godotengine.org/article/whats-missing-in-godot-for-aaa/), eski, ikincil] |
| [Terrain3D](https://github.com/TokisanGames/Terrain3D) | MIT, 14.12.2026 | Bölgeli arazi, 10 ayrıntı düzeyi, delik, renk ve ıslaklık boyama, tekrar kırma | Fırça listesi doğrudan örnek |
| [Open World Database](https://github.com/DigitallyTailored/Godot-Open-World-Database) | MIT, 01.12.2026 | Nesneyi **boyuna göre** farklı parça boyutuna koy (8/16/64 m); karede süre sınırıyla yükle | Kendi uyarısı: yükle/boşalt düğüm silebilir. Kaydı ayrı tut |
| [PlayCanvas motoru](https://github.com/playcanvas/engine) | MIT, 24.12.2026 | Dünya ızgarasında [kümelenmiş ışık](https://developer.playcanvas.com/user-manual/graphics/lighting/clustered-lighting/), gizmo kodu, SSAO/TAA GLSL | Düşük telefon için 100-200 çizim hedefi [[rehber](https://developer.playcanvas.com/user-manual/optimization/guidelines/)] |
| [PlayCanvas editörü](https://github.com/playcanvas/editor) | MIT, 23.12.2026 | Yalnız ön yüz açık; hesap olmadan yerelde açılıyor. Script niteliği = editörde alan | İstekler: [telefona uygun olsun](https://github.com/playcanvas/editor/issues/67), tablet, kilitleme, tek nesneyi geri alma |
| [Babylon.js](https://github.com/BabylonJS/Babylon.js) 9 | Apache-2.0, 24.12.2026 | Kare çizgesi (geçiş girdisini/çıktısını bildirir), WebGL2'de kümelenmiş ışık, denetçi | Tam motor ağır; [Babylon-Lite](https://github.com/BabylonJS/Babylon-Lite) ayrıca başladı |
| [three.js](https://github.com/mrdoob/three.js) çevresi | MIT, 24.12.2026 | Efekt ve üreteç örnekleri okunacak kaynak | Yeni efektlerin çoğu TSL ile yazılmış; GLSL'e elle taşınır |
| [Bevy](https://github.com/bevyengine/bevy) 0.20 | MIT/Apache-2.0, 24.12.2026 | Sahne yazımı (BSN), çocuklar doğunca "hazır" olayı | En çok oy alan açık istek hâlâ [**editör**](https://github.com/bevyengine/bevy/issues/85) (255) |
| [Luanti](https://github.com/luanti-org/luanti) | Kod LGPL, içerik karışık: **yalnız fikir** | Oyunu eklenti olarak kurma, komşudan üretilen dünya, parça kaydı | İstekler: ayrı boyutlar, oyun kolu, renkli ışık |
| [Wicked Engine](https://github.com/turanszkij/WickedEngine) | MIT, 24.12.2026 | Tek programda editör + betik + belgeler | Masaüstü odaklı; telefon bütçesine uymaz |
| [O3DE](https://github.com/o3de/o3de) | Apache-2.0 / MIT, 24.12.2026 | [Kalıp üzerine yazma](https://docs.o3de.org/docs/learning-guide/tutorials/entities-and-prefabs/override-a-prefab/): değişiklik örneği içeren kalıpta saklanır | Çok büyük; belgelerinde boş sayfa var |
| [Defold](https://github.com/defold/defold) | Defold Lisansı (OSI dışı): **yalnız fikir** | [Cihazda canlı yenileme](https://defold.com/manuals/hot-reload/), koleksiyon vekili ile dünya yükleme | `init` yenilemede çağrılmaz; durum koruma kuralı açık yazılmalı |

### 4.1 Sahne dosyası önerisi

```json
{ "surum": 1,
  "kalip": { "nobet": { "parca": [ {"model":"kum_torbasi","yer":[0,0],"otur":"zemin"},
                                   {"model":"sandik","ustunde":"kum_torbasi","kay":[0.4,0]} ],
                        "nitelik": {"sayi": 3} } },
  "nesne": [ {"id":"nobet_kuzey","kalip":"nobet","yer":[24,40],"yon":90,"degis":{"sandik.renk":"#6b5a3a"}} ],
  "bolge": [ {"id":"devriye_a","cokgen":[[0,0],[20,0],[20,15]],"anlam":"devriye"} ] }
```

- Kimlik kalıcı ve insanca okunur. Ajan "nobet_kuzey" der, dizin numarası demez.
- Yükseklik yazılmaz; `otur`, `ustunde`, `yasli` ilişkisi yazılır, kot hesaplanır. Bu, 3.1'deki baş hatayı kaynağında keser.
- `blender/maps.py` kalır: Python isterse bu dosyayı üretir. Eski beş oyun `surum` yoksa eski yoldan yürür.
- Tek sıralama, satır başına tek nesne: git farkı okunur, iki ajan çakışmaz.
- Işık pişmesi yalnız değişen parçanın karma değerine bağlı olmalı; aksi hâlde editör kullanılmaz.

### 4.2 Yenileme ve profil

- **Üç hız:** kod < 1 sn (var), yerleşim ve malzeme < 2 sn (kaba ışık), tam pişme arkada. İlk pişme README'ye göre 8 iş parçacığında 11 dakika; yeni kullanıcının kaybolacağı yer burası.
- Ortak varlıkların pişmiş paketi sürüm dosyası olarak yayımlanmalı ki ilk oyun hemen açılsın. Yayım kullanıcının onayını ister.
- Durum koruma: yenilemede `start` çağrılmaz; oyun `sakla()/yukle()` verirse durum taşınır, vermezse yeniden başlar.

---

## 5. Tarayıcı içi editör

### 5.1 Karar

`?duzenle` ile aynı çizici, aynı sahne, aynı harita. "Oyna" kipi değiştirir, sayfa yüklemez. Yalnız `gametor sun` altında yazabilir; paketlenmiş oyunda bulunmaz.

**PlayCanvas editörünü olduğu gibi alma:** MIT olsa da kaynak klasörü 15 MB, sahne biçimi ve varlık hattı PlayCanvas'a bağlı, dokunmatikte eksik. Parça ve etkileşim fikri alınmalı.

### 5.2 Parmakla kullanım [öneri]

- Bir parmak döndür, iki parmak kaydır ve yaklaş, dokun seç, basılı tut menü.
- Seçilince üç büyük düğme: **taşı** (parmağın altında zemine oturarak kayar), **döndür** (15° adım), **boy**. Ekseni ok gizmo masaüstünde açılır.
- Varsayılan taşıma hep yere ve komşuya oturur; serbest yükseklik ayrı düğme. Dokunma hedefi en az 44 px.
- Fırça: yarıçap, güç, tür. Yükseklik değişince üstündeki nesneler yeniden oturur; navigasyon ve gölge yalnız o parçada yenilenir.
- Malzeme küresi gerçek harita ışığında görünür; `vitrin` altyapısı hazır.
- Her işlem `{ileri, geri}` kaydı; MCP de aynı kaydı kullanır. Kullanıcı ajanın yaptığını tek tuşla geri alabilir.
- "Ajana söyle" kutusu seçili nesne kimliğini ve kareyi yazıya ekler. Editörün en ayırt edici özelliği bu olur.

### 5.3 Kütüphaneler

| Gerek | Aday | Lisans, etkinlik | Karar |
|---|---|---|---|
| Gizmo | [PlayCanvas `extras/gizmo`](https://github.com/playcanvas/engine/tree/main/src/extras/gizmo), three.js `TransformControls` | MIT | Matematiği okuyup kendimiz yaz; ikisi de kendi motoruna bağlı |
| Özellik paneli | [Tweakpane](https://github.com/cocopon/tweakpane) 4.0.5 | MIT, 15.03.2026 | Al, yalnız geliştirme sürümünde |
| Yedek panel | [lil-gui](https://github.com/georgealways/lil-gui) 0.21 | MIT, 12.10.2025 | Tweakpane ağır gelirse |
| Tam arayüz takımı | [PCUI](https://github.com/playcanvas/pcui) 6.2, [observer](https://github.com/playcanvas/observer) | MIT, Kasım 2026 | Alma; geri alma fikrine bak |
| Kod düzenleyici | CodeMirror 6 (`@codemirror/view` 6.44.5) | MIT (npm) | 2. aşama; Monaco telefonda ağır |
| Grafik | [uPlot](https://github.com/leeoniya/uPlot) | MIT, 23.12.2026 | Profil ekranı için |
| Seçim, ışın, fırça | [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) | MIT, 16.12.2026 | Fikir; three'ye bağlı |
| Ağ sadeleştirme | [meshoptimizer](https://github.com/zeux/meshoptimizer) 1.3 | MIT, 23.12.2026 | Al: ayrıntı düzeyi ve sıkıştırma |
| Yol ağı, çok katlı iç mekân | [navcat](https://github.com/isaac-mason/navcat) 0.5 (saf JS) ya da [recast-navigation-js](https://github.com/isaac-mason/recast-navigation-js) 0.44 | MIT, Aralık / Ekim 2026 | Tek yükseklik katmanı aşılınca navcat'i dene |
| Oyma, birleştirme | [Manifold](https://github.com/elalish/manifold) 4.0 | Apache-2.0, 24.12.2026 | Kapı/pencere açmak ve kırma için; önce Blender yeter |
| glTF işleme | [glTF-Transform](https://github.com/donmccurdy/glTF-Transform) 4.5 | MIT, 18.12.2026 | Al: içe alma hattı |

`three-pinata` ve `triplex` için GitHub'da lisans dosyası bulunamadı: **kullanma**.

---

## 6. Fizik

### 6.1 Ölçüm [ölçüldü]

[js-physics-benchmarks](https://github.com/isaac-mason/js-physics-benchmarks) (MIT) sahnelerine `motor/js/physics.js` için bir uyarlayıcı yazdım. i7-9700F, Node 26, tek iş parçacığı, 1/60 sn adım. Orta değer, ms/adım:

| Sahne | GameTor | crashcat 0.0.5 (saf JS) | box3d.js 0.1.1 | Jolt 1.1.0 | Rapier 0.20 |
|---|---|---|---|---|---|
| Kutu yağmuru, 200 | 5,6 | 2,0 | 0,57 | 0,62 | 0,56 |
| Piramit, 287 | **116** | 6,8 | 2,6 | 1,9 | 3,3 |
| Uyuyan yığın, 603 | **24** | 2,0 | 0,48 | 0,20 | 0,62 |
| Karışık yığın, 30 (kendi sahnem) | 0,58 | 0,18 | 0,04 | 0,07 | 0,05 |
| Karışık yığın, 60 | 1,4 | 0,47 | 0,12 | 0,16 | 0,08 |
| Karışık yığın, 120 | 2,7 | 0,87 | 0,18 | 0,33 | 0,22 |
| Karışık yığın, 250 | 9,3 | 2,4 | 0,49 | 0,92 | 0,42 |

Sınırlar: ölçüm sırasında makinede başka işler vardı (yük 6-20); küçük farkları değil **katları** okuyun. Çözücü doğrulukları eşitlenmedi. Rakiplerde SIMD açık; Jolt sahnesi kıyas deposunun kendi SIMD derlemesi, npm'deki tek iş parçacıklı paket farklı olabilir. **Telefon ve WebView ölçülmedi.**

Piramitte 287 cisim 6.700-8.300 temas üretiyor. Süre dökümü: çöp toplama %25, `step` %16, `solve` %15. Yani tek satırlık bir düzeltme yok; nesne ayırmayı bitirmek bile en iyi ihtimalle birkaç on puan kazandırır.

### 6.2 Boyut ve kapsam

Boyut npm paketlerinden ölçüldü (sıkıştırılmış, JS + WASM):

| | Boyut (gzip) | Açılış (Node) | Var | Yok ya da risk |
|---|---|---|---|---|
| Bizimki | 12,6 KB (küçültülmemiş kaynak) | 0 | Suda yüzme, patlama, kopan eklem | Sürekli çarpışma, içbükey gövde, hız |
| [Jolt](https://github.com/jrouwe/JoltPhysics.js) 1.1.2, MIT, 23.12.2026 | ~0,88 MB | 119 ms | Araç, motosiklet, ragdoll, yumuşak cisim, yüzdürme, yükseklik alanı, sanal karakter, durum kaydı | Bellek elle bırakılır (`destroy`, `Release`) |
| [box3d](https://github.com/erincatto/box3d) 0.1.0 + [box3d.js](https://github.com/isaac-mason/box3d.js) 0.1.1, MIT | ~0,34 MB | 90 ms | Tekerlek eklemi, yükseklik alanı, sürekli çarpışma, karakter taşıyıcı | Motor yalnız 64 bit masaüstünü resmen destekliyor; bağlayıcı tek kişinin, son sürüm Ağustos 2026; kumaş ve yüzdürme yok; [açık çökme](https://github.com/erincatto/box3d/issues/263) |
| [Rapier](https://github.com/dimforge/rapier) 0.21, Apache-2.0, 01.11.2026 | ~1,2 MB | ölçülmedi | Olgun, belgeli | En büyük paket; `rapier.js` deposu arşivlendi, ana depoya taşındı |
| [crashcat](https://github.com/isaac-mason/crashcat) 0.0.6, MIT, 24.12.2026 | ~46 KB (depo ölçümü, 0.0.5) | 27 ms | Saf JS, araç, ragdoll örneği, sürekli çarpışma | Çok yeni; bizden 3-17 kat hızlı, WASM'dan yavaş |

### 6.3 Karar [öneri]

1. `Physics` API'si, olayları ve `gametor_fizik` aynı kalsın. Arkasına `cozucu: 'yerli' | 'jolt'` girsin.
2. **Jolt**, çünkü ragdoll, kumaş, yüzdürme, araç ve yükseklik alanı tek pakette; [Horizon Forbidden West'te ve Godot'da kullanılıyor](https://github.com/jrouwe/JoltPhysics).
3. `Character` ve `Vehicle` kendi kodumuzda kalsın. Oynanış hissi orada, sahneleri az cisimli.
4. Geçiş kapısı: orta sınıf bir Android telefonda 120 uyanık cisim + 2 ragdoll + 1 araç, fizik ≤ 4 ms ve açılış ≤ 300 ms. Geçmezse box3d.js, o da geçmezse crashcat ölçülür.
5. Kapı aşılana kadar yerli çözücüde uyanık cisim sınırını 60'ta tut (rehberdeki değer doğru görünüyor).
6. Kendi çözücümüze yeni özellik ekleme. Yalnız hata düzelt.

**Kapsam:** ragdoll için eklem başına açı sınırı ve kas; kırma için Blender'da önceden bölünmüş 8-20 parça, vurulunca gövdeyle değiştir, 6 sn sonra uyut ya da sil; kumaş önce gölgelendiricide; yüzme için bizdeki yaklaşım yeterli.

**İş parçacığı:** Android WebView'da `SharedArrayBuffer` MDN verisine göre yok [okundu]; Ekim 2026'da izin listesi geldiği iddiası tek ikincil kaynakta. Çok iş parçacıklı WASM'a güvenme. SIMD ise Chrome 91'den beri var ([MDN verisi](https://github.com/mdn/browser-compat-data)).

---

## 7. WebGPU

- MDN uyumluluk verisi Android Chrome için 121 yazıyor, WebView'ı da onun aynası sayıyor [okundu].
- OpenGL ES 3.1 üstünde uyum kipi [Chrome 146](https://developer.chrome.com/blog/new-in-webgpu-146) ile geldi. [Yayım bildirimi](https://groups.google.com/a/chromium.org/g/blink-dev/c/N3RlLGCOTJ4) WebView 146'yı da sayıyor [ikincil].
- [Chrome 157-160 notları](https://developer.chrome.com/blog/new-in-webgpu-157-160) (15 Aralık 2026, okundu): uygulama WebView'da web grafiğini kapatabiliyor; **varsayılan açık**. Kapatma WebGL'i de kapatıyor.
- Masaüstü Linux'ta destek hâlâ parçalı: MDN Intel Gen12+ diyor, NVIDIA 147-148'de eklenmiş. AMD Linux için kanıt bulmadım.

**Karar:** şimdi yazma. Kazanç (hesaplama ile eleme, GPU parçacık, kümelenmiş ışık) gerçek, ama ikinci çizici her efekti iki kez yazdırır. Bugünden yapılacak iki ucuz iş: geçişleri "girdi, çıktı, durum" tablosu olarak yaz; `gl.*` çağrılarını `gl.js` ve `renderer.js` dışına çıkarma. `navigator.gpu` varlığını `report()` içine ekle. Yeniden bakma koşulu: hedef telefonların en az %80'inde ölçülmüş destek **ve** CPU'da çizim hazırlığının darboğaz olması.

---

## 8. Telefonda görüntü: bedel ve kazanç

### 8.1 Bugünkü durum (kod okundu)

Var: pişmiş ışık haritası, 2 yansıma sondası karışımı, GGX, tek dinamik gölge (7 m, 1024), 12 küre temas karartması, MSAA 0/2/4, FXAA, bloom, alan derinliği, otomatik pozlama, dip karartması, yükseklikle zemin karışımı. Taban iyi.

Baktığım bir karakol deneme karesinde (`/tmp/kr/r0.png`, başka bir çalışmanın geçici çıktısı; son hâli olmayabilir) göze çarpanlar şunlardı: sandık gölgesinden kopuk ve havada, sağdaki yapı ayna gibi metal, duvarlar düz ve lekesiz, kum torbaları iç içe. **Bunların üçü çizici değil, yerleşim ve malzeme sorunu.**

### 8.2 Sıralama

Bedeller tahmindir; `EXT_disjoint_timer_query_webgl2` ile cihazda ölçülmeden katmana girmemeli.

| Teknik | Görünür kazanç | Bedel | Karar |
|---|---|---|---|
| Yerleşim + malzeme denetimi | Çok yüksek | 0 ms | İlk |
| 2-3 gölge kademesi, uzak kademe seyrek | Çok yüksek (açık alan) | Orta | Yap; ayrıntı `gok-hava-su.md` 3.5 |
| Çıkartma | Yüksek | Düşük-orta | Ağ çıkartması + haritaya pişen leke. Nesne başına en çok 8: [Godot telefon çizicisi](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) de böyle sınırlıyor |
| Tekrar kırma + ayrıntı normali | Yüksek | +1-3 doku okuma, yalnız yakında | Yap |
| Temas karartması | Yüksek | Var | Küreyi kutu/kapsüle genişlet; ayak ve sandık için |
| MSAA 2×/4× | Yüksek | Karo tabanlı GPU'da düşük: [Meta](https://developers.meta.com/horizon/documentation/native/android/gpu-improved-algorithms/) "çok ucuz" diyor | Koru |
| Ton eğrisi | Orta | ~0 | Bugünkü ACES yaklaşımı doygun ışığı sarartıyor olabilir; [shaders-tone-map](https://github.com/dmnsgn/shaders-tone-map) (MIT, 10.12.2026) ile yan yana dene |
| Hareketliler için sonda ızgarası | Orta | Düşük | Yap; karakter gölgeye girince kararır |
| Kümelenmiş ışık | Gece ve korkuda yüksek | Orta | Dünya ızgarası, hücrede 4-8 ışık, **varsayılan gölgesiz**. PlayCanvas'ta Android çizim hataları ve sürüm gerilemesi bildirilmiş [ikincil] |
| SSAO/GTAO | Orta; pişmiş ışık çoğunu zaten veriyor | Derinlik çözümü + 2-3 geçiş | Yalnız yüksek katman, yarım çözünürlük, ölçülürse. [n8ao](https://github.com/N8python/n8ao) (CC0, 17.12.2026) yarım çözünürlükte 2-4 kat kazanç bildiriyor; [XeGTAO](https://github.com/GameTechDev/XeGTAO) (MIT) arşivli |
| Ekran uzayı temas gölgesi | Orta, titrer | Orta | Küre/kapsül yeter; sonra |
| SMAA | Düşük (MSAA varken) | 3 geçiş | Yalnız MSAA'sız katmanda. [Lisansı](https://github.com/iryoku/smaa) MIT benzeri izinli |
| TAA | Durağanda yüksek | Hız tamponu, hayalet, bulanıklık. [Arm](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/temporal-anti-aliasing): eski Mali-T880'de 720p için ~2,4 ms [ikincil özet] | Yapma. Bitkide MSAA + alfa kapsamı dene |
| Ekran uzayı yansıma, gerçek zamanlı küresel ışık | Orta | Yüksek | Telefonda yapma |

Hacimsel sis, gök ve su için öteki rapor geçerlidir.

---

## 9. Otomatik görüntü kalitesi sınaması

Dört kat; alt kat geçmeden üst kat koşmasın:

1. **Geometri (kesin):** 3.3'teki ölçümler. Hata sayısı artarsa kaldı.
2. **Kare sağlığı (kesin):** siyah/tek renk oranı, NaN, patlamış piksel payı, ortalama parlaklık aralığı, eksik doku rengi, çizim çağrısı ve üçgen bütçesi. Ayrıca kamera duvarın içinde mi.
3. **Gerileme:** harita başına 6-10 sabit kamera, sabit saat, tohum ve hava; `kalite=low` ve `high`.
   - [pixelmatch](https://github.com/mapbox/pixelmatch) 8.0 (ISC, bağımlılıksız, 24.11.2026): kenar yumuşatmasını ayırır, CI için.
   - [FLIP](https://github.com/NVlabs/flip) (BSD-3, 09.12.2026, `pip install flip-evaluator`): algısal fark haritası; onay ekranında.
   - Aynı GPU sürücüsünde karşılaştır. SwiftShader ile RADV karelerini karıştırma.
   - Karşılaştırmadan önce titreşim, gren ve zamanı kapat (`final.frag` greni zamana bağlı).
   - Kasıtlı değişiklik `gametor kare-onayla` ile yeni temel olur; ajan kendi başına onaylamasın.
4. **Bakan model:** yalnız ilk üçünden geçen kare için. Tek kareye "güzel mi" diye sorma; **önceki kareyle yan yana**, kapalı sorularla sor (yüzen nesne, eksik gölge, tekrar eden doku). [RESP](https://arxiv.org/abs/2604.11082) aynı videodan başvuru karesi vermenin saptamayı güçlendirdiğini bildiriyor [okundu, özet]. Ama VideoGameQA-Bench görsel gerileme sınamasını modeller için en zor işlerden biri sayıyor: sonuç kapı değil, öneri olsun.

`pipeline/compare.py` oyunu Cycles başvurusuyla zaten karşılaştırıyor. Bu değerli; çıktısını yalnız yazdırmak yerine eşikli sınamaya bağla.

Oynanış için: her tür şablonu "botla başından sonuna" senaryosu taşısın (`pilot.js` var). Ölçüt: süre, takılma (5 sn < 0,5 m), düşme, p95 kare süresi, bellek artışı.

---

## 10. Yapay zekâ ile 3B model

Bu makine: i7-9700F, 31 GB bellek, RX 590 8 GB (RADV, Vulkan 1.4), ana diskte **9,9 GB boş**. AMD, Polaris'i ROCm 4.5'te bıraktı [ikincil]; gerçekçi yol Vulkan ya da CPU. **Hiçbirini kurup denemedim.**

| Model | Lisans | Burada koşar mı? |
|---|---|---|
| [TRELLIS.2-4B](https://github.com/microsoft/TRELLIS.2) | MIT (kod ve ağırlık) | Resmî sürüm hayır: NVIDIA, en az 24 GB |
| [trellis.cpp](https://github.com/pwilkin/trellis.cpp) (TRELLIS.2, GGML) | Kod MIT, 14.12.2026; hazır GGUF "other"; DINOv3 parçası Meta'nın kendi lisansında | **Tek gerçekçi aday.** Vulkan ve CPU var. q4 ~6 GB, q8 ~9,5 GB indirme. 512 çözünürlükte Apple M5'te 5,6 GB bellek bildirilmiş; 1024 için 16 GB kart. Polaris'te kanıt yok; benzer AMD kartta (RX 6600 XT) [çökme kaydı](https://github.com/pwilkin/trellis.cpp/issues/50) var (kapalı) |
| [TripoSR](https://github.com/VAST-AI-Research/TripoSR) | MIT | Belki CPU ile: ~6 GB VRAM yazıyor, CPU yolu [doğrulanmadı]. Ayrıntısı düşük, uzak eşya için |
| [TripoSG](https://github.com/VAST-AI-Research/TripoSG) | MIT; örnekteki RMBG-1.4 arka plan silici **ticari değil** | CUDA, en az 8 GB yazıyor. Burada beklenmez |
| [UniRig](https://github.com/VAST-AI-Research/UniRig) (iskelet) | MIT | CUDA, en az 8 GB |
| [Hunyuan3D-2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) | Tencent topluluk lisansı: **AB, Birleşik Krallık ve Güney Kore dışarıda** | Önerme: oyunu dünyaya dağıtacak kullanıcı için tuzak |
| [Stable Fast 3D](https://github.com/Stability-AI/stable-fast-3d), [SAM 3D](https://github.com/facebookresearch/sam-3d-objects) | Kendi lisansları; Stability'de ticari kullanım sınırlı | Motora bağlama |
| [Roblox Cube](https://github.com/Roblox/cube) | **Yalnız araştırma** | Kullanma |
| [Meshy](https://docs.meshy.ai/en/webapp/pricing) (bulut) | Ücretsiz: CC BY 4.0, atıf ister. Ücretli: ticari | Kullanıcının kendi hesabı; `al` lisans alanı zorunlu |
| Tripo (bulut) | Ücretsiz çıktı için kaynaklar çelişiyor [ikincil] | Ücretli değilse ticari sayma |

**Öneri:** varsayılan yol CC0 kitaplık (Poly Haven zaten bağlı) + kendi prosedürel üreticilerimiz olsun. Üretilmiş model yalnız eksik kalan eşya için ve `al` hattından (sadeleştirme, yeniden pişirme, ölçek denetimi) geçerek girsin. `gametor_al` lisansı zorunlu tutuyor; buna **ticari kullanım, atıf metni, bölge kısıtı** alanları ve pakette otomatik `ATIFLAR.txt` ekle.

---

## 11. Tür tür: "bitti" demek için ne eksik?

| Tür | Bugün | Bitirmek için gereken |
|---|---|---|
| FPS | Silah, düşman zekâsı, ragdoll gelişiyor | Yerleşim denetimi, çıkartma, dalga/görev kalıbı, tutuş ölçümü |
| Açık dünya | ~100-150 m harita | Akıtma, gölge kademesi, sahne dosyası, bölge ve görev; en büyük iş |
| Platform | Güçlü | Şablon + editör; **ilk vitrin türü bu olmalı** |
| Yarış | Araç var | Pist çizgisi aracı, tur ve rakip, hayalet kayıt |
| Korku | Gece, sis, fener var | Çok katlı iç mekân, kümelenmiş ışık, ses engeli |
| Roblox benzeri | Yok | Parça tabanlı kalıp + kurallar. Çevrim içi oyun **ayrı proje**; [Colyseus](https://github.com/colyseus/colyseus) (MIT, 12.12.2026) ileride bakılır |
| Minecraft benzeri | Yok | Ayrı ağ üretici (16³ parça, yüz birleştirme), köşe ışığı, kayıt. Pişmiş ışık hattına zorlanmamalı |

---

## 12. Ne yapılmamalı

- Motoru three.js, Babylon ya da PlayCanvas üstüne taşımak. Pişmiş ışık ve küçük paket üstünlüğü kaybolur.
- Ajana fareyle kullanacağı editör vermek. Ajan için metin ve MCP, insan için editör; ikisi aynı veri.
- MCP araçlarını 100'e çıkarmak. Yaklaşık 20'de tut, gerisini `gametor_rehber` konularına koy.
- Görsel düğümle programlama. Ajan kodu iyi yazıyor; emek yerleşime gitsin.
- Kendi fizik çözücümüzü Jolt'a yetiştirmeye çalışmak.
- WebGPU çiziciyi, TAA'yı ve ekran uzayı yansımayı şimdi yazmak.
- GPL, AGPL, LGPL, "yalnız araştırma", bölge kısıtlı ya da lisanssız kodu motora almak: mcp-for-blender, Luanti, Roblox Cube, Hunyuan3D, three-pinata, triplex.
- "Resme baktım, iyi" demeyi kabul etmek. Her iddianın yanında sayı olmalı.
- Yedi türü aynı anda açmak. Platform ve FPS'i sonuna kadar bitir, sonra genişlet.

## 13. Riskler

1. **Dağılma.** Dört araştırma birlikte çok büyük bir liste veriyor. Panzehir: her sürüm bir oyunu baştan sona bitirsin.
2. **Sahne biçimi geçişi** beş oyunu bozabilir. `surum` alanı, eski yol ve görsel gerileme sınaması (10) önce gelmeli.
3. **Telefon verisi az.** README'ye göre yalnız tek üst düzey telefon ölçülmüş. Fizik ve efekt kararları orta sınıf cihaz olmadan kesinleşmez.
4. **Jolt bellek yönetimi.** Bırakılmayan nesne sızar; uyarlayıcı sahipliği tek yerde tutmalı, sınama 100 kez kur-boz yapmalı.
5. **Yanlış alarm.** Yerleşim denetimi çok uyarırsa ajan görmezden gelir. İstisna ve eşikler beş örnek oyunda ayarlanmalı.
6. **Pişme süresi** editörün hissini öldürebilir; kaba ışık önizlemesi olmadan editöre başlanmamalı.
7. **Lisans zinciri.** Modelin MIT olması içindeki yardımcı ağları kapsamıyor (DINOv3, RMBG).

## 14. Açık kalanlar

- Fizik, WASM açılışı ve hiçbir efekt **telefonda ölçülmedi**.
- trellis.cpp ve TripoSR bu makinede denenmedi (disk alanı dar).
- Jolt'un JS derlemesinde cihazlar arası aynı sonuç: C++ tarafı belirlenimli diyor, npm paketi için doğrulanmadı.
- Rosebud, Bezi ve Tripo bilgileri büyük ölçüde ikincil. Bezi ve Rosebud ürünleri kullanılmadı.
- Android WebView'da WebGPU'nun gerçek cihazlardaki payı için veri bulunamadı.
