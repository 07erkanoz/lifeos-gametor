// Yarış aracı: hız, drift ve nitro için oyunlaştırılmış sürüş. Gerçekçi 6 eksenli araç için vehicle.js.
//   const a = new YarisAraci(world, { azami: 62 }); a.reset([x, y, z], yaw);
//   a.step({ x: -1..1 (sağ +), gaz: 0..1, fren: 0..1, drift: 0|1, nitro: 0|1 });   her adım 1/120 sn
// Durum: v (m/sn, ileri +), yon (gidiş yönü), yaw (gövde yönü), aci (gövdenin gidişten sapması, drift açısı), depo (nitro 0..1)
// Olaylar: a.olay = [{ tur: 'driftBas' | 'driftBit' | 'nitroBas' | 'nitroBit' | 'carp', ... }]; okuyan boşaltır.
import * as M from './math.js'; const { clamp, lerp } = M, acik = (a) => Math.atan2(Math.sin(a), Math.cos(a)), ye = (k, dt) => 1 - Math.exp(-k * dt);
export const YARIS = {
  azami: 62, nitroAzami: 82, ivme: 12.5, nitroIvme: 19, fren: 24, surtun: 1.1,   // m/sn, m/sn²
  tutus: 56, donus: 2.15,                       // yanal ivme sınırı ve en yüksek dönüş hızı (tutunurken)
  driftTutus: 88, driftDonus: 2.55, driftAci: .66, driftKayip: 3.4, driftEn: 13, // drift: dönüş daha keskin, hız az düşer; en az hız
  depoDrift: .16, depoYanma: .30, depoBas: .35, yercekimi: 17, havaDon: .22, takla: 1.15, depoUcus: .16,  // havada: yer çekimi, direksiyonun etkisi, drift düğmesiyle tam dönüşün süresi, saniyede dolan nitro
   // drift saniyede doldurur, nitro saniyede yakar, başlangıç
  boy: 4.36, en: 2.04, yuk: 1.15, dingil: [-1.4, 1.4], iz: 1.79, r: .384, kutle: 1350,
};
export class YarisAraci {
  constructor(world, spec = {}) { this.s = { ...YARIS, ...spec }; this.world = world; this.reset([0, 0, 0], 0); }
  reset(p, yaw) { Object.assign(this, { p: [...p], yaw, yon: yaw, v: 0, aci: 0, st: 0, x: 0, drift: 0, driftT: 0, driftPuan: 0, birak: 0, nitro: 0, depo: this.s.depoBas, tekerRot: 0, yat: 0, yatV: 0, yun: 0, yunV: 0, ivme: 0, yanal: 0, carpT: 9, olay: [], yuvar: 0, yol: 0, hava: 0, havaT: 0, vy: 0, egim: 0, tk: 0, tkT: 0, zy: 0, egimY: 0 }); this.p[1] = this.zy = this.world.top(p[0], p[2]); this.q = this.donus(); this.prev = { p: [...this.p], q: this.q, rot: 0 }; }
  ileri(a = this.yaw) { return [-Math.sin(a), 0, -Math.cos(a)]; }
  donus() { return M.qmul(M.qyaw(this.yaw + this.tk), M.qmul(M.qaxis([0, 0, 1], this.yat), M.qaxis([1, 0, 0], this.yun + this.egim))); }
  speed() { return this.v; } fwd() { return this.ileri(); } get kmh() { return Math.abs(this.v) * 3.6; }
  step(g, dt = 1 / 120) {
    const s = this.s, W = this.world; this.prev = { p: this.p, q: this.q, rot: this.tekerRot }; const v0 = this.v; this.carpT += dt;
    // direksiyon: parmağın sert hareketi yumuşar, bırakınca çabuk düzelir
    const hd = clamp(g.x || 0, -1, 1); this.x += clamp(hd - this.x, -dt * (Math.abs(hd) < Math.abs(this.x) || hd * this.x < 0 ? 16 : 10), dt * (Math.abs(hd) < Math.abs(this.x) || hd * this.x < 0 ? 16 : 10)); const x = -this.x; /* + = sola */
    // nitro
    const nit = g.nitro > .5 && this.depo > (this.nitro ? 0 : .06) && this.v > 3 ? 1 : 0; if (nit !== this.nitro) { this.nitro = nit; this.olay.push({ tur: nit ? 'nitroBas' : 'nitroBit' }); } if (nit) this.depo = Math.max(0, this.depo - s.depoYanma * dt);
    // drift: düğme basılı + direksiyon → arka kayar. Düğmeyi bırakınca ya da ters kırınca toparlar.
    const yol = g.yol, dy = Math.abs(x) > .08 ? Math.sign(x) : yol && Math.abs(yol.viraj) > .12 ? Math.sign(yol.viraj) : 0; if (!this.drift && !this.hava && g.drift > .5 && dy && this.v > s.driftEn && this.birak <= 0) { this.drift = dy; this.driftT = 0; this.driftPuan = 0; this.olay.push({ tur: 'driftBas' }); }
    this.birak = Math.max(0, this.birak - dt);
    if (this.drift) { this.driftT += dt; const ters = x * this.drift < -.55; this.tersT = ters ? (this.tersT || 0) + dt : 0; if (!(g.drift > .5) || this.v < s.driftEn * .75 || this.tersT > .45) this.driftBitir(); }
    // boyuna
    const az = nit ? s.nitroAzami : s.azami, zem = W.type(this.p[0], this.p[2]), kal = zem ? .55 : 1; let a = 0;
    if (g.fren > .05 && this.v > .5) a -= s.fren * g.fren; else if (g.fren > .05) a -= 7 * g.fren * clamp((9 + this.v) / 3, 0, 1); else { const k = Math.max(this.v, 0) / az; a += (g.gaz ?? 1) * (s.ivme + (nit ? s.nitroIvme : 0)) * (k < 1 ? 1 - k ** 1.7 : 0); if (k > 1) a -= (this.v - az) * .9; }
    a -= Math.sign(this.v) * (s.surtun * (1 - (g.gaz ?? 1) * .8) + (zem ? Math.max(0, Math.abs(this.v) - 22) * .5 : 0)); if (this.drift) a -= s.driftKayip * (Math.abs(this.aci) / s.driftAci) * (nit ? .3 : 1); else a -= x * x * clamp(this.v / 40, 0, 1) * 7;
    if (this.v < 0 && !(g.fren > .05)) a += 14; if (this.hava) a = nit ? 3 : -.5; this.v += a * dt; if (Math.abs(this.v) < .05 && !(g.gaz ?? 1)) this.v = 0;
    // dönüş: tutunurken gövde gidişi izler; driftte gidiş yönü döner, gövde önden kayar
    const av = Math.abs(this.v); let w, hedef;
    if (this.drift) { const ic = clamp(.52 + .62 * x * this.drift, .06, 1.08), gir = clamp(this.driftT / .22, 0, 1); w = this.drift * Math.min(s.driftDonus, s.driftTutus / Math.max(av, 1)) * ic * (.55 + .45 * gir) * kal; hedef = this.drift * s.driftAci * clamp(.55 + .62 * x * this.drift, .22, 1.15); }
    else { w = x * Math.min(s.donus, s.tutus / Math.max(av, 1), av / 5.2) * Math.sign(this.v || 1) * kal; if (yol && this.v > 8) { const ac = acik(yol.yon - this.yon), en = Math.min(s.donus, s.tutus / av), sr = ac * x > 0 ? 1 : 1 - clamp(Math.abs(x) / .22, 0, 1); /* yardım sürücünün yönüne katılır, ona karşı koymaz */ if (Math.abs(ac) < 1) w = clamp(w + clamp(ac * 2.2, -1, 1) * en * .6 * sr * (yol.guc ?? 1), -en, en); } hedef = x * clamp((av - 6) / 30, 0, 1) * .16; }
    if (this.hava) { w *= s.havaDon; hedef = 0; }
    this.yon = acik(this.yon + w * dt); this.aci += (hedef - this.aci) * ye(this.drift ? 5.5 : 4.6, dt); const yy = this.yaw; this.yaw = acik(this.yon + this.aci); this.don = acik(this.yaw - yy) / dt;
    if (this.drift) { const k = Math.abs(this.aci) / s.driftAci * clamp(this.v / 32, .3, 1.4); if (!nit) this.depo = Math.min(1, this.depo + s.depoDrift * k * dt); this.driftPuan += k * dt * 220; }
    // ilerle, çarp
    const f = this.ileri(this.yon); this.p = [this.p[0] + f[0] * this.v * dt, this.p[1], this.p[2] + f[2] * this.v * dt]; this.yol += this.v * dt; this.carp(yol);
    // gövde: yay üstünde yatma ve yunuslama (görüntü ve his)
    this.dikey(g, dt); this.ivme = lerp(this.ivme, (this.v - v0) / dt, ye(12, dt)); this.yanal = lerp(this.yanal, w * this.v, ye(9, dt));
    this.yatV += ((-clamp(this.yanal / 38, -1.5, 1.5) * .046 - this.yat) * 130 - this.yatV * 13) * dt; this.yat += this.yatV * dt; this.yunV += ((clamp(this.ivme / 22, -1.2, 1.2) * .026 - this.yun) * 120 - this.yunV * 12) * dt; this.yun += this.yunV * dt; this.q = this.donus();
    this.st = lerp(this.st, this.drift ? clamp(-this.aci * .75 + x * .25, -.6, .6) : x * lerp(.55, .24, clamp(av / 40, 0, 1)), ye(18, dt)); this.tekerRot += this.v / s.r * dt; this.kay = lerp(this.kay || 0, this.drift ? clamp(Math.abs(this.aci) * 1.9, 0, 1) : clamp((nit && av < 25 ? .5 : 0) + (g.fren > .5 && av > 14 ? .6 : 0), 0, 1), ye(10, dt));
  }
  // dikey hareket: tekerler zemini izler, zemin altından çekilince (rampa ucu) araç uçar. Zemin yalnız world.top'tan okunur.
  dikey(g, dt) {
    const s = this.s, W = this.world, i = this.ileri(), al = (k) => W.top(this.p[0] + i[0] * 1.35 * k, this.p[2] + i[2] * 1.35 * k), on = al(1), ar = al(-1), av = Math.abs(this.v);
    if (!this.hava) {
      const e = (on - ar) / 2.7, dus = this.p[1] + this.egimY * 1.35 - on; if (dus > .22 && av > 5) { this.hava = 1; this.havaT = 0; this.vy = Math.max(0, this.egimY) * av; if (this.drift) this.driftBitir(); this.olay.push({ tur: 'uc', vy: this.vy }); }
      else { this.egimY = lerp(this.egimY, clamp(e, -.5, .5), ye(22, dt)); this.p[1] += ((on + ar) / 2 - this.p[1]) * ye(20 + av * .5, dt); this.zy = this.p[1]; this.egim = lerp(this.egim, Math.atan(this.egimY), ye(20, dt)); }
    }
    if (this.hava) {
      this.havaT += dt; this.vy -= s.yercekimi * dt; this.p[1] += this.vy * dt; this.egim = lerp(this.egim, clamp(Math.atan2(this.vy, Math.max(av, 8)) * .75, -.3, .4), ye(3, dt)); this.depo = Math.min(1, this.depo + s.depoUcus * dt); const y = this.zy = Math.min(on, ar, W.top(this.p[0], this.p[2]));
      if (g.drift > .5 && !this.tkT && this.vy > -2 && this.havaT > .05) { this.tkT = 1e-4; this.tkY = Math.sign(g.x || 0) || 1; }   // drift düğmesi: havada tam dönüş
      if (this.p[1] <= y) { const guc = -this.vy, sure = this.havaT; this.p[1] = y; this.hava = 0; this.vy = 0; this.egimY = 0; this.yunV -= Math.min(guc, 12) * .10; this.yatV += (this.no = -(this.no || 1)) * Math.min(guc, 12) * .03; if (this.tkT) { this.depo = Math.min(1, this.depo + .2); } this.olay.push({ tur: 'in', guc, sure, takla: this.tkT ? 1 : 0 }); }
    }
    if (this.tkT) { this.tkT += dt / s.takla * (this.hava ? 1 : 2.4); const k = Math.min(1, this.tkT); this.tk = -this.tkY * Math.PI * 2 * (k * k * (3 - 2 * k)); if (k >= 1) { this.tkT = 0; this.tk = 0; } }
  }
  driftBitir() { this.olay.push({ tur: 'driftBit', sure: this.driftT, puan: Math.round(this.driftPuan) }); if (this.driftT > 1) this.v = Math.min(this.v + 2.5, this.s.nitroAzami); this.drift = 0; this.birak = .12; this.tersT = 0; }
  // duvar ve araçlar: üç daire. Sıyırma hızı korur ve yolu duvara koşut çevirir, dik çarpma keser.
  // yol verilirse dik çarpan araç durup kalmaz: hızının bir bölümüyle duvar boyunca, yolun yönüne savrulur.
  carp(yol) {
    const hiz0 = this.v, s = this.s, W = this.world, r = s.en / 2 * .97; for (const z of [-1, 0, 1]) { const i = this.ileri(), c = [this.p[0] - i[0] * z * (s.boy / 2 - r), this.p[1] + .6, this.p[2] - i[2] * z * (s.boy / 2 - r)];
      for (const o of W.near(c[0], c[2], r + .4)) { if (o === this.kati || o.bump) continue; const cy = o.yaris || o.arac ? c[1] : this.zy + .6; /* sabit engel uçarken de pistin sınırıdır */ if (cy > o.y1 + .2 || cy < o.y0) continue; let nx, nz, pen; const dx = c[0] - o.x, dz = c[2] - o.z;
        if (o.r) { const d = Math.hypot(dx, dz) || .01; pen = o.r + r - d; if (pen <= 0) continue; nx = dx / d; nz = dz / d; }
        else { const sn = Math.sin(o.yaw || 0), k = Math.cos(o.yaw || 0), lx = dx * k - dz * sn, lz = dx * sn + dz * k, qx = clamp(lx, -o.hx, o.hx), qz = clamp(lz, -o.hz, o.hz); let ex = lx - qx, ez = lz - qz, d = Math.hypot(ex, ez); if (d >= r) continue; if (d < 1e-4) { const ax = o.hx - Math.abs(lx), az = o.hz - Math.abs(lz); if (ax < az) { ex = Math.sign(lx); ez = 0; pen = ax + r; } else { ex = 0; ez = Math.sign(lz); pen = az + r; } } else { ex /= d; ez /= d; pen = r - d; } nx = ex * k + ez * sn; nz = -ex * sn + ez * k; }
        this.p[0] += nx * pen; this.p[2] += nz * pen; c[0] += nx * pen; c[2] += nz * pen; const f = this.ileri(this.yon), V = [f[0] * this.v, f[2] * this.v], bv = o.hizi || [0, 0], vn = (V[0] - bv[0]) * nx + (V[1] - bv[1]) * nz; if (vn >= 0) continue; const m = o.body ? o.body.mass / (o.body.mass + s.kutle) : 1, j = -1.22 * vn * m, tx = -nz, tz = nx, vt = V[0] * tx + V[1] * tz, sur = Math.min(Math.abs(vt), -vn * .22 * m); V[0] += nx * j - tx * Math.sign(vt) * sur; V[1] += nz * j - tz * Math.sign(vt) * sur; o.body?.impulse?.([nx * vn * m * s.kutle, 0, nz * vn * m * s.kutle], [c[0] - nx * r, c[1], c[2] - nz * r]);
        const h = Math.hypot(...V), geri = V[0] * i[0] + V[1] * i[2] < 0; if (h > .3) { const yn = geri ? Math.atan2(V[0], V[1]) : Math.atan2(-V[0], -V[1]); this.yon = yn; this.v = geri ? -h : h; this.aci = clamp(acik(this.yaw - yn), -.8, .8); } else this.v = 0;
        if (-vn > 1.2 && this.carpT > .12) { this.carpT = 0; const gv = Math.min(-vn, 16); this.yunV += gv * (nx * i[0] + nz * i[2]) * .04; this.yatV += gv * (nz * i[0] - nx * i[2]) * .055; /* gövde çarptığı yana yığılır */ this.olay.push({ tur: 'carp', guc: -vn, p: [c[0] - nx * r, c[1], c[2] - nz * r], n: [nx, nz], o }); if (this.drift && -vn > 5) this.driftBitir(); if (yol && !o.body && !o.hizi && hiz0 > 8 && this.v < hiz0 * .42) { const u = this.ileri(yol.yon), t = tx * u[0] + tz * u[2] < 0 ? -1 : 1, yy = Math.atan2(-tx * t, -tz * t); if (Math.abs(tx * u[0] + tz * u[2]) > .35) { this.yon = acik(yy + clamp(acik(yol.yon - yy), -.12, .12)); this.v = hiz0 * .42; this.aci = clamp(acik(this.yaw - this.yon), -1.3, 1.3); } } } }
    }
  }
}
// Takılan ya da pistten uzaklaşan aracı çizginin üstüne koyar. d.i yarisPilot'un ilerleme sayacıdır. Koyduysa true döner.
export function yolaDon(a, Y, d, dt, { uzak = 24, bekle = 1.6 } = {}) {
  const n = Y.length, u = (i) => (Y[i][0] - a.p[0]) ** 2 + (Y[i][1] - a.p[2]) ** 2; d.i ??= 0; for (let k = -6, b = d.i; k < 30; k++) { const j = (b + k + n) % n; if (u(j) < u(d.i)) d.i = j; } const y = Math.atan2(-(Y[(d.i + 1) % n][0] - Y[d.i][0]), -(Y[(d.i + 1) % n][1] - Y[d.i][1])); d.dur = Math.abs(a.v) < 2.5 ? (d.dur || 0) + dt : 0; d.ters = a.v > 4 && Math.cos(a.yon - y) < -.3 ? (d.ters || 0) + dt : 0;
  if (d.dur < bekle && d.ters < 3 && Math.sqrt(u(d.i)) < uzak) return false; const depo = a.depo, yol = a.yol; a.reset([Y[d.i][0], 0, Y[d.i][1]], y); a.depo = depo; a.yol = yol; a.v = 9; d.dur = d.ters = 0; return true;
}
// Yolun aracın önündeki hâli: sürüş yardımı ve tek dokunuşla drift bunu kullanır. g.yol olarak step'e verilir. viraj: önümüzdeki ~45 m'nin dönüşü (rad, + sola)
export function yolBilgi(a, Y, d, guc = 1) {
  const n = Y.length, al = (m) => { let i = d.i || 0, L = 0; while (L < m) { const j = (i + 1) % n; L += Math.hypot(Y[j][0] - Y[i][0], Y[j][1] - Y[i][1]); i = j; } return i; }, yn = (i) => { const j = (i + 1) % n; return Math.atan2(-(Y[j][0] - Y[i][0]), -(Y[j][1] - Y[i][1])); }, y = yn(al(3 + Math.max(0, a.v) * .34)), s = d.i || 0, yan = (a.p[0] - Y[s][0]) * Math.cos(y) - (a.p[2] - Y[s][1]) * Math.sin(y);
  return { yon: y + clamp((Math.abs(yan) > 3 ? yan - Math.sign(yan) * 3 : 0) * .06, -.26, .26), viraj: acik(yn(al(12 + a.v * .8)) - yn(s)), guc };   // yan: çizgiden sağa uzaklık; bariyere yaklaşınca yönü hafifçe içeri çevirir
}
// Yarış kamerası: gidiş yönünün arkasında durur, driftte aracın yanını gösterir, hızla ve nitroda açılır
export class YarisKamera {
  constructor(o = {}) { this.o = { geri: 5.9, yuk: 1.95, bak: 8, fov: .90, fovHiz: .20, fovNitro: .17, ...o }; this.snap = true; this.sars = 0; }
  sarsinti(g) { this.sars = Math.min(1, this.sars + g); }
  update(dt, a, P, t) {
    const o = this.o, k = (h) => (this.snap ? 1 : 1 - Math.exp(-dt * h)), hz = clamp(a.v / a.s.azami, 0, 1.35); if (this.snap) { this.yon = a.yaw; this.n = 0; this.g = 0; this.y = P.p[1]; this.r = 0; this.yn = 0; }
    const hedef = a.v > 2 ? a.yon + a.aci * .38 : a.yaw; this.yon = acik(this.yon + acik(hedef - this.yon) * k(a.drift ? 5 : 5.6)); this.n = lerp(this.n, a.nitro, k(a.nitro ? 4.5 : 2.2)); this.g = lerp(this.g, clamp(a.ivme / 26, -.7, 1), k(3)); this.y = lerp(this.y, P.p[1], k(10)); this.r = lerp(this.r, clamp(-a.yanal / 60, -1, 1) * .05, k(4)); this.yn = lerp(this.yn, a.aci, k(3.5));
    const f = a.ileri(this.yon), sg = [-f[2], 0, f[0]], ger = o.geri + this.g * .9 + this.n * .75 + hz * .35 + (this.h || 0) * 1.1, yan = this.yn * 1.5; this.sars = Math.max(0, this.sars - dt * 2.2 * Math.max(.2, this.sars)); const am = this.sars * .10 + this.n * .014 + Math.max(0, hz - .55) * .012, tt = (q) => (Math.sin(t * 41 * q + q * 9) * .6 + Math.sin(t * 67 * q + q) * .4) * am;
    this.p = [P.p[0] - f[0] * ger + sg[0] * yan + tt(1), this.y + o.yuk - hz * .22 - (this.h = lerp(this.h || 0, a.hava, k(3))) * .5 + tt(1.3), P.p[2] - f[2] * ger + sg[2] * yan + tt(.8)]; this.t = [P.p[0] + f[0] * o.bak + tt(.6), this.y + .95 + tt(.9), P.p[2] + f[2] * o.bak]; this.fov = o.fov + hz * o.fovHiz + this.n * o.fovNitro; this.up = M.norm([sg[0] * this.r, 1, sg[2] * this.r]); this.snap = false;
  }
  scene() { const dik = innerHeight > innerWidth; return { eye: this.p, target: this.t, up: this.up, fov: Math.min(1.35, this.fov * (dik ? 1.25 : 1)), focus: 6 }; }
}
// Yol çizgisini süren yapay zekâ girdisi. Y: [[x, z], ...] kapalı çizgi; d: durum nesnesi (çağıran saklar); yan: çizgiden sağa pay (m)
export function yarisPilot(a, Y, d = {}, { yan = 0, cesaret = 1, nitro = true } = {}) {
  const n = Y.length, uz = (i) => (Y[i][0] - a.p[0]) ** 2 + (Y[i][1] - a.p[2]) ** 2; if (d.i === undefined) { d.i = 0; for (let i = 1; i < n; i++) if (uz(i) < uz(d.i)) d.i = i; } for (let k = 0; k < 40 && uz((d.i + 1) % n) <= uz(d.i); k++) d.i = (d.i + 1) % n;
  const al = (m) => { let i = d.i, L = 0; while (L < m) { const j = (i + 1) % n; L += Math.hypot(Y[j][0] - Y[i][0], Y[j][1] - Y[i][1]); i = j; } return i; }, yonu = (i) => { const j = (i + 1) % n; return Math.atan2(-(Y[j][0] - Y[i][0]), -(Y[j][1] - Y[i][1])); }, bak = 7 + Math.max(a.v, 0) * .42, h = al(bak), y = yonu(h), T = [Y[h][0] + Math.cos(y) * yan, Y[h][1] - Math.sin(y) * yan], ist = Math.atan2(-(T[0] - a.p[0]), -(T[1] - a.p[2])), hata = acik(ist - a.yon);
  // ilerideki en keskin viraj hangi hıza izin veriyor
  let izin = 99, keskin = 0; for (let m = 4; m < 10 + a.v * 2.1; m += 6) { const i = al(m), j = al(m + 9), k = Math.abs(acik(yonu(j) - yonu(i))) / 9, vk = Math.sqrt((k > .012 ? 28 : 18) * cesaret / Math.max(k, 1e-4)); izin = Math.min(izin, Math.sqrt(vk * vk + 2 * 15 * Math.max(0, m - 5))); if (m < a.v * .75) keskin = Math.max(keskin, k); }
  const x = clamp(-hata * (a.drift ? 3 : 3.6), -1, 1), dr = keskin > .013 && a.v > 19 && (a.drift || Math.abs(x) > .3) ? 1 : 0; return { x, gaz: a.v > izin ? 0 : 1, fren: a.v > izin + 3 ? clamp((a.v - izin) / 8, 0, 1) : 0, drift: dr, nitro: nitro && izin > 75 && a.depo > (a.nitro ? .02 : .5) ? 1 : 0 };
}
