// Bölüm: yazılı (ASCII) haritadan açılışta kurulan kapalı mekân. Pişirme yok: ağ, çarpışma ve ışığın gölge alanı milisaniyelerde çıkar.
//   const b = new Bolum(satirlar, { tema: 'sarnic', su: 4 }); Shell({ cizici: SahneCizici, map: b })
// Bir harf bir metredir. x sağa, y yukarı, z kameraya doğru; oyun z = 0 düzleminde geçer. Motorun bildiği harfler: # taş, = tahta (alttan geçilir), | zincir, I arkasına saklanılan sütun. Ötekiler oyunundur: b.bul('G') → [{x, y}]
import * as M from './math.js'; const { mulberry, clamp, lerp } = M;
// dokuların sırası, blender/maps.py AYAR['zeminler'] ile aynı olmalı
export const YUZEY = { tugla: 0, blok: 1, tas: 2, tahta: 3, demir: 4, doseme: 5, kirik: 6, yosun: 7 };
const KB = 28, Y = YUZEY;
// Parça parça ağ kurucu: köşe = konum, normal, doku yeri, (katman, örtülme, ton, ışıma)
export class Ag {
  constructor(boy = 16) { this.boy = boy; this.P = new Map(); this.kay = 0; }
  parca(x) { const k = Math.floor(x / this.boy); let t = this.P.get(k); if (!t) this.P.set(k, (t = { v: new ArrayBuffer(1 << 16), n: 0, ix: [], lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] })), (t.f = new Float32Array(t.v)), (t.b = new Uint8Array(t.v)); this.t = t; return t; }
  kose(p, n, u, v, g) { const t = this.t; if ((t.n + 1) * KB > t.v.byteLength) { const y = new ArrayBuffer(t.v.byteLength * 2); new Uint8Array(y).set(t.b); t.v = y; t.f = new Float32Array(y); t.b = new Uint8Array(y); } const i = t.n * 7, b = t.n * KB; t.f[i] = p[0]; t.f[i + 1] = p[1]; t.f[i + 2] = p[2]; for (let c = 0; c < 3; c++) { t.b[b + 12 + c] = Math.round(n[c] * 127) & 255; if (p[c] < t.lo[c]) t.lo[c] = p[c]; if (p[c] > t.hi[c]) t.hi[c] = p[c]; } t.f[i + 4] = u; t.f[i + 5] = v; t.b[b + 24] = g.k; t.b[b + 25] = clamp((g.ao ?? 1) * 255, 0, 255); t.b[b + 26] = clamp((g.ton ?? 1) * 128, 0, 255); t.b[b + 27] = clamp((g.isi ?? 0) * 255, 0, 255); return t.n++; }
  uc(a, b, c, pa, pb, pc, n) { const s = M.dot(M.cross(M.sub(pb, pa), M.sub(pc, pa)), n) < 0; this.t.ix.push(a, s ? c : b, s ? b : c); }
  dort(P, n, g, uv) { const o = P.map((p, i) => this.kose(p, n, ...(uv ? uv[i] : duz(p, n)), g)); this.uc(o[0], o[1], o[2], P[0], P[1], P[2], n); this.uc(o[0], o[2], o[3], P[0], P[2], P[3], n); }
  // kenarı pahlı kutu; atla: çizilmeyecek yüzler ('z-' gibi), oyna: köşe oynaması, f/fn: konum ve normal çevirisi
  kutu(lo, hi, g, { pah = .02, atla = '', oyna = 0, R = Math.random, f, fn, dik = false } = {}) {
    this.parca(f ? f(lo)[0] : (lo[0] + hi[0]) / 2); const e = [0, 1, 2].map((a) => Math.min(pah, (hi[a] - lo[a]) * .45)), V = [], PP = [], yok = (a, s) => atla.includes('xyz'[a] + (s ? '+' : '-')), kx = this.kay * .37 + lo[0] * 0, uv = (p, a) => { const q = a === 0 ? [p[2], p[1]] : a === 1 ? [p[0], p[2]] : [p[0], p[1]]; return dik ? [q[1] / 4 + kx, q[0] / 4] : [q[0] / 4 + kx, q[1] / 4]; };
    for (let c = 0; c < 8; c++) { const s = [c & 1, (c >> 1) & 1, c >> 2], o = [0, 0, 0].map(() => (oyna ? (R() - .5) * oyna : 0)); V[c] = []; PP[c] = []; for (let a = 0; a < 3; a++) { const p = [0, 1, 2].map((b) => (s[b] ? hi[b] - (b === a ? 0 : e[b]) : lo[b] + (b === a ? 0 : e[b])) + o[b]), n = [0, 0, 0]; n[a] = s[a] ? 1 : -1; const q = f ? f(p) : p, m = fn ? fn(n, p) : n; V[c][a] = this.kose(q, m, ...uv(p, a), g); PP[c][a] = [q, m]; } }
    const cz = (L) => { const n = M.norm(L.reduce((t, [c, a]) => M.add(t, PP[c][a][1]), [0, 0, 0])); for (let i = 1; i + 1 < L.length; i++) { const T = [L[0], L[i], L[i + 1]]; this.uc(...T.map(([c, a]) => V[c][a]), ...T.map(([c, a]) => PP[c][a][0]), n); } };
    for (let a = 0; a < 3; a++) { const b = (a + 1) % 3, d = (a + 2) % 3; for (const s of [0, 1]) { if (yok(a, s)) continue; const k = (i, j) => (s << a) | (i << b) | (j << d); cz([[k(0, 0), a], [k(1, 0), a], [k(1, 1), a], [k(0, 1), a]]); } for (const s of [0, 1]) for (const t of [0, 1]) { if (yok(a, s) || yok(b, t)) continue; const k = (j) => (s << a) | (t << b) | (j << d); cz([[k(0), a], [k(1), a], [k(1), b], [k(0), b]]); } }
    for (let c = 0; c < 8; c++) if (![0, 1, 2].some((a) => yok(a, (c >> a) & 1))) cz([[c, 0], [c, 1], [c, 2]]);
  }
  // döndürülmüş profil [[r, y]...]; kose4: kare kesit. Aynı noktayı iki kez vermek kenarı keskinleştirir
  torna(prof, x, z, seg, g, { yiv = 0, don = 0, y = 0 } = {}) {
    this.parca(x); const n = prof.length, N = prof.map((p, i) => { let a = prof[i - 1] || p, b = prof[i + 1] || p; if (a[0] === p[0] && a[1] === p[1]) a = p; if (b[0] === p[0] && b[1] === p[1]) b = p; const dr = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dr, dy) || 1; return [dy / l, -dr / l]; }), I = []; let ub = 0;
    for (let j = 0; j < n; j++) { if (j) ub += Math.hypot(prof[j][0] - prof[j - 1][0], prof[j][1] - prof[j - 1][1]); I[j] = []; for (let i = 0; i <= seg; i++) { const a = don + i / seg * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), r = prof[j][0] * (1 - (yiv && i % 2 ? yiv : 0)); I[j][i] = [this.kose([x + c * r, y + prof[j][1], z + s * r], [c * N[j][0], N[j][1], s * N[j][0]], i / seg * Math.max(.25, Math.round(prof[j][0] * 6.28 / 4 * 4) / 4), (y + prof[j][1]) / 4 + x * .13, g), [x + c * r, y + prof[j][1], z + s * r], [c * N[j][0], N[j][1], s * N[j][0]]]; } }
    for (let j = 0; j + 1 < n; j++) { if (prof[j][0] === prof[j + 1][0] && prof[j][1] === prof[j + 1][1]) continue; for (let i = 0; i < seg; i++) { const [a, pa, na] = I[j][i], [b, pb] = I[j][i + 1], [c, pc] = I[j + 1][i + 1], [d, pd, nd] = I[j + 1][i], m = M.norm(M.add(na, nd)); this.uc(a, b, c, pa, pb, pc, m); this.uc(a, c, d, pa, pc, pd, m); } }
  }
  ek = []; // ayrı kurulan parçalar (sallanan zincirler)
  bitir() { return [...this.P.values()].filter((t) => t.ix.length).map((t) => ({ v: new Uint8Array(t.v, 0, t.n * KB), ix: new Uint32Array(t.ix), lo: t.lo, hi: t.hi })).concat(this.ek); }
}
const duz = (p, n) => (Math.abs(n[1]) > .7 ? [p[0] / 4, p[2] / 4] : Math.abs(n[0]) > .7 ? [p[2] / 4, p[1] / 4] : [p[0] / 4, p[1] / 4]);
// taş örgü: ızgaradaki dolu hücrelerin ön yüzü sıra sıra yontulmuş taş olur, üstüne basılan kenara döşeme taşı konur
export function tasOrgu(A, b, R, { on = .85, arka = -2.4, k = Y.blok, sira = .5, en = [.62, 1.35], oyna = .022, girinti = .11, doseme = Y.doseme, dik = false } = {}) {
  const dolu = (c, r) => b.kaya(c, r), H = b.h, W = b.w;
  for (let s = 0; s < H / sira; s++) { const y0 = s * sira, r = H - 1 - Math.floor(y0 + .01); for (let c = 0; c < W; ) { if (!dolu(c, r)) { c++; continue; } let e = c; while (e < W && dolu(e, r)) e++; // içte kalan taş görünmez: yalnız yüzeye üç hücreden yakınsa örülür
        let x = c; const bas = R() * .5; while (x < e - .01) { let w = en[0] + R() * (en[1] - en[0]) + (x === c ? bas : 0); if (e - x - w < .45) w = e - x; const kn = R() * girinti - (R() < .06 ? .12 : 0), sol = x <= c + .01, sag = x + w >= e - .01, ust = b.kaya(Math.floor(x + w / 2), r - 1) || y0 + sira < H - r - .01; A.kay = (R() * 8) | 0; if (y0 + sira > b.su - .6 && b.yakin(x + w / 2, y0 + .25, 3)) A.kutu([x + .012, y0 + .010, on - .55], [x + w - .012, y0 + sira - (ust ? .010 : .15), on - .06 + kn], { k, ton: .78 + R() * .42, ao: 1 }, { pah: .035 + oyna * .4, atla: 'z-', oyna, R, dik }); x += w; void sol; void sag; } c = e; } }
  // çekirdek: ön taşların ardındaki dolgu ve yan yüzler
  for (let r = 0; r < H; r++) for (let c = 0; c < W; ) { if (!dolu(c, r)) { c++; continue; } let e = c; while (e < W && dolu(e, r)) e++; const y0 = H - r - 1, y1 = H - r, ust = !b.satirDolu(c, e, r - 1), alt = !b.satirDolu(c, e, r + 1); for (let q = c; q < e; q += 8) { const s = Math.min(e, q + 8); A.kay = 0; A.parca(q); const z0 = arka, z1 = on - .2, g = { k: Y.kirik, ton: .8 }, i = .05; if (q === c) A.dort([[c + i, y0, z0], [c + i, y0, z1], [c + i, y1, z1], [c + i, y1, z0]], [-1, 0, 0], g); if (s === e) A.dort([[e - i, y0, z0], [e - i, y0, z1], [e - i, y1, z1], [e - i, y1, z0]], [1, 0, 0], g); A.dort([[q, y0, z1], [s, y0, z1], [s, y1, z1], [q, y1, z1]], [0, 0, 1], { ...g, ao: .3 }); if (alt) A.dort([[q, y0, z0], [s, y0, z0], [s, y0, z1], [q, y0, z1]], [0, -1, 0], g); if (ust) A.dort([[q, y1 - .1, z0], [s, y1 - .1, z0], [s, y1 - .1, z1], [q, y1 - .1, z1]], [0, 1, 0], g); } c = e; }
  // döşeme: üstü açık kenarlar
  for (let r = 1; r < H; r++) for (let c = 0; c < W; ) { const acik = (q) => dolu(q, r) && !dolu(q, r - 1); if (!acik(c)) { c++; continue; } let e = c; while (e < W && acik(e)) e++; const y = H - r, so = dolu(c - 1, r - 1) || dolu(c - 1, r), sa = dolu(e, r - 1) || dolu(e, r); let x = c - (so ? 0 : .07); const son = e + (sa ? 0 : .07); while (x < son - .01) { let w = .8 + R() * .65; if (son - x - w < .5) w = son - x; for (const [z0, z1] of [[-.35 + R() * .1, on + .07], [arka, -.35]]) { A.kay = (R() * 8) | 0; A.kutu([x + .008, y - .17, z0 + .008], [x + w - .008, y - R() * .012, z1 + R() * .02], { k: doseme, ton: .85 + R() * .4, isi: z1 > 0 ? (b.o.karanlik ?? 0) * .8 : 0 }, { pah: .028, atla: 'y-', oyna: oyna * .45, R }); } x += w; } c = e; }
}
// tahta iskele: enine kalaslar, kirişler, suya inen direkler ve çaprazlar
export function iskele(A, b, R, { on = .8, arka = -1.25 } = {}) {
  for (let r = 0; r < b.h; r++) for (let c = 0; c < b.w; ) { if (b.al(c, r) !== '=') { c++; continue; } let e = c; while (e < b.w && b.al(e, r) === '=') e++; const y = b.h - r, g = (t) => ({ k: Y.tahta, ton: t }); for (let x = c; x < e - .01; ) { let w = .19 + R() * .10; if (e - x - w < .12) w = e - x; A.kay = (R() * 8) | 0; A.kutu([x + .007, y - .065 - R() * .01, arka + R() * .12], [x + w - .007, y - R() * .014, on + .02 + R() * .13], { ...g(.7 + R() * .6), isi: (b.o.karanlik ?? 0) * .55 }, { pah: .012, oyna: .012, R, dik: true }); x += w; }
    for (const z of [arka + .3, on - .22]) { for (let x = c; x < e; x += 4) { A.kay = (R() * 8) | 0; A.kutu([x - .05, y - .30, z - .08], [Math.min(e, x + 4) + .05, y - .07, z + .08], g(.75), { pah: .02, oyna: .01, R }); } }
    const m = Math.max(1, Math.round((e - c) / 3.4)); for (let i = 0; i <= m; i++) { const x = lerp(c + .25, e - .25, i / m); if (b.kaya(Math.floor(x), r + 1)) continue; let d = r + 1; while (d < b.h && !b.kaya(Math.floor(x), d)) d++; const alt = Math.max(b.h - d, b.su - 2); for (const z of [arka + .3, on - .22]) { A.torna([[.115, alt], [.105, b.su + .3], [.095, y - .3], [.095, y - .3], [0, y - .3]], x, z, 9, g(.6 + R() * .3), { don: R() * 6 }); A.torna([[.125, b.su + .45], [.13, b.su + .47], [.13, b.su + .55], [.125, b.su + .57]], x, z, 9, { k: Y.demir, ton: .8 }); } if (i < m) { const x2 = lerp(c + .25, e - .25, (i + 1) / m), y0 = b.su + .5, y1 = y - .42, z = on - .22, l = Math.hypot(x2 - x, y1 - y0), a = Math.atan2(y1 - y0, x2 - x), ters = i % 2; const ca = Math.cos(a), sa = Math.sin(a) * (ters ? -1 : 1), yb = ters ? y1 : y0; A.kutu([0, -.055, z - .16], [l, .055, z - .10], g(.62), { pah: .012, f: (p) => [x + p[0] * ca - p[1] * sa, yb + p[0] * sa + p[1] * ca, p[2]], fn: (n) => [n[0] * ca - n[1] * sa, n[0] * sa + n[1] * ca, n[2]] }); } } c = e; }
}
// mermer sütun: kaide, hafif şişkin gövde, oymalı başlık
export function sutun(A, x, z, y0, y1, r, { seg = 20, ton = 1, k = Y.tas, baslik = true, yiv = 0 } = {}) {
  const g = { k, ton }, h = y1 - y0, kb = r * 1.0, bh = baslik ? r * 2.1 : 0; A.kay = (x * 3) & 7;
  A.kutu([x - r * 1.55, y0, z - r * 1.55], [x + r * 1.55, y0 + kb * .5, z + r * 1.55], g, { pah: .03 }); A.torna([[r * 1.5, kb * .5], [r * 1.55, kb * .62], [r * 1.5, kb * .8], [r * 1.24, kb * .86], [r * 1.2, kb * .98], [r * 1.32, kb * 1.08], [r * 1.24, kb * 1.24], [r * 1.05, kb * 1.3], [r * 1.02, kb * 1.45], [r * 1.03, h * .35], [r * .98, h * .65], [r * .9, h - bh - .06], [r * .9, h - bh - .06], [r * 1.02, h - bh - .04], [r * 1.05, h - bh], [r * .95, h - bh + .05]], x, z, seg, g, { y: y0, yiv });
  if (!baslik) return; const n = 12; A.torna([[r * .95, h - bh + .04], [r * 1.0, h - bh * .72], [r * 1.22, h - bh * .55], [r * 1.12, h - bh * .52], [r * 1.2, h - bh * .36], [r * 1.62, h - bh * .2], [r * 1.5, h - bh * .16]], x, z, n * 2, g, { y: y0, yiv: .13 }); A.kutu([x - r * 1.7, y1 - bh * .17, z - r * 1.7], [x + r * 1.7, y1, z + r * 1.7], g, { pah: .035 });
}
// Dört eğrisel parça, iki silindirik tonozun kesişim çizgilerinde buluşur.
// Ön kemer açıklığı x boyunca, derinlik z boyunca ölçülür.
export function caprazTonoz(A, cx, y, r, on, arka, ton, ayrinti) {
  const cz = (on+arka)*.5, rz = (on-arka)*.5, n = ayrinti ? 8 : 5;
  A.parca(cx);
  for (const yan of [false,true]) for (const yon of [-1,1]) {
    const v = (i, ic) => {
      const a = i*Math.PI/(2*n), u = Math.sin(a), h = Math.cos(a), k = yon*(ic ? Math.abs(u) : 1);
      const p = [cx + r*(yan ? k : u), y + r*h, cz + rz*(yan ? u : k)];
      const normal = yan ? M.norm([0,-h,-u*r/rz]) : [-u,-h,0];
      const id = A.kose(p,normal,a*(yan ? rz : r)/3,k*(yan ? r : rz)/3,
        { k:Y.tugla, ton, ao: ic ? .74 : 1 });
      return {p,normal,id};
    };
    let a = v(-n,false), b = a;
    for (let i=1-n; i<=n; i++) {
      const c = v(i,false), d = i === n ? c : v(i,true);
      if (a !== b) A.uc(a.id,b.id,c.id,a.p,b.p,c.p,a.normal);
      if (c !== d) A.uc(b.id,c.id,d.id,b.p,c.p,d.p,c.normal);
      a = c; b = d;
    }
  }
  if (!ayrinti) return;
  // Köşegenlerde taş kaburgalar. Her taşın ekseni yay teğetini izler.
  for (const yon of [-1,1]) {
    const nokta = a => [cx+r*Math.sin(a),y+r*Math.cos(a),cz+yon*rz*Math.sin(a)];
    const en = M.norm([rz,0,-yon*r]);
    for (let i=-n; i<n; i++) {
      const p = nokta(i*Math.PI/(2*n)), q = nokta((i+1)*Math.PI/(2*n));
      const d = M.sub(q,p), t = M.norm(d), h = M.cross(t,en);
      const don = v => M.mad(M.mad(M.mul(t,v[0]), en,v[1]), h,v[2]);
      A.kutu([.006,-.093,-.082],[M.len(d)-.006,.093,.082],{k:Y.blok,ton:.86*ton},
        {pah:.014,f:v=>M.add(p,don(v)),fn:don});
    }
  }
}

function kemerSilmesi(A, x, y, r, z, ton) {
  const tas = {k:Y.blok, ton};
  for (let i=0; i<21; i++) {
    const a = Math.PI*(i+.5)/21, c = Math.cos(a), s = Math.sin(a);
    const don = p => [s*p[0]+c*p[1],-c*p[0]+s*p[1],p[2]];
    const w = Math.PI*(r+.42)/42;
    A.kutu([-w+.005,r+.36,-.08],[w-.005,r+.49,.115],tas,
      {pah:.014, f:p=>M.add([x,y,z],don(p)),fn:don});
  }
  for (const k of [-1,1]) {
    const u = x+k*r;
    A.kutu([u+(k<0?-.46:-.04),y-.04,z-.16],[u+(k<0?.04:.46),y+.115,z+.13],tas,{pah:.028});
  }
}

// kemer gözü: ön yüzde kemer taşları, üstünde duvar, arkaya doğru tonoz
export function kemer(A, x0, x1, ys, yt, z0, z1, R, { n = 13, t = .34, k = Y.tugla, tonoz = z0, capraz = false, silme = false, ayrinti = true, ton = 1 } = {}) {
  const cx = (x0 + x1) / 2, r = (x1 - x0) / 2, g = { k, ton }, nokta = (a, q, z) => [cx - Math.cos(a) * q, ys + Math.sin(a) * q, z]; A.kay = 0;
  if (ayrinti) for (let i = 0; i < n; i++) { const a0 = Math.PI * i / n, a1 = Math.PI * (i + 1) / n, am = (a0 + a1) / 2, tt = t * (i === n >> 1 ? 1.25 : 1), rm = r + tt / 2; A.kay = (R() * 8) | 0; const kx = Math.sin(am), ky = Math.cos(am); A.kutu([-(a1 - a0) * rm / 2 + .012, 0, z1 - .4], [(a1 - a0) * rm / 2 - .012, tt, z1 + .05 + R() * .03], { k: Y.blok, ton: ton * (.85 + R() * .35) }, { pah: .025, atla: 'z-', f: ([s, q, z]) => { const m = 1 - (1 - q / tt) * (tt / rm) * .5 + (q / tt) * (tt / rm) * .5; return [cx - Math.cos(am) * (r + q) + kx * s * m, ys + Math.sin(am) * (r + q) + ky * s * m, z]; }, fn: (e) => [e[0] * kx - e[1] * Math.cos(am), e[0] * ky + e[1] * Math.sin(am), e[2]] }); }
  A.kay = 0; const s = ayrinti ? 14 : 10; for (let i = 0; i < s; i++) { const a0 = Math.PI * i / s, a1 = Math.PI * (i + 1) / s, q = r + (ayrinti ? t * .5 : 0), p0 = nokta(a0, q, z1), p1 = nokta(a1, q, z1); A.parca(cx); A.dort([p0, p1, [p1[0], yt, z1], [p0[0], yt, z1]], [0, 0, 1], g); if (capraz) continue; const u0 = a0 * r / 4, u1 = a1 * r / 4, n0 = [Math.cos(a0), -Math.sin(a0), 0], n1 = [Math.cos(a1), -Math.sin(a1), 0], L = [[a0, z1, n0, u0], [a1, z1, n1, u1], [a1, tonoz, n1, u1], [a0, tonoz, n0, u0]].map(([a, z, nn, u]) => { const p = nokta(a, r, z); return [A.kose(p, nn, u, z / 4, g), p]; }), m = M.norm(M.add(n0, n1)); A.uc(L[0][0], L[1][0], L[2][0], L[0][1], L[1][1], L[2][1], m); A.uc(L[0][0], L[2][0], L[3][0], L[0][1], L[2][1], L[3][1], m); }
  if (capraz) caprazTonoz(A,cx,ys,r,z1,tonoz,ton,silme);
  if (silme) kemerSilmesi(A,cx,ys,r,z1,ton);

}
// zincirler: '|' dizisi tırmanılan zincir olur; halkalar bir düz bir yan dizilir
export function zincir(A, x, z, y0, y1, { r = .062, tel = .021, k = Y.demir, isi = 0 } = {}) { A.parca(x); A.kay = 0; const h = r * 2.5, n = Math.round((y1 - y0) / h), K = 10, S = 6; for (let i = 0; i < n; i++) { const yc = y1 - (i + .5) * h, yan = i % 2, I = []; for (let a = 0; a <= K; a++) { const t = a / K * Math.PI * 2, u = Math.cos(t) * r, w = Math.sin(t) * r * 1.0 + Math.sign(Math.sin(t)) * r * .55 * Math.min(1, Math.abs(Math.sin(t)) * 3), du = Math.cos(t), dw = Math.sin(t); I[a] = []; for (let s = 0; s < S; s++) { const f = s / S * Math.PI * 2, e = Math.cos(f), g = Math.sin(f), nu = du * e, nw = dw * e, uu = u + nu * tel, ww = w + nw * tel, d = g * tel, p = yan ? [x + d, yc + ww, z + uu] : [x + uu, yc + ww, z + d], m = yan ? [g, nw, nu] : [nu, nw, g]; I[a][s] = [A.kose(p, m, a / K, s / S * .1 + i * .13, { k, ton: .8, isi }), p, m]; } } for (let a = 0; a < K; a++) for (let s = 0; s < S; s++) { const q = [I[a][s], I[a + 1][s], I[a + 1][(s + 1) % S], I[a][(s + 1) % S]], m = M.norm(q.reduce((v, e) => M.add(v, e[2]), [0, 0, 0])); A.uc(q[0][0], q[1][0], q[2][0], q[0][1], q[1][1], q[2][1], m); A.uc(q[0][0], q[2][0], q[3][0], q[0][1], q[2][1], q[3][1], m); } } }
// Simülasyon, ağ oluşturulmadan önce de aynı zincirlere erişir.
// Ağ tekrar kurulduğunda salınımı ve karakterin tuttuğu nesneyi koru.
function zincirBul(b) {
  const sonuc = [];
  for (const { c, r, x } of b.bul('|')) {
    if (b.al(c, r - 1) === '|') continue;
    let dip = r, tavan = r;
    while (b.al(c, dip) === '|') dip++;
    while (tavan > 0 && !b.kaya(c, tavan - 1)) tavan--;
    const tepe = b.h - r;
    sonuc.push({ x, c, ust: Math.min(b.h - tavan, tepe + 8), alt: b.h - dip + .35,
      tepe, a: 0, w: 0, a2: 0, w2: 0, tut: null });
  }
  return sonuc;
}
export function zincirler(A, b) {
  for (const z of b.zincirler) {
    const Z = new Ag();
    const tur = typeof b.o.tirman === 'function' ? b.o.tirman(z) : b.o.tirman; // 'zincir' | 'halat' | 'sarmasik' ya da işlev({ x, c })
    if (tur === 'halat') halat(Z, b, z.x, 0, z.alt, z.ust, b.o.halat); else if (tur === 'sarmasik') sarmasik(Z, b, z.x, 0, z.alt, z.ust); else zincir(Z, z.x, 0, z.alt, z.ust, b.o.zincir);
    for (const p of Z.bitir()) {
      p.lo[0] -= 4;
      p.hi[0] += 4;
      A.ek.push({ ...p, zincir: z });
    }
  }
}
// noktalar boyunca yuvarlak kesit (halat, sarmaşık sapı); r sayı ya da işlev(i)
export function tup(A, P, r, g, { S = 7, tur = .375 } = {}) {
  const I = []; let v = 0, z = null; const R0 = typeof r === 'function' ? r : () => r;
  P.forEach((p, i) => {
    const d = M.norm(M.sub(P[Math.min(i + 1, P.length - 1)], P[Math.max(i - 1, 0)])), a = M.norm(M.cross(d, z || (Math.abs(d[2]) > .9 ? [1, 0, 0] : [0, 0, 1]))), b = M.cross(a, d), q = R0(i); z = b;
    if (i) v += M.len(M.sub(p, P[i - 1])) / (6.28 * R0(0)) * tur; I[i] = [];
    for (let s = 0; s <= S; s++) { const t = s / S * Math.PI * 2, n = M.add(M.mul(a, Math.cos(t)), M.mul(b, Math.sin(t))), k = M.mad(p, n, q); I[i][s] = [A.kose(k, n, s / S * tur, v, g), k, n]; }
  });
  for (let i = 0; i + 1 < P.length; i++) for (let s = 0; s < S; s++) { const [a, b, c, d] = [I[i][s], I[i][s + 1], I[i + 1][s + 1], I[i + 1][s]], n = M.norm(M.add(a[2], c[2])); A.uc(a[0], b[0], c[0], a[1], b[1], c[1], n); A.uc(a[0], c[0], d[0], a[1], c[1], d[1], n); }
}
// tırmanılan halat: bükümlü gövde, metre başına bir boğum, püsküllü uç
export function halat(A, b, x, z, y0, y1, { r = .055, isi = b.o.zincir?.isi ?? .45 } = {}) {
  A.parca(x); const n = Math.ceil((y1 - y0) * 8), g = { k: b.yuzey('ip', Y.tahta), ton: .9, isi }, dugum = (i) => (i % 8 === 4 ? 1.75 : i % 8 === 3 || i % 8 === 5 ? 1.35 : 1);
  tup(A, Array.from({ length: n + 1 }, (_, i) => [x, y1 - (y1 - y0) * i / n, z]), (i) => (i === n ? r * 1.9 : r * dugum(i)), g);
}
// beş uçlu sarmaşık yaprağı: iki yüzü de görünür, sapından hafifçe kıvrık
const YAPRAK = [[0, 0], [-.42, .06], [-.62, .42], [-.27, .46], [0, 1], [.27, .46], [.62, .42], [.42, .06]];
function yaprak(A, p, s, d, n, boy, g) {
  for (const f of [1, -1]) { const m = M.mul(n, f), I = YAPRAK.map(([u, v]) => { const q = M.mad(M.mad(M.mad(p, s, u * boy), d, v * boy), n, (.10 - u * u * .5 - v * v * .16) * boy); return [A.kose(q, m, q[0] / 2, q[1] / 2, f > 0 ? g : { ...g, ton: g.ton * .6 }), q]; });
    for (let i = 1; i + 1 < I.length; i++) A.uc(I[0][0], I[i][0], I[i + 1][0], I[0][1], I[i][1], I[i + 1][1], m); }
}
// sarmaşık dalı: P noktaları boyunca kıvrılan sap ve iki yana dizilmiş yapraklar. on: yaprakların baktığı yön
export function sarmasikDal(A, b, R, P, { boy = .17, sik = 9, sap = .016, isi = 0, on = [0, 0, 1] } = {}) {
  tup(A, P, (i) => sap * (1.25 - .8 * i / P.length), { k: Y.tahta, ton: .45 }, { S: 5 }); const k = b.yuzey('yaprak', Y.yosun); let kalan = 0, yan = 1;
  for (let i = 0; i + 1 < P.length; i++) { const d = M.sub(P[i + 1], P[i]), l = M.len(d), yn = M.norm(d); for (kalan += l * sik; kalan > 1; kalan--) {
    const p = M.mad(P[i], d, R()), o = typeof on === 'function' ? on(p) : on, e = M.norm(M.cross(yn, o)), a = (yan = -yan) * (.5 + R() * .7), s0 = M.norm(M.add(M.mul(yn, Math.cos(a)), M.mul(e, Math.sin(a)))), n = M.norm(M.add(o, [(R() - .5) * .9, .25 + R() * .5, (R() - .5) * .5])), t = M.norm(M.cross(s0, n)), q = M.cross(n, t);
    yaprak(A, M.mad(p, o, .02 + R() * .05), t, q, n, boy * (.55 + R() * .75) * (1.1 - .45 * i / P.length), { k, ton: .35 + R() * .75, isi }); } }
}
// tırmanılan sarmaşık: birbirine dolanan üç dal
export function sarmasik(A, b, x, z, y0, y1) {
  A.parca(x); const R = mulberry(Math.round(x * 31 + y1)); for (let j = 0; j < 3; j++) { const f = j * 2.1, n = Math.ceil((y1 - y0) * 5), c = (t) => [Math.cos(f + t * 2.6), Math.sin(f + t * 2.6)]; sarmasikDal(A, b, R, Array.from({ length: n + 1 }, (_, i) => { const y = y1 - (y1 - y0) * i / n, [u, v] = c(y); return [x + u * .07, y, z + v * .07]; }), { sik: 6, sap: .024, isi: b.o.zincir?.isi ?? .45, on: (p) => { const [u, v] = c(p[1]); return M.norm([u, .1, v + .5]); } }); }
}
// Bolum({ sarmasik: 0-1 }): taş kenarlarından sarkan, saklanma sütunlarına dolanan sarmaşık
export function sarmasikKur(A, b, R, yogun) {
  const on = .93;
  for (let r = 1; r < b.h; r++) for (let c = 1; c < b.w - 1; c++) { if (!b.kaya(c, r) || b.kaya(c, r - 1) || R() > yogun * .75) continue;
    for (let j = 1 + (R() * 2.5 | 0); j--; ) { const x0 = c + R(), y0 = b.h - r, L = .7 + R() * R() * 3.4, n = Math.ceil(L * 6), w = R() * 6; if (y0 < b.su) continue; A.parca(x0); const P = [[x0, y0 + .02, on - .30], [x0 + .02, y0 + .05, on - .08]]; for (let i = 0; i <= n; i++) P.push([x0 + Math.sin(w + i * .45) * .10 + Math.sin(w * 2 + i * .16) * .16, Math.max(b.su + .05, y0 - .06 - L * i / n), on + Math.sin(i * .8 + w) * .025]); sarmasikDal(A, b, R, P); } }
  for (const { x, taban, r } of b.siperler) { if (R() > .35 + yogun) continue; const h = 2 + R() * 4 * yogun, q = r * 1.12, f = R() * 6, n = Math.ceil(h * 7); A.parca(x); sarmasikDal(A, b, R, Array.from({ length: n + 1 }, (_, i) => { const a = f + i * .26; return [x + Math.cos(a) * q, taban + .9 + h * i / n, 1.18 + Math.sin(a) * q]; }), { on: (p) => M.norm([p[0] - x, .1, p[2] - 1.18]) }); }
}
// iki nokta arasında sarkan zincir ya da halat: k tane kısa parça
export function sarkik(A, a, b, sark = .8, { r = .035, n = 14, k = Y.demir, ton = .7 } = {}) { const N = (t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t) - Math.sin(t * Math.PI) * sark, lerp(a[2], b[2], t)]; for (let i = 0; i < n; i++) { const p = N(i / n), q = N((i + 1) / n), d = M.sub(q, p), l = M.len(d), x = M.norm(d), z = M.norm(M.cross(x, [0, 1, 0])), y = M.cross(z, x), D = (v) => M.mad(M.mad(M.mul(x, v[0]), y, v[1]), z, v[2]), g = i % 2 ? r : r * .7; A.kutu([0, -g, -r], [l + r, g, r], { k, ton }, { pah: r * .5, f: (v) => M.add(p, D(v)), fn: D }); } }
// korkuluklu taş geçit: ayaklar suda, uçlarından biri basamakla suya iner
export function galeri(A, b, R, x0, x1, y, z, { en = 1.7, ayak = 2.8, dip = b.su - .8, merdiven = 0 } = {}) {
  const on = z + en / 2, ar = z - en / 2, T = { k: Y.blok, ton: .85 }; for (let x = x0; x < x1 - .1; x += 1.4) A.kutu([x, y - .34, ar], [Math.min(x1, x + 1.4) - .02, y, on], { k: Y.doseme, ton: .8 + R() * .3 }, { pah: .03 }); A.kutu([x0, y - .62, on - .32], [x1, y - .34, on - .08], T, { pah: .04 });
  for (let x = x0 + .3; x <= x1; x += ayak) { sutun(A, x, z + .2, dip, y - .55, .20, { seg: 9, ton: .85 }); A.kutu([x - .15, y, on - .32], [x + .15, y + 1.12, on - .04], T, { pah: .03 }); } A.kutu([x0, y + .92, on - .28], [x1, y + 1.04, on - .08], T, { pah: .03 });
  for (let x = x0 + .7; x < x1 - .2; x += .42) if (R() > .10) A.torna([[.07, 0], [.075, .06], [.04, .14], [.085, .34], [.08, .46], [.035, .72], [.065, .84], [.065, .93]], x, on - .18, 7, T, { y });
  if (merdiven) { const m = Math.ceil((y - b.su) / .3) + 2, bx = merdiven > 0 ? x1 : x0; for (let i = 0; i < m; i++) { const a = bx + merdiven * i * .42, t = y - (i + 1) * .3; A.kutu([Math.min(a, a + merdiven * .46), t - .4, ar + .1], [Math.max(a, a + merdiven * .46), t, on - .05], T, { pah: .03 }); } }
}
// taban kotuna asılı ışık koyar: duvarda ya da sütunda
const kandilKoy = (b, x, y, z, o = {}) => { b.susler.push({ id: b.o.kandil || 'mesale', mat: M.trs([x, y, z], b.o.kandil === 'kristal' ? M.qyaw(x * 7) : [0, 1, 0, 0], o.s || 1), glow: 7, titre: 1, noShadow: true }); b.isiklar.push({ p: [x, y + .22, z + .42], renk: b.o.isikRenk || ISIK, guc: 6.2, r: 11, boy: .12, titre: .22, hava: .5, golge: true, ...o }); };
const ISIK = [1, .47, .13];
// zemini olan boş yerlere eşya serper: oyunun harflerinden uzak durur
export function serp(b, R, L, { ara = 15, z = -.8 } = {}) { if (!L?.length) return; const uzak = (x, y) => { for (const k in b.yer) if (k !== 'I' && k !== ' ' && b.yer[k].some((q) => Math.abs(q.x - x) < 1.6 && Math.abs(q.y - y) < 2)) return false; return true; }; for (let x = 6 + R() * 6; x < b.w - 6; x += ara * (.6 + R() * .8)) for (let r = 2; r < b.h; r++) { const c = Math.floor(x); if (b.kaya(c, r) && !b.kaya(c, r - 1) && !b.kaya(c - 1, r - 1) && !b.kaya(c + 1, r - 1) && b.kaya(c - 1, r) && b.kaya(c + 1, r) || b.al(c, r) === '=' && b.al(c + 1, r) === '=' && b.al(c - 1, r) === '=') { const y = b.h - r; if (!uzak(x, y)) break; const n = 1 + (R() * 2.4 | 0); for (let i = 0; i < n; i++) b.susler.push({ id: L[(R() * L.length) | 0], mat: M.trs([x + i * .85 - .4 + R() * .2, y, z - R() * .25], M.qyaw(R() * 6), .9 + R() * .2) }); break; } } }
// kuyu ağzından inen gün ışığı: karanlık bölümde birkaç ince eğik huzme, aydınlıkta tek geniş koni
export const kuyuIsik = (b, R, renk) => { renk = b.o.gunRenk || renk; const kr = b.o.karanlik ?? 0; for (const x of b.kuyular) { if (kr < .4) { b.isiklar.push({ p: [x, b.h + 5, -.7], yon: [(R() - .5) * .10, -1, 0], koni: .17, renk, guc: 20, r: b.h + 6, boy: .5, oncelik: .5 }); continue; } for (let i = 0; i < 3; i++) { const e = .30 + i * .055 + R() * .03; b.isiklar.push({ p: [x - .9 + i * .75 - e * 6, b.h + 5, -.9 - i * .5], yon: [e, -1, 0], koni: .038 + R() * .03, renk, guc: [13, 20, 9][i], r: b.h + 7, boy: .3, oncelik: .5 }); } } };
export const tavan = (A, b, k = Y.blok) => { const K = [-60, ...b.kuyular.flatMap((x) => [x - 1, x + 1]), b.w + 60]; for (let i = 0; i < K.length; i += 2) for (let x = K[i]; x < K[i + 1]; x += 12) A.kutu([x, b.h - .02, -2.4], [Math.min(K[i + 1], x + 12), b.h + 9, .8], { k: Y.kirik, ton: .3 }, { pah: .02 }); for (const x of b.kuyular) A.kutu([x - 1.1, b.h - 2, -2.5], [x + 1.1, b.h + 9, -2.3], { k, ton: .6 }, { pah: .02 }); };
// Mevcut duvara oturan kör kemerler. Oynanış katılarına ve temanın rastgele dizisine dokunmaz.
function kemerliCephe(A, b, { x0, x1, alt, ust, z = 1.08, goz = 3, kandiller = [], izgara = [] }) {
  if (!(x1 > x0 && ust > alt && Number.isInteger(goz) && goz > 0))
    throw new RangeError('Kemerli cephe ölçüleri geçersiz');
  const R = mulberry(b.tohum + Math.round(x0 * 113));
  const en = (x1 - x0) / goz, r = Math.min(.22, en * .055);
  const bas = ust - en * .5 - .42;
  if (bas - alt < 4 * r) throw new RangeError('Kemerli cephe yüksekliği yetersiz');
  // Ön örgü, derindeki dolgunun gölge ızgarası içinde kalmasını önler.
  A.kutu([x0 - r, alt, z - .32], [x1 + r, ust - .2, z + .015],
    { k: Y.tugla, ton: .63 }, { pah: .01 });
  for (let i = 0; i <= goz; i++) {
    const x = x0 + i * en;
    sutun(A, x, z + .22, alt, bas, r, { seg: 14, yiv: .035, ton: 1.1 });
    A.kutu([x - r * 1.38, bas, z], [x + r * 1.38, ust - .54, z + .36],
      { k: Y.tugla, ton: .88 }, { pah: .015 });
    if (i < goz) {
      kemer(A, x + r * 1.38, x + en - r * 1.38, bas, ust - .24, z, z + .36, R,
        { n: 15, t: r * 1.3, ton: .88 });
      A.kutu([x, ust - .38, z], [x + en - .01, ust - .18, z + .49], { k: Y.tas }, { pah: .036 });
      A.kutu([x, ust - .53, z], [x + en - .01, ust - .38, z + .41], { k: Y.blok }, { pah: .022 });
    }
    if (i < goz && izgara.includes(i)) {
      const cx = x + en / 2, yaricap = Math.min(en * .20, (bas - alt) * .23);
      const y = alt + yaricap * 1.55;
      // Su girişinin karanlık içi ve kemer eğrisine kadar uzanan demirler.
      const karanlik = { k: Y.kirik, ton: 0, ao: 0 };
      A.kutu([cx - yaricap, alt, z + .03], [cx + yaricap, y, z + .07], karanlik, { pah: 0 });
      A.parca(cx);
      const merkez = [cx, y, z + .07], normal = [0, 0, 1];
      const tepe = A.kose(merkez, normal, 0, 0, karanlik);
      let onceki, oncekiId;
      for (let j = 0; j <= 14; j++) {
        const aci = j * Math.PI / 14;
        const p = [cx + yaricap * Math.cos(aci), y + yaricap * Math.sin(aci), z + .07];
        const id = A.kose(p, normal, p[0] - cx, p[1] - y, karanlik);
        if (j) A.uc(tepe, oncekiId, id, merkez, onceki, p, normal);
        onceki = p;
        oncekiId = id;
      }
      kemer(A, cx - yaricap, cx + yaricap, y, y + yaricap + .21, z + .025, z + .18, R,
        { n: 11, t: .16, ton: .6 });
      for (let j = -4; j <= 4; j++) {
        const dx = j * yaricap / 5;
        A.kutu([cx + dx - .026, alt, z + .08], [cx + dx + .026, y + Math.sqrt(yaricap ** 2 - dx ** 2), z + .14],
          { k: Y.demir }, { pah: .012 });
      }
      for (const x of [cx - yaricap - .08, cx + yaricap + .08])
        A.kutu([x - .09, alt, z], [x + .09, y, z + .22], { k: Y.blok });
      A.kutu([cx - yaricap, y - .12, z + .14], [cx + yaricap, y - .04, z + .18], { k: Y.demir });
    }
    if (kandiller.includes(i)) {
      const y = bas - .62;
      A.kutu([x - .105, y - .12, z + .32], [x + .105, y, z + .76], { k: Y.demir });
      kandilKoy(b, x, y, z + .64, { s: .8, guc: 2.1, r: 4.6, hava: .18, golge: false, oncelik: 1.9 });
    }
  }
}

// temaların kendi havası; oyun Bolum({ sis, ortam, isikRenk, gunRenk (yukarıdan inen huzme), suRenk, suIsi, tirman, sarmasik, kandil }) ile değiştirebilir
export const TEMA_HAVA = { sarnic: { kuyu: 27, kandil: 'mesale' }, magara: { kuyu: 34, kandil: 'kristal', isikRenk: [.16, .72, 1], sis: { alt: [.018, .085, .105], ust: [.012, .018, .045] }, ortam: { ust: [.006, .010, .018], arka: [.018, .070, .088] } } };
// temalar: haritayı mekâna çevirir. Yeni tema: TEMA.ad = (A, b, R) => { ... }
export const TEMA = {
  // Yerebatan: tuğla tonozlu su sarnıcı, arkaya sıra sıra mermer sütun
  sarnic(A, b, R) {
    tasOrgu(A, b, R); iskele(A, b, R); const kr = b.o.karanlik ?? 0, adim = b.o.aralik ?? 4.8, ys = b.o.kemer ?? 11.4;
    for (const { x, taban, r } of b.siperler) { const y=taban+.5; sutun(A, x, 1.18, taban, ys + 1.4, r, { ton: .9, seg: 22, k: R() < .4 ? Y.yosun : Y.tas }); A.kutu([x - .75, y - 1.6, .72], [x + .75, y - .5, 1.72], { k: Y.blok, ton: .8 }, { pah: .05 }); if (b.su < y - 1.6) A.kutu([x - .55, b.su - 1, .85], [x + .55, y - 1.6, 1.6], { k: Y.kirik, ton: .7 }, { pah: .05 }); }
    const sira = [-4.6, -9.6, -15.4, -22.4, -31]; sira.forEach((z, j) => { const pay = 16 + j * 9, r = .46 + j * .02, arka = sira[j + 1] ?? z - 8; for (let i = Math.floor(-pay / adim); i * adim < b.w + pay; i++) { const x = i * adim + (R() - .5) * .035; sutun(A, x, z, b.su - .8, ys, r, { seg: j < 2 ? 18 : 10, ton: .8 + R() * .4, k: R() < .25 ? Y.yosun : Y.tas, yiv: j < 3 && R() < .3 ? .06 : 0 }); if (j < 4) { A.kay = 0; A.kutu([x - r * 1.22, ys, z - .5], [x + r * 1.22, 18.5, z + .5], { k: Y.tugla, ton: .9 }, { pah: .02, atla: 'z-y-y+' }); } if (j < 4) kemer(A, x + r * 1.2, x + adim - r * 1.2, ys, 18.5, z - .5, z + .5, R, { tonoz: arka + .5, capraz: j < 2, silme: j === 0, ayrinti: j < 3, ton: .9 + R() * .2 }); } });
    // Kemer dizisinin üstündeki duvarı bağlayan kademeli taş silme.
    for (let i=-3; i*adim<b.w+16; i++) {
      const x=i*adim, y=ys+adim*.5+.18;
      for (const [h,d] of [[0,.12],[.16,.21]]) {
        A.kutu([x,y+h,-4.32],[x+adim-.015,y+h+.15,-4.10+d],{k:Y.tas,ton:.85},{pah:.025});
      }
    }
    zincirler(A, b, R); const taban = (x) => { for (let r = 2; r < b.h; r++) if (b.kaya(Math.floor(x), r) || b.al(Math.floor(x), r) === '=') return b.h - r; return b.su; }, n0 = Math.ceil(2 / adim), n1 = Math.floor((b.w - 2) / adim);
    // yakın sütunlarda kandiller (yandıkları yer aynı zamanda ışık), derinde seyrek ve sönük olanlar
    for (let i = n0, k = 0; i <= n1; i += (k++ % 2 ? 2 : 3) + Math.round(kr * 3)) { const x = i * adim, y = b.kaya(Math.floor(x), b.h - 1 - Math.floor(b.su + 4)) ? null : Math.min(taban(x), ys - 4) + 2.6 + R() * .5; if (y) kandilKoy(b, x, y, -4.10, { guc: 6.2 * (1 - kr * .45), r: 11 - kr * 3 }); } for (let i = -2; i * adim < b.w + 12; i++) { if (R() < kr * .8) continue; const j = 1 + ((i * 7 + 21) % 3); kandilKoy(b, i * adim, b.su + 3.4 + R() * 3, sira[j] + .52 + j * .02, { guc: (8 + j * 5) * (1 - kr * .6), r: 10, boy: .2, titre: .12, oncelik: .35, golge: false }); }
    // ikinci sıranın önünde korkuluklu geçitler, sütunlar arasında sarkan zincirler
    for (let i = -1; i * adim < b.w + 6; ) { const u = 2 + ((R() * 3) | 0), y = b.su + 4.6 + ((R() * 2) | 0) * 1.7; galeri(A, b, R, i * adim + .3, (i + u) * adim - .3, y, -7.2, { merdiven: R() < .55 ? (R() < .5 ? 1 : -1) : 0 }); i += u + 1 + ((R() * 2) | 0); }
    for (let i = -1; i * adim < b.w + 6; i++) { if (R() < .55) sarkik(A, [i * adim, ys - .3 - R(), -4.1], [(i + 1) * adim, ys - .3 - R(), -4.1], .7 + R() * 1.6); if (R() < .5) { const x = (i + .3 + R() * .4) * adim, y = ys - 1 - R() * 3; sarkik(A, [x, ys + 4, -8.4], [x + .01, y, -8.4], 0, { r: .03, n: 20 }); if (R() < .6 * (1 - kr)) kandilKoy(b, x, y - .3, -8.4, { guc: 5, r: 7, oncelik: .3, golge: false }); } }
    // en öndeki karanlık ayaklar: kamera kayarken derinlik verir
    const onde = b.o.onde ?? 0; if (onde) for (let i = 3; i * adim < b.w; i += 8 + ((R() * 4) | 0)) { const x = (i + .5) * adim, ust = R() < .5; if (ust) sutun(A, x, onde, b.su - 5, 26, .46, { seg: 14, ton: .7 }); else { A.torna([[.7, -5], [.66, b.su + .4], [.7, b.su + 1.1 + R()], [.3, b.su + 1.5 + R()], [0, b.su + 1.3]], x, onde, 12, { k: Y.kirik, ton: .7 }); } sarkik(A, [x + (ust ? .3 : 2), 24, onde - .3], [x + 3 + R() * 2, 24, onde - .3], 9 + R() * 2.5, { r: .05, n: 40 }); }
    // tepedeki kuyu ağızlarından inen ışık
    kuyuIsik(b, R, [1, .56, .28]); serp(b, R, b.o.esya);
    // tavanın üstü: kuyu ağızları dışında kapkara taş
    tavan(A, b);
    // arka duvar ve üst karanlık
    A.kay = 0; for (let x = -60; x < b.w + 60; x += 12) { A.parca(x); A.dort([[x, b.su - 1, -38], [x + 12, b.su - 1, -38], [x + 12, 19, -38], [x, 19, -38]], [0, 0, 1], { k: Y.tugla }); }
  },
  // mağara: kaya kütleleri, sarkıt ve dikitler, derinde ışıyan kristaller, turkuaz pus
  magara(A, b, R) {
    tasOrgu(A, b, R, { k: Y.kirik, sira: .8, en: [.8, 2.1], oyna: .16, girinti: .30, doseme: Y.yosun }); iskele(A, b, R); zincirler(A, b, R); const ys = b.o.kemer ?? b.h - 5, dip = Math.max(b.su, 0) - 1.2;
    const kaya = (x, z, y0, y1, r, k = Y.kirik) => { const n = 9, P = []; for (let i = 0; i <= n; i++) { const t = i / n, bel = .42 + .9 * Math.abs(t - .52) ** 1.5 * 2.2; P.push([r * bel * (.82 + R() * .36), y0 + (y1 - y0) * t]); } A.torna(P, x, z, 9, { k, ton: .7 + R() * .4 }, { don: R() * 6 }); }, sark = (x, z, y, h, r) => A.torna([[r * 1.5, y + .3], [r, y - h * .12], [r * .55, y - h * .45], [r * .26, y - h * .8], [0, y - h]], x, z, 8, { k: Y.kirik, ton: .7 + R() * .3 }, { don: R() * 6 }), dik = (x, z, y, h, r) => A.torna([[r * 1.5, y - .2], [r, y + h * .12], [r * .5, y + h * .5], [r * .24, y + h * .85], [0, y + h]], x, z, 8, { k: R() < .5 ? Y.yosun : Y.kirik, ton: .7 + R() * .3 }, { don: R() * 6 });
    for (const { x, taban, r } of b.siperler) kaya(x, 1.18, Math.min(taban - .1, b.su + 1) - 2, b.h - 1, r, Y.yosun);
    const sira = [-5, -10, -16.5, -25]; sira.forEach((z, j) => { const pay = 14 + j * 9; for (let x = -pay; x < b.w + pay; x += 5.5 + R() * 7 + j) { const q = R(); if (q < .45) kaya(x, z - R() * 2, dip, b.h + 1, 1 + R() * .9 + j * .35); else { dik(x, z - R() * 2, dip, 3 + R() * (4 + j * 1.5), .7 + R() * .7 + j * .2); sark(x + R() * 2, z - R() * 2, b.h - .5, 3 + R() * 6, .6 + R() * .6); }
        if (R() < .75) { const h = 2.6 + R() * 5, kx = x + 2; A.torna([[.95, -.2], [.8, h * .2], [.5, h * .6], [.34, h * .93], [0, h]], kx, z + .4, 8, { k: Y.kirik, ton: .8 }, { y: dip, don: R() * 6 }); kandilKoy(b, kx, dip + h - .12, z + .4, { guc: 7 + j * 5, r: 10 + j * 2, boy: .25, titre: .04, oncelik: j ? .45 : 1, golge: j === 0, hava: .4, s: 1.2 + j * .5 }); } }
      for (let x = -pay; x < b.w + pay; x += 3) { A.kay = (R() * 8) | 0; const h = 1.5 + R() * 3 - j * .2; A.kutu([x - .3, ys + 3 - h * .5, z - 2.4], [x + 3.3, b.h + 4, z + .6], { k: Y.kirik, ton: .6 + R() * .3 }, { pah: .35, oyna: .7, R, atla: 'z-y+' }); } });
    // tavandaki kayalardan sarkıtlar; zeminde küçük dikitler
    for (let r = 1; r < b.h; r++) for (let c = 1; c < b.w - 1; c++) { if (b.kaya(c, r - 1) && b.al(c, r) === '.' && b.al(c, r + 1) === '.' && b.al(c, r + 2) === '.' && R() < .5) sark(c + R(), -.6 - R() * 1.2, b.h - r + .05, .6 + R() * 1.7, .16 + R() * .18); if (b.kaya(c, r) && b.al(c, r - 1) === '.' && R() < .22) dik(c + R(), -1.3 - R() * .8, b.h - r - .02, .3 + R() * .9, .10 + R() * .14); }
    const onde = b.o.onde ?? 0; if (onde) for (let x = 18; x < b.w; x += 26 + R() * 22) { sark(x, onde, b.h + 4, 9 + R() * 4, 1.1); sark(x + 2.2, onde + .5, b.h + 4, 6 + R() * 3, .8); dik(x + 9, onde, dip - 5, 7 + R() * 2.5, 1.3); }
    kuyuIsik(b, R, [.62, .90, 1]); serp(b, R, b.o.esya); tavan(A, b, Y.kirik); A.kay = 0; for (let x = -60; x < b.w + 60; x += 12) { A.parca(x); A.dort([[x, dip, -34], [x + 12, dip, -34], [x + 12, b.h, -34], [x, b.h, -34]], [0, 0, 1], { k: Y.kirik }); }
  },
};
export class Bolum {
  // satirlar: eşit uzunlukta dizeler; tema: TEMA adı ya da işlev; su: su yüzeyinin y'si; isiklar: durağan ışıklar [{p, renk, guc, r, ...}]; sis, ortam: SahneCizici'ye geçer
  constructor(satirlar, { tema: temaO, su = null, isiklar = [], tohum = 7, ...o } = {}) { const tema = temaO ?? 'sarnic'; this.temaBelli = !!temaO; this.temaIlk = tema; const uz = Math.max(...satirlar.map((r) => r.length)), kisa = satirlar.findIndex((r) => r.length !== uz); if (kisa >= 0) { console.warn(`Harita satırları eşit değil: ${kisa}. satır ${satirlar[kisa].length}, en uzunu ${uz}`); satirlar = satirlar.map((r) => r.padEnd(uz, '#')); } this.s = satirlar; this.h = satirlar.length; this.w = Math.max(...satirlar.map((r) => r.length)); this.su = su ?? -9; this.suVar = su !== null; this.tema = tema; this.isiklar = isiklar; this.tohum = tohum; this.kendi = o; this.o = o = { ...TEMA_HAVA[tema], ...o }; this.engel = []; this.susler = []; this.kendiIsik = isiklar; this.kuyuAc(o.kuyu ?? 0); satirlar = this.s; const t = performance.now(); this.yer = {}; satirlar.forEach((r, i) => { for (let c = 0; c < r.length; c++) if (r[c] !== '.' && r[c] !== '#' && r[c] !== '=') (this.yer[r[c]] ||= []).push({ x: c + .5, y: this.h - i - .5, c, r: i }); }); for (const k in this.yer) this.yer[k].sort((a, b) => a.x - b.x); this.zincirler = zincirBul(this);
    this.siperler = this.bul('I').map(q => ({x:q.x, taban:q.y-.5, r:this.o.siperYaricapi??(tema === 'magara' ? .72 : .40)})); this.ms = performance.now() - t; }
  // tavana kuyu ağzı açar: her `ara` metrede bir, altı boş olan yere (ara dizi ise tam o x'lere)
  kuyuAc(ara) { this.kuyular = []; if (!ara) return; const S = this.s.map((r) => [...r]), der = (c) => { let r = 0; while (r < this.h && S[r][c] === '#') r++; return r; }, uygun = (c) => c > 1 && c < this.w - 3 && [c - 1, c, c + 1, c + 2].every((q) => der(q) > 0 && der(q) < 4), L = Array.isArray(ara) ? ara : Array.from({ length: Math.floor(this.w / ara) }, (_, i) => (i + .5) * ara + Math.sin(i * 5) * ara * .18); for (const x of L) { let c = Math.floor(x); for (let k = 0; k < 6 && !uygun(c); k++) c++; if (!uygun(c)) continue; for (const q of [c, c + 1]) for (let r = der(q) - 1; r >= 0; r--) S[r][q] = ' '; this.kuyular.push(c + 1); } this.s = S.map((r) => r.join('')); }
  // doku takımının ek yüzeyleri (8 ve sonrası): b.yuzey('cini'); takımda yoksa yedek
  ekYuzey(set) { this.yz = Object.fromEntries((set?.sira || []).map((a, i) => [a, i])); if (!this.temaBelli) this.tema = set?.hava?.tema ?? this.temaIlk; this.o = { ...TEMA_HAVA[this.tema], ...set?.hava, ...this.kendi }; } // havası da takımdan gelir; oyunun yazdığı önceliklidir
  yuzey(ad, yedek = Y.blok) { return this.yz?.[ad] ?? Y[ad] ?? yedek; }
  al(c, r) { return this.s[r]?.[c] ?? (r < 0 || c < 0 || c >= this.w ? '#' : '.'); }
  bul(k) { return this.yer[k] || []; }
  kaya(c, r) { return this.al(c, r) === '#'; }
  satirDolu(a, b, r) { for (let c = a; c < b; c++) if (!this.kaya(c, r)) return false; return true; }
  yakin(x, y, n) { const c = Math.floor(x), r = this.h - 1 - Math.floor(y); for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) if (c + i >= 0 && c + i < this.w && r + j >= 0 && !this.kaya(c + i, r + j)) return true; return false; }
  // y yüksekliğindeki hücre katı mı (dünya konumu)
  kati(x, y) { return this.kaya(Math.floor(x), this.h - 1 - Math.floor(y)); }
  tahta(x, y) { return this.al(Math.floor(x), this.h - 1 - Math.floor(y)) === '='; }
  ne(x, y) { return this.al(Math.floor(x), this.h - 1 - Math.floor(y)); }
  // (x, y)'nin altındaki ilk basılacak yer; hareketli katılar (this.engel: {x0, x1, y0, y1}) dahil
  zemin(x, y) { let b = -99; for (let q = Math.floor(y + .45); q >= 0; q--) if (this.kati(x, q - .5) || this.tahta(x, q - .5)) { b = q; break; } for (const e of this.engel) if (x > e.x0 && x < e.x1 && e.y1 <= y + .45 && e.y1 > b) b = e.y1; return b; }
  zeminKati(x, y, haric) { let b = -99; for (let q = Math.floor(y + .45); q >= 0; q--) if (this.kati(x, q - .5) || this.tahta(x, q - .5)) { b = q; break; } for (const e of this.engel) if (e !== haric && x > e.x0 && x < e.x1 && e.y1 <= y + .1 && e.y1 > b) b = e.y1; return b; }
  // Kisi ve kamera için ortak dünya arayüzü
  top(x, z, y) { return this.zemin(x, y ?? this.bakY ?? 0); } near() { return []; } ground(x) { return this.top(x); } height(x) { return this.top(x); } type() { return 0; } water() { return this.suVar ? this.su : null; }
  // (x0,y0) → (x1,y1) arasında katı var mı (hareketli katılar dahil)
  gorur(x0, y0, x1, y1) { const l = Math.hypot(x1 - x0, y1 - y0), n = Math.ceil(l / .2); for (let i = 1; i < n; i++) { const x = lerp(x0, x1, i / n), y = lerp(y0, y1, i / n); if (this.kati(x, y)) return false; for (const e of this.engel) if (x > e.x0 && x < e.x1 && y > e.y0 && y < e.y1 && !e.saydam) return false; } return true; }
  agKur() { this.susler = []; this.isiklar = [...this.kendiIsik]; const A = new Ag(), R = mulberry(this.tohum), t = performance.now(); (typeof this.tema === 'function' ? this.tema : TEMA[this.tema])(A, this, R); for (const cephe of this.o.cepheler || []) kemerliCephe(A, this, cephe); if (this.o.sarmasik) sarmasikKur(A, this, mulberry(this.tohum + 5), this.o.sarmasik); const p = A.bitir(); this.agMs = performance.now() - t; return p; }
  // zincirler sarkaç gibi salınır; tutan varsa ağırlığı onun yerindedir
  zincirAdim(dt) { this.zt = (this.zt || 0) + dt; for (const z of this.zincirler) { const L = Math.max(1.2, z.ust - (z.tut ?? z.alt)); z.w += (-(13 / L) * z.a - z.w * (z.tut !== null ? .55 : .8) + Math.sin(this.zt * .9 + z.x) * .012) * dt; z.a = clamp(z.a + z.w * dt, -.42, .42); z.w2 += ((z.a * .35 - z.w * .5 - z.a2) * 26 - z.w2 * 2.6) * dt; z.a2 = clamp(z.a2 + z.w2 * dt, -.6, .6); } }
  // ışık gölgesi için uzaklık alanı: hücre başına 4 örnek, metre; içerde eksi
  sdf(q = 4) { while (q > 1 && Math.max(this.w, this.h) * q > 4096) q--; const w = this.w * q, h = this.h * q, B = 1e4, d = new Float32Array(w * h), i = new Float32Array(w * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = (x / q) | 0, r = this.h - 1 - ((y / q) | 0), k = this.al(c, r), s = k === '#' || (k === '=' && y % q >= q - 1); d[y * w + x] = s ? 0 : B; i[y * w + x] = s ? B : 0; } edt(d, w, h); edt(i, w, h); const o = new Float32Array(w * h); for (let j = 0; j < w * h; j++) o[j] = clamp((Math.sqrt(d[j]) - Math.sqrt(i[j]) + (d[j] > 0 ? -.5 : .5)) / q, -2, 8); return { w, h, o }; }
}
function edt(g, w, h) { const n = Math.max(w, h), f = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1), tek = (m) => { let k = 0; v[0] = 0; z[0] = -1e20; z[1] = 1e20; for (let q = 1; q < m; q++) { let s; do { const r = v[k]; s = (f[q] + q * q - f[r] - r * r) / (2 * q - 2 * r); } while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = 1e20; } }; for (let x = 0; x < w; x++) { for (let y = 0; y < h; y++) f[y] = g[y * w + x]; tek(h); for (let q = 0, k = 0; q < h; q++) { while (z[k + 1] < q) k++; const r = v[k]; g[q * w + x] = (q - r) ** 2 + f[r]; } } for (let y = 0; y < h; y++) { for (let x = 0; x < w; x++) f[x] = g[y * w + x]; tek(w); for (let q = 0, k = 0; q < w; q++) { while (z[k + 1] < q) k++; const r = v[k]; g[y * w + q] = (q - r) ** 2 + f[r]; } } }
