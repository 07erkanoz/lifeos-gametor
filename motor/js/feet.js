// Ayak yerleştirme: basan ayak yerinde kalır, öteki yay çizerek öne gider; zemin kotuna ve eğime oturur. Karakter kaymaz, havada asılı durmaz.
import * as M from './math.js'; const { clamp, lerp } = M;
export class Feet {
  // hips: [[x, y, z], ...] gövdeye göre kalça noktaları (ileri -Z); len: bacak boyu; stride: en uzun adım; lift: ayağın kalkışı
  constructor(world, { hips = [[-.17, .47, 0], [.17, .47, 0]], len = .46, stride = .62, lift = .16 } = {}) { Object.assign(this, { world, hips, len, stride, lift }); this.f = null; this.bob = 0; }
  reset() { this.f = null; }
  // c: Character; pose: çizimde kullanılan {p, q}. Dönen: [{hip, foot, n, q (ayağın dönüşü), leg (bacak matrisi; model kökten -Y yönünde boy 1)}]
  update(dt, c, { p, q }) {
    const v = c.v, sp = Math.hypot(v[0], v[2]), on = c.on, base = c.base, yer = (x, z) => { if (base) return [p[1], [0, 1, 0]]; const g = this.world.ground(x, z, p[1] + .45, {}).y, y = Math.abs(g - p[1]) < .4 ? g : p[1], e = .12, h = (a, b) => this.world.height(a, b); return [y, M.norm([h(x - e, z) - h(x + e, z), 2 * e, h(x, z - e) - h(x, z + e)])]; };
    const home = this.hips.map((h) => { const w = M.add(p, M.qrot(q, [h[0], 0, h[2]])); return [w[0], w[2]]; }), T = clamp(.55 * this.stride / Math.max(sp, .5), .07, .24); this.f ??= home.map(([x, z]) => ({ p: [x, yer(x, z)[0], z], t: 1, n: [0, 1, 0], yaw: c.yaw }));
    this.f.forEach((f, i) => {
      if (base?.vel) f.p = M.mad(f.p, base.vel, dt); const [hx, hz] = home[i]; f.n0 = f.n;
      if (!on) { const w = M.add(p, M.qrot(q, [this.hips[i][0], this.hips[i][1] - this.len * .82, (i ? -1 : 1) * .12 * Math.min(1, sp)])); f.p = f.p.map((a, k) => lerp(a, w[k], 1 - Math.exp(-dt * 26))); f.t = 1; f.air = 1; f.yaw = c.yaw; f.n = [0, 1, 0]; return; }
      if (f.air) { f.air = 0; const [y, n] = yer(f.p[0], f.p[2]); f.p[1] = y; f.n = n; }
      const lead = T * .9, tx = hx + v[0] * lead, tz = hz + v[2] * lead, d = Math.hypot(f.p[0] - hx, f.p[2] - hz), geri = (f.p[0] - hx) * v[0] + (f.p[2] - hz) * v[2] < 0, busy = this.f.some((o, k) => k !== i && o.t < (sp > 3 ? .55 : 1));
      if (f.t >= 1 && !busy && ((sp > .3 && geri && d > Math.min(this.stride * .5, .08 + sp * .09)) || (sp <= .3 && d > .09) || d > this.stride)) { f.t = 0; f.a = [...f.p]; }
      if (f.t < 1) { f.t = Math.min(1, f.t + dt / T); const s = f.t * f.t * (3 - 2 * f.t), x = lerp(f.a[0], tx, s), z = lerp(f.a[2], tz, s), [y, n] = yer(x, z); f.p = [x, Math.max(y, lerp(f.a[1], y, s)) + Math.sin(f.t * Math.PI) * this.lift * Math.min(1, .35 + sp * .16), z]; f.n = n; f.yaw = c.yaw; if (f.t === 1) { f.p[1] = y; this.onStep?.(f.p, sp); } }
    });
    // gövde: iki ayağın ortalamasına oturur, adımda hafif iner çıkar
    const low = Math.min(...this.f.map((f) => f.p[1])) - p[1], want = on ? clamp(low, -.22, .12) - .035 * Math.min(1, sp / 4) : 0; this.bob = lerp(this.bob, want, 1 - Math.exp(-dt * 16));
    return this.f.map((f, i) => { const h = this.hips[i], hip = M.add(p, M.qrot(q, [h[0], h[1] + this.bob, h[2]])), d = M.sub(f.p, hip), l = M.len(d) || .01, u = M.mul(d, -1 / l), yq = M.qyaw(f.yaw), al = (a, b) => { const c_ = M.cross(a, b), w = 1 + M.dot(a, b); return w < 1e-4 ? [1, 0, 0, 0] : M.qnorm([...c_, w]); }, m = M.trs(hip, M.qmul(al([0, 1, 0], u), yq)); for (const k of [4, 5, 6]) m[k] *= l; const roll = f.t < 1 ? -.5 * Math.sin(f.t * Math.PI) : 0; return { hip, foot: f.p, n: f.n, leg: m, q: M.qmul(al([0, 1, 0], f.n), M.qmul(yq, M.qaxis([1, 0, 0], roll))) }; });
  }
}
