# GameTor motor altyapısı ve doğrulama kaydı

## Öncelik ve kapsam

Öncelik, mevcut oyunların çalışmasını korurken platform oyununu görüntüden bağımsız sınamak. Sâye 3D ilk gerçek kullanım örneği. Özgün Flutter projesi yalnızca karşılaştırma kaynağı. Yeni bölüm içeriği bu çalışmaya dahil edilmedi.

| İlk rapordaki öneri | Uygulama | Sınır |
|---|---|---|
| Oyun mantığını ayırma | [PlatformSim](js/platformSim.js) ve [PlatformOyunu](js/platform.js) aynı fizik adımını kullanıyor. Node girişi `gametor/platform` | Ayrım hazır platform oyununda yapıldı. Diğer türler mevcut API'lerini kullanıyor. |
| Bileşen ve olay | [Nesne](js/nesne.js) üzerinde takma, çıkarma, adlandırılmış eylem ve koşullu kurallar. [OyunDurumu](js/oyunDurumu.js) oturuma özel dinleyiciler sağlıyor. | Hazır eylemler kapı ve sandığı kapsıyor. Görsel düğüm editörü yok. |
| Kayıt ve geri yükleme | Oturum içi kopya, [sürümlü ilerleme](js/platformKayit.js), tarayıcıda yerel saklama ve devam menüsü | Bir oyun anahtarı için son kontrol noktası tutulur. Tam dünya geri sarma ve eski şema dönüşümü yok. |
| Algı ve ışık | [Algılama](js/algilama.js) yön, koni, mesafe, engel ve işitme sorguları. [Bekçi](js/platformcu.js) ile [fener](js/takilar.js) aynı ışık konisini kullanıyor. | Gizlilik yan görünüşteki oynanış hattına göre hesaplanır. Yüzeyin piksel parlaklığı örneklenmez. |
| Tekrar ve otomasyon | Sabit 120 Hz girdileri Node ve WebGL'de karşılaştıran Sâye parkuru, [motor testleri](test/platform.test.mjs) | Belirlenmiş rotayı doğrular. Kendi kendine yol bulan bir oyuncu yok. |
| İçerik aktarımı | [Tarif denetimi](js/platformSim.js) başlangıç, harita işaretleri, kol bağlantıları ve stok sınırlarını kontrol eder. | Dart'tan bölüm aktarımı, yeni bölüm ve oyun yetenekleri sonraki aşamada. |

## Bir oyun nasıl bağlanır?

`PlatformSim` için oyun tarifini içe aktar. Bu yol tarayıcı, WebGL veya Blender başlatmaz. `adim` ve `olay` kancalarında yalnızca simülasyon verisine eriş. Ses, parçacık ve ekran işlemlerini tarayıcı tarafında tut. `bilesenler` bir kez çağrılır. Yeni turda dinleyicileri yeniden ekleme.

```js
import { PlatformSim, platformDenetle } from 'gametor/platform';

const tarif = {
  ad: 'Oda', oyuncu: { kisi: 'kahraman' },
  harita: ['#########', '#.......#', '#P.L.HKE#', '#########'],
  nesneler: { kol: [3, 2], kapi: [5, 2] },
  kurallar: [
    { olay: 'kol.acildi', yap: [['kapi.ac']] },
    { olay: 'kol.kapandi', yap: [['kapi.kapat']] },
  ],
  kontrolKaydi: true, kayit: 'oda.v1',
};
console.log(platformDenetle(tarif));
const oyun = new PlatformSim(tarif);
const ayir = oyun.durum.dinle('kontrol', p => console.log(p));
oyun.adim(1 / 120, { x: 1 });
ayir();
```

Koordinatlar sıfırdan başlar ve soldan sütun, yukarıdan satır sırasındadır. `hepsi` koşullarının tamamı doğruysa `yap` sırasıyla çalışır. Eylemler nesneye kaydedilmiş işlevlerdir. Örnek iki plakalı kapı [çevre testinde](test/cevre.test.mjs). Kuralı olmayan kollar açık bağlantıyı veya en yakın kapıyı kullanır. Aynı sütunda aralıklı iki kapı ayrı engellerdir. Tam açık durumdaki kapının her adımda kapanıp tekrar açılması düzeltildi.

Kayıt için `durum.bagla(id, oku, uygula, dogrula)` kullanılır. Kalıcı kayda katılan bileşenin verisi JSON ile taşınabilmeli ve doğrulayıcı sunmalıdır. Tarayıcı tam harita metnini, şema sürümünü, oyun anahtarını ve bileşenleri kontrol eder. Harita aynı kalırken kurallar uyumsuz değişirse oyunun kayıt anahtarını sürümle. Tarayıcı adresi veya portu değişirse yerel depolama alanı da değişir.

## Dünya fiziği

[Cevre](js/cevre.js) zamana ve konuma göre örneklenir. Metre, saniye ve kilogram kullanılır. Y ekseni yukarıdır. [Physics](js/physics.js) içinde çevre isteğe bağlıdır.

```js
import { Physics, Cevre } from 'gametor';
const cevre = new Cevre({
  ruzgar: [5, 0, 0], hamle: 0.2,
  su: { kot: 0, yogunluk: 1025, akinti: [0.4, 0, 0],
        dalgalar: [{ yon: [1, 0], boy: 8, genlik: 0.15 }] },
});
const fizik = new Physics({ cevre });
const yuk = fizik.add({ shape: 'sphere', r: 0.12, mass: 1, p: [0, 1, 0], ruzgarAlan: 0.3 });
fizik.joint({ type: 'rope', a: yuk, at: [0, 3, 0], length: 2 });
fizik.step(1 / 120);
```

| Alan | İşleyen hesap | Henüz kapsanmayan |
|---|---|---|
| Rüzgâr | Göreli hız, hava yoğunluğu ve etkin kesite göre direnç. Sâye'de atkı ve örgü hareketi. | Bina arkasında akış çözümü |
| İp ve zincir | Var olan tek yönlü uzunluk kısıtı, rüzgârda asılı yük testi. Tırmanma zinciri ağ kurulumundan ayrıldı. | İpin nesnelere dolanması |
| Su ve deniz | Yaklaşık batma oranı, yoğunluk, akıntı, derin suda dalga toplamı, yüzey normali ve derinlikle azalan hız | Kırılan dalga, tekne izi ve fizik dalgalarıyla eşleşen deniz ağı. Sarnıcın suyu düzlemsel yansıma kullanır. |
| Kar | Birikme ve erime hızı metre/saniye. İlk 5 cm içinde zemin sürtünmesi değişir. | Görsel kar örtüsü, iz ve çığ. Araç lastiği ve platform karakteri ayrı çözücüler kullanır. |

## Görüntü ve saklanma

[Ortak ışık](js/shaders/light.glsl) GGX yansıma için Smith görünürlüğünü ve Fresnel payını kullanır. Yüksek kalitede normal değişimi yansıma lobunu genişletir. [İç mekânda](js/shaders/sahne.glsl) ışık kaynağının boyutu hesaba katılır. [Su](js/shaders/sahnesu.frag) yansıması bakış açısı ve ışık konisiyle değişir. [Yüzey gölgelendiricisinde](js/shaders/sahne.frag) yürünebilir kenar verisini taşıyan kanal düzeltildi.

[Bolum](js/bolum.js) sütun ölçüsünü hem çizim hem siper için verir. Sâye'de sütun yarıçapı 0,40 m, taban yarı genişliği 0,62 m. Güvenli yatay sınır taban ile gövde örtüşmesinin küçüğüdür. Yerde durma, sessiz yürüme ve çömelme saklar. Siper etkinleşince takip kesilir. Koşma, yuvarlanma ve zıplama koruma sağlamaz. Bu bir 2.5B oyun kuralıdır.

## Doğrulama

Depo kökünden çalıştırılır.

```sh
node --test motor/test/*.test.mjs
node motor/test/fizik.mjs
node motor/test/katilar.mjs
npm test
```

Sâye deposunda `npm test` ve `npm run test:web` aynı rota için iki farklı yürütme yolunu denetler. Ekran kartı, çözünürlük ve sahne belirtilmeden FPS kıyaslanmamalı. Fizik testleri görsel gerçekçilik veya mobil hız kanıtı değildir. Sonraki kalite ölçütü aynı parkurun gerçek bir Android cihazında kare süresi, termal kararlılık, dokunmatik giriş ve saklanma okunabilirliğiyle sınanmasıdır.

### Doğrulama sonucu

12 motor testi, iki önceki fizik paketi ve kökteki sekiz test grubu geçti. Tip bildirimleri TypeScript ile denetlendi. Sâye'nin dört Node testi ve WebGL rotası geçti. Tarayıcıda sayfa yenilenerek ilerleme ve takip sırasında saklanma ayrıca sınandı. Saklanırken merkezleme oyun tarifindeki `sipereYaslan` ile etkinleşir. Açıklık, çarpışma ve zemin uygunluğu konum değişmeden kontrol edilir.

### Perde gölgesi ve yüzey gölgesi

Perde efekti karakteri sabit derinlikteki bir düzleme yansıtır. Açık galeride karakterin kendi ışığı bu düzlemde büyük ve hareketli ikinci bir siluet oluşturabiliyor. Oyun tarifinde `gorunum.perde: false` seçildiğinde ışıkların gölge haritaları çalışmaya devam eder. Motor iki renk tamponunu ilk kez çizilecek bir siluet olduğunda ayırır. Boyut değişiminde eski tamponları bırakır. Platform kenarındaki parlaklık da artık ayak ve sandık temasındaki kararmayı hesaba katar.

WebGL'de perde kapalıyken tampon ayrılmadığı, tekrar açıldığında iki tamponun oluştuğu ve ekran boyutu değişince çözünürlüklerinin güncellendiği sınandı.

### Ortak görüntü işleme ve hareket

- [Son geçiş](js/shaders/final.frag) varsayılan olarak her pikselde parlaklığa göre gölgeleri açar ve parlak kaynakları film eğrisinden önce sıkıştırır. Dört komşudan gelen fark yüksekse keskinleştirmeyi azaltır. Ek çizim geçişi yoktur. `Scene.tonDenge` varsayılan olarak 1, eski görünüm için 0. Bu işlem sahnenin otomatik pozlama ayarından bağımsızdır.
- Su yüzeyi olan [bölümlerde](js/bolum.js) suya yakın taşların nemi ve hareketli ışık izi otomatik hesaplanır. `bolum.suYansisi` varsayılan olarak 0,85. Su dokusundan yaklaşık bir yansıma üretilir. Kaynak yarıçapı büyüdükçe sudaki parlak iz yayılır.
- `bolum.cepheler` her tema için kullanılabilir. Örneğin `[{x0: 1, x1: 13, alt: 0, ust: 6, goz: 3, kandiller: [1,2], izgara: [1]}]` üç kemer, iki kandil ve ortada bir ızgara üretir. Sütun ve açıklık numaraları sıfırdan başlar. Dekor mevcut duvarın ön yüzüne yerleştirilir. Çarpışma alanı korunur.
- [Koşu üreticisi](js/yuruyus.js) bacak uzunluğu ve hızdan çevrim süresini ve temas payını hesaplar. Hazır animasyon dosyaları korunur. [Kişi](js/kisi.js) hız değişiminde omurgayı, inişte kalçayı hareket ettirir. Elde taşınan fener adım evresine ve ivmeye tepki verir. Simülasyon hızı aynı kalır.

14 motor testi geçti. Son geçişin AgX ve ACES yolları FXAA ve MS tanımlarıyla derlendi. Sâye WebGL rotası geçti. Zemberek mevcut pişmiş haritasıyla orta kalitede dokunma, yürüme, zıplama, kamera ve bitiş testlerini geçti. Test tarayıcıda dokunma girdilerini taklit eder. Zemberek harita kaynağı pişmiş veriden daha yeni olduğu için denetleyici uyarı verdi. Harita değiştirilmedi.

## 25 Aralık 2026 • Işık, su ve kamera

Önceki doğrulama kayıtlarını bu bölüm günceller. Yeni işlevler kapalı mekân çizicisini ve hazır platform oyununu kapsar. Şehir ile açık dünya kendi aydınlatma yollarını kullanır.

- [Işık seçimi ve ortam hacmi](js/sahneIsik.js) kamera genişliğini, derinliği ve ışık menzilini hesaba katar. Önceden kaliteye göre 6–16 ışık tutuluyordu. Artık en çok 40 kaynak tutulur. 1–4 gölge haritası ayrı seçilir ve geçiş sırasında ağırlıkları değişir. Sınır dışındaki ışıklar kademeli söner. Kare başına yeniden oluşturulan hareketli ışıklara benzersiz, kalıcı bir `anahtar` verilebilir.
- Durağan ışıklar ve tavan açıklıkları bölüm açılırken üç boyutlu ızgaraya işlenir. Renk, katı hücreleri dikkate alan on yayılma adımıyla çevreye dağılır. Bu yaklaşık dolgu ışığıdır. Hareketli nesneler hacmi yeniden hesaplatmaz.
- [Bölüm üreticisi](js/bolum.js) sarnıcın ilk iki sütun sırasında çapraz tonoz oluşturur. Ön sırada taş kaburgalar ve kemer çevresinde ek taş örgü bulunur. Fizik haritası korunur.
- [Sızıntılar](js/sizinti.js) taş, tahta, su ve hareketli engellere göre izlenir. Sulu sarnıçta her beş karoda kaynak aranır. `bolum.damlaAralik = 0` yalnız D işaretlerini kullanır. İvmeli düşüş, çarpma sesi, sıçrama ve su halkaları aynı temasa bağlıdır.
- [Hüzme shader'ı](js/shaders/huzme.frag) iki derinlikte sis hesaplar. Rüzgâr, aydınlatma ve yüzey derinliği görünürlüğü etkiler. `bolum.sis.tul` yoğunluk çarpanıdır. Düşük kalitede de hüzme geçişi kullanılır.
- [Sahne kamerası](js/platformcu.js) için örnek bölge `kamera.gecitler = [{x0:48, x1:62, y:6, aci:.32, mesafe:13}]`. Açı radyan, mesafe ve koordinatlar metredir. Ayar varsayılan olarak kapalıdır. Geçiş oynanış hattını ve görüş sorgularını değiştirmez.

### Test ve devam noktası

Motor kökünde `node --test motor/test/*.test.mjs` ile 19 test geçti. Tip bildirimleri denetlendi. Sâye deposunda dört oyun testi, WebGL rotası ve dört kalite kademesinde ışık seçimi geçti. Testler piksel düzeyinde titremeyi veya gerçek telefon performansını garanti etmez. Özellikle düşük kademede ek hüzme geçişi ve daha geniş ışık listesinin maliyeti gerçek cihazda ölçülmeli.

Sıradaki görsel çalışma Sâye'nin yüzü. [Karakter shader'ında](js/shaders/asset.frag) siluet karartması, gözün ışık yayımı ve uzaklığa göre yüz ayrıntısı incelenecek. Henüz yüz için değişiklik yapılmadı. Karaktere özel görünüm oyun tarifinden seçilmeli ve diğer siluetlere etkisi ayrıca kontrol edilmeli.
