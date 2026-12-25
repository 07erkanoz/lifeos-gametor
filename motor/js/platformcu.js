// Yandan görünen oyunların hareketi: Bolum ızgarasında koşma, zıplama, kenara tutunup çıkma, zincir, çömelme, yuvarlanma, sandık itme. Ayrıca Sandik (itilen kutu) ve Bekci (ışığıyla arayan nöbetçi).
//   const me = new Platformcu(bolum); me.koy(x, y); adımda: me.adim({ x, y, zip, sessiz, yuvar }, dt)
// olay(ad, güç): 'adim' | 'zipla' | 'in' | 'tutun' | 'yuvar' | 'tirman' | 'it' — ses ve toz buraya bağlanır
import { konide, duyulur } from './algilama.js';
import * as M from './math.js'; const { clamp, lerp } = M, yak = (v, h, d) => (v < h ? Math.min(h, v + d) : Math.max(h, v - d));
export const PLATFORMCU = { en: .26, boy: 1.05, alcak: .55, kos: 5, sessiz: 1.8, comel: 1.3, it: 1.7, zipla: 18.1, cekim: 59, dus: 28, tirman: 3, ivme: 38, havaIvme: 22, fren: 46, yuvarHiz: 8.4, yuvarSure: .52, tutun: 1.08, tutus: .52 };
export class Platformcu {
  constructor(b, s = {}) { this.b = b; this.s = { ...PLATFORMCU, ...s }; this.olay = () => {}; this.koy(0, 0); }
  koy(x, y, yon = 1) {
    if (this.hal === 'zincir') this.zn.tut = null;
    Object.assign(this, { zn: null, egim: 0, zOnce: false, yuO: false, dt_: 0, siper: null, gizli: false, kisik: false, comel: false, sessiz: false, x, y, vx: 0, vy: 0, yon, hal: 'yer', on: true, hy: this.s.boy, coy: 0, tam: 0, kes: true, zb: 0, bas: 0, yol: 0, yz: 0, bk: 0, iten: null, t: 0, sus: false, kapa: 0 }); this.yawS = this.hedefYaw(); this.prev = this.poz(); return this; }
  hedefYaw() { const e = this.s.egik ?? .30; return this.hal === 'zincir' ? (this.yon > 0 ? Math.PI * 1.5 - .14 : Math.PI * .5 + .14) : this.hal !== 'yer' ? (this.yon > 0 ? Math.PI * 1.5 - .1 : Math.PI * .5 + .1) : this.yon > 0 ? Math.PI * 1.5 - e : Math.PI * .5 + e; }
  get p() { return [this.x, this.y, 0]; } get yaw() { return this.yawS; } get v() { return [this.vx, this.vy, 0]; }
  get q() { return M.qmul(M.qaxis([0, 0, 1], this.egim || 0), M.qyaw(this.yawS)); }
  poz() { return { p: this.p, q: this.q }; } speed() { return Math.abs(this.vx); }
  // gövde kutusu bir katıya değiyor mu; dönen: 'kaya' | hareketli katı | null
  dolu(x, y, h = this.hy, e = this.s.en) { const b = this.b; for (let r = Math.floor(y + .001); r <= Math.floor(y + h - .001); r++) for (let c = Math.floor(x - e + .001); c <= Math.floor(x + e - .001); c++) if (b.kaya(c, b.h - 1 - r)) return 'kaya'; for (const k of b.engel) if (x + e > k.x0 + .001 && x - e < k.x1 - .001 && y + h > k.y0 + .001 && y < k.y1 - .001) return k; return null; }
  adim(i, dt) {
    const s = this.s, b = this.b; this.prev = this.poz(); this.t += dt; const dx = Math.abs(i.x) > .15 ? clamp(i.x, -1, 1) : 0, dy = -(i.y || 0), zip = i.zip > .5, yeni = zip && !this.zOnce; this.zOnce = zip; this.zb = yeni ? .13 : this.zb - dt; this.bk -= dt; this.iten = null; if (dt) b.zincirAdim(dt); this.egim = lerp(this.egim || 0, this.hal === 'zincir' ? this.zn.a : 0, 1 - Math.exp(-dt * 10)); this.yawS = lerp(this.yawS, this.hedefYaw(), 1 - Math.exp(-dt * 13));
    // çıkış: önce kollar çeker (düşey), sonra diz basar ve gövde kenarın üstüne geçer (yatay)
    if (this.hal === 'cik') { const u = Math.min(1, (this.t - this.ct) / this.cs), h = (a, b) => { const v = clamp((u - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); }; this.u = u; this.x = lerp(this.c0[0], this.c1[0], h(.42, .95)); this.y = this.c0[1] + (this.c1[1] - this.c0[1]) * (h(.04, .62) * .82 + h(.5, .9) * .18); if (u >= 1) { this.hal = 'yer'; this.on = true; this.x = this.c1[0]; this.y = this.c1[1]; this.vx = this.vy = 0; } return; }
    // zincirden kenara uzanma
    if (this.hal === 'gec') { const u = Math.min(1, (this.t - this.ct) / .34), h = u * u * (3 - 2 * u); this.x = lerp(this.c0[0], this.c1[0], h); this.y = lerp(this.c0[1], this.c1[1], h) + Math.sin(u * Math.PI) * .10; if (u >= 1) { this.hal = 'asili'; this.ct = this.t; this.olay('tutun', .5); } return; }
    if (this.hal === 'asili') { this.vx = 0; const hd = this.ky - s.tutun; this.sy = ((this.sy || 0) + (hd - this.y) * 170 * dt) * Math.exp(-dt * 17); this.y += this.sy * dt; this.vy = 0; if (this.t - this.ct > .2 && (yeni || dy > .4 || dx * this.yon > .3)) { this.hal = 'cik'; this.u = 0; this.ct = this.t; this.cs = .68; this.c0 = [this.x, this.y]; this.c1 = [this.kx + this.yon * (s.en + .06), this.ky + .001]; this.hy = s.boy; this.olay('tirman', .5); } else if (dy < -.4 || dx * this.yon < -.3) { this.hal = 'yer'; this.on = false; this.bk = .25; } return; }
    const zc = b.al(Math.floor(this.x), b.h - 1 - Math.floor(this.y + .55)) === '|';
    // zincir bir sarkaçtır: sağ/sol onu sallar, bırakınca hızı oyuncuda kalır; tırmanış her çekişte hızlanıp yavaşlar
    if (this.hal === 'zincir') {
      const z = this.zn, ph = (((this.y - z.alt) / (s.tutus * .5)) % 1 + 1) % 1, hd = Math.abs(dy) > .2 ? Math.sign(dy) * s.tirman * (dy > 0 ? .35 + 1.15 * Math.sin(ph * Math.PI) : 1.35) : 0; this.vy = lerp(this.vy, hd, 1 - Math.exp(-dt * 14)); if (Math.abs(this.vy) < .01) this.vy = 0;
      let y = this.y + this.vy * dt; const tepe = z.tepe - .80, dip = z.alt - .30; if (y > tepe) { y = Math.max(this.y, tepe); if (dy > .4) for (const t of [this.yon, -this.yon]) { const X = z.c + .5 + t; for (let q = Math.floor(y + .5); q <= y + 2.3; q++) if (b.kati(X, q - .5) && !b.kati(X, q + .5) && !b.kati(z.x, q + .5) && !b.kati(X, q + 1.2)) { this.hal = 'gec'; z.tut = null; z.w -= t * .5; this.yon = t; this.ct = this.t; this.ky = q; this.kx = t > 0 ? z.c + 1 : z.c; this.c0 = [this.x, this.y]; this.c1 = [this.kx - t * s.en, q - s.tutun]; this.vy = 0; this.sy = 0; return; } } this.vy = 0; }
      if (dx) { this.yon = Math.sign(dx); z.w += dx * dt * 1.5 / Math.max(1.5, z.ust - y); } this.zy = lerp(this.zy ?? this.yon, this.yon, 1 - Math.exp(-dt * 9)); z.tut = y + .7; const hx = z.x + Math.tan(z.a) * (z.ust - y - .7) - this.zy * .22; this.zg = Math.min(1, (this.zg || 0) + dt * 6); const x = lerp(this.x, hx, this.zg * this.zg);
      if (this.dolu(x, this.y)) z.w *= -.4; else this.x = x; if (y !== this.y && !this.dolu(this.x, y)) { this.yol += Math.abs(y - this.y); this.y = y; if (this.yol > s.tutus * .5) { this.yol = 0; this.olay('zincir', .5); } }
      this.vx = 0; const birak = (v) => { this.hal = 'yer'; z.tut = null; this.on = false; this.bk = .3; this.vx = dx * s.kos * .9 + z.w * (z.ust - this.y) * .8; this.vy = v; this.kes = true; this.zb = 0; };
      if (yeni) { birak(dy < -.3 ? 0 : s.zipla * .84); this.kes = false; this.olay('zipla', .5); } else if (y < dip || (this.vy < 0 && this.dolu(this.x, this.y - .06))) birak(0); return; }
    if (zc && this.bk <= 0 && (dy > .45 || (dy < -.45 && !this.on) || !this.on)) { const z = b.zincirler.find((q) => q.c === Math.floor(this.x) && this.y + .55 >= q.alt - .35 && this.y + .55 < q.tepe); if (z) { this.hal = 'zincir'; this.zn = z; this.zg = 0; this.zy = this.yon; z.tut = this.y + .7; z.w += this.vx / Math.max(1.5, z.ust - this.y) * .55; this.vy *= .3; this.vx = 0; this.on = false; this.hy = s.boy; this.yz = 0; this.olay('tutun', .5); return; } }
    // yuvarlanma
    if (this.yz > 0) this.yz -= dt; else if (i.yuvar > .5 && this.on && !this.yuO) { this.yz = s.yuvarSure; if (dx) this.yon = Math.sign(dx); this.olay('yuvar', .6); } this.yuO = i.yuvar > .5; const yuv = this.yz > 0;
    // çömelme: tavan alçaksa kalkamaz
    const ist = yuv || (this.on && dy < -.45); if (ist) this.hy = s.alcak; else if (this.hy < s.boy && !this.dolu(this.x, this.y, s.boy)) this.hy = s.boy; this.comel = this.hy < s.boy && !yuv; this.sessiz = !yuv && (this.comel || i.sessiz > .5 || (Math.abs(dx) > 0 && Math.abs(dx) < .55));
    if (dx && !yuv) this.yon = Math.sign(dx); const hiz = this.comel ? s.comel : i.sessiz > .5 ? s.sessiz : s.kos, hd = yuv ? this.yon * s.yuvarHiz * (.55 + .45 * Math.min(1, this.yz / s.yuvarSure * 1.6)) : Math.sign(dx) * Math.min(1, Math.abs(dx) * 1.05) * hiz; this.vx = yak(this.vx, hd, dt * (yuv ? 90 : this.on ? (dx && dx * this.vx >= 0 ? s.ivme : s.fren) : s.havaIvme));
    // zıplama: kenardan az sonra ve basıştan az önce de geçerli; erken bırakınca alçak
    this.coy = this.on ? .1 : this.coy - dt; this.dt_ = Math.max(0, (this.dt_ || 0) - dt); if (this.zb > 0 && this.coy > 0) { if (dy < -.45 && b.tahta(this.x, this.y - .3) && !this.dolu(this.x, this.y - .1)) { this.dt_ = .22; this.zb = 0; this.coy = 0; } else if (!this.dolu(this.x, this.y + .1, s.boy)) { this.vy = s.zipla * (yuv ? .92 : 1); this.zb = this.coy = 0; this.on = false; this.kes = false; this.hy = s.boy; this.yz = 0; this.olay('zipla', this.sessiz ? .3 : .6); } } if (!this.kes && !zip && this.vy > 0) { this.vy *= .45; this.kes = true; } if (this.vy <= 0) this.kes = true;
    const v0 = this.vy; this.vy = Math.max(-s.dus, this.vy - s.cekim * dt);
    // yatay
    let mx = this.vx * dt; const k = mx && this.dolu(this.x + mx, this.y); if (k) { const yon = Math.sign(mx); if (k !== 'kaya' && k.it && this.on && !yuv) { this.iten = k; const h = Math.min(Math.abs(this.vx), s.it) * dt, g = k.it(yon * h); this.vx = yon * s.it * (g ? 1 : .05); this.x = yon > 0 ? k.x0 - s.en : k.x1 + s.en; } else { this.x = k === 'kaya' ? (yon > 0 ? Math.floor(this.x + s.en + .02 + mx) - s.en : Math.ceil(this.x - s.en - .02 + mx) + s.en) : yon > 0 ? k.x0 - s.en : k.x1 + s.en; if (this.dolu(this.x, this.y)) this.x -= yon * .02; if (!this.on) this.kenar(yon, dx); else this.vx = 0; if (!this.on && this.hal === 'yer') this.vx = 0; } } else this.x += mx;
    if (this.hal === 'asili') return;
    // düşey: tahtanın yalnız üstü tutar
    const my = (this.vy + v0) * .5 * dt, y = this.y + my, once = this.on; this.on = false; if (my <= 0) { let yer = null; for (let q = Math.floor(this.y + .02); q >= Math.floor(y); q--) { if (y > q + 1e-4) continue; let t = false; for (const e of [-s.en + .02, 0, s.en - .02]) { const X = this.x + e; if (b.kati(X, q - .5) || (this.dt_ <= 0 && b.tahta(X, q - .5))) t = true; } if (t) { yer = q; break; } } for (const g of b.engel) if (this.x + s.en > g.x0 + .02 && this.x - s.en < g.x1 - .02 && this.y >= g.y1 - .06 && y <= g.y1 + 1e-4 && (yer === null || g.y1 > yer)) yer = g.y1; if (yer !== null) { this.y = yer; this.on = true; if (!once && v0 < -4) this.olay('in', Math.min(1, -v0 / 26)); this.vy = 0; } else this.y = y; } else if (this.dolu(this.x, y)) this.vy = Math.min(0, this.vy); else this.y = y;
    // adım sesi yola göre
    if (this.on && Math.abs(this.vx) > .5 && !yuv) { this.yol += Math.abs(this.vx) * dt; const a = this.sessiz ? .62 : lerp(.62, 1.02, clamp(Math.abs(this.vx) / s.kos, 0, 1)); if (this.yol > a) { this.yol = 0; this.olay('adim', this.sessiz ? .15 : clamp(Math.abs(this.vx) / s.kos, .2, 1)); } } if (this.iten && Math.abs(this.vx) > .5) this.olay('it', .5);
  }
  // havadayken duvarın üst kenarı eline gelirse tutunur
  kenar(yon, dx) { const b = this.b, s = this.s; if (dx * yon <= .2 || this.vy > 5 || this.bk > 0) return; const X = this.x + yon * (s.en + .12), t = Math.floor(this.y + s.tutun + .12); let ust = null; if (b.kati(X, t - .5) && !b.kati(X, t + .5) && !b.kati(this.x, t + .5)) ust = t; for (const k of b.engel) if (k.it && X > k.x0 && X < k.x1) ust = k.y1; if (ust === null || ust < this.y + .25 || ust > this.y + s.tutun + .12 || this.dolu(this.x + yon * (s.en * 2 + .08), ust + .02, s.alcak)) return; this.hal = 'asili'; this.ct = this.t; this.kx = yon > 0 ? this.x + s.en : this.x - s.en; this.ky = ust; this.sy = clamp(this.vy, -5, 2); this.vx = this.vy = 0; this.on = false; this.yon = yon; this.olay('tutun', .5); }
}
// itilen, düşen, üstüne basılan kutu; kendini bolum.engel'e ekler
export class Sandik {
  constructor(b, x, y, { en = .95, boy = .95 } = {}) { this.b = b; this.en = en; this.boy = boy; this.x = this.x0_ = x; this.y = this.y0_ = y; this.vy = 0; this.yaw = (Math.sin(x * 9) * .06); this.kay(); b.engel.push(this); }
  kay() { this.x0 = this.x - this.en / 2; this.x1 = this.x + this.en / 2; this.y0 = this.y; this.y1 = this.y + this.boy; } bas() { this.x = this.x0_; this.y = this.y0_; this.vy = 0; this.kay(); }
  it(d) { const b = this.b, X = d > 0 ? this.x1 + d : this.x0 + d; if (Math.abs(this.vy) > .5) return false; for (const y of [this.y + .1, this.y1 - .1]) if (b.kati(X, y)) return false; for (const e of b.engel) if (e !== this && X > e.x0 && X < e.x1 && this.y1 > e.y0 + .02 && this.y0 < e.y1 - .02) return false; this.x += d; this.kay(); this.surt = .12; return true; }
  adim(dt) { this.surt = Math.max(0, (this.surt || 0) - dt); this.vy -= 30 * dt; let y = this.y + this.vy * dt, yer = -9; for (const X of [this.x0 + .06, this.x, this.x1 - .06]) yer = Math.max(yer, this.b.zeminKati(X, this.y, this)); if (y <= yer) { if (this.vy < -4) this.dustu = -this.vy; this.vy = 0; y = yer; } this.y = y; this.kay(); }
}
// Işığıyla arayan nöbetçi. hal: 'devriye' | 'dur' | 'bak' (sese/ışığa gider) | 'kovala' | 'dal' (ışığa dalar)
export const BEKCI = { devriye: 1.4, bak: 2, kovala: 4.1, gorus: 7.5, tasma: 14, koni: .36, en: .3, boy: 1.8, dal: 6, ayil: 2.5 };
export class Bekci {
  constructor(b, x, y, s = {}) { this.b = b; this.s = { ...BEKCI, ...s }; this.ev = x; this.y = b.zemin(x, y); this.bas(); this.olay = () => {}; }
  bas() { Object.assign(this, { x: this.ev, yon: -1, hal: 'devriye', t: 0, suphe: 0, vx: 0, kayip: 0, hedef: null, yem: null, ayilT: 0, yol: 0, egim: 0 }); this.yawS = Math.PI * .5; this.prev = this.poz(); }
  poz() { return { p: [this.x, this.y, 0], q: M.qyaw(this.yawS) }; } get p() { return [this.x, this.y, 0]; } get v() { return [this.vx, 0, 0]; } git(h) { this.hal = h; this.t = 0; }
  // fenerin çıktığı yer ve yönü
  goz() { return [this.x + this.yon * .55, this.y + 1.45]; }
  fener() {
    return { p: [...this.goz(),0], yon: [this.yon,-.1,0], koni: this.s.koni, r: this.s.gorus };
  }
  gorur(o) {
    if (o.gizli) return false;
    const alan = this.fener();
    if (o.kisik) alan.r *= .62;
    const acik = (p,q) => this.b.gorur(p[0],p[1],q[0],q[1]);
    return [o.y + (o.hy || 1)*.6, o.y+.2].some(y=>konide(alan,[o.x,y,0],acik));
  }
  // çevredeki ses: güç metre olarak duyulma uzaklığı
  duy(x, y, guc) { if (this.hal === 'kovala' || this.hal === 'dal' || this.ayilT > 0) return; if (!duyulur(this.p, [x,y,0], guc, 1.6) || Math.abs(x - this.ev) > this.s.tasma) return; this.hedef = x; if (this.hal !== 'bak') this.olay('suphe'); this.git('bak'); }
  yuru(d) { const n = this.x + this.yon * d, X = n + this.yon * this.s.en, b = this.b; if (b.kati(X, this.y + .5) || b.kati(X, this.y + 1.5) || Math.abs(b.zemin(n + this.yon * .2, this.y) - this.y) > .1 || (Math.abs(n - this.ev) > this.s.tasma && (n - this.ev) * this.yon > 0)) return false; for (const e of b.engel) if (X > e.x0 && X < e.x1 && e.y1 > this.y + .2 && e.y0 < this.y + 1.6) return false; this.x = n; return true; }
  adim(o, yemler, dt) {
    const s = this.s; this.prev = this.poz(); this.t += dt; const x0 = this.x; const son = () => { this.vx = (this.x - x0) / dt; this.yol += Math.abs(this.x - x0); if (this.yol > .72) { this.yol = 0; this.olay('adim'); } const h = this.yon > 0 ? Math.PI * 1.5 - .22 : Math.PI * .5 + .22; this.yawS = lerp(this.yawS, h, 1 - Math.exp(-dt * 7)); this.egim = lerp(this.egim, this.hal === 'kovala' ? 1 : this.suphe > .2 ? .5 : 0, 1 - Math.exp(-dt * 5)); };
    if (this.ayilT > 0) { this.ayilT -= dt; this.suphe = 0; return son(); }
    // serbest bir ışık her şeyden önce gelir
    const y = yemler.find((q) => Math.abs(q.x - this.x) < 9 && Math.abs(q.y - this.y - 1) < 3 && this.b.gorur(this.x, this.y + 1.4, q.x, q.y)); if (y && this.hal !== 'dal') { this.git('dal'); this.yem = y; this.suphe = 0; this.olay('dal'); } if (this.hal === 'dal') { if (!yemler.includes(this.yem)) { this.yem = null; this.ayilT = s.ayil; this.git('dur'); return son(); } const d = this.yem.x - this.x; if (Math.abs(d) > .1) this.yon = Math.sign(d); if (Math.abs(d) > .9) this.yuru(s.bak * dt); return son(); }
    // Siper görüşü keser. Nöbetçi oyuncunun gizli konumuna yönelmez.
    if(o.gizli && this.hal==='kovala'){
      this.suphe=0;
      this.kayip=0;
      this.git('dur');
      this.olay('birak');
      return son();
    }
    const g = this.gorur(o); if (g) { this.sonX = o.x; if (!this.suphe && this.hal !== 'kovala') this.olay('suphe'); const uz = Math.abs(o.x - this.x); this.suphe = Math.min(1, this.suphe + dt * (uz < 3.4 ? 2.4 : 1.15)); if (this.suphe >= 1 && this.hal !== 'kovala') { this.git('kovala'); this.olay('gordu'); } } else this.suphe = Math.max(this.hal === 'kovala' ? .4 : 0, this.suphe - dt * .55); const bakar = g && this.hal !== 'kovala'; if (bakar) this.yon = Math.sign(this.sonX - this.x) || this.yon;
    if (this.hal === 'devriye') { if (!bakar && !this.yuru(s.devriye * dt)) this.git('dur'); if (!bakar && Math.abs(this.x - this.ev) > 5.5 && (this.x - this.ev) * this.yon > 0) this.git('dur'); }
    else if (this.hal === 'dur') { if (!bakar && this.t > 1.4) { this.yon = -this.yon; this.git('devriye'); } }
    else if (this.hal === 'bak') { if (!bakar) { const d = this.hedef - this.x; if (Math.abs(d) > .35 && (this.yon = Math.sign(d)) && this.yuru(Math.min(s.bak * dt, Math.abs(d)))) this.t = 0; else if (this.t > 2.2) this.git('devriye'); } }
    else if (this.hal === 'kovala') { if (this.t < .45) return son(); if (g) this.kayip = 0; else this.kayip += dt; const d = this.sonX - this.x; if (Math.abs(d) > .2) this.yon = Math.sign(d); if (Math.abs(d) > .3) this.yuru(s.kovala * dt); if (this.kayip > 2.2) { this.suphe = 0; this.git('dur'); this.olay('birak'); } if (this.hal === 'kovala' && !o.gizli && Math.abs(o.x - this.x) < .85 && Math.abs(o.y - this.y) < 1.3 && this.b.gorur(this.x,this.y+.7,o.x,o.y+.45)) this.olay('yakala'); }
    son();
  }
}

// Yandan bakış kamerası: kadraj yüksekliği metreyle verilir, ekran oranına uyar (dar ekranda da en az `en` metre görünür).
//   const kam = new SahneKamera({ boy: 10.5 }); kam.kare(dt, { x, y, vx, vy, yon, on, asp, tehlike: [{ x, y }], don }) → { eye, target, fov, d }
// gidilen yöne boşluk bırakır; zıplarken yerinde durur, düşerken aşağıyı gösterir; yaklaşan tehlikeyi kadraja alır; don: anında yerine geçer
export class SahneKamera {
  constructor(o = {}) { Object.assign(this, { boy: 21, en: 37, fov: .50, alt: .36, on: .23, egim: .035, yakin: 1, x0: -1e9, x1: 1e9, y0: -1e9, y1: 1e9, x: 0, y: 0, ox: 0, oy: 0, b: 0, yk: 0, sar: 0, t: 0 }, o); }
  sarsinti(v) { this.sar = Math.max(this.sar, v); }
  // Yalnızca işaretli koridorlarda perspektifi değiştirir. Takip merkezini
  // oynatmaz, çıkışta normal kameranın birikmiş hızını ve önden bakışını korur.
  gecitKadraji(k, dt, x, y, asp, izin, don) {
    if (!this.gecitler?.length) return k;
    const yer = izin && this.gecitler.find(g => x >= g.x0 && x <= g.x1 && Math.abs(y-g.y)<.4);
    if (yer) this.gecit = yer;
    const g = this.gecit;
    if (!g) return k;
    const a = yer ? M.clamp(Math.min(x-g.x0,g.x1-x)/3,0,1) : 0;
    const hedef = a*a*(3-2*a);
    const eski = this.gecitPay || 0;
    const w = this.gecitPay = don ? hedef : M.lerp(eski,hedef,1-Math.exp(-dt*(izin ? 4 : 9)));
    if (w < .001) return k;
    const d = M.lerp(k.d,Math.min(k.d,Math.max(g.mesafe ?? 13,17/asp)),w);
    const yon = (g.aci ?? .3)*w;
    const cx = M.lerp(k.target[0],x+.72,w), cy = M.lerp(k.target[1],g.y+1.08,w);
    this.d = d;
    return { ...k, target:[cx,cy,0], eye:[cx+d*Math.sin(yon),cy+d*M.lerp(this.egim,.082,w),d*Math.cos(yon)], d };
  }
  kare(dt, { x, y, vx = 0, vy = 0, yon = 1, on = true, asp = 16 / 9, tehlike = [], gecis = false, don = false, boy = this.boy }) {
    const e = (h) => (don ? 1 : 1 - Math.exp(-dt * h)), L = M.lerp, kis = M.clamp; this.t += dt; let B = boy * this.yakin * (1 + Math.min(1, Math.abs(vx) / 6) * .06), kx = 0, ky = 0;
    let en = null, eu = 18; for (const q of tehlike) { const u = Math.hypot(q.x - x, (q.y - y) * 1.6); if (u < eu) { eu = u; en = q; } } if (en) { const k = 1 - M.clamp((eu - 10) / 8, 0, 1); kx = kis((en.x - x) * .30, -2.4, 2.4) * k; B *= 1 + .10 * k; }
    B = Math.max(B, (this.en * this.yakin) / asp); this.b = L(this.b || B, B, e(1.4)); const d = this.b / 2 / Math.tan(this.fov / 2), W = this.b * asp / 2;
    const O = this.on < 1 ? this.on * W * 2 : this.on; /* 1'den küçükse kadraj genişliğinin payı: gidilen yönde görülen yer */ this.ox = L(this.ox, yon * O * .6 + kis(vx * .30, -1, 1) * O * .4 + kx, e(1.7)); if (on || don) this.yk = y; else if (y < this.yk - .8) this.yk = y + .8; else if (y > this.yk + 2.6) this.yk = y - 2.6; ky = vy < -6 ? kis((vy + 6) * .22, -2, 0) : 0; this.oy = L(this.oy, ky, e(3));
    const hx = kis(x + this.ox, this.x0 + W, Math.max(this.x0 + W, this.x1 - W)), hy = Math.max(Math.min(this.yk + this.b * (.5 - this.alt) + this.oy, this.y1 - this.b / 2), this.y0 + this.b / 2); this.x = L(this.x, hx, e(4.2)); this.y = L(this.y, hy, e(vy < -8 ? 8 : 2.8)); this.sar *= Math.exp(-dt * 7); this.d = d;
    const s = this.sar * .05; const kadraj = { eye: [this.x + Math.sin(this.t * 40) * s, this.y + d * this.egim + Math.cos(this.t * 33) * s, d], target: [this.x, this.y, 0], fov: this.fov, d };
    return this.gecitKadraji(kadraj,dt,x,y,asp,gecis && on && eu>12 && !tehlike.some(b => b.hal==='kovala'),don);
  }
}
