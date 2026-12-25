// Ortak dünya alanı. +Y yukarı, metre, saniye, kg. Örnekleme yan etkisizdir.
const sakin = [0, 0, 0];
function vektor(v, ad) {
  if (!Array.isArray(v) || v.length !== 3 || !v.every(Number.isFinite)) throw new TypeError(ad);
  return [...v];
}
function sayi(v, ad, min = 0) {
  if (!Number.isFinite(v) || v < min) throw new RangeError(ad);
  return v;
}

export class Cevre {
  constructor({ ruzgar = sakin, hamle = 0, su, kar } = {}) {
    this.ruzgar = vektor(ruzgar, 'ruzgar');
    this.hamle = sayi(hamle, 'hamle');
    if (su) {
      this.kot = sayi(su.kot, 'su.kot', -Infinity);
      this.yogunluk = sayi(su.yogunluk ?? 1000, 'su.yogunluk', 1);
      this.akinti = vektor(su.akinti ?? sakin, 'su.akinti');
      this.dalgalar = (su.dalgalar ?? []).map(({ yon, genlik, boy, faz = 0 }) => {
        if (!Array.isArray(yon) || yon.length !== 2 || !yon.every(Number.isFinite) || !Math.hypot(...yon))
          throw new RangeError('dalga.yon');
        const k = (2 * Math.PI) / sayi(boy, 'dalga.boy', 0.01);
        const [x, z] = yon.map((u) => u / Math.hypot(...yon));
        return {
          x,
          z,
          k,
          w: Math.sqrt(9.81 * k),
          a: sayi(genlik, 'dalga.genlik'),
          faz: sayi(faz, 'dalga.faz', -Infinity),
        };
      });
    }
    if (kar)
      this.kar = {
        tabaka: sayi(kar.tabaka ?? 0, 'kar.tabaka'),
        yagis: sayi(kar.yagis ?? 0, 'kar.yagis'),
        erime: sayi(kar.erime ?? 0, 'kar.erime'),
        surtunme: sayi(kar.surtunme ?? 0.25, 'kar.surtunme'),
      };
  }

  esinti([x, y, z], t) {
    const g =
      1 + this.hamle * (0.65 * Math.sin(t * 1.3 - x * 0.09 - z * 0.07) + 0.35 * Math.sin(t * 3.7 + y * 0.2));
    return this.ruzgar.map((v) => v * g);
  }

  // Derin su için doğrusal dalga toplamı. Hız, derinlik arttıkça sönümlenir.
  su([x, y, z], t) {
    if (this.kot === undefined) return null;
    let kot = this.kot,
      dx = 0,
      dz = 0;
    const hiz = [...this.akinti];
    for (const d of this.dalgalar) {
      const f = d.k * (d.x * x + d.z * z) - d.w * t + d.faz;
      const s = Math.sin(f),
        c = Math.cos(f),
        v = d.a * d.w * Math.exp(d.k * Math.min(0, y - this.kot));
      kot += d.a * c;
      dx += d.k * d.a * s * d.x;
      dz += d.k * d.a * s * d.z;
      hiz[0] += v * c * d.x;
      hiz[1] += v * s;
      hiz[2] += v * c * d.z;
    }
    const l = Math.hypot(dx, 1, dz);
    return { kot, hiz, normal: [dx / l, 1 / l, dz / l], yogunluk: this.yogunluk };
  }

  karKalinligi(t) {
    return this.kar ? Math.max(0, this.kar.tabaka + (this.kar.yagis - this.kar.erime) * t) : 0;
  }

  // Beş santimetrede taban malzemesinden karın sürtünmesine geçiş tamamlanır.
  zeminSurtunme(mu, t) {
    if (!this.kar) return mu;
    return mu + (this.kar.surtunme - mu) * Math.min(1, this.karKalinligi(t) / 0.05);
  }
}
