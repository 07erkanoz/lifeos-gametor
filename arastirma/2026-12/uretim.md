# Daha az token, daha kısa süre, daha iyi oyun: üretim verimi
Tarih: 26.12.2026. Etiketler: **[ölçüldü]** bu makinede sayıldı, **[hesap]** ölçümden türetildi, **[okundu]** kod/belge, **[tahmin]** denenmedi. Araç ve sahne dosyası gerekçeleri `arastirma/araclar-mimari.md`de; burada yinelenmedi.
## 1. Karar
1. **Asıl gider rehber değil, uzun oturum.** Her istekte ortalama 223 bin tokenlık bağlam yeniden okunmuş; ağırlıklı giderin yarısından çoğu bu. İlk iş: daha az gidiş-dönüş ve daha küçük bağlam.
2. **"Karakter/4" burada yanlış.** Araç çıktılarımızda 1 token ≈ 1,80 karakter; gerçek boy sanılanın 2,2 katı.
3. **Motor kodunu biçimlendir (160 sütun).** Dosyanın tamamını okumak %5,5 pahalılaşır; ad arayıp işlevi okumak %43, fark okumak %45-65 ucuzlar.
4. **Rehberi böl.** 13,5 bin tokenın 9,4 bini altı oyun türüne ait; tek oyun en çok birini ister. Hedef: 4 bin çekirdek + 1,2-1,9 bin tür.
5. **API özeti eksik.** Dışa verilen 157 adın 92'si `index.d.ts`de yok (`Kisi`, `Trafik`, `Gok`, `Yaris`...). Ajan bunlar için kaynak okumak zorunda.
6. **Tek komutluk `gametor bak`:** denetle + derle + oynat + ölç + tek kare yaprağı + öncekine göre fark. Kısa çıktı, ayrıntı dosyada.
7. **Pişirme önbelleği içerik karmasına bağlansın.** Bugün yalnız "dosya var mı" diye bakılıyor: model kodu değişse de adı verilmezse eski pişmiş hâl kalır.
8. **Bildirimsel tanım yalnız dar şemayla kazandırır.** Bizim satır 21 token/nesne, Godot sahnesi 113-565, react-three-fiber 80-97. `.tscn` ya da glTF'yi yazım biçimi yapma.
9. **Derleme darboğaz değil** (0,18-0,27 sn). Bekleme zincirlenmiş komutlarda, pişirme, paketleme ve telefonda.
10. **Araç sayısını artırma.** 12 araç 2,9 bin token. Yeni işleri var olanlara `kip` olarak ekle.
## 2. Ölçüm: token ve süre nereye gidiyor?
### 2.1 Kaynak ve yöntem
Kaynak: bu projenin 24-26 Aralık oturum günlüğü (416 MB, 1.144 model isteği, 1.377 kabuk çağrısı) ve 24 alt ajan günlüğü. Yalnız toplamlar çıkarıldı. Betikler: `/tmp/gh/olcum/uretim_kayit*.py`, `kal2.py`, `kal3.py`, `zaman.py`.
- **Kalibrasyon:** ardışık isteklerde bağlam artışı = önceki çıktı + araç metni + resim + sabit diye uyduruldu. Çıktı katsayısı 0,996 çıktı (1 olmalıydı), yani model tutarlı. Sonuç: metinde 1,80 karakter/token, **resim başına ~1.600 token**.
- Dosya boyları açık `o200k` sözlüğüyle sayılıp 1,395 ile çarpıldı (aynı uydurmadan). Mutlak sayılar yaklaşık, oranlar daha güvenilirdir. "Ham kar/4" istenen kaba ölçüdür.
- Tek oturum, tek model ve ağırlıkla **motor geliştirme** işidir; yalnız oyun yazan birinin dağılımı farklı olur.
### 2.2 Oturumun gideri [ölçüldü]
| Kalem | Token | Ağırlık* | Pay |
|---|---|---|---|
| Önbellekten yeniden okuma | 247,1 M | ×0,1 = 24,7 M | %54 |
| Bağlama yeni yazma | 8,6 M | ×1,25 = 10,8 M | %23 |
| Model çıktısı | 2,1 M | ×5 = 10,6 M | %23 |

*Ağırlık varsayımdır (girdi = 1; olağan fiyat oranları). Önbellek yazımı ×2 ise paylar %47/%33/%20 olur, sıra değişmez. Alt ajanlar ayrıca 412 istek, 65 M okuma, 9,9 M yazma, 1,1 M çıktı.
- Bağlam: ortalama 223 bin, ortanca 223 bin, p90 343 bin. 21 kez özetlenmiş.
- Bağlama giren bir token ortalama 28,7 kez yeniden okunuyor: gerçek bedeli **≈ 4,1 birim** [hesap: 1,25 + 28,7×0,1]. Bir istek boş olsa bile ≈ 22 bin birim, yani 5 binden çok yeni token kadar.
- İsteklerin %47'sinde (539) tek araç çağrısı var; birleştirilebilir işler buradadır.
### 2.3 Ne okunuyor, ne yazılıyor? [ölçüldü; sınıflar komut metninden, yaklaşık]
| İş | Çağrı | Giriş kar. | Çıkış kar. | Not |
|---|---|---|---|---|
| Okuma/arama (cat, sed, grep) | 374 | 100 B | **3.390 B** | çıktının %40'ı 300 karakterden uzun satır |
| Python ile düzenleme | 345 | **1.525 B** | 599 B | düzenleme başına 4,4 B karakter |
| Dosya yazma | 123 | 646 B | 198 B | |
| Oynat/kare/ölç | 171 | 63 B | 1.086 B | çoğu elde yazılmış betik |
| Derle/paket/telefon | 99 | 44 B | 216 B | |
| Pişir/paketle | 38 | 16 B | 54 B | |

(B = bin.) Düzenleme ve dosya yazma girişi ≈ 1,2 M token, bütün çıktının yaklaşık %57'si [hesap].
- 498 resim ≈ 0,8 M token; taşıma dahil ağırlıklı giderin ~%7'si [hesap].
- **Motorun kendi araçları neredeyse kullanılmamış:** CLI ile 2 `denetle`, 1 `dene`, MCP ile hiç. Ajan kendi oynatma betiklerini yazmış. `dene`nin eksiği araştırılmalı: motor kökünde birden çok oyun, kare fark ve sıkı kırpma yok.
- Araç hataları: 92 çıktıda zaman aşımı sözcüğü, 20'de `assert`/eşleşme, 14'te `TypeError` geçiyor. Bunlar metin eşleşmesidir, kesin hata sayısı değildir.
### 2.4 Süre [ölçüldü]
Model yazımı ~4,8 saat, araç beklemesi ~7,2 saat. Aşağıda **komut zincirinin** ortalaması var, adımın yalın süresi değil:

| Zincirde geçen | Kez | Toplam sn | Ortalama |
|---|---|---|---|
| derle | 95 | 2.096 | 22 |
| paketle | 24 | 1.536 | 64 |
| varlik | 16 | 1.233 | 77 |
| apk | 20 | 1.078 | 54 |
| karakter | 23 | 937 | 41 |
| masaustu | 11 | 788 | 72 |

- Yalın paketleme (esbuild, çıktı `/tmp`): şehir 274, nitro 263, zemberek 209, lokma 180 ms. 22 saniyenin büyük bölümü aynı komut zincirindeki öteki işlere ait olmalı (oynatma, ölçüm) [hesap].
- Pişirme günlükleri: basit parça 0,7-3,5 sn, kurbağa 31-36, nişancı tüfeği 32, eller 85 sn. Harita `props` adımı 72-79+ sn, `export` 9-12 sn. README yeni projenin **taslak** ilk pişmesini ~11 dakika veriyor.
### 2.5 Dosya boyları [ölçüldü]
| Dosya | Karakter | kar/4 | Gerçeğe yakın token | En uzun satır |
|---|---|---|---|---|
| AGENTS.md | 25.942 | 6,5 B | **13,5 B** | |
| index.d.ts | 26.264 | 6,6 B | 11,7 B | 769 |
| js/sehir3b.js | 47.398 | 11,8 B | 32,8 B | 1.818 |
| js/sehirciz.js | 34.969 | 8,7 B | 20,4 B | 1.955 |
| js/renderer.js | 34.067 | 8,5 B | 19,1 B | 1.317 |
| shaders/sehir.frag | 21.402 | 5,4 B | 13,7 B | 848 |
| blender/karakter.py | 34.328 | 8,6 B | 17,0 B | 575 |
| bin/gametor.mjs | 23.487 | 5,9 B | 11,3 B | 1.684 |
| Bütün motor/js | | | **546 B** | |
| Bütün motor/blender | | | 343 B | |

Motorun tamamı bağlama sığdırılamaz; ajan **bulup dar okumak** zorunda.

| Oyun | Satır | Karakter | Token (src + blender) |
|---|---|---|---|
| fener-yolu | 72 | 8.683 | 3,7 + 1,6 B |
| gulle | 80 | 10.214 | 3,9 + 2,8 B |
| çınar (tarifle) | 134 | 10.362 | 3,3 + 3,8 B |
| sehir | 179 | 12.222 | 5,2 + 2,2 B |
| zemberek | 93 | 11.588 | 3,4 + 4,1 B |
| bocek-avi | 92 | 14.404 | 5,4 + 3,6 B |
| lokma (tarifle) | 371 | 24.172 | 7,2 + 7,7 B |
| karakol | 225 | 32.878 | 11,9 + 8,8 B |
| nitro | 355 | 38.440 | 10,8 + 12,0 B |

Oyun dosyaları küçük; pahalı olan onlara varan yol:

| Aralık (motor + oyun birlikte) | İstek | Çıktı | Etkin saat |
|---|---|---|---|
| Çınar ve macera türü | 116 | 151 B | 2,1 |
| Lokma ve deniz motoru | 111 | 159 B | 1,6 |
| Nitro ve yarış motoru | 154 | 205 B | 2,2 |

"Yalnız oyun, motor değişmeden" taban ölçümü **yok**; planın 0. adımı budur.
## 3. Biçimleyici ve dosya bölme: artırır mı, azaltır mı?
Deney: motorun 72 JS/MJS dosyasının `/tmp` kopyası, `deno fmt`. Gölgelendirici ve Python denenmedi.

| [ölçüldü] | Bugün | 160 sütun | 100 sütun |
|---|---|---|---|
| Karakter | 836.027 | +%12,9 | +%17,9 |
| **Token** (tüm dosya) | 1,00 | **+%5,5** | +%7,5 |
| Satır | 4.996 | 24.118 | 29.477 |
| sehirciz.js en uzun satır | 1.955 | 160 | 121 |
| 782 işlev: `grep -n ad` toplamı (o200k) | 334 B | **69 B (-%79)** | |
| İşlevin satırlarını okuma | 263 B | 275 B (+%4) | |
| **Bul + oku ortalaması** | 764 | **439 (-%43)** | |

Gerçek commit farkları (`git diff -U3`, karakter; iki yan aynı araçla biçimlendi):

| Fark | Bugün | 160 sütun | Kazanç |
|---|---|---|---|
| 9f87b4f → 11529ab | 15.542 | 7.639 | %51 |
| 11529ab → 4dced0d | 61.811 | 22.456 | %64 |
| 4dced0d → d210ee0 | 94.903 | 39.237 | %59 |

**Sonuç: ikisi de doğru.** Baştan sona okunan dosyada artırır, aranan ve düzeltilen dosyada azaltır. `grep -o` ile dar arayan ajan kazancın bir bölümünü zaten alır. Eşik [hesap]: bir dosya için tam okuma 20 bin tokensa biçimin bedeli ~1.100; bul+oku kazancı ~450 token. Yani tam okuma başına en az **3 hedefli okuma** varsa biçim kârlıdır.
- Yayın: [The Hidden Cost of Readability](https://arxiv.org/abs/2508.13666) biçimi silmenin girdiyi ortalama %24,5 azalttığını, başarıyı pek değiştirmediğini bildiriyor [arama özetinden]. Ölçümü Java/C++/C# ve boşluk doldurma ağırlıklı; aranan depo ve fark okuma yok. Bizde ters yön yalnız %5,5, çünkü satırlar zaten sık.
- **Bölme** tokenı kendiliğinden azaltmaz; `import` satırı ekler. Yalnız tek işi olan parça ayrılınca tam okuma küçülür. İlk adaylar: `sehir3b.js` (biçem tablosu / bina / yol / eşya), `sehirciz.js` (gölgelendirici bağları / geçişler / kademe). Hedef dosya başına ≤ 8 bin token.
- Biçimleme **ayrı ve tek commit** olmalı; `.git-blame-ignore-revs`e yazılmalı. Şu an çalışma ağacında başkasının değişiklikleri var; onlar kaydedilmeden yapılırsa çakışma çıkar.
- Belgeler ve oyun tarifleri olduğu gibi kalsın.
## 4. Başkaları ne yapıyor? (kodları okundu, çalıştırılmadı)
| Depo | Lisans, son etkinlik | Değerli dosya | İyi olan | Yalnız gösteri / bize uymayan |
|---|---|---|---|---|
| playcanvas/editor-mcp-server | MIT, 15.12.2026 | `src/tools/entity.ts`, `runtime.ts` | Liste kısa özet + `limit/offset/hasMore`; `full: true` isteyince; "When NOT to use"; oyun açık kalır, kare yeniden alınır | 130 araç; kendi beyanı ~43 B token. Bizimkinin 15 katı |
| CoplayDev/unity-mcp | MIT, 24.12.2026 | `Server/src/services/registry/tool_registry.py`, `unity-mcp-skill/` | 10 araç grubu, yalnız `core` açık; `batch_execute`; 6 açılı tek çağrı kare (`batch="surround"`, 256 px) | Beceri 5,9 B + başvuru 68,6 B token; şablonların "hatalı olabileceğini" kendisi yazıyor |
| hi-godot/godot-ai | MIT, 26.12.2026 | `src/godot_ai/tools/domains.py`, `server.py` | 4 çekirdek araç; gerisi `<alan>_manage(op, params)` ve ertelenmiş yükleme; yönerge ile kayıt sınamayla eş tutuluyor | Çok geniş yüzey; AGENTS.md 8,5 B token |
| Coding-Solo/godot-mcp | MIT, 16.04.2026 | `src/index.ts` | 14 basit araç, anlaşılır | Kare ve ölçüm yok: oyun çalıştı mı görünür, iyi mi görünmez |
| htdt/godogen | MIT, 21.11.2026 | `skills/engine-guide/` | **En iyi rehber örneği:** 1,8 B seçim sayfası + motor başına ~1,4 B; yalnız "sessizce bozulan" tuzaklar; kare başına sabit adımlı çekim | Üretken varlık yolu ücretli API ya da NVIDIA + 130 GB ister |
| AetherLabsAI/GameAnything | Apache-2.0, 06.12.2026 | `gameanything/lessons.py`, `filecheck.py` | Ders kaydı: belirti-neden-çözüm-kanıt; benzerini birleştirir (0,72), aday/onaylı ayrımı; hata iletisi dosyayı ve beklenen biçimi söylüyor | Süreç ağır: beceri 6,8 B token + her tur zorunlu adımlar |
| ahujasid/blender-mcp | **GPL-3.0** ana lisans | | Yalnız fikir | Kod alma |
| pmndrs/triplex (26.01.2026) | Paketlerde "SEE LICENSE IN LICENSE", klonda LICENSE yok | `packages/lib`, `examples/` | Kaynak tek gerçek: görsel düzenleme aynı TSX'e yazılır | Lisans doğrulanamadı: kod alma |
| AnswerDotAI/llms-txt | Apache-2.0, 21.12.2026 | `README.md` | Küçük dizin + bağlantı arkasında ayrıntı. Bizim rehber bölmesinin aynısı | Biçimin kendisi kazandırmaz; paket içi dizin yeter |

`pmndrs/viverse` klonu boş kaldı, incelenmedi.
### 4.1 Bildirimsel biçimlerin gerçek boyu [ölçüldü]
| Biçim | Örnek | Token/öğe |
|---|---|---|
| Bizim `props` satırı | karakol/maps.py, 26 nesne | **21** |
| `bolum.json` | çınar, bölümün tamamı | toplam 2,2 B |
| react-three-fiber TSX | triplex room / breakfast | 80 / 97 |
| Godot `.tscn` | tps-demo menu / structure / player | 113 / 138 / 565 |

Öğeler eşdeğer değil (Godot düğümü çarpışma ve malzeme de taşır); yine de büyüklük farkı açık. `red_robot.tscn` tek başına 2,68 milyon karakter: metin sahneye veri gömülürse ajan onu okuyamaz.
- **ECS** çalışma düzenidir, tek başına token kazandırmaz; ajanın gördüğü `{kalip, yer, degis}` satırıdır.
- **glTF/USD** alışveriş biçimi olsun: `KHR_materials_*` ve `extras` içe alırken okunur, elle yazdırılmaz. USD'den alınacak fikir katmanlı üzerine yazma; kütüphanesi bize ağır.
## 5. Somut öneriler
Kazanç yolu ortak formül: `birim = 1,25·yeni + 0,1·Σ(bağlam) + 5·çıktı`. "Taşıma" = 4,1 birim/token (2.2). Aşağıdaki kazançlar **[hesap/tahmin]**; hiçbiri uygulanıp sınanmadı.
### 5.1 Bağlamı küçült, gidiş-dönüşü azalt
- Rehbere kural: bir iş bitince (oyun türü, motor parçası) yeni oturum; devir notu ≤ 1,5 B token. Kare inceleme ve uzun araştırma alt ajana. Alt ajan bedava değil: bu oturumda da 9,9 M yazma yaptı.
- Bağımsız okumalar aynı istekte; düzenle + derle + bak tek komutta.
- Hesap: bağlam 223 → 120 B olsa okuma 24,7 → 13,3 M birim (toplamda ~-%25; ek özetleme bedeli düşülmedi). İstek sayısı %25 azalsa ~-%13. Etkiler çakışır, **toplanmaz**.
### 5.2 `gametor bak` (MCP: `gametor_dene`nin varsayılan kipi)
Sıra: denetle → derle → açık tarayıcıda yenile → senaryo → ölçüm → kare yaprağı → fark.
```json
{"tamam":false,"sure":6.2,"olcum":{"ms_p95":14.1,"cizim":212},"fark":{"ms_p95":"+3.0","kare":0.08},
 "hatalar":[{"kod":"MODEL_YOK","yer":"src/main.js:41","neden":"'sandk' yok","duzelt":"'sandik' yaz","yakin":["sandik","sancak"]}],
 "yaprak":"work/bak/son.jpg","ayrinti":"work/bak/son.json"}
```
- Yanıt ≤ 400 token; günlük dosyada. Bugün `kos` 6.000, `gametor_is` 2.500 karaktere kadar ham çıktı döndürüyor (≈ 3,3 B ve 1,4 B token), `denetle` her seferinde bütün varlık listesini veriyor (`bilgi.varliklar`).
- Resim: `dene` 6 ayrı kareye kadar gönderiyor (≈ 9,6 B token). Tek 4'lü yaprak ≈ 1,6 B. İnce kusur için `kirp: [x,y,w,h]`.
- `ai/dene.mjs` her çağrıda sunucu ve Chrome açıp kapatıyor. `gametor sun` tek süreç kalsın.
- Kazanç hesabı: (bugünkü ayrı istek − 1) × 22 B birim + (eski − yeni çıktı) × 4,1. Üç istek bire inerse ≈ 44 B birim/döngü.
### 5.3 Katmanlı rehber
- `AGENTS.md` ≤ 4 B token: çalışma sırası, eksenler, `step/scene` kuralı, yasaklar, **tür dizini** (ad, bir cümle, konu adı).
- `motor/rehber/{sehir,platform,macera,deniz,kapali,yaris}.md`. Gövdeleri hazır: 1,7 / 1,6 / 1,2 / 1,9 / 1,3 / 1,7 B.
- `gametor_rehber(konu)` bunları döndürsün; bilinmeyen konuda bütün ad listesi yerine en yakın 5 ad.
- Kazanç: platform oyununda 13,5 → 5,7 B token (-%58). 50 istekli oturumda ilk yazım + her istekte okuma: 7,8 B × (1,25 + 5) ≈ 49 B birim.
- "Denendi, olmadı" notları değerli; `rehber/dersler.md`ye belirti-neden-çözüm-kanıt olarak ayır, en çok 40 kayıt.
### 5.4 Eksiksiz API özeti
- `index.d.ts`e eksik 92 adı ekle ve sınama koy: `js/index.js`teki her dışa verilen ad bulunmalı. Bugün `konu=Kisi` "bulunamadı" der.
- Tam d.ts 11,7 B, yorumsuz 9,5 B: yorum silmek yalnız %19 kazandırır, **yapma**. Ad dizini 0,8 B; ajan önce onu görsün, sonra ad başına 100-400 token alsın.
- Kazanç: `kisi.js` gibi ~8 B tokenlık kaynağı okumak yerine 0,3 B.
### 5.5 Dar bildirimsel tanımlar
```json
{"surum":1,"tur":"fps","bolge":[{"id":"avlu","boy":[40,30],"kalip":"kum_avlu"}],
 "karakter":{"nobetci":{"kisi":"asker","can":80,"huy":"temkinli","silah":"tufek"}},
 "silah":{"tufek":{"model":"m4","hasar":28,"atis_dk":700,"sarjor":30,"geri_tepme":"orta"}},
 "yer":[["nobetci","avlu",6,4,90],["sandik","avlu","kuzey_duvar","yasli"]]}
```
- Tablo satırı kullan, her nesnede anahtar yineleme. Şema `tanim.schema.json`; `denetle` aynı şemayı okur. Varsayılanlar kalıpta; ajan yalnız farkı yazar.
- Kaçış yolu kalsın: `kur`, `adim`, `olay` işlevleri. Her kuralı JSON'a taşımak yeni bir dil doğurur.
- **Önce silah ve karakter:** karakol 11,9 B tokenlık `src` ile en ağır iki oyundan biri, kullanıcının baş şikâyeti de FPS. Hedef: aynı oyun ≤ 5 B token.
- Kazanç hesabı: yazılan token farkı × (5 + taşıma). 7 B daha az çıktı ≈ 64 B birim ve daha az düzeltme turu.
- Kalıp kütüphanesi: 6-10 sınanmış parça (nöbet yeri, avlu, dükkân önü, orman açıklığı, şelale gözü). Kalıp başına ölçülmüş kare, üçgen, bağlanma noktaları. Oyun içinde yalnız ad geçer.
### 5.6 Pişirme önbelleği, kuyruk, ortak depo
- Bugün [okundu, `bin/gametor.mjs`]: `varlik` adsız çağrılırsa yalnız `.npz` yoksa pişirir, içerik değişikliğini görmez. `harita` her adımı her zaman koşar. `varlik` 4, `karakter` 3 koşut süreçtir; MCP ise aynı anda tek işe izin verir.
- Anahtar: `sha256(model işlevinin kaynağı + kullandığı yardımcılar + girdi dosyaları + ayar + Blender sürümü + pişirici sürümü)`. Güvenli başlangıç: işlev + `lib.py`/`malzeme.py` bütünü; fazla pişirir ama yanlış eskiyi vermez.
- Harita: `terrain → props → probes → export` için adım başına anahtar; değişmeyen adım atlanır. Yalnız `props` değişince arazi yeniden pişmez.
- Depo: `~/.cache/gametor/pismis/<karma>.npz`, geçici ada yaz + yeniden adlandır, projeye sert bağ. Ölçüm: çalışma klasörlerinde birebir aynı 98 `.npz` öbeği, 144 fazla kopya var. `paylasilan: ["../sehir/work"]` bağları böyle kalkar.
- Kuyruk: kaynağa göre sınır (GPU 1, CPU çekirdek/4, ağ 4) ve bellek sınırı. "Aynı anda iki pişirme başlatma" kuralını ajan değil kuyruk uygulasın.
- Kazanç hesabı: `Σ(atlanan adım süresi)`, günlükten. `paketle` 24 + `varlik` 16 + `karakter` 23 zinciri 3.706 sn; isabet %50 olursa üst sınır ~31 dakika.
- Hazır pişmiş paketin yayımı kullanıcı onayı ister.
### 5.7 Sıcak yenileme
`sun` dosya izlesin, `EventSource` ile bildirsin. Kademeler: gölgelendirici/ayar yerinde; `tanim.json` sahneyi yeniden kurar; `main.js` sayfayı yeniler ve `sakla()/yukle()` ile konumu korur. Hedef: tanım < 1 sn, kod < 2 sn. Kazancın çoğu insan ve `bak` içindir; esbuild zaten hızlı, `context().rebuild()` ikinci işti.
### 5.8 Düzeltme öneren hata
Biçim: `kod, yer, neden, duzelt, yakin`. `denetle.mjs` bugün yer ve neden veriyor, çoğunda düzeltme yok (ör. "varlığı assets.ASSETS'te yok"). En yakın ad için Levenshtein yeter. Belirsiz durumda düzeltme uydurma; `duzelt` boş kalsın. Ölçüt: hatadan sonraki ilk denemede geçme oranı.
## 6. Sıralı tablo
| # | İş | Gözle görülen kazanç | İş yükü | Telefon maliyeti | Risk |
|---|---|---|---|---|---|
| 0 | Ölçüm düzeneği: 3 sabit görev | Yok, ama öteki sayıları kanıtlar | K | 0 | Tek koşu gürültülü; 3'er kez koş |
| 1 | Rehberi böl, 92 adı ekle | Daha az yanlış API | K | 0 | Ajan konuyu okumayı atlayabilir |
| 2 | `gametor bak` + yaprak + fark | Kusur aynı turda görülür | O | 0 | Fark eşiği yanlış alarm verir |
| 3 | Biçimleme commit'i | Dolaylı | K | 0 | Açık işlerle çakışma |
| 4 | Karma önbellek + kuyruk | Eski model kalmaz | O | 0 | Eksik anahtar = eski veri |
| 5 | FPS/karakter/silah tanımı | **Yüksek:** ayar ucuzlar, tutuş ve vuruş yinelenerek düzelir | O-B | Kalıba bağlı | Şema şişmesi |
| 6 | Kalıp kütüphanesi | **Yüksek:** sahneler dolu ve tutarlı | B | Kalıp başına bütçe | Oyunlar birbirine benzer |
| 7 | Sıcak yenileme | Orta | O | 0 (yalnız geliştirme) | Durum kirlenmesi |
| 8 | `sehir3b`, `sehirciz` bölme | Dolaylı | O | 0 | Davranış bozulması; kare farkıyla sına |
## 7. İş sırası ve ölçülebilir hedef
Token hedefi "çıktı + bağlama yeni yazılan" olarak ölçülsün; istek sayısı ve süre ayrıca yazılsın.

| Adım | Bitti sayılma ölçütü |
|---|---|
| **0. Taban** | Üç görev, temiz oturum, 3'er koşu: (a) tarifle platform oyunu, (b) karakola yeni silah, (c) şehirde görünür hata düzeltme. Token, istek, süre, sınama sonucu kaydedildi |
| **1. Rehber + d.ts** | Açılış okuması 13,5 → ≤ 6 B token; dışa verilen 157 adın 157'si d.ts'te; görev başarısı düşmedi |
| **2. `bak`** | Bir düzelt-gör turu ≤ 2 istek, ≤ 2,2 B token (yaprak dahil), sıcak ≤ 8 sn |
| **3. Biçim** | Motor JS'inde en uzun satır ≤ 160 (gömülü metin hariç); paket davranışı aynı, 6 kare farkı eşik altında; görev (c) okuma tokenı ≥ %25 az |
| **4. Önbellek** | Değişmemiş `uret` ≤ 10 sn; tek model değişince yalnız o model pişer; `lib.py` değişince eski sonuç kullanılmaz |
| **5. FPS tanımı** | Yeni silah ≤ 300 token tanım + ≤ 5 istek; karakol `src` ≤ 5 B token, bütün eski sınamalar geçer |
| **6. Kalıplar** | Tarifli türde ilk oynanır hal ≤ 15 istek, ≤ 15 B çıktı, toplam ≤ 45 B yeni token; hazır varlıkla ≤ 10 dk |
| **7. Sıcak yenileme + bölme** | Tanım < 1 sn görünür; motor dosyalarının %90'ı ≤ 8 B token |

6. adımdaki sayı ölçüm değil hedeftir. Dayanağı: tarifli iki oyunun `src`si 3,3 ve 7,2 B token; iki kat yazım payı + 5,7 B rehber + 8 `bak` turu (~17 B). Tabandan sonra düzeltilmeli.
## 8. İlk yapılacak 3 iş
**A. Rehber ve API (en ucuz).**
1. `motor/AGENTS.md`den "Açık dünya şehri"nden sonraki altı bölümü `motor/rehber/*.md`ye taşı; yerlerine 6 satırlık dizin koy.
2. `motor/ai/mcp.mjs` `gametor_rehber`: konu → dosya; `konu=adlar`; bulunamazsa en yakın 5 ad. `resources/list`e ekle. Aynısını CLI'ye `gametor rehber <konu>` olarak koy (MCP'siz ajan için).
3. `motor/index.d.ts`e 92 ad; `motor/tests/dts.test.mjs` iki listeyi karşılaştırsın. `motor/package.json` `files` alanı varsa `rehber/` eklensin.

**B. `gametor bak`.**
1. `motor/ai/dene.mjs`: tarayıcıyı dışarıdan alabilsin; 2×2 yaprak ve `kirp` (`sharp` zaten bağımlılık).
2. Yeni `motor/ai/bak.mjs`: denetle → derle → dene → `work/bak/onceki.json` ile fark; yanıt sınırı 400 token.
3. `motor/ai/denetle.mjs`: hatalar `{kod, yer, neden, duzelt, yakin}`; varlık listesi yalnız `ayrinti: true` iken.
4. `motor/ai/mcp.mjs`: `gametor_dene` varsayılanı bu olsun; yeni araç açma.

**C. Biçimleme.**
1. Açık değişiklikler kaydedildikten sonra `deno fmt --line-width=160 --single-quote motor/js motor/ai motor/bin`, tek commit.
2. Önce/sonra: `node --test motor/tests motor/test`, örneklerin derlenmesi, altı sabit kare.
3. `.git-blame-ignore-revs`; sonra gölgelendirici ve Python için aynı ölçümü ayrı yap.
## 9. Almayacaklarımız
- **100+ MCP aracı:** 43 B token tanım; bizim ihtiyacımız 12 araçla karşılanıyor.
- **Kodu küçültülmüş tutmak:** %5,5 okuma kazancı, arama ve farkta kat kat geri ödeniyor.
- **d.ts yorumlarını silmek:** 2,2 B token için birim ve eksen bilgisi gider.
- **`.tscn`, TSX, USD'yi yazım biçimi yapmak:** nesne başına 4-25 kat uzun.
- **Her şeyi JSON'a taşımak:** özel kural kodda kalsın.
- **Çok ajanlı ağır süreç** (GameAnything'in tam akışı): ders kaydı ve ayrı sınayıcı yeter.
- **blender-mcp ve triplex kodu:** GPL-3.0 ve doğrulanamayan lisans.
## 10. Bilinmeyenler
Önerilerin hiçbiri uygulanmadı. Token oranı bu oturumun modeline özgü olabilir. `gametor dene`nin yalın süresi ölçülmedi (depoya kare yazacağı için koşulmadı). Biçimlemenin düzenleme başarısına etkisi bilinmiyor; 3. adımda görev (c) bunu gösterecek.
