// Yürüyüş ve duruş üreteci: insan yürüyüşünün ölçülmüş düzeninden (topuk vuruşu, taban, topuk kalkışı, parmak ucu, savrulma) karakterin kendi boyuna göre klip kurar.
//   const ad = yuruyus(rd.hareket, rd.kisiler.meshes.sivil1, { stil: 'kadin', hiz: 1.3, tohum: 2 }); kisi.i.oynat(ad)      kosu(...) aynı biçimde koşu; durus(H, m, { stil }) → ayakta bekleme
// Basan ayak hiç kaymaz: yolu yerden hesaplanır, bacak ona IK ile uzanır. Klipler saklanır, aynı istek yeniden üretilmez. Yeni tarz: STIL.x = {...STIL.erkek, egim: 6}
import * as M from './math.js'; import { Iskelet } from './iskelet.js';
const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], r = Math.PI / 180, TAU = Math.PI * 2, HZ = 30, { lerp, clamp } = M, inv = (q) => [-q[0], -q[1], -q[2], q[3]], rx = (a) => M.qaxis(X, a * r), ry = (a) => M.qaxis(Y, a * r), rz = (a) => M.qaxis(Z, a * r), c_ = (...q) => q.reduce((a, b) => M.qmul(a, b));
// adim: adım boyu çarpanı; acik: ayak izi çizgisinin ortadan uzaklığı (m); uc: ayak ucunun dışa dönüklüğü; kalca: kalça [dönme, düşme] derece; kay: ağırlığın basan ayağa kayması (m); egim: öne eğim; kol: [salınım, yana açıklık, dirsek]; diz: basan bacağın kırıklığı; bas: başın öne düşüklüğü
export const STIL = {
  erkek: { adim: 1, acik: .055, uc: 8, kalca: [4.5, 3.2], kay: .018, egim: 2, kol: [17, 9, 17], diz: 5, bas: 1 },
  kadin: { adim: .95, acik: .032, uc: 4, kalca: [6.5, 5], kay: .022, egim: 1, kol: [16, 11, 21], diz: 3, bas: 0 },
  yasli: { adim: .8, acik: .075, uc: 12, kalca: [3, 2], kay: .024, egim: 8, kol: [10, 10, 26], diz: 10, bas: 6 },
};
// dönemsel eğri: [[yüzde, değer], ...] monoton kübik
function egri(P) { const n = P.length - 1, m = P.map((_, i) => { const a = i ? i - 1 : n - 1, b = i < n ? i : 0, d0 = (P[a + 1][1] - P[a][1]) / (P[a + 1][0] - P[a][0]), d1 = (P[b + 1][1] - P[b][1]) / (P[b + 1][0] - P[b][0]); return d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1); }); return (u) => { u = ((u % 1) + 1) % 1 * 100; let i = 0; while (i < n - 1 && u > P[i + 1][0]) i++; const h = P[i + 1][0] - P[i][0], t = (u - P[i][0]) / h, a = t * t * (3 - 2 * t); return P[i][1] * (1 - a) + P[i + 1][1] * a + h * m[i] * t * (1 - t) ** 2 - h * m[i + 1] * t * t * (1 - t); }; }
const YBAS = .62, TABAN = egri([[0, 20], [4, 11], [9, 0], [24, 0], [38, 0], [45, -7], [50, -16], [56, -34], [62, -54], [68, -60], [75, -44], [82, -18], [88, 4], [94, 17], [100, 20]]), PARMAK = egri([[0, 20], [4, 11], [9, 0], [24, 0], [38, 0], [50, 0], [56, -4], [62, -24], [68, -42], [75, -38], [82, -14], [88, 7], [94, 19], [100, 20]]), DIZ = egri([[0, 5], [7, 13], [14, 18], [25, 12], [36, 6], [45, 8], [50, 13], [62, 40], [72, 60], [85, 36], [95, 5], [100, 5]]);
// koşu: topuk az vurur, basış kısa, ayak arkada kalçaya doğru kalkar, iki adım arası uçuş
const KBAS = .36, KTABAN = egri([[0, 7], [5, 0], [10, 0], [16, 0], [25, -16], [32, -40], [36, -54], [46, -86], [58, -84], [70, -50], [82, -12], [92, 7], [100, 7]]), KPARMAK = egri([[0, 7], [5, 0], [10, 0], [28, 0], [36, -20], [46, -66], [58, -72], [70, -40], [82, -8], [92, 7], [100, 7]]);
function kemikler(H, m) { const n = H.no, R = (k) => m.kemik[n[k]], A = (k) => inv(m.hiza[n[k]]); return { n, R, A, l1: M.len(M.sub(R('calf_l'), R('thigh_l'))), l2: M.len(M.sub(R('foot_l'), R('calf_l'))), ha: R('foot_l')[1], top: M.sub(R('ball_l'), R('foot_l')) }; }
// gövdeyi kurar; bacak: her yan için {p: bilek yeri, taban, parmak (derece), uc}
function poz(s, H, B, g, bacak, S, kolF) {
  const { n, A } = B, D = (k, q) => s.koy(n[k], q), pel = c_(ry(g.don), rz(g.dus), rx(-g.on)), gog = c_(ry(g.gdon), rz(g.gyat), rx(-g.egim)), orta = (a) => M.qnorm(pel.map((v, i) => lerp(v, gog[i], a))), bas = c_(ry(g.bdon), rx(-g.beg)); const L = s.L; for (let i = 0; i < n.ball_r * 4 + 4; i++) L[i] = i % 4 === 3 ? 1 : 0; const o = n.pelvis * 4; for (let i = 0; i < 3; i++) L[H.ad.length * 4 + i] = g.p[i] / s.kalca; D('pelvis', c_(pel, A('pelvis'))); const Dn = {}, koy = (k, q) => { Dn[k] = q; };
  koy('pelvis', c_(pel, A('pelvis'))); koy('spine_01', c_(orta(.35), A('spine_01'))); koy('spine_02', c_(orta(.7), A('spine_02'))); koy('spine_03', c_(gog, A('spine_03'))); koy('neck', c_(M.qnorm(gog.map((v, i) => (v + bas[i]) / 2)), A('neck'))); koy('head', c_(bas, A('head')));
  for (const [y, k] of [['l', 1], ['r', -1]]) { const [om, di] = kolF[y], Q = c_(gog, rx(om), rz(k * (90 - S.kol[1]))); koy('clavicle_' + y, c_(gog, rz(k * 4))); koy('upperarm_' + y, c_(Q, M.qaxis(X, -k * 8 * r))); koy('lowerarm_' + y, c_(gog, rx(om + di), rz(k * (90 - S.kol[1] * .35)), M.qaxis(X, -k * 22 * r))); koy('hand_' + y, c_(gog, rx(om + di * .85), rz(k * 88), M.qaxis(X, -k * 26 * r)));
    ['index', 'middle', 'ring', 'pinky'].forEach((f, i) => [1, 2, 3].forEach((e) => koy(`${f}_0${e}_${y}`, [e, k * ([12, 24, 14][e - 1] * (S.yumruk || 1) + i * 4)]))); [1, 2, 3].forEach((e) => koy(`thumb_0${e}_${y}`, [e, 0, e === 1 ? k * 12 : k * 8])); koy('thigh_' + y, c_(pel, ry(k * bacak[y].uc))); koy('calf_' + y, c_(pel, ry(k * bacak[y].uc))); koy('foot_' + y, c_(ry(k * bacak[y].uc), rx(bacak[y].taban), A('foot_' + y))); koy('ball_' + y, c_(ry(k * bacak[y].uc), rx(bacak[y].parmak), A('ball_' + y))); }
  // karakter uzayı → yerel; parmaklar zaten yerel
  const yerel = () => H.ad.forEach((k, b) => { const u = H.ust[b], d = Dn[k]; let q; if (!d) q = [0, 0, 0, 1]; else if (d.length < 4) q = d.length === 3 ? c_(ry(d[2]), rz(0)) : rz(d[1]); else q = u < 0 ? d : M.qmul(inv(s.d(u)), d); L.set(M.qnorm(q), b * 4); s.kemik(b, u); });
  yerel(); for (const [y, k] of [['l', 1], ['r', -1]]) { s.ik('bacak', y, bacak[y].p, M.qrot(ry(k * (bacak[y].uc * .6 + 1) + g.don * .5), [0, 0, -1])); for (const b of ['thigh_', 'calf_', 'foot_', 'ball_']) Dn[b + y] = b === 'thigh_' || b === 'calf_' ? s.d(b + y) : Dn[b + y]; } yerel();
}
function kaydet(H, ad, n, sure, kare, ek = {}) { const NB = H.ad.length, q = new Int16Array(n * NB * 4), p = new Int16Array(n * 3); for (let f = 0; f < n; f++) { const L = kare(f / (n - 1)); for (let b = 0; b < NB; b++) { let s = 1; if (f) { let d = 0; for (let c = 0; c < 4; c++) d += L[b * 4 + c] * q[((f - 1) * NB + b) * 4 + c]; if (d < 0) s = -1; } for (let c = 0; c < 4; c++) q[(f * NB + b) * 4 + c] = Math.round(L[b * 4 + c] * s * 32767); } for (let c = 0; c < 3; c++) p[f * 3 + c] = Math.round(L[NB * 4 + c] * 8192); } H.k[ad] = { ad, n, dongu: true, sure, q, p, uretilmis: true, ...ek }; return ad; }
const kar = (n) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); }, stilAl = (s) => (typeof s === 'string' ? STIL[s] || STIL.erkek : s), kimlik = (m) => (m._yk ??= 'k' + (kimlik.no = (kimlik.no || 0) + 1));
const kisisel = (S, t) => (t ? { ...S, egim: S.egim + (kar(t) - .5) * 4, uc: S.uc + (kar(t + 1) - .5) * 6, kol: [S.kol[0] * (.65 + .7 * kar(t + 2)), S.kol[1] + (kar(t + 3) - .5) * 3, S.kol[2] * (.75 + .6 * kar(t + 4))], kalca: S.kalca.map((v, i) => v * (.8 + .4 * kar(t + 5 + i))), adim: S.adim * (.95 + .1 * kar(t + 7)) } : S);
// Tam çevrim iki adım. Temasta ayağın katettiği mesafeyi bacağın erişimi sınırlar.
export function kosuRitmi(hiz, bacak) {
  const olcek = bacak / .86;
  const frekans = clamp(2.85 * (hiz / 3) ** .28 / olcek ** .58, 2.3, 5.6);
  const sure = 2 / frekans;
  const temas = Math.min(.375, .91 * bacak / (hiz * sure));
  return { sure, temas };
}

// Kalkış ve inişte yatay hız basışla eşleşir. Arada topuk dizin altından geçer.
function salinim(t, a, b, va, vb, boy) {
  const arka = a + .135 * boy, on = b - .235 * boy;
  if (t < .16) return a + (arka - a) * yumusak(t / .16) + va * t * (1 - t / .16) ** 2;
  if (t < .80) return lerp(arka, on, yumusak((t - .16) / .64));
  return on + (b - on) * yumusak((t - .80) / .20) - vb * (1 - t) * ((t - .80) / .20) ** 2;
}
const yumusak = t => t * t * (3 - 2 * t);

export const kosu = (H, m, o = {}) => yuruyus(H, m, { hiz: 3.2, ...o, kos: true });
export function yuruyus(H, m, { stil = 'erkek', hiz = 1.3, tohum = 0, kos = false } = {}) {
  const ad = `${kos ? 'kosu' : 'yuruyus'}:${kimlik(m)}:${typeof stil === 'string' ? stil : JSON.stringify(stil)}:${hiz}:${tohum}`; if (H.k[ad]) return ad; const S = { ...kisisel(stilAl(stil), tohum), yumruk: kos ? 2.4 : 1 }, s = new Iskelet(m, H), B = kemikler(H, m), kb = s.kalca, { l1, l2, ha, top } = B, boy = kb / .88, ritim = kos && kosuRitmi(hiz, l1 + l2),
    T = kos ? ritim.sure : 2 * S.adim / (1.95 * Math.sqrt(hiz / 1.3 / boy)),
    adim = hiz * T / 2, k = kos ? 1 : clamp(adim / .67, .5, 1.25),
    BAS = kos ? ritim.temas : YBAS, sk = (u) => { u = ((u % 1) + 1) % 1; return !kos ? u : u < BAS ? u * KBAS / BAS : KBAS + (u - BAS) * (1 - KBAS) / (1 - BAS); }, VUR = kos ? BAS * .05 / KBAS : .09, hx = Math.abs(B.R('thigh_l')[0]);
  const cekme = Math.min(1, k), taban = (u) => (kos ? KTABAN(sk(u)) : TABAN(u)) * (.45 + .55 * k), parmak = (u) => (kos ? KPARMAK(sk(u)) : PARMAK(u)) * (.45 + .55 * k), topuk = [0, -ha, .045 * boy], don = (v, a) => M.qrot(rx(a), v), ucP = [0, top[1], top[2]], yerTop = B.R('ball_l')[1];
  // bilek yolu: z ileri -, basışta yerle birlikte geriye akar
  const z0 = kos ? -.42 * hiz * T * BAS : -.5 * adim - .02 * boy, basis = (u) => { const a = taban(u), z = z0 + hiz * T * u; if (u < VUR) { const h = don(topuk, a), h0 = don(topuk, taban(0)); return [ha - (h[1] - topuk[1]) + 0, z + (topuk[2] - h[2]) - (topuk[2] - h0[2])]; } const t = (don(topuk, taban(0))[2] - topuk[2]), b = don(ucP, a); return [yerTop - b[1], z + t + (ucP[2] - b[2])]; };
  const e0 = .004, B0 = basis(BAS), B1 = basis(0), v0 = basis(BAS - e0).map((v, i) => (B0[i] - v) / e0), v1 = basis(e0).map((v, i) => (v - B1[i]) / e0), yol = (u) => { u = ((u % 1) + 1) % 1; if (u <= BAS) return basis(u); const w = 1 - BAS, t = (u - BAS) / w, h = (a, b, va, vb) => a * (1 + 2 * t) * (1 - t) ** 2 + b * t * t * (3 - 2 * t) + va * w * t * (1 - t) ** 2 - vb * w * t * t * (1 - t); const z = kos ? salinim(t, B0[1], B1[1], v0[1] * w, v1[1] * w, boy) : h(B0[1], B1[1], v0[1], v1[1]); let y = h(B0[0], B1[0], v0[0] * .8, clamp(v1[0], -.5, 0)); if (kos) {
      const tepe = (.22 + .038 * Math.min(hiz, 5)) * boy;
      y = lerp(B0[0], B1[0], yumusak(t)) + tepe * Math.sin(Math.PI * t ** .70) ** 2;
    } const uc = y + don(ucP, taban(u))[1] - yerTop, g = Math.sin(Math.PI * t) * .022; if (uc < g) y += g - uc; return [y, z]; };
  const egim = S.egim + (kos ? 5 + hiz : 0), N = kos ? 49 : Math.max(16, Math.round(T * HZ)) + 1, yuk = (u) => { u = ((u % 1) + 1) % 1; return u < BAS ? Math.min(1, u / .12, (BAS - u) / .12) : 0; }, kx = (u) => S.kay * Math.cos(TAU * (u - .31)) * -1, yan = (u) => S.acik; // ağırlık soldaysa -x
  // kalça yüksekliği: basan bacağın istenen diz açısından; sonra düzgün iki tepeli dalgaya oturtulur
  const n0 = 48, hy = []; for (let i = 0; !kos && i < n0; i++) { const u = i / n0; let t = 0, w = 0; for (const [d, k_] of [[0, -1], [.5, 1]]) { const q = yuk(u + d); if (!q) continue; const [y, z] = yol(u + d), kn = (DIZ(u + d) * .6 + S.diz) * r, l = Math.sqrt(l1 * l1 + l2 * l2 + 2 * l1 * l2 * Math.cos(kn)), dx = hx - S.acik + k_ * kx(u); t += q * (y + Math.sqrt(Math.max(.01, l * l - z * z - dx * dx))); w += q; } hy.push(t / w); }
  let or = hy.reduce((a, b) => a + b, 0) / n0; let ca = 0, sa = 0; hy.forEach((h, i) => { ca += 2 * h * Math.cos(2 * TAU * i / n0) / n0; sa += 2 * h * Math.sin(2 * TAU * i / n0) / n0; }); const am = Math.min(1, .03 * boy / Math.hypot(ca, sa)); ca *= am; sa *= am; if (kos) { const A = .048 * boy, d = 2 * TAU * (BAS * .5); ca = -A * Math.cos(d); sa = -A * Math.sin(d); or = 9; for (let i = 0; i <= 20; i++) { const u = BAS * i / 20, [y, z] = basis(u); or = Math.min(or, y + Math.sqrt(((l1 + l2) * .985) ** 2 - z * z - (hx - S.acik) ** 2) - ca * Math.cos(2 * TAU * u) - sa * Math.sin(2 * TAU * u)); } } const kalcaY = (u) => or + ca * Math.cos(2 * TAU * u) + sa * Math.sin(2 * TAU * u);
  let fazla = 0; const uzunluk = (u, d, k_) => { const [y, z] = yol(u + d); return Math.hypot(kalcaY(u) - y, z, hx - S.acik + k_ * kx(u)); }; for (let i = 0; !kos && i < n0; i++) for (const [d, k_] of [[0, -1], [.5, 1]]) fazla = Math.max(fazla, uzunluk(i / n0, d, k_) - (l1 + l2) * .998); const thY = B.R('thigh_l')[1];
  return kaydet(H, ad, N, T, (u) => { const c = Math.cos(TAU * u), kol = (v) => { const a = -Math.cos(TAU * (v - .02)); return kos ? [-12 + a * 32, 76 + 10 * a] : [3 + a * S.kol[0] * (.55 + .45 * k), S.kol[2] * (1 + .45 * a)]; };   // kol karşı bacakla gider
    const g = { p: [kx(u), kalcaY(u) - Math.min(fazla, .012) - thY, 0], don: -S.kalca[0] * k * c, dus: S.kalca[1] * cekme * Math.sin(TAU * (u - .02)) * -1, on: egim * .3, gdon: S.kalca[0] * (kos ? 1.6 : 1.05) * k * c, gyat: S.kalca[1] * .3 * Math.sin(TAU * u), egim: egim + .8 * Math.cos(2 * TAU * (u - .1)), bdon: S.kalca[0] * .12 * c, beg: S.bas + (kos ? 3 : 0) + .7 * Math.cos(2 * TAU * (u - .16)) }, bk = (v, i) => { const [y, z] = yol(v); return { p: [i * yan(v), y, z], taban: taban(v), parmak: parmak(v), uc: S.uc }; };
    poz(s, H, B, g, { l: bk(u, -1), r: bk(u + .5, 1) }, S, { l: kol(u), r: kol(u + .5) }); return s.L; }, { v: hiz / kb, hiz, kos, temas: BAS });
}
// ayakta bekleme: ağırlık bir bacakta, nefes, hafif salınım
export function durus(H, m, { stil = 'erkek', tohum = 0 } = {}) {
  const ad = `durus:${kimlik(m)}:${typeof stil === 'string' ? stil : JSON.stringify(stil)}:${tohum}`; if (H.k[ad]) return ad; const S = kisisel(stilAl(stil), tohum), s = new Iskelet(m, H), B = kemikler(H, m), y = kar(tohum + 9) < .5 ? -1 : 1, sure = 8, thY = B.R('thigh_l')[1], ac = .085 + .03 * kar(tohum + 8), kn = S.diz * .5 * r, l = Math.sqrt(B.l1 ** 2 + B.l2 ** 2 + 2 * B.l1 * B.l2 * Math.cos(kn));
  return kaydet(H, ad, sure * 15 + 1, sure, (u) => { const a = Math.sin(TAU * u), nef = Math.sin(TAU * u * 2), kay = y * (.028 + .006 * a), p = (i) => ({ p: [i * ac, B.ha, i === y ? .0 : -.05], taban: 0, parmak: 0, uc: S.uc + 5 + (i === y ? 0 : 7) }), dx = Math.abs(B.R('thigh_l')[0]) + y * kay - ac;
    poz(s, H, B, { p: [kay, B.ha + Math.sqrt(l * l - dx * dx) - .006 - thY, .01], don: y * 3, dus: y * 2.4, on: 0, gdon: -y * 1.5, gyat: -y * 1.2 + .3 * a, egim: S.egim * .6 - .5 * nef, bdon: 1.5 * a, beg: S.bas }, { l: p(-1), r: p(1) }, S, { l: [1 + .5 * nef, S.kol[2] * .75], r: [2 + .5 * nef, S.kol[2] * .85] }); return s.L; });
}
