"""Karakter üretimi. Proje blender/karakterler.py içindeki KARAKTERLER tarifini oyuna hazır iskeletli modele çevirir.
  'asker': dict(insan=dict(cins=1, yas=.5, kas=.7, kilo=.5, boy=.6), ten='young_caucasian_male', giy=['cortu_cargo_pants', ...], boya={'cortu_cargo_pants': '#55583c'}, kes={'bot': .12}, ekle=fn)
  'canavar': dict(model='modeller/canavar.glb', boy=2.1)          # iskeletli herhangi bir insan modeli; kemikler adından tanınır
boya={parça: '#renk' | {'ust','alt','cizgi','kareli'}}; ten_ton=(r,g,b): ten çarpanı. sac_renk='#renk': saçın rengi. yumusat={parça: düzey}: ağı inceltir; islet={parça: fn(nesne, yer)}: kabartma ve malzeme (eldiven.py); yalniz='kol': birinci şahıs kolları.
kafa: baş büyütme çarpanı (çocuk, çizgi film oranı 1.3)
ekle(k, yer, g): k kurucusuyla (box, cyl, lathe...) parça ekler; 'yer' ortak kemik adından duruş konumunu verir; g (giysi.Govde) gövdeye oturan yelek/kayış/cep kurar.
  Dönen {parça no: kemik | 'yakin'} o kemiğe sert bağlanır; dönmeyenler altındaki gövdeyle bükülür.
blender -b -P karakter.py -- ad [--onizle]"""
import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; from malzeme import hx; import malzeme, yol; from kemik import ADLAR, UST, YON, eslestir; from giysi import Govde
KAYNAK = os.environ.get('GAMETOR_KAYNAK') or os.path.expanduser('~/.cache/gametor-kaynak')
def dosya(alt, ad, uz):
    f = glob.glob(f'{KAYNAK}/mh/{alt}/{ad}/*.{uz}') + glob.glob(f'{KAYNAK}/mh/{alt}/*/{ad}.{uz}')
    if not f: raise SystemExit(f'{alt}/{ad} bulunamadı. Olanlar: ' + ', '.join(sorted(os.listdir(f'{KAYNAK}/mh/{alt}'))))
    if uz == 'mhclo':   # motorla yalnız CC0 varlık dağıtılır: başlığında başka lisans yazan (AGPL, CC-BY) ya da hiç yazmayan parça kullanılmaz
        import re; b = open(f[0], errors='ignore').read(3000); m = re.search(r'agpl|gpl|cc.?by|attribution', b, re.I)
        if m or not re.search(r'cc.?0|creative commons zero|public domain', b, re.I): raise SystemExit(f"{alt}/{ad}: lisansı CC0 değil ({m[0] if m else 'yazmıyor'}). CC0 bir parça seç ya da GAMETOR_LISANS=serbest ile sorumluluğu al.") if os.environ.get('GAMETOR_LISANS') != 'serbest' else None
    return f[0]
def insan(q):
    """MakeHuman gövdesi + kıyafet; dönen (iskelet, nesneler)"""
    import importlib; H = importlib.import_module('bl_ext.user_default.mpfb.services.humanservice').HumanService; T = importlib.import_module('bl_ext.user_default.mpfb.services.targetservice').TargetService
    i = q.get('insan', {}); d = T.get_default_macro_info_dict(); d.update(gender=i.get('cins', 1.), age=i.get('yas', .5), muscle=i.get('kas', .6), weight=i.get('kilo', .5), height=i.get('boy', .55), proportions=i.get('oran', .6)); d['race'] = dict(caucasian=.0, african=.0, asian=.0); d['race'][next((r for r in d['race'] if r in q.get('ten', '')), 'caucasian')] = 1.
    b = H.create_human(macro_detail_dict=d); arm = H.add_builtin_rig(b, 'game_engine'); once = set(bpy.data.objects)
    for alt, ad, tur in [('eyes', 'low-poly', 'Eyes')] + ([('eyebrows', q.get('kas', 'eyebrow001'), 'Eyebrows')] if q.get('kas', 1) else []) + ([('hair', q['sac'], 'Hair')] if q.get('sac') else []) + [('clothes', a, 'Clothes') for a in q.get('giy', [])]:
        o = H.add_mhclo_asset(dosya(alt, ad, 'mhclo'), b, asset_type=tur, subdiv_levels=0); o['parca'] = ad; o['tur'] = tur
    H.set_character_skin(dosya('skins', q.get('ten', 'young_caucasian_male'), 'mhmat'), b, skin_type='MAKESKIN'); b['parca'] = 'ten'; return arm, [b] + [o for o in bpy.data.objects if o not in once and o.type == 'MESH']
def hazir(q):
    f = os.path.join(yol.PROJE, 'blender', q['model']); ek = f.rsplit('.', 1)[-1].lower(); {'glb': bpy.ops.import_scene.gltf, 'gltf': bpy.ops.import_scene.gltf, 'fbx': bpy.ops.import_scene.fbx}[ek](filepath=f); arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.data.bones), default=None)
    if not arm: raise SystemExit(f"{q['model']}: iskelet yok. İskeletli bir model ver ya da insan=... tarifiyle üret.")
    arm.animation_data_clear(); return arm, [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
def kur(ad, q):
    """sahnede: tek parça hi ağ + köşe ağırlıkları; dönen (hi, ortak kemik konumları, ağırlık dizini)"""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    arm, P = hazir(q) if q.get('model') else insan(q); E = eslestir([b.name for b in arm.data.bones]); eksik = [k for k in ('pelvis', 'head', 'upperarm_l', 'lowerarm_l', 'hand_l', 'thigh_l', 'calf_l', 'foot_l') if k not in E]
    if eksik: raise SystemExit(f'{ad}: tanınmayan kemikler {eksik}. Modeldekiler: ' + ', '.join(b.name for b in arm.data.bones))
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    bpy.context.view_layer.update(); W = arm.matrix_world; yer = {k: W @ arm.data.bones[v].head_local for k, v in E.items()}; uc = lambda k: W @ arm.data.bones[E[k]].tail_local
    y = sum((((yer[f'ball_{s}'] if f'ball_{s}' in yer else uc(f'foot_{s}')) - yer[f'foot_{s}']).normalized() for s in 'lr' if f'foot_{s}' in yer), Vector((0, 0, 0))); Z = Matrix.Rotation(math.atan2(y.x, y.y), 4, 'Z')
    dg = bpy.context.evaluated_depsgraph_get(); hi = []; ters = {v: k for k, v in E.items()}; atalar = {}
    for b in arm.data.bones:   # tanınmayan kemiğin ağırlığı en yakın tanınan atasına gider
        p = b
        while p and p.name not in ters: p = p.parent
        atalar[b.name] = ters[p.name] if p else 'pelvis'
    for o in P:
        for m in list(o.modifiers):
            if m.type == 'ARMATURE': m.show_viewport = False
            if m.type == 'SUBSURF': o.modifiers.remove(m)
        if q.get('yumusat', {}).get(o.get('parca')): m = o.modifiers.new('yu', 'SUBSURF'); m.levels = m.render_levels = q['yumusat'][o['parca']]
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        if not me.polygons: continue
        me.transform(Z @ o.matrix_world); n = bpy.data.objects.new('p', me); link(n)
        g0 = [g.name for g in o.vertex_groups]; w = {}
        for v in me.vertices:
            for g in v.groups:
                if g.group < len(g0) and g.weight > .001 and g0[g.group] in atalar: w.setdefault(atalar[g0[g.group]], {}).setdefault(v.index, 0.); w[atalar[g0[g.group]]][v.index] += g.weight
        n.vertex_groups.clear()
        for k, d in w.items():
            G = n.vertex_groups.new(name=k)
            for i, x in d.items(): G.add([i], x, 'REPLACE')
        if me.uv_layers: me.uv_layers[0].name = 'UV'
        if o.get('tur') == 'Eyes' and me.uv_layers:   # saydam kornea kapağı irisi örter; oyunda gerekmez
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); u_ = bm.loops.layers.uv.active; K_ = [f for f in bm.faces if min(l[u_].uv.x for l in f.loops) > .85 and max(l[u_].uv.y for l in f.loops) < .16]; print('kornea', len(K_), '/', len(bm.faces)); bmesh.ops.delete(bm, geom=K_, context='FACES'); bm.to_mesh(me); bm.free()
        hx_ = q.get('boya', {}).get(o.get('parca'))
        for i, m in enumerate(me.materials):
            me.materials[i] = boya(m, hx_ if isinstance(hx_, str) else q.get('sac_renk') if o.get('tur') == 'Hair' else None, o.get('tur') == 'Hair')
            if o.get('tur') == 'Eyes': t = M.all[me.materials[i].name]; t.ch['color'] = t.hsv(t.ch['color'], sat=.72); t.put(t.bsdf.inputs['Base Color'], t.ch['color'])   # dokudaki iris kızıla kaçar
            if o.get('parca') == 'ten' and q.get('ten_ton'): t = M.all[me.materials[i].name]; x = t.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs[0].default_value = 1.; t.put(x.inputs[6], t.ch['color']); t.put(x.inputs[7], (*q['ten_ton'], 1)); t.ch['color'] = x.outputs[2]; t.put(t.bsdf.inputs['Base Color'], x.outputs[2])
            if o.get('tur') in ('Hair', 'Eyebrows', 'Eyes'): me.materials[i]['tur'] = o['tur']
        if o.get('parca') in q.get('islet', {}): q['islet'][o['parca']](n, {k: Z @ v for k, v in yer.items()}); me = n.data
        if isinstance(hx_, dict): iki_renk(me, hx_, glob.glob(f"{KAYNAK}/mh/clothes/{o['parca']}/*_ao.png"), (Z @ yer['pelvis']).z)
        if not me.materials: d = M('kumas_' + n.name); d.done(hx(hx_ or '#8a8a86'), .85); me.materials.append(d.mat)
        for m in me.materials:
            if m and not m.get('grup'): m['grup'] = {'Hair': 'sac', 'Eyes': 'goz', 'Eyebrows': 'ten'}.get(o.get('tur')) or str(o.get('parca') or '')
        gk = {x.name: x.index for x in n.vertex_groups}   # üst giysinin eteği bacakla değil kalçayla yürür, yoksa her adımda önde sivrilir
        if 'pelvis' in gk:
            for i in {i for p in me.polygons if grup(me.materials[p.material_index]) == 'ust' for i in p.vertices}:
                t = 0.
                for x in me.vertices[i].groups:
                    if x.group in (gk.get('thigh_l'), gk.get('thigh_r')): t += x.weight * .4; x.weight *= .6
                if t: G = n.vertex_groups['pelvis']; G.add([i], t, 'ADD'); me.vertices[i].co += me.vertices[i].normal * min(.012, t * .04)   # kumaş bacağın önünde kalır
        if o.get('parca') in q.get('kes', {}):   # giysinin altında kalan üst kısmı at (bot konçu gibi)
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); z = min(v.co.z for v in bm.verts) + q['kes'][o['parca']]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > z], context='FACES'); bm.to_mesh(me); bm.free()
        hi.append(n)
    yer = {k: Z @ v for k, v in yer.items()}
    if q.get('ekle'):
        k = Kit(True); g = Govde(hi, yer); bag = q['ekle'](k, yer, g) or {}
        for i, o in enumerate(k.obs):
            kem = bag.get(i, bag.get('*'))   # kemik adı verilmezse altındaki gövdeyle birlikte bükülür
            if o.data.uv_layers: o.data.uv_layers[0].name = 'UV'
            else: o.data.uv_layers.new(name='UV')
            if callable(kem):   # köşe başına kemik payları: f(konum) -> {kemik: pay}
                for v in o.data.vertices:
                    for b_, x_ in kem(v.co).items():
                        if x_ > .001: (o.vertex_groups.get(b_) or o.vertex_groups.new(name=b_)).add([v.index], x_, 'REPLACE')
            elif kem == 'yakin': g.agirlik(o, False, True)   # kollar dahil en yakın yüzeyle bükülür (kayış, saat)
            elif kem: o.vertex_groups.new(name=kem).add(range(len(o.data.vertices)), 1., 'REPLACE')
            else: g.agirlik(o, max(o.dimensions) < .3)
            o.vertex_groups.new(name='_kit').add(range(len(o.data.vertices)), 1., 'REPLACE')
        hi += k.obs
    for o in list(P) + [arm]: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); o = join(hi, ad + '_hi'); c = np.array([v.co[:] for v in o.data.vertices]); boy = q.get('boy', c[:, 2].max() - c[:, 2].min()); f = boy / (c[:, 2].max() - c[:, 2].min()); K = Matrix.Scale(f, 4) @ Matrix.Translation((-yer['pelvis'].x, -(yer['foot_l'].y + yer['foot_r'].y) / 2 if 'foot_r' in yer else 0, -c[:, 2].min())); o.data.transform(K); yer = {k: K @ v for k, v in yer.items()}
    if q.get('kafa'):   # çizgi film oranı: baş, saç ve şapka boyundan büyür
        gi = o.vertex_groups['head'].index; c = Vector(yer['head']); u = q['kafa'] - 1
        for v in o.data.vertices:
            w = next((x.weight for x in v.groups if x.group == gi), 0.)
            if w: v.co = c + (v.co - c) * (1 + u * w)
    if q.get('yalniz') == 'kol': yalniz_kol(o, yer)
    return o, yer
def yalniz_kol(o, yer):
    """birinci şahıs için: dirseğin biraz üstünden itibaren kollar kalır, dokunun tamamı onlara gider"""
    import bmesh; g = {x.index: x.name for x in o.vertex_groups}; at = set()
    for v in o.data.vertices:
        w = sum(x.weight for x in v.groups if g[x.group].startswith(('lowerarm', 'hand', *PARMAK_))); s = 'l' if v.co.x * yer['hand_l'].x > 0 else 'r'; a, b = yer[f'upperarm_{s}'], yer[f'lowerarm_{s}']; t = (v.co - a).dot(b - a) / (b - a).length_squared
        if w < .5 and (t < .25 or not any(g[x.group].startswith('upperarm') and x.weight > .5 for x in v.groups)): at.add(v.index)
    for x in list(o.vertex_groups):   # gövde ağırlığı kalırsa omuz ilerleyince kumaş gerilir
        if not x.name.startswith(('upperarm', 'lowerarm', 'hand', '_kit', *PARMAK_)): o.vertex_groups.remove(x)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.index in at for v in f.verts)], context='FACES'); bm.to_mesh(o.data); bm.free()
def boya(m, renk, sac=False):
    """MakeSkin malzemesini kanal kanal pişirilebilir yapar; saydam dokular (saç, kirpik) kesme olarak kalır"""
    if not m or not m.use_nodes or not any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes): return M.al(m)
    if m.name in M.all: return m
    M.al(m); s = M.all[m.name]; s.bsdf.inputs['Metallic'].default_value = min(s.bsdf.inputs['Metallic'].default_value, .3); a = s.bsdf.inputs['Alpha']; s.kes = a.links[0].from_socket if a.links else None
    if renk:   # dokunun kıvrımları kalır, rengi değişir
        c = s.ch['color']; h = hx(renk); g = s.n('ShaderNodeRGBToBW'); s.put(g.inputs[0], c); v = s.math('MULTIPLY', g.outputs[0], 9. if sac else 1.6); x = s.mix((0, 0, 0, 1), h, s.math('MINIMUM', s.math('ADD', v, .12 if sac else .35), 2.2 if sac else 1.6)); s.ch['color'] = x; s.nt.links.new(x, s.bsdf.inputs['Base Color'])
    return m
def iki_renk(me, r, ao, bel):
    """tek parça takımda üstü ve altı ayrı boyar: {'ust': '#rrggbb', 'cizgi': '#..' (yatay çizgi rengi), 'kareli': '#..', 'alt': '#..'}. Dokudaki baskı ve yazı gider, kıvrımlar kalır."""
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); gor = {}; ust = set(); eski = me.materials[0]
    for f in bm.faces:   # birbirine bağlı parçalar
        if f in gor: continue
        P, y = [f], [f]; gor[f] = 1
        while y:
            for e in y.pop().edges:
                for g in e.link_faces:
                    if g not in gor: gor[g] = 1; P.append(g); y.append(g)
        z = [v.co.z for g in P for v in g.verts]
        if sum(z) / len(z) > bel + .1: ust |= {g.index for g in P}
    bm.free(); print('IKIRENK', len(ust), len(me.polygons), flush=True)
    if r.get('alt'): me.materials[0] = boya(eski.copy(), r['alt'])
    if not r.get('ust') or not ust: return
    m = M('ust_' + r['ust'].strip('#')); m.kes = None; c = hx(r['ust']); K = m.n('ShaderNodeSeparateXYZ'); m.put(K.inputs[0], m.co())
    def serit(e, k, en): w = m.math('FRACT', m.math('MULTIPLY', K.outputs[e], k)); return m.math('LESS_THAN', w, en)
    if r.get('cizgi'): c = m.mix(c, hx(r['cizgi']), serit(2, 13., .34))
    if r.get('kareli'): k = m.math('MULTIPLY', m.math('ADD', serit(2, 11., .4), serit(0, 11., .4)), .5); c = m.mix(c, hx(r['kareli']), k)
    c = m.mix(c, (*[x * .8 for x in hx(r['ust'])[:3]], 1), m.math('MULTIPLY', m.noise(260, 2), .35))
    if ao: i = m.n('ShaderNodeTexImage'); i.image = bpy.data.images.load(ao[0], check_existing=True); i.image.colorspace_settings.name = 'Non-Color'; x = m.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs[0].default_value = .85; m.put(x.inputs[6], c); m.put(x.inputs[7], i.outputs[0]); c = x.outputs[2]
    m.done(c, .88, 0)
    if ao and os.path.exists(ao[0].replace('_ao', '_normal')): i = m.n('ShaderNodeTexImage'); i.image = bpy.data.images.load(ao[0].replace('_ao', '_normal'), check_existing=True); i.image.colorspace_settings.name = 'Non-Color'; k = m.n('ShaderNodeNormalMap'); m.put(k.inputs['Color'], i.outputs[0]); kn = k.outputs[0]
    else: kn = None
    # örgü kumaşın kıvrımları: hazır kabartma haritası üstte düzdür
    v = m.n('ShaderNodeVectorMath', operation='MULTIPLY'); m.put(v.inputs[0], m.co()); v.inputs[1].default_value = (1., 1., 1.7); g = lambda s, d, r: m.noise(s, d, r, vec=v.outputs[0], dist=.6)
    h = m.math('ADD', g(5.5, 0, .4), m.math('MULTIPLY', g(14., 0, .4), .22)); m.put(m.bsdf.inputs['Normal'], m.bump(h, .85, .06, kn))
    m.mat['grup'] = 'ust'; me.materials.append(m.mat); n = len(me.materials) - 1
    for p in me.polygons:
        if p.index in ust: p.material_index = n
def foto(o, f, w=360, h=640, yon=(.55, 1.6, .25)):
    s = bpy.context.scene; W = bpy.data.worlds.new('w'); s.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.75, .82, .95, 1); l = bpy.data.lights.new('g', 'SUN'); l.energy = 3.2; l.angle = .05; lo = link(bpy.data.objects.new('g', l)); lo.rotation_euler = (-.8, .35, .2); c = np.array([v.co[:] for v in o.data.vertices]); a, b = c.min(0), c.max(0); m = Vector((a + b) / 2)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(b[2] - a[2], (b[0] - a[0]) * h / w) * 1.06; co = link(bpy.data.objects.new('c', cam)); d = Vector(yon).normalized(); co.location = m + d * 6; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.camera = co; s.render.resolution_x, s.render.resolution_y = w, h; s.cycles.samples = 20; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.render.filepath = f; bpy.ops.render.render(write_still=True)
def sil(o, f):
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[x for x in bm.faces if f(x)], context='FACES'); bm.to_mesh(o.data); bm.free()
from mathutils import bvhtree
def dolgu(a, bos):
    """pişerken ışının ıskaladığı (siyah kalan) yerler çevresindeki dolu piksellerin rengini alır: etek ve yakada siyah yırtık görünmez"""
    w = (~bos).astype(np.float32)[..., None]; L = [(a * w, w)]
    while L[-1][0].shape[0] > 1: c, k = L[-1]; n = c.shape[0] // 2; L.append(tuple(x.reshape(n, 2, n, 2, -1).mean((1, 3)) for x in (c, k)))
    f = L[-1][0] / np.maximum(L[-1][1], 1e-6)
    for c, k in L[-2::-1]: f = np.where(k > 1e-4, c / np.maximum(k, 1e-6), f.repeat(2, 0).repeat(2, 1))
    return np.where(bos[..., None], f, a).astype(np.float32)
def kopuk(bm, en, ag=0):
    """köşegeni en'den küçük kopuk parçaların yüzleri"""
    gor, at = set(), set()
    for v in bm.verts:
        if v in gor: continue
        P, y = [v], [v]; gor.add(v)
        while y:
            for e in y.pop().link_edges:
                for w in e.verts:
                    if w not in gor: gor.add(w); P.append(w); y.append(w)
        if ag and len(P) > ag:   # miğfer filesi gibi, altındaki kabuğa yapışık çok sık örgü: ağdan atılır, görüntüsü kabuğun dokusuna pişer
            I = set(P); K = [f for f in bm.faces if f.verts[0] not in I]; V = {}; T = bvhtree.BVHTree.FromPolygons([w.co for f in K for w in f.verts], [list(range(q, q + len(f.verts))) for q, f in zip(np.cumsum([0] + [len(f.verts) for f in K[:-1]]).tolist(), K)])
            if K and np.mean([(T.find_nearest(p.co, .05)[3] or .05) for p in P[::max(1, len(P) // 200)]]) < .012: at |= {f for p in P for f in p.link_faces}; continue
        c = np.array([p.co[:] for p in P])
        if np.linalg.norm(c.max(0) - c.min(0)) < en: at |= {f for p in P for f in p.link_faces}
    return at
def sadelestir(o, ag=0):
    """oyunda hiç görünmeyecek üçgenleri atar: kaş kartı, minik kopuk parçalar, ağız içi, giysi altı"""
    import bmesh; from mathutils import bvhtree; me = o.data; bm = bmesh.new(); bm.from_mesh(me); n0 = len(bm.faces); at = {f for f in bm.faces if me.materials[f.material_index] and me.materials[f.material_index].get('tur') == 'Eyebrows'}
    goz = {f for f in bm.faces if me.materials[f.material_index] and me.materials[f.material_index].get('tur') == 'Eyes'}; at |= kopuk(bm, .035, ag) - goz
    sac = {f for f in bm.faces if me.materials[f.material_index] and me.materials[f.material_index].get('tur') == 'Hair'}; B = bvhtree.BVHTree.FromBMesh(bm); B2 = B   # saç kartının saydam yerinden deri görünür: deri saça bakılarak atılmaz
    if sac: V = [v.co for v in bm.verts]; bm.verts.index_update(); B2 = bvhtree.BVHTree.FromPolygons(V, [[v.index for v in f.verts] for f in bm.faces if f not in sac])
    r = np.random.RandomState(3); D = r.normal(size=(40, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(d) for d in D]
    giz = set()
    for f in bm.faces:
        if f in at: continue
        c = f.calc_center_median(); n = f.normal; p = c + n * .0015; acik = 0
        for d in D:
            k = d.dot(n)
            if k < 0: d = -d
            if abs(k) > .12 and (B if f in sac else B2).ray_cast(p, d, .5)[0] is None: acik = 1; break
        if not acik: giz.add(f)
    for _ in range(2): giz = {f for f in giz if all(g in giz for v in f.verts for g in v.link_faces)}
    at |= giz - goz
    bmesh.ops.delete(bm, geom=list(at), context='FACES'); print('SADE', n0, '->', len(bm.faces), flush=True); bm.to_mesh(me); bm.free()
def kenar(o):
    """giysinin açık kenarları (etek, yaka, kol ağzı, paça): sadeleştirme bunları korur, yoksa testere dişi gibi kırılır"""
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); T = [m.get('tur') if m else None for m in o.data.materials]; I = [v.index for v in bm.verts if any(e.is_boundary and T[e.link_faces[0].material_index] is None for e in v.link_edges)]; bm.free()
    o.vertex_groups.new(name='_kenar').add(I, 1., 'REPLACE')
def grup(m): return (m.get('grup') if m else '') or ''
def ayir(o, g):
    """yalnız g grubunun yüzleri; açılım ve malzeme yuvaları aynı kalır"""
    n = o.copy(); n.data = o.data.copy(); link(n); G = [grup(m) for m in o.data.materials]; sil(n, lambda f: G[f.material_index] != g); return n
def sahip(P, px, tas=10):
    """her pikselin hangi gruba ait olduğu (-1: boş); ada kenarından tas piksel taşar"""
    a = np.full((px, px), -1, np.int32)
    for i, o in enumerate(P):
        me = o.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', T)
        for A, B, C in (uv.reshape(-1, 2) * px - .5)[T.reshape(-1, 3)]:
            x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(A, B), C)), 0).astype(int); x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(A, B), C)), px - 1).astype(int); k = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
            if abs(k) < 1e-9 or x1 < x0 or y1 < y0: continue
            X, Y = np.arange(x0, x1 + 1)[None], np.arange(y0, y1 + 1)[:, None]; u = ((X - A[0]) * (C[1] - A[1]) - (Y - A[1]) * (C[0] - A[0])) / k; v = ((B[0] - A[0]) * (Y - A[1]) - (B[1] - A[1]) * (X - A[0])) / k; a[y0:y1 + 1, x0:x1 + 1][(u >= -.02) & (v >= -.02) & (u + v <= 1.02)] = i
    for _ in range(tas):
        for ax, k in ((0, 1), (0, -1), (1, 1), (1, -1)): a = np.where(a < 0, np.roll(a, k, ax), a)
    return a
def bulanik(z, r, n=3):
    for ax in (0, 1):
        for _ in range(n): c = np.cumsum(z, ax); z = (np.roll(c, -r, ax) - np.roll(c, r, ax)) / (2 * r)
    return z
def pisir_gruplar(low, hi, px, mg, ex):
    """her parça (ten, saç, göz, üst, alt, ayakkabı...) yalnız kendi ayrıntılı ağından pişer: saç gömleğe, ten saça, çorap paçaya bulaşmaz"""
    A_ = [grup(m) for m in low.data.materials]; vs = sorted({A_[p.material_index] for p in low.data.polygons}); H = {g: ayir(hi, g) for g in vs}; L = [ayir(low, g) for g in vs]; hi.hide_render = low.hide_render = True
    for o in L: o.hide_render = True
    S = sahip(L, px); R = dict(nrm=np.zeros((px, px, 4), np.float32), alb=np.zeros((px, px, 4), np.float32), orm=np.zeros((px, px, 4), np.float32), emi=np.zeros((px, px), np.float32)); R['nrm'][:] = (.5, .5, 1, 1); R['alb'][..., 3] = R['orm'][..., 3] = 1; R['orm'][..., :3] = (1, .8, 0); kes = np.ones((px, px), np.float32); sac = np.zeros((px, px), bool)
    kesik = lambda t: [x for x in M.all.values() if x.mat.get('tur') == t and getattr(x, 'kes', None)]
    def ortu(l, h, X):   # X malzemelerinin saydamlığı; ötekiler dolu
        for x in M.all.values(): x.put(x.em.inputs[0], x.kes if x in X else (1, 1, 1, 1))
        return bake(l, [h], px, 'EMIT', 4, mg, ex, clear=(0, 0, 0, 0))[..., 0]
    for i, g in enumerate(vs):
        l, h = L[i], H[g]; l.hide_render = False; m = S == i
        all_modes('beauty'); nrm = bake(l, [h], px, 'NORMAL', 8, mg, ex, clear=(0, 0, 0, 1)); bos = nrm[..., :3].sum(-1) < 1e-4; nrm[bos, :3] = (.5, .5, 1)
        all_modes('color'); alb = bake(l, [h], px, 'EMIT', 4, mg, ex); all_modes('orm'); orm = bake(l, [h], px, 'EMIT', 24, mg, ex); all_modes('emit'); emi = bake(l, [h], px, 'EMIT', 1, mg, ex)[..., :3].max(-1); iska = bos; bos = bos | (alb[..., :3].sum(-1) < 1e-4); nrm[bos, :3] = (.5, .5, 1); bc = bos
        if g == 'sac':
            K = ortu(l, h, kesik('Hair')); K[iska] = 1; kes[m] = np.where(K < .4, 0., 1.)[m]; sac |= m; bc = bos | (K < .5)
            nrm[..., :2] = .5 + (nrm[..., :2] - .5) * .3; orm[..., 0] = orm[..., 0] * .5 + .5; orm[..., 1] = np.maximum(orm[..., 1], .5)   # saç katları tek kütle gibi ışık alsın
        if g == 'ten':
            X = kesik('Eyebrows')
            if X:   # kaş kartı ağdan atılır, derinin dokusuna işlenir
                K = ortu(l, h, X); Y = {x.mat.name for x in X}; h2 = h.copy(); h2.data = h.data.copy(); link(h2); h.hide_render = True; sil(h2, lambda f: h2.data.materials[f.material_index].name in Y); all_modes('color'); a2 = bake(l, [h2], px, 'EMIT', 4, mg, ex); bpy.data.objects.remove(h2); h.hide_render = False; K = K[..., None]; alb = np.where(bos[..., None], alb, alb * K + a2 * (1 - K))
            if 'sac' in H:   # saç diplerindeki deri saç rengine döner; alın ve şakak temiz kalır
                sc = ayir(hi, 'sac')
                if 'goz' in H: Q = np.array([v.co[:] for v in H['goz'].data.vertices]); zg, yg = Q[:, 2].max() + .035, Q[:, 1].min() - .01; sil(sc, lambda f: (lambda p: p.z < zg and p.y > yg)(f.calc_center_median()))   # göze düşen perçem deriyi boyamaz
                k = ortu(l, sc, kesik('Hair')); all_modes('color'); c = bake(l, [sc], px, 'EMIT', 4, mg, ex); bpy.data.objects.remove(sc); y = k > .6
                if y.sum() > 50: w = np.clip((bulanik((k > .4).astype(np.float32), px // 160) - .5) / .35, 0, 1)[..., None]; alb[..., :3] = alb[..., :3] * (1 - w * .9) + np.median(c[y][:, :3], 0) * .8 * w * .9
        alb[..., :3] = dolgu(alb[..., :3], bc); orm = dolgu(orm, bos); orm[..., 0] = np.maximum(orm[..., 0], .55 if g == 'ten' else .35); R['nrm'][m] = nrm[m]; R['alb'][m] = alb[m]; R['orm'][m] = orm[m]; R['emi'][m] = emi[m]; l.hide_render = True
    for o in L + list(H.values()): bpy.data.objects.remove(o)
    return R, kes
def pisir(ad, q):
    import time; t0 = time.time(); px = q.get('doku', 1024); hedef = q.get('ucgen', 9000); scn = reset(16, int(os.environ.get('IPLIK', 0))); M.all.clear(); malzeme._m.clear(); hi, yer = kur(ad, q); low = hi.copy(); low.data = hi.data.copy(); link(low); low.name = ad; kenar(low); sadelestir(low, hedef)
    low.data.calc_loop_triangles(); nt = len(low.data.loop_triangles)
    if nt > hedef * 1.1:
        # yüz ve eller ayrıntıyı korur
        g = low.vertex_groups.new(name='_az'); koru = {low.vertex_groups[k].index for k in ('head', *(f'{p}_0{i}_{s}' for p in PARMAK_ for i in (1, 2, 3) for s in 'lr')) if k in low.vertex_groups}
        kn = low.vertex_groups['_kenar'].index
        for v in low.data.vertices: w = sum(x.weight for x in v.groups if x.group in koru); g.add([v.index], .03 if any(x.group == kn and x.weight > .5 for x in v.groups) else 1 - .75 * min(1, w), 'REPLACE')
        for _ in range(4):
            low.data.calc_loop_triangles(); n = len(low.data.loop_triangles)
            if n < hedef * 1.15: break
            m = low.modifiers.new('d', 'DECIMATE'); m.ratio = max(.05, hedef / n); m.vertex_group = '_az'; m.vertex_group_factor = .6; m.use_collapse_triangulate = True; select_only([low]); bpy.ops.object.modifier_apply(modifier='d')
        low.vertex_groups.remove(low.vertex_groups['_az'])
    low.vertex_groups.remove(low.vertex_groups['_kenar']); m = low.modifiers.new('t', 'TRIANGULATE'); select_only([low]); bpy.ops.object.modifier_apply(modifier='t'); low.data.shade_smooth(); low.data.set_sharp_from_angle(angle=math.radians(70))
    if not low.data.uv_layers: low.data.uv_layers.new(name='UV')
    for l in list(low.data.uv_layers)[1:]: low.data.uv_layers.remove(l)
    # kıyafet ve ten kendi açılımını korur (az dikiş); koddan gelen parçalar yeniden açılır
    import bmesh as B_; bpy.ops.object.mode_set(mode='EDIT'); bm = B_.from_edit_mesh(low.data); u = bm.loops.layers.uv.active; dl = bm.verts.layers.deform.active; gk = low.vertex_groups['_kit'].index if '_kit' in low.vertex_groups else -1
    bmesh_ = __import__('bmesh'); bmesh_.ops.delete(bm, geom=[f for f in kopuk(bm, .05) if not (low.data.materials[f.material_index] and low.data.materials[f.material_index].get('tur') == 'Eyes')], context='FACES')
    def alan(f): L = [l[u].uv for l in f.loops]; return abs((L[1] - L[0]).cross(L[2] - L[0]))
    for f in bm.faces: f.select_set((gk >= 0 and all(gk in v[dl] for v in f.verts)) or alan(f) < 1e-9)
    or_ = {}   # açılımı bozuk (çok gerilmiş ya da ezilmiş) yüzler de yeniden açılır
    for f in bm.faces: or_.setdefault(f.material_index, []).append((alan(f) / max(f.calc_area() * 2, 1e-12), f))
    for L in or_.values():
        md = sorted(x for x, _ in L)[len(L) // 2]
        for x, f in L:
            if x > md * 12 or x < md / 12: f.select_set(True)
    sec = any(f.select for f in bm.faces); B_.update_edit_mesh(low.data)
    if sec: bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.003, area_weight=.4)
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    if q.get('yuz', 1.6) != 1:   # yüze daha çok doku
        bm = B_.from_edit_mesh(low.data); u = bm.loops.layers.uv.active; dl = bm.verts.layers.deform.active; gi = low.vertex_groups['head'].index
        for f in bm.faces:
            if sum(v[dl].get(gi, 0) for v in f.verts) / len(f.verts) > .5 and f.calc_center_median().y > yer['head'].y:
                gz = low.data.materials[f.material_index] and low.data.materials[f.material_index].get('tur') == 'Eyes'
                for l in f.loops: l[u].uv *= q.get('yuz', 1.6) * (q.get('goz', 1.8) if gz else 1)
        B_.update_edit_mesh(low.data)
    bpy.ops.uv.pack_islands(margin=.004, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    for a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'): setattr(low, a, False)
    R, kes = pisir_gruplar(low, hi, px, 8, q.get('pay', .012)); nrm, alb, orm = R['nrm'], R['alb'], R['orm']; alb[..., 3] = np.clip(R['emi'] / 4., 0, .8)
    D = os.path.join(WORK, 'karakter'); os.makedirs(D, exist_ok=True); E_ = alb[..., 3].copy(); alb[..., 3] = 1; save_np(alb, f'{D}/{ad}_albedo.png'); orm = np.dstack([orm[..., :3], np.clip(.5 + .5 * orm[..., 2] - .5 * E_, .1, 1) * kes]); save_np(nrm, f'{D}/{ad}_normal.png', False); save_np(orm, f'{D}/{ad}_orm.png', False)
    me = low.data; me.calc_loop_triangles(); L = len(me.loops); T = len(me.loop_triangles); vi = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); no = np.empty(L * 3, np.float32); me.corner_normals.foreach_get('vector', no); uv = np.empty(L * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); tr = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tr)
    ks = np.zeros(L, bool); n3 = no.reshape(-1, 3); c3 = co.reshape(-1, 3)[vi]
    for p in me.polygons:
        if me.materials[p.material_index] and me.materials[p.material_index].get('tur') == 'Hair': ks[list(p.loop_indices)] = True
    if ks.any(): d = c3 - (np.array(yer['head'][:]) + (0, .01, .07)); d[:, 2] = np.maximum(d[:, 2], -.02); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; y = n3 * .3 + d * .7; n3[ks] = (y / (np.linalg.norm(y, axis=1)[:, None] + 1e-9))[ks]; no = n3.reshape(-1)   # saçın yönü başın dışına doğru: kat kat bant görünmez
    gn = {g.index: ADLAR.index(g.name) for g in low.vertex_groups if g.name in ADLAR}; J = np.zeros((len(me.vertices), 4), np.uint8); w_ = np.zeros((len(me.vertices), 4), np.float32)
    for v in me.vertices:
        g = sorted(((x.weight, gn[x.group]) for x in v.groups if x.group in gn), reverse=True)[:4] or [(1., 0)]; t = sum(x for x, _ in g) or 1.
        for i, (x, j) in enumerate(g): J[v.index, i] = j; w_[v.index, i] = x / t
    G = lambda v: np.array([v.x, v.z, -v.y]); P = {k: G(v) for k, v in yer.items()}
    for k in ADLAR:
        if k not in P: P[k] = P[UST[k]]
    H = json.load(open(os.path.join(yol.MOTOR, 'hareket', 'hareket.json'))); A_ = hizala(yonler({k: G(v) for k, v in yer.items()}), H['durus']); c = co.reshape(-1, 3)
    np.savez_compressed(f'{D}/{ad}.npz', pos=c[vi], nrm=no.reshape(-1, 3), uv=uv.reshape(-1, 2), idx=tr, joint=J[vi], wt=w_[vi], kemik=np.stack([P[k] for k in ADLAR]).astype(np.float32), hiza=np.stack([A_[k] for k in ADLAR]).astype(np.float32)); i_ = q.get('insan', {}); json.dump(dict(ucgen=T, boy=float(c[:, 2].max()), doku=px, stil=q.get('stil') or ('yasli' if i_.get('yas', .5) > .7 else 'kadin' if i_.get('cins', 1.) < .5 else 'erkek')), open(f'{D}/{ad}.json', 'w')); print('BAKED', ad, 'hi', len(hi.data.polygons), 'low', T, round(time.time() - t0, 1), 's', flush=True)
import json; from kemik import PARMAK as PARMAK_, hizala, yonler
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; import hazir_karakter as H_; T_ = dict(H_.KARAKTERLER)
    if os.path.exists(os.path.join(yol.PROJE, 'blender', 'karakterler.py')): import karakterler; T_.update(karakterler.KARAKTERLER)
    import rocketbox
    for a in A[0].split(','):
        if a not in T_ and a in rocketbox.LISTE: T_[a] = dict(rocketbox=a)   # Microsoft Rocketbox karakterleri adıyla çağrılır
    eksik = [a for a in A[0].split(',') if a not in T_]
    if eksik: raise SystemExit(f'Karakter tarifi yok: {eksik}. Olanlar: ' + ', '.join(T_))
    for ad in A[0].split(','):
        if T_[ad].get('rocketbox'): rocketbox.karakter(ad, T_[ad], WORK, yol.MOTOR); continue
        if '--onizle' in A: reset(16, 0); M.all.clear(); malzeme._m.clear(); o, _ = kur(ad, T_[ad]); d = os.path.join(WORK, 'karakter'); os.makedirs(d, exist_ok=True); foto(o, f'{d}/{ad}_onizle.png'); [(bpy.data.objects.remove(bpy.data.objects['g']), bpy.data.objects.remove(bpy.data.objects['c']), foto(o, f'{d}/{ad}_onizle_{y}.png', yon=v)) for y, v in (('yan', (1.6, .1, .2)), ('arka', (-.8, -1.4, .3)))]; print('ONIZLE', ad, flush=True)
        else: pisir(ad, T_[ad])
