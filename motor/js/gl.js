// WebGL2 bağlamı, gölgelendirici derleme, sayaçlar, doku kabı yükleyici
import common from './shaders/common.glsl'; import light from './shaders/light.glsl'; import inst from './shaders/inst.glsl'; import coc from './shaders/coc.glsl'; import skin from './shaders/skin.glsl'; import sahne from './shaders/sahne.glsl'; import gurultu from './shaders/gurultu.glsl'; import atmosfer from './shaders/atmosfer.glsl'; import deniz from './shaders/deniz.glsl'; import canli from './shaders/canli.glsl';
const INC = { 'inst.glsl': inst, 'coc.glsl': coc, 'skin.glsl': skin, 'gurultu.glsl': gurultu, 'atmosfer.glsl': atmosfer, 'sahne.glsl': sahne, 'deniz.glsl': deniz, 'canli.glsl': canli };
export const stats = { calls: 0, tris: 0, texBytes: 0, bufBytes: 0, rtBytes: 0 };
export let gl, ext = {};
export function initGL(canvas) {
  gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false, desynchronized: false });
  if (!gl) throw new Error('Bu cihaz WebGL2 desteklemiyor.');
  for (const [k, n] of Object.entries({ astc: 'WEBGL_compressed_texture_astc', etc: 'WEBGL_compressed_texture_etc', bptc: 'EXT_texture_compression_bptc', aniso: 'EXT_texture_filter_anisotropic', cbf: 'EXT_color_buffer_float', chf: 'EXT_color_buffer_half_float', timer: 'EXT_disjoint_timer_query_webgl2', dbg: 'WEBGL_debug_renderer_info', par: 'KHR_parallel_shader_compile' })) ext[k] = gl.getExtension(n);
  ext.pick = (av) => (ext.fmt = [['astc', ext.astc], ['bc7', ext.bptc], ['etc2', ext.etc], ['webp', 1]].find(([k, e]) => e && av.includes(k))[0]);
  ext.gpu = ext.dbg ? gl.getParameter(ext.dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); return gl;
}
const TANIM = (typeof location === 'undefined' ? '' : new URLSearchParams(location.search).get('tanim') || '').split(',').filter((t) => /^[A-Z]\w*$/.test(t));   // cihazda gölgelendirici ayıklama: ?tanim=YA1,YA2 her programa #define ekler
export class Program {
  constructor(name, vs, fs, defs = [], plain = false) {
    const D = '#version 300 es\n' + [...defs, ...TANIM].map((d) => `#define ${d}\n`).join(''); const ex = (s) => s.replace(/#include "(.+?)"/g, (_, f) => INC[f]);
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    this.name = name; this.v = sh(gl.VERTEX_SHADER, D + (plain ? 'precision highp float;\n' : common) + ex(vs)); this.f = sh(gl.FRAGMENT_SHADER, D + (plain ? '' : common + light) + ex(fs)); this.p = gl.createProgram(); gl.attachShader(this.p, this.v); gl.attachShader(this.p, this.f); gl.linkProgram(this.p);
  }
  ready() { return !ext.par || gl.getProgramParameter(this.p, ext.par.COMPLETION_STATUS_KHR); }
  finish() { // derleme paralel yürüsün diye sonuç ilk kullanımda sorgulanır
    if (!gl.getProgramParameter(this.p, gl.LINK_STATUS)) throw new Error(this.name + ': ' + (gl.getShaderInfoLog(this.v) || '') + (gl.getShaderInfoLog(this.f) || '') + gl.getProgramInfoLog(this.p));
    this.u = {}; const n = gl.getProgramParameter(this.p, gl.ACTIVE_UNIFORMS); let unit = 0; gl.useProgram(this.p); this.tex = {};
    for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(this.p, i), l = gl.getUniformLocation(this.p, a.name); if (!l) continue; this.u[a.name] = l; if ([gl.SAMPLER_2D, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_CUBE, gl.SAMPLER_3D, gl.SAMPLER_2D_SHADOW, gl.SAMPLER_2D_ARRAY_SHADOW].includes(a.type)) { gl.uniform1i(l, unit); this.tex[a.name] = unit++; } }
    if (unit > 16) throw new Error(`${this.name}: ${unit} doku; telefon ekran kartları gölgelendirici başına en çok 16 kabul eder: ${Object.keys(this.tex).join(' ')}`);
    ['Frame', 'Gok', 'Sahne'].forEach((n, i) => { const b = gl.getUniformBlockIndex(this.p, n); if (b !== gl.INVALID_INDEX) gl.uniformBlockBinding(this.p, b, i); });
  }
  use(tex = {}) { if (!this.u) this.finish(); gl.useProgram(this.p); for (const k in this.tex) { const t = tex[k]; if (t) { gl.activeTexture(gl.TEXTURE0 + this.tex[k]); gl.bindTexture(t.target, t.tex); } } return this.u; }
}
const FM = { astc: (b, s) => ext.astc[`COMPRESSED_${s ? 'SRGB8_ALPHA8' : 'RGBA'}_ASTC_${b}_KHR`], etc2: (b, s) => (s ? ext.etc.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC : ext.etc.COMPRESSED_RGBA8_ETC2_EAC), bc7: (b, s) => (s ? ext.bptc.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT : ext.bptc.COMPRESSED_RGBA_BPTC_UNORM_EXT) };
export async function parseTex(buf) { const d = new DataView(buf), n = d.getUint32(4, true); return { h: JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n))), buf, off: 8 + n }; }
export async function uploadTex({ h, buf, off }, { skip = 0, repeat = false, aniso = 1 } = {}) {
  const arr = h.layers > 1, T = arr ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, tex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(T, tex); let bytes = 0; skip = Math.min(skip, h.mips - 1);
  if (h.fmt === 'webp') {
    const lv = Math.floor(Math.log2(Math.max(h.w, h.h))) + 1, sc = 2 ** skip, w = h.w / sc, hh = h.h / sc, IF = h.srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8; if (arr) gl.texStorage3D(T, lv - skip, IF, w, hh, h.layers); else gl.texStorage2D(T, lv - skip, IF, w, hh); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    for (let l = 0, o = off; l < h.layers; l++) { const b = await createImageBitmap(new Blob([new Uint8Array(buf, o, h.sizes[l])], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none', resizeWidth: w, resizeHeight: hh }); o += h.sizes[l]; gl.bindTexture(T, tex); if (arr) gl.texSubImage3D(T, 0, 0, 0, l, w, hh, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); else gl.texSubImage2D(T, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, b); bytes += w * hh * 4 * 1.33; b.close(); } gl.generateMipmap(T);
  } else {
    const F = FM[h.fmt](h.block, h.srgb), sz = (m) => [Math.max(1, h.w >> m), Math.max(1, h.h >> m)], [w0, h0] = sz(skip); if (arr) gl.texStorage3D(T, h.mips - skip, F, w0, h0, h.layers); else gl.texStorage2D(T, h.mips - skip, F, w0, h0);
    let o = off, i = 0; for (let m = 0; m < h.mips; m++) for (let l = 0; l < h.layers; l++, i++) { const s = h.sizes[i]; if (m >= skip) { const [w, hh] = sz(m), d = new Uint8Array(buf, o, s); if (arr) gl.compressedTexSubImage3D(T, m - skip, 0, 0, l, w, hh, 1, F, d); else gl.compressedTexSubImage2D(T, m - skip, 0, 0, w, hh, F, d); bytes += s; } o += s; } gl.texParameteri(T, gl.TEXTURE_MAX_LEVEL, h.mips - skip - 1);
  }
  const W = repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(T, gl.TEXTURE_WRAP_S, W); gl.texParameteri(T, gl.TEXTURE_WRAP_T, W); gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, gl.LINEAR); if (ext.aniso && aniso > 1) gl.texParameterf(T, ext.aniso.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(aniso, gl.getParameter(ext.aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  stats.texBytes += bytes; return { tex, target: T, bytes };
}
export function cubeProbe(buf, off, size = 128, nm = 6) {
  const T = gl.TEXTURE_CUBE_MAP, tex = gl.createTexture(); gl.bindTexture(T, tex); gl.texStorage2D(T, nm, gl.RGB9_E5, size, size); let o = off, by = 0; for (let m = 0; m < nm; m++) { const n = size >> m; for (let f = 0; f < 6; f++) { gl.texSubImage2D(gl.TEXTURE_CUBE_MAP_POSITIVE_X + f, m, 0, 0, n, n, gl.RGB, gl.UNSIGNED_INT_5_9_9_9_REV, new Uint32Array(buf, o, n * n)); o += n * n * 4; by += n * n * 4; } }
  gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(T, gl.TEXTURE_MAX_LEVEL, nm - 1); stats.texBytes += by; return { tex, target: T, bytes: by, next: o };
}
export function freeTex(t) { if (t) { gl.deleteTexture(t.tex); stats.texBytes -= t.bytes; } }
export function target(w, h, { fmt = gl.RGBA16F, depth = false, ms = 0, filter = gl.LINEAR } = {}) {
  const bpp = { [gl.RGBA16F]: 8, [gl.R11F_G11F_B10F]: 4, [gl.RGBA8]: 4 }[fmt], t = { w, h, bytes: w * h * bpp }; t.tex = gl.createTexture(); t.target = gl.TEXTURE_2D; gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.texStorage2D(gl.TEXTURE_2D, 1, fmt, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, filter], [gl.TEXTURE_MAG_FILTER, filter], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  t.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.tex, 0); t.rbs = [];
  const rb = (f, at) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); if (ms) gl.renderbufferStorageMultisample(gl.RENDERBUFFER, ms, f, w, h); else gl.renderbufferStorage(gl.RENDERBUFFER, f, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, r); t.rbs.push(r); t.bytes += w * h * 8 * (ms || 1) * (f === fmt ? bpp / 8 : .5); };
  if (ms) { t.msfb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, t.msfb); rb(fmt, gl.COLOR_ATTACHMENT0); } if (depth) rb(gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT);
  const st = gl.checkFramebufferStatus(gl.FRAMEBUFFER); if (st !== gl.FRAMEBUFFER_COMPLETE) throw new Error('FBO ' + st.toString(16)); stats.rtBytes += t.bytes; return t;
}
export function freeTarget(t) { if (!t) return; gl.deleteTexture(t.tex); gl.deleteFramebuffer(t.fb); if (t.msfb) gl.deleteFramebuffer(t.msfb); t.rbs.forEach((r) => gl.deleteRenderbuffer(r)); stats.rtBytes -= t.bytes; }
export function buffer(data, T = gl.ARRAY_BUFFER, usage = gl.STATIC_DRAW) { const b = gl.createBuffer(); gl.bindBuffer(T, b); gl.bufferData(T, data, usage); stats.bufBytes += data.byteLength ?? data; return b; }
