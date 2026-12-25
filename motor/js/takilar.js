// Takı: kişinin üstünde kendi fiziğiyle yaşayan her şey. Oyun yalnız listeyi verir; ışığı, salınmayı, gölgeyi motor yürütür.
//   const t = new Takilar(kisi, [
//     { tur: 'orgu', yer: [.085, .055, .135], parca: 'orgu', uc: 'kurdele' },                      // saç örgüsü, kuyruk, tespih: boğum boğum dizilen ip
//     { tur: 'serit', kemik: 'neck', don: 'spine_03', yer: [.03, 0, .08], boy: .6, en: .1, renk },    // atkı, flama, kuşak
//     { tur: 'fener', id: 'kavanoz', isik: { renk, guc: 4, r: 10 } },                                 // elde taşınan ışık; el meşgulken belde asılı durur
//     { tur: 'asa', id: 'asa', uc: [0, .825, -.27], asili: 'fener', isik: {...}, renkler: {...} } ]);  // elde değnek, ucunda sallanan (yöne bakan) fener
//   t.ciz(S, dt, { p, q, v, yon, ... }) kişiyi ve bütün takılarını sahneye ekler
import * as M from './math.js'; import { Serit } from './sahneciz.js'; const { clamp, lerp } = M, X = [1, 0, 0], ye = (dt, k) => 1 - Math.exp(-dt * k);
export class Takilar {
  constructor(kisi, liste = [], { siluet = 0, parla = 0 } = {}) { Object.assign(this, { kisi, siluet, parla, t: 0, w: 1, sal: 0, salV: 0, ov: 0, eg: 0 }); this.L = liste.map((o) => ({ ...o, s: o.tur === 'orgu' ? new Serit({ n: 6, boy: .3, en: .02, agir: 7, direnc: 3, ...o }) : o.tur === 'serit' ? new Serit(o) : null, renkS: o.isik && [...o.isik.renk] })); }
  bas() { for (const o of this.L) if (o.s) o.s.p = null; this.sal = this.salV = 0; }
  // durum: v hız, yon ±1, guc ışık çarpanı, renk ışığın o anki rengi, uzat fener öne uzatılmış (0/1), el: öteki elin yeri
  ciz(S, dt, { p, q, v = [0, 0, 0], yon = 1, guc = 1, renk, uzat = 0, egim = 0, bakis = 0, sol, mesgul, yol = 0, sahip, ruzgar = [0,0,0], ozel = {} } = {}) {
    const K = this.kisi; this.t += dt; const T = this.t, hz = Math.min(1, Math.abs(v[0]) / 5), serbest = !(mesgul ?? (K.tam || K.i.kat[1].length)), kokP = [p[0], p[1] - (K.cok || 0), p[2]], de = (k) => K.dunya(k, kokP, q); this.w = lerp(this.w, serbest ? 1 : 0, ye(dt, 9)); this.uz = lerp(this.uz || 0, uzat, ye(dt, 6));
    // Kavanozun salınımı adım sayacı sıfırlandığında sıçramasın.
    const klip = K.i.kat[0].at(-1);
    const faz = klip?.k?.kos ? klip.t / klip.k.sure * 2 * Math.PI : null;
    const salinim = faz === null ? [0, Math.sin(yol * 6) * .02, 0]
      : [0, -.019 * Math.cos(2 * faz - 1.4), -.042 * Math.cos(faz - .3)];
    // önce kollar
    const iv = v[0] - this.ov; this.ov = v[0]; const h = Math.min(dt, .03); this.salV += (-this.sal * 26 - this.salV * 2.2) * h - iv * yon * .35; this.sal = clamp(this.sal + this.salV * h, -.7, .7); let as, aq;
    for (const o of this.L) {
      if (o.tur === 'fener') K.uzan(o.el || 'r', M.lerp3(M.add(o.dur || [.14, .60, -.30], [0, Math.sin(T * 2.1) * .012, 0]), M.add(o.kos || [.17, .57, -.33], salinim), hz), { w: this.w, a: [-.25, -.15, -1], s: [-1, .1, 0] });
      if (o.tur === 'asa') { as = M.add(M.lerp3(o.dur || [.27, 1.03, -.36], o.ileri || [.27, 1.13, -.52], this.uz), [0, Math.sin(yol / .72 * Math.PI) * .02, 0]); aq = M.qmul(q, M.qmul(M.qaxis(X, lerp(-.06 - egim * .08, -.30, this.uz)), M.qaxis([0, 0, 1], -.04))); K.uzan('r', M.add(as, [-.05, -.03, .06]), { a: [.1, .25, -1], s: [-1, 0, 0] }); if (sol) K.uzan('l', sol, { a: [0, .2, -1], s: [1, 0, 0] }); } }
    const c = K.ciz({ p, q }, 6), k = c.kisi, ek = { dyn: [], seritler: [] }; k.tint = [1, 1, 1]; k.siluet = this.siluet; k.glow = this.parla; k.ek = ek; k.sahip = sahip ?? this; Object.assign(k, ozel); S.kisiler.push(k); S.dyn.push(...c.dyn);
    const govde = [[...de('spine_03'), .15], [...de('pelvis'), .15], [...M.add(de('neck'), [0, .02, 0]), .13]], esinti = [ruzgar[0]-v[0], Math.abs(v[0]-ruzgar[0])+ruzgar[1], ruzgar[2]-v[1]];
    for (const o of this.L) {
      if (o.s) { const kok = de(M.add(K.i.p(o.kemik || 'head'), M.qrot(K.i.d(o.don || o.kemik || 'head'), o.yer))), or = o.tur === 'orgu', w = o.savrul ?? 1; if (dt) o.s.adim(dt, kok, { yon: o.yonu || [0, 1, .4], ruzgar: or ? [esinti[0] * 2 - yon * 4.2 * w, esinti[1] * .25 + esinti[2] * .4, o.yer[0] > 0 ? .3 : -.3] : [esinti[0] * 3.6 * w - yon * 1.1, esinti[1] * .62 + esinti[2] * .5, .15], it: or ? govde : govde.slice(0, 2) }); if (!o.s.p) continue; if (!or) { S.seritler.push(o.s); ek.seritler.push(o.s); continue; }
        const P = o.s.p, n = P.length; for (let i = 0; i < n; i++) { const t = M.norm(M.sub(P[Math.min(n - 1, i + 1)], P[Math.max(0, i - 1)])), e = [-t[2], 0, t[0]], u = M.len(e), r = u > 1e-3 ? M.qaxis(M.mul(e, 1 / u), Math.acos(clamp(-t[1], -1, 1))) : [0, 0, 0, 1], son = i === n - 1 && o.uc, d = { id: son ? o.uc : o.parca, mat: M.trs(P[i], M.qmul(r, M.qyaw(Math.PI / 2 * (son ? .4 : 1))), son ? 1.05 : 1.15 - i * .09), tint: son ? [1, 1, 1, 0] : [...(o.renk || (this.siluet ? [.12, .1, .1] : [1, 1, 1])), 0] }; S.dyn.push(d); ek.dyn.push(d); } }
      if (o.tur === 'fener') { this.eg = lerp(this.eg, clamp(this.sal * .46 - v[0] * yon * .024 + v[1] * .012, -.52, .52), ye(dt, 6)); const r = M.qmul(q, M.qaxis(X, this.eg + Math.sin(T * 2.7) * .05)), bel = M.add(de('pelvis'), M.qrot(q, [.15, .06, .02])), y = M.lerp3(bel, M.add(de('hand_' + (o.el || 'r')), M.qrot(q, [-.035, -.045, -.05])), this.w); S.dyn.push({ id: o.id, mat: M.trs(y, r, .92), glow: (o.glow || 3.2) * Math.min(1, guc), noShadow: true }); S.isiklar.push({ boy: .05, titre: .1, hava: 1.5, golge: true, anahtar: o, oncelik: 6, ad: o.id, ...o.isik, p: M.add(y, M.qrot(r, [0, -.13, -.09])), renk: renk || o.isik.renk, guc: o.isik.guc * guc }); }
      if (o.tur === 'asa') { const yer = M.add(p, M.qrot(q, as)), m = { id: o.id, mat: M.trs(yer, aq) }; S.dyn.push(m); ek.dyn.push(m); if (!o.asili) continue; o.renkS = M.lerp3(o.renkS, renk || o.isik.renk, ye(dt, 6)); const uc = M.add(yer, M.qrot(aq, o.uc)), fq = M.qmul(q, M.qaxis(X, this.sal)), f = (this.fc = M.add(uc, M.qrot(fq, [0, -.22, 0]))); S.dyn.push({ id: o.asili, mat: M.trs(uc, fq), glow: 6, tint: [...M.lerp3([1, 1, 1], o.renkS, .55), 0], noShadow: true });
        S.isiklar.push({ boy: .05, koni: .4, golge: true, anahtar: o, oncelik: 4, ad: k.sahip.ev ?? o.asili, ...o.isik, p: M.add(f, [yon * .1, 0, .05]), renk: o.renkS, guc: o.isik.guc * guc, yon: [yon, -.13 - this.sal * .25 + bakis, -.03], ...sahip?.fener?.() }, { p: M.add(f, [0, 0, .16]), renk: o.renkS, guc: 2.2, r: 5, boy: .05, titre: .05, oncelik: 2 }); } }
    return k;
  }
}
