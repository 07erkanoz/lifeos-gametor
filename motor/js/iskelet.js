// İskelet ve hareket: ortak 52 kemik. Hareketler karakterden bağımsızdır; klip karıştırma, üst gövde katmanı, nişan eğimi, iki kemikli IK.
import * as M from './math.js';
const NB = 52, { clamp } = M;
const qm = (o, i, a, j, b, k) => { const x = a[j], y = a[j + 1], z = a[j + 2], w = a[j + 3], X = b[k], Y = b[k + 1], Z = b[k + 2], W = b[k + 3]; o[i] = w * X + x * W + y * Z - z * Y; o[i + 1] = w * Y - x * Z + y * W + z * X; o[i + 2] = w * Z + x * Y - y * X + z * W; o[i + 3] = w * W - x * X - y * Y - z * Z; };
export const qarc = (a, b) => { const c = M.cross(a, b), w = 1 + M.dot(a, b); return w < 1e-5 ? M.qnorm(Math.abs(a[0]) < .9 ? [0, -a[2], a[1], 0] : [a[2], 0, -a[0], 0]) : M.qnorm([c[0], c[1], c[2], w]); };
// a: ana yön, s: yan yön -> dönme (dörtlük)
export function qframe(a, s) { const x = M.norm(a), n = M.norm(M.cross(x, s)), y = M.cross(n, x), m = [x, y, n], t = x[0] + y[1] + n[2]; if (t > 0) { const k = Math.sqrt(t + 1) * 2; return [(y[2] - n[1]) / k, (n[0] - x[2]) / k, (x[1] - y[0]) / k, k / 4]; } const i = x[0] > y[1] && x[0] > n[2] ? 0 : y[1] > n[2] ? 1 : 2, j = (i + 1) % 3, l = (i + 2) % 3, k = Math.sqrt(1 + m[i][i] - m[j][j] - m[l][l]) * 2, q = [0, 0, 0, 0]; q[i] = k / 4; q[j] = (m[i][j] + m[j][i]) / k; q[l] = (m[i][l] + m[l][i]) / k; q[3] = (m[j][l] - m[l][j]) / k; return M.qnorm(q); }
export class Hareketler {
  constructor(j, bin) {
    this.j = j; this.ad = j.kemik; this.ust = j.ust; this.hz = j.hz; this.no = Object.fromEntries(j.kemik.map((k, i) => [k, i])); this.k = {}; this.ekle(j, bin);
    this.alt = this.ad.map((_, i) => { const L = []; for (let c = i + 1; c < NB; c++) { let u = this.ust[c]; while (u > i) u = this.ust[u]; if (u === i) L.push(c); } return L; }); const D = j.durus; this.el = ['l', 'r'].map((s) => M.qnorm(qframe(...D['hand_' + s]))); this.elf = ['l', 'r'].map((s) => D['hand_' + s]);
  }
  // başka bir hareket paketi (hareket/insan.json): aynı kemik düzeni; hz klip başına değişebilir, hiz: kaynağın gerçek ilerleme hızı (kalça boyu / sn)
  ekle(j, bin) { for (const [ad, k] of Object.entries(j.klip)) this.k[ad] = { ...k, ad, sure: (k.n - 1) / (k.hz || this.hz), q: new Int16Array(bin, k.off, k.n * NB * 4), p: new Int16Array(bin, k.off + k.n * NB * 8, k.n * 3), v: k.hiz || undefined, kos: /_run_/.test(ad), gercek: !!j.kaynak }; return this; }
  klip(ad) { const k = this.k[ad]; if (!k) throw new Error(`Hareket yok: ${ad}. Olanlar: ${Object.keys(this.k).join(', ')}`); return k; }
  // klibi t anında örnekler: o = 52 dörtlük + pelvis ötelemesi
  ornek(k, t, o) { let f = k.dongu ? ((t / k.sure) % 1 + 1) % 1 * (k.n - 1) : clamp(t / k.sure, 0, 1) * (k.n - 1); const i = Math.min(f | 0, k.n - 2), a = f - i, A = i * NB * 4, B = A + NB * 4, q = k.q, c = (1 - a) / 32767, d = a / 32767; for (let n = 0; n < NB * 4; n++) o[n] = q[A + n] * c + q[B + n] * d; for (let n = 0; n < 3; n++) o[NB * 4 + n] = (k.p[i * 3 + n] * (1 - a) + k.p[i * 3 + 3 + n] * a) / 8192; return o; }
  // döngülü yürüyüşün doğal hızı (kalça boyu / sn): yere basan ayağın geriye kayması
  hiz(ad, isk) { const k = this.klip(ad); if (k.v !== undefined) return k.v; const s = new Iskelet(isk, this), n = 24, L = [], F = [this.no.foot_l, this.no.foot_r]; for (let i = 0; i <= n; i++) { this.ornek(k, k.sure * i / n * .9999, s.L); s.kur(); L.push(F.map((b) => [s.P[b * 3 + 1], s.P[b * 3 + 2]])); } let v = 0; for (let i = 0; i < n; i++) { const b = L[i][0][0] + L[i + 1][0][0] < L[i][1][0] + L[i + 1][1][0] ? 0 : 1; v += (L[i + 1][b][1] - L[i][b][1]) / (k.sure / n); } return (k.v = Math.max(.05, Math.abs(v / n) / s.kalca)); }
}
const UST = { spine_01: .35, spine_02: .7 };
export class Iskelet {
  constructor(m, H) { // m: karakter ağ bilgisi (kemik: duruş konumları, hiza)
    this.H = H; this.m = m; this.R = new Float32Array(m.kemik.flat()); this.A = new Float32Array(m.hiza.flat()); this.L = new Float32Array(NB * 4 + 3); this.D = new Float32Array(NB * 4); this.S = new Float32Array(NB * 4); this.P = new Float32Array(NB * 3); this.g = new Float32Array(NB * 4 + 3); this.out = new Float32Array(NB * 12); const n = H.no; this.kalca = this.R[n.pelvis * 3 + 1] - Math.min(this.R[n.foot_l * 3 + 1], this.R[n.foot_r * 3 + 1]);
    this.gevsek = 0; /* 0..1: parmaklar yumruktan açığa */ this.kat = [[], []]; const ust = new Set([n.spine_01, ...H.alt[n.spine_01]]); this.maske = H.ad.map((k, i) => (ust.has(i) ? UST[k] ?? 1 : 0));
  }
  // katman 0 bütün gövde, 1 yalnız üst gövde. Aynı klip çalıyorsa yalnız hızı güncellenir; bas: baştan
  oynat(ad, { gecis = .2, hiz = 1, bas = false, t = 0, kat = 0, dur = true } = {}) { const K = this.kat[kat], s = K.at(-1); if (s?.ad === ad && !bas) { s.hiz = hiz; return s; } const k = ad ? this.H.klip(ad) : null; const e = { ad, k, t, hiz, w: K.length || kat ? 0 : 1, gecis: Math.max(gecis, 1e-3), dur }; K.push(e); return e; }
  bitti(kat = 0) { const s = this.kat[kat].at(-1); return !s?.k || (!s.k.dongu && s.t >= s.k.sure); }
  ilerle(dt) {
    this.kat.forEach((K, kat) => { for (const e of K) e.t += dt * e.hiz; const s = K.at(-1); if (!s) return; s.w = Math.min(1, s.w + dt / s.gecis); if (s.w >= 1 && K.length > 1) K.splice(0, K.length - 1); if (kat && s.k && !s.k.dongu && !s.dur && s.t > s.k.sure - .15) this.oynat(null, { kat, gecis: .2 }); });
    const L = this.L, g = this.g, kar = (e, w, mask) => { this.H.ornek(e.k, e.t, g); for (let b = 0; b < NB; b++) { const a = mask ? w * mask[b] : w; if (a <= 0) continue; const i = b * 4, s = L[i] * g[i] + L[i + 1] * g[i + 1] + L[i + 2] * g[i + 2] + L[i + 3] * g[i + 3] < 0 ? -a : a; for (let c = 0; c < 4; c++) L[i + c] = L[i + c] * (1 - a) + g[i + c] * s; const l = 1 / Math.hypot(L[i], L[i + 1], L[i + 2], L[i + 3]); for (let c = 0; c < 4; c++) L[i + c] *= l; } if (!mask) for (let c = NB * 4; c < NB * 4 + 3; c++) L[c] += (g[c] - L[c]) * w; };
    const T = this.kat[0]; T.forEach((e, i) => kar(e, i ? e.w : 1)); const U = this.kat[1]; if (U.length) { const z = U.length > 1 ? U[0] : null, s = U.at(-1), e = s.w * s.w * (3 - 2 * s.w); if (s.k) { if (z?.k) kar(z, 1, this.maske); kar(s, e, this.maske); } else if (z?.k) kar(z, 1 - e, this.maske); if (!s.k && s.w >= 1) U.length = 0; } if (this.gevsek) { const F = this.H.parmak ??= this.H.ad.flatMap((k, i) => (/^(index|middle|ring|pinky|thumb)/.test(k) ? [i] : [])), a = 1 - this.gevsek; for (const b of F) { const i = b * 4, s = L[i + 3] < 0 ? -1 : 1; for (let c = 0; c < 3; c++) L[i + c] *= a * s; L[i + 3] = L[i + 3] * s * a + this.gevsek; const l = 1 / Math.hypot(L[i], L[i + 1], L[i + 2], L[i + 3]); for (let c = 0; c < 4; c++) L[i + c] *= l; } } this.kur();
  }
  kur(bas = 0) { // kemik zinciri: D dönme, P eklem konumu (karakter uzayı)
    const { D, S, P, R, A, L, H } = this, U = H.ust; for (let b = bas; b < NB; b++) this.kemik(b, U[b]); return this;
  }
  kemik(b, u) { const { D, S, P, R, A, L } = this; if (u < 0) { for (let c = 0; c < 4; c++) D[b * 4 + c] = L[b * 4 + c]; for (let c = 0; c < 3; c++) P[b * 3 + c] = R[b * 3 + c] + L[NB * 4 + c] * this.kalca; } else { qm(D, b * 4, D, u * 4, L, b * 4); this.yer(b, u); } qm(S, b * 4, D, b * 4, A, b * 4); }
  yer(b, u) { const { S, P, R } = this, i = u * 4, x = S[i], y = S[i + 1], z = S[i + 2], w = S[i + 3], a = R[b * 3] - R[u * 3], c = R[b * 3 + 1] - R[u * 3 + 1], d = R[b * 3 + 2] - R[u * 3 + 2], tx = 2 * (y * d - z * c), ty = 2 * (z * a - x * d), tz = 2 * (x * c - y * a); P[b * 3] = P[u * 3] + a + w * tx + y * tz - z * ty; P[b * 3 + 1] = P[u * 3 + 1] + c + w * ty + z * tx - x * tz; P[b * 3 + 2] = P[u * 3 + 2] + d + w * tz + x * ty - y * tx; }
  p(ad) { const i = (this.H.no[ad] ?? ad) * 3, P = this.P; return [P[i], P[i + 1], P[i + 2]]; } d(ad) { const i = (this.H.no[ad] ?? ad) * 4, D = this.D; return [D[i], D[i + 1], D[i + 2], D[i + 3]]; }
  // kemiği karakter uzayında q kadar çevir; altındakiler izler
  don(ad, q) { const b = this.H.no[ad] ?? ad, t = M.qmul(q, this.d(b)); this.koy(b, t); for (const c of this.H.alt[b]) this.kemik(c, this.H.ust[c]); }
  koy(b, q) { this.D.set(q, b * 4); qm(this.S, b * 4, this.D, b * 4, this.A, b * 4); }
  // omurgayı büker: yaw sola +, pitch yukarı + (radyan); baş geri kalanını tamamlar
  bak(yaw, pitch, pay = [.25, .3, .35, .1]) { ['spine_01', 'spine_02', 'spine_03', 'head'].forEach((b, i) => { if (pay[i]) this.don(b, M.qmul(M.qaxis([0, 1, 0], yaw * pay[i]), M.qaxis([1, 0, 0], pitch * pay[i]))); }); }
  // uzan: omuz, kol hep bu oranda açık kalacak yere gelir (birinci şahısta; dirsek katlanmaz)
  // iki kemikli IK: kol ('l' | 'r') ya da bacak. hedef: bilek/ayak bileği; kutup: dirsek/diz yönü; el: elin D dönmesi
  ik(tur, yan, hedef, kutup, el, w = 1) {
    const [a, b, c] = (tur === 'kol' ? ['upperarm_', 'lowerarm_', 'hand_'] : ['thigh_', 'calf_', 'foot_']).map((k) => this.H.no[k + yan]), A = this.p(a), B = this.p(b), C = this.p(c); if (w < 1) hedef = C.map((v, i) => M.lerp(v, hedef[i], w)); const l1 = M.len(M.sub(B, A)), l2 = M.len(M.sub(C, B)); let t = M.sub(hedef, A), l = M.len(t); if (this.uzan && tur === 'kol' ) { const k = l - (l1 + l2) * this.uzan; for (let i = 0; i < 3; i++) A[i] += t[i] / l * k; this.P.set(A, a * 3); t = M.sub(hedef, A); l = M.len(t); } const u = M.mul(t, 1 / (l || 1)); l = clamp(l, Math.abs(l1 - l2) + .001, (l1 + l2) * .999); const x = (l1 * l1 - l2 * l2 + l * l) / (2 * l), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), k = M.norm(M.mad(kutup, u, -M.dot(kutup, u))), E = M.add(M.mad(A, u, x), M.mul(k, h)), T = M.mad(A, u, l), dc = this.d(c);
    this.koy(a, M.qmul(qarc(M.norm(M.sub(B, A)), M.norm(M.sub(E, A))), this.d(a))); this.P.set(E, b * 3); this.koy(b, M.qmul(qarc(M.norm(M.sub(C, B)), M.norm(M.sub(T, E))), this.d(b))); this.P.set(T, c * 3); if (el && tur === 'kol') { // elin burulmasının yarısını ön kol taşır: bilek kâğıt gibi bükülmez
      const db = this.d(b), ek = M.norm(M.sub(T, E)), u0 = M.qinvrot(db, ek), r = M.qmul([-db[0], -db[1], -db[2], db[3]], el); let bu = 2 * Math.atan2(M.dot([r[0], r[1], r[2]], u0), r[3]); bu = Math.atan2(Math.sin(bu), Math.cos(bu)); const [ko, ku] = this.uzan ? [.92, .8] : [.55, .25]; this.koy(b, M.qmul(M.qaxis(ek, bu * ko * w), db)); this.koy(a, M.qmul(M.qaxis(M.norm(M.sub(E, A)), bu * ku * w), this.d(a))); }
    if (el) { if (w < 1) { const s = dc.reduce((q, v, i) => q + v * el[i], 0) < 0 ? -1 : 1; el = M.qnorm(dc.map((v, i) => M.lerp(v * s, el[i], w))); } this.koy(c, el); } else this.koy(c, dc); for (const q of this.H.alt[c]) this.kemik(q, this.H.ust[q]);
  }
  // elin dönmesi: parmaklar f yönünde, işaret parmağı s yanında
  elDon(yan, f, s) { const i = yan === 'l' ? 0 : 1, q = this.H.el[i]; return M.qmul(qframe(f, s), [-q[0], -q[1], -q[2], q[3]]); }
  // çizim matrisleri: kemik başına 3 x 4 (satır)
  matris() { const { S, P, R, out: o } = this; for (let b = 0, i = 0; b < NB; b++, i += 12) { const x = S[b * 4], y = S[b * 4 + 1], z = S[b * 4 + 2], w = S[b * 4 + 3], X = R[b * 3], Y = R[b * 3 + 1], Z = R[b * 3 + 2]; o[i] = 1 - 2 * (y * y + z * z); o[i + 1] = 2 * (x * y - z * w); o[i + 2] = 2 * (x * z + y * w); o[i + 4] = 2 * (x * y + z * w); o[i + 5] = 1 - 2 * (x * x + z * z); o[i + 6] = 2 * (y * z - x * w); o[i + 8] = 2 * (x * z - y * w); o[i + 9] = 2 * (y * z + x * w); o[i + 10] = 1 - 2 * (x * x + y * y); for (let r = 0; r < 3; r++) o[i + r * 4 + 3] = P[b * 3 + r] - (o[i + r * 4] * X + o[i + r * 4 + 1] * Y + o[i + r * 4 + 2] * Z); } return o; }
}
