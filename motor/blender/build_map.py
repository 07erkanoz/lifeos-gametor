"""Harita sahnesi + Cycles ön hesaplaması.
blender -b -P build_map.py -- <harita> <env|terrain|props|probes|refs|export|save> [--threads n] [--draft]"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import assets as A, malzeme, plants, world, maps, yol
arg = sys.argv[sys.argv.index('--') + 1:]; name, stage = arg[:2]; thr = int(arg[arg.index('--threads') + 1]) if '--threads' in arg else 0; draft = '--draft' in arg
OUT = os.path.join(WORK, 'maps', name); os.makedirs(OUT, exist_ok=True); AS = lambda f: bul('assets/' + f); TL = lambda f: bul('tiles/' + f); ENV = bul('env.exr'); C_ = maps.MAPS[name]; AYAR = getattr(maps, 'AYAR', {})
SUN = np.array(C_.get('gunes', (-.56, .42, .714))); SUN /= np.linalg.norm(SUN); SUN_E = 13.0; SUN_C = tuple(C_.get('gunes_renk', (1.0, .84, .62))); S = C_['size']
# ışık haritası alan nesneler (büyük: atlasın 1/4'ü, orta: 1/8'i); kalanlar tek ışık örneği kullanır
BUYUK = tuple(AYAR.get('isik_buyuk', ())) + ('bridge',); ORTA = tuple(AYAR.get('isik_orta', ())) + ('stump', 'log', 'tree')
DONER = AYAR.get('doner', []); KORU = AYAR.get('tac', {'tree': 'canopy'})   # dönen parçalar, ağaç taçları
t0 = time.time(); log = lambda *a: print('MAP', name, stage, *a, round(time.time() - t0, 1), 's', flush=True)

def tex(m, path, color=True, uv=None, interp='Linear'):
    n = m.n('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True); n.interpolation = interp
    if not color: n.image.colorspace_settings.name = 'Non-Color'
    n.image.alpha_mode = 'CHANNEL_PACKED'
    if uv: m.put(n.inputs[0], uv)
    return n
def mesh_np(nm, pos, idx, uv=None, nrm=None, mat=None):
    me = bpy.data.meshes.new(nm); n = len(idx) // 3; me.vertices.add(len(pos)); me.vertices.foreach_set('co', np.asarray(pos, np.float32).ravel()); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', np.asarray(idx, np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 3); me.polygons.foreach_set('loop_total', np.full(n, 3)); me.update()
    if uv is not None: me.uv_layers.new(name='UV').data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    me.shade_smooth()
    if nrm is not None: me.normals_split_custom_set(np.asarray(nrm)[idx])
    if mat: me.materials.append(mat)
    return me
def env_scene():
    s = reset(32 if draft or world.ACIK else 192, thr); s.cycles.use_denoising = True; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .12
    try: import cevre
    except ModuleNotFoundError:
        if world.ACIK: import gok as cevre
        else: import oda as cevre
    cevre.kur(s, Kit(False)); g = 4096 if world.ACIK else 1024; pano(s, (0, 0, 12), g, g // 2, os.path.join(WORK, 'env.exr'))   # açık dünyada ufuk resmi oyunda tam çözünürlükte görünür
def pano(s, loc, w, h, path):
    c = bpy.data.cameras.new('p'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o = link(bpy.data.objects.new('p', c)); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); c.clip_end = 5000; s.camera = o; s.render.resolution_x, s.render.resolution_y = w, h; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = path; bpy.ops.render.render(write_still=True)

W = None
def scene(samples=64, foliage='mid', water=False, hi=False, truck=None):
    global W
    s = reset(samples, thr); M.all.clear(); malzeme._m.clear(); W = W or world.World(name); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(ENV, check_existing=True); nt.links.new(e.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = 1.
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = SUN_E; l.angle = math.radians(1.6); l.color = SUN_C; lo = link(bpy.data.objects.new('sun', l)); lo.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler(); s['sun'] = lo.name
    # arazi
    n = W.N; pos = np.stack([W.X, W.Y, W.H], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); a, b, c, d = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]; idx = np.stack([a, b, c, a, c, d], -1).ravel(); uv = np.stack([(W.X / S + .5), (W.Y / S + .5)], -1).reshape(-1, 2)
    m = M('arazi'); sp = m.n('ShaderNodeVertexColor', layer_name='splat'); sx = m.n('ShaderNodeSeparateColor'); m.put(sx.inputs[0], sp.outputs[0]); co = m.co((1 / 4,) * 3); w_ = [sx.outputs[0], sx.outputs[1], sx.outputs[2], sp.outputs[1]]
    cols = [tex(m, TL(f'{t}_albedo.png'), True, co) for t in world.ZEMIN]; nr = [tex(m, TL(f'{t}_nra.png'), False, co) for t in world.ZEMIN]; C = cols[0].outputs[0]; H = cols[0].outputs[1]; acc = w_[0]
    for q in range(1, 4): acc2 = m.math('ADD', acc, w_[q]); f = m.math('DIVIDE', w_[q], m.math('MAXIMUM', acc2, .001)); f = m.ramp(f, [(.35, 0.), (.65, 1.)]); C = m.mix(C, cols[q].outputs[0], f); H = m.mix(H, cols[q].outputs[1], f); acc = acc2
    big = m.noise(.11, 4, .6); C = m.hsv(C, .5, 1, m.math('ADD', .62, m.math('MULTIPLY', big, .76))); m.done(C, .88, 0, m.bump(H, .8, .16) if stage in ('refs', 'probes') else None)
    me = mesh_np('arazi', pos, idx, uv, None, m.mat); at = me.color_attributes.new('splat', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', W.splat.ravel()); terr = link(bpy.data.objects.new('arazi', me))
    # tepsi
    k = Kit(False); wd = malzeme.wood('#a87945', '#5e3b1d', 'X', .12); wy = malzeme.wood('#a87945', '#5e3b1d', 'Y', .12)
    if world.ACIK:   # arazinin çevresinde ufka uzanan zemin
        gm = M('ufuk'); gm.done(gm.hsv(tex(gm, TL(world.ZEMIN[0] + '_albedo.png'), True, gm.co((1 / 4,) * 3)).outputs[0], .5, 1, .95), .9)
        for a, b, c_, d_ in ((-900, -900, 900, -S / 2), (-900, S / 2, 900, 900), (-900, -S / 2, -S / 2, S / 2), (S / 2, -S / 2, 900, S / 2)): link(bpy.data.objects.new('ufuk', mesh_np('ufuk', [(a, b, 0), (c_, b, 0), (c_, d_, 0), (a, d_, 0)], [0, 1, 2, 0, 2, 3], None, None, gm.mat)))
    for sy in () if world.ACIK else (-1, 1): k.box((S + 6, 2.6, 10.), (0, sy * (S / 2 + 1.3), .4), mat=wd); k.box((2.6, S, 10.), (sy * (S / 2 + 1.3), 0, .4), mat=wy)
    # varlıklar
    cache = {}
    def low(nm):
        if nm in cache: return cache[nm]
        z = np.load(AS(f'{nm}.npz')); m = M('v_' + nm); t = tex(m, AS(f'{nm}_albedo.png')); o = tex(m, AS(f'{nm}_orm.png'), False); x = m.n('ShaderNodeSeparateColor'); m.put(x.inputs[0], o.outputs[0]); nm_ = m.n('ShaderNodeNormalMap'); m.put(nm_.inputs['Color'], tex(m, AS(f'{nm}_normal.png'), False).outputs[0]); m.done(t.outputs[0], x.outputs[1], x.outputs[2], nm_.outputs[0], emit=m.math('MULTIPLY', t.outputs[1], 5.))
        cache[nm] = mesh_np(nm, z['pos'], z['idx'], z['uv'], z['nrm'], m.mat); return cache[nm]
    def himesh(nm):
        if not hi: return low(nm)
        kk = 'hi_' + nm
        if kk not in cache:
            with bpy.data.libraries.load(AS(f'{nm}.blend')) as (src, dst): dst.objects = [o for o in src.objects if o.endswith('_hi')]
            cache[kk] = dst.objects[0].data
        return cache[kk]
    objs = {}
    for j, p in enumerate(W.props):
        o = link(bpy.data.objects.new(f"{p['id']}.{j}", himesh(p['id']))); o.location = (p['x'], p['y'], p['z']); o.rotation_euler = (0, 0, p['yaw']); o.scale = (p['s'],) * 3; objs[j] = o
        for q in DONER:
            if q['ev'] == p['id']: o2 = link(bpy.data.objects.new('doner', himesh(q['varlik']))); o2.matrix_world = Matrix.Translation(o.location) @ Matrix.Rotation(p['yaw'], 4, 'Z') @ Matrix.Translation(q['yer'])
    # lambalar: AYAR['lambalar'] = {varlık: dict(guc=watt, renk='#ffd9a0', yer=(x, y, z))}; ışığı haritaya pişer
    for p in W.props:
        q = AYAR.get('lambalar', {}).get(p['id'])
        if q: ld = bpy.data.lights.new('lamba', 'POINT'); ld.energy = q.get('guc', 200); ld.color = malzeme.hx(q.get('renk', '#ffd9a0')); ld.shadow_soft_size = q.get('capi', .12); lo = link(bpy.data.objects.new('lamba', ld)); lo.location = Matrix.Translation((p['x'], p['y'], p['z'])) @ Matrix.Rotation(p['yaw'], 4, 'Z') @ Vector(q.get('yer', (0, 0, 0)))
    PL = plants.all_plants(); fm = M('bitki'); t = tex(fm, TL('foliage_albedo.png')); fm.done(t.outputs[0], .55, 0, None, alpha=fm.math('GREATER_THAN', t.outputs[1], .45)); tr = fm.n('ShaderNodeBsdfTranslucent'); fm.put(tr.inputs[0], fm.hsv(t.outputs[0], .49, 1.1, 1.3)); tp = fm.n('ShaderNodeBsdfTransparent'); mx = fm.n('ShaderNodeMixShader'); mx.inputs[0].default_value = .32; fm.nt.links.new(fm.bsdf.outputs[0], mx.inputs[1]); fm.nt.links.new(tr.outputs[0], mx.inputs[2]); m2 = fm.n('ShaderNodeMixShader'); fm.put(m2.inputs[0], fm.math('GREATER_THAN', t.outputs[1], .45)); fm.nt.links.new(tp.outputs[0], m2.inputs[1]); fm.nt.links.new(mx.outputs[0], m2.inputs[2]); fm.nt.links.new(m2.outputs[0], fm.out.inputs[0])
    pm = {k: mesh_np('pl_' + k, v['pos'], v['idx'], v['uv'], v['nrm'], fm.mat) for k, v in PL.items()}
    for j, p in enumerate(W.props):
        if p['id'] in KORU: o = link(bpy.data.objects.new('taç', pm[KORU[p['id']]])); o.location = objs[j].location; o.rotation_euler = objs[j].rotation_euler; o.scale = objs[j].scale
    cam = getattr(W, 'focus', None)
    for k, I in W.inst.items():
        if k in ('mossA', 'mossB', 'leafA', 'leafB', 'twig', 'spore', 'flower') and foliage == 'mid': continue
        me = pm[k] if k in pm else himesh(k)
        if cam is not None and k in ('mossA', 'mossB'): I = I[np.hypot(I[:, 0] - cam[0], I[:, 1] - cam[1]) < 30]
        for q in I:
            o = bpy.data.objects.new(k, me); s.collection.objects.link(o); x = Vector((q[4], q[5], 1)).normalized(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(x) @ Quaternion((0, 0, 1), q[3]); o.location = q[:3]; o.scale = (q[6],) * 3
    if water:
        wm = M('su'); nz = wm.noise(1.3, 4, .55, wm.co((1, 1, 1))); wm.done((.55, .78, .72, 1), .03, 0, wm.bump(nz, .35, .06), trans=1.); wm.bsdf.inputs['IOR'].default_value = 1.33; lp = wm.n('ShaderNodeLightPath'); tb = wm.n('ShaderNodeBsdfTransparent'); tb.inputs[0].default_value = (.7, .9, .85, 1); ms = wm.n('ShaderNodeMixShader'); wm.nt.links.new(lp.outputs['Is Shadow Ray'], ms.inputs[0]); wm.nt.links.new(wm.bsdf.outputs[0], ms.inputs[1]); wm.nt.links.new(tb.outputs[0], ms.inputs[2]); wm.nt.links.new(ms.outputs[0], wm.out.inputs[0])
        wv = water_mesh(); link(bpy.data.objects.new('su', mesh_np('su', wv['pos'], wv['idx'], None, None, wm.mat)))
    log('sahne', len(bpy.data.objects)); return s, terr, objs
def water_mesh():
    g = 2; X, Y, L, H = [q[::g, ::g] for q in (W.X, W.Y, W.level, W.H)]; e = W.wedge[::g, ::g]; ok = (e < 2.2) & (L > H - .5); n = X.shape[0]; i = np.arange(n * n).reshape(n, n); c = ok[:-1, :-1] | ok[1:, :-1] | ok[:-1, 1:] | ok[1:, 1:]; c &= (e[:-1, :-1] < 3.5) & (e[1:, 1:] < 3.5); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[1:, :-1]], -1)[c].ravel()
    st = W.stream; T = np.gradient(st, axis=0); T /= np.hypot(T[:, 0], T[:, 1])[:, None]; d, k = world.nearest(X, Y, st); px, py, pr = W.c['pond']; sp = np.clip(1.15 - d / 4.5, .12, 1) * np.where(np.hypot(X - px, Y - py) < pr, .3, 1)
    if not len(q): return dict(pos=np.array([[0, 0, -60], [.1, 0, -60], [0, .1, -60]], np.float32), idx=np.arange(3, dtype=np.int32), flow=np.zeros((3, 2), np.float32), depth=np.ones(3, np.float32))
    used, inv = np.unique(q, return_inverse=True); f = lambda a: a.reshape(-1)[used]; return dict(pos=np.stack([f(X), f(Y), f(L)], 1).astype(np.float32), idx=inv.astype(np.int32), flow=np.stack([f(T[k][..., 0] * sp), f(T[k][..., 1] * sp)], 1).astype(np.float32), depth=f(L - H).astype(np.float32))
def smooth_a(a, k):
    for _ in range(k): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a
def setsun(on, wd):
    for o in bpy.data.objects:
        if o.name.startswith('lamba') and o.type == 'LIGHT': o.hide_render = wd == 0   # doğrudan güneş geçişine lamba karışmaz
    bpy.data.lights['sun'].energy = SUN_E if on else 0; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = wd
def light(ob, size_s, size_a, sp_s, sp_a, margin):
    """(güneş görünürlüğü 0..1, ortam+seken RGB)"""
    div = 4 if draft else 1; sc = bpy.context.scene; sc.cycles.diffuse_bounces = 3
    setsun(True, 0); d = bake(ob, None, size_s // div, 'DIFFUSE', sp_s, margin, filters={'DIRECT'})[..., :3]; log('dogrudan')
    d1 = bake(ob, None, size_a // div, 'DIFFUSE', 24, margin, filters={'DIRECT'})[..., :3]; setsun(True, 1.); f = bake(ob, None, size_a // div, 'DIFFUSE', sp_a, margin, filters={'DIRECT', 'INDIRECT'})[..., :3]; amb = oidn(np.maximum(f - d1, .003)); log('ortam')
    N = bake(ob, None, size_s // div, 'NORMAL', 1, margin, normal_space='OBJECT')[..., :3] * 2 - 1; N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-6; nl = N @ SUN; vis = np.clip(d[..., 0] / (SUN_E * SUN_C[0] / math.pi * np.maximum(nl, .12)), 0, 1) * world.ss(0., .12, nl); return vis, amb

# kendi çevresi olan oyunda çevre küresi ilk gerektiğinde pişer
if stage in ('terrain', 'props', 'probes') and (not os.path.exists(ENV) or (not ENV.startswith(WORK) and (world.ACIK or os.path.exists(os.path.join(yol.PROJE, 'blender', 'cevre.py'))))): env_scene(); ENV = os.path.join(WORK, 'env.exr'); log('çevre')
if stage == 'env': env_scene(); log('bitti')
elif stage == 'terrain':
    s, terr, objs = scene(); terr.data.materials[0].node_tree.nodes.active = None; vis, amb = light(terr, 2048, 1024, 12, 72, 0); np.savez_compressed(f'{OUT}/lm_terrain.npz', vis=vis.astype(np.float16), amb=amb.astype(np.float16)); log('ort', amb.mean((0, 1)), vis.mean())
elif stage == 'props':
    s, terr, objs = scene(); rects = {}; big = [j for j, p in enumerate(W.props) if p['id'] in BUYUK]; sm = [j for j, p in enumerate(W.props) if p['id'] in ORTA]; cur = 0
    kat = 1   # çok parçalı haritada kareler küçülür ki hepsi sığsın
    while -(-len(big) // (4 * kat)) * 2 + -(-len(sm) // (8 * kat)) > 8 * kat: kat += 1
    b_, k_ = .25 / kat, .125 / kat; n_ = 4 * kat; LMS = 4096 if kat > 1 and not draft else 2048
    for j in big: rects[j] = (cur % n_ * b_, cur // n_ * b_, b_); cur += 1
    row = -(-cur // n_) * b_; k = 0
    for j in sm: rects[j] = (k % (2 * n_) * k_, row + k // (2 * n_) * k_, k_); k += 1
    log('ışık karesi', len(big), len(sm), 'kat', kat)
    lows = []
    if not rects: rects['bos'] = (0, 0, .125); objs['bos'] = link(bpy.data.objects.new('bos', mesh_np('bos', [(0, 0, -50), (1, 0, -50), (0, 1, -50)], [0, 1, 2], [(0, 0), (1, 0), (0, 1)], None, terr.data.materials[0])))
    for j, r in rects.items():
        o = objs[j]; o2 = bpy.data.objects.new('lm', o.data.copy()); link(o2); bpy.context.view_layer.update(); o2.matrix_world = o.matrix_world.copy(); u = o2.data.uv_layers[0].data; a = np.empty(len(u) * 2, np.float32); u.foreach_get('uv', a); a = a.reshape(-1, 2) * r[2] + r[:2]; lu = o2.data.uv_layers.new(name='LM'); lu.data.foreach_set('uv', a.ravel()); lu.active = True; o.hide_render = True; lows.append(o2)
    ob = join(lows, 'lm'); bake_xform(ob); vis, amb = light(ob, LMS, LMS // 2, 12, 48, 5); ob.hide_render = True
    for j in rects: objs[j].hide_render = False
    # örnek başına ışık probları: kaya/obje/bitki tepesinde yüzen dörtgenler
    PH = dict(fernA=1.55, fernB=1.35, mushA=1.65, mushB=1.65, acorn=1.45, clover=1.0, grass=1.3, flower=1.15, spore=.8); RH = (.80, 1.1, .62, 1.45, .58, .85)
    P = []; keys = [k for k in W.inst if k.startswith('rock') or k in PH]
    for k in keys: I = W.inst[k]; P.append(np.c_[I[:, 0], I[:, 1], I[:, 2] + I[:, 6] * (PH[k] if k in PH else RH[int(k[4])]) + .12])
    hp = {'button': .5, 'lamp': 2.9, 'sign': 2.5, 'pinecone': 1.9, 'pencil': .5, 'bottlecap': .4, 'fence': 1.3, 'tree': 7.0, **AYAR.get('isik_yuksek', {})}; pj = [j for j, p in enumerate(W.props) if p['id'] in hp]; yk = lambda q: hp[q['id']] if isinstance(hp[q['id']], tuple) else (hp[q['id']], 0.); g_ = SUN[:2] / (np.hypot(*SUN[:2]) + 1e-6)   # (yükseklik, güneşe doğru kayma): kalın gövdeli ağaçta örnek gövdenin içinde kalmasın
    P.append(np.array([[W.props[j]['x'] + g_[0] * yk(W.props[j])[1] * W.props[j]['s'], W.props[j]['y'] + g_[1] * yk(W.props[j])[1] * W.props[j]['s'], W.props[j]['z'] + yk(W.props[j])[0] * W.props[j]['s']] for j in pj]).reshape(-1, 3)); P = np.concatenate(P + [np.array([[0, 0, 3.]])] if not sum(map(len, P)) else P); n = len(P); G = 80; assert n <= G * G, n
    q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * .16; v = np.zeros((n, 4, 3)); v[..., :2] = P[:, None, :2] + q[None]; v[..., 2] = P[:, None, 2]; c = np.stack([np.arange(n) % G, np.arange(n) // G], 1); uv = (c[:, None] + (q[None] / .32 + .5)) / G; i = np.arange(n) * 4; idx = np.stack([i, i + 1, i + 2, i, i + 2, i + 3], 1).ravel()
    pm = M('prob'); pm.done((.8, .8, .8, 1), 1.); po = link(bpy.data.objects.new('prob', mesh_np('prob', v.reshape(-1, 3), idx, uv.reshape(-1, 2), None, pm.mat)))
    for a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'): setattr(po, a, False)
    dv = draft; draft = False; pv, pa = light(po, G * 4, G * 4, 48, 128, 0); draft = dv; rs = lambda a: a.reshape(G, 4, G, 4, -1)[:, 1:3, :, 1:3].mean((1, 3)).reshape(G * G, -1)[:n]
    np.savez_compressed(f'{OUT}/lm_props.npz', vis=vis.astype(np.float16), amb=amb.astype(np.float16), pvis=rs(pv[..., None]), pamb=rs(pa), pn=np.array([len(W.inst[k]) for k in keys])); json.dump(dict(rects=rects, keys=keys, pj=pj), open(f'{OUT}/lm_props.json', 'w')); log('ort', amb.mean((0, 1)), n)
elif stage == 'probes':
    s, terr, objs = scene(96 if not draft else 16, water=False); st = W.stream; L = []
    pts = [(q['x'], q['y'], q['z'] + 1.8) for q in W.pads] + [(x, y, float(W.h(x, y)) + 2.) for x, y in ((0, 0), (S * .28, S * .28), (-S * .28, S * .28), (S * .28, -S * .28), (-S * .28, -S * .28))] if W.kuru else [(W.c['pond'][0], W.c['pond'][1], float(W.samp(W.level, *W.c['pond'][:2])) + 1.3)] + [(b['x'], b['y'], b['z'] + 2.4) for b in W.bridges] + [(q['x'], q['y'], q['z'] + 1.8) for q in W.pads] + [(float(st[int(len(st) * t)][0]), float(st[int(len(st) * t)][1]), float(W.slevel[int(len(st) * t)]) + 1.2) for t in (.17, .86)]
    for i, p in enumerate(pts): pano(s, p, 256, 128, f'{OUT}/probe{i}.exr'); L.append([float(x) for x in p])
    json.dump(L, open(f'{OUT}/probes.json', 'w')); log(len(L))
elif stage == 'refs':
    W = world.World(name); R0 = W.roads[0]; cams = []
    def rcam(tag, ri, xy, back=6.6, up=3.4, side=0., look=2.0, fov=34, flip=False):
        r = W.roads[ri]; j = int(np.hypot(r['P'][:, 0] - xy[0], r['P'][:, 1] - xy[1]).argmin()); P, z = r['P'], r['z']; n = len(P); d = P[(j + 2) % n] - P[(j - 2) % n]; d = d / np.hypot(*d) * (-1 if flip else 1); q = P[j]; h = float(max(W.h(*q), 0 if 0 else -9)); 
        for b in W.bridges:
            rel = np.hypot(q[0] - b['x'], q[1] - b['y'])
            if rel < 5.4: h = b['z'] + .95 * (1 - (rel / 5.5) ** 2)
        s_ = np.array([-d[1], d[0]]); c = q - d * back + s_ * side; g = max(float(W.h(*c)), h - 1.); cams.append(dict(tag=tag, truck=[float(q[0]), float(q[1]), h, math.atan2(-d[0], d[1])], pos=[float(c[0]), float(c[1]), max(h + up, g + 1.6)], target=[float(q[0] + d[0] * look), float(q[1] + d[1] * look), h + .7], fov=fov))
    for a in C_['kameralar']: rcam(*a)
    json.dump(cams, open(f'{OUT}/cams.json', 'w'), indent=1); only = arg[arg.index('--cam') + 1].split(',') if '--cam' in arg else [c['tag'] for c in cams]
    for c in cams:
        if c['tag'] not in only: continue
        W.focus = c['truck']; s, terr, objs = scene(64 if not draft else 20, 'full', True, True); z = {}
        KH = getattr(A, 'KAHRAMAN', []); iz, dg = getattr(A, 'KAHRAMAN_OLCU', (1., 1.))
        for nm, _ in KH:
            with bpy.data.libraries.load(AS(f'{nm}.blend')) as (src, dst): dst.objects = [o for o in src.objects if o.endswith('_hi')]
            z[nm] = dst.objects[0].data
        x, y, h, yw = c['truck']; g = [W.h(x + math.cos(yw) * a - math.sin(yw) * b, y + math.sin(yw) * a + math.cos(yw) * b) for a, b in ((-iz / 2, dg / 2), (iz / 2, dg / 2), (-iz / 2, -dg / 2), (iz / 2, -dg / 2))]; 
        if abs(h - np.mean(g)) > .4: g = [h] * 4
        T_ = Matrix.Translation((x, y, float(np.mean(g)) + .02)) @ Matrix.Rotation(yw, 4, 'Z') @ Matrix.Rotation(math.atan2((g[0] + g[1] - g[2] - g[3]) / 2, dg), 4, 'X') @ Matrix.Rotation(math.atan2((g[0] + g[2] - g[1] - g[3]) / 2, iz), 4, 'Y')
        for nm, yer in KH:
            for q in yer: link(bpy.data.objects.new(nm, z[nm])).matrix_world = T_ @ Matrix.Translation(q)
        cd = bpy.data.cameras.new('c'); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(c['fov']); co = link(bpy.data.objects.new('c', cd)); co.location = c['pos']; d = Vector(c['target']) - Vector(c['pos']); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = (Vector((x, y, h + .7)) - Vector(c['pos'])).length; cd.sensor_height = 24; cd.dof.aperture_fstop = .55 * 1.; cd.dof.aperture_fstop = (cd.lens / 1000) / .16; cd.clip_end = 5000
        s.camera = co; s.render.resolution_x, s.render.resolution_y = (1280, 720) if not draft else (640, 360); s.render.image_settings.file_format = 'OPEN_EXR'; s.render.filepath = f"{OUT}/ref_{c['tag']}.exr"; bpy.ops.render.render(write_still=True); log(c['tag'])
        if '--save' in arg: bpy.ops.file.pack_all() if 0 else None; bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{name}.blend', compress=True)
elif stage == 'export':
    W = world.World(name); wv = water_mesh(); W.H.astype(np.float32).tofile(f'{OUT}/height.bin'); np.save(f'{OUT}/splat.npy', W.splat); np.savez(f'{OUT}/water.npz', **wv); np.savez(f'{OUT}/inst.npz', **W.inst)
    lv = np.where(W.wedge < 2.5, W.level, -99).astype(np.float32); lv[::2, ::2].tofile(f'{OUT}/level.bin')
    json.dump(dict(id=name, title=W.c['title'], size=S, n=W.N, sun=[float(x) for x in SUN], sunColor=[SUN_E / math.pi * c for c in SUN_C], tone=W.c['tone'], acik=world.ACIK, spinners=[dict(host=q['ev'], mesh=q['varlik'], at=[q['yer'][0], q['yer'][2], -q['yer'][1]], speed=q.get('hiz', .7)) for q in DONER], crowns=KORU, props=W.props, pads=W.pads, places=W.places, bridges=W.bridges, roads=[dict(w=r['w'], closed=r['closed'], pts=[[round(float(a), 3), round(float(b), 3), round(float(z), 3)] for (a, b), z in zip(r['P'], r['z'])]) for r in W.roads], stream=[[round(float(a), 2), round(float(b), 2), round(float(z), 2)] for (a, b), z in zip(W.stream, W.slevel) if not W.kuru]), open(f'{OUT}/map.json', 'w'))
    P = plants.all_plants(); np.savez(f'{WORK}/plants.npz', **{f'{k}__{a}': v for k, d in P.items() for a, v in d.items()})
    # exr -> npy
    for f in ([ENV] if ENV.startswith(WORK) else []) + [f'{OUT}/{x}' for x in os.listdir(OUT) if x.endswith('.exr')]: im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; np.save(f[:-4] + '.npy', img_np(im)[..., :3].astype(np.float16))
    log('bitti')
