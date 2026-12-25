// Sahne bloğundaki dizi boyuyla aynı. Gölge haritası bütçesi bağımsızdır.
export const ISIK_SINIR = 40;
const yumusak = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));

export function isikAlani(kaynaklar, x, yariEn, sinir = ISIK_SINIR) {
  const aday = [];
  for (const l of kaynaklar) {
    if (!(l.guc > 0 && l.r > 0)) continue;
    // Uzak sıraların perspektifte kapladığı daha geniş alanı da koru.
    const d = Math.abs(l.p[0] - x);
    const kenar = yariEn + Math.max(0, -l.p[2]) * 0.65 + Math.min(14, l.r);
    const w = yumusak((kenar + 6 - d) / 6);
    if (!w) continue;
    const q = (w * (l.oncelik ?? 1) * Math.sqrt(l.guc)) / (1 + (d / 10) ** 2);
    aday.push({ l, w, q });
  }
  aday.sort((a, b) => b.q - a.q);
  // Aşırı yoğun bölgelerde son yuvaya girecek kaynağı sıfırdan yükselt.
  const esik = Math.min(aday[sinir]?.q ?? 0, (aday[0]?.q ?? 0) * 0.75);
  const pay = new Map();
  for (const { l, w, q } of aday.slice(0, sinir))
    pay.set(l, w * (esik > 0 ? yumusak((q / esik - 1) * 3) : 1));
  return pay;
}

// Sıralama değiştiğinde eski gölge önce ızgara gölgesine çözülür.
// Her kare yeniden oluşturulan ışıklar için kalıcı anahtar verilebilir.
export class GolgeSecimi {
  sec(pay, sinir, zaman) {
    const ilk = this.t == null;
    const adim = ilk ? 1 : Math.min(0.3, Math.max(0, zaman - this.t) / 0.16);
    this.t = zaman;
    const elde = this.elde ?? new Map();
    const aday = new Map();
    for (const [l, w] of pay) {
      if (!l.golge || !w) continue;
      const id = l.anahtar ?? l.ad ?? l;
      aday.set(aday.has(id) ? l : id, l);
    }
    const istek = new Set([...aday.keys()].slice(0, sinir));
    const yeni = new Map();
    for (const [id, w] of elde) {
      if (!aday.has(id)) continue;
      const v = istek.has(id) ? Math.min(1, w + adim) : w - adim;
      if (v > 0) yeni.set(id, v);
    }
    for (const id of istek) {
      if (yeni.size >= sinir) break;
      if (!yeni.has(id)) yeni.set(id, adim);
    }
    this.elde = yeni;
    return new Map([...yeni].map(([id, w]) => [aday.get(id), w]));
  }
}

// Durağan kaynaklar için 3B yayınım ızgarası. Aynı alanı kamera ve su aynası okur.
// X,Y bölüm boyunda, Z ise -36..6 m. Hareketli ışıklar karelik yayılmada kalır.
export function ortamHacmi(b) {
  const w = Math.min(256, Math.ceil(b.w / 2)),
    h = Math.min(128, Math.ceil(b.h / 2)),
    d = 21;
  const say = w * h * d,
    engel = new Uint8Array(say),
    girdi = new Float32Array(say * 3);
  const id = (x, y, z) => (z * h + y) * w + x;
  for (let z = 0; z < d; z++)
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const i = id(x, y, z),
          px = ((x + 0.5) * b.w) / w,
          py = ((y + 0.5) * b.h) / h,
          pz = z * 2 - 35;
        if (pz >= -2.4 && pz <= 1 && b.kati(px, py)) engel[i] = 1;
        if (engel[i]) continue;
        for (const l of b.isiklar) {
          if (l.koni || l.guc <= 0) continue;
          const q = (l.p[0] - px) ** 2 + (l.p[1] - py) ** 2 + (l.p[2] - pz) ** 2;
          if (q > 22) continue;
          const a = l.guc * 0.038 * Math.exp(-q * 0.28);
          for (let k = 0; k < 3; k++) girdi[3 * i + k] += a * l.renk[k];
        }
        // Kuyu ağzındaki dağınık gün ışığı, dar doğrudan huzmeden bağımsızdır.
        if (py > b.h - 10 && pz > -14)
          for (const x of b.kuyular) {
            const a = Math.exp(-((px - x) ** 2 + (py - b.h + 4) ** 2 + (pz + 4) ** 2) * 0.057) * 0.085;
            const renk = b.o.kuyuRenk ?? [1, 0.68, 0.44];
            for (let k = 0; k < 3; k++) girdi[3 * i + k] += a * renk[k];
          }
      }
  let a = girdi.slice(),
    c = new Float32Array(a.length);
  for (let adim = 0; adim < 10; adim++) {
    for (let i = 0; i < say; i++) {
      if (engel[i]) continue;
      const x = i % w,
        y = Math.floor(i / w) % h;
      for (let k = 3 * i; k < 3 * i + 3; k++) {
        const v =
          (x > 0 ? a[k - 3] : 0) +
          (x < w - 1 ? a[k + 3] : 0) +
          (y > 0 ? a[k - w * 3] : 0) +
          (y < h - 1 ? a[k + w * 3] : 0) +
          (i >= w * h ? a[k - w * h * 3] : 0) +
          (i < say - w * h ? a[k + w * h * 3] : 0);
        c[k] = girdi[k] + v * 0.142;
      }
    }
    [a, c] = [c, a];
  }
  const veri = new Uint8Array(say * 4);
  for (let i = 0; i < say; i++)
    for (let k = 0; k < 3; k++) veri[4 * i + k] = Math.round(255 * Math.sqrt(Math.min(1, a[3 * i + k])));
  return { w, h, d, veri };
}
