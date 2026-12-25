// Araç fiziği (ölçüleri `spec` ile değişir): 6 serbestlik dereceli gövde, ışın süspansiyonlu 4 teker, sürtünme çemberli lastik modeli, yük etkisi
import * as M from './math.js'; const { clamp } = M;
export const G = 9.81, DT = 1 / 120;
// Varsayılan araç: küçük 4x4 kamyon. Oyun `new Vehicle(world, { mass: 700, ... })` ile yalnız değişenleri verir.
export const TRUCK = {
  mass: 900, WB: .86, TR: .60, R: .36, rest: .30,            // kütle, yarı dingil arası, yarı iz, tekerlek yarıçapı, yay boyu
  cg: [.52, .02], cgLoad: [1.0, .72],                        // ağırlık merkezi (yükseklik, geri): boş ve yükün kendisi
  power: 15500, force: [9200, 4300], vmax: 11.8, reverse: [3800, 4.6], // güç, çekiş (kalkış, seyir), en yüksek hız, geri
  steer: [.62, .17], drive: [.2, .3], brake: 8.6,            // direksiyon açısı (duran, hızlı), ön/arka çekiş payı, fren
  body: [[-.6, .34, -1.3], [.6, .34, -1.3], [-.6, .45, 1.35], [.6, .45, 1.35], [-.5, 1.7, .0], [.5, 1.7, 0], [-.7, 1.1, 1.3], [.7, 1.1, 1.3]], // gövde değme noktaları
  circles: [-.86, 0, .86], cr: .66,                          // engel çarpışma daireleri (z) ve yarıçapı
};
export class Vehicle {
  constructor(world, spec = {}) { const s = this.s = { ...TRUCK, ...spec }, { TR, WB } = s; this.world = world; this.wheels = [[-TR, -WB], [TR, -WB], [-TR, WB], [TR, WB]].map(([x, z], i) => ({ x, z, front: z < 0, c: .1, pc: .1, w: 0, rot: 0, on: false, surf: 1, slip: 0, wy: 0, cp: [0, 0, 0] })); this.steer = 0; this.R = s.R; this.cargo = 0; this.wet = 0; this.reset([0, 5, 0], 0); }
  // yerel eksen: -z ileri, +y yukarı; gövde orijini zemin hizasındaki model orijini
  reset(p, yaw) { this.p = [...p]; this.q = M.qaxis([0, 1, 0], yaw); this.v = [0, 0, 0]; this.w = [0, 0, 0]; this.steer = 0; this.imp = 0; this.water = 0; this.flip = 0; this.prev = { p: [...p], q: [...this.q] }; this.acc = [0, 0, 0]; for (const w of this.wheels) { w.w = 0; w.pc = w.c = .1; } }
  get mass() { return this.s.mass + this.cargo; }
  cg() { const k = this.cargo / this.mass; const [h, b] = this.s.cg, [H, B] = this.s.cgLoad; return [0, h + (H - h) * k, b + (B - b) * k]; } // yük arttıkça ağırlık merkezi yükselir ve arkaya kayar
  speed() { return M.dot(this.v, this.fwd()); } fwd() { return M.qrot(this.q, [0, 0, -1]); } up() { return M.qrot(this.q, [0, 1, 0]); }
  step(inp) {
    const { mass: MASS, R, rest: REST, power: Pw, force, vmax, reverse, steer, drive, brake } = this.s, MNT = R, SURF = this.world.surf;
    this.prev = { p: this.p, q: this.q }; const m = this.mass, W = this.world, q = this.q, up = this.up(), cgL = this.cg(), cg = M.add(this.p, M.qrot(q, cgL)); const [ix, iy, iz] = this.s.atalet || [.62, .66, .30], I = [m * ix, m * iy, m * iz]; let F = [0, -m * G, 0], Tq = [0, 0, 0]; const vF = this.speed(), av = Math.abs(vF);
    const at = (f, pt) => { F = M.add(F, f); Tq = M.add(Tq, M.cross(M.sub(pt, cg), f)); }, vel = (pt) => M.add(this.v, M.cross(this.w, M.sub(pt, cg)));
    // hıza duyarlı direksiyon
    const mx = av > 13 && steer[2] ? M.lerp(steer[1], steer[2], clamp((av - 13) / 20, 0, 1)) : M.lerp(steer[0], steer[1], clamp(av / 13, 0, 1)), tgt = inp.steer * mx, rate = (Math.abs(tgt) < Math.abs(this.steer) ? 4.2 : 2.6) * DT; this.steer += clamp(tgt - this.steer, -rate, rate);
    let thr = inp.gas, brk = inp.brake, rev = 0; if (inp.brake > .05 && vF < .6 && inp.gas < .05) { rev = inp.brake; brk = 0; } if (inp.gas > .05 && vF < -.6) { brk = inp.gas; thr = 0; }
    const Fd = thr ? thr * Math.min(M.lerp(force[0], force[1], M.sstep(1.2, 4.5, av)), Pw / Math.max(av, 2.2)) * clamp((vmax - vF) / 2.2, 0, 1) : rev ? -rev * reverse[0] * clamp((reverse[1] + vF) / 1.5, 0, 1) : 0; this.thr = thr || rev;
    let water = 0, on = 0; const kS = MASS * G / 4 / .085, cS = 2 * .42 * Math.sqrt(kS * MASS / 4), g = this._g ??= {}; const roll = []; let bumpA = 0;
    for (const w of this.wheels) {
      const mp = M.add(this.p, M.qrot(q, [w.x, MNT + REST, w.z])), yHub = mp[1]; W.ground(mp[0], mp[2], this.p[1] + .3, g); const S = SURF[g.t]; w.surf = g.t; const nb = S.bump * clamp(av / 5, 0, 1); let gy = g.y - S.sink; if (nb) { const a = mp[0] * 5.1, b = mp[2] * 5.7; gy += nb * (Math.sin(a + Math.sin(b * 1.3) * 1.7) * Math.sin(b * 1.1) + .5 * Math.sin(a * 2.7 + b * 2.1)); }
      const L = (yHub - gy) / Math.max(up[1], .3) - R; w.pc = w.c; w.c = clamp(REST + .085 - L + .0, -.02, .34); w.on = L < REST + .085 && up[1] > .1; const cx = w.on ? Math.max(w.c, 0) : 0; w.wy = MNT + REST - Math.min(L, REST + .085); if (!w.on) { w.w = M.lerp(w.w, Fd ? Math.sign(Fd) * 28 : 0, .02); w.slip = 0; w.rot += w.w * DT; continue; } on++;
      const e = .25, gy_ = g.y, yr = this.p[1] + .3, h = (a, b) => clamp(W.ground(mp[0] + a, mp[2] + b, yr, g).y, gy_ - .16, gy_ + .16), nn = M.norm([h(-e, 0) - h(e, 0), 2 * e, h(0, -e) - h(0, e)]); const cp = [mp[0], gy_, mp[2]]; w.cp = cp;
      let N = kS * cx + cS * (w.c - w.pc) / DT * (w.c > w.pc ? .8 : 1.25); if (w.c > .22) N += (w.c - .22) * kS * 5; N = clamp(N, 0, m * G * 2.2); w.N = N; roll.push(w);
      const v = vel(cp), st = w.front ? this.steer : 0, f0 = M.qrot(q, [-Math.sin(st), 0, -Math.cos(st)]), fd = M.norm(M.mad(f0, nn, -M.dot(f0, nn))), sd = M.cross(fd, nn), vx = M.dot(v, fd), vy = M.dot(v, sd); const wd = W.water(mp[0], mp[2]) - gy_, dep = w.surf === 4 ? 0 : clamp(wd, 0, 1.2); water = Math.max(water, dep);
      const mu = S.mu * M.lerp(1, S.wet, this.wet) * (dep > .03 ? .82 : 1); const load = N * (1 - .10 * clamp(N / (m * G / 4) - 1, -1, 1.5)), Fmax = mu * load;
      // boyuna istek: çekiş (arka ağırlıklı 4x4), fren, yuvarlanma direnci
      let fx = Fd * (w.front ? drive[0] : drive[1]) - vx * N * .002; const rr = (S.roll + dep * .12) * N; const bf = (brk * (w.front ? .30 : .20) * m * brake + (Fd ? 0 : m * .16)) + rr; const stop = Math.abs(vx) * m / 4 / DT * .7; fx -= Math.sign(vx) * Math.min(bf, stop);
      // yanal: kayma açısı eğrisi, tepe ~8°, sonrası %78'e düşer
      const al = Math.atan2(Math.abs(vy), Math.abs(vx) + .6), pk = .15, cv = al < pk ? Math.sin(al / pk * 1.5708) : 1 - .22 * M.sstep(pk, pk * 4, al); let fy = -Math.sign(vy) * Math.min(Math.abs(vy) * m / 4 / DT * .45, Fmax * cv);
      const t = Math.hypot(fx, fy), k = t > Fmax ? Fmax / t : 1; const over = Math.max(0, Math.abs(fx) - Math.sqrt(Math.max(Fmax * Fmax - fy * fy, 0))) / (Fmax + 1); w.slip = M.lerp(w.slip, clamp(over * 1.6 + (al > pk * 1.4 && av > 2.5 ? (al - pk) * 2 : 0), 0, 1), .15); fx *= k; fy *= k; const wt = vx / R + (Fd && over > 0 ? Math.sign(Fd) * over * 16 : 0) * 1; w.w = brk > .6 && over > .2 ? w.w * .8 : M.lerp(w.w, wt, .3); w.rot += w.w * DT; w.vy = vy;
      at(M.add(M.mul(nn, N), M.add(M.mul(fd, fx), M.mul(sd, fy))), M.mad(cp, up, .12));
    }
    for (const [a, b] of [[0, 1], [2, 3]]) { const A = this.wheels[a], B = this.wheels[b]; if (A.on && B.on) { const f = (A.c - B.c) * kS * .55; at(M.mul(up, f), A.cp); at(M.mul(up, -f), B.cp); } }
    // hava + su direnci
    const sp = M.len(this.v); F = M.mad(F, this.v, -(1.1 * sp + (water > .1 ? water * m * 1.7 : 0))); this.water = water; this.on = on;
    // gövde-zemin teması (devrilme, dip vurma)
    for (const [x, y, z] of this.s.body) { const pt = M.add(this.p, M.qrot(q, [x, y, z])); W.ground(pt[0], pt[2], this.p[1] + .3, g); const d = g.y - pt[1]; if (d > 0) { const v = vel(pt), N = clamp(d * m * 170 - v[1] * m * 3.2, 0, m * 60); if (v[1] < -1.5) this.imp = Math.max(this.imp, -v[1] * .8); const vt = [v[0], 0, v[2]], l = M.len(vt); at(M.add([0, N, 0], M.mul(vt, -Math.min(.5 * N / Math.max(l, .1), m * 4))), pt); } }
    const v0 = this.v; this.v = M.mad(this.v, F, DT / m); const tl = M.qinvrot(q, Tq), wl = M.qinvrot(q, this.w), cr = M.cross(wl, [wl[0] * I[0], wl[1] * I[1], wl[2] * I[2]]); let nw = [0, 1, 2].map((i) => wl[i] + (tl[i] - cr[i]) / I[i] * DT); const dmp = on ? .9965 : .999; nw = [nw[0] * dmp, nw[1] * (on ? .994 : .999), nw[2] * dmp]; this.w = M.qrot(q, nw);
    this.collide(cgL); const ws = M.len(this.w); if (ws > 7) this.w = M.mul(this.w, 7 / ws);
    const ncg = M.mad(cg, this.v, DT); const dq = M.len(this.w) > 1e-6 ? M.qaxis(M.norm(this.w), M.len(this.w) * DT) : [0, 0, 0, 1]; this.q = M.qnorm(M.qmul(dq, q)); this.p = M.sub(ncg, M.qrot(this.q, cgL)); this.acc = M.mul(M.sub(this.v, v0), 1 / DT);
    if (on === 4 && av < .12 && !Fd && M.len(this.w) < .1) { this.v = [this.v[0] * .8, this.v[1], this.v[2] * .8]; }
    this.flip = this.up()[1] < .35 && sp < 1.5 ? this.flip + DT : 0; if (!Number.isFinite(this.p[0] + this.p[1])) this.reset([0, 8, 0], 0);
  }
  collide(cgL) { // yatay düzlemde üç daireyle engellere karşı itme + dürtü
    const W = this.world, r = this.s.cr, m = this.mass, B = W.S / 2 - .7;
    for (const z of this.s.circles) {
      let c = M.add(this.p, M.qrot(this.q, [0, .6, z])); const hit = (nx, nz, pen, B) => { if (B?.im) { const u = this.v[0] * nx + this.v[2] * nz, k = m / (m + B.mass); if (u < 0) B.impulse([nx * u * k * B.mass, B.mass * .15, nz * u * k * B.mass], [B.p[0], c[1], B.p[2]]); this.v = [this.v[0] - nx * Math.min(u, 0) * (1 - k), this.v[1], this.v[2] - nz * Math.min(u, 0) * (1 - k)]; return; } this.p = [this.p[0] + nx * pen, this.p[1], this.p[2] + nz * pen]; const cg = M.add(this.p, M.qrot(this.q, cgL)), rr = [c[0] - nx * r - cg[0], 0, c[2] - nz * r - cg[2]], v = M.add(this.v, M.cross(this.w, rr)), vn = v[0] * nx + v[2] * nz; if (vn < 0) { const rn = rr[2] * nx - rr[0] * nz, j = -(1.18) * vn / (1 / m + rn * rn / (m * (this.s.atalet?.[1] ?? .66))); this.v = [this.v[0] + nx * j / m, this.v[1], this.v[2] + nz * j / m]; this.w = [this.w[0], this.w[1] + rn * j / (m * (this.s.atalet?.[1] ?? .66)), this.w[2]]; const tx = -nz, tz = nx, vt = v[0] * tx + v[2] * tz; this.v = [this.v[0] - tx * vt * .04, this.v[1], this.v[2] - tz * vt * .04]; if (-vn > .7) this.imp = Math.max(this.imp, -vn); } c = M.add(this.p, M.qrot(this.q, [0, .6, z])); };
      for (const o of W.near(c[0], c[2], 2)) { if (o.bump || c[1] > o.y1 + .2 || c[1] < o.y0) continue; if (o.r) { const dx = c[0] - o.x, dz = c[2] - o.z, d = Math.hypot(dx, dz) || .01; if (d < o.r + r) hit(dx / d, dz / d, o.r + r - d, o.body); } else { const s = Math.sin(o.yaw), k = Math.cos(o.yaw), dx = c[0] - o.x, dy = -(c[2] - o.z), lx = dx * k + dy * s, ly = -dx * s + dy * k, qx = clamp(lx, -o.hx, o.hx), qy = clamp(ly, -o.hz, o.hz); let ex = lx - qx, ey = ly - qy, d = Math.hypot(ex, ey); if (d < r) { let pen = r - d; if (d < 1e-4) { const ax = o.hx - Math.abs(lx), ay = o.hz - Math.abs(ly); if (ax < ay) { ex = Math.sign(lx); ey = 0; pen = ax + r; } else { ex = 0; ey = Math.sign(ly); pen = ay + r; } d = 1; } ex /= d; ey /= d; hit(ex * k - ey * s, -(ex * s + ey * k), pen, o.body); } } }
      const br = W.bridgeAt(c[0], c[2]); if (br && c[1] > br.y - .3 && Math.abs(br.a) < 5.1) { const lim = 1.72 - r + .12, o = Math.abs(br.p) - lim; if (o > 0) { const s = -Math.sign(br.p); hit(br.b.c * s, -br.b.s * s, o); } }
      if (Math.abs(c[0]) > B) hit(-Math.sign(c[0]), 0, Math.abs(c[0]) - B); if (Math.abs(c[2]) > B) hit(0, -Math.sign(c[2]), Math.abs(c[2]) - B);
    }
  }
}
