// Araç hasarı: çarpma noktasında kaporta içeri göçer, boya kazınır, cam çatlar, lamba söner. Modelde ek iş gerekmez.
//   const h = new AracHasari({ boy, en, yuk });  h.vur(arac, olay);   olay: YarisAraci'nın 'carp' olayı { p, n, guc }
//   ciz.parca(ben, dyn, { hasar: h, ... });      h.toplam 0..1 (duman, ses için);  h.onar() sıfırlar
// Göçükleri köşe gölgelendiricisi (asset.vert, HASAR) uygular; en çok AZAMI göçük, yakın vuruşlar birleşip derinleşir.
import * as M from './math.js'; const { clamp } = M; export const AZAMI = 10;
export class AracHasari {
  constructor({ boy = 4.4, en = 1.9, yuk = 1.2, derin = .34 } = {}) { Object.assign(this, { boy, en, yuk, derin }); this.yer = new Float32Array(AZAMI * 4); this.yon = new Float32Array(AZAMI * 4); this.onar(); }
  onar() { this.L = []; this.n = 0; this.toplam = 0; this.yer.fill(0); this.yon.fill(0); }
  vur(a, o, R = Math.random) {
    const g = o.guc; if (!(g > 1.2)) return; const c = [-a.q[0], -a.q[1], -a.q[2], a.q[3]], p = M.qrot(c, M.sub(o.p, a.p)), d = M.qrot(c, [o.n[0], 0, o.n[1]]);
    p[0] = clamp(p[0], -this.en / 2, this.en / 2); p[2] = clamp(p[2], -this.boy / 2, this.boy / 2); p[1] = this.yuk * (.38 + R() * .28); d[1] = -.18;
    const w = clamp((g - 2) / 24, 0, 1) ** .7, der = .015 + this.derin * w * (.8 + .4 * R()), r = .38 + .55 * w, y = this.L.find((e) => Math.hypot(e.p[0] - p[0], e.p[2] - p[2]) < Math.max(e.r, r) * .65);
    if (y) { y.der = Math.min(this.derin * 1.15, Math.max(y.der, der) + der * .25); y.r = Math.min(1.05, Math.max(y.r, r) + .03); y.d = M.norm(M.add(y.d, d)); }
    else { if (this.L.length >= AZAMI) this.L.splice(this.L.reduce((q, e, i, L) => (e.der < L[q].der ? i : q), 0), 1); this.L.push({ p, d: M.norm(d), r, der }); }
    this.toplam = Math.min(1, this.toplam + .012 + w * .22); this.n = this.L.length; this.L.forEach((e, i) => { this.yer.set([...e.p, e.r], i * 4); this.yon.set([...e.d, e.der], i * 4); });
  }
}
