// Takip kamerası: yumuşak yön, zemine/engele girmeme, hafif sarsıntı, odak uzaklığı ve menü turu
import * as M from './math.js'; const { clamp } = M;
export const CHASE = { back: 8, backV: .16, up: 3.5, upTall: .8, look: 6.2, lookV: .2, aim: .95, focusY: .7, fov: .6, fovH: .36, turn: 2.1, vmax: 13 };
export class ChaseCamera {
  constructor(opt = {}) { this.o = { ...CHASE, ...opt }; this.p = [0, 10, 10]; this.t = [0, 0, 0]; this.sh = 0; this.f = 9; this.yaw = 0; this.snap = true; this.off = [0, 0, 0]; }
  shake(v) { this.sh = Math.min(1, this.sh + v); }
  // h: {p, fwd, speed, bump}; orbit: menüdeki gibi çevresinde dön
  update(dt, h, world, { time, asp, orbit = false, wide = true }) {
    const o = this.o, sp = h.speed, p = h.p, yaw = Math.atan2(-h.fwd[0], -h.fwd[2]); let dy = yaw - this.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); this.yaw += this.snap ? dy : dy * (1 - Math.exp(-dt * (o.turn + Math.min(Math.abs(sp), 8) * .16)));
    this.fov = asp > 1.25 ? o.fov : Math.min(1.15, 2 * Math.atan(Math.tan(o.fovH) / asp * .92)); const k = asp > 1.25 ? 1 : 1.05, back = (o.back + clamp(Math.abs(sp), 0, o.vmax) * o.backV) * k, hh = (o.up + (asp < 1 ? o.upTall : 0)) * k; const d = [-Math.sin(this.yaw), 0, -Math.cos(this.yaw)]; let e = M.mad(p, d, -back); if (orbit) { const a = time * .05 + 1; e = [p[0] + Math.sin(a) * 9.5, p[1] + 3.6, p[2] + Math.cos(a) * 9.5]; }
    let gy = -99; for (const t of [0, .25, .5]) gy = Math.max(gy, world.height(M.lerp(e[0], p[0], t), M.lerp(e[2], p[2], t)) - t * 1.5); e[1] = Math.max(p[1] + hh, gy + 2.0); let push = 0; for (const q of world.near(e[0], e[2], 1.2)) if (!q.bump && q.y1 > e[1] - .5 && q.y1 - q.y0 > 3 && (q.r ? Math.hypot(e[0] - q.x, e[2] - q.z) < q.r + .9 : Math.hypot(e[0] - q.x, e[2] - q.z) < Math.hypot(q.hx, q.hz))) push = Math.max(push, 2.6); this.push = M.lerp(this.push || 0, push, 1 - Math.exp(-dt * 3)); e = M.mad(e, d, this.push); e[1] += this.push * .6;
    const t = orbit ? M.add(p, M.mul(M.norm(M.cross([0, 1, 0], M.sub(p, e))), wide ? (asp > 1.2 ? 2.6 : 1.9) : 0)) : M.mad([p[0], p[1] + o.aim, p[2]], d, o.look + clamp(sp, -3, 12) * o.lookV); if (orbit) t[1] += asp < 1 ? -1.4 : .5; const a = this.snap ? 1 : 1 - Math.exp(-dt * 6), b = this.snap ? 1 : 1 - Math.exp(-dt * 9); this.p = this.p.map((v, i) => M.lerp(v, e[i], i === 1 ? a * .6 + (this.snap ? .4 : 0) : a)); this.t = this.t.map((v, i) => M.lerp(v, t[i], b)); this.snap = false;
    this.sh = Math.max(0, this.sh - dt * 2.4 * Math.max(this.sh, .15)); const n = (s) => Math.sin(time * 23.1 * s + s * 9) * .6 + Math.sin(time * 37.7 * s + s * 4) * .4, am = orbit ? 0 : .004 + this.sh * .085 + clamp(Math.abs(sp) / 13, 0, 1) * (h.bump || 0) * .8; this.off = [n(1) * am, n(1.21) * am, n(.87) * am]; this.f = M.lerp(this.f, M.len(M.sub([p[0], p[1] + o.focusY, p[2]], this.p)), 1 - Math.exp(-dt * 7));
  }
  scene() { return { eye: M.add(this.p, this.off), target: M.add(this.t, this.off), fov: this.fov, focus: this.f }; }
}
// Serbest üçüncü şahıs: sürükleyince döner, yürürken yavaşça arkaya geçer (platform oyunları)
export class OrbitCamera {
  constructor({ dist = 8.5, pitch = .42, aim = 1.1, fov = .72, sens = .0045, takip = .9, min = .08 } = {}) { Object.assign(this, { dist, pitch, aim, fovY: fov, sens, takip, min }); this.yaw = 0; this.free = 0; this.snap = true; this.t = [0, 0, 0]; }
  look(dx, dy) { if (dx || dy) { this.free = 1.5; this.yaw -= dx * this.sens; this.pitch = clamp(this.pitch + dy * this.sens, this.min, 1.2); } }
  // ekrandaki yönü (x sağ, y aşağı) dünya yönüne çevirir
  dir(x, y) { const s = Math.sin(this.yaw), c = Math.cos(this.yaw); return { x: x * c + y * s, z: -x * s + y * c }; }
  update(dt, h, world) { this.free = Math.max(0, this.free - dt); if (!this.free && h.speed > 1) { let d = h.yaw - this.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); if (Math.abs(d) < 2.4) this.yaw += d * (1 - Math.exp(-dt * this.takip)); } const k = this.snap ? 1 : 1 - Math.exp(-dt * 12), ky = this.snap ? 1 : 1 - Math.exp(-dt * 6); this.t = this.t.map((v, i) => M.lerp(v, h.p[i] + (i === 1 ? this.aim : 0), i === 1 ? ky : k)); this.snap = false; const c = Math.cos(this.pitch), d = [Math.sin(this.yaw) * c, Math.sin(this.pitch), Math.cos(this.yaw) * c]; let L = this.dist; for (let i = 1; i <= 8; i++) { const q = M.mad(this.t, d, this.dist * i / 8); if (q[1] < world.height(q[0], q[2]) + (this.min < 0 ? .2 : .5) || duvar(world, q)) { L = this.dist * (i - 1) / 8 + .4; break; } } this.l = M.lerp(this.l ?? L, L, 1 - Math.exp(-dt * (L < (this.l ?? L) ? 20 : 4))); this.p = M.mad(this.t, d, this.l); this.p[1] = Math.max(this.p[1], world.height(this.p[0], this.p[2]) + .4); }
  scene() { const f = innerWidth > innerHeight ? this.fovY : Math.min(1.2, this.fovY * 1.35); return { eye: this.p, target: this.t, fov: f, focus: this.l, far: [18, .3] }; }
}
// kamera bir yapının içine girdi mi (araç ve alçak engeller sayılmaz)
function duvar(W, q) { if (!W.near) return false; for (const o of W.near(q[0], q[2], .3)) { if (o.arac || o.bump || !(o.y1 - o.y0 > 1.8) || q[1] > o.y1 + .1 || q[1] < o.y0 || (o.r && o.r < .35)) continue; const x = q[0] - o.x, z = q[2] - o.z; if (o.r) { if (Math.hypot(x, z) < o.r + .25) return true; continue; } const s = Math.sin(o.yaw || 0), c = Math.cos(o.yaw || 0); if (Math.abs(x * c - z * s) < o.hx + .3 && Math.abs(x * s + z * c) < o.hz + .3) return true; } return false; }
// 2.5B yandan bakış: oyun x boyunca bir hatta geçer, sahne 3B kalır. Hareket yönüne pay bırakır; yalnız basınca (ya da kenara yaklaşınca) yukarı izler.
export class SideCamera {
  constructor({ dist = 15, up = 2.6, aim = 1.6, fov = .5, lead = 2.2, min = -1e9, max = 1e9, tilt = 0 } = {}) { Object.assign(this, { dist, up, aim, fovY: fov, lead, min, max, tilt }); this.snap = true; this.t = [0, 0, 0]; this.ld = 0; this.yaw = 0; }
  dir(x) { return { x, z: 0 }; } look() {}
  update(dt, h, world) { const k = (a) => (this.snap ? 1 : 1 - Math.exp(-dt * a)), vx = h.vx ?? 0; this.ld = M.lerp(this.ld, clamp(vx / 4, -1, 1) * this.lead, k(1.6)); const y = h.p[1] + this.aim, dy = y - this.t[1], ky = h.on || this.snap ? k(5) : Math.abs(dy) > 2 ? k(4) : 0; this.t = [M.lerp(this.t[0], clamp(h.p[0] + this.ld, this.min, this.max), k(9)), M.lerp(this.t[1], y, ky), h.p[2]]; this.snap = false; const e = [this.t[0] + this.tilt, this.t[1] + this.up, this.t[2] + this.dist]; if (world) e[1] = Math.max(e[1], world.height(e[0], e[2]) + 1.2); this.p = e; this.l = M.len(M.sub(e, this.t)); }
  scene() { const dik = innerHeight > innerWidth; return { eye: this.p, target: this.t, fov: dik ? Math.min(1.1, this.fovY * 1.7) : this.fovY, focus: this.l, dofK: .35, far: [6, .5] }; }
}
// Birinci şahıs: bakış açıları, yürüyüş sallantısı, geri tepme
export class FirstPerson {
  constructor({ eye = 1.35, fov = 1.05, sens = .0042 } = {}) { this.eye = eye; this.fovY = fov; this.sens = sens; this.yaw = 0; this.pitch = 0; this.kick = 0; this.bob = 0; this.p = [0, 0, 0]; this.tp = [0, 0]; this.tg = [0, 0]; this.tb = 0; }
  // atışın bakışı itmesi (radyan: yukarı, sola): beşte ikisi anında, kalanı yumuşak; tetik durunca kendi geri iner
  tepme(y, x = 0) { this.tp[0] = Math.min(.3, this.tp[0] + y); this.tp[1] += x; this.tg[0] += y * .4; this.tg[1] += x * .4; this.tb = .08; }
  get by() { return this.yaw + this.tg[1]; } get bp() { return clamp(this.pitch + this.kick + this.tg[0], -1.45, 1.45); }
  look(dx, dy) { if (dy > 0 && this.tp[0] > 0) { const k = Math.min(this.tp[0], dy * this.sens); this.tp[0] -= k; this.tg[0] = Math.max(0, this.tg[0] - k); dy -= k / this.sens; } /* oyuncu nişanı elle indiriyorsa önce tepme harcanır */ this.yaw -= dx * this.sens; this.pitch = clamp(this.pitch - dy * this.sens, -1.4, 1.4); }
  dir() { const p = this.bp, y = this.by, c = Math.cos(p); return [-Math.sin(y) * c, Math.sin(p), -Math.cos(y) * c]; }
  update(dt, p, speed, on) { const a0 = 1 - Math.exp(-dt * 34), g0 = (this.tb -= dt) > 0 ? 1 : Math.exp(-dt * 7.2); for (const i of [0, 1]) { this.tp[i] *= g0; this.tg[i] = M.lerp(this.tg[i], this.tp[i], a0); } this.kick *= Math.exp(-dt * 11); this.bob += dt * speed * 1.7; const a = on ? Math.min(speed / 6, 1) * .045 : 0; this.sm = M.lerp(this.sm ?? p[1], p[1], 1 - Math.exp(-dt * 22)); this.p = [p[0] + Math.cos(this.yaw) * Math.sin(this.bob) * a, this.sm + this.eye + Math.abs(Math.cos(this.bob)) * a, p[2] - Math.sin(this.yaw) * Math.sin(this.bob) * a]; }
  // elde tutulan nesnenin matrisi: kamera uzayında [sağ, yukarı, ileri]
  hold([x, y, z], s = 1) { const d = this.dir(), q = M.qmul(M.qaxis([0, 1, 0], this.yaw), M.qaxis([1, 0, 0], this.pitch + this.kick * 2.2)), r = M.qrot(q, [1, 0, 0]), u = M.qrot(q, [0, 1, 0]); return M.trs(M.add(M.add(M.mad(this.p, d, z - this.kick * 1.2), M.mul(r, x + Math.sin(this.bob) * .008)), M.mul(u, y + Math.abs(Math.cos(this.bob)) * .008)), q, s); }
  scene() { const d = this.dir(); return { eye: this.p, target: M.add(this.p, d), fov: innerWidth > innerHeight ? this.fovY : Math.min(1.45, this.fovY * 1.25), focus: 6, dofK: 0, far: [999, 0] }; }
}
// uzaktaki bulanıklık seçenekleri (S.far): [ek net mesafe, çarpan]
export const BLUR = { kapali: { n: 'Kapalı', v: [999, 0] }, hafif: { n: 'Hafif', v: [16, .3] }, maket: { n: 'Maket', v: [0, 1] } };
