// Işın sorguları: arazi, katılar ve hedefler. Nişan alma, görüş hattı ve yerleştirme için.
import * as M from './math.js';
function solid(o, p, d) { // {t, n} | null
  let t0 = 0, t1 = 1e9, n = [0, 0, 0]; const slab = (a, b, lo, hi, nn) => { if (Math.abs(b) < 1e-9) return a >= lo && a <= hi; let q = (lo - a) / b, r = (hi - a) / b, s = -1; if (q > r) { [q, r] = [r, q]; s = 1; } if (q > t0) { t0 = q; n = nn.map((v) => v * s); } t1 = Math.min(t1, r); return t0 <= t1; };
  if (!slab(p[1], d[1], o.y0, o.y1, [0, 1, 0])) return null; const x = p[0] - o.x, z = p[2] - o.z;
  if (o.r) { const a = d[0] ** 2 + d[2] ** 2, b = x * d[0] + z * d[2], c = x * x + z * z - o.r * o.r; if (a < 1e-9) return c < 0 ? { t: t0, n } : null; const D = b * b - a * c; if (D < 0) return null; const q = (-b - Math.sqrt(D)) / a, r = (-b + Math.sqrt(D)) / a; if (q > t0) { t0 = q; n = M.norm([x + d[0] * q, 0, z + d[2] * q]); } return t0 <= Math.min(t1, r) ? { t: t0, n } : null; }
  const s = Math.sin(o.yaw || 0), k = Math.cos(o.yaw || 0), L = (a, b) => [a * k - b * s, -a * s - b * k], a = L(x, z), b = L(d[0], d[2]); return slab(a[0], b[0], -o.hx, o.hx, [k, 0, -s]) && slab(a[1], b[1], -o.hz, o.hz, [-s, 0, -k]) ? { t: t0, n } : null;
}
// targets: {p, r, h} (ayak noktası, yarıçap, boy). Dönen: {t, p, n, target, solid} | null
export function raycast(world, p, d, max = 100, targets = []) {
  let best = { t: max }; const at = (t) => M.mad(p, d, t);
  for (const q of targets) { const h = solid({ x: q.p[0], z: q.p[2], r: q.r, y0: q.p[1], y1: q.p[1] + q.h }, p, d); if (h && h.t < best.t) best = { ...h, target: q }; }
  const seen = new Set(); for (let t = 0; t < best.t; t += 3.5) { const a = at(t); for (const o of world.near(a[0], a[2], 3)) { if (seen.has(o) || o.bump) continue; seen.add(o); const h = solid(o, p, d); if (h && h.t < best.t) best = { ...h, solid: o }; } }
  let a = 0; for (let t = .2; t < best.t; t += Math.max(.15, t * .02)) { const q = at(t); if (Math.abs(q[0]) > world.S / 2 || Math.abs(q[2]) > world.S / 2) break; if (q[1] < world.top(q[0], q[2]) && q[1] > world.height(q[0], q[2]) - 1.5) { let b = t; for (let i = 0; i < 8; i++) { const m = (a + b) / 2, r = at(m); if (r[1] < world.top(r[0], r[2])) b = m; else a = m; } const r = at(b), e = .2; best = { t: b, n: M.norm([world.height(r[0] - e, r[2]) - world.height(r[0] + e, r[2]), 2 * e, world.height(r[0], r[2] - e) - world.height(r[0], r[2] + e)]) }; break; } a = t; }
  return best.n ? { ...best, p: at(best.t) } : null;
}
export const visible = (world, a, b) => { const d = M.sub(b, a), l = M.len(d); const h = raycast(world, a, M.mul(d, 1 / l), l); return !h || h.t > l - .3; };
