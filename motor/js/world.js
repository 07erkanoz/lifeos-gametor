// Fizik dünyası: yükseklik alanı, zemin türü, su kotu, köprüler, engeller, yol ağı
import { clamp } from './math.js';
export const SURF = [
  { id: 'yosun', name: 'Yosun', mu: .80, wet: .70, roll: .050, bump: .016, sink: .035, col: [.10, .13, .03], dust: .25 },
  { id: 'toprak', name: 'Toprak yol', mu: 1.0, wet: .74, roll: .014, bump: .007, sink: 0, col: [.36, .26, .16], dust: 1 },
  { id: 'cakil', name: 'Çakıl', mu: .74, wet: .86, roll: .032, bump: .030, sink: 0, col: [.30, .28, .25], dust: .5 },
  { id: 'yaprak', name: 'Yaprak döküntüsü', mu: .66, wet: .66, roll: .036, bump: .014, sink: .02, col: [.25, .15, .07], dust: .5 },
  { id: 'tahta', name: 'Tahta köprü', mu: .92, wet: .62, roll: .012, bump: .012, sink: 0, col: [.3, .22, .14], dust: 0 },
  { id: 'dugme', name: 'Teslim düğmesi', mu: .95, wet: .8, roll: .012, bump: 0, sink: 0, col: [.3, .22, .14], dust: 0 },
];
// katı serpme türleri: ad -> en küçük ölçek (kayalar her zaman katıdır, küçükleri tümsek olur)
export const SOLID = { mushA: .7, acorn: .7 };
export class World {
  // seçenekler: surf (zemin tablosu), solid (katı serpme), pad ({r, h}: durak tablası; null ise yok)
  constructor(map, phys, models, inst, { surf = SURF, solid = SOLID, pad = { r: 2.36, h: .27 } } = {}) {
    this.surf = surf; this.pad = pad; this.dyn = []; 
    const N = this.N = map.n, n2 = this.n2 = (N + 1) / 2; this.map = map; this.S = map.size; this.H = new Int16Array(phys, 0, N * N); this.L = new Int16Array(phys, N * N * 2, n2 * n2); this.T = new Uint8Array(phys, N * N * 2 + n2 * n2 * 2, n2 * n2); this.grid = new Map(); this.obs = [];
    const add = (o) => { const i = this.obs.push(o) - 1, r = o.r || Math.hypot(o.hx, o.hz); for (let a = Math.floor((o.x - r) / 4); a <= Math.floor((o.x + r) / 4); a++) for (let b = Math.floor((o.z - r) / 4); b <= Math.floor((o.z + r) / 4); b++) { const k = a * 1000 + b; if (!this.grid.has(k)) this.grid.set(k, []); this.grid.get(k).push(i); } };
    const put = (g, p, yaw, s) => { const c = Math.cos(yaw), q = Math.sin(yaw), rot = (x, y) => [p[0] + (x * c - y * q) * s, p[2] - (x * q + y * c) * s]; for (const [x, y, r] of g.cyl || []) { const [X, Z] = rot(x, y); add({ x: X, z: Z, r: r * s, y0: g.kalin ? p[1] + (g.hi[1] - g.kalin) * s : p[1] - 1, y1: p[1] + g.hi[1] * s }); } for (const [x, y, hx, hy, z0, z1] of g.boxes || []) { const [X, Z] = rot(x, y); add(z1 !== undefined ? { x: X, z: Z, hx: hx * s, hz: hy * s, yaw, y0: p[1] + (z0 || -1) * s, y1: p[1] + z1 * s } : { x: X, z: Z, hx: hx * s, hz: hy * s, yaw, y0: g.kalin ? p[1] + (g.hi[1] - g.kalin) * s : p[1] - 1, y1: p[1] + g.hi[1] * s }); } };
    for (const p of map.props) put(models[p.id], p.p, p.yaw, p.s);
    for (const [k, t] of Object.entries(map.inst)) { const rock = k.startsWith('rock'); if (!rock && !solid[k]) continue; const d = new DataView(inst, t.off, t.n * 16), g = models[k]; for (let i = 0; i < t.n; i++) { const o = i * 16, s = d.getUint8(o + 10) / 60, p = [d.getInt16(o, true) / 256, d.getInt16(o + 2, true) / 256, d.getInt16(o + 4, true) / 256]; if (rock && s < .5) add({ x: p[0], z: p[2], r: s * .85, bump: s * g.hi[1] * .72, y0: p[1] }); else if (!rock && s < solid[k]) continue; else put(g, p, d.getUint16(o + 6, true) / 65535 * 6.28318, s); } }
    for (const b of map.bridges) { b.c = Math.cos(b.yaw); b.s = Math.sin(b.yaw); }
    this.buildRoads();
  }
  height(x, z) { const g = (this.N - 1) / this.S, u = clamp((x + this.S / 2) * g, 0, this.N - 1.001), v = clamp((z + this.S / 2) * g, 0, this.N - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, H = this.H, k = j * this.N + i; return ((H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + this.N] * (1 - a) + H[k + this.N + 1] * a) * b) / 1024; }
  water(x, z) { const g = (this.n2 - 1) / this.S, i = clamp(Math.round((x + this.S / 2) * g), 0, this.n2 - 1), j = clamp(Math.round((z + this.S / 2) * g), 0, this.n2 - 1); return this.L[j * this.n2 + i] / 1024; }
  type(x, z) { const g = (this.n2 - 1) / this.S, i = clamp(Math.round((x + this.S / 2) * g), 0, this.n2 - 1), j = clamp(Math.round((z + this.S / 2) * g), 0, this.n2 - 1); return this.T[j * this.n2 + i]; }
  bridgeAt(x, z) { for (const b of this.map.bridges) { const dx = x - b.p[0], dy = -(z - b.p[2]), a = -dx * b.s + dy * b.c, p = dx * b.c + dy * b.s; if (Math.abs(a) < 5.55 && Math.abs(p) < 1.85) return { b, a, p, y: b.p[1] + .95 * (1 - (a / 5.5) ** 2) }; } return null; }
  *near(x, z, r) { const seen = new Set(); for (let a = Math.floor((x - r) / 4); a <= Math.floor((x + r) / 4); a++) for (let b = Math.floor((z - r) / 4); b <= Math.floor((z + r) / 4); b++) for (const i of this.grid.get(a * 1000 + b) || []) if (!seen.has(i)) { seen.add(i); yield this.obs[i]; } for (const o of this.dyn) if (Math.hypot(x - o.x, z - o.z) < r + (o.r || Math.hypot(o.hx, o.hz))) yield o; }
  // tekerlek altı: {y, tür}; yref köprü altı/üstü ayrımı için
  ground(x, z, yref, out) {
    let y = this.height(x, z), t = this.type(x, z); const br = this.bridgeAt(x, z); if (br && yref > br.y - .9) { if (br.y > y) { y = br.y; t = 4; } }
    else { const D = this.pad; if (D) for (const q of this.map.pads) { const d = Math.hypot(x - q.p[0], z - q.p[2]); if (d < D.r) { const h = q.p[1] - .14 + D.h * clamp((D.r - d) / .18, 0, 1); if (h > y) { y = h; t = 5; } } } for (const o of this.grid.get(Math.floor(x / 4) * 1000 + Math.floor(z / 4)) || []) { const k = this.obs[o]; if (k.bump) { const d = Math.hypot(x - k.x, z - k.z) / k.r; if (d < 1) { const h = k.y0 + k.bump * Math.sqrt(1 - d * d); if (h > y) { y = h; t = 2; } } } } }
    out.y = y; out.t = t; return out;
  }
  buildRoads() { // yol çizgesi (Dijkstra ile rota)
    const N = this.nodes = [], off = []; for (const r of this.map.roads) { off.push(N.length); r.pts.forEach((p, i) => N.push({ p, e: [], w: r.w })); const o = off.at(-1), n = r.pts.length; for (let i = 0; i < n; i++) if (i + 1 < n || r.closed) this.edge(o + i, o + (i + 1) % n); }
    for (let r = 1; r < off.length; r++) for (const i of [off[r], off[r] + this.map.roads[r].pts.length - 1]) { let b = -1, bd = 2.2; for (let j = 0; j < N.length; j++) { if (j >= off[r] && j < off[r] + this.map.roads[r].pts.length) continue; const d = Math.hypot(N[i].p[0] - N[j].p[0], N[i].p[2] - N[j].p[2]); if (d < bd) { bd = d; b = j; } } if (b >= 0) this.edge(i, b); }
    // kavşak köşesi: keskin birleşimlerde rota uç noktaya kadar gidip geri dönmesin, yolların üst üste bindiği yerden geçsin
    const rd = (i) => { let r = 0; while (r + 1 < off.length && off[r + 1] <= i) r++; return r; }, R = N.map((_, i) => rd(i)); for (let i = 0; i < N.length; i++) for (let j = i + 1; j < N.length; j++) { if (R[i] === R[j]) continue; const d = Math.hypot(N[i].p[0] - N[j].p[0], N[i].p[2] - N[j].p[2]); if (d < 3 && Math.abs(N[i].p[1] - N[j].p[1]) < .4) this.edge(i, j, 1.15); }
  }
  edge(a, b, k = 1) { const d = k * Math.hypot(...this.nodes[a].p.map((v, i) => v - this.nodes[b].p[i])); this.nodes[a].e.push([b, d]); this.nodes[b].e.push([a, d]); }
  nearestNode(x, z) { let b = 0, bd = 1e9; this.nodes.forEach((n, i) => { const d = (n.p[0] - x) ** 2 + (n.p[2] - z) ** 2; if (d < bd) { bd = d; b = i; } }); return b; }
  route(x0, z0, x1, z1) { const N = this.nodes, s = this.nearestNode(x0, z0), t = this.nearestNode(x1, z1), D = new Float32Array(N.length).fill(1e9), P = new Int32Array(N.length).fill(-1), Q = new Set([t]); D[t] = 0; while (Q.size) { let u = -1; for (const q of Q) if (u < 0 || D[q] < D[u]) u = q; Q.delete(u); if (u === s) break; for (const [v, w] of N[u].e) if (D[u] + w < D[v]) { D[v] = D[u] + w; P[v] = u; Q.add(v); } } const R = []; for (let i = s; i >= 0; i = P[i]) R.push(N[i].p); return { pts: R, len: D[s] }; }
  // köprü dahil yürünebilir yükseklik
  top(x, z) { const b = this.bridgeAt(x, z); return Math.max(this.height(x, z), b ? b.y : -99); }
  // duraklar boyunca eşit aralıklı noktalar (toplanabilirler için); yolun sağına soluna sırayla kayar
  along(stops, { every = 11, min = 5, max = 20, side = .75 } = {}) { const P = []; for (let i = 1; i < stops.length; i++) P.push(...this.route(stops[i - 1][0], stops[i - 1][2], stops[i][0], stops[i][2]).pts); if (P.length < 2) return []; const D = [0]; for (let i = 1; i < P.length; i++) D.push(D[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][2] - P[i - 1][2])); const L = D.at(-1), n = clamp(Math.round(L / every), min, max), o = []; for (let k = 1; k <= n; k++) { const s = L * k / (n + 1), i = clamp(D.findIndex((v) => v >= s), 1, P.length - 2), dx = P[i + 1][0] - P[i - 1][0], dz = P[i + 1][2] - P[i - 1][2], l = Math.hypot(dx, dz) || 1, q = (k % 2 ? 1 : -1) * side, x = P[i][0] - dz / l * q, z = P[i][2] + dx / l * q; o.push([x, this.top(x, z), z]); } return o; }
}
export async function loadWorld(rd, get, id, opt) { const [ph, ins] = await Promise.all([get(id + '/phys.bin'), get(id + '/inst.bin')]); return new World(rd.map, ph, rd.models.meshes, ins, opt); }
