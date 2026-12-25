// Macera oyununun kuralları (Mario tarzı, yandan bakış, z = 0 hattı). Çizim, ses ve DOM bilmez; dünya olarak yükseklik veren her nesneyle çalışır.
//   const sim = new MaceraSim(world, { bolum, oyuncu }); sim.adim(1 / 120, { x: 1, zipla: 1 }); sim.dinle((ad, veri) => ...)
// bolum (metre; y'ler ilk durağın kotuna göre): x0, son, kutular [[x, y, tur]] (tur: k kırılır, ? palamut, m mantar, t taş), zipzip [[x, y]], tablaOynar [{a, b, sure}], curuk [[x, y]],
//   dusmanlar [{tur: bocek | tirtil | salyangoz | kutukcuk | kurbaga | kirpi | ari, x, gez, y}], palamutlar [[x, y]] (y yerden), tohumlar [[x, y]], fenerler [x]
import { DUSMAN, sicrayis } from './maceraDusman.js'; import { Character, Mover } from './character.js'; import { clamp, lerp } from './math.js';
export const MACERACI = { r: .30, h: 1.1, speed: 6.2, accel: 34, air: 27, gravity: 38, jump: 17.2, jumps: 1, lane: 0, step: .32, cut: .42, coyote: .09, buffer: .13 };
export { DUSMAN };
export class MaceraSim {
  constructor(world, T) {
    this.w = world; this.T = T; this.L = T.bolum; this.B = { buyuk: 1.24, can: 3, canPalamut: 50, ziplat: 21.5, ...T.kural }; this.kot = T.kot ?? world.height(this.L.x0, 0); this.L_ = [];
    this.me = new Character(world, { ...MACERACI, ...T.oyuncu?.govde }); this.h0 = this.me.s.h; const y = (v) => this.kot + v;
    this.kutu = (this.L.kutular || []).map(([x, v, tur], i) => ({ i, tur0: tur, x, z: 0, hx: .5, hz: .55, y0: y(v), y1: y(v) + 1, kutu: true }));
    this.zip = (this.L.zipzip || []).map(([x, v]) => ({ x, z: 0, r: .84, y0: y(v) + .55, y1: y(v) + 1, by: y(v), zip: true, an: 9 }));
    this.oynar = (this.L.tablaOynar || []).map((o) => { const m = new Mover(world, { r: 1.24, h: .4, path: (t) => { const k = .5 - .5 * Math.cos(t * 6.28318 / o.sure); return [lerp(o.a[0], o.b[0], k), y(lerp(o.a[1], o.b[1], k)), 0]; } }); m.prev = [...m.p]; return m; });
    this.curuk = (this.L.curuk || []).map(([x, v]) => ({ x, z: 0, hx: .84, hz: .8, by: y(v), y1: y(v), y0: y(v) - .22, curuk: true, t: 0, v: 0 }));
    this.fener = (this.L.fenerler || []).map((x) => ({ x, y: world.height(x, 0) })); this.bastan();
  }
  dinle(f) { this.L_.push(f); return () => this.L_.splice(this.L_.indexOf(f), 1); }
  ol(ad, v) { for (const f of this.L_) f(ad, v); }
  // yeni oyun
  bastan() { const { w, L } = this; Object.assign(this, { t: 0, saat: 0, can: this.B.can, palamut: 0, toplam: 0, dusus: 0, ezilen: 0, buyuk: false, bitti: 0, olum: 0, dokunulmaz: 0, zincir: 0, kontrol: L.x0 }); this.tohum = (L.tohumlar || []).map(([x, v]) => ({ x, y: this.kot + v, al: false })); this.para = (L.palamutlar || []).map(([x, v]) => ({ x, y: Math.max(w.height(x, 0), this.kot - .05) + v, al: false })); for (const f of this.fener) f.yandi = false; this.kur(); this.dogur(); this.ol('bastan'); }
  // düşmanlar ve kutular ilk haline (kontrol noktasından dönünce toplananlar kalır)
  kur() { this.kati = [...this.kutu, ...this.zip, ...this.curuk]; for (const k of this.kutu) Object.assign(k, { tur: k.tur0, sars: 0, kirik: false }); for (const c of this.curuk) Object.assign(c, { t: 0, v: 0, y1: c.by, y0: c.by - .22 }); this.w.dyn = [...this.kati, ...this.oynar]; this.esya = []; this.dusman = (this.L.dusmanlar || []).map((d) => { const y = d.y !== undefined ? this.kot + d.y : this.w.height(d.x, 0); return { ...DUSMAN[d.tur], ...d, x0: d.x, y0: y, y, d: -1, ph: d.x, oldu: 0, prev: [d.x, y] }; }); }
  dogur() { const x = this.kontrol, y = Math.max(this.w.height(x, 0), this.w.water(x, 0)) + .05; this.boyut(false); this.me.reset([x, y, 0], -Math.PI / 2); this.me.s.lane = 0; this.olum = 0; this.zincir = 0; this.ol('dogdu'); }
  boyut(b) { this.buyuk = b; this.me.s.h = this.h0 * (b ? this.B.buyuk : 1); }
  // x hattında ayağın altındaki en yüksek yüzey (eşya ve düşmanlar için)
  yer(x, y, r = .2) { let g = this.w.height(x, 0); for (const o of this.w.dyn) if (Math.abs(o.x - x) < (o.hx ?? o.r) + r * .6 && o.y1 <= y + .25 && o.y1 > g) g = o.y1; return g; }
  duvar(x, y, r) { return this.w.dyn.some((o) => !o.zip && Math.abs(o.x - x) < (o.hx ?? o.r) + r && y + .5 > o.y0 && y + .15 < o.y1); }
  al(n = 1) { const e = Math.floor(this.palamut / this.B.canPalamut); this.palamut += n; if (Math.floor(this.palamut / this.B.canPalamut) > e) { this.can++; this.ol('can'); } }
  vurul(neden) { if (this.dokunulmaz > 0 || this.olum || this.bitti) return; if (this.buyuk) { this.boyut(false); this.dokunulmaz = 1.8; this.ol('kuculdu', neden); return; } this.kaybet(neden); }
  kaybet(neden) { if (this.olum || this.bitti) return; this.olum = .001; this.dusus++; this.can--; this.olV = neden === 'su' ? 0 : 13; this.me.prev = { p: [...this.me.p], q: this.me.q }; this.ol('olum', neden); }
  adim(dt, i = {}) {
    const { me, w } = this; this.saat += dt; for (const m of this.oynar) { m.prev = [...m.p]; m.step(this.saat, dt); }
    if (this.olum) { this.olum += dt; me.prev = { p: [...me.p], q: me.q }; if (this.olum > .35) { this.olV -= 34 * dt; me.p = [me.p[0], me.p[1] + this.olV * dt, me.p[2] + dt * 1.2]; } if (this.olum > 1.7) { if (this.can <= 0) { this.olum = 1.7; if (!this.son_) { this.son_ = true; this.ol('tukendi'); } return; } this.kur(); this.dogur(); } return; }
    this.son_ = false; this.dunyaAdim(dt); if (this.bitti) { this.sonAdim(dt); return; } this.t += dt; this.dokunulmaz = Math.max(0, this.dokunulmaz - dt);
    const vy = me.v[1], hizli = Math.abs(me.v[0]); me.step({ x: i.x || 0, z: 0, jump: (i.zipla || 0) > .5 }, dt); const [x, y] = me.p, L = this.L; if (x < L.x0 - 3) { me.p[0] = L.x0 - 3; me.v[0] = Math.max(0, me.v[0]); }
    if (me.jumped) this.ol('zipla'); if (me.on) { if (me.landed > 3) this.ol('in', me.landed); this.zincir = 0; } me.landed = 0; void hizli;
    // alttan vurulan kutu
    if (vy > 2 && me.v[1] === 0 && !me.on) { let b = null; for (const k of this.kutu) if (!k.kirik && Math.abs(k.y0 - y - me.s.h) < .14 && Math.abs(k.x - x) < .5 + me.s.r && (!b || Math.abs(k.x - x) < Math.abs(b.x - x))) b = k; if (b) this.vurKutu(b); }
    const u = me.on && me.base; if (u?.zip) { u.an = 0; me.on = false; me.base = null; me.v[1] = (i.zipla || 0) > .5 ? this.B.ziplat * 1.08 : this.B.ziplat; me.held = true; me.s_ = 0; this.zipT = .3; this.ol('zipzip', u); } if (u?.curuk && !u.t) { u.t = .001; this.ol('catirda', u); }
    if (this.zipT > 0) { this.zipT -= dt; me.held = false; } // mantardan fırlarken düğmeyi bırakmak zıplayışı kesmesin
    if (me.wade > .30 || y < this.kot - 6) return this.kaybet('su');
    const boy = me.s.h, yakin = (a, r, dy = 0) => Math.abs(a.x - x) < r + me.s.r && a.y + dy > y - r && a.y + dy < y + boy + r;
    for (const p of this.para) if (!p.al && yakin(p, .30, .35)) { p.al = true; this.toplam++; this.al(); this.ol('palamut', p); }
    for (const p of this.tohum) if (!p.al && yakin(p, .45, .45)) { p.al = true; this.ol('tohum', { ...p, n: this.tohum.filter((q) => q.al).length }); }
    for (const e of this.esya) if (e.tur === 'mantar' && e.t > .5 && yakin(e, .30, .3)) { e.son = true; if (this.buyuk) this.al(5); else this.boyut(true); this.ol('buyudu', e); }
    for (const f of this.fener) if (!f.yandi && Math.abs(f.x - x) < 1 && Math.abs(f.y - y) < 4) { f.yandi = true; this.kontrol = f.x; this.ol('fener', f); }
    for (const d of this.dusman) { if (d.oldu || Math.abs(d.x - x) > d.en + me.s.r * .8) continue; const alt = d.ucar ? d.y - d.boy / 2 : d.y; if (y > alt + d.boy || y + boy < alt) continue; if (!d.diken && me.v[1] < -.5 && y > alt + d.boy * .28) { d.oldu = .001; this.ezilen++; this.zincir++; this.al(this.zincir); me.v[1] = (i.zipla || 0) > .5 ? 17 : 10.5; me.held = false; this.ol('ezdi', { ...d, n: this.zincir }); } else this.vurul(d.tur); }
    if (x > L.son - .2) { this.bitti = .001; this.ol('bitti'); }
  }
  vurKutu(k) {
    k.sars = .22; for (const d of this.dusman) if (!d.oldu && !d.ucar && Math.abs(d.x - k.x) < .8 && Math.abs(d.y - k.y1) < .4) { d.oldu = .001; d.dus = 6; this.al(); this.ol('ezdi', { ...d, n: 1 }); }
    if (k.tur === '?') { k.tur = 'b'; this.al(); this.toplam++; this.esya.push({ tur: 'pop', x: k.x, y: k.y1, y0: k.y1, t: 0, prev: [k.x, k.y1] }); this.ol('kutu', k); }
    else if (k.tur === 'm') { k.tur = 'b'; this.esya.push({ tur: 'mantar', x: k.x, y: k.y0 + .15, y0: k.y1, t: 0, d: 1, v: 0, prev: [k.x, k.y0] }); this.ol('mantarCikti', k); }
    else if (k.tur === 'k' && this.buyuk) { k.kirik = true; this.w.dyn = this.w.dyn.filter((o) => o !== k); this.ol('kirildi', k); } else this.ol('tok', k);
  }
  dunyaAdim(dt) {
    for (const k of this.kutu) k.sars = Math.max(0, k.sars - dt); for (const z of this.zip) z.an += dt;
    for (const c of this.curuk) if (c.t) { c.t += dt; if (c.t > .55 && c.t < 3) { c.v += 26 * dt; c.y1 -= c.v * dt; } else if (c.t >= 3) { c.v = 0; c.y1 = lerp(c.by - .8, c.by, clamp((c.t - 3) / .5, 0, 1)); if (c.t > 3.5) c.t = 0; } c.y0 = c.y1 - .22; }
    for (const e of this.esya) { e.prev = [e.x, e.y]; e.t += dt; if (e.tur === 'pop') { e.y = e.y0 + 7 * e.t - 12 * e.t * e.t; if (e.t > .55) e.son = true; } else if (e.t < .5) e.y = lerp(e.y0 - .85, e.y0, e.t / .5); else { e.x += e.d * 2.3 * dt; if (this.duvar(e.x, e.y, .3)) { e.d = -e.d; e.x += e.d * .05; } e.v -= 26 * dt; e.y += e.v * dt; const g = this.yer(e.x, e.y); if (e.y <= g) { e.y = g; e.v = 0; } if (e.y < this.w.water(e.x, 0) - .2 && g < this.w.water(e.x, 0)) e.son = true; } } this.esya = this.esya.filter((e) => !e.son);
    const yk = this.me.p[0]; for (const d of this.dusman) { d.prev = [d.x, d.y]; if (d.oldu) { d.oldu += dt; if (d.dus !== undefined || d.ucar) { d.dus = (d.dus ?? 0) - 26 * dt; d.y += d.dus * dt; } continue; } if (Math.abs(d.x - yk) > 26) continue; d.ph += dt; const h = sicrayis(d); if (!d.sicra || h) d.x += d.d * d.hiz * dt; if (!h && (d.x - d.x0) * d.d > d.gez) d.d = -d.d; d.y = d.ucar ? d.y0 + Math.sin(d.ph * 2.6) * .45 : this.w.height(d.x, 0) + Math.sin(h * Math.PI) * (d.sicra?.boy || 0); }
  }
  // bitişte Ulu Ağaç'ın kovuğuna yürür
  sonAdim(dt) { const { me } = this; this.bitti += dt; const h = this.L.sonZ ?? -1.0, z = me.s.lane, ge = z - h; if (me.on && ge > .02) { me.s.lane = Math.max(h, z - dt * 1.7); me.step({ x: clamp((this.L.son - me.p[0]) * .5, -.4, .4), z: 0, face: 0 }, dt); this.sonHiz = [0, 0, -1.7]; } else { me.step({ x: 0, z: 0, face: ge > .02 ? undefined : Math.PI }, dt); this.sonHiz = null; } }
}
