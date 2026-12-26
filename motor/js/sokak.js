// Sokaktaki görüntü: trafik araçları, park etmiş araçlar ve yürüyen insanlar ekrana.
//   const arac = new AracCizer(ag, { world, doluluk: .6 }), halk = new Kalabalik(app.rd, yaya, { adlar: ['sivil1', ...], world });
//   sahne: { dyn: arac.ciz(trafik, goz, { gece }), kisiler: halk.ciz(dt, goz, ileri) }
import * as M from './math.js'; import { Kisi } from './kisi.js'; import { FILO } from './filo.js';
const { clamp, lerp, mulberry } = M, X = [1, 0, 0], Y = [0, 1, 0];
// blender/hazir_arac.py OLCU ile aynı (oyun uzayı: ön -z): dingil [ön, arka], iz genişliği, teker yarıçapı
export const OTO = {
  kompakt: { boy: 3.9, en: 1.74, yuk: 1.49, dingil: [-1.24, 1.24], iz: 1.5, r: .31, teker: 'teker_kompakt', kutle: 1150 },
  sedan: { boy: 4.5, en: 1.8, yuk: 1.45, dingil: [-1.36, 1.34], iz: 1.56, r: .33, teker: 'teker_sedan', kutle: 1400 },
  taksi: { boy: 4.5, en: 1.8, yuk: 1.57, dingil: [-1.36, 1.34], iz: 1.56, r: .33, teker: 'teker_sedan', kutle: 1420 },
  kamyonet: { boy: 5.2, en: 1.9, yuk: 1.82, dingil: [-1.66, 1.56], iz: 1.62, r: .39, teker: 'teker_kamyonet', kutle: 1950 },
  otobus: { boy: 10.5, en: 2.52, yuk: 3.05, dingil: [-2.75, 2.75], iz: 2.14, r: .48, teker: 'teker_otobus', kutle: 9500 },
};
Object.assign(OTO, FILO);   // hazır araç paketi (blender/arac_paketi.py): new Trafik(ag, { tur: FILO }), new AracCizer(ag, { filo: FILO })
// gerçek yollardaki renk dağılımına yakın (doğrusal rgb, pay)
export const BOYA = [[.86, .86, .84, 20], [.42, .43, .44, 18], [.13, .135, .14, 14], [.035, .036, .04, 14], [.03, .075, .2, 8], [.36, .028, .024, 7], [.09, .2, .38, 4], [.05, .13, .085, 3], [.42, .33, .22, 3], [.55, .2, .03, 2]];
export function boyaSec(r) { let t = r * BOYA.reduce((a, b) => a + b[3], 0); for (const b of BOYA) if ((t -= b[3]) <= 0) return b; return BOYA[0]; }
const OTOBUS = [[.62, .06, .05], [.05, .22, .42], [.72, .55, .1]], TAKSI = [.86, .5, .02], kar = (n) => { let h = Math.imul(Math.floor(n * 16) ^ 0x9e3779b9, 0x85ebca6b); h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export class AracCizer {
  // doluluk: park yerlerinin dolu oranı; world verilirse park eden araçlar katı olur
  constructor(ag, { world, doluluk = .6, tohum = 5, taksi = .14, tur = OTO, filo = null, gorus = 170 } = {}) {
    const PF = filo && Object.entries(filo).filter(([, o]) => o.boy < 5.4 && o.parkta !== 0), pt = PF?.reduce((a, [, o]) => a + o.pay, 0), parkSec = (r) => { if (!PF) return r < .5 ? 'kompakt' : r < .8 ? 'sedan' : 'kamyonet'; r *= pt; for (const [k, o] of PF) if ((r -= o.pay) <= 0) return k; return PF[0][0]; };
    this.tur = tur; this.taksi = taksi; this.gorus = gorus; const R = mulberry(tohum); this.park = []; for (const q of ag.park) { if (R() > doluluk) continue; const t = parkSec(R()), o = tur[t], yaw = q.yaw + (R() - .5) * .05, p = [q.p[0] + (R() - .5) * .12, (q.p[1] || 0) + .015, q.p[2] + (R() - .5) * .5], c = { park: true, tur: t, x: p[0], y: p[1], z: p[2], yaw, renk: (R() * 1e6) | 0, teker: R() * 3, fren: 0, sinyal: 0, v: 0, st: (R() - .5) * .3 }; this.park.push(c); if (world) { c.kati = { x: c.x, z: c.z, hx: o.en / 2, hz: o.boy / 2, yaw, h: o.yuk, y0: 0, y1: o.yuk, arac: c }; world.dyn.push(c.kati); } }
  }
  gorunen(c) { if (c.ad) return c.ad; return (c.ad = c.tur === 'sedan' && !c.park && kar(c.renk) < this.taksi * 2.2 ? 'taksi' : c.tur); }
  boyasi(c) { return (c.boya ??= this.tur[c.ad]?.renkli ? [.87, .87, .87] : this.tur[c.ad]?.is && kar(c.renk + 3) < this.tur[c.ad].is ? BOYA[0] : c.ad === 'taksi' ? TAKSI : c.ad === 'otobus' ? OTOBUS[c.renk % 3] : boyaSec(kar(c.renk + .5))); }
  // tek araç: gövde + dört teker. q: tam dönüş (fizikli araç), wy: teker yükseklikleri
  parca(c, D, { uz = 0, gece = 0, q, susp, hasar } = {}) {
    const ad = this.gorunen(c), o = this.tur[ad], b = this.boyasi(c), yat = c.yat = lerp(c.yat || 0, clamp((c.ivme || 0) * .006, -.035, .02), .12), Q = q || M.qmul(M.qyaw(c.yaw), Math.abs(yat) > .0005 ? M.qaxis(X, yat) : [0, 0, 0, 1]), p = [c.x, c.y, c.z], lod = uz < 14 ? 0 : uz < 45 ? 1 : 2;
    D.push({ id: ad, mat: M.trs(p, Q, 1), tint: [b[0], b[1], b[2], 1 + clamp(c.fren || 0, 0, 1)], glow: c.park ? 0 : gece * 2.4, lod, yer: c.y, own: 1, hasar, blob: false, alt: [o.en / 2, o.boy / 2, c.x, c.z, c.yaw, uz] }); if (uz > 110) return;
    if (!c.park && !q) { const d = M.clamp(Math.atan2(Math.sin(c.nyaw - c.oyaw), Math.cos(c.nyaw - c.oyaw)) * 30 * (o.dingil[1] - o.dingil[0]) / Math.max(c.v, 1.2), -.6, .6); c.st = lerp(c.st || 0, d, .12); }
    for (let i = 0; i < 4; i++) { const sol = i & 1 ? 1 : -1, on = i < 2, y = susp ? susp[i] : o.r, w = M.add(p, M.qrot(Q, [sol * (on ? o.iz : o.iza || o.iz) / 2, y, o.dingil[on ? 0 : 1]])), sp = M.qaxis(X, -(c.teker || 0) / o.r), yon = M.qmul(M.qaxis(Y, on ? c.st || 0 : 0), sp); D.push({ id: o.teker, mat: M.trs(w, M.qmul(Q, sol > 0 ? yon : M.qmul(yon, M.qaxis(Y, Math.PI))), 1), lod: lod + (uz > 8 ? 1 : 0) > 2 ? 2 : lod + (uz > 8 ? 1 : 0), noShadow: uz > 24, yer: c.y, own: 1, blob: false });
      if (o.kaliper && uz < 24) { const d = M.qaxis(Y, on ? c.st || 0 : 0); D.push({ id: o.kaliper, mat: M.trs(w, M.qmul(Q, sol > 0 ? d : M.qmul(d, M.qaxis([0, 0, 1], Math.PI))), 1), lod: 0, noShadow: true, yer: c.y, own: 1, blob: false }); } }   // kaliper direksiyonla döner, tekerle dönmez
  }
  // gece yol aydınlatması: en yakın araçların farları [x, z, yön x, yön z]
  farlar(trafik, eye, oto) { const L = [...trafik.arac, ...(oto ? [oto] : [])].map((c) => [Math.hypot(c.x - eye[0], c.z - eye[2]), c]).filter((a) => a[0] < 70).sort((a, b) => a[0] - b[0]).slice(0, 8); return L.map(([, c]) => { const f = [-Math.sin(c.yaw), -Math.cos(c.yaw)], b = this.tur[this.gorunen(c)].boy / 2; return [c.x + f[0] * b, c.z + f[1] * b, ...f]; }); }
  // ses için en yakın hareketli araçlar: [uzaklık, yan, hız, kalın]
  duyulan(trafik, p, sag, n = 3) { return trafik.arac.map((c) => [Math.hypot(c.x - p[0], c.z - p[2]), c]).filter((a) => a[0] < 45).sort((a, b) => a[0] - b[0]).slice(0, n).map(([u, c]) => [u, ((c.x - p[0]) * sag[0] + (c.z - p[2]) * sag[2]) / Math.max(u, 3), c.v, (this.tur[c.tur]?.kutle || 0) > 3500]); }
  ciz(trafik, eye, { gece = 0, ileri = null } = {}) { const D = [], bak = (c) => { const x = c.x - eye[0], z = c.z - eye[2], u = Math.hypot(x, z); if (u > this.gorus || c.gizli) return; if (ileri && u > 26 && x * ileri[0] + z * ileri[2] < -8) return; this.parca(c, D, { uz: u, gece }); }; if (trafik) for (const c of trafik.arac) bak(c); for (const c of this.park) bak(c); return D; }
}
// Vehicle tarifi: OTO ölçülerinden sürülebilir araç
const GUC = { kompakt: [62e3, 5200, 39], sedan: [105e3, 7600, 47], taksi: [95e3, 7200, 45], kamyonet: [115e3, 9400, 41], otobus: [190e3, 22000, 26] };
export function otoTarif(ad, o = OTO[ad]) { const [P, F, v] = GUC[ad] || ((k) => [105e3 * k ** .4, 7600 * k ** .55, 47 - 7 * Math.log2(Math.max(k, 1))])(o.kutle / 1400), a = o.en / 2, L = o.boy / 2, n = Math.max(3, Math.ceil(o.boy / a)), r = a * .98; return { mass: o.kutle, WB: (o.dingil[1] - o.dingil[0]) / 2, TR: o.iz / 2, R: o.r, rest: .26, cg: [.44 + (o.yuk > 2 ? .5 : 0), 0], cgLoad: [1, .3], power: P, force: [F, F * .62], vmax: v, reverse: [F * .6, 9], steer: [.62, .2, .07], drive: [.28, .22], brake: 9.4, atalet: [(o.boy ** 2 + o.yuk ** 2) / 13, (o.boy ** 2 + o.en ** 2) / 13, (o.en ** 2 + o.yuk ** 2) / 12], body: [-1, 1].flatMap((s) => [[s * a * .9, .2, -L], [s * a * .9, .25, L], [s * a * .75, o.yuk, 0], [s * a * .75, o.yuk, L * .4]]), circles: Array.from({ length: n }, (_, i) => -L + r + (2 * L - 2 * r) * i / (n - 1)), cr: r }; }
// Yayalar'ı iskeletli insanlara giydirir. En yakın `en` kişi çizilir; uzaktakiler seyrek güncellenir.
// kıyafet renkleri (doğrusal): aynı model kalabalıkta başka biri gibi görünür. Üç kişiden biri dokudaki rengiyle kalır
export const KUMAS = [[.62, .60, .55], [.045, .07, .16], [.36, .07, .06], [.10, .22, .13], [.52, .36, .10], [.12, .28, .42], [.42, .20, .24], [.05, .05, .055], [.55, .47, .34], [.20, .12, .28], [.62, .30, .16], [.24, .40, .38]];
export class Kalabalik {
  constructor(rd, yaya, { adlar, en = 36, gorus = 75, world } = {}) { if (!adlar?.length) throw new Error('Kalabalik: adlar gerekli, ör. ["sivil1", "sivil2"]'); Object.assign(this, { rd, yaya, adlar, en, gorus, world, no: 0 }); if (world) yaya.world = world; }
  kisi(k) { if (k.g) return k.g; const r = kar(k.tohum % 9973), g = new Kisi(this.rd, this.adlar[(k.tohum >>> 3) % this.adlar.length], { boy: .94 + r * .11, world: this.world, tint: this.rd.kisiler.meshes[this.adlar[(k.tohum >>> 3) % this.adlar.length]]?.foto ? Array(3).fill(.72 + .14 * r) : [0, 1, 2].map((i) => .86 + .2 * kar(k.tohum % 7919 + i)), kumas: k.tohum % 3 ? [...KUMAS[(k.tohum >>> 5) % KUMAS.length], .62 + .7 * kar(k.tohum % 6007)] : null, tohum: 1 + k.tohum % 4, dogal: { el: .5 + .3 * r, kol: .06 + .1 * kar(k.tohum % 3571), bas: .2 + .8 * kar(k.tohum % 4241) } }); g.i.ilerle(r * 3); g.bir = 0; return (k.g = g); }
  ciz(dt, eye, ileri = null) {
    this.no++; const L = []; for (const k of this.yaya.kisi) { const x = k.x - eye[0], z = k.z - eye[2], u = Math.hypot(x, z); if (u > this.gorus) continue; const arka = ileri && u > 9 && x * ileri[0] + z * ileri[2] < -2; if (!arka) L.push([u, k]); } L.sort((a, b) => a[0] - b[0]); const K = [];
    for (const [u, k] of L.slice(0, this.en)) { if (k.dogdu !== k.gd) { k.gd = k.dogdu; k.g = null; } const g = this.kisi(k); g.uz = u; if (k.duran !== g.dr) g.hal((g.dr = k.duran), k.tohum); if (k.dustu) { if (!g.oldu) g.ol(k.vurus || { v: [0, 0, 0], d: [0, 0, -1], guc: 1 }); g.guncelle(Math.min(dt, .05), {}); K.push(g.ciz({}, u).kisi); continue; } g.bir += dt; const sik = u < 16 ? 1 : u < 34 ? 2 : 3; if (this.no % sik === k.id % sik || !g.son || this.no - g.son > 3) { g.ayak = u < 9; g.guncelle(Math.min(g.bir, .1), { p: [k.x, k.y, k.z], yaw: k.yaw, v: [-Math.sin(k.yaw) * k.v, 0, -Math.cos(k.yaw) * k.v] }); g.bir = 0; g.son = this.no; } K.push(g.ciz({ p: [k.x, k.y, k.z], q: M.qyaw(k.yaw) }, u).kisi); }
    return K;
  }
}
