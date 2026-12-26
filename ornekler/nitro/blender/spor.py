"""Nitro'nun arabası. Gövde ve jant: "Car Concept", © 2024 Darmstadt Graphics Group GmbH (Eric Chadwick), CC BY 4.0,
https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept (aslı: Unity Fan, CC0). Değişiklikler: logolar, plaka ve dokular çıkarıldı;
oran, arka yüz (ışık bandı, ızgara, egzoz, difüzör, ördek kuyruğu), ön hava girişleri ve malzemeler yeniden yapıldı.
Eksenler hazir_arac.py gibi: ön +Y, orijin yerde, dingillerin tam ortasında."""
import yol
from hazir_arac import *
from hazir_arac import boya, plastik, duz, camm, stop, lastik, torna
from mathutils.bvhtree import BVHTree
DOSYA = os.path.join(yol.PROJE, 'blender', 'modeller', 'kavram_araba.glb')
EN = .915; ORTA = -.086   # yanal daraltma; dingil ortası (kaynakta y)
AKS = 1.400; IZ = 1.79; R = .384
CT = lambda: duz('#0c0d0f', .22, coat=.6)   # parlak siyah alt parçalar
IZG = lambda: duz('#050506', .7)

def oku():
    """parça adı -> (V, N, T): araç eksenlerinde"""
    once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=DOSYA); bpy.context.view_layer.update(); O = {}
    yeni = [o for o in bpy.data.objects if o not in once]
    for o in yeni:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); n = len(me.vertices); V = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles]); N = np.zeros((n, 3)); L = np.array([l.vertex_index for l in me.loops]); C = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', C); np.add.at(N, L, C.reshape(-1, 3)); mt = np.array([p.material_index for p in me.polygons]); ti = mt[np.array([t.polygon_index for t in me.loop_triangles])]
        W = np.array(o.matrix_world); teker = o.name.startswith('Wheel') or o.name.startswith('Mesh_')
        if not teker: V = V @ W[:3, :3].T + W[:3, 3]; N = N @ np.linalg.inv(W[:3, :3]); V = (V - (0, ORTA, 0)) * (-EN, -1, 1); N = N * (-1 / EN, -1, 1)
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; O[o.name] = (V, N, T, ti)
    for o in yeni: bpy.data.objects.remove(o)
    return O
_o = {}
def parca(): return _o.setdefault('p', None) or _o.update(p=oku()) or _o['p']

def siklas(A, en, yer=None):   # camın içini nokta nokta boyamak için ağı sıklaştır
    V, N, T = A
    while True:
        w = V[T]; e = np.stack([np.linalg.norm(w[:, i] - w[:, (i + 1) % 3], axis=1) for i in range(3)], 1); m = e.max(1) > en
        if yer is not None: m &= yer(w)
        if not m.any() or len(T) > 260000: return V, N, T
        # bütün uzun üçgenleri en uzun kenarından böl
        X = T[m]; j = e[m].argmax(1); r = np.arange(len(X)); a, b, c = X[r, j], X[r, (j + 1) % 3], X[r, (j + 2) % 3]; n0 = len(V); mv, mn = (V[a] + V[b]) / 2, N[a] + N[b]; mn /= np.maximum(np.linalg.norm(mn, axis=1), 1e-9)[:, None]
        V = np.concatenate([V, mv]); N = np.concatenate([N, mn]); q = n0 + r; T = np.concatenate([T[~m], np.stack([a, q, c], 1), np.stack([q, b, c], 1)])

@mat
def cam_ic():
    """opak pişen cam: içeriden görünen döşeme 'ic' renginde"""
    m = M('arac_camic'); t = m.n('ShaderNodeAttribute', attribute_name='ic').outputs['Color']; return m.done(t, .04, 0, coat=.6)
IC = (('SeatsColor1', (.30, .060, .018)), ('DashSides', (.22, .042, .013)), ('DoorL03', (.24, .045, .014)), ('DoorR03', (.24, .045, .014)), ('DoorL05', (.24, .045, .014)), ('DoorR05', (.24, .045, .014)), ('DoorL04', (.24, .045, .014)), ('DoorR04', (.24, .045, .014)), ('Wheel01', (.22, .04, .012)), ('SeatsColor2', (.030, .031, .034)), ('Dash', (.018, .019, .021)))
def cam(k, P):
    ic = [(a, P[a]) for a in P if a.startswith('Interior') and 'RearHatch' not in a]; V, T, C = [], [], []; n = 0
    for a, (v, _, t, _) in ic: V.append(v); T.append(t + n); n += len(v); C += [next((c for s, c in IC if s in a), (.012, .0125, .014))] * len(t)
    V, T, C = np.concatenate(V), np.concatenate(T), np.array(C); bvh = BVHTree.FromPolygons(V.tolist(), T.tolist()); L = np.array((.25, -.1, .96))
    for ad, yon in (('BodyWindshield', (0, -1., -.38)), ('BodyRearwindow', (0, 1., -.42)), ('BodyWindowsRearSides', None), ('BodyDoorLWindow', None), ('BodyDoorRWindow', None)):
        v, nr, t = siklas(P[ad][:3], .014 if k.hi else 9.); nr = np.where((nr[:, 2] > 0)[:, None] | (np.abs(nr[:, 2:3]) < .02), nr, -nr); r = np.zeros((len(v), 4), np.float32); r[:, 3] = 1
        if k.hi:
            for i, (p, q) in enumerate(zip(v, nr)):
                d = np.array(yon if yon else (-np.sign(p[0]), 0, -.40)) - q * .35; d /= np.linalg.norm(d); h = bvh.ray_cast(Vector(p + d * .015), Vector(d), 3.); c = np.array((.004, .0045, .005))
                if h[0] is not None: m = np.array(h[1]); m = m if m @ d < 0 else -m; u = bvh.ray_cast(h[0] + h[1] * 0 + Vector(m) * .01, Vector((0, 0, 1)), .5); c = C[h[2]] * (.30 + .70 * max(0., m @ L)) * (.55 if u[0] is not None and u[3] < .16 else 1.) * math.exp(-h[3] * .45) + .003
                r[i, :3] = c
        o = nesne(k, (v, nr, t), cam_ic(), 'cam')
        o.data.attributes.new('ic', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', r.ravel())

def spor(k):
    P = parca(); B = boya(temiz=True); S = SIYAH(); PR = PARLAK(); hi = k.hi; n0 = len(k.obs); al = lambda *a: birles(*[P[x][:3] for x in a])
    arka = lambda V: V[:, 1] < -1.45; on = lambda V: V[:, 1] > 1.75; X = lambda V: np.abs(V[:, 0]); Z = lambda V: V[:, 2]
    A = al('BodyRearPanelsColor1', 'BodyHood', 'BodyPillars', 'BodyDoorLColor1', 'BodyDoorRColor1', 'BodyDoorLMirrorColor1', 'BodyDoorRMirrorColor1'); D = al('BodyPanelsColor2', 'BodyDoorLColor2', 'BodyDoorRColor2')
    uc = lambda w: ((w[:, :, 1].min(1) < -1.3) & (w[:, :, 2].min(1) < .88) & (w[:, :, 2].max(1) > .36)) | ((w[:, :, 1].max(1) > 1.4) & (w[:, :, 2].min(1) < .50))   # kesim yapılacak ön ve arka yüz: kenar tırtıksız olsun
    e = .011; A = siklas(A, e, uc); D = siklas(D, e, lambda w: w[:, :, 1].min(1) < -1.5)
    def bol(sf, d, mt, duv=None):
        nonlocal A
        ic, A, kn = kes(A, sf(A[0]))
        if len(ic[2]) and mt: nesne(k, it(ic, d), mt)
        nesne(k, duvar(kn, d), duv or S); return ic
    # arka: boydan boya ışık bandı
    bant = lambda V: np.where(arka(V), cokgen(X(V), Z(V), [(-1, .742), (.60, .742), (.88, .775), (.985, .845), (.93, .850), (.80, .826), (.60, .812), (-1, .812)], .010), 1.); ic = bol(bant, .022, None)
    if len(ic[2]):
        V = ic[0]; led, dis, _ = kes(ic, cokgen(X(V), Z(V), [(-1, .766), (.60, .766), (.875, .798), (.955, .840), (.915, .836), (.79, .812), (.60, .790), (-1, .790)], .006)); nesne(k, it(led, .012), stop('#8a0508', 2.6, '#c01016')); nesne(k, it(dis, .022), PR)
    # ızgaralı koyu arka panel
    pan = [(-1, .545), (.62, .545), (.80, .600), (.875, .700), (.62, .690), (-1, .690)]; ic = bol(lambda V: np.where(arka(V), cokgen(X(V), Z(V), pan, .016), 1.), .050, IZG())
    yuz = BVHTree.FromPolygons(np.concatenate([P['BodyRearPanelsColor1'][0], P['BodyPanelsColor2'][0]]).tolist(), np.concatenate([P['BodyRearPanelsColor1'][2], P['BodyPanelsColor2'][2] + len(P['BodyRearPanelsColor1'][0])]).tolist())
    ony = BVHTree.FromPolygons(P['BodyHood'][0].tolist(), P['BodyHood'][2].tolist())
    ar = lambda x, z: yuz.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))[0]
    for i in range(6):   # yatay ince çıtalar
        z = .560 + i * .024; w = np.interp(z, [.545, .60, .69], [.60, .79, .84]); Q = [np.array(ar(x, z)) + (0, .026, 0) for x in np.linspace(-w, w, 13 if hi else 9)]; k.tube(Q, .0052, PR, 5, 2 if hi else 1)
    # alt arka: difüzör yuvası, egzoz
    def dbol(sf, d, mt):
        nonlocal D
        ic, D, kn = kes(D, sf(D[0])); len(ic[2]) and mt and nesne(k, it(ic, d), mt); nesne(k, duvar(kn, d), S)
    dbol(lambda V: np.where(V[:, 1] < -1.6, cokgen(X(V), Z(V), [(-1, -.2), (.70, -.2), (.60, .345), (-1, .345)], .02), 1.), .16, IZG())
    eg = lambda V: np.where(V[:, 1] < -1.5, cokgen(X(V), Z(V), [(.615, .375), (.86, .375), (.875, .47), (.835, .535), (.655, .535), (.60, .47)], .018), 1.); bol(eg, .045, IZG()); dbol(eg, .045, IZG())
    for sx in (-1, 1):
        r, ri = .062, .053; y = ar(sx * .73, .43); y = (y[1] if y else -1.98) - .018; o = torna(k, [(r - .004, 0), (r, .10), (r, .150), (r - .004, .156), (ri + .001, .154), (ri, .145), (ri - .002, .03), (0, .03)], 18, (sx * .73, y + .156, .432), (math.pi / 2, 0, 0), duz('#8b8f96', .2, .95)); o.data.materials.append(S)
        for p in o.data.polygons: c = p.center; p.material_index = int(math.hypot(c[0] - sx * .73, c[2] - .432) < ri - .0005 and c[1] > y + .012)
        _o['egz'] = (y, )
    k.box((1.18, .50, .02), (0, -1.76, .215), (-.24, 0, 0), IZG(), 0)
    for x in (-.50, -.30, -.10, .10, .30, .50): k.add(*_levha(x, [(-1.52, .115), (-1.98, .135), (-2.035, .20), (-1.99, .335), (-1.85, .300), (-1.52, .165)], .007), PR, bevel=.003)
    k.add(*_dudak(ar), CT())
    k.box((.09, .020, .020), (0, -1.985, .150), (0, 0, 0), stop('#8a0508', 2.6, '#c01016'), .004)
    # ördek kuyruğu: bagaj kenarını izleyen ince spoyler
    U = al('BodyRearPanelsColor1', 'BodyRearwindow', 'BodyTaillightsPanels'); ub = BVHTree.FromPolygons(U[0].tolist(), U[2].tolist()); us = lambda x, y: next(Vector((x, y, q[2])) for d in (0, .01, -.01, .02, .03, .05, .08, .12, .2) for q in [ub.ray_cast(Vector((x, y + d, 2.)), Vector((0, 0, -1)))[0]] if q is not None and q[2] > .6); xs = np.linspace(-.80, .80, 41 if hi else 17); V = []; m = 6
    for x in xs:
        c = (abs(x) / .80) ** 3.; ky = 1.735 - .10 * c; h = .062 * (1 - .75 * c); Q = [np.array(us(x, -ky + .16 - .06 * i)) for i in range(3)]; u = np.array((x, -ky - .125, Q[0][2] - .012 + h)); V += [Q[0] - (0, 0, .004), (Q[1] * .5 + (Q[0] + (u - Q[0]) * .36) * .5) + (0, 0, .004), u + (0, .012, .002), u - (0, 0, .004), u + (0, .014, -.016), Q[2] + (0, -.045, -.030)]
    k.add(V, [(i * m + e, i * m + (e + 1) % m, (i + 1) * m + (e + 1) % m, (i + 1) * m + e) for i in range(len(xs) - 1) for e in range(m)] + [tuple(range(m))[::-1], tuple((len(xs) - 1) * m + e for e in range(m))], CT())
    # ön hava girişleri
    of = lambda x, z: ony.ray_cast(Vector((x, 4, z)), Vector((0, -1, 0)))[0]
    bol(lambda V: np.where(on(V), cokgen(X(V), Z(V), [(-1, .185), (.50, .185), (.40, .330), (-1, .345)], .018), 1.), .060, IZG())
    bol(lambda V: np.where(on(V) | (V[:, 1] > 1.5), cokgen(X(V), Z(V), [(.63, .195), (.86, .215), (.93, .45), (.86, .46), (.72, .335), (.60, .30)], .018), 1.), .055, IZG())
    for i in range(4): z = .208 + i * .034; w = .47 - .022 * i; Q = [np.array(of(x, z) or (x, 2.3, z)) - (0, .028, 0) for x in np.linspace(-w, w, 9)]; k.tube(Q, .005, PR, 5, 2 if hi else 1)
    # kalan parçalar
    A_ = nesne(k, A, B, 'govde'); D_ = nesne(k, D, CT(), 'alt'); nk = [A_, D_]
    nk.append(nesne(k, al('BodyRoofPanel', 'BodyHoodTopgrill'), PR)); nk.append(nesne(k, al('BodyDoorLMirrorColor2', 'BodyDoorRMirrorColor2', 'BodyDoorLHandle02', 'BodyDoorRHandle02', 'BodyDoorLHandle01', 'BodyDoorRHandle01'), CT()))
    nk.append(nesne(k, al('BodyTaillightsPanels', 'BodyWindshieldGasket', 'BodyDoorLWindowGasket', 'BodyDoorRWindowGasket'), S)); nesne(k, al('BodyTaillights'), stop('#8a0508', 2.6, '#c01016')); nesne(k, al('BodyTurnsignalsRear'), stop('#8a0508', 1.4, '#c01016'))
    nesne(k, al('BodyHeadlights'), duz('#f4f7ff', .15, 0, 3.6)); nesne(k, al('BodyDoorLMirror', 'BodyDoorRMirror'), AYNA()); nesne(k, al('BodyUnderside'), IZG()); cam(k, P)
    for sx in (-1, 1):   # çamurluk içi
        for wy in (AKS, -AKS):
            n = 20 if hi else 14; a = [math.pi * (-.06 + 1.12 * i / n) for i in range(n + 1)]; V = [(sx * x, wy + math.cos(b) * .425, max(.13, R + math.sin(b) * .425)) for x in (.94, .60) for b in a] + [(sx * .60, wy, .2)]; F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)] + [(n + 1 + i, n + 2 + i, 2 * n + 2) for i in range(n)]
            c = np.array((sx * .9, wy, R)); W = np.array(V); F = [f if np.cross(W[f[1]] - W[f[0]], W[f[2]] - W[f[0]]) @ (c - W[f[0]]) > 0 else f[::-1] for f in F]; me = bpy.data.meshes.new('c'); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(IZG()); o = bpy.data.objects.new('c', me); link(o); k.obs.append(o)
    if not hi:   # düşük ağ: dıştan görünmeyen kıvrımlar atılır, her büyük parça kendi içinde sadeleşir
        gizli_at(k.obs[n0:], nk)
        for o, b in zip(nk, (12500, 3000, 700, 500, 700)): azalt(o, b)
        for o in k.obs:
            if o.name.startswith('cam'): azalt(o, 420 if len(o.data.polygons) > 1500 else 260)
            elif o not in nk and len(o.data.polygons) > 340: azalt(o, 340)
    return dict(boxes=[(0, 0, .97, 2.1)])
def _levha(x, nk, w):
    n = len(nk); return [(x + s * w, y, z) for s in (-1, 1) for y, z in nk], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
def _dudak(ar):   # difüzörün üstünde ince çerçeve
    V = []; xs = np.linspace(-.66, .66, 13)
    for x in xs: p = ar(x, .36); y = (p[1] if p else -1.99); V += [(x, y + .03, .338), (x, y - .022, .342), (x, y - .022, .358), (x, y + .03, .366)]
    n = len(xs); return V, [(i * 4 + e, i * 4 + (e + 1) % 4, i * 4 + 4 + (e + 1) % 4, i * 4 + 4 + e) for i in range(n - 1) for e in range(4)] + [(3, 2, 1, 0), tuple((n - 1) * 4 + e for e in range(4))]
def gizli_at(obs, kabuk):
    V, T = [], []; n = 0
    for o in obs: v = np.array([v.co[:] for v in o.data.vertices]); V.append(v); T += [[i + n for i in p.vertices] for p in o.data.polygons]; n += len(v)
    b = BVHTree.FromPolygons(np.concatenate(V).tolist(), T); g = (1 + 5 ** .5) / 2; Y = []
    for i in range(90): z = 1 - 1.55 * (i + .5) / 90; a = 2 * math.pi * i / g; q = math.sqrt(1 - z * z); Y.append(Vector((q * math.cos(a), q * math.sin(a), z)))   # yukarı ve yanlar, biraz da alt
    for o in kabuk:
        me = o.data; at = []
        for p in me.polygons:
            c = [p.center] + [me.vertices[i].co * .8 + p.center * .2 for i in p.vertices]; m = p.normal; gor = 0; en = 16   # kabuk: derz içine kıvrılan etek yalnız dar açıdan görünür, atılır
            for d in Y:
                if m.dot(d) > .06 and any(b.ray_cast(q + m * .0015, d)[0] is None for q in c): gor += 1
                if gor >= en: break
            if gor < en: at.append(p.index)
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in at], context='FACES'); bm.to_mesh(me); bm.free()
def azalt(o, ucgen):
    asil = None if len(o.data.polygons) <= ucgen else link(bpy.data.objects.new('asil', o.data.copy()))
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bm.to_mesh(me); bm.free()
    if len(me.polygons) > ucgen: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ucgen / len(me.polygons); m.use_collapse_triangulate = True; select_only([o]); bpy.ops.object.modifier_apply(modifier='d')
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(42))
    if asil:   # sadeleşen ağ, asıl yüzeyin normallerini taşır: panel boyunca ışık kırılmaz
        m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = asil; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'; select_only([o]); bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(asil)

# ---------------------------------------------------------------- teker: jant ve disk kaynaktan, lastik bizden
def _teker(ad, hedef=None):
    V, N, T, ti = parca()[ad]; return V * (-1, -1, 1), N * (-1, -1, 1), T, ti
def teker(k):
    V, N, T, ti = _teker('WheelFrontRRim'); J = [duz('#7d8288', .25, .9), duz('#1f2225', .28, .75)]
    for i in (0, 1):
        A = (V, N, T[ti == i]); u, q = np.unique(A[2], return_inverse=True); o = nesne(k, (V[u], N[u], q.reshape(-1, 3)), J[i], 'jant')
        if not k.hi: azalt(o, (420, 1150)[i])
    r, h, j = R, .140, .296; Pr = [(j - .004, -h * .80), (j + .012, -h * .95), (j + (r - j) * .45, -h), (r - .022, -h * .95), (r - .005, -h * .80)]
    torna(k, Pr + [(r - (.008 if abs(abs(q) - .44) < .05 or abs(q) < .05 else 0), h * q) for q in np.linspace(-.72, .72, 33)] + [(a, -b) for a, b in Pr[::-1]] if k.hi else Pr + [(r, -h * .5), (r, h * .5)] + [(a, -b) for a, b in Pr[::-1]], 32, (0, 0, 0), (0, math.pi / 2, 0), lastik())
    if k.hi:
        for i in range(80):
            a = 2 * math.pi * i / 80
            for s in (-1, 1): k.box((h * .34, .004, .012), (s * h * .70, math.cos(a) * (r - .0095), math.sin(a) * (r - .0095)), (a - math.pi / 2, 0, s * .25), SIYAH(), 0)
    v, n, t, _ = _teker('WheelFrontRBrakeDisc'); v = v * (1, 1.10, 1.10); o = nesne(k, (v, n, t), duz('#77797b', .32, .9), 'disk'); k.hi or azalt(o, 180)
    torna(k, [(j - .004, -h * .80), (j - .02, -h * .6), (.02, -h * .6)], 32 if k.hi else 16, (0, 0, 0), (0, math.pi / 2, 0), duz('#101011', .8)); return {}
def kaliper(k):
    V, N, T, _ = _teker('WheelFrontRBrakePad'); m = V[:, 1:].mean(0); a = math.pi - math.atan2(m[1], m[0]); c, s = math.cos(a), math.sin(a); D = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])   # arkaya (−Y) döndür: iki yanda da aynı yerde durur
    o = nesne(k, (V @ D.T * (1, 1.08, 1.08) - (.004, 0, 0), N @ D.T, T), duz('#c8261a', .35, coat=.5), 'kaliper'); k.hi or azalt(o, 420); return {}
SPOR = {'spor': (2048, spor, 27000, .015), 'teker_spor': (1024, teker, 2700, .010), 'kaliper_spor': (128, kaliper, 460, .008)}
