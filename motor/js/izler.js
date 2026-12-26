// Yerde kalan lastik izleri: halka tampon, tek çizim çağrısı. Sahne: { izler: iz }
//   const iz = new Izler(); her adımda: iz.ekle(tekerNo, x, y, z, güç 0..1); güç 0 ise o tekerin izi kopar
import { gl, stats, buffer } from './gl.js';
export class Izler {
  constructor(n = 1400, en = .11) { this.n = n; this.en = en; this.v = new Float32Array(n * 6 * 5); this.i = 0; this.dolu = 0; this.son = new Map(); this.yeni = [0, 0]; }
  temizle() { this.v.fill(0); this.son.clear(); this.hepsi = 1; }
  ekle(k, x, y, z, g) {
    const s = this.son.get(k); if (g < .05) { this.son.delete(k); return; } if (!s) { this.son.set(k, { x, y, z, g: 0, a: null }); return; } const dx = x - s.x, dz = z - s.z, l = Math.hypot(dx, dz); if (l < .45) return; if (l > 6) { this.son.set(k, { x, y, z, g: 0, a: null }); return; }
    const nx = -dz / l * this.en, nz = dx / l * this.en, b = [x + nx, z + nz, x - nx, z - nz], a = s.a || [s.x + nx, s.z + nz, s.x - nx, s.z - nz], o = this.i * 30, V = this.v, y0 = s.y + .02, y1 = y + .02; V.set([a[0], y0, a[1], 1, s.g, a[2], y0, a[3], -1, s.g, b[0], y1, b[1], 1, g, b[0], y1, b[1], 1, g, a[2], y0, a[3], -1, s.g, b[2], y1, b[3], -1, g], o);
    (this.kirli ??= []).push(this.i); this.i = (this.i + 1) % this.n; this.dolu = Math.min(this.n, this.dolu + 1); this.son.set(k, { x, y, z, g, a: b });
  }
  ciz(P, tx) { if (!this.dolu) return; if (!this.a) { this.a = gl.createVertexArray(); gl.bindVertexArray(this.a); this.b = buffer(this.v, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 20, 12); this.kirli = []; }
    gl.bindVertexArray(this.a); gl.bindBuffer(gl.ARRAY_BUFFER, this.b); if (this.hepsi) { gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.v); this.hepsi = 0; this.kirli = []; } for (const i of this.kirli) gl.bufferSubData(gl.ARRAY_BUFFER, i * 120, this.v, i * 30, 30); this.kirli = []; P.use(tx); gl.disable(gl.CULL_FACE); gl.drawArrays(gl.TRIANGLES, 0, this.dolu * 6); stats.calls++; }
}
