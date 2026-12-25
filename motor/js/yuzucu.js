// Suda yüzen, hızla yüzeye çıkınca havaya fırlayan gövde (köpek balığı, yunus, denizaltı). Çizim bilmez. z = 0 düzleminde çalışır.
//   const b = new Yuzucu(dunya, { boy: 2, hiz: 9 }); b.dinle((ad, veri) => ...); b.adim(1 / 120, { x, y, hizlan })
// dunya: { taban(x), su(x, t), x0, x1, engeller?: [{ x, y, r }], akinti?(x, y, t) → [vx, vy] }
// Çizim: gövdeyi `donuk` ile y ekseninde (1 sağa, -1 sola bakar), `egim` ile burnundan yukarı döndür; prev ile p arasında ara değer al. `aci` hız yönüdür, yön değişirken sıçrar.
import { clamp, lerp } from './math.js';
export const YUZUCU = { boy: 2, hiz: 9, hizliKat: 1.55, ivme: 40, atik: 1, donus: 9, sicrama: 3.5, suzul: .55, yuzdur: .35, dolum: 3.6, bosalim: 4.5 };
export class Yuzucu {
  // hiz: normal azami hız (m/sn), sicrama: o hızla dik çıkınca yükseklik (yerçekimi bundan bulunur), atik: yön değiştirme çevikliği, yuzdur: girdisizken yükselme (m/sn², eksi olabilir)
  constructor(dunya, s = {}) { this.w = dunya; this.s = { ...YUZUCU, ...s }; this.L_ = []; this.kat = 1; this.n_ = [0, 1]; this.yer(0, -5); }
  dinle(f) { this.L_.push(f); return () => this.L_.splice(this.L_.indexOf(f), 1); }
  ol(ad, v) { for (const f of this.L_) f(ad, v); }
  get g() { const s = this.s; return s.hiz * s.hiz / (2 * s.sicrama); }
  get hizi() { return Math.hypot(this.v[0], this.v[1]); }
  yer(x, y, yon = 1) {
    Object.assign(this, { p: [x, y], v: [0, 0], aci: yon > 0 ? 0 : Math.PI, egim: 0, yon, donuk: yon, yatis: 0, faz: 0, genlik: .3, t: 0, enerji: 1, yorgun: false, hizli: false, kumT: 0, yuk: 0 });
    this.suda = y < this.w.su(x, 0); this.prev = { p: [x, y], aci: this.aci, egim: 0, donuk: yon, yatis: 0, faz: 0, genlik: .3 }; return this;
  }
  adim(dt, i = {}) {
    const { p, v, s, w } = this, e = this.prev; e.p[0] = p[0]; e.p[1] = p[1]; e.aci = this.aci; e.egim = this.egim; e.donuk = this.donuk; e.yatis = this.yatis; e.faz = this.faz; e.genlik = this.genlik;
    dt = Math.min(dt, 1 / 30); this.t += dt; this.kumT = Math.max(0, this.kumT - dt);
    let ix = i.x || 0, iy = i.y || 0, im = Math.hypot(ix, iy); if (!(im < 1e6)) ix = iy = im = 0; if (im > 1) { ix /= im; iy /= im; im = 1; }
    if (i.dumen && im > 0) { // çocuk dostu dümen: yataya yakın açı tam yatay sayılır, az itmek de tam yüzdürür
      if (im < .14) ix = iy = im = 0; else { const a = Math.atan2(Math.abs(iy), Math.abs(ix)), q = Math.max(0, (a - .22) / (Math.PI / 2 - .22)) * Math.PI / 2, m = Math.min(1, .55 + im * .6); ix = Math.sign(ix) * Math.cos(q) * m; iy = Math.sign(iy) * Math.sin(q) * m; im = m; } }
    const ister = (i.hizlan || 0) > .5 && im > .1; if (this.enerji <= 0) this.yorgun = true; else if (this.enerji > .22) this.yorgun = false;
    this.hizli = ister && this.suda && !this.yorgun; if (this.hizli) this.enerji = Math.max(0, this.enerji - dt / s.bosalim); else if (this.suda) this.enerji = Math.min(1, this.enerji + dt / s.dolum);
    const azami = s.hiz * this.kat * (this.hizli ? s.hizliKat : 1);
    if (this.suda) {
      if (im > .05) { // girilen yönde hedef hıza ivme; o yöne dik kayma daha çabuk söner
        const ux = ix / im, uy = iy / im, boyuna = v[0] * ux + v[1] * uy, fark = azami * im - boyuna, kb = fark > 0 ? s.ivme / s.hiz * (this.hizli ? 1.5 : 1) : 1.6, ke = 1 - Math.exp(-dt * 5.5 * s.atik), a = fark * (1 - Math.exp(-dt * kb));
        const ex = v[0] - ux * boyuna, ey = v[1] - uy * boyuna; v[0] += ux * a - ex * ke; v[1] += uy * a - ey * ke;
      } else { const cx = Math.cos(this.aci), cy = Math.sin(this.aci), b = v[0] * cx + v[1] * cy, kb = Math.exp(-dt * s.suzul), ke = Math.exp(-dt * 3.2), ex = v[0] - cx * b, ey = v[1] - cy * b; v[0] = cx * b * kb + ex * ke; v[1] = (cy * b * kb + ey * ke) * Math.exp(-dt * 1.8) + s.yuzdur * dt; }   // bırakınca dikey hız çabuk söner, yatay süzülür
    } else v[1] -= this.g * dt;
    // yüzeye ve tabana yaklaşırken dikey hız yumuşar; dümenle yalnız hızlanırken havaya fırlar
    if (this.suda) { if (v[1] > 0 && !this.hizli && (i.dumen || !(iy > .8))) v[1] = Math.min(v[1], Math.max(0, w.su(p[0], this.t) - s.boy * .1 - p[1]) * 4 + .4); else if (v[1] < 0) v[1] = Math.max(v[1], -Math.max(0, p[1] - w.taban(p[0]) - s.boy * .16) * 5 - 1.2); }
    p[0] += v[0] * dt; p[1] += v[1] * dt;
    if (this.suda && w.akinti) { const a = w.akinti(p[0], p[1], this.t); if (a) { p[0] += a[0] * dt; p[1] += a[1] * dt; } }
    if (p[0] < w.x0 + s.boy) { p[0] = w.x0 + s.boy; v[0] = Math.max(0, v[0]); } else if (p[0] > w.x1 - s.boy) { p[0] = w.x1 - s.boy; v[0] = Math.min(0, v[0]); }
    this.carp(); this.yuzey();
    // duruş: yüz yönü, burun eğimi, yatış, kuyruk
    const h = this.hizi, yk = this.suda && im > .2 ? ix * 6 : v[0]; if (Math.abs(yk) > .8) this.yon = yk > 0 ? 1 : -1;
    const bos = this.suda && im <= .05, eg = bos ? clamp(Math.atan2(v[1], Math.abs(v[0]) + 1.5), -.3, .3) : h > .6 ? Math.atan2(v[1], Math.abs(v[0]) + (v[0] * this.yon < 0 ? 2 : 1e-6)) : 0, once = this.egim, hizlilik = bos ? 2.6 : h > .6 ? s.donus * (this.suda ? 1 : .8) * s.atik : 1.6;
    this.egim += (eg - this.egim) * (1 - Math.exp(-dt * hizlilik)); this.donuk += (this.yon - this.donuk) * (1 - Math.exp(-dt * 8 * s.atik)); if (h > .05) this.aci = Math.atan2(v[1], v[0]);
    this.yatis += (clamp((this.egim - once) / dt * .16 + (this.yon - this.donuk) * .35, -.7, .7) - this.yatis) * (1 - Math.exp(-dt * 6));
    this.faz += dt * (this.suda ? 2.4 + 9.5 * h / (s.hiz + s.boy) * (im > .05 ? 1 : .5) : 7); const gl = this.suda ? clamp(.25 + .6 * h / s.hiz, .25, 1.15) * (im > .05 ? 1 : .6) : .8; this.genlik += (gl - this.genlik) * (1 - Math.exp(-dt * 5));
  }
  yuzey() {
    const { p, v, s, w } = this, y = w.su(p[0], this.t), ust = y - s.boy * .1; this.suY = y;
    if (this.suda && p[1] > ust) {
      if (v[1] > 3) { if (p[1] > y) { this.suda = false; this.yuk = 0; this.ol('cikti', { x: p[0], y, guc: clamp(v[1] / 14, .1, 1.5) }); } }
      else { p[1] = ust; if (v[1] > 0) v[1] = 0; }   // yavaşken sırtı yüzeyde kalır
    } else if (!this.suda) {
      this.yuk = Math.max(this.yuk, p[1] - y); if (p[1] < y && v[1] <= 0) {
        const h = this.hizi || 1, dik = Math.abs(v[1]) / h, uyum = Math.abs(Math.cos(this.egim - Math.atan2(v[1], v[0] * this.yon))), kal = lerp(.5, .93, clamp(dik * uyum, 0, 1)); v[0] *= kal; v[1] *= kal; this.suda = true; this.ol('girdi', { x: p[0], y, guc: clamp(h * dik / 14, .1, 1.5), yuk: this.yuk });
      }
    }
  }
  egimT(x) { return (this.w.taban(x + .2) - this.w.taban(x - .2)) / .4; }
  carp() {
    const { p, v, s, w } = this, r = s.boy * .16;
    if (w.engeller) for (const o of w.engeller) { const dx = p[0] - o.x, R = o.r + r; if (dx > R || dx < -R) continue; const dy = p[1] - o.y, d2 = dx * dx + dy * dy; if (d2 >= R * R) continue; const d = Math.sqrt(d2), nx = d > 1e-4 ? dx / d : 0, ny = d > 1e-4 ? dy / d : 1; this.it(nx, ny, R - d); }
    let yer = w.taban(p[0]); for (let n = 0; n < 3 && p[1] < yer + r; n++) {
      const m = this.egimT(p[0]), k = 1 / Math.hypot(m, 1), su = w.su(p[0], this.t);
      if (su - yer < r * 1.7) { // kumsal: denize doğru zıpla
        let yon = 0; for (const u of [2, 6, 15, 40, 90]) { const a = w.taban(Math.max(w.x0, p[0] - u)), b = w.taban(Math.min(w.x1, p[0] + u)); if (Math.min(a, b) < su - 1 || Math.abs(a - b) > .4) { yon = a < b ? -1 : 1; break; } }
        p[1] = yer + r; v[0] = (yon || -this.yon) * 5.5; v[1] = 5; this.suda = false; if (!this.kumT) { this.yuk = 0; this.ol('kum', { x: p[0], y: yer }); } this.kumT = .8; return;
      }
      this.it(-m * k, k, (yer + r - p[1]) * k + 1e-4); yer = w.taban(p[0]);
    }
    if (p[1] < yer + r * .5) { p[0] = this.prev.p[0]; p[1] = Math.max(this.prev.p[1], w.taban(p[0]) + r); v[0] *= -.2; v[1] *= .3; }
  }
  it(nx, ny, d) { const { p, v } = this; p[0] += nx * d; p[1] += ny * d; const vn = v[0] * nx + v[1] * ny; if (vn < 0) { v[0] -= vn * nx; v[1] -= vn * ny; v[0] *= .998; v[1] *= .998; } }
}
