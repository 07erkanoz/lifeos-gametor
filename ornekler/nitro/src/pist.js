// Şehir içi pist: köşeleri yuvarlatılmış kapalı ana cadde + arkasındaki mahalleler. [x, z, yarıçap]
import { SehirPlani } from 'gametor';
export const KOSE = [[-250, 170, 60], [250, 170, 75], [250, 10, 34], [110, 10, 34], [110, -150, 60], [-90, -150, 46], [-90, -40, 40], [-250, -40, 50]];
// 3 m aralıklı orta çizgi; başlangıç ilk düzlüğün ortasında
export function cizgi(K = KOSE, ara = 3) {
  const n = K.length, P = [], b = [(K[0][0] + K[1][0]) / 2, (K[0][1] + K[1][1]) / 2], N = (a, c) => { const x = c[0] - a[0], z = c[1] - a[1], l = Math.hypot(x, z); return [x / l, z / l]; }, U = [b]; for (let q = 1; q <= n; q++) { const i = q % n, k = K[i], u = N(k, K[(i + n - 1) % n]), v = N(k, K[(i + 1) % n]), a = Math.acos(u[0] * v[0] + u[1] * v[1]), t = k[2] / Math.tan(a / 2), A = [k[0] + u[0] * t, k[1] + u[1] * t], m = N([0, 0], [u[0] + v[0], u[1] + v[1]]), c = [k[0] + m[0] * k[2] / Math.sin(a / 2), k[1] + m[1] * k[2] / Math.sin(a / 2)], a0 = Math.atan2(A[1] - c[1], A[0] - c[0]), B = [k[0] + v[0] * t, k[1] + v[1] * t]; let d = Math.atan2(B[1] - c[1], B[0] - c[0]) - a0; d = Math.atan2(Math.sin(d), Math.cos(d)); const s = Math.ceil(Math.abs(d) * k[2] / ara); for (let j = 0; j <= s; j++) U.push([c[0] + Math.cos(a0 + d * j / s) * k[2], c[1] + Math.sin(a0 + d * j / s) * k[2]]); }
  for (let i = 0; i < U.length; i++) { const a = U[i], c = U[(i + 1) % U.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]), s = Math.max(1, Math.round(l / ara)); for (let j = 0; j < s; j++) P.push([a[0] + (c[0] - a[0]) * j / s, a[1] + (c[1] - a[1]) * j / s]); } return P;
}
export function sehir() {
  const p = new SehirPlani({ tohum: 19 }), Y = cizgi(); p.kesit('pist', { serit: 2, en: 4.3, kaldirim: 4, hiz: 17, isik: true, kose: 7 }).kesit('ara', { serit: 1, en: 3.4, park: 2.2, kaldirim: 2.8, hiz: 9 });
  p.yol('pist', [...Y, Y[0]], { kivrim: false }); const a = (...P) => p.yol('ara', P, { kivrim: false });
  a([-170, 170], [-170, -40]); a([10, 170], [10, -150]); a([130, 170], [130, 10]); a([-250, 70], [250, 70]); a([-90, -40], [110, -40]);
  a([-320, 240], [320, 240], [320, -60], [180, -60], [180, -220], [-160, -220], [-160, -110], [-320, -110], [-320, 240]); a([-120, 170], [-120, 240]); a([70, 170], [70, 240]); a([250, 100], [320, 100]); a([110, -90], [180, -90]); a([0, -150], [0, -220]); a([-250, 40], [-320, 40]); a([-200, -40], [-200, -110]);
  return p.kur();
}
