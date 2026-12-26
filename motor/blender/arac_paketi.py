"""Hazır (CC BY) araç modellerini motorun araç düzenine çevirir: ön +Y, taban z=0, metre; tekerler ayrı varlık (aks +X, dış yüz +X); boya beyaz pişer.
Liste: pipeline/araclar.json, dosyalar: ~/.cache/gametor-kaynak/arac (gametor araclar indirir). assets.py: from arac_paketi import FILO; ASSETS = {..., **FILO}"""
import re, json
from lib import *
from malzeme import hx
YER = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LISTE = json.load(open(os.path.join(YER, 'pipeline', 'araclar.json'))); ONBELLEK = os.path.expanduser('~/.cache/gametor-kaynak/arac')

def adalar(co, tri):
    """konuma göre kaynaşmış parçalar (yüzey başına ada no)"""
    _, vi = np.unique(np.round(co, 4), axis=0, return_inverse=True); vi = vi.reshape(-1); ata = np.arange(vi.max() + 1); t = vi[tri]
    for _ in range(200):   # etiket yayılması
        m = ata[t].min(1); y = ata.copy(); [np.minimum.at(y, t[:, k], m) for k in range(3)]; y = y[y]
        if (y == ata).all(): break
        ata = y
    return ata[t[:, 0]]

def _yukle(ad):
    """ağı normalleştir: (co, tri, malzeme no, malzemeler, nesne adları, teker maskesi) ve ölçüler"""
    q = LISTE['arac'][ad]; once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ONBELLEK, q['dosya'] + '.glb')); bpy.context.view_layer.update()
    H = [o for o in bpy.data.objects if o not in once and o.type == 'MESH' and o.data.polygons]; T0 = Matrix.Identity(4)
    if 'paket' in q:
        G = [o for o in H if o.name.startswith(q['paket'])]; T0 = Matrix.Rotation(-math.pi / 2, 4, 'X') @ G[0].matrix_world.inverted(); L = max(max(abs(a) for a in c) for c in G[0].bound_box); H = G + [o for o in H if o.name.startswith('Wheel') and (lambda p: abs(p.x) < L * .5 and abs(p.y) < L)((T0 @ o.matrix_world).translation)]
    P = []
    for o in H:
        n = o.name.lower(); mt = [s.material for s in o.material_slots]; isik = any(a in n for a in ('light', 'signal', 'turnsign'))
        if isik and mt and re.search('glass(?!_tex)', mt[0].name.lower()) and 'headlights' not in mt[0].name.lower(): continue   # lamba camı: altındaki pişsin
        if mt and 'badge' in mt[0].name.lower(): continue
        me = o.data.copy(); me.transform(T0 @ o.matrix_world); c = bpy.data.objects.new('p', me); link(c); c['ad'] = n
        if (T0 @ o.matrix_world).determinant() < 0: me.flip_normals()
        if me.uv_layers: me.uv_layers[0].name = 'UV'
        a = me.attributes.new('tek', 'INT', 'FACE'); w = int(bool(re.search(r'wheel|tier|tire|rims', n)) and not re.search('steering|spare', n)); a.data.foreach_set('value', [w] * len(me.polygons)); a = me.attributes.new('isik', 'INT', 'FACE'); a.data.foreach_set('value', [int(isik)] * len(me.polygons)); P.append(c)
    for o in [o for o in bpy.data.objects if o not in once and o not in P]: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); o = join(P, 'arac'); me = o.data; me.transform(Matrix.Rotation(math.radians(q['on']), 4, 'Z')); bpy.context.view_layer.update()
    select_only([o]); m = o.modifiers.new('t', 'TRIANGULATE'); m.keep_custom_normals = True; bpy.ops.object.modifier_apply(modifier='t'); me = o.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); a, b = co.min(0), co.max(0); f = q['boy'] / (b[1] - a[1]); kay = np.array([-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2]]); me.transform(Matrix.Scale(f, 4) @ Matrix.Translation(kay.tolist())); co = (co + kay) * f
    nt = len(me.polygons); tri = np.empty(nt * 3, np.int32); me.polygons.foreach_get('vertices', tri); tri = tri.reshape(-1, 3); w = np.empty(nt, np.int32); me.attributes['tek'].data.foreach_get('value', w); w = w > 0; mer = co[tri].mean(1)
    if not w.any():   # teker gövdeyle tek ağ: yere değen yuvarlak parçalar lastiktir, silindirlerinin içindeki her parça tekerdir
        ada = adalar(co, tri); K = {}; S = []
        for i in np.unique(ada): p = co[tri[ada == i]].reshape(-1, 3); K[i] = (p.min(0), p.max(0))
        for i, (l, h) in K.items():
            d = h - l
            if l[2] < .06 and .5 < d[2] < 1.2 and abs(d[1] - d[2]) < .06 * d[2] and d[0] < .75: S.append(((l + h) / 2, d[2] / 2, l[0], h[0]))
        for i, (l, h) in K.items():
            if any(np.hypot(*(np.maximum(abs(l - c), abs(h - c))[1:])) < r * 1.45 and max(abs(l - c)[1:].max(), abs(h - c)[1:].max()) < r * 1.03 and l[0] > x0 - .12 and h[0] < x1 + .12 for c, r, x0, x1 in S): w |= ada == i
    TK = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            s = w & (np.sign(mer[:, 0]) == sx) & (np.sign(mer[:, 1]) == sy)
            if s.any(): p = co[tri[s]].reshape(-1, 3); TK[sx, sy] = (s, p.min(0), p.max(0))
    if len(TK) < 4: raise SystemExit(f'{ad}: {len(TK)} teker bulundu')
    en = min(TK, key=lambda k: (round(float(TK[k][2][0] - TK[k][1][0]), 2), -k[0])); _, l, h = TK[en]; r = float(h[2] - l[2]) / 2; gen = float(h[0] - l[0]); y = lambda sy: float(np.mean([(TK[sx, sy][1][1] + TK[sx, sy][2][1]) / 2 for sx in (-1, 1)])); z0 = float(l[2])
    dis = lambda sy: float(np.mean([(TK[-1, sy][1][0] * -1), TK[1, sy][2][0]])); on = 2 * float(np.mean([abs(TK[sx, 1][1][0] + TK[sx, 1][2][0]) / 2 for sx in (-1, 1)])); gv = co[tri[~w]].reshape(-1, 3); b = gv[(gv[:, 2] > .3) & (gv[:, 2] < .75)]
    olcu = dict(boy=q['boy'], en=round(float(b[:, 0].max() - b[:, 0].min()), 3), yuk=round(float(gv[:, 2].max()) - z0, 3), dingil=[round(-y(1), 3), round(-y(-1), 3)], iz=round(on, 3), iza=round(2 * dis(-1) - gen, 3), r=round(r, 3), teker=ad + '_t', kutle=q['kutle'])
    me.transform(Matrix.Translation((0, 0, -z0))); return o, w, TK, en, olcu

def _malzeme(o, q):
    """kaynak malzemelerini role göre pişirilebilir yap: boya, cam, lamba, krom, düz"""
    L = lambda m, c: (lambda n: (m.put(n.inputs[0], c), n)[1])(m.n('ShaderNodeSeparateColor', mode='HSV')).outputs
    for i, mt in enumerate(o.data.materials):
        ad = mt.name.lower(); s = M.all.get(mt.name) or M.all[M.al(mt).name]; c, r, me = s.ch['color'], s.ch['rough'], s.ch['metal']; al = s.bsdf.inputs['Alpha']; s.ch['alpha'] = al.links[0].from_socket if al.links else al.default_value
        if q.get('boya') and re.search(q['boya'], mt.name, re.I): s = M('boya_' + mt.name); n = s.noise(2.5, 5, .6); z = s.n('ShaderNodeSeparateXYZ'); s.put(z.inputs[0], s.co()); k = s.math('MULTIPLY', s.ramp(z.outputs[2], [(.15, .8), (.62, .04)]), s.ramp(n, [(.35, .1), (.7, .7)])); o.data.materials[i] = s.done(s.mix(hx('#e2e2e0'), hx('#8a8274'), k), s.mix(.22, .6, k), 0.); continue
        if 'headlights' in ad or 'optics' in ad or ad.startswith('light') or 'chrome_lights' in ad:   # öndeki parlak yer far, arkadaki kırmızı yer stop
            h = L(s, c) if isinstance(c, bpy.types.NodeSocket) else None; z = s.n('ShaderNodeSeparateXYZ'); s.put(z.inputs[0], s.co()); on = s.math('GREATER_THAN', z.outputs[1], 0.); D = s.math('MULTIPLY', s.ramp(h[2], [(.45, 0.), (.75, 1.)]), 1.6) if h else 1.2; st = s.math('MULTIPLY', s.ramp(h[1], [(.55, 0.), (.75, 1.)]), 1.4) if h else 0.
            if not h: s.ch['color'] = s.mix((.30, .008, .01, 1), c, on)
            s.ch.update(rough=.12, metal=.55 if not h else .3, emit=s.mix(st, D, on)); continue
        if 'glass' in ad and 'rim' not in ad and 'frame' not in ad: s = M('cam_' + mt.name); o.data.materials[i] = s.done((.012, .016, .018, 1), .05, 0.); continue
        if q.get('jant'):   # jant: renksiz, kullanılmış alaşım; lastik koyu kalır
            if isinstance(c, bpy.types.NodeSocket): h = L(s, c); s.ch['color'] = s.mix(s.hsv(c, sat=.12), (.42, .43, .44, 1), s.ramp(h[2], [(.45, 0.), (.75, .85)])); s.ch['metal'] = s.math('MAXIMUM', me, s.ramp(h[2], [(.2, 0.), (.45, .75)])); s.ch['rough'] = s.math('MAXIMUM', r, .32)
            elif max(c[:3]) > .1: s.ch.update(color=(.4, .41, .42, 1), metal=.8, rough=.35)
            continue
        if q.get('doku'):   # boyası dokunun içinde: doygun renk beyaza döner, koyu ve renksiz yerler kalır
            if isinstance(c, bpy.types.NodeSocket) and q.get('paket') and 'wheel' not in ad: h = L(s, c); k = s.ramp(h[1], [(.18, 0.), (.38, 1.)]); v = s.math('MINIMUM', s.math('MULTIPLY', h[2], 1.5), .8); s.ch['color'] = s.mix(c, v, k)
        elif q.get('boya') and not re.search('wheel|tier|tire|rim', ad):   # boyanmayacak açık gri: metal sayılır, gölgelendirici ona renk vermez
            if isinstance(c, bpy.types.NodeSocket): h = L(s, c); s.ch['metal'] = s.math('MAXIMUM', me, s.ramp(h[2], [(.06, 0.), (.2, .52)]))
            elif max(c[:3]) > .05: s.ch['metal'] = max(me if not isinstance(me, bpy.types.NodeSocket) else .6, .55)

def _gorunur(o, yon=56):
    """camlar kapalı olduğundan dışarıdan hiç görünmeyen yüzler (motor, koltuk, kapı içi) atılır"""
    from mathutils.bvhtree import BVHTree
    me = o.data; bv = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); g = math.pi * (3 - 5 ** .5); D = [Vector((math.cos(g * i) * (1 - (y := 1 - 2 * (i + .5) / yon) ** 2) ** .5, math.sin(g * i) * (1 - y * y) ** .5, y)) for i in range(yon)]; D = [d for d in D if d.z > -.35]; sil = []
    for p in me.polygons:
        n = p.normal; V = [me.vertices[i].co for i in p.vertices]; c = p.center; N = [c, *(c.lerp(v, .8) for v in V)]
        if not any(d.dot(n) > .02 and bv.ray_cast(x + n * .002 + d * .001, d, 30)[0] is None for d in D for x in N): sil.append(p.index)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in sil], context='FACES'); bm.to_mesh(me); bm.free()

def _ayikla(o, tut):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~tut)[0]], context='FACES'); bm.to_mesh(o.data); bm.free()

def govde(ad):
    def kur(k):
        q = LISTE['arac'][ad]; o, w, TK, en, olcu = _yukle(ad); mi = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get('material_index', mi); cik = np.array(['decal' in m.name.lower() for m in o.data.materials])[mi]
        if cik.any() and k.hi:   # çıkartmalar saydam düzlem: ayrı pişer, gövdenin üstüne biner
            c = bpy.data.objects.new('cik', o.data.copy()); link(c); _ayikla(c, cik & ~w); k.cikartma = c
            for i, m in enumerate(c.data.materials): m.name in M.all or M.al(m)
        _ayikla(o, ~w & ~cik); _malzeme(o, q); _gorunur(o); k.obs.append(o); return dict(olcu=olcu)
    kur.__doc__ = ad; return kur
def teker(ad):
    def kur(k):
        q = LISTE['arac'][ad]; o, w, TK, en, olcu = _yukle(ad); s, l, h = TK[en]; _ayikla(o, s); o.data.transform(Matrix.Translation((-(l[0] + h[0]) / 2, -(l[1] + h[1]) / 2, -olcu['r'])))
        if en[0] < 0: o.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
        _malzeme(o, dict(jant=1)); _gorunur(o); k.obs.append(o); return {}
    kur.__doc__ = ad + ' tekeri'; return kur
FILO = {}
for _a in LISTE['arac']: FILO[_a] = (1024 if LISTE['arac'][_a].get('px') else 2048, govde(_a), 14000, .012, '', .25); FILO[_a + '_t'] = (512, teker(_a), 1800, .008, '', .4)
