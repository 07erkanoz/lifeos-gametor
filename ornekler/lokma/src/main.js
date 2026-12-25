// Lokma: hiç doymayan köpek balığı. Bu dosya yalnız tarif: deniz, serpme, canlılar, görevler. Oyunu motor yürütür (gametor › oburOyunu).
import { oburOyunu } from 'gametor';

const RESIF = [-136, -58], BATIK = [-58, -6], ORMAN = [-6, 50], CUKUR = [52, 114], ADA = [114, 186], P = Math.PI;
const serp = (id, adet, x, o = {}) => ({ id, adet, x, z: [-34, -1.2], obek: .55, one: .45, ...o });

oburOyunu({
  ad: 'Lokma',
  giris: 'Hiç doymayan köpek balığı. Yüz, ye, büyü; ama çöplere dokunma.',
  kisiler: ['yuzucu1', 'yuzucu2', 'yuzucu3'],
  sahilX: -180,
  menu: { x: -112, y: -2.2, uzak: 12 },
  deniz: {
    x0: -200, x1: 200, tohum: 11,
    taban: [[-262, 7], [-214, 4.2], [-192, 1.7], [-181, .25], [-172, -1.4], [-158, -4.2], [-140, -7.5], [-122, -9.6], [-104, -9], [-88, -12], [-72, -11], [-58, -15], [-42, -20], [-24, -21], [-10, -18], [4, -17], [22, -19], [40, -20], [50, -23], [60, -36], [74, -46], [92, -47], [104, -40], [112, -27], [122, -17], [136, -12], [152, -9], [166, -5], [177, -1], [185, 1.6], [200, 5], [262, 8]],
    serpme: [
      // mercan bahçesi
      serp('mercan_dal', 260, RESIF, { boy: [.7, 1.7], gom: .05 }), serp('mercan_ates', 150, RESIF, { boy: [.7, 1.5] }), serp('mercan_beyin', 130, RESIF, { boy: [.6, 1.7], gom: .12 }), serp('mercan_masa', 110, RESIF, { boy: [.8, 1.9] }), serp('mercan_boru', 130, RESIF, { boy: [.7, 1.5] }), serp('mercan_mantar', 130, RESIF, { boy: [.7, 1.6] }), serp('mercan_yelpaze', 120, RESIF, { boy: [.8, 1.7], sal: .05, yuz: 1.4, yat: .2 }), serp('anemon', 90, RESIF, { boy: [.6, 1.2], sal: .2 }), serp('yosun_kirmizi', 130, [-140, -10], { boy: [.7, 1.3], sal: .22 }),
      // batık koyu ve ada resifi
      ...['mercan_dal', 'mercan_beyin', 'mercan_boru', 'mercan_yelpaze', 'mercan_mantar', 'mercan_ates'].flatMap((id) => [serp(id, 45, BATIK, { boy: [.6, 1.4], sal: id === 'mercan_yelpaze' ? .05 : 0 }), serp(id, 60, [116, 170], { boy: [.6, 1.5], sal: id === 'mercan_yelpaze' ? .05 : 0 })]),
      // yosun ormanı
      serp('yosun_uzun', 170, ORMAN, { z: [-34, -3.5], boy: [.9, 1.9], sal: .16, obek: .35, yat: .1, one: .2 }), serp('yosun_uzun', 60, [-52, -8], { z: [-34, -8], boy: [.8, 1.4], sal: .16, yat: .1 }), serp('yosun_uzun', 40, [116, 150], { z: [-34, -9], boy: [.7, 1.1], sal: .16, yat: .1 }),
      serp('yosun_ot', 520, [-172, 172], { boy: [.7, 1.5], sal: .25, obek: .85, y: [-24, -1.6] }), serp('yosun_ot', 260, ORMAN, { boy: [.9, 1.7], sal: .25 }),
      // kaya
      ...['kaya_a', 'kaya_b', 'kaya_c'].flatMap((id) => [serp(id, 60, [-150, 175], { z: [-40, -4], boy: [.5, 1.5], obek: .6, gom: .25, yat: 1, egim: 3, y: [-60, -2] }), serp(id, 45, CUKUR, { z: [-34, 1], boy: [.6, 1.9], obek: .3, gom: .25, yat: 1, egim: 3 }), serp(id, 14, [168, 196], { z: [-20, -2], boy: [.5, 1.2], gom: .25, yat: 1, y: [-3, 4], egim: 3 }), serp(id, 60, [-168, 172], { z: [-6, 1.6], boy: [.14, .42], gom: .2, yat: 1, y: [-50, -1.5] })]),
      { id: 'kaya_buyuk', adet: 26, x: [-96, 160], z: [-46, -16], boy: [.6, 1.25], gom: .06, y: [-46, -11], yat: .2, sabit: true }, { id: 'kaya_buyuk', adet: 9, x: CUKUR, z: [-26, -9], boy: [.9, 1.5], gom: .06, yat: .2, sabit: true, egim: 3 },
      { id: 'denizyildizi', adet: 90, x: [-165, 170], z: [-10, 1.5], boy: [.7, 1.3], gom: 0, y: [-22, -1], yat: 1 }, { id: 'kirpi_deniz', adet: 90, x: [-140, 170], z: [-14, 1.5], boy: [.7, 1.4], gom: 0, y: [-26, -2], yat: 1 },
      // kıyı
      { id: 'palmiye', adet: 16, x: [-250, -196], z: [-46, -5], y: [1.4, 9], boy: [.8, 1.25], sal: .012, sabit: true, yat: 0, gom: .02 }, { id: 'palmiye', adet: 14, x: [188, 250], z: [-40, -4], y: [1.4, 9], boy: [.8, 1.2], sal: .012, sabit: true, yat: 0, gom: .02 },
      { id: 'semsiye', adet: 11, x: [-202, -183], z: [-44, -7], y: [.7, 4], boy: [.95, 1.08], sabit: true, yat: .1, gom: .04, renk: .25 }, { id: 'sezlong', adet: 12, x: [-201, -184], z: [-40, -5], y: [.6, 4], boy: [1, 1], sabit: true, yuz: .6, gom: 0 }, { id: 'havlu', adet: 8, x: [-200, -184], z: [-34, -4], y: [.5, 3], boy: [1, 1], sabit: true, gom: 0, yat: 1, renk: .3 },
    ],
    esya: [
      { id: 'batik', x: -31, z: -8.5, yon: -.22, gom: .7, boy: 1.05 }, { id: 'capa', x: -20, z: -1.6, yon: .5, gom: .1 }, { id: 'amfora', x: -40, z: -2.4, yon: 1, gom: .12 }, { id: 'amfora', x: -43.5, z: -3.2, yon: 2.2, gom: .1, boy: .8 }, { id: 'amfora', x: -17.5, z: -3.6, yon: .2, gom: .14 },
      { id: 'kaya_kemer', x: -76, z: -4.5, yon: .1, gom: .4 }, { id: 'kaya_kemer', x: 132, z: -5, yon: -.15, gom: .4, boy: .9 },
      { id: 'iskele', x: -169, y: 0, z: -9, yon: 0 }, { id: 'iskele', x: -161, y: 0, z: -9, yon: 0 }, { id: 'iskele', x: -177, y: 0, z: -9, yon: 0 },
      { id: 'kayik', x: -152, y: -.05, z: -8, yon: -.5 }, { id: 'yelkenli', x: -92, y: -.05, z: -26, yon: .5 }, { id: 'yelkenli', x: 26, y: -.05, z: -48, yon: -.4 }, { id: 'kayik', x: 160, y: -.05, z: -9, yon: 2.6 }, { id: 'samandira', x: -56, y: 0, z: -4, sal: 0, parla: 2 }, { id: 'samandira', x: 52, y: 0, z: -4, parla: 2 }, { id: 'samandira', x: 113, y: 0, z: -4, parla: 2 },
      { id: 'deniz_feneri', x: 199, z: -15, yon: .3, parla: 1 }, ...[0, 1, 2, 3].map((i) => ({ id: 'kulube', x: -206 - i * 3.6, z: -26 + i * 2.5, yon: P * .5 + .2, tint: [[1, .7, .62], [.66, .85, 1.1], [1.1, 1, .6], [.7, 1.05, .75]][i] })), { id: 'kumdan_kale', x: -184.5, z: -4.6, yon: .6 }, { id: 'plaj_topu', x: -187, y: 1.45, z: -6.5 },
    ],
  },
  kiyidakiler: [{ x: -185.8, z: -5.4, yon: P * .8 }, { x: -190.5, z: -8, yon: P * 1.15 }, { x: -187.2, z: -12, yon: P * .6 }],
  fon: [
    { id: 'balina', x: [30, 150], y: -17, z: -34, boy: 15, hiz: 1.5, sal: 2.5, cirp: .7, gen: .10 }, { id: 'vatoz', x: [-130, -20], y: -7, z: -17, boy: 2.6, hiz: 1.1, n: 3, cirp: 1.9, gen: .5 }, { id: 'orkinos', x: [-60, 60], y: -9, z: -22, boy: 1.7, hiz: 3, n: 9, cirp: 7, gen: .12 }, { id: 'kaplumbaga', x: [-120, 20], y: -5, z: -13, boy: 1.5, hiz: .7, cirp: 1.7, gen: .5 },
    { id: 'cerrah', x: [-140, -60], y: -7, z: -9, boy: .6, hiz: .8, n: 9, cirp: 8, gen: .14 }, { id: 'kelebek', x: [-130, -70], y: -8.5, z: -7, boy: .5, hiz: .6, n: 8, cirp: 8, gen: .14 }, { id: 'marti', x: [-210, -60], y: 11, z: -20, boy: 1.2, hiz: 4, n: 5, cirp: 4, gen: .4, sal: 2 }, { id: 'marti', x: [90, 210], y: 12, z: -24, boy: 1.2, hiz: 3.4, n: 6, cirp: 4, gen: .4, sal: 2 }, { id: 'pelikan', x: [-120, 120], y: 9, z: -14, boy: 1.9, hiz: 5, n: 3, cirp: 2.4, gen: .3, sal: 1 },
  ],
  kural: {
    baslangic: [-112, -4],
    canlilar: [
      { tur: 'hamsi', adet: 560, grup: 70, x: [-160, 160], y: [-13, -2.5] },
      { tur: 'cerrah', adet: 34, grup: 6, x: [-150, -10], y: [-12, -3] }, { tur: 'cerrah', adet: 12, grup: 6, x: [116, 168], y: [-10, -3] }, { tur: 'kelebek', adet: 28, grup: 4, x: [-145, -10], y: [-14, -4] }, { tur: 'kelebek', adet: 12, grup: 4, x: [116, 168], y: [-12, -3] }, { tur: 'papagan', adet: 18, grup: 3, x: [-140, 45], y: [-15, -4] }, { tur: 'palyaco', adet: 18, grup: 3, x: [-134, -62] }, { tur: 'palyaco', adet: 6, grup: 3, x: [122, 160] },
      { tur: 'yengec', adet: 22, x: [-168, 45] }, { tur: 'yengec', adet: 8, x: [118, 172] }, { tur: 'denizati', adet: 14, x: [-6, 48], y: [-17, -9] }, { tur: 'vatoz', adet: 9, x: [-150, 160], y: [-20, -4] }, { tur: 'ahtapot', adet: 8, x: [-130, 160] }, { tur: 'orkinos', adet: 48, grup: 12, x: [-90, 150], y: [-20, -4] },
      { tur: 'balon', adet: 10, x: [-130, 165], y: [-16, -4] }, { tur: 'denizanasi', adet: 26, x: [-70, 130], y: [-26, -3] }, { tur: 'kilic', adet: 3, x: [0, 150], y: [-22, -5] }, { tur: 'fener', adet: 7, x: [58, 108], y: [-45, -30] }, { tur: 'kaplumbaga', adet: 5, x: [-150, 165], y: [-14, -2] }, { tur: 'yunus', adet: 3, x: [-60, 140], y: [-10, -2] }, { tur: 'marti', adet: 12, x: [-175, 175] },
    ],
    insanlar: [{ x: -166, yiyecek: 'karpuz' }, { x: -161, yiyecek: 'dondurma' }, { x: -154.5, yiyecek: 'sandvic' }, { x: -147, yiyecek: 'dondurma' }, { x: -139, yiyecek: 'karpuz' }, { x: 158, yiyecek: 'dondurma' }, { x: 164, yiyecek: 'karpuz' }],
    coplar: [{ adet: 16, x: [-165, 165], y: [-16, -.6] }],
    altinlar: [{ x: -98, y: 2.2, n: 9, dx: 1.2, yay: 3 }, { x: -122, y: -7.5, n: 8, dx: 1.2, yay: 1.4 }, { x: -76, y: -8.5, n: 9, dx: 1.2, yay: -1 }, { x: -46, y: 2.4, n: 9, dx: 1.2, yay: 3.4 }, { x: -30, y: -13, n: 11, dx: 1.2, yay: 2.5 }, { x: 8, y: -9, n: 9, dx: 0, dy: 1.1 }, { x: 26, y: -9, n: 9, dx: 0, dy: 1.1 }, { x: 46, y: 2.6, n: 9, dx: 1.2, yay: 3.6 }, { x: 62, y: -26, n: 12, dx: 1, dy: -1.3 }, { x: 84, y: -40, n: 14, dx: 1.2, yay: 2 }, { x: 132, y: -8, n: 9, dx: 1.2, yay: -1 }, { x: 150, y: 2.2, n: 9, dx: 1.2, yay: 3.2 }],
    sandiklar: [[-26.5], [-66], [33], [78], [98], [146]], inciler: [[-129], [-52], [20], [88], [156]],
    bolgeler: [[-200, -136, -40, 12, 'Kumsal'], [-136, -58, -40, 0, 'Mercan Bahçesi'], [-58, -6, -40, 0, 'Batık Koyu'], [-6, 50, -40, 0, 'Yosun Ormanı'], [50, 114, -60, -24, 'Karanlık Çukur'], [114, 200, -40, 12, 'Fener Adası']],
    gorevler: [
      { metin: '15 hamsi ye', tur: 'ye', hedef: 'hamsi', adet: 15, odul: 15 }, { metin: 'Havaya 3 metre sıçra', tur: 'sicra', hedef: 3, adet: 1, odul: 15 }, { metin: 'Batık Koyu’nu bul', tur: 'bolge', hedef: 'Batık Koyu', adet: 1, odul: 20 },
      { metin: 'Bir hazine sandığı aç', tur: 'sandik', adet: 1, odul: 25 }, { metin: '10’lu seri yap', tur: 'seri', adet: 10, odul: 20 }, { metin: '4 yengeç ye', tur: 'ye', hedef: 'yengec', adet: 4, odul: 20 }, { metin: 'Bir martı kap', tur: 'ye', hedef: 'marti', adet: 1, odul: 30 }, { metin: 'İnci bul', tur: 'inci', adet: 1, odul: 30 }, { metin: '3 simit patlat', tur: 'ye', hedef: 'insan', adet: 3, odul: 30 },
      { metin: 'Yosun Ormanı’nı gez', tur: 'bolge', hedef: 'Yosun Ormanı', adet: 1, odul: 25 }, { metin: 'Havaya 7 metre sıçra', tur: 'sicra', hedef: 7, adet: 1, odul: 40 }, { metin: '3 vatoz ye', tur: 'ye', hedef: 'vatoz', adet: 3, odul: 40 }, { metin: 'Karanlık Çukur’a in', tur: 'bolge', hedef: 'Karanlık Çukur', adet: 1, odul: 50 }, { metin: '20’li seri yap', tur: 'seri', adet: 20, odul: 60 }, { metin: '5 orkinos ye', tur: 'ye', hedef: 'orkinos', adet: 5, odul: 60 }, { metin: 'Bütün incileri topla', tur: 'inci', adet: 4, odul: 120 }, { metin: 'Bir kılıç balığı ye', tur: 'ye', hedef: 'kilic', adet: 1, odul: 100 },
    ],
  },
});
