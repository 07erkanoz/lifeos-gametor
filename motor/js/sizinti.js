import { mulberry } from './math.js';

// Her açıklıkta ilk çarpılan yüzeyi bul. İskele altındaki sızıntı ayrı bir kaynak.
export function sizintilar(b) {
  const rast = mulberry(b.tohum + 1660);
  const kaynak = [];
  const ara = b.o.damlaAralik ?? (b.tema === 'sarnic' && b.suVar ? 5 : 0);
  if (!Number.isInteger(ara) || ara < 0) throw new RangeError('damlaAralik');
  const sec = (c, hedef) => {
    const yollar = [];
    let ust;
    for (let r = 0; r <= b.h; r++) {
      const y = b.h - r;
      const su = b.suVar && y <= b.su;
      const tahta = b.al(c, r) === '=';
      if (!su && !tahta && !b.kaya(c, r)) continue;
      const alt = su ? b.su : y;
      if (ust != null && ust - alt >= 1.1 && (hedef == null || (hedef <= ust && hedef >= alt)))
        yollar.push({ ust, alt, su, tahta });
      if (su) break;
      ust = y - (tahta ? 0.09 : 1);
    }
    return yollar;
  };
  const ekle = (x, yol) => {
    if (!yol) return;
    kaynak.push({ ...yol, x, z: 0.18 + rast() * 0.43, t: -rast() * 4, rast });
  };
  const elle = b.bul('D');
  for (const d of elle) ekle(d.x, sec(d.c, d.y)[0] ?? sec(d.c).at(-1));
  if (ara)
    for (let c = 2; c < b.w - 1; c += ara) {
      const son = Math.min(c + ara, b.w - 1),
        aday = [];
      if (elle.some((d) => d.c >= c && d.c < son)) continue;
      for (let i = c; i < son; i++) {
        if (b.siperler.some((s) => Math.abs(s.x - i - 0.5) < s.r + 0.28)) continue;
        for (const yol of sec(i)) aday.push({ i, yol, puan: (yol.su ? 1.5 : 0) + rast() });
      }
      aday.sort((a, b) => b.puan - a.puan);
      const a = aday[0];
      if (a) ekle(a.i + 0.28 + rast() * 0.44, a.yol);
      // Uzun düşüş de görünsün, ancak iskelenin içinden geçmesin.
      const uzun = aday.find((q) => q.i !== a.i && q.yol.ust - q.yol.alt > 4);
      if (a?.yol.su && uzun) ekle(uzun.i + 0.5, uzun.yol);
    }
  return kaynak;
}

export function damlaAdim(d, dt, engeller, carp) {
  d.t += dt;
  if (d.t < 0) return;
  const y = d.ust - 4.905 * d.t * d.t;
  let alt = d.alt;
  for (const e of engeller) {
    if (d.x >= e.x0 && d.x <= e.x1 && e.y1 <= d.ust && e.y1 <= (d.y ?? d.ust)) alt = Math.max(alt, e.y1);
  }
  if (y > alt) {
    d.y = y;
    return;
  }
  carp(alt, d.su && alt === d.alt);
  d.t = -2.6 - d.rast() * 4.1;
  d.y = undefined;
}
