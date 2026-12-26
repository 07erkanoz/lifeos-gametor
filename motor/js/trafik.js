// Yaşayan şehir: trafik (IDM takip, ışık, geçiş hakkı, yayaya yol verme) ve kaldırımdaki yayalar. İkisi de SehirAgi üstünde yürür.
//   const trafik = new Trafik(ag, { adet: 40 }), yaya = new Yayalar(ag, { adet: 60, trafik });
//   her karede: trafik.adim(dt, { odak: oyuncu.p, engel: [{ x, z, r, v }] }); yaya.adim(dt, { odak });
//   trafik.arac[i] -> { x, y, z, yaw, v, fren, tur, renk, teker }   yaya.kisi[i] -> { x, y, z, yaw, v, tohum }
import { clamp, mulberry } from './math.js';
import { cizgiNokta } from './sehirag.js';
const DT = 1 / 30;
export const ARAC_TUR = { kompakt: { boy: 3.9, a: 1.6, T: 1.25, pay: .4 }, sedan: { boy: 4.5, a: 1.7, T: 1.2, pay: .35 }, kamyonet: { boy: 5.2, a: 1.3, T: 1.4, pay: .2 }, otobus: { boy: 10.5, a: .9, T: 1.6, pay: .05 } };
const acik = (a) => Math.atan2(Math.sin(a), Math.cos(a));
// virajda yavaşlama: şeridin her noktasında izin verilen hız, geriye doğru frenle yumuşatılır
function hizCizgisi(l) { const n = l.P.length, V = new Float32Array(n).fill(l.hiz); if (l.tur === 'yol') for (let i = 1; i < n - 1; i++) { const [a, b, c] = [l.P[i - 1], l.P[i], l.P[i + 1]], g = Math.abs(acik(Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]))), k = g / ((l.S[i + 1] - l.S[i - 1]) / 2 || 1); V[i] = Math.min(l.hiz, Math.sqrt(2.4 / Math.max(k, 1e-4))); } for (let i = n - 2; i >= 0; i--) V[i] = Math.min(V[i], Math.sqrt(V[i + 1] ** 2 + 3 * (l.S[i + 1] - l.S[i]))); return V; }
class Dongu { // sabit adım + ara değer
  adim(dt, o = {}) { this.birikim = Math.min(this.birikim + dt, .2); while (this.birikim >= DT) { this.birikim -= DT; this.t += DT; for (const k of this.liste) { k.ox = k.nx; k.oz = k.nz; k.oy = k.ny; k.oyaw = k.nyaw; } this.tik(o); } const f = this.birikim / DT; for (const k of this.liste) { k.x = k.ox + (k.nx - k.ox) * f; k.z = k.oz + (k.nz - k.oz) * f; k.y = k.oy + (k.ny - k.oy) * f; k.yaw = k.oyaw + acik(k.nyaw - k.oyaw) * f; } }
  sabitle(k) { k.x = k.ox = k.nx; k.z = k.oz = k.nz; k.y = k.oy = k.ny; k.yaw = k.oyaw = k.nyaw; }
}
export class Trafik extends Dongu {
  constructor(ag, { adet = 30, tohum = 11, tur = ARAC_TUR, halka = [70, 150], sil = 190 } = {}) {
    super(); Object.assign(this, { ag, tur, halka, sil }); this.R = mulberry(tohum); this.t = 0; this.birikim = 0; this.arac = this.liste = []; const n = ag.serit.length; this.tut = new Int16Array(n); this.yayaVar = new Int16Array(ag.yaya.length); this.yayaBekle = new Float32Array(ag.yaya.length); for (const l of ag.serit) l.V ??= hizCizgisi(l);
    this.yol = ag.serit.filter((l) => l.tur === 'yol' && l.boy > 12); const top = this.yol.reduce((a, l) => a + l.boy, 0); this.kapasite = Math.floor(top / 16); for (let i = 0; i < Math.min(adet, this.kapasite); i++) this.#dogur({}, null);
  }
  #turSec() { let r = this.R() * Object.values(this.tur).reduce((a, t) => a + t.pay, 0); for (const [k, t] of Object.entries(this.tur)) if ((r -= t.pay) <= 0) return k; return Object.keys(this.tur)[0]; }
  #dogur(c, odak) { // boş bir şerit yerine koy; odak varsa halkanın içinden, yakın olmayan yerden seç
    for (let d = 0; d < 40; d++) { const l = this.yol[(this.R() * this.yol.length) | 0], tur = c.tur || this.#turSec(), T = this.tur[tur], s = T.boy / 2 + 1 + this.R() * (l.boy - T.boy - 6); if (s < T.boy / 2) continue; if (this.arac.some((a) => a !== c && a.l === l && Math.abs(a.s - s) < (a.boy + T.boy) / 2 + 5)) continue; if (this.arac.some((a) => a !== c && a.l.tur === 'kavsak' && a.rez === a.l.id && l.onceki.includes(a.l.id) && s < 22)) continue;
      const p = cizgiNokta(l.P, l.S, s); if (odak) { const u = Math.hypot(p[0] - odak[0], p[1] - odak[2]); if (u < this.halka[0] || u > this.halka[1]) continue; }
      Object.assign(c, { l, s, onc: null, tur, boy: T.boy, a: T.a, T: T.T * (.85 + this.R() * .3), huy: .88 + this.R() * .2, v: l.hiz * .6, rez: -1, bekle: 0, renk: c.renk ?? (this.R() * 1e6) | 0, teker: 0, fren: 0, takili: 0, sinyal: 0 }); this.#sec(c); if (!this.arac.includes(c)) { c.id = this.arac.length; this.arac.push(c); } this.#yaz(c); this.sabitle(c); return true; } return false; }
  #sec(c) { const S = this.ag.serit, L = c.l.sonraki.map((i) => S[i]); if (!L.length) { c.son = null; return; } let r = this.R(); const w = L.map((b) => (b.donus === 'duz' ? 2.2 : b.donus === 'sol' ? .8 : 1)), t = w.reduce((a, b) => a + b, 0); r *= t; c.son = L[L.length - 1]; for (let i = 0; i < L.length; i++) if ((r -= w[i]) <= 0) { c.son = L[i]; break; } c.sinyal = c.son.donus === 'sol' ? -1 : c.son.donus === 'sag' ? 1 : 0; }
  // aracın izi üstünde ds kadar ilerideki (eksi: gerideki) nokta
  iz(c, ds) { let s = c.s + ds, l = c.l; if (s < 0 && c.onc) { l = c.onc; s += l.boy; } else if (s > l.boy) { const n = l.tur === 'yol' ? c.son : this.ag.serit[l.cik]; if (n) { s -= l.boy; l = n; } } return cizgiNokta(l.P, l.S, s); }
  #yaz(c) { const d = c.boy * .3, a = this.iz(c, d), b = this.iz(c, -d); c.nx = (a[0] + b[0]) / 2; c.nz = (a[1] + b[1]) / 2; c.ny = this.ag.kot(c.nx, c.nz); c.nyaw = Math.atan2(b[0] - a[0], b[1] - a[1]); }
  #bosYer(b, c) { const L = this.dizi[b.cik]; let yer = 1e9; if (L.length) { const k = L[L.length - 1]; yer = k.s - k.boy / 2 + k.v * .8; } for (const k of this.arac) if (k !== c && k.rez >= 0 && k.l.id !== b.cik && this.ag.serit[k.rez].cik === b.cik) yer -= k.boy + 2.5; return yer > c.boy + 2; }
  #izin(c, d) { // durma çizgisini geçebilir mi?
    const b = c.son, kv = this.ag.kavsak[b.kavsak]; if (kv.isik >= 0) { const I = this.ag.isikDurumu(kv.isik, this.t), E = this.ag.isik[kv.isik].evre[I.evre]; if (!E.serit.includes(c.l.id)) return false; if (I.renk === 'kirmizi') return false; if (I.renk === 'sari' && !(d < c.v * c.v / 7) && !(b.donus === 'sol' && d < 2.5)) return false; }
    if (b.cakisan.some((i) => this.tut[i] > 0)) return false; for (const g of b.yayaGecit) { if (this.yayaVar[g]) return false; if (kv.isik < 0 && this.yayaBekle[g] > 2.5) return false; }
    if (!this.#bosYer(b, c)) return false;
    if (kv.isik < 0) for (const i of b.cakisan) for (const k of this.dizi[this.ag.serit[i].gir].slice(0, 1)) if (k.son?.id === i && k.bekle > Math.max(2.5, c.bekle) && this.#bosYer(k.son, k)) return false; // en uzun bekleyen önce
    return true; }
  // araç trafikten çıkar (oyuncu bindi): ayırdığı kavşak yeri boşalır
  al(c) { const i = this.arac.indexOf(c); if (i < 0) return null; if (c.rez >= 0) { this.tut[c.rez]--; c.rez = -1; } this.arac.splice(i, 1); this.#dogur({}, [c.nx, 0, c.nz]); return c; }
  // çarpma: j dürtüsü (N·s), değme noktası. Araç şeridinden kopar, sürtünmeyle durur; az kaydıysa yoluna döner
  carp(c, jx, jz, px, pz, kutle = 1400) { const k = c.serbest ||= { vx: -Math.sin(c.nyaw) * c.v, vz: -Math.cos(c.nyaw) * c.v, w: 0, t: 0, x: c.nx, z: c.nz, yaw: c.nyaw }; k.t = 0; k.vx += jx / kutle; k.vz += jz / kutle; k.w += clamp(((pz - c.nz) * jx - (px - c.nx) * jz) / (kutle * 1.9), -4, 4); c.v = 0; }
  #kay(c, odak) { const k = c.serbest, fx = -Math.sin(c.nyaw), fz = -Math.cos(c.nyaw); let il = k.vx * fx + k.vz * fz, ya = k.vx * fz - k.vz * fx; const az = (v, a) => Math.sign(v) * Math.max(0, Math.abs(v) - a * DT); il = az(il, 5); ya = az(ya, 7.5); k.vx = il * fx + ya * fz; k.vz = il * fz - ya * fx; k.w = az(k.w * .985, 2.2); c.nx += k.vx * DT; c.nz += k.vz * DT; c.nyaw += k.w * DT; c.v = Math.abs(il) + Math.abs(ya); c.fren = 1; c.teker += il * DT; if (c.v < .05) k.t += DT; if (k.t > 2 && Math.hypot(c.nx - k.x, c.nz - k.z) < .5 && Math.abs(acik(c.nyaw - k.yaw)) < .12) { c.serbest = null; c.v = 0; } else if (k.t > 9 && (!odak || Math.hypot(c.nx - odak[0], c.nz - odak[2]) > 45)) { if (c.rez >= 0) { this.tut[c.rez]--; c.rez = -1; } c.serbest = null; this.#dogur(c, odak); } }
  tik({ odak = null, engel = [] }) {
    const S = this.ag.serit, D = this.dizi = this.dizi || S.map(() => []); for (const l of D) l.length = 0; for (const c of this.arac) D[c.l.id].push(c); for (const l of D) if (l.length > 1) l.sort((a, b) => b.s - a.s);
    for (const b of S) if (b.tur === 'kavsak' && !b.yayaGecit) { const kv = this.ag.kavsak[b.kavsak]; b.yayaGecit = [...b.gecit, ...kv.kol.filter((k) => k.gecit !== undefined && k.y.id === S[b.gir].yol).map((k) => k.gecit)]; }
    for (const c of this.arac) {
      if (c.serbest) { this.#kay(c, odak); continue; }
      const l = c.l; let bos = 1e9, vo = 0; const on = (g, v) => { const e = g - Math.max(0, (c.v - v)) * .3; if (e < bos - Math.max(0, (c.v - vo)) * .3) { bos = g; vo = v; } };
      let i = 0; for (; l.V.length - 1 > i && l.S[i + 1] < c.s; i++); let v0 = Math.min(l.hiz * c.huy, l.V[i]); const kal = l.boy - c.s, dd = kal - c.boy / 2, n = l.tur === 'yol' ? c.son : S[l.cik];
      const L = D[l.id], sira = L.indexOf(c); if (sira > 0) { const k = L[sira - 1]; on(k.s - c.s - (k.boy + c.boy) / 2, k.v); }
      if (n) { v0 = Math.min(v0, Math.sqrt(n.V[0] ** 2 * (n.tur === 'kavsak' ? 1 : 1.3) + 3 * Math.max(0, kal))); if (sira === 0) { for (const m of l.tur === 'yol' ? l.sonraki : [n.id]) { const K = D[m]; if (!K.length) continue; const k = K[K.length - 1]; if (m === n.id || k.s < k.boy / 2 + 3) on(kal + k.s - (k.boy + c.boy) / 2, k.v); } if (l.tur === 'yol' && !D[n.id].length) { const K = D[n.cik]; if (K.length) { const k = K[K.length - 1]; on(kal + n.boy + k.s - (k.boy + c.boy) / 2, k.v); } } } }
      if (l.tur === 'yol' && n && c.rez < 0) { if (sira === 0 && dd < Math.max(6, c.v * c.v / 3.4 + 5) && this.#izin(c, dd)) { c.rez = n.id; this.tut[n.id]++; c.bekle = 0; } else on(dd - .3 + 2, 0); }
      const q = c.nyaw, fx = -Math.sin(q), fz = -Math.cos(q); for (const e of engel) { const X = e.x - c.nx, Z = e.z - c.nz, f = X * fx + Z * fz, y = Math.abs(X * fz - Z * fx); if (f > 0 && f < 40 && y < 1.15 + (e.r || .4)) on(f - c.boy / 2 - (e.r || .4), Math.max(0, e.v || 0)); }
      const g = Math.max(bos, .05), dv = c.v - vo, s0 = 2, y = s0 + Math.max(0, c.v * c.T + c.v * dv / (2 * Math.sqrt(c.a * 2.2))); let a = c.a * (1 - (c.v / Math.max(v0, .5)) ** 4 - (bos < 1e8 ? (y / g) ** 2 : 0)); a = clamp(a, -8, c.a); if (bos < 1.2) a = -8;
      c.v = Math.max(0, c.v + a * DT); c.fren += ((a < -.6 || c.v < .15 ? 1 : 0) - c.fren) * .3; c.ivme = a; const yol = c.v * DT; c.s += yol; c.teker += yol; c.bekle = c.v < .3 ? c.bekle + DT : dd < 12 ? c.bekle : 0; c.takili = c.v < .1 ? c.takili + DT : 0;
      if (c.s > l.boy && n) { c.s -= l.boy; c.onc = l; c.l = n; if (n.tur === 'yol') this.#sec(c); } if (c.rez >= 0 && c.l.tur === 'yol' && c.l.id === S[c.rez].cik && c.s > c.boy / 2 + .3) { this.tut[c.rez]--; c.rez = -1; }
      this.#yaz(c); if (odak && Math.hypot(c.nx - odak[0], c.nz - odak[2]) > this.sil && c.rez < 0) this.#dogur(c, odak);
    }
  }
}
export class Yayalar extends Dongu {
  // duran: kaldırımda bekleyen, çevresine bakan, ikişerli konuşan kişi sayısı (yalnız hareketi, yürüyenlerle aynı listede)
  constructor(ag, { adet = 40, duran = 0, tohum = 23, trafik = null, halka = [35, 95], sil = 120 } = {}) { super(); Object.assign(this, { ag, trafik, halka, sil }); this.R = mulberry(tohum); this.t = 0; this.birikim = 0; this.kisi = this.liste = []; this.kal = ag.yaya.filter((e) => e.tur !== 'gecit'); for (let i = 0; i < adet; i++) this.#dogur({}, null); for (let i = 0; i < duran; i++) this.#dur({}, null, i % 5 < 3 ? null : this.kisi.at(-1)); }
  // bekleyen: es verilirse onun karşısına geçer ve konuşurlar
  #dur(k, odak, es) { if (es?.es || !es?.duran) es = null; if (es) { const a = es.nyaw, u = .95 + this.R() * .2; if (!this.kisi.includes(k)) { k.id = this.kisi.length; k.tohum = (this.R() * 1e9) | 0; this.kisi.push(k); } Object.assign(k, { e: es.e, s: es.s, yon: es.yon, v: 0, hiz: 1.2, kay: 0, yer: es.yer, bekle: 0, gec: null, nx: es.nx - Math.sin(a) * u, nz: es.nz - Math.cos(a) * u, ny: es.ny, nyaw: a + Math.PI + (this.R() - .5) * .3, duran: 'dinle', es }); es.duran = 'konus'; es.es = k; } else { this.#dogur(k, odak); const yan = Math.sign(k.yer * k.yon) || 1; k.yer = k.e.gen * .5 > .9 ? .34 : .3; k.v = 0; const h = this.#hedef(k, k.s); k.nx = h[0]; k.nz = h[1]; k.nyaw += (this.R() < .5 ? 1 : -1) * (Math.PI / 2 + (this.R() - .5) * .8) * yan; k.ny = this.#yer(k); k.duran = this.R() < .5 ? 'bekle' : 'bak'; k.es = null; } this.sabitle(k); }
  // ayağın altındaki yükseklik: dünya verilmişse kaldırım, rampa, merdiven dahil
  #yer(k) { return this.world ? this.world.top(k.nx, k.nz, (k.ny ?? 0) + .6) : ag0(this.ag, [k.nx, k.nz]); }
  #dogur(k, odak) { for (let d = 0; d < 40; d++) { const e = this.kal[(this.R() * this.kal.length) | 0], s = this.R() * e.boy, p = cizgiNokta(e.P, e.S, s); if (odak) { const u = Math.hypot(p[0] - odak[0], p[1] - odak[2]); if (u < this.halka[0] || u > this.halka[1]) continue; } Object.assign(k, { e, s, yon: this.R() < .5 ? 1 : -1, hiz: 1.05 + this.R() * .55, v: 1, yer: .12 + this.R() * .28, kay: 0, bekle: 0, gec: null, tohum: k.tohum ?? (this.R() * 1e9) | 0 }); if (!this.kisi.includes(k)) { k.id = this.kisi.length; this.kisi.push(k); } const h = this.#hedef(k, k.s); k.nx = h[0]; k.nz = h[1]; k.ny = 0; k.ny = this.#yer(k); k.nyaw = Math.atan2(-h[2], -h[3]); this.sabitle(k); return; } }
  #hedef(k, s) { const q = cizgiNokta(k.e.P, k.e.S, s), dx = q[2] * k.yon, dz = q[3] * k.yon, y = k.e.gen * k.yer + k.kay; return [q[0] - dz * y, q[1] + dx * y, dx, dz]; }
  #sonraki(k) { const n = k.yon > 0 ? k.e.b : k.e.a, L = this.ag.yayaKomsu[n].filter((i) => i !== k.e.id).map((i) => this.ag.yaya[i]); if (!L.length) { k.yon *= -1; return null; } const w = L.map((e) => (e.tur === 'gecit' ? (k.e.tur === 'gecit' ? .05 : .7) : 1)); let r = this.R() * w.reduce((a, b) => a + b, 0); for (let i = 0; i < L.length; i++) if ((r -= w[i]) <= 0) return { e: L[i], yon: L[i].a === n ? 1 : -1 }; return { e: L[0], yon: L[0].a === n ? 1 : -1 }; }
  #gecebilir(e) { if (!this.ag.yayaIzni(e, this.t)) return false; const T = this.trafik; if (!T) return true; for (const b of this.ag.kavsak[e.kavsak].baglanti) if (T.tut[b.id] > 0 && b.yayaGecit?.includes(e.id)) return false; return true; }
  // kişi yere düşer (araç çarptı, vuruldu): uzaklaşınca başka yerde yeniden doğar
  dus(k) { k.dustu ||= 1e-3; k.v = 0; if (this.trafik && k.e.tur === 'gecit') { this.trafik.yayaVar[k.e.id]--; k.e = this.kal[0]; } }
  // bekleyen ya da konuşan kişi yürümeye başlar (ör. silah sesinden kaçarken)
  kalk(k) { if (!k.duran) return; k.duran = null; k.v = 0; if (k.es) { k.es.duran = null; k.es.es = null; k.es = null; } }
  tik({ odak = null, engel = [] }) {
    const T = this.trafik, G = new Map(), kare = (x, z) => Math.floor(x / 3) * 4096 + Math.floor(z / 3); for (const k of this.kisi) { const a = kare(k.nx, k.nz); G.has(a) ? G.get(a).push(k) : G.set(a, [k]); } if (T) T.yayaBekle.fill(0);
    for (const k of this.kisi) {
      if (k.dustu) { k.dustu += DT; if (k.dustu > 12 && (!odak || Math.hypot(k.nx - odak[0], k.nz - odak[2]) > 30)) { k.dustu = 0; k.dogdu = (k.dogdu || 0) + 1; k.duran = null; if (k.es) k.es = k.es.es = null; this.#dogur(k, odak); } continue; }
      if (k.duran) { if (odak && Math.hypot(k.nx - odak[0], k.nz - odak[2]) > this.sil) { const e = k.es; if (e && k.duran === 'dinle') continue; this.#dur(k, odak); if (e) { e.duran = 'x'; e.es = null; k.es = null; this.#dur(e, odak, k); } } else if (this.R() < DT / 25 && k.es) { const e = k.es, d = k.duran; k.duran = e.duran; e.duran = d; } continue; }
      let v = k.hiz, it = 0; for (const e of engel) { if (!((e.v || 0) > 3)) continue; const X = k.nx - e.x, Z = k.nz - e.z, il = X * (e.yx || 0) + Z * (e.yz || 0); if (e.yx === undefined ? Math.hypot(X, Z) < 5 + e.v * .7 : il > 0 && il < 4 + e.v * 1.1 && Math.abs(X * e.yz - Z * e.yx) < 1.9) k.kork = 2.5; } if (k.kork > 0) { k.kork -= DT; v = 3.6; } const h = this.#hedef(k, k.s); if (k.e.tur === 'gecit') v = Math.max(v, 1.45);
      for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const o of G.get((Math.floor(k.nx / 3) + a) * 4096 + Math.floor(k.nz / 3) + b) || []) { if (o === k) continue; const X = o.nx - k.nx, Z = o.nz - k.nz, f = X * h[2] + Z * h[3], y = -X * h[3] + Z * h[2]; if (f > 0 && f < 1.9 && Math.abs(y) < .65) { it -= Math.sign(y || k.id - o.id) * (1.9 - f) * .5; if (f < .8 && o.v < v) v = Math.min(v, Math.max(.25, o.v)); } const D = Math.hypot(X, Z); if (D < .72 && !o.dustu) { it -= Math.sign(y || k.id - o.id) * (.72 - D) * 2.6; if (k.id > o.id && f > -.35 && v > .5) v = Math.max(.35, v * .62); } }
      const sin = k.e.gen * .5 - .3; k.kay = clamp(k.kay + (it - k.kay * .6) * DT * 2, -sin - k.e.gen * k.yer, sin - k.e.gen * k.yer);
      const kal = k.yon > 0 ? k.e.boy - k.s : k.s; if (kal < .3) { k.gec ??= this.#sonraki(k); const g = k.gec; if (g) { if (g.e.tur === 'gecit' && !this.#gecebilir(g.e)) { v = 0; k.bekle += DT; if (T) T.yayaBekle[g.e.id] = Math.max(T.yayaBekle[g.e.id], k.bekle); } else { if (T) { if (k.e.tur === 'gecit') T.yayaVar[k.e.id]--; if (g.e.tur === 'gecit') T.yayaVar[g.e.id]++; } k.e = g.e; k.yon = g.yon; k.s = g.yon > 0 ? 0 : g.e.boy; k.gec = null; k.bekle = 0; } } }
      k.v += clamp((v - k.v) * 8, k.kork > 0 ? -6 : -3.2, k.kork > 0 ? 5 : 1.8) * DT; k.s = clamp(k.s + k.yon * k.v * DT, 0, k.e.boy); const q = this.#hedef(k, k.s), X = q[0] - k.nx, Z = q[1] - k.nz, m = Math.hypot(X, Z), a = Math.min(m, Math.max(k.v * 1.35, m * 1.2) * DT); if (m > 1e-4) { k.nx += X / m * a; k.nz += Z / m * a; } const hx = a / DT > .25 ? X / m : q[2], hz = a / DT > .25 ? Z / m : q[3]; { const ac = acik(Math.atan2(-hx, -hz) - k.nyaw), en = k.kork > 0 ? 6 : 2.8, w = clamp(ac * 5, -en, en); k.don = (k.don || 0) + clamp(w - (k.don || 0), -14 * DT, 14 * DT); k.nyaw += k.don * DT; }   // dönüş yumuşak başlar ve biter
      { const h = this.#yer(k) - k.ny; k.ny += Math.abs(h) > .5 ? h : clamp(h, -1.1 * DT, 1.1 * DT); }
      if (odak && k.e.tur !== 'gecit' && Math.hypot(k.nx - odak[0], k.nz - odak[2]) > this.sil) this.#dogur(k, odak);
    }
  }
}
const ag0 = (ag, p) => ag.kot(p[0], p[1]);
