"""Ortak yardımcılar: sahne, düğüm malzemeleri, geometri kurucuları, gürültü ve Cycles pişirme."""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yol import WORK, bul, OYUN, PROJE
os.makedirs(WORK, exist_ok=True)

# ---------------------------------------------------------------- sahne
def reset(samples=64, threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 3
    s.cycles.transparent_max_bounces = 12
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    if threads:
        s.render.threads_mode = 'FIXED'; s.render.threads = threads
    s.view_settings.view_transform = 'Standard'
    return s

def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob); return ob

def select_only(obs, active=None):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = active or obs[-1]

def join(obs, name):
    if len(obs) > 1:
        select_only(obs, obs[0]); bpy.ops.object.join()
    o = obs[0]; o.name = name; o.data.name = name
    return o

def bake_xform(o):
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); return o

# ---------------------------------------------------------------- malzeme
class M:
    """Düğüm tabanlı malzeme. color/rough/metal/emit ayrı tutulur ki aynı malzeme hem güzel
    görüntü üretsin hem de kanal kanal (EMIT) pişirilebilsin."""
    all = {}
    def __init__(s, name):
        s.mat = bpy.data.materials.new(name); s.mat.use_nodes = True
        s.nt = s.mat.node_tree; s.nt.nodes.clear()
        s.out = s.nt.nodes.new('ShaderNodeOutputMaterial')
        s.bsdf = s.nt.nodes.new('ShaderNodeBsdfPrincipled')
        s.nt.links.new(s.bsdf.outputs[0], s.out.inputs[0])
        s.em = s.nt.nodes.new('ShaderNodeEmission')
        s.ch = dict(color=(.5, .5, .5, 1), rough=.6, metal=0., emit=0.)
        s._co = {}
        M.all[s.mat.name] = s
    @classmethod
    def al(cls, mat):   # dışarıdan gelen malzemeyi kanal kanal pişirilebilir yapar
        s = cls.__new__(cls); s._co = {}; b = None
        if mat and mat.use_nodes: b = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b: s.__init__(mat.name if mat else 'duz'); s.done(tuple(mat.diffuse_color) if mat else (.6, .6, .6, 1), .6); return s.mat
        s.mat = mat; s.nt = mat.node_tree; s.bsdf = b; s.out = next(n for n in s.nt.nodes if n.type == 'OUTPUT_MATERIAL'); s.em = s.nt.nodes.new('ShaderNodeEmission'); g = lambda ad: (lambda q: q.links[0].from_socket if q.links else (tuple(q.default_value) if hasattr(q.default_value, '__len__') else q.default_value))(b.inputs[ad]); e = g('Emission Color'); k = b.inputs['Emission Strength'].default_value
        s.ch = dict(color=g('Base Color'), rough=g('Roughness'), metal=g('Metallic'), emit=(e if isinstance(e, bpy.types.NodeSocket) else sum(e[:3]) / 3 * k) if k else 0.); M.all[mat.name] = s; return mat
    def n(s, t, **kw):
        n = s.nt.nodes.new(t)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif v is not None:
            if hasattr(sock.default_value, '__len__') and not hasattr(v, '__len__'): v = (v, v, v, 1)[:len(sock.default_value)]
            if hasattr(sock.default_value, '__len__') and len(v) == 3 and len(sock.default_value) == 4: v = (*v, 1)
            sock.default_value = v
    def co(s, scale=(1, 1, 1), rot=(0, 0, 0), kind='Object'):
        key = (kind, tuple(scale), tuple(rot))
        if key in s._co: return s._co[key]
        tc = s.n('ShaderNodeTexCoord'); mp = s.n('ShaderNodeMapping')
        s.nt.links.new(tc.outputs[kind], mp.inputs[0]); mp.inputs['Scale'].default_value = scale
        mp.inputs['Rotation'].default_value = rot
        s._co[key] = mp.outputs[0]; return mp.outputs[0]
    def noise(s, scale=5, detail=6, rough=.55, vec=None, dist=0, color=False):
        n = s.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist
        s.put(n.inputs['Vector'], vec or s.co()); return n.outputs['Color' if color else 0]
    def voro(s, scale=5, vec=None, feature='F1', out='Distance', rnd=1):
        n = s.n('ShaderNodeTexVoronoi', feature=feature); n.inputs['Scale'].default_value = scale
        n.inputs['Randomness'].default_value = rnd
        s.put(n.inputs['Vector'], vec or s.co()); return n.outputs[out]
    def wave(s, scale=5, dist=2, vec=None, detail=3, axis='X', kind='BANDS'):
        n = s.n('ShaderNodeTexWave', wave_type=kind)
        if kind == 'BANDS': n.bands_direction = axis
        else: n.rings_direction = axis
        n.inputs['Scale'].default_value = scale; n.inputs['Distortion'].default_value = dist; n.inputs['Detail'].default_value = detail
        s.put(n.inputs['Vector'], vec or s.co()); return n.outputs['Fac']
    def ramp(s, f, stops, interp='LINEAR'):
        n = s.n('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = interp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops):
            e.position = p; e.color = (c, c, c, 1) if not hasattr(c, '__len__') else (*c[:3], 1)
        s.put(n.inputs[0], f); return n.outputs[0]
    def mix(s, a, b, f, mode='MIX'):
        n = s.n('ShaderNodeMixRGB', blend_type=mode); s.put(n.inputs[0], f); s.put(n.inputs[1], a); s.put(n.inputs[2], b); return n.outputs[0]
    def math(s, op, a, b=None, c=None, clamp=False):
        n = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); s.put(n.inputs[0], a)
        if b is not None: s.put(n.inputs[1], b)
        if c is not None: s.put(n.inputs[2], c)
        return n.outputs[0]
    def hsv(s, c, h=.5, sat=1, v=1):
        n = s.n('ShaderNodeHueSaturation'); s.put(n.inputs['Color'], c)
        for k, x in (('Hue', h), ('Saturation', sat), ('Value', v)): s.put(n.inputs[k], x)
        return n.outputs[0]
    def normal(s, axis='Z', kind='Normal'):
        g = s.n('ShaderNodeNewGeometry'); x = s.n('ShaderNodeSeparateXYZ'); s.put(x.inputs[0], g.outputs[kind]); return x.outputs[axis]
    def rand(s): return s.n('ShaderNodeObjectInfo').outputs['Random']
    def island(s): return s.n('ShaderNodeNewGeometry').outputs['Random Per Island']
    def vcol(s, name='Col'):
        n = s.n('ShaderNodeVertexColor', layer_name=name); return n.outputs[0]
    def ao(s, dist=.5, samples=8):
        n = s.n('ShaderNodeAmbientOcclusion', samples=samples); n.inputs['Distance'].default_value = dist; return n.outputs['AO']
    def edge(s, radius=.03, lo=.02, hi=.15):
        """kenar aşınması maskesi: bevel normali ile yüzey normalinin sapması"""
        b = s.n('ShaderNodeBevel', samples=6); b.inputs[0].default_value = radius
        g = s.n('ShaderNodeNewGeometry'); d = s.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        s.nt.links.new(b.outputs[0], d.inputs[0]); s.nt.links.new(g.outputs['Normal'], d.inputs[1])
        x = s.math('SUBTRACT', 1., d.outputs['Value'])
        r = s.n('ShaderNodeMapRange'); s.put(r.inputs[0], x); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi
        return r.outputs[0]
    def bump(s, h, strength=.5, dist=.02, prev=None):
        n = s.n('ShaderNodeBump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist
        s.put(n.inputs['Height'], h)
        if prev: s.put(n.inputs['Normal'], prev)
        return n.outputs[0]
    def done(s, color, rough=.6, metal=0., bump=None, emit=0., sss=0., trans=0., alpha=None, coat=0., sheen=0.):
        s.ch.update(color=color, rough=rough, metal=metal, emit=emit)
        b = s.bsdf.inputs
        s.put(b['Base Color'], color); s.put(b['Roughness'], rough); s.put(b['Metallic'], metal)
        if bump: s.put(b['Normal'], bump)
        if sss: b['Subsurface Weight'].default_value = sss; b['Subsurface Radius'].default_value = (.05, .08, .03); 
        if trans: b['Transmission Weight'].default_value = trans
        if coat: b['Coat Weight'].default_value = coat; b['Coat Roughness'].default_value = .12
        if sheen: b['Sheen Weight'].default_value = sheen
        if alpha is not None: s.put(b['Alpha'], alpha)
        if isinstance(emit, bpy.types.NodeSocket) or emit:
            s.put(b['Emission Color'], color); s.put(b['Emission Strength'], emit)
        return s.mat
    def mode(s, m):
        L = s.nt.links
        for l in list(s.out.inputs[0].links): L.remove(l)
        if m == 'beauty': L.new(s.bsdf.outputs[0], s.out.inputs[0]); return
        for l in list(s.em.inputs[0].links): L.remove(l)
        if m == 'color': s.put(s.em.inputs[0], s.ch['color'])
        elif m == 'emit': s.put(s.em.inputs[0], s.ch['emit'] if s.ch['emit'] else (0, 0, 0, 1))
        elif m == 'alpha': s.put(s.em.inputs[0], s.ch.get('alpha', 1.))
        elif m == 'orm':
            if not hasattr(s, '_orm'):
                c = s.n('ShaderNodeCombineColor'); s.put(c.inputs[0], s.ao(.9, 8)); s.put(c.inputs[1], s.ch['rough']); s.put(c.inputs[2], s.ch['metal']); s._orm = c.outputs[0]
            s.put(s.em.inputs[0], s._orm)
        L.new(s.em.outputs[0], s.out.inputs[0])

def all_modes(m):
    for x in M.all.values(): x.mode(m)

# ---------------------------------------------------------------- gürültü (numpy)
def _h(ix, iy, seed):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 1442695040888963) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.
def vnoise(x, y, seed=0):
    ix, iy = np.floor(x), np.floor(y); fx, fy = x - ix, y - iy
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    a, b, c, d = _h(ix, iy, seed), _h(ix + 1, iy, seed), _h(ix, iy + 1, seed), _h(ix + 1, iy + 1, seed)
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
def fbm(x, y, oct=4, seed=0, gain=.5):
    s = 0; a = 1; t = 0
    for i in range(oct):
        s = s + a * vnoise(x * 2 ** i + 17.3 * i, y * 2 ** i - 9.1 * i, seed + i); t += a; a *= gain
    return s / t
def cells(x, y, seed=0, jitter=.85):
    """voronoi: en yakın mesafe, ikinci mesafe, hücre rastgelesi"""
    ix, iy = np.floor(x), np.floor(y)
    d1 = np.full(x.shape, 9.); d2 = np.full(x.shape, 9.); r = np.zeros(x.shape)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy
            px = cx + .5 + (_h(cx, cy, seed) - .5) * jitter; py = cy + .5 + (_h(cx, cy, seed + 7) - .5) * jitter
            d = np.hypot(x - px, y - py); m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d)); r = np.where(m, _h(cx, cy, seed + 13), r); d1 = np.where(m, d, d1)
    return d1, d2, r
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- geometri
class Kit:
    """hi=True: yüksek çözünürlük (pahlı kenar, fazla bölüm). hi=False: oyun ağı."""
    def __init__(s, hi): s.hi = hi; s.obs = []
    def add(s, me_or_verts, faces=None, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0, smooth_=True, sub=0, name='p', scale=None):
        if faces is not None:
            me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in me_or_verts], [], faces); me.validate()
        else: me = me_or_verts
        o = bpy.data.objects.new(name, me); link(o)
        o.location = loc; o.rotation_euler = rot
        if scale: o.scale = scale
        if mat: me.materials.append(mat)
        if sub:
            m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub + (1 if s.hi else 0)
        if bevel and s.hi:
            m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(35)
        bpy.context.view_layer.update()
        if o.modifiers:
            dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = nm
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=math.radians(38 if smooth_ else 5))
        s.obs.append(o); return o
    def box(s, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=.03, taper=1., warp=0, seed=0):
        x, y, z = [a / 2 for a in size]; r = random.Random(seed)
        v = [[sx * x * (taper if sz > 0 else 1), sy * y * (taper if sz > 0 else 1), sz * z] for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if warp: v = [[c + r.uniform(-warp, warp) for c in p] for p in v]
        f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return s.add(v, f, mat, loc, rot, bevel)
    def lathe(s, prof, seg=16, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0, wob=None, scale=None):
        """prof: [(yarıçap, z)...]"""
        seg = seg * 3 if s.hi else seg
        if s.hi:   # profili Catmull-Rom ile inceltme
            p = [prof[0]] + list(prof) + [prof[-1]]; q = []
            for i in range(1, len(p) - 2):
                for k in range(3):
                    t = k / 3; a, b, c, d = [np.array(p[i + j]) for j in (-1, 0, 1, 2)]
                    q.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3)))
            prof = [(max(0, r), z) for r, z in q] + [prof[-1]]
        v = []; f = []
        for r, z in prof:
            for k in range(seg):
                a = 2 * math.pi * k / seg; w = wob(a, z) if wob else 1
                v.append((r * w * math.cos(a), r * w * math.sin(a), z))
        n = len(prof)
        for i in range(n - 1):
            for k in range(seg): f.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
        if prof[0][0] > .001: f.append(tuple(range(seg))[::-1])
        if prof[-1][0] > .001: f.append(tuple((n - 1) * seg + k for k in range(seg)))
        me = bpy.data.meshes.new('l'); me.from_pydata(v, [], f)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
        return s.add(me, None, mat, loc, rot, bevel, scale=scale)
    def cyl(s, r, h, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, seg=12, bevel=.02, r2=None):
        seg = seg * 3 if s.hi else seg; r2 = r if r2 is None else r2
        v = [(r_ * math.cos(2 * math.pi * k / seg), r_ * math.sin(2 * math.pi * k / seg), z) for r_, z in ((r, -h / 2), (r2, h / 2)) for k in range(seg)]
        f = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
        return s.add(v, f, mat, loc, rot, bevel)
    def tube(s, path, r, mat=None, seg=8, sm=3, loc=(0, 0, 0), closed=False, rot=(0, 0, 0)):
        """yol boyunca boru; r sayı ya da nokta başına liste"""
        P = [Vector(p) for p in path]; R = r if hasattr(r, '__len__') else [r] * len(P)
        sm = sm * 2 if s.hi else sm; seg = seg * 2 if s.hi else seg
        Q = []; RR = []; n = len(P)
        for i in range(n if closed else n - 1):
            g = (lambda j: P[j % n]) if closed else (lambda j: P[max(0, min(n - 1, j))])
            for k in range(sm):
                t = k / sm; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
                Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3)); RR.append(R[i] * (1 - t) + R[(i + 1) % n] * t)
        if not closed: Q.append(P[-1]); RR.append(R[-1])
        v = []; f = []; m = len(Q); up = None
        for i in range(m):
            t = (Q[(i + 1) % m] - Q[i - 1]) if closed else (Q[min(m - 1, i + 1)] - Q[max(0, i - 1)]); t.normalize()
            if up is None: up = t.orthogonal()
            up = (up - t * up.dot(t)).normalized(); si = t.cross(up)
            for k in range(seg):
                a = 2 * math.pi * k / seg; v.append(Q[i] + (up * math.cos(a) + si * math.sin(a)) * RR[i])
        for i in range(m if closed else m - 1):
            j = (i + 1) % m
            for k in range(seg): f.append((i * seg + k, i * seg + (k + 1) % seg, j * seg + (k + 1) % seg, j * seg + k))
        if not closed: f += [tuple(range(seg))[::-1], tuple((m - 1) * seg + k for k in range(seg))]
        return s.add(v, f, mat, loc, rot)
    def ball(s, r, loc=(0, 0, 0), mat=None, scale=(1, 1, 1), sub=2, rot=(0, 0, 0)):
        me = bpy.data.meshes.new('b'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub + (2 if s.hi else 0), radius=r); bm.to_mesh(me); bm.free()
        return s.add(me, None, mat, loc, rot, scale=scale)
    def yonta(s, r, f, loc=(0, 0, 0), mat=None, sub=5):
        """küreyi yontar: f(az, e) o yöndeki yarıçap çarpanı; az önden (+Y) yana açı (rad), e yükseliş (derece). Tasvir başı, taş, meyve, balon biçimler"""
        me = bpy.data.meshes.new('y'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.)
        for v in bm.verts: d = v.co.normalized(); v.co = d * r * f(math.atan2(d.x, d.y), math.degrees(math.asin(max(-1, min(1, d.z)))))
        bm.to_mesh(me); bm.free(); return s.add(me, None, mat, loc)
    def model(s, dosya, boy=1., yon=0., mat=None, kati=None):
        """hazır model dosyası (glb gltf obj fbx stl ply blend): taban z=0, ortalanır, yüksekliği boy olur; kendi malzemesiyle pişer. kati: 'kutu' | 'silindir' | 'yok' (verilmezse biçiminden seçilir)"""
        ek = dosya.rsplit('.', 1)[-1].lower(); once = set(bpy.data.objects); al = {'glb': bpy.ops.import_scene.gltf, 'gltf': bpy.ops.import_scene.gltf, 'fbx': bpy.ops.import_scene.fbx, 'obj': bpy.ops.wm.obj_import, 'stl': bpy.ops.wm.stl_import, 'ply': bpy.ops.wm.ply_import}
        if ek == 'blend':
            with bpy.data.libraries.load(dosya) as (a, b): b.objects = a.objects
            for o in b.objects: bpy.context.scene.collection.objects.link(o) if o.type == 'MESH' else None
        else: al[ek](filepath=dosya)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); yeni = [o for o in bpy.data.objects if o not in once]; P = []
        for o in yeni:
            if o.type != 'MESH' or not o.data.polygons: continue
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
            if me.uv_layers: me.uv_layers[0].name = 'UV'
            if o.matrix_world.determinant() < 0: me.flip_normals()
            if mat: me.materials.clear(); me.materials.append(mat)
            q = bpy.data.objects.new('m', me); link(q); P.append(q)
        for o in yeni: bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        if not P: raise SystemExit(f'{dosya}: içinde ağ yok')
        o = P[0] if len(P) == 1 else join(P, 'm'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(o.dimensions) * 1e-5); bm.to_mesh(o.data); bm.free()
        o.data.transform(Matrix.Rotation(yon, 4, 'Z')); c = np.array([v.co[:] for v in o.data.vertices]); a, b = c.min(0), c.max(0); f = boy / max(1e-6, b[2] - a[2]); o.data.transform(Matrix.Scale(f, 4) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2]))); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(38))
        for i, m in enumerate(o.data.materials): o.data.materials[i] = m if m and m.name in M.all else M.al(m)
        if not o.data.materials: o.data.materials.append(M.al(None))
        s.obs.append(o); x, y = (b[:2] - a[:2]) / 2 * f
        if not kati: q = np.array([v.co[:2] for v in o.data.vertices]); kati = 'silindir' if abs(x - y) < .07 * max(x, y) and np.hypot(q[:, 0], q[:, 1]).max() < 1.12 * max(x, y) else 'kutu'   # verilmezse biçiminden; içinden geçilsin istenirse 'yok'
        return dict(boxes=[(0, 0, float(x), float(y))]) if kati == 'kutu' else dict(cyl=[(0, 0, float(min(x, y)))]) if kati == 'silindir' else {}
    def tarama(s, dosya, at=(), kok=(0, 0, 0), yon=0., aci=40):
        """çok parçalı taranmış model, gerçek ölçüsü ve kendi dokusuyla. at: adında bunlar geçen parçalar atılır; kok: modelin orijin olacak noktası (metre). ASSETS satırının 5. alanı 'uv' olmalı"""
        import yol; e = set(bpy.data.objects); f = dosya if os.path.isabs(dosya) else os.path.join(yol.PROJE, 'blender', 'modeller', dosya)
        if not os.path.exists(f): raise SystemExit(f'{f} yok: gametor kaynak al {os.path.basename(f).rsplit(".", 1)[0]}')
        bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update(); P = []
        for o in [o for o in bpy.data.objects if o not in e]:
            if o.type == 'MESH' and not any(a in o.name for a in at):
                me = o.data.copy(); me.transform(o.matrix_world); q = bpy.data.objects.new('s', me); link(q); P.append(q)
                if me.uv_layers: me.uv_layers[0].name = 'UV'
            bpy.data.objects.remove(o)
        bpy.context.view_layer.update(); o = join(P, 's'); o.data.transform(Matrix.Rotation(yon, 4, 'Z') @ Matrix.Translation([-c for c in kok]))
        for i, m in enumerate(o.data.materials): o.data.materials[i] = m if m.name in M.all else M.al(m)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(aci)); s.obs.append(o); return o
    def grid(s, fn, nu, nv, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), thick=0):
        """fn(u,v)->(x,y,z) parametrik yüzey, isteğe bağlı kalınlık"""
        k = 3 if s.hi else 1; nu *= k; nv *= k
        v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        me = bpy.data.meshes.new('g'); me.from_pydata([tuple(p) for p in v], [], f)
        if thick:
            o = bpy.data.objects.new('t', me); link(o); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick; m.offset = 0
            dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        return s.add(me, None, mat, loc, rot)

# ---------------------------------------------------------------- pişirme
def img_np(img):
    a = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)
def save_np(a, path, color=True):
    """a: (h,w,c) 0..1 doğrusal; color=True ise sRGB kodlanır. Satırlar Blender düzeninde (alttan üste) gelir, PNG üstten yazılır."""
    h, w = a.shape[:2]; o = np.ones((h, w, 4), np.float32); o[..., :a.shape[2]] = a
    if color:
        c = np.clip(o[..., :3], 0, 1); o[..., :3] = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - .055)
    img = bpy.data.images.new('_o', w, h, alpha=True, float_buffer=False); img.colorspace_settings.name = 'Non-Color'
    img.alpha_mode = 'CHANNEL_PACKED'
    img.pixels.foreach_set(np.clip(o, 0, 1).ravel()); img.filepath_raw = path; img.file_format = 'PNG'; img.save(); bpy.data.images.remove(img)

def bake(low, his, size, btype, samples, margin=8, extr=.04, normal_space='TANGENT', filters=None, clear=(0, 0, 0, 1)):
    s = bpy.context.scene; s.cycles.samples = samples
    img = bpy.data.images.new('_b', size, size, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    img.generated_color = clear
    slots = []
    for sl in low.material_slots:
        nt = sl.material.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; nt.nodes.active = n; slots.append((nt, n))
    if his: select_only(list(his) + [low], low)
    else: select_only([low], low)
    kw = dict(type=btype, margin=margin, use_clear=False)
    if his: kw.update(use_selected_to_active=True, cage_extrusion=extr, max_ray_distance=extr * 3)
    if btype == 'NORMAL': kw['normal_space'] = normal_space
    if filters: kw['pass_filter'] = filters
    bpy.ops.object.bake(**kw)
    a = img_np(img).copy()
    for nt, n in slots: nt.nodes.remove(n)
    bpy.data.images.remove(img); return a

def oidn(a):
    """yapay zekâ ışık temizleyici (Intel OIDN, Blender'ın içinde): az örnekle pişen ışıktaki lekeleri siler, gölge kenarını korur"""
    import tempfile; h, w = a.shape[:2]; d = tempfile.mkdtemp(); s = bpy.data.scenes.new('oidn')
    try:
        q = np.ones((h, w, 4), np.float32); q[..., :3] = a[..., :3]; im = bpy.data.images.new('_oidn', w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(q.ravel()); im.update()
        s.use_nodes = True; n = s.node_tree.nodes; n.clear(); i = n.new('CompositorNodeImage'); i.image = im; e = n.new('CompositorNodeDenoise'); e.use_hdr = True; o = n.new('CompositorNodeComposite'); s.node_tree.links.new(i.outputs[0], e.inputs[0]); s.node_tree.links.new(e.outputs[0], o.inputs[0])
        r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = f'{d}/a.exr'; s.view_settings.view_transform = 'Raw'; bpy.ops.render.render(write_still=True, scene=s.name)
        g = bpy.data.images.load(f'{d}/a.exr'); g.colorspace_settings.name = 'Non-Color'; c = img_np(g)[..., :3].copy(); bpy.data.images.remove(g); bpy.data.images.remove(im); return np.maximum(c, 0).astype(a.dtype)
    finally:
        bpy.data.scenes.remove(s); import shutil; shutil.rmtree(d, ignore_errors=True)
def denoise(a, sigma=1.2, r=2):
    """hafif kenar korumalı süzgeç (pişirilmiş ışık için)"""
    lum = np.log(a[..., :3].mean(-1) + .02); out = np.zeros_like(a); W = np.zeros(lum.shape)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            b = np.roll(a, (dy, dx), (0, 1)); l = np.roll(lum, (dy, dx), (0, 1))
            w = math.exp(-(dx * dx + dy * dy) / (2 * sigma * sigma)) * np.exp(-((l - lum) / .35) ** 2)
            out += b * w[..., None]; W += w
    return out / W[..., None]
