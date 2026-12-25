// Bez bebek: ölen/bayılan karakter o anki pozundan fiziğe geçer. Konum tabanlı 15 nokta; kemik boyu, eklem sınırı, zemin ve engel çarpışması.
// const r = new Ragdoll(kisi, world, {v, d: itme yönü, guc, bolge}); her karede r.adim(dt) -> iskelet güncellenir. Kisi.ol({...}) bunu kendisi yapar.
import * as M from './math.js'; import { qarc, qframe } from './iskelet.js';
const NOK = [['pelvis', .12], ['spine_03', .14], ['head', .1], ...['l', 'r'].flatMap((s) => [[`upperarm_${s}`, .075], [`lowerarm_${s}`, .05], [`hand_${s}`, .04], [`thigh_${s}`, .085], [`calf_${s}`, .055], [`foot_${s}`, .05]])], IX = Object.fromEntries(NOK.map(([k], i) => [k, i])), cift = (a, b, k = 1) => [IX[a], IX[b], k];
const BAG = [cift('pelvis', 'spine_03'), cift('spine_03', 'head'), cift('upperarm_l', 'upperarm_r'), cift('thigh_l', 'thigh_r'), ...['l', 'r'].flatMap((s) => { const o = s === 'l' ? 'r' : 'l'; return [cift('spine_03', 'upperarm_' + s), cift('pelvis', 'thigh_' + s), cift('pelvis', 'upperarm_' + s, .8), cift('spine_03', 'thigh_' + s, .8), cift('upperarm_' + s, 'thigh_' + o, .35), cift('head', 'upperarm_' + s, .35), cift('upperarm_' + s, 'lowerarm_' + s), cift('lowerarm_' + s, 'hand_' + s), cift('thigh_' + s, 'calf_' + s), cift('calf_' + s, 'foot_' + s)]; })];
const BOLGE = { bas: ['head'], govde: ['spine_03', 'upperarm_l', 'upperarm_r', 'pelvis'], kol: ['upperarm_l', 'lowerarm_l'], bacak: ['calf_l', 'thigh_l'] }, ters = (q) => [-q[0], -q[1], -q[2], q[3]];
export class Ragdoll {
  constructor(k, world, { v = [0, 0, 0], d = [0, 0, 0], guc = 2.6, bolge = 'govde' } = {}) {
    const I = (this.i = k.i); this.k = k; this.w = world; this.p0 = [...k.p]; this.q0 = M.qyaw(k.yaw); this.b = k.boy; this.uyku = 0; this.t = 0; this.kal = 0; const D = (n) => M.add(this.p0, M.mul(M.qrot(this.q0, I.p(n)), this.b));
    this.P = NOK.map(([n]) => (n === 'head' ? M.add(D('head'), M.mul(M.qrot(M.qmul(this.q0, I.d('head')), [0, .09, 0]), this.b)) : D(n))); this.V = this.P.map(() => v.map((x) => x + (Math.random() - .5) * .25)); for (const n of BOLGE[bolge] || BOLGE.govde) { const i = IX[n]; this.V[i] = M.mad(this.V[i], d, guc * (bolge === 'govde' ? 1 : 1.7)); this.V[i][1] += .35; } this.V[0] = M.mad(this.V[0], d, guc * .35);
    this.R = BAG.map(([a, b, s]) => [a, b, s, M.len(M.sub(this.P[a], this.P[b]))]); this.min = ['l', 'r'].flatMap((s) => [['upperarm_', 'lowerarm_', 'hand_', .55], ['thigh_', 'calf_', 'foot_', .6]].map(([a, b, c, o]) => { const A = IX[a + s], B = IX[b + s], C = IX[c + s]; return [A, C, o * (M.len(M.sub(this.P[A], this.P[B])) + M.len(M.sub(this.P[B], this.P[C])))]; }));
    this.L0 = I.L.slice(); this.D0 = I.D.slice(); this.yer0 = this.P.map((p) => this.yerel(p)); this.f0 = this.cerceve(this.yer0);
  }
  yerel(p) { return M.mul(M.qrot(ters(this.q0), M.sub(p, this.p0)), 1 / this.b); }
  cerceve(Q) { const q = (n) => Q[IX[n]], u = M.sub(M.lerp3(q('upperarm_l'), q('upperarm_r'), .5), q('pelvis')); return { kalca: qframe(M.sub(q('thigh_r'), q('thigh_l')), u), gogus: qframe(M.sub(q('upperarm_r'), q('upperarm_l')), u) }; }
  adim(dt) {
    if (this.uyku > .6) return; this.t += dt; this.kal = Math.min(this.kal + dt, .1); const h = 1 / 60; let n = 0; while (this.kal >= h && n++ < 6) { this.kal -= h; this.coz(h); } this.poz();
  }
  coz(h) {
    const { P, V, w } = this, E = P.map((p) => [...p]); for (let i = 0; i < P.length; i++) { V[i][1] -= 9.8 * h; const s = 1 - .35 * h; for (let a = 0; a < 3; a++) P[i][a] += (V[i][a] *= s) * h; }
    const cek = (a, b, k, r) => { const d = M.sub(P[b], P[a]), l = M.len(d) || 1e-6, f = (l - r) / l * .5 * k; for (let x = 0; x < 3; x++) { P[a][x] += d[x] * f; P[b][x] -= d[x] * f; } }; const deg = new Uint8Array(P.length);
    for (let it = 0; it < 10; it++) {
      for (const [a, b, k, r] of this.R) cek(a, b, k, r); for (const [a, c, r] of this.min) if (M.len(M.sub(P[c], P[a])) < r) cek(a, c, .5, r);
      const on = M.norm(M.cross(M.sub(P[IX.spine_03], P[0]), M.sub(P[IX.thigh_r], P[IX.thigh_l]))); // gövdenin baktığı yön: diz öne, dirsek arkaya kırılır
      for (const s of ['l', 'r']) for (const [a, b, c, y] of [['thigh_', 'calf_', 'foot_', 1], ['upperarm_', 'lowerarm_', 'hand_', -1]]) { const A = P[IX[a + s]], B = P[IX[b + s]], C = P[IX[c + s]], o = M.dot(M.sub(B, M.lerp3(A, C, .5)), on) * y; if (o < 0) for (let x = 0; x < 3; x++) { const q = -o * on[x] * y * .4; B[x] += q; A[x] -= q * .5; C[x] -= q * .5; } }
      if (it % 2) for (let i = 0; i < P.length; i++) { const p = P[i], r = NOK[i][1] * this.b, y = w.top(p[0], p[2]) + r; if (p[1] < y && p[1] > y - 1.2) { p[1] = y; deg[i] = 1; } for (const o of w.near(p[0], p[2], r)) { if (o.bump || p[1] > o.y1 + r || p[1] < o.y0 - r) continue; const x = p[0] - o.x, z = p[2] - o.z, us = o.y1 + r - p[1]; if (o.r) { const l = Math.hypot(x, z) || 1e-5, k = o.r + r - l; if (k <= 0) continue; if (us < k) { p[1] += us; deg[i] = 1; } else { p[0] += x / l * k; p[2] += z / l * k; } continue; } const s = Math.sin(o.yaw || 0), c = Math.cos(o.yaw || 0), a = x * c - z * s, b = -x * s - z * c, ka = o.hx + r - Math.abs(a), kb = o.hz + r - Math.abs(b); if (ka <= 0 || kb <= 0) continue; if (us < ka && us < kb) { p[1] += us; deg[i] = 1; } else if (ka < kb) { const g = ka * Math.sign(a || 1); p[0] += g * c; p[2] -= g * s; } else { const g = kb * Math.sign(b || 1); p[0] -= g * s; p[2] -= g * c; } } }
    }
    let hz = 0; for (let i = 0; i < P.length; i++) { for (let a = 0; a < 3; a++) V[i][a] = (P[i][a] - E[i][a]) / h; if (deg[i]) { const s = Math.exp(-h * 14); V[i][0] *= s; V[i][2] *= s; if (V[i][1] > 0) V[i][1] *= .2; } const l = M.len(V[i]); if (l > 9) V[i] = M.mul(V[i], 9 / l); hz = Math.max(hz, l); } this.uyku = hz < .16 || this.t > 7 ? this.uyku + h : 0;
  }
  poz() { // noktalar -> kemikler
    const I = this.i, H = I.H, Q = this.P.map((p) => this.yerel(p)), F = this.cerceve(Q), kal = M.qnorm(M.qmul(F.kalca, ters(this.f0.kalca))), gog = M.qnorm(M.qmul(F.gogus, ters(this.f0.gogus))), D = { pelvis: kal }, ara = (t) => { const s = kal.reduce((a, c, i) => a + c * gog[i], 0) < 0 ? -1 : 1; return M.qnorm(kal.map((c, i) => c * (1 - t) + gog[i] * s * t)); }, yon = (a, b, u) => M.qnorm(M.qmul(qarc(M.norm(M.qrot(u, M.sub(this.yer0[IX[b]], this.yer0[IX[a]]))), M.norm(M.sub(Q[IX[b]], Q[IX[a]]))), u));
    D.spine_01 = ara(.35); D.spine_02 = ara(.7); D.spine_03 = gog; D.neck = D.head = yon('spine_03', 'head', gog); for (const s of ['l', 'r']) { D['clavicle_' + s] = gog; D['upperarm_' + s] = yon('upperarm_' + s, 'lowerarm_' + s, gog); D['lowerarm_' + s] = D['hand_' + s] = yon('lowerarm_' + s, 'hand_' + s, D['upperarm_' + s]); D['thigh_' + s] = yon('thigh_' + s, 'calf_' + s, kal); D['calf_' + s] = D['foot_' + s] = yon('calf_' + s, 'foot_' + s, D['thigh_' + s]); }
    I.L.set(this.L0); H.ad.forEach((n, b) => { const u = H.ust[b]; if (!D[n]) return I.kemik(b, u); I.koy(b, M.qmul(D[n], [...this.D0.subarray(b * 4, b * 4 + 4)])); if (u < 0) I.P.set(Q[0], 0); else I.yer(b, u); });
  }
}
