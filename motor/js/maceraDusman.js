// Macera düşmanlarının ölçüsü ve hareketi. Yeni düşman: DUSMAN'a kural satırı, DUSMAN_CIZ'e parçaları (modeller: blender/macera_dusman.py)
//   parça: [model, [x, y, z], dönüş (dörtlü), [ölçek x, y, z]]; önü -z, yer y = 0. t: düşmanın kendi saati
import * as M from './math.js';
// en: yarı genişlik, boy, hiz (m/s), diken: ezilmez, ucar, sicra: zıplayarak ilerler { bekle, sure, boy }
export const DUSMAN = {
  bocek: { en: .46, boy: .66, hiz: 1.5 }, kirpi: { en: .50, boy: .74, hiz: .9, diken: true }, ari: { en: .40, boy: .50, hiz: 1.9, ucar: true },
  salyangoz: { en: .48, boy: .84, hiz: .5 }, tirtil: { en: .58, boy: .50, hiz: 1.0 }, kutukcuk: { en: .38, boy: .78, hiz: 1.25 }, kurbaga: { en: .42, boy: .66, hiz: 2.7, sicra: { bekle: 1.05, sure: .55, boy: .75 } },
};
// zıplayan düşman havada mı (0: yerde, 0..1: sıçrayışın neresinde)
export const sicrayis = (d) => { const s = d.sicra; if (!s) return 0; const T = s.bekle + s.sure, u = ((d.ph % T) + T) % T; return u < s.bekle ? 0 : (u - s.bekle) / s.sure; };
const D = [0, 0, 0, 1], X = (a) => M.qaxis([1, 0, 0], a), Z = (a) => M.qaxis([0, 0, 1], a), sin = Math.sin;
const iki = (f) => [f(1), f(-1)];
export const DUSMAN_CIZ = {
  bocek: (t) => { const b = Math.abs(sin(t * 13)) * .02; return [['bocek', [0, b, 0], Z(sin(t * 13) * .03)], ...iki((s) => ['bocekbacak', [0, 0, 0], M.qmul(M.qyaw(s < 0 ? Math.PI : 0), M.qyaw(sin(t * 13) * .24))])]; },
  kirpi: (t) => [['kirpi', [0, Math.abs(sin(t * 7)) * .035, 0], Z(sin(t * 7) * .04)]],
  ari: (t) => [['ari', [0, 0, 0], X(-.12 + sin(t * 3) * .08)], ...iki((s) => ['kanat', [s * .08, .17, .06], M.qmul(M.qyaw(s < 0 ? Math.PI : 0), Z(.35 + sin(t * 90) * .75)), [1.05, 1.05, 1.05]])],
  salyangoz: (t) => { const u = sin(t * 3.4); return [['salyangoz', [0, 0, 0], D, [1 - u * .03, 1 - u * .04, 1 + u * .08]], ['kabuk', [0, u * .015, u * .03], M.qmul(X(u * .06), Z(sin(t * 1.7) * .05))]]; },
  tirtil: (t) => { const dal = (i) => Math.max(0, sin(t * 7 - i * 1.15)) * .11, bz = (i) => -.44 + i * .275 + sin(t * 7 - i * 1.15 + 1.2) * .035, P = [['tirtil', [0, .06 + dal(0) * .6, bz(0)], X(sin(t * 7) * .06)]]; for (let i = 1; i < 5; i++) { const s = 1.02 - i * .055; P.push(['tirtilbogum', [0, dal(i), bz(i)], X((dal(i + .4) - dal(i - .4)) * -1.6), [s, s, s]]); } return P; },
  kutukcuk: (t) => { const u = t * 9, r = sin(u) * .11; return [['kutukcuk', [0, Math.abs(sin(u)) * .045, 0], M.qmul(Z(r), X(.05))], ...iki((s) => ['kutukayak', [s * .15, Math.max(0, sin(u) * s) * .10, -Math.cos(u) * s * .11], X(Math.max(0, sin(u) * s) * .35)])]; },
  kurbaga: (t, d) => { const h = sicrayis(d); if (h) return [['kurbagaz', [0, .03, 0], X((.5 - h) * .9), [.98, .98, 1.04]]]; const s = d.sicra, T = s.bekle + s.sure, u = ((d.ph % T) + T) % T, c = Math.max(0, (u - s.bekle + .22) / .22), i = Math.max(0, 1 - u / .16), k = 1 - .20 * c - .22 * i + sin(t * 5) * .014; return [['kurbaga', [0, 0, 0], D, [2 - k, k, 2 - k]]]; },
};
// düşmanın bütün parçaları için model matrisi: ciz(ad, matris); yass: ezilme (1: normal)
export function dusmanCiz(d, p, Q, boy, yass, ciz) { for (const [ad, o, r = D, s = [1, 1, 1]] of (DUSMAN_CIZ[d.tur] || ((t) => [[d.tur, [0, 0, 0]]]))(d.ph, d)) { const m = M.trs(M.add(p, M.qrot(Q, [o[0] * boy, o[1] * boy * yass, o[2] * boy])), M.qmul(Q, r), boy); for (let i = 0; i < 3; i++) { m[i] *= s[0]; m[4 + i] *= s[1]; m[8 + i] *= s[2]; } if (yass !== 1) for (const i of [1, 5, 9]) m[i] *= yass; ciz(ad, m); } }
