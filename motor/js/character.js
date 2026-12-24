// Yürüyen/zıplayan karakter (platform, FPS, düşmanlar). Silindir gövde: arazi, köprü, kaya, kutu ve hareketli tablalarla çalışır.
import * as M from './math.js'; const { clamp } = M;
export const WALKER = { r: .4, h: 1.5, speed: 6, run: 1.6, accel: 60, air: 22, gravity: 26, jump: 9.5, jumps: 1, mass: 60, step: .38, slope: .62, coyote: .1, buffer: .12, cut: .45 };
// noktanın engelin ayak izine göre itme vektörü: içerideyse/çok yakınsa {nx, nz, pen}
export function pushOut(o, x, z, r) {
  if (o.r) { const dx = x - o.x, dz = z - o.z, d = Math.hypot(dx, dz) || .001; return d < o.r + r ? { nx: dx / d, nz: dz / d, pen: o.r + r - d } : null; }
  const s = Math.sin(o.yaw || 0), k = Math.cos(o.yaw || 0), dx = x - o.x, dy = -(z - o.z), lx = dx * k + dy * s, ly = -dx * s + dy * k, qx = clamp(lx, -o.hx, o.hx), qy = clamp(ly, -o.hz, o.hz); let ex = lx - qx, ey = ly - qy, d = Math.hypot(ex, ey), pen = r - d; if (pen <= 0) return null;
  if (d < 1e-4) { const ax = o.hx - Math.abs(lx), ay = o.hz - Math.abs(ly); if (ax < ay) { ex = Math.sign(lx) || 1; ey = 0; pen = ax + r; } else { ex = 0; ey = Math.sign(ly) || 1; pen = ay + r; } d = 1; } ex /= d; ey /= d; return { nx: ex * k - ey * s, nz: -(ex * s + ey * k), pen };
}
// tek hatta yürüyen (2.5B) karakter için itme: yalnız x boyunca, geldiği yana
function laneOut(o, x, z, r, xo) { const n = xo < o.x ? -1 : 1; let a = 0, b = r + Math.hypot(o.hx || o.r, o.hz || 0) * 2 + .1; for (let i = 0; i < 12; i++) { const m = (a + b) / 2; if (pushOut(o, x + n * m, z, r)) a = m; else b = m; } return { nx: n, nz: 0, pen: b }; }
export class Character {
  constructor(world, spec = {}) { this.world = world; this.s = { ...WALKER, ...spec }; this.reset([0, 0, 0]); }
  reset(p, yaw = 0) { this.p = [...p]; this.v = [0, 0, 0]; this.yaw = yaw; this.on = false; this.base = null; this.ct = this.jb = 0; this.nj = 0; this.landed = 0; this.surf = 1; this.prev = { p: [...p], q: [0, 0, 0, 1] }; }
  get q() { return M.qaxis([0, 1, 0], this.yaw); } fwd() { return [-Math.sin(this.yaw), 0, -Math.cos(this.yaw)]; } speed() { return Math.hypot(this.v[0], this.v[2]); }
  impulse(v) { this.v = M.add(this.v, v); if (v[1] > 0) { this.on = false; this.ct = 0; } }
  // i: {x, z} dünya düzleminde istenen yön (boyu 0..1), run, jump (basılı mı); face: yönü elle ver (FPS)
  step(i, dt) {
    const s = this.s, W = this.world; this.prev = { p: this.p, q: this.q }; this.landed = 0; let [x, y, z] = this.p, [vx, vy, vz] = this.v;
    if (this.base?.vel) { const b = this.base.vel; x += b[0] * dt; z += b[2] * dt; y += b[1] * dt; } // hareketli tabla taşır
    const ix = i.x || 0, iz = i.z || 0, l = Math.hypot(ix, iz), m = Math.min(l, 1) * s.speed * (i.run ? s.run : 1) * (this.wade > .3 ? .55 : 1), tx = l > .01 ? ix / l * m : 0, tz = l > .01 ? iz / l * m : 0, ac = (this.on ? s.accel : s.air) * dt, dx = tx - vx, dz = tz - vz, dl = Math.hypot(dx, dz), k = dl > ac ? ac / dl : 1; if (this.on || l > .01) { vx += dx * k; vz += dz * k; }
    this.ct = this.on ? s.coyote : Math.max(0, this.ct - dt); if (this.on) this.nj = 0; this.jb = i.jump && !this.held ? s.buffer : Math.max(0, this.jb - dt); if (!i.jump && this.held && vy > 0 && !this.on) vy *= s.cut; this.held = !!i.jump; this.jumped = false;
    if (this.jb > 0 && (this.ct > 0 || (this.nj > 0 && this.nj < s.jumps))) { vy = s.jump; this.jb = this.ct = 0; this.nj++; this.on = false; this.jumped = true; }
    vy -= s.gravity * dt; const vy0 = vy, y0 = y, L = s.lane, xo = x; if (L !== undefined) { z = L; vz = 0; } x += vx * dt; z += vz * dt; y += vy * dt;
    // yan çarpışma ve tavan
    const lim = W.S / 2 - s.r - .1; x = clamp(x, -lim, lim); z = clamp(z, -lim, lim); let base = null, gy = -1e9; const foot = Math.max(y, y0);
    for (const o of W.near(x, z, s.r + .6)) { if (o.bump) continue; const top = o.y1; let r = pushOut(o, x, z, s.r); if (!r) continue; if (foot + (this.on ? s.step : .12) >= top) { if (pushOut(o, x, z, s.r * .55) && top > gy && top <= foot + s.step) { gy = top; base = o; } continue; } if (y + s.h <= o.y0 + .02) continue; if (vy > 0 && y0 + s.h <= o.y0 + .08 && pushOut(o, x, z, s.r * .5)) { y = o.y0 - s.h; vy = 0; continue; } if (L !== undefined) r = laneOut(o, x, z, s.r, xo); x += r.nx * r.pen; z += r.nz * r.pen; const vn = vx * r.nx + vz * r.nz; if (vn < 0) { const B = o.body, k = B?.im ? s.mass / (s.mass + B.mass) : 0; if (k) B.impulse([r.nx * vn * k * B.mass, 0, r.nz * vn * k * B.mass]); vx -= r.nx * vn * (1 - k * .9); vz -= r.nz * vn * (1 - k * .9); } }
    // zemin: arazi/köprü ya da basılan katı
    const g = W.ground(x, z, y + .5, this.g_ ??= {}); if (g.y >= gy) { gy = g.y; base = null; this.surf = g.t; if (this.on) { const e = .3, n = M.norm([W.height(x - e, z) - W.height(x + e, z), 2 * e, W.height(x, z - e) - W.height(x, z + e)]); if (n[1] < s.slope && g.t !== 4) { vx += n[0] * 30 * dt; vz += n[2] * 30 * dt; } } } else this.surf = 4;
    const was = this.on; this.on = false; if (y <= gy + .001 || (was && vy <= 0 && y - gy < s.step * .9)) { if (vy <= 0 || y < gy) { if (!was) this.landed = -vy0; y = gy; vy = 0; this.on = true; } } this.base = this.on ? base : null; const w = W.water(x, z); this.wade = Math.max(0, w - y); if (L !== undefined) { z = L; vz = 0; } this.p = [x, y, z]; this.v = [vx, vy, vz];
    if (i.face !== undefined) this.yaw = i.face; else if (l > .05) { let d = Math.atan2(-ix, -iz) - this.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); this.yaw += d * (1 - Math.exp(-dt * 14)); }
  }
}
// hareketli katı: world.dyn içine girer; path(t) -> [x, y, z] üst yüz merkezi
export class Mover { constructor(world, { hx, hz, r, h = .4, yaw = 0, path }) { Object.assign(this, { hx, hz, r, h, yaw, path }); this.set(path(0)); this.vel = [0, 0, 0]; world.dyn.push(this); } set(p) { this.p = p; this.x = p[0]; this.z = p[2]; this.y1 = p[1]; this.y0 = p[1] - this.h; } step(t, dt) { const a = this.path(t), b = this.path(t + dt); this.set(a); this.vel = M.mul(M.sub(b, a), 1 / dt); } }
