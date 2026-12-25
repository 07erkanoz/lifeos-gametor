"""Döşenebilir zemin katmanları + bitki atlası. Yüksek poligonlu gerçek geometri ortografik Cycles geçişleriyle
(DiffCol/Normal/AO/Z/Alpha) dokuya indirgenir.   blender -b -P bake_tiles.py -- <moss|dirt|pebbles|litter|foliage|table> [threads]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import yol
from malzeme import *
from doga import *
arg = sys.argv[sys.argv.index('--') + 1:]; what = arg[0]; thr = int(arg[1]) if len(arg) > 1 else 0
OUT = os.path.join(WORK, 'tiles'); os.makedirs(OUT, exist_ok=True); T = 4.0
R = np.random.RandomState({'moss': 1, 'dirt': 2, 'pebbles': 3, 'litter': 4}.get(what, 9))

if what.startswith('foto_'):   # taranmış gerçek zemin (gametor kaynak al): pişirmeden dört metrelik karoya çevrilir
    ad = what[5:]; D = os.path.join(yol.PROJE, 'blender', 'dokular'); K = int(yol.OYUN.get('zeminBoy', 1024))
    def oku(k, renkli):
        f = f'{D}/{ad}_{k}.jpg'
        if not os.path.exists(f): sys.exit(f'{f} yok: gametor kaynak al {ad}')
        im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; im.scale(K, K); a = img_np(im)[..., :3].copy(); return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) if renkli else a
    c, n, a = oku('renk', True), oku('normal', False), oku('arm', False); L = c.mean(-1); L = (L - np.percentile(L, 2)) / (np.percentile(L, 98) - np.percentile(L, 2) + 1e-6); h = np.clip(L * .5 + a[..., 0] * .5, 0, 1)
    save_np(np.dstack([c, h]), os.path.join(OUT, what + '_albedo.png')); save_np(np.dstack([n[..., 0], n[..., 1], a[..., 1], a[..., 0]]), os.path.join(OUT, what + '_nra.png'), False); print('TILE', what, flush=True); sys.exit(0)
def instancer(child, pos, yaw, tilt, scale, name='inst'):
    n = len(pos); a = np.arange(3) * 2 * math.pi / 3; base = np.stack([np.cos(a), np.sin(a), a * 0], 1); base /= math.sqrt(3 * math.sqrt(3) / 4)
    cy, sy = np.cos(yaw), np.sin(yaw); v = np.zeros((n, 3, 3)); bx = base[None, :, 0] * scale[:, None]; by = base[None, :, 1] * scale[:, None]
    v[..., 0] = bx * cy[:, None] - by * sy[:, None]; v[..., 1] = bx * sy[:, None] + by * cy[:, None]; v[..., 2] = v[..., 0] * tilt[:, 0:1] + v[..., 1] * tilt[:, 1:2]
    v += pos[:, None, :]; me = bpy.data.meshes.new(name); me.vertices.add(n * 3); me.vertices.foreach_set('co', v.ravel()); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', np.arange(n * 3)); me.polygons.add(n)
    me.polygons.foreach_set('loop_start', np.arange(n) * 3); me.polygons.foreach_set('loop_total', np.full(n, 3)); me.update(); o = link(bpy.data.objects.new(name, me)); o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.show_instancer_for_render = False
    child.parent = o; return o
def wrap(p, m=.6):
    out = [p]
    idx = [np.arange(len(p))]
    for dx in (-T, 0, T):
        for dy in (-T, 0, T):
            if dx or dy:
                q = p.copy(); q[:, 0] += dx; q[:, 1] += dy; k = (q[:, 0] > -m) & (q[:, 0] < T + m) & (q[:, 1] > -m) & (q[:, 1] < T + m); out.append(q[k]); idx.append(np.where(k)[0])
    return np.concatenate(out), np.concatenate(idx)
def pn(x, y, per, oct=4, seed=0):
    """periyodik fbm; per: T boyunca hücre sayısı"""
    s = 0; a = 1; t = 0
    for i in range(oct):
        p = per * 2 ** i; fx, fy = x / T * p, y / T * p; ix, iy = np.floor(fx), np.floor(fy); u, v = fx - ix, fy - iy; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); h = lambda i_, j_: _hh(i_ % p, j_ % p, seed + i)
        s = s + a * ((h(ix, iy) * (1 - u) + h(ix + 1, iy) * u) * (1 - v) + (h(ix, iy + 1) * (1 - u) + h(ix + 1, iy + 1) * u) * v); t += a; a *= .5
    return s / t
from lib import _h as _hh
def ground(fn, mt, n=400):
    g = np.linspace(-.8, T + .8, n); X, Y = np.meshgrid(g, g); Z = fn(X, Y); me = bpy.data.meshes.new('g'); v = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(mt); me.shade_smooth(); return link(bpy.data.objects.new('g', me))
def leafcol(name, a, b, c, rough=.6, bump=True):
    m = M(name); r = m.rand(); n = m.noise(8, 4); col = m.ramp(m.math('ADD', m.math('MULTIPLY', r, .7), m.math('MULTIPLY', n, .3)), [(.1, hx(a)), (.5, hx(b)), (.9, hx(c))]); return m.done(col, rough, 0, m.bump(n, .2, .01) if bump else None)
def shoot(cols, n=26, L=1., lw=.10, ll=.42, up=.9):
    """yosun sürgünü: sarmal dizilmiş sivri yaprakçıklar (z yukarı, boy 1)"""
    v = []; f = []; vc = []
    for i in range(n):
        t = i / n; a = i * 2.39996; z = L * (.1 + .9 * t); l = ll * (1 - .55 * t); el = .35 + up * t; d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))); s = Vector((-math.sin(a), math.cos(a), 0)) * lw * (1 - .3 * t); b = Vector((0, 0, z)); k = len(v)
        up_ = d.cross(s).normalized() * .03; v += [b - s * .4, b + s * .4, b + d * l * .5 + s + up_, b + d * l * .5 - s + up_, b + d * l]; f += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]; vc += [t * .8] * 2 + [t * .8 + .12] * 2 + [t * .8 + .3]
    me = bpy.data.meshes.new('sh'); me.from_pydata([tuple(x) for x in v], [], f); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.repeat(np.array(vc), 4).astype(np.float32)); me.shade_smooth()
    m = M('surgun'); col = m.ramp(m.vcol(), [(.05, hx(cols[0])), (.55, hx(cols[1])), (1., hx(cols[2]))]); col = m.hsv(col, m.math('ADD', .485, m.math('MULTIPLY', m.rand(), .03)), 1, m.math('ADD', .7, m.math('MULTIPLY', m.rand(), .6))); me.materials.append(m.done(col, .7)); return link(bpy.data.objects.new('sh', me))
def pebble(i, mt):
    k = Kit(False); r = np.random.RandomState(i); me = bpy.data.meshes.new('p'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=.5); bm.to_mesh(me); bm.free(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    v *= (1 + .35 * (fbm(v[:, 0] * 3 + i, v[:, 1] * 3 + v[:, 2] * 2, 3, i) - .5))[:, None] * (1, r.uniform(.65, .95), r.uniform(.45, .7)); me.vertices.foreach_set('co', v.ravel()); return k.add(me, None, mt)
def passes(w, h, sx, sy, name, samples=48, transparent=False, ao=.35):
    s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False; vl = s.view_layers[0]; vl.use_pass_diffuse_color = vl.use_pass_normal = vl.use_pass_z = vl.use_pass_ambient_occlusion = True; vl.use_pass_glossy_color = False
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.light_settings.distance = ao; wd.use_nodes = True
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(sx, sy); c.clip_end = 50; co = link(bpy.data.objects.new('c', c)); co.location = (sx / 2, sy / 2, 10); s.camera = co; s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = transparent; s.cycles.filter_width = 1.1
    s.use_nodes = True; nt = s.node_tree; nt.nodes.clear(); rl = nt.nodes.new('CompositorNodeRLayers'); fo = nt.nodes.new('CompositorNodeOutputFile'); fo.base_path = OUT; fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '32'; fo.format.color_mode = 'RGBA'; fo.file_slots.clear()
    P = {'col': 'DiffCol', 'nrm': 'Normal', 'ao': 'AO', 'z': 'Depth', 'a': 'Alpha'}
    for k, p in P.items(): fo.file_slots.new(f'{name}_{k}_'); nt.links.new(rl.outputs[p], fo.inputs[-1])
    s.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), compress=True); bpy.ops.render.render(); r = {}
    for k in P:
        im = bpy.data.images.load(os.path.join(OUT, f'{name}_{k}_0001.exr')); im.colorspace_settings.name = 'Non-Color'; r[k] = img_np(im).copy(); os.remove(im.filepath)
    return r

# --- hazır zemin kitaplığı: AYAR['zeminler'] içinde adıyla kullanılır. Oyun kendi katmanını blender/zemin.py içindeki KATMAN sözlüğüyle ekler.
def dikissiz(m, sc, detay, puruz):   # gürültü; karonun son %20'sinde bir karo ötesiyle harmanlanır, dikiş görünmez
    s_ = m.n('ShaderNodeSeparateXYZ'); m.put(s_.inputs[0], m.n('ShaderNodeNewGeometry').outputs['Position']); U = [m.math('FRACT', m.math('DIVIDE', m.math('ADD', s_.outputs[i], T * 4), T)) for i in (0, 1)]; W = [m.ramp(u, [(.8, 0.), (1., 1.)]) for u in U]; F = [m.math('MULTIPLY', u, T) for u in U]
    def ornek(a, b): c = m.n('ShaderNodeCombineXYZ'); m.put(c.inputs[0], m.math('ADD', F[0], 10. - a * T)); m.put(c.inputs[1], m.math('ADD', F[1], 10. - b * T)); return m.noise(sc, detay, puruz, c.outputs[0])
    return m.mix(m.mix(ornek(0, 0), ornek(1, 0), W[0]), m.mix(ornek(0, 1), ornek(1, 1), W[0]), W[1])
def renkli(ad, cols, sc=3., rough=.9, grain=.5, ek=None):
    m = M(ad); n = dikissiz(m, sc, 6, .65); g = dikissiz(m, sc * 28, 3, .7); c = m.ramp(m.math('ADD', m.math('MULTIPLY', n, .7), m.math('MULTIPLY', g, .3)), [(.36, hx(cols[0])), (.5, hx(cols[1])), (.64, hx(cols[2]))]); c = ek(m, c) if ek else c; return m.done(c, rough, 0, m.bump(g, grain, .012))
def _kum(): return (lambda x, y: .035 * np.abs(np.sin((x * 5 + y * 2 + 1.1 * (pn(x, y, 3, 3, 4) - .5) * 4) * 2 * math.pi / T * 2)) ** 1.4 + .05 * pn(x, y, 4, 4, 3)), renkli('kum', ('#a97f4f', '#c9a06a', '#dfbd88'), 2.2, .92, .7), .92
def _catlak(f, x, y, p, seed):   # periyodik hücre kenarı uzaklığı
    ix, iy = np.floor(x / T * p), np.floor(y / T * p); fx, fy = x / T * p, y / T * p; d1 = np.full(x.shape, 9.); d2 = d1.copy(); r = np.zeros(x.shape)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): cx, cy = ix + dx, iy + dy; d = np.hypot(fx - cx - .5 - (_hh(cx % p, cy % p, seed) - .5) * .8, fy - cy - .5 - (_hh(cx % p, cy % p, seed + 7) - .5) * .8); k = d < d1; d2 = np.where(k, d1, np.minimum(d2, d)); r = np.where(k, _hh(cx % p, cy % p, seed + 13), r); d1 = np.where(k, d, d1)
    return d2 - d1, r
def _kaya():
    def f(x, y): e, r = _catlak(None, x + .35 * (pn(x, y, 6, 3, 1) - .5), y + .35 * (pn(x, y, 6, 3, 2) - .5), 4, 3); return .16 * np.clip(e / .10, 0, 1) ** .6 + .10 * r + .10 * pn(x, y, 5, 5, 8)
    return f, renkli('kaya', ('#6f5641', '#97775a', '#b99a78'), 2.6, .88, .8), .85
def _kar(): return (lambda x, y: .10 * pn(x, y, 3, 4, 3) + .01 * pn(x, y, 40, 2, 5)), renkli('kar', ('#dfe7f0', '#eef3f8', '#fbfdff'), 2., .75, .35), .7
def _beton():
    j = lambda q: np.minimum(q % (T / 2), T / 2 - q % (T / 2)); return (lambda x, y: .03 * np.clip(np.minimum(j(x), j(y)) / .025, 0, 1) + .006 * pn(x, y, 30, 3, 2)), renkli('beton', ('#7d7b76', '#96948d', '#aaa79e'), 1.6, .85, .35), .82
def _asfalt(): return (lambda x, y: .012 * pn(x, y, 50, 2, 3) + .012 * pn(x, y, 5, 3, 6)), renkli('asfalt', ('#2b2c2e', '#3a3b3d', '#4c4c4c'), 2., .9, 1.), .86
def _parke():
    def f(x, y): h = T / 10; r = np.floor(y / h); u = x / (T / 6) + .5 * (r % 2); a = np.abs(u - np.floor(u) - .5) * (T / 6); b = np.abs(y / h - r - .5) * h; e = np.minimum(T / 12 - a, h / 2 - b); return .09 * np.clip(e / .05, 0, 1) ** .5 + .035 * _hh(np.floor(u) % 6, r % 10, 3) + .01 * pn(x, y, 24, 3, 2)
    return f, renkli('parke', ('#6d665e', '#8b8278', '#a59b8d'), 2.4, .8, .5), .75
def _cim(): return (lambda x, y: .05 * pn(x, y, 5, 3, 3)), renkli('cim', ('#2f4714', '#4c6a1f', '#6f8a35'), 4., .9, 1.2), .9
KATMAN = dict(kum=_kum, kaya=_kaya, kar=_kar, beton=_beton, asfalt=_asfalt, parke=_parke, cim=_cim)
try: import zemin; KATMAN.update(zemin.KATMAN)
except ModuleNotFoundError: pass

s = reset(32, thr); M.all.clear()
if what in ('moss', 'dirt', 'pebbles', 'litter'):
    if what == 'moss':
        hf = lambda x, y: .32 * pn(x, y, 5, 3, 3) + .10 * pn(x, y, 14, 2, 8); ground(hf, plain('#1b220a', .9)); n = 15000; p = np.c_[R.rand(n, 2) * T, np.zeros(n)]
        d = pn(p[:, 0], p[:, 1], 4, 3, 30) + R.normal(size=n) * .07; A_ = shoot(('#1d2609', '#5a7019', '#b3bd55'), 28); B_ = shoot(('#1a270d', '#456320', '#8aa448'), 34, lw=.05, ll=.55, up=.5)
        for ch, sel, sc in ((A_, d < .52, (.10, .19)), (B_, d >= .52, (.10, .17))):
            q, i = wrap(p[sel]); r = np.random.RandomState(5); m_ = sel.sum(); yaw = r.rand(m_)[i] * 6.28; tl = (r.normal(size=(m_, 2)) * .28)[i]; sz = r.uniform(*sc, m_)[i]; q[:, 2] = hf(q[:, 0], q[:, 1]) - .02; instancer(ch, q, yaw, tl, sz)
    elif what == 'pebbles':
        hf = lambda x, y: .06 * pn(x, y, 6, 4, 3); sand = M('kum'); f = sand.noise(60, 3, .7); ground(hf, sand.done(sand.ramp(f, [(.3, hx('#4e4230')), (.7, hx('#a08a66'))]), .9, 0, sand.bump(f, .6, .02)), 300)
        pals = [('#5c5a55', '#8b877d', '#c2baa8'), ('#5b4636', '#8f7358', '#c0a47e'), ('#3d4448', '#6b757a', '#9aa5a5'), ('#7a4e3a', '#a37a5c', '#ddd2bd')]; X = []; G = {}
        def free(x, y, r):  # periyodik poisson
            gx, gy = int(x / .5), int(y / .5)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for (px, py, pr) in G.get(((gx + a) % 8, (gy + b) % 8), ()):
                        dx = abs(px - x); dy = abs(py - y); dx = min(dx, T - dx); dy = min(dy, T - dy)
                        if dx * dx + dy * dy < ((pr + r) * .82) ** 2: return False
            G.setdefault((gx % 8, gy % 8), []).append((x, y, r)); return True
        for r_, cnt in ((.23, 120), (.15, 1200), (.09, 4000), (.05, 9000), (.028, 9000)):
            for _ in range(cnt):
                x, y = R.rand(2) * T; r = r_ * R.uniform(.8, 1.2)
                if free(x, y, r): X.append((x, y, r))
        X = np.array(X)
        for c in range(8):
            q, i = wrap(np.c_[X[c::8, :2], X[c::8, 2] * .25]); m_ = len(X[c::8]); r = np.random.RandomState(c); instancer(pebble(c, _pm(c, pals) if 0 else (lambda m: m.done(m.mix(m.ramp(m.rand(), [(.0, hx(pals[c % 4][0])), (.5, hx(pals[c % 4][1])), (1., hx(pals[c % 4][2]))]), m.ramp(m.noise(5, 6, .7), [(.3, .15), (.7, .8)]), .3, 'OVERLAY'), .5, 0, m.bump(m.noise(12, 5, .7), .3, .03)))(M('cakil'))), q, r.rand(m_)[i] * 6.28, (r.normal(size=(m_, 2)) * .15)[i], (X[c::8, 2] * 2.1)[i])
    else:
        hf = lambda x, y: .10 * pn(x, y, 4, 5, 3) + .03 * pn(x, y, 40, 3, 9); so = M('toprak'); f = so.noise(45, 5, .75); g = so.noise(2.2, 4)
        cols = ('#4a3420', '#8c6a45', '#a98a60') if what == 'dirt' else ('#1c130b', '#43301d', '#6a5136'); c = so.ramp(f, [(.28, hx(cols[0])), (.55, hx(cols[1])), (.8, hx(cols[2]))]); ground(hf, so.done(c, .95, 0, so.bump(f, .8, .03)), 420)
        n = 5200 if what == 'dirt' else 1800; p = np.c_[R.rand(n, 2) * T, np.zeros(n)]; sz = np.where(R.rand(n) < .035, R.uniform(.09, .18, n), R.uniform(.015, .055, n))
        for c in range(4):
            q, i = wrap(p[c::4]); q[:, 2] = hf(q[:, 0], q[:, 1]) + sz[c::4][i] * .12; r = np.random.RandomState(c); m_ = len(p[c::4]); instancer(pebble(c, leafcol('ck', '#5a4632', '#94785a', '#bdaa8a', .8)), q, r.rand(m_)[i] * 6.28, (r.normal(size=(m_, 2)) * .2)[i], sz[c::4][i])
        # iğne yaprak / çöpler
        k = Kit(False); nd = k.tube([(-.5, 0, 0), (0, .05, .04), (.5, -.03, 0)], .018, leafcol('igne', '#4a2c14', '#8a5a2c', '#b98d52'), 4, 2); n = 160 if what == 'dirt' else 2400; p = np.c_[R.rand(n, 2) * T, np.zeros(n)]; q, i = wrap(p); q[:, 2] = hf(q[:, 0], q[:, 1]) + (.02 + R.rand(n) * .03)[i]; instancer(nd, q, (R.rand(n) * 6.28)[i], (R.normal(size=(n, 2)) * .1)[i], R.uniform(.12, .42, n)[i])
        if what == 'litter':
            for c in range(2):
                fr = k.grid(lambda u, v: ((u - .5), (v - .5) * (1 - (2 * u - 1) ** 2) ** .6 * .62, .12 * math.sin(u * 5 + c) + .2 * (v - .5) ** 2), 10, 5, leafcol('kuru' + str(c), '#4d2a12', '#8a5424', '#b8823e', .7)); n = 90; p = np.c_[R.rand(n, 2) * T, np.zeros(n)]; q, i = wrap(p, .8); q[:, 2] = hf(q[:, 0], q[:, 1]) + (.05 + .05 * R.rand(n))[i]; instancer(fr, q, (R.rand(n) * 6.28)[i], (R.normal(size=(n, 2)) * .2)[i], R.uniform(.25, .6, n)[i])
            sh = shoot(('#1c2808', '#4f6b14', '#a5b944'), 24); n = 1500; p = np.c_[R.rand(n * 3, 2) * T, np.zeros(n * 3)]; p = p[pn(p[:, 0], p[:, 1], 5, 3, 55) > .56]; n = len(p); q, i = wrap(p); q[:, 2] = hf(q[:, 0], q[:, 1]); instancer(sh, q, (R.rand(n) * 6.28)[i], (R.normal(size=(n, 2)) * .3)[i], R.uniform(.08, .16, n)[i])
    r = passes(1024, 1024, T, T, what); z = -r['z'][..., 0]; lo, hi = np.percentile(z, (1, 99.5)); h = np.clip((z - lo) / (hi - lo), 0, 1); ao = r['ao'][..., 0]
    print('AO', ao.min(), ao.max(), 'z', lo, hi); c = r['col'][..., :3]; save_np(np.dstack([c, h]), os.path.join(OUT, what + '_albedo.png'))
    N = r['nrm'][..., :3]; N = N * np.sign(np.where(N[..., 2:] == 0, 1, N[..., 2:])); rgh = {'moss': .85, 'dirt': .9, 'pebbles': .5, 'litter': .88}[what] + (.5 - h) * .15
    save_np(np.dstack([N[..., 0] * .5 + .5, N[..., 1] * .5 + .5, rgh, np.clip(ao / np.percentile(ao, 99.5), 0, 1)]), os.path.join(OUT, what + '_nra.png'), False)
elif what in KATMAN:   # malzeme tabanlı katmanlar: (yükseklik, renk, pürüz)
    hf, mt, rgh = KATMAN[what](); ground(hf, mt, 640); r = passes(1024, 1024, T, T, what); z = -r['z'][..., 0]; lo, hi = np.percentile(z, (1, 99.5)); h = np.clip((z - lo) / (hi - lo + 1e-6), 0, 1); ao = r['ao'][..., 0]; save_np(np.dstack([r['col'][..., :3], h]), os.path.join(OUT, what + '_albedo.png')); N = r['nrm'][..., :3]; N = N * np.sign(np.where(N[..., 2:] == 0, 1, N[..., 2:])); save_np(np.dstack([N[..., 0] * .5 + .5, N[..., 1] * .5 + .5, rgh + (.5 - h) * .1, np.clip(ao / np.percentile(ao, 99.5), 0, 1)]), os.path.join(OUT, what + '_nra.png'), False)
elif what == 'foliage':
    def leaf(outline, cols, loc, sc=1., veins=6, curl=.05, name='yaprak'):
        """outline(t)->yarım genişlik, t 0..1 sap->uç; +y yönü"""
        k = Kit(False); m = M(name); mp = m.n('ShaderNodeUVMap') if 0 else None; vc = m.vcol(); sx = m.n('ShaderNodeSeparateColor'); m.put(sx.inputs[0], vc); u, v = sx.outputs[0], sx.outputs[1]
        a = m.math('ABSOLUTE', m.math('SUBTRACT', u, .5)); vein = m.math('PINGPONG', m.math('ADD', m.math('MULTIPLY', v, veins), m.math('MULTIPLY', a, -veins * .7)), .5); vk = m.ramp(vein, [(.0, 1.), (.09, 0.)]); mid = m.ramp(a, [(.0, 1.), (.035, 0.)]); vk = m.math('MAXIMUM', m.math('MULTIPLY', vk, .7), mid)
        n = m.noise(6, 6, .7); c = m.ramp(n, [(.3, hx(cols[0])), (.7, hx(cols[1]))]); c = m.mix(c, hx(cols[2]), vk); c = m.mix(c, hx(cols[3]), m.math('MULTIPLY', m.ramp(m.math('ADD', a, m.math('MULTIPLY', m.noise(12, 5, .7), .3)), [(.5, 0.), (.72, 1.)]), .7)); mt = m.done(c, .5, 0, m.bump(m.math('SUBTRACT', 1., vk), .5, .02))
        nu, nv = 24, 90; V = []; C = []
        for j in range(nv + 1):
            for i in range(nu + 1): uu, vv = i / nu, j / nv; w = outline(vv, 1 if uu > .5 else -1); x = (uu - .5) * 2 * w; V.append((loc[0] + x * sc, loc[1] + vv * sc, loc[2] + curl * (abs(uu - .5) * 2) ** 1.5 * sc * .8 - curl * .3 * vv ** 2)); C.append((uu, vv, 0, 1))
        f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        me = bpy.data.meshes.new('l'); me.from_pydata(V, [], f); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array(C, np.float32).ravel()); me.materials.append(mt); me.shade_smooth(); return link(bpy.data.objects.new('l', me))
    k = Kit(True)
    def frond(ox, col, n, dens, sharp, lw_):
        m = M('egrelti'); nn = m.noise(5, 5); mt = m.done(m.mix(m.ramp(nn, [(.3, hx(col[0])), (.7, hx(col[1]))]), hx('#b9a544'), m.math('MULTIPLY', m.ramp(m.noise(3, 4), [(.55, 0.), (.8, 1.)]), .5)), .5, 0, m.bump(m.noise(30, 3), .2, .005)); st = plain('#6b5a26', .6)
        k.tube([(ox + .5, .01, 0), (ox + .5, 1.0, .02), (ox + .5, 1.96, 0)], [.018, .011, .004], st, 6, 3); V = []; F = []
        for i in range(n):
            t = i / n; y = .12 + 1.8 * t; L = .47 * (math.sin(math.pi * min(1, .22 + .80 * t)) ** .75) * (1 if t > .06 else .7)
            for s_ in (-1, 1):
                a = math.radians(18 + 34 * t); d = np.array([s_ * math.cos(a), math.sin(a)]); q = np.array([-d[1] * s_, d[0] * s_]); npn = dens
                for j in range(npn):   # yaprakçık dişleri
                    tt = j / npn; b = np.array([ox + .5, y + s_ * .012]) + d * L * tt; ll = lw_ * (1 - tt) ** .6 * (L / .47) ** .4 + .005
                    for q_ in (-1, 1):
                        e = q * q_ * ll + d * ll * sharp; w = d * L / npn * .62; z = .01 + .012 * R.rand(); kk = len(V); V += [(*(b - w * .75), z), (*(b + w * .75), z), (*(b + e * .65 + w * .65), z + .008), (*(b + e * .65 - w * .5), z + .008), (*(b + e), z - .004)]; F += [(kk, kk + 1, kk + 2, kk + 3), (kk + 3, kk + 2, kk + 4)]
        me = bpy.data.meshes.new('fr'); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.materials.append(mt); o = link(bpy.data.objects.new('fr', me))
        for p in me.polygons:
            if p.normal.z < 0: p.flip()
    frond(0, ('#2c5216', '#5d8a2a'), 17, 17, .25, .043); frond(1, ('#3d5c12', '#86a336'), 13, 14, .5, .055)
    # çim şeritleri
    for i in range(6): leaf(lambda t, s_: .066 * (1 - t ** 3) * (.6 + .4 * min(1, t * 5)), [('#3f5a14', '#7d9634', '#a9b95c', '#c2ae62'), ('#4c6418', '#94a63c', '#bcc66c', '#b89a50'), ('#33501a', '#668a32', '#93aa54', '#a8a050')][i % 3], (2.09 + .164 * i, .01, 0), 1.98 / 1, 1, .02, f'cim{i}').scale = (.5, 1, 1)
    for o in list(bpy.data.objects):
        if o.name.startswith('l') and o.scale[0] == .5: o.scale[0] = 1; pass
    # yosun öbekleri (yandan görünüş): y yukarı
    for ox, oy, cols, lw, ll in ((3, 0, ('#26340b', '#66851a', '#cbd85e'), .1, .42), (3, 1, ('#22380f', '#4f7d22', '#a6c750'), .05, .55)):
        for i in range(17):
            o = shoot(cols, 30, 1, lw, ll, .8 if oy == 0 else .5); h = R.uniform(.45, .85); x = ox + .24 + .52 * (i + .5) / 17; o.rotation_euler = (-math.pi / 2 , 0, 0); o.scale = (h * .5, h * .5, h); o.location = (x, oy + .015, .03 * i % .2); o.rotation_euler.z = 0; o.rotation_euler.y = 0; o.rotation_euler = (Matrix.Rotation(-(x - ox - .5) * .75, 3, 'Z') @ Matrix.Rotation(-math.pi / 2, 3, 'X')).to_euler()
    # yonca
    for j in range(3):
        a = 2 * math.pi * j / 3
        o = leaf(lambda t, s_: .5 * max(0., math.sin(math.pi * min(1, t * .93 + .02)) ** .8 * (.55 + .55 * t)) + .02 * (1 - t), ('#2f5c1c', '#4f8a2e', '#9cc46a', '#7fb04a'), (0, -.01, .01 * j), .46, 7, .06, 'yonca'); o.location = (.5, 2.5, 0); o.rotation_euler.z = a
    lob = lambda t, s_: .30 * math.sin(math.pi * min(1, .06 + .94 * t)) ** .7 * (.68 + .34 * math.cos(t * 6 * math.pi * 1.15 + (.4 if s_ > 0 else 0))) + .01
    leaf(lob, ('#7a4316', '#b9752c', '#e0b068', '#4d2a10'), (1.5, 2.03, 0), .94, 6, .10, 'mese'); leaf(lambda t, s_: .30 * math.sin(math.pi * t ** .75) ** .8 + .006 + .012 * math.sin(t * 90), ('#a87a1c', '#d8ac3a', '#efd48a', '#7a4a16'), (2.5, 2.03, 0), .94, 9, .08, 'hus')
    # çiçek
    for j in range(5): o = leaf(lambda t, s_: .33 * math.sin(math.pi * min(1, .1 + .86 * t)) ** .7, ('#e8e2ee', '#fbf8ff', '#b88ac0', '#ffffff'), (0, .04, .008 * j), .42, 5, .08, 'cicek'); o.location = (3.5, 2.5, 0); o.rotation_euler.z = 2 * math.pi * j / 5
    k.ball(.06, (3.5, 2.5, .03), plain('#e0b52c', .8), sub=2)
    leaf(lambda t, s_: .42 * (1 - t) ** .8 * (.75 + .35 * math.cos(t * 9)) * min(1, t * 9 + .3), ('#1f3f16', '#3f6a28', '#a8bd74', '#2c4a1a'), (.5, 3.03, 0), .92, 6, .06, 'sarmasik')
    k.tube([(1.5, 3.02, 0), (1.47, 3.4, .02), (1.55, 3.95, 0)], [.02, .014, .004], bark(moss=0.), 6, 3)
    for y, dx in ((.25, -.3), (.35, .33), (.5, -.25), (.62, .24), (.75, -.14)): k.tube([(1.49, 3 + y, 0), (1.5 + dx * .6, 3 + y + .12, .01), (1.5 + dx, 3 + y + .17, 0)], [.011, .008, .003], bark(moss=0.), 5, 2)
    # bonzai yaprak öbeği
    lf = [leaf(lambda t, s_: .3 * math.sin(math.pi * t) ** .8 + .004, c, (0, 0, 0), .15, 5, .1, 'oy') for c in (('#33541a', '#5b8226', '#a4bb60', '#3c5c1c'), ('#4a6a1c', '#82a032', '#bccb74', '#8a8a30'))]
    for i in range(330):
        r_, a = .36 * math.sqrt(R.rand()), R.rand() * 6.28; o = bpy.data.objects.new('y', lf[i % 2].data); link(o); o.location = (2.5 + r_ * math.cos(a), 3.5 + r_ * math.sin(a), .3 * (1 - (r_ / .42) ** 2) * R.rand()); o.rotation_euler = (R.normal() * .4, R.normal() * .4, a - math.pi / 2 + R.normal() * .6)
    for o in lf: o.hide_render = True
    # sporofitler
    for i in range(9): x = 3.12 + .66 * i / 8; h = R.uniform(.55, .9); k.tube([(x, 3.0, 0), (x + .02, 3 + h * .6, 0), (x + .05, 3 + h, 0)], .009, plain('#a4482a', .5), 5, 2); k.tube([(x + .045, 3 + h - .01, 0), (x + .07, 3 + h + .04, 0), (x + .10, 3 + h + .06, 0)], [.014, .026, .010], plain('#b8792c', .5), 7, 2)
    r = passes(2048, 2048, 4, 4, 'foliage', 32, True, .12); a = r['a'][..., 0]; c = r['col'][..., :3] / np.maximum(a, .02)[..., None]; N = r['nrm'][..., :3]; N = N * np.sign(np.where(N[..., 2:] == 0, 1, N[..., 2:])); ao = r['ao'][..., 0] / np.maximum(a, .02)
    ok = a > .5; c[~ok] = 0; N[~ok] = 0
    for st in (1, 1, 2, 2, 4, 4, 8, 8, 16, 16):   # kenar taşırma
        w = ok.astype(np.float32); ca = c * w[..., None]; na = N * w[..., None]; S = np.zeros_like(w); C_ = np.zeros_like(c); Nn = np.zeros_like(N)
        for dy, dx in ((0, st), (0, -st), (st, 0), (-st, 0)): S += np.roll(w, (dy, dx), (0, 1)); C_ += np.roll(ca, (dy, dx), (0, 1)); Nn += np.roll(na, (dy, dx), (0, 1))
        nw = (~ok) & (S > 0); c[nw] = (C_ / np.maximum(S, 1)[..., None])[nw]; N[nw] = (Nn / np.maximum(S, 1)[..., None])[nw]; ok |= nw
    save_np(np.dstack([c, a]), os.path.join(OUT, 'foliage_albedo.png')); save_np(np.dstack([N[..., 0] * .5 + .5, N[..., 1] * .5 + .5, np.clip(ao / np.percentile(ao[a > .5], 95), 0, 1)]), os.path.join(OUT, 'foliage_nra.png'), False)
elif what == 'table':
    me = bpy.data.meshes.new('t'); me.from_pydata([(-1, -1, 0), (5, -1, 0), (5, 5, 0), (-1, 5, 0)], [], [(0, 1, 2, 3)]); me.materials.append(wood('#a5713f', '#5b381c', 'Y', .35, .4, wear=False)); link(bpy.data.objects.new('t', me)); r = passes(1024, 1024, T, T, 'table', 8); save_np(r['col'][..., :3], os.path.join(OUT, 'table_albedo.png'))
print('TILE', what, flush=True)
