"""Lokma'nın yüzücüleri: üç yetişkin tatilci, gerçek insan oranında. Tişört + diz üstü şort, çıplak ayak; kumaş göğüsten aşağı ıslak. Yalnız CC0 parçalar."""
from hazir_karakter import *; import bmesh
def kumas(ad, renk, z0, dokuma=900, cizgi=None, kabart=None, kivrim=.32):
    """ıslak-kuru kumaş: z0 altında koyu ve parlak, üstünde mat; iplik dokusu, solma ve düşey kıvrımlar"""
    m = M('kumas_' + ad); m.kes = None; c = hx(renk); K = m.n('ShaderNodeSeparateXYZ'); m.put(K.inputs[0], m.co())
    if cizgi: c = m.mix(c, hx(cizgi), m.math('LESS_THAN', m.math('FRACT', m.math('MULTIPLY', K.outputs[2], 21.)), .3))
    c = m.mix(c, (*[x * .72 for x in hx(renk)[:3]], 1), m.math('MULTIPLY', m.noise(dokuma, 1), .35)); c = m.mix(c, (*[min(1, x * 1.18 + .02) for x in hx(renk)[:3]], 1), m.math('MULTIPLY', m.noise(7, 3), .22))
    w = m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', z0, K.outputs[2]), 14.), m.math('MULTIPLY', m.math('SUBTRACT', m.noise(9, 4), .5), 3.)); w = m.math('MINIMUM', m.math('MAXIMUM', w, 0.), 1.)   # su çizgisi düz değil, emilerek yükselir
    x = m.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); m.put(x.inputs[0], w); m.put(x.inputs[6], c); x.inputs[7].default_value = (.55, .57, .60, 1)
    m.done(x.outputs[2], m.math('SUBTRACT', .86, m.math('MULTIPLY', w, .30)), 0)
    v = m.n('ShaderNodeVectorMath', operation='MULTIPLY'); m.put(v.inputs[0], m.co()); v.inputs[1].default_value = (1., 1., .38); h = m.math('ADD', m.noise(16, 2, .5, vec=v.outputs[0], dist=.8), m.math('MULTIPLY', m.noise(46, 2, .5, vec=v.outputs[0], dist=.5), .28)); kn = None
    if kabart: i = m.n('ShaderNodeTexImage'); i.image = bpy.data.images.load(kabart, check_existing=True); i.image.colorspace_settings.name = 'Non-Color'; k = m.n('ShaderNodeNormalMap'); m.put(k.inputs['Color'], i.outputs[0]); kn = k.outputs[0]
    m.put(m.bsdf.inputs['Normal'], m.bump(h, kivrim, .05, kn)); return m.mat
def giysi(ad, renk, kabart=None, **q):
    def f(o, yer):
        z0 = yer['spine_03'].z + .06
        for v, n_ in [(v, v.normal.copy()) for v in o.data.vertices]: v.co += n_ * .005
        o.data.materials.clear(); o.data.materials.append(kumas(ad, renk, z0, kabart=kabart, **q)); [setattr(p, 'material_index', 0) for p in o.data.polygons]
    return f
def sort(ad, renk, serit=None, ust=None, **q):
    """kısa şortu diz üstüne uzatır: paça halkaları uyluk boyunca iner, bol durur"""
    def f(o, yer):
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active; G = {g.name: g.index for g in o.vertex_groups}; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update(); H_ = {v: v.normal.copy() for v in bm.verts}
        for v, n_ in H_.items(): v.co += n_ * (.004 if ust else .006 - .011 * min(1, max(0, (v.co.z - yer['pelvis'].z + .01) / .03)))
        E = {e for e in bm.edges if e.is_boundary}; L = []
        while E:   # açık kenar halkaları
            y = [E.pop()]; P = list(y)
            while y:
                for v in y.pop().verts:
                    for e in v.link_edges:
                        if e in E: E.remove(e); y.append(e); P.append(e)
            V = {v for e in P for v in e.verts}; L.append((sum((v.co for v in V), Vector()) / len(V), P, V))
        for s in 'lr':
            a, b = yer['thigh_' + s], yer['calf_' + s]; C = [q_ for q_ in L if q_[0].x * a.x > 0 and abs(q_[0].x) > .03 and q_[0].z < a.z and len(q_[2]) > 8]; c0, P, V = min(C, key=lambda q_: q_[0].z); zh = b.z + (a.z - b.z) * .26; ek = lambda z: a + (b - a) * ((z - a.z) / (b.z - a.z)); kay = (c0 - ek(c0.z)) * .5; gt = G.get('thigh_' + s); print('PACA', s, len(V), round(c0.z, 3), round(zh, 3), flush=True)
            K0 = {v: v.co.copy() for v in V}; ed = P; kok = {v: v for v in V}; n = 7
            for i in range(1, n + 1):
                R = bmesh.ops.extrude_edge_only(bm, edges=ed)['geom']; yeni = {v for v in R if isinstance(v, bmesh.types.BMVert)}; esk = {}
                for v in yeni:
                    for e in v.link_edges:
                        w = e.other_vert(v)
                        if w in kok and w not in yeni: esk[v] = kok[w]
                ed = [e for e in R if isinstance(e, bmesh.types.BMEdge) and all(v in yeni for v in e.verts)]
                for v, w in esk.items():
                    p = K0[w]; t = min(i, n) / n; ge = t * t * (3 - 2 * t); z = p.z + (zh - p.z) * t; r = p - ek(p.z) - kay; r.z = 0; ac = math.atan2(r.y, r.x); l = r.length; l = l * (1 - ge) + max(l * .98, .090) * ge + .004 * math.sin(min(1, t * 3) * math.pi / 2); l += .0035 * t * math.sin(ac * 5 + 1.3); r = r.normalized() * l; v.co = ek(z) + kay * (1 - t * .6) + r; v.co.z = z
                    d = v[dl]; top = sum(d.values()) or 1.; d2 = {k: x / top * (1 - t) for k, x in d.items()}; d2[gt] = d2.get(gt, 0) + t; d.clear()
                    for k, x in d2.items(): d[k] = x
                kok = esk
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); z0 = yer['spine_03'].z + .06; bel = yer['pelvis'].z + .1
        T = [[v for v in p.vertices] for p in me.polygons]; kom = parca_z(me) if ust else None; me.materials.clear(); me.materials.append(kumas(ad, renk, z0, 700, serit, **q)); ust and me.materials.append(kumas(ad + '_ust', ust[0], z0, kabart=ust[1]))
        for p in me.polygons: p.material_index = 1 if ust and kom[p.index] > bel else 0
        if ust: me.materials[1]['grup'] = 'ust'
        ortulu([x for x in bpy.data.objects if x.type == 'MESH' and x.data.materials and x.data.materials[0] and x.data.materials[0].name.startswith('kumas_')])
    return f
def ortulu(giy):
    """giysinin iyice altında kalan deri atılır: az üçgende kumaştan ten sızmaz. Kol, yaka ve paça ağızlarında pay kalır"""
    from mathutils import bvhtree; o = bpy.data.objects['p']; V, F = [], []
    for g in giy: b = len(V); V += [v.co.copy() for v in g.data.vertices]; F += [[b + i for i in p.vertices] for p in g.data.polygons]
    T = bvhtree.BVHTree.FromPolygons(V, F); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    def alt(f):
        c = f.calc_center_median(); n = f.normal; return T.ray_cast(c - n * .012, n, .13)[0] is not None
    K = {f for f in bm.faces if alt(f)}; n0 = len(K)
    for _ in range(1): K = {f for f in K if all(g in K for v in f.verts for g in v.link_faces)}
    bmesh.ops.delete(bm, geom=list(K), context='FACES'); print('ORTULU', n0, len(K), len(bm.faces), flush=True); bm.to_mesh(o.data); bm.free()
def parca_z(me):
    """her yüzün bağlı olduğu parçanın ortalama yüksekliği"""
    bm = bmesh.new(); bm.from_mesh(me); gor = {}
    for f in bm.faces:
        if f.index in gor: continue
        P, y = [f], [f]; gor[f.index] = 0
        while y:
            for e in y.pop().edges:
                for g in e.link_faces:
                    if g.index not in gor: gor[g.index] = 0; P.append(g); y.append(g)
        z = sum(g.calc_center_median().z for g in P) / len(P)
        for g in P: gor[g.index] = z
    bm.free(); return gor
import glob, os
def kb(p): return glob.glob((os.environ.get("GAMETOR_KAYNAK") or os.path.expanduser("~/.cache/gametor-kaynak")) + "/mh/clothes/" + p)[0]
JS, POLO, FS = 'cortu_jeans_shorts', 'namuhekam_male_polo_shirt', 'female_casualsuit02'
def tatilci(ten, giy, islet, **q): return {**dict(ten=ten, giy=giy, islet=islet, yumusat={JS: 1}, ucgen=7000, doku=1024, yuz=2.8), **q}
KARAKTERLER = {
    'yuzucu1': tatilci('middleage_caucasian_male', [POLO, JS], {POLO: giysi('polo', '#2f5d86', kb(POLO + '/*Normal*')), JS: sort('haki', '#b39a72')}, insan=dict(cins=1., yas=.56, kas=.5, kilo=.62, boy=.52), sac='short02', sac_renk='#3a281c', ucgen=7800, ten_ton=(.96, .79, .66)),
    'yuzucu2': tatilci('young_caucasian_female', [FS], {FS: sort('lacivert', '#2b3a52', ust=('#d9694f', kb(FS + '/*_normal.png')))}, yumusat={FS: 1}, insan=dict(cins=0., yas=.54, kas=.5, kilo=.5, boy=.52), sac='ponytail01', sac_renk='#5a3420', ten_ton=(.97, .81, .69), stil='kadin'),
    'yuzucu3': tatilci('young_african_male', [POLO, JS], {POLO: giysi('cizgili', '#e6e1d3', kb(POLO + '/*Normal*'), cizgi='#3b6a86'), JS: sort('kirmizi', '#a8322f')}, insan=dict(cins=1., yas=.5, kas=.6, kilo=.45, boy=.54), sac='short04', sac_renk='#1a1411', ucgen=7800),
}
