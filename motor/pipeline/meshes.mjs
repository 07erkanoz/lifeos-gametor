// Ağ hattı: meshoptimizer ile LOD üretimi, vertex cache/overdraw/fetch sıralaması, nicemleme ve sıkıştırma.
// Kullanım (proje klasöründe): node motor/pipeline/meshes.mjs [shared] [harita...]
import fs from 'fs';
import { MeshoptEncoder as E, MeshoptSimplifier as S } from 'meshoptimizer';
await E.ready; await S.ready; S.useExperimentalFeatures = true;
const W = 'work/geo/', O = 'public/assets/'; const what = process.argv.slice(2); const OY = JSON.parse(fs.readFileSync('oyun.json')), all = what.length ? what : [...(OY.karakterler?.length || OY.elsetleri?.length ? ['karakter'] : []), 'shared', ...JSON.parse(fs.readFileSync('oyun.json')).haritalar];
const T = { '<f4': Float32Array, '<i4': Int32Array };
const reader = (bin, geo) => (k) => { const [o, t, s] = geo[k]; const n = s.reduce((a, b) => a * b, 1); return new T[t](bin.buffer.slice(bin.byteOffset + o, bin.byteOffset + o + n * 4)); };
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
class Pack { constructor() { this.parts = []; this.off = 0; } add(u8) { const o = this.off; this.parts.push(u8); this.off += u8.length; const p = -this.off & 3; if (p) { this.parts.push(new Uint8Array(p)); this.off += p; } return [o, u8.length]; } write(f) { fs.writeFileSync(f, Buffer.concat(this.parts)); } }

function weld(v, stride, idx) { // aynı tepe noktalarını birleştir
  const n = v.length / stride, map = new Map(), re = new Uint32Array(n); const keep = [];
  const b = Buffer.from(v.buffer, v.byteOffset, v.byteLength);
  for (let i = 0; i < n; i++) { const k = b.toString('latin1', i * stride, (i + 1) * stride); let j = map.get(k); if (j === undefined) { j = keep.length; map.set(k, j); keep.push(i); } re[i] = j; }
  const o = new Uint8Array(keep.length * stride); keep.forEach((s, i) => o.set(v.subarray(s * stride, (s + 1) * stride), i * stride));
  return [o, idx.map((i) => re[i])];
}
function optimize(v, stride, lods) { // tüm LOD'lar aynı tepe tamponunu paylaşır
  lods = lods.map((ix) => { const c = new Uint32Array(ix); const [r] = E.reorderMesh(c, true, false); const inv = new Uint32Array(r.length); r.forEach((d, s) => { if (d !== 0xffffffff) inv[d] = s; }); return c.map((i) => inv[i]); });
  const cat = new Uint32Array(lods.reduce((a, l) => a + l.length, 0)); let o = 0; for (const l of lods) { cat.set(l, o); o += l.length; }
  const n = v.length / stride, re = new Uint32Array(n).fill(0xffffffff); let k = 0; for (const i of cat) if (re[i] === 0xffffffff) re[i] = k++;
  const nv = new Uint8Array(k * stride); for (let i = 0; i < n; i++) if (re[i] !== 0xffffffff) nv.set(v.subarray(i * stride, (i + 1) * stride), re[i] * stride);
  return [nv, lods.map((l) => l.map((i) => re[i]))];
}
const stats = {};
function finish(meshes, stride, name, extra = {}) { // tek büyük tepe + indeks tamponu
  let nv = 0, ni = 0; for (const m of meshes) { m.base = nv; nv += m.v.length / stride; m.info.lods = m.lods.map((l) => { const o = ni; ni += l.length; return [o, l.length]; }); }
  const V = new Uint8Array(nv * stride), I = new Uint32Array(ni); let o = 0;
  for (const m of meshes) { V.set(m.v, m.base * stride); for (const l of m.lods) { for (let i = 0; i < l.length; i++) I[o + i] = l[i] + m.base; o += l.length; } }
  const P = new Pack(); const ev = E.encodeVertexBuffer(V, nv, stride), ei = E.encodeIndexBuffer(new Uint8Array(I.buffer), ni, 4);
  const h = { nv, ni, stride, vb: P.add(ev), ib: P.add(ei), meshes: Object.fromEntries(meshes.map((m) => [m.name, m.info])), ...extra }; P.write(O + name + '.bin'); fs.writeFileSync(O + name + '.json', JSON.stringify(h));
  console.log('MESH', name, 'tepe', nv, 'üçgen', ni / 3, 'ham KB', (V.length + ni * 4) >> 10, '->', P.off >> 10);
}
if (all.includes('shared')) {
  const { geo, rects } = JSON.parse(fs.readFileSync(W + 'shared.json')); const get = reader(fs.readFileSync(W + 'shared.bin'), geo); const out = [];
  const names = [...new Set(Object.keys(geo).map((k) => k.split('/').slice(0, 2).join('/')))];
  for (const nm of names) {
    const [kind, name] = nm.split('/'); const p = get(nm + '/pos'), n = get(nm + '/nrm'), uv = get(nm + '/uv'), idx = new Uint32Array(get(nm + '/idx')); const c = geo[nm + '/col'] ? get(nm + '/col') : null; const N = p.length / 3;
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; const G = new Float32Array(p.length); for (let i = 0; i < N; i++) { G[i * 3] = p[i * 3]; G[i * 3 + 1] = p[i * 3 + 2]; G[i * 3 + 2] = -p[i * 3 + 1]; for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], G[i * 3 + a]); hi[a] = Math.max(hi[a], G[i * 3 + a]); } }
    let ext = 0; for (let a = 0; a < 3; a++) ext = Math.max(ext, Math.abs(lo[a]), Math.abs(hi[a])); const st = 16, B = new ArrayBuffer(N * st), D = new DataView(B); const r = rects[name];
    for (let i = 0; i < N; i++) {
      for (let a = 0; a < 3; a++) D.setInt16(i * st + a * 2, Math.round(G[i * 3 + a] / ext * 32767), true);
      D.setUint8(i * st + 6, c ? Math.round(c[i * 2] * 255) : 255); D.setUint8(i * st + 7, c ? Math.round(c[i * 2 + 1] * 255) : 0);
      const q = [n[i * 3], n[i * 3 + 2], -n[i * 3 + 1]], l = Math.hypot(...q) || 1; for (let a = 0; a < 3; a++) D.setInt8(i * st + 8 + a, Math.round(q[a] / l * 127));
      let u = uv[i * 2], v = uv[i * 2 + 1]; if (kind === 'a') { u = r[0] + clamp(u, 0, 1) * r[2]; v = r[1] + clamp(v, 0, 1) * r[2]; } D.setUint16(i * st + 12, Math.round(clamp(u, 0, 1) * 65535), true); D.setUint16(i * st + 14, Math.round(clamp(v, 0, 1) * 65535), true);
    }
    let [v, ix] = weld(new Uint8Array(B), st, idx); const vn = v.length / st, dv = new DataView(v.buffer), pos = new Float32Array(vn * 3), at = new Float32Array(vn * 5); for (let i = 0; i < vn; i++) { for (let a = 0; a < 3; a++) { pos[i * 3 + a] = dv.getInt16(i * st + a * 2, true) / 32767 * ext; at[i * 5 + a] = dv.getInt8(i * st + 8 + a) / 127; } for (let a = 0; a < 2; a++) at[i * 5 + 3 + a] = dv.getUint16(i * st + 12 + a * 2, true) / 65535 / (r ? r[2] : 1); }
    const lods = [ix]; if (kind === 'a' && ix.length > 2400) for (const [f, e] of [[.42, .02], [.13, .08]]) { let [s] = S.simplifyWithAttributes(ix, pos, 3, at, 5, [.25, .25, .25, .6, .6], null, Math.floor(ix.length * f / 3) * 3, e, []); if (s.length > ix.length * f * 1.6) [s] = S.simplifySloppy(ix, pos, 3, null, Math.floor(ix.length * f / 3) * 3, e * 1.5); lods.push(s.length ? s : lods.at(-1)); }
    const [nv, nl] = optimize(v, st, lods); const info = { kind, ext, lo, hi, rect: r ? r.slice(0, 3) : null }; if (r) { const { cyl, boxes, pad, kalin } = r[3]; Object.assign(info, { cyl, boxes, pad, kalin }); /* kalin: üst yüzden aşağı katı kalınlığı (altından geçilebilen platform) */ }
    out.push({ name, v: nv, lods: nl, info }); console.log(' ', name.padEnd(10), nl.map((l) => l.length / 3).join(' / '));
  }
  finish(out, 16, 'models');
}
if (all.includes('karakter')) { // iskeletli ağ: konum i16x3, boş2, normal i8x4, uv u16x2, kemik u8x4, ağırlık u8x4 (24 bayt); 4. ayrıntı: yalnız kollar (birinci şahıs)
  const { geo, info: BI } = JSON.parse(fs.readFileSync(W + 'karakter.json')), get = reader(fs.readFileSync(W + 'karakter.bin'), geo), out = [], KJ = JSON.parse(fs.readFileSync(O + 'hareket.json')).kemik, KOL = new Set(KJ.map((k, i) => (/^(upperarm|lowerarm|hand|index|middle|ring|pinky|thumb)/.test(k) ? i : -1)));
  for (const [name, bi] of Object.entries(BI)) {
    const g = (k) => get(name + '/' + k), p = g('pos'), n = g('nrm'), uv = g('uv'), J = g('joint'), w = g('wt'), idx = new Uint32Array(g('idx')), N = p.length / 3, st = 24, D = new DataView(new ArrayBuffer(N * st)), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; let ext = 0; const P = new Float32Array(p.length); for (let i = 0; i < N; i++) [p[i * 3], p[i * 3 + 2], -p[i * 3 + 1]].forEach((v, a) => { P[i * 3 + a] = v; lo[a] = Math.min(lo[a], v); hi[a] = Math.max(hi[a], v); ext = Math.max(ext, Math.abs(v)); });
    for (let i = 0; i < N; i++) { const o = i * st; for (let a = 0; a < 3; a++) D.setInt16(o + a * 2, Math.round(P[i * 3 + a] / ext * 32767), true); const q = [n[i * 3], n[i * 3 + 2], -n[i * 3 + 1]], l = Math.hypot(...q) || 1; for (let a = 0; a < 3; a++) D.setInt8(o + 8 + a, Math.round(q[a] / l * 127)); for (let a = 0; a < 2; a++) D.setUint16(o + 12 + a * 2, Math.round(clamp(uv[i * 2 + a], 0, 1) * 65535), true); const W4 = [0, 1, 2, 3].map((a) => Math.round(w[i * 4 + a] * 255)); W4[0] += 255 - W4.reduce((a, b) => a + b, 0); for (let a = 0; a < 4; a++) { D.setUint8(o + 16 + a, J[i * 4 + a]); D.setUint8(o + 20 + a, W4[a]); } }
    let [v, ix] = weld(new Uint8Array(D.buffer), st, idx); const vn = v.length / st, dv = new DataView(v.buffer), pos = new Float32Array(vn * 3), at = new Float32Array(vn * 5); for (let i = 0; i < vn; i++) { for (let a = 0; a < 3; a++) { pos[i * 3 + a] = dv.getInt16(i * st + a * 2, true) / 32767 * ext; at[i * 5 + a] = dv.getInt8(i * st + 8 + a) / 127; } for (let a = 0; a < 2; a++) at[i * 5 + 3 + a] = dv.getUint16(i * st + 12 + a * 2, true) / 65535; }
    const lods = [ix]; for (const [f, e] of [[.45, .015], [.16, .05]]) { let [s] = S.simplifyWithAttributes(ix, pos, 3, at, 5, [.2, .2, .2, .8, .8], null, Math.floor(ix.length * f / 3) * 3, e, []); if (s.length > ix.length * f * 1.6) [s] = S.simplifySloppy(ix, pos, 3, null, Math.floor(ix.length * f / 3) * 3, e * 1.5); lods.push(s); }
    const kol = []; for (let t = 0; t < ix.length; t += 3) if (bi.el || [0, 1, 2].every((c) => KOL.has(dv.getUint8(ix[t + c] * st + 16)))) kol.push(ix[t], ix[t + 1], ix[t + 2]); lods.push(new Uint32Array(kol)); const [nv, nl] = optimize(v, st, lods); out.push({ name, v: nv, lods: nl, info: { ext, lo, hi, ...bi } }); console.log(' ', name.padEnd(10), nl.map((l) => l.length / 3).join(' / '));
  }
  finish(out, 24, 'karakter');
}
for (const m of all) { if (m === 'karakter' || m === 'agac') continue; if (m !== 'shared') fs.mkdirSync(O + m, { recursive: true });
  if (m === 'shared') continue; const D = `work/maps/${m}/`, M = JSON.parse(fs.readFileSync(D + 'map.json')); const N = M.n, SZ = M.size, step = SZ / (N - 1), Q = 512 * 120 / SZ; /* konum nicemlemesi harita boyuna uyar */ const hb = fs.readFileSync(D + 'height.bin'); const H = new Float32Array(hb.buffer.slice(hb.byteOffset, hb.byteOffset + hb.length));
  const h = (i, j) => H[clamp(j, 0, N - 1) * N + clamp(i, 0, N - 1)]; const C = 48, NC = (N - 1) / C, out = []; let tri = [0, 0, 0];
  for (let cz = 0; cz < NC; cz++) for (let cx = 0; cx < NC; cx++) { // z = -y, satırları ters çevir
    const n = C + 1, st = 12, B = new DataView(new ArrayBuffer(n * n * st)), pos = new Float32Array(n * n * 3), at = new Float32Array(n * n * 3); let lo = 1e9, hi = -1e9;
    for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) { const i = cx * C + a, j = N - 1 - (cz * C + b), k = b * n + a, y = h(i, j); lo = Math.min(lo, y); hi = Math.max(hi, y); const x = -SZ / 2 + i * step, z = -SZ / 2 + (cz * C + b) * step; pos.set([x, y, z], k * 3); const nx = -(h(i + 1, j) - h(i - 1, j)) / (2 * step), nz = -(h(i, j - 1) - h(i, j + 1)) / (2 * step), l = Math.hypot(nx, 1, nz); at.set([nx / l, 1 / l, nz / l], k * 3); B.setInt16(k * st, Math.round(x * Q), true); B.setInt16(k * st + 2, Math.round(y * 1024), true); B.setInt16(k * st + 4, Math.round(z * Q), true); B.setInt8(k * st + 8, Math.round(nx / l * 127)); B.setInt8(k * st + 9, Math.round(127 / l)); B.setInt8(k * st + 10, Math.round(nz / l * 127)); }
    const ix = []; for (let b = 0; b < C; b++) for (let a = 0; a < C; a++) { const k = b * n + a; ix.push(k, k + n, k + 1, k + 1, k + n, k + n + 1); }
    const src = new Uint32Array(ix); const lods = [[.55, .012, .25], [.20, .05, .12], [.05, .22, .05]].map(([f, e, w]) => S.simplifyWithAttributes(src, pos, 3, at, 3, [w, w, w], null, Math.floor(src.length * f / 3) * 3, e, ['LockBorder', 'ErrorAbsolute'])[0]); lods.forEach((l, i) => (tri[i] += l.length / 3));
    const [nv, nl] = optimize(new Uint8Array(B.buffer), st, lods); out.push({ name: `${cx}_${cz}`, v: nv, lods: nl, info: { lo: [-SZ / 2 + cx * C * step, lo, -SZ / 2 + cz * C * step], hi: [-SZ / 2 + (cx + 1) * C * step, hi, -SZ / 2 + (cz + 1) * C * step] } });
  }
  console.log(' arazi LOD üçgenleri', tri); finish(out, 12, m + '/terrain');
  const geo = JSON.parse(fs.readFileSync(W + m + '_water.json')), get = reader(fs.readFileSync(W + m + '_water.bin'), geo); const p = get('pos'), f = get('flow'), d = get('depth'), ix = new Uint32Array(get('idx')), n = p.length / 3, B = new DataView(new ArrayBuffer(n * 12)); for (let i = 0; i < n; i++) { B.setInt16(i * 12, Math.round(p[i * 3] * Q), true); B.setInt16(i * 12 + 2, Math.round(p[i * 3 + 2] * 1024), true); B.setInt16(i * 12 + 4, Math.round(-p[i * 3 + 1] * Q), true); B.setInt16(i * 12 + 6, Math.round(clamp(d[i], -4, 4) * 4096), true); B.setInt8(i * 12 + 8, Math.round(f[i * 2] / 1.2 * 127)); B.setInt8(i * 12 + 9, Math.round(-f[i * 2 + 1] / 1.2 * 127)); }
  const [nv, nl] = optimize(new Uint8Array(B.buffer), 12, [ix]); finish([{ name: 'water', v: nv, lods: nl, info: {} }], 12, m + '/water');
  // fizik: yükseklik (u16), su kotu, zemin türü — hepsi 241² / 481²
  const hq = new Int16Array(N * N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) hq[j * N + i] = Math.round(H[(N - 1 - j) * N + i] * 1024); const lb = fs.readFileSync(D + 'level.bin'), L = new Float32Array(lb.buffer.slice(lb.byteOffset, lb.byteOffset + lb.length)), n2 = (N + 1) / 2, lq = new Int16Array(n2 * n2); for (let j = 0; j < n2; j++) for (let i = 0; i < n2; i++) lq[j * n2 + i] = Math.round(Math.max(L[(n2 - 1 - j) * n2 + i], -30) * 1024);
  const nb = fs.readFileSync(D + 'splat.npy'), so = nb.length - N * N * 16, sp = new Float32Array(nb.buffer.slice(nb.byteOffset + so, nb.byteOffset + nb.length)), sq = new Uint8Array(n2 * n2); for (let j = 0; j < n2; j++) for (let i = 0; i < n2; i++) { const o = ((n2 - 1 - j) * 2 * N + i * 2) * 4; let b = 0; for (let k = 1; k < 4; k++) if (sp[o + k] > sp[o + b]) b = k; sq[j * n2 + i] = b; }
  fs.writeFileSync(O + m + '/phys.bin', Buffer.concat([Buffer.from(hq.buffer), Buffer.from(lq.buffer), Buffer.from(sq.buffer)]));
}
