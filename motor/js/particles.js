// CPU parçacıkları: toz, su sıçraması, kıvılcım. Çizici S.parts / S.np alanlarından okur.
import * as M from './math.js';
export class Particles {
  constructor(max = 390) { this.max = max; this.l = []; this.buf = new Float32Array(400 * 12); }
  clear() { this.l.length = 0; this.izler = []; }
  // Tek karelik hız izi. Ömrü kare hızına bağlı parçacık yığılması yapmaz.
  iz(p, en, boy, renk) { (this.izler ??= []).push({ p, en, boy, renk }); }
  emit(p, v, s, c, life, g = 0, tur = 0) { if (this.l.length < this.max) this.l.push({ p, v, s, c, l: life, t: 0, g, tur, r: Math.random() * 6 }); }
  burst(p, n, speed, s, c, life = .6, g = 7) { for (let i = 0; i < n; i++) this.emit([...p], [(Math.random() - .5) * speed, speed * (.5 + Math.random() * .7), (Math.random() - .5) * speed], s, c, life, g); }
  step(dt, light = 1) { let n = 0; const P = this.l; for (let i = P.length - 1; i >= 0; i--) { const q = P[i]; q.t += dt; if (q.t > q.l) { P.splice(i, 1); continue; } q.v[1] -= q.g * dt; q.p = M.mad(q.p, q.v, dt); if (!q.g || q.g < 0) q.v = M.mul(q.v, 1 - dt * 1.8); const k = q.t / q.l, o = n++ * 12; this.buf.set([...q.p, q.s * (q.g > 5 ? 1 : 1 + k * 2.6), q.c[0] * light, q.c[1] * light, q.c[2] * light, q.c[3] * (1 - k) * Math.min(1, k * 8), q.r + k, 0, q.tur || 0, 0], o); }
    for (const q of this.izler || []) {
      if (n >= this.max) break;
      this.buf.set([...q.p, q.en, ...q.renk, 0, q.boy, 0, 0], n++ * 12);
    }
    if (this.izler) this.izler.length = 0;
    return n;
  }
}
