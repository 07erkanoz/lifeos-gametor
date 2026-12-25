// Balık sürüsü (boids). Alanlar düz dizilerde durur; komşuluk ızgarayla bulunur, balıkların yönü dört adımda bir, sırayla hesaplanır; uzak sürü sekiz adımda bir ilerler.
//   const s = new Suru(dunya, { tur: 'hamsi', n: 80, ev: [0, -8] }); s.adim(dt, t, [{ p, v }]); s.sil(i)
// Çizici: s.n, s.sag[i], s.x/y/z, önceki kare s.px/py/pz, hız s.vx/vy/vz, s.faz, s.boyu[i] (metre), s.korku[i] 0..1. Sınır kutusu: s.kutu [x0, x1, y0, y1], merkez s.mx, s.my.
import { clamp, mulberry } from './math.js';
export const SURU = { tur: 'hamsi', n: 60, ev: [0, -8], gez: [9, 2.5], hiz: 2.4, kacHiz: 6.6, gor: 5, boy: .36, ara: .55, z: [-2.5, 1.2], dog: 14, uzak: 34, tohum: 1 };
const H = 256, UZAK_ADIM = 8;
export class Suru {
  constructor(dunya, s = {}) {
    this.w = dunya; this.s = { ...SURU, ...s }; const n = this.n = this.s.n; this.tur = this.s.tur; this.r = mulberry(this.s.tohum * 7919 + 13);
    for (const k of ['x', 'y', 'z', 'vx', 'vy', 'vz', 'px', 'py', 'pz', 'faz', 'korku', 'bekle', 'boyu', 'zev']) this[k] = new Float32Array(n);
    this.sag = new Uint8Array(n); this.bas = new Int16Array(H); this.sonraki = new Int16Array(n); this.kutu = [0, 0, 0, 0]; this.R = Math.max(1.2, this.s.ara * Math.sqrt(n) * .62); this.f1 = this.r() * 6.28; this.f2 = this.r() * 6.28;
    this.sira = Math.floor(this.r() * UZAK_ADIM); this.mx = this.hx = this.s.ev[0]; this.my = this.hy = this.s.ev[1]; this.hedef(0);
    for (let i = 0; i < n; i++) { this.zev[i] = this.s.z[0] + (this.s.z[1] - this.s.z[0]) * this.r(); this.boyu[i] = this.s.boy * (.82 + .36 * this.r()); this.koy(i, this.hx, this.hy); } this.izgara();
  }
  hedef(t) { const { s, w } = this, x = clamp(s.ev[0] + s.gez[0] * Math.sin(t * .11 + this.f1), w.x0 + 4, w.x1 - 4), alt = w.taban(x) + 1.2 + this.R * .4, ust = w.su(x, t) - 1 - this.R * .4; this.ust = w.su(x, t) - .55; this.hx = x; this.hy = alt < ust ? clamp(s.ev[1] + s.gez[1] * Math.sin(t * .17 + this.f2), alt, ust) : (alt + ust) / 2; }
  koy(i, mx, my) {
    const a = this.r() * 6.283, d = Math.sqrt(this.r()) * this.R * .8, x = clamp(mx + Math.cos(a) * d, this.w.x0 + 1, this.w.x1 - 1), alt = this.w.taban(x) + .3, y = Math.max(alt, Math.min(this.ust, my + Math.sin(a) * d * .6));
    this.x[i] = this.px[i] = x; this.y[i] = this.py[i] = y; this.z[i] = this.pz[i] = this.zev[i]; this.vx[i] = (this.r() - .5) * this.s.hiz; this.vy[i] = 0; this.vz[i] = 0; this.faz[i] = this.r() * 6.28; this.korku[i] = 0; this.sag[i] = 1;
  }
  sil(i, sure = this.s.dog) { this.sag[i] = 0; this.bekle[i] = sure * (.7 + .6 * this.r()); this.kalan--; }
  hucre(x, y) { return (Math.floor(x / this.hc) * 73 + Math.floor(y / this.hc) * 151) & H - 1; }
  izgara() {
    this.hc = this.s.ara * 2; const { x, y, bas, sonraki, sag, n, kutu } = this; bas.fill(-1); let mx = 0, my = 0, k = 0, a = 1e9, b = -1e9, c = 1e9, d = -1e9;
    for (let i = 0; i < n; i++) if (sag[i]) { const X = x[i], Y = y[i], h = this.hucre(X, Y); sonraki[i] = bas[h]; bas[h] = i; mx += X; my += Y; k++; if (X < a) a = X; if (X > b) b = X; if (Y < c) c = Y; if (Y > d) d = Y; }
    this.kalan = k; if (k) { this.mx = mx / k; this.my = my / k; kutu[0] = a; kutu[1] = b; kutu[2] = c; kutu[3] = d; } else { this.mx = this.hx; this.my = this.hy; kutu[0] = kutu[1] = this.hx; kutu[2] = kutu[3] = this.hy; }
  }
  // avcilar: [{ p: [x, y], v: [vx, vy] }]; dönen: sürü bu adımda ilerledi mi
  adim(dt, t, avcilar = []) {
    const { x, y, z, vx, vy, vz, faz, n } = this; this.sira++; let yakin = 1e9; for (const a of avcilar) yakin = Math.min(yakin, Math.hypot(a.p[0] - this.mx, a.p[1] - this.my)); this.yakin = yakin; const uzak = yakin > 44 + this.R; this.uzakta = uzak;
    let kat = 4, k = this.sira & 3; if (uzak) { if (this.sira % UZAK_ADIM) return false; dt *= UZAK_ADIM; kat = 2; k = this.sira / UZAK_ADIM & 1; }
    if (k === 0) { this.izgara(); this.hedef(t); }
    for (let i = k; i < n; i += kat) if (this.sag[i]) this.yonelt(i, dt * kat, avcilar); else if ((this.bekle[i] -= dt * kat) <= 0 && yakin > this.s.uzak + this.R * 1.5) this.koy(i, this.mx, this.my);
    if (!uzak) { this.px.set(x); this.py.set(y); this.pz.set(z); }
    for (let i = 0; i < n; i++) { const a = vx[i], b = vy[i]; x[i] += a * dt; y[i] += b * dt; z[i] += vz[i] * dt; faz[i] += dt * (5 + 4.5 * (Math.abs(a) + Math.abs(b))); }
    if (uzak) { this.px.set(x); this.py.set(y); this.pz.set(z); } return true;
  }
  yonelt(i, dt, avcilar) {
    const { x, y, z, vx, vy, vz, s, bas, sonraki } = this, X = x[i], Y = y[i], Z = z[i], ara2 = s.ara * s.ara, gor2 = ara2 * 4; let ax = 0, ay = 0, az = 0, cx = 0, cy = 0, hx = 0, hy = 0, k = 0;
    ara: for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let j = bas[this.hucre(X + a * this.hc, Y + b * this.hc)]; j >= 0; j = sonraki[j]) {
      if (j === i) continue; const dx = X - x[j], dy = Y - y[j], dz = Z - z[j], d2 = dx * dx + dy * dy + dz * dz * .5; if (d2 > gor2) continue;
      if (d2 < ara2) { const q = (1 - d2 / ara2) * 9; const m = 1 / Math.sqrt(d2 + 1e-4); ax += dx * m * q; ay += dy * m * q; az += dz * m * q * .5; } cx += dx; cy += dy; hx += vx[j]; hy += vy[j]; if (++k > 8) break ara;
    }
    let ko = Math.max(0, this.korku[i] - dt / 1.7), rahat = 1 - ko, zev = this.zev[i];
    if (k) { ax += (hx / k - vx[i]) * 1.6 * (1 - ko * .5) - cx / k * 1.5 * rahat; ay += (hy / k - vy[i]) * 1.6 * (1 - ko * .5) - cy / k * 1.5 * rahat; }
    const ex = this.hx - X, ey = this.hy - Y, ed = Math.hypot(ex, ey * 1.5) + 1e-4, ek = clamp((ed / this.R - .35) * 4, 0, 9) * (rahat * .85 + .15); ax += ex / ed * ek - vx[i] * .5; ay += ey / ed * ek - vy[i] * .7;
    for (const o of avcilar) { // avcının yolundan iki yana patla
      const dx = X - o.p[0], dy = Y - o.p[1], d = Math.hypot(dx, dy) + 1e-3; if (d > s.gor) continue; const g = 1 - d / s.gor, h = Math.hypot(o.v[0], o.v[1]) + .5, yan = (o.v[0] * dy - o.v[1] * dx > 0 ? 1 : -1) * Math.min(1, h / 5), it = 14 + 46 * g; ko = Math.max(ko, Math.min(1, g * 2.2)); ax += (dx / d - o.v[1] / h * yan * .9) * it; ay += (dy / d + o.v[0] / h * yan * .9) * it; zev *= .3;
    }
    this.korku[i] = ko; let a = vx[i] + ax * dt, b = vy[i] + ay * dt; const h = Math.hypot(a, b) + 1e-5, azami = s.hiz * 1.35 + (s.kacHiz - s.hiz * 1.35) * ko; let q = h > azami ? azami / h : 1; if (h < s.hiz) q = 1 + Math.min(.5, (s.hiz / h - 1) * dt * 2); a *= q; b *= q;
    const alt = this.w.taban(X) + .3, ust = Math.max(alt, this.ust); if (Y < alt + 1) b += (alt + 1 - Y) * 9 * dt; if (Y > ust - .8) b -= (Y - ust + .8) * 9 * dt; if (Y < alt) { y[i] = alt; if (b < 0) b = -b * .3; } else if (Y > ust) { y[i] = ust; if (b > 0) b = -b * .3; }
    if (X < this.w.x0 + 1) { x[i] = this.w.x0 + 1; a = Math.abs(a); } else if (X > this.w.x1 - 1) { x[i] = this.w.x1 - 1; a = -Math.abs(a); }
    vx[i] = a; vy[i] = b; vz[i] = clamp(vz[i] + (az + (zev - Z) * 5 - vz[i] * 3) * dt, -3, 3); if (Z < s.z[0]) { z[i] = s.z[0]; vz[i] = Math.max(0, vz[i]); } else if (Z > s.z[1]) { z[i] = s.z[1]; vz[i] = Math.min(0, vz[i]); }
  }
}
