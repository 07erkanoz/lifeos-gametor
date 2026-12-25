// Demet aramasıyla oynayan oyuncu: aynı kuralları (MaceraSim) çalıştırır, hep ileri giden durumları tutar. Dönen: tuş dizisi
const LISTE = ['kutu', 'zip', 'oynar', 'curuk', 'fener', 'para', 'tohum', 'dusman', 'esya'], kop = (o) => { const c = { ...o }; for (const k in c) if (Array.isArray(c[k])) c[k] = [...c[k]]; return c; };
export function cek(s) { const d = { n: {}, l: {}, me: kop(s.me), dyn: [...s.w.dyn] }; for (const k in s) if (['number', 'boolean'].includes(typeof s[k])) d.n[k] = s[k]; for (const k of LISTE) d.l[k] = s[k].map((o) => [o, kop(o)]); d.h = s.me.s.h; d.lane = s.me.s.lane; return d; }
const ata = (o, c) => { for (const k in o) if (!(k in c)) delete o[k]; return Object.assign(o, kop(c)); };   // sonradan eklenen alan da geri alınır
export function koy(s, d) { for (const k of ['zipT', 'son_']) delete s[k]; Object.assign(s, d.n); for (const k of LISTE) s[k] = d.l[k].map(([o, c]) => ata(o, c)); ata(s.me, d.me); s.me.s.h = d.h; s.me.s.lane = d.lane; s.w.dyn = [...d.dyn]; }
const HAM = [{ x: 1 }, { x: 1, zipla: 1 }, { x: 0 }, { x: -1 }, { x: -1, zipla: 1 }, { x: 0, zipla: 1 }];
export function ara(s, { hedef = (s) => s.bitti, puan = (s) => s.me.p[0], demet = 48, adim = 16, enfazla = 500 } = {}) {
  let F = [{ d: cek(s), yol: [] }]; for (let t = 0; t < enfazla; t++) {
    const N = new Map(); for (const f of F) for (let h = 0; h < HAM.length; h++) { koy(s, f.d); for (let i = 0; i < adim; i++) s.adim(1 / 120, HAM[h]); if (s.olum) continue; const yol = { h, on: f.yol }; if (hedef(s)) { const Y = []; for (let q = yol; q.h !== undefined; q = q.on) Y.push(q.h); return Y.reverse().map((h) => HAM[h]); } const p = puan(s), a = [Math.round(s.me.p[0] * 2), Math.round(s.me.p[1] * 2), Math.sign(Math.round(s.me.v[1] / 5)), s.buyuk].join(); if (!N.has(a) || N.get(a).p < p) N.set(a, { d: cek(s), yol, p }); }
    F = [...N.values()].sort((a, b) => b.p - a.p).slice(0, demet); if (!F.length) return null; ara.en = Math.max(ara.en || -1e9, F[0].p);
  } return null;
}
