// Gerçek zamanlı yansıma: ıslak yol için düzlem aynası, araç boyası için araçla gezen küçük çevre küpü.
// Çizimi yapan `r.yansiCiz(S2, vp, tx, secenek)` dir (SehirCizici). Kademe alanları: ayna (ana görüntüye oranla boy, 0 kapalı), cevre (küp kenarı, 0 kapalı).
import { gl, stats } from './gl.js'; import * as M from './math.js';
const YUZ = [[[0, 0, -1], [0, -1, 0], [1, 0, 0]], [[0, 0, 1], [0, -1, 0], [-1, 0, 0]], [[1, 0, 0], [0, 0, 1], [0, 1, 0]], [[1, 0, 0], [0, 0, -1], [0, -1, 0]], [[1, 0, 0], [0, -1, 0], [0, 0, 1]], [[-1, 0, 0], [0, -1, 0], [0, 0, -1]]], F = () => gl.R11F_G11F_B10F;
const derin = (w, h) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); return r; };
const sus = (H, yan) => { for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(H, a, b); void yan; };
export class Yansima {
  constructor(r) { this.r = r; this.no = 0; }
  sil(t) { if (!t) return; gl.deleteTexture(t.tex); gl.deleteRenderbuffer(t.rb); for (const f of [].concat(t.fb)) gl.deleteFramebuffer(f); stats.rtBytes -= t.bytes; }
  // y = kot düzlemindeki ayna görüntüsü; ekran koordinatı ana görüntüyle aynıdır
  yol(S, tx, V, Pm, kot, oran) {
    const m = this.r.rt.main, w = Math.max(64, Math.round(m.w * oran / 8) * 8), h = Math.max(64, Math.round(m.h * oran / 8) * 8); if (this.a?.w !== w || this.a.h !== h) { this.sil(this.a); const t = this.a = { w, h, target: gl.TEXTURE_2D, tex: gl.createTexture(), bytes: w * h * 9 }; gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.texStorage2D(gl.TEXTURE_2D, 5, F(), w, h); sus(gl.TEXTURE_2D); t.rb = derin(w, h); t.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.tex, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, t.rb); stats.rtBytes += t.bytes; }
    const wl = kot, Vm = M.mmul(V, new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * wl, 0, 1])), vi = M.inv(Vm), n = [0, 1, 0, -(wl + .02)], pl = [0, 1, 2, 3].map((i) => n[0] * vi[i * 4] + n[1] * vi[i * 4 + 1] + n[2] * vi[i * 4 + 2] + n[3] * vi[i * 4 + 3]), Pc = Pm.slice(), sg = Math.sign, q = [(sg(pl[0]) + Pc[8]) / Pc[0], (sg(pl[1]) + Pc[9]) / Pc[5], -1, (1 + Pc[10]) / Pc[14]], k = 2 / (pl[0] * q[0] + pl[1] * q[1] + pl[2] * q[2] + pl[3] * q[3]); Pc[2] = pl[0] * k; Pc[6] = pl[1] * k; Pc[10] = pl[2] * k + 1; Pc[14] = pl[3] * k;   // eğik yakın düzlem: yolun altı çizilmez
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.a.fb); gl.viewport(0, 0, w, h); gl.frontFace(gl.CW); this.r.yansiCiz({ ...S, eye: [S.eye[0], 2 * wl - S.eye[1], S.eye[2]] }, M.mmul(Pc, Vm), M.mmul(Pm, Vm), tx, { yakin: 60, gorus: 420 }); gl.frontFace(gl.CCW); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.a.tex); gl.generateMipmap(gl.TEXTURE_2D); return this.a;
  }
  // p noktasından çevre; her karede bir yüz yenilenir, ilk karede hepsi
  cevre(S, tx, p, n) {
    let t = this.c, hep = false; const H = gl.TEXTURE_CUBE_MAP; if (t?.n !== n) { this.sil(t); hep = true; t = this.c = { n, target: H, tex: gl.createTexture(), bytes: n * n * 6 * 6 }; gl.bindTexture(H, t.tex); gl.texStorage2D(H, Math.log2(n) - 1, F(), n, n); sus(H); t.rb = derin(n, n); t.fb = YUZ.map((_, i) => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_CUBE_MAP_POSITIVE_X + i, t.tex, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, t.rb); return f; }); stats.rtBytes += t.bytes; }
    if (this.son && Math.hypot(p[0] - this.son[0], p[2] - this.son[2]) > 30) hep = true; this.son = p; const Pm = M.persp(Math.PI / 2, 1, .5, 900);
    for (let k = 0; k < (hep ? 6 : 1); k++) { const i = this.no++ % 6; (t.kon ||= new Float32Array(18)).set(p, i * 3); const [s, u, d] = YUZ[i], V = new Float32Array([s[0], u[0], -d[0], 0, s[1], u[1], -d[1], 0, s[2], u[2], -d[2], 0, -M.dot(s, p), -M.dot(u, p), M.dot(d, p), 1]), vp = M.mmul(Pm, V); gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb[i]); gl.viewport(0, 0, n, n); this.r.yansiCiz({ ...S, eye: p }, vp, vp, tx, { yakin: 30, gorus: 220, haric: p }); }
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(H, t.tex); gl.generateMipmap(H); return t;
  }
}
