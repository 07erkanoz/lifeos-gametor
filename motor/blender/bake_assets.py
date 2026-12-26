"""Yüksek -> düşük poligon varlık pişirme.  blender -b -P bake_assets.py -- [--only a,b] [--preview] [--threads n]
Çıktı: work/assets/<ad>.npz (ağ) + <ad>_{albedo,normal,orm}.png + <ad>.blend"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import assets as A, malzeme, yol; yol.varliklar(A)
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda n, d=None: arg[arg.index(n) + 1] if n in arg else d
names = opt('--only').split(',') if '--only' in arg else list(A.ASSETS); preview = '--preview' in arg; thr = int(opt('--threads', 0))
OUT = os.path.join(WORK, 'assets'); os.makedirs(OUT, exist_ok=True)

def studio(o):
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    l = bpy.data.lights.new('g', 'SUN'); l.energy = 4; l.angle = .05; l.color = (1, .9, .75); lo = link(bpy.data.objects.new('g', l)); lo.rotation_euler = (.75, .25, -.7)
    bb = np.array([list(v.co) for v in o.data.vertices]); c = (bb.min(0) + bb.max(0)) / 2; R = np.linalg.norm(bb.max(0) - bb.min(0)) / 2
    cam = bpy.data.cameras.new('c'); cam.lens = 70; co = link(bpy.data.objects.new('c', cam)); d = Vector((.75, -1.1, .65)).normalized()
    if '--on' in arg: d = Vector((.8, 1.1, .35)).normalized()   # önden bakış
    if o.name.startswith('truck'): d = Vector((.8, 1.0, .6)).normalized()
    co.location = Vector(c) + d * R * 4.3; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.camera = co
    s.render.resolution_x = s.render.resolution_y = 384; s.render.film_transparent = True; s.cycles.samples = 24; s.view_settings.view_transform = 'AgX'

for name in names:
    t0 = time.time(); px, fn, tris, *ek = A.ASSETS[name]; px *= 2; scn = reset(16, thr); malzeme._m.clear(); M.all.clear()
    kh = Kit(True); fn(kh); hi = join(kh.obs, name + '_hi')
    if preview:
        studio(hi); scn.render.filepath = os.path.join(OUT, f'pv_{name}.png'); bpy.ops.render.render(write_still=True); print('PV', name, len(hi.data.polygons), round(time.time() - t0, 1), flush=True); continue
    kl = Kit(False); info = fn(kl) or {}; low = join(kl.obs, name)
    # otomatik poligon azaltma
    low.data.calc_loop_triangles(); nt = len(low.data.loop_triangles)
    if nt > tris * 1.1:
        m = low.modifiers.new('d', 'DECIMATE'); m.ratio = tris / nt; m.use_collapse_triangulate = True; select_only([low]); bpy.ops.object.modifier_apply(modifier='d')
    m = low.modifiers.new('t', 'TRIANGULATE'); m.keep_custom_normals = True; select_only([low]); bpy.ops.object.modifier_apply(modifier='t')
    # UV açma
    koru = len(ek) > 1 and ek[1] == 'uv' and len(low.data.uv_layers)   # taranmış modelin kendi açılımı (az dikiş) kalır
    while len(low.data.uv_layers) > (1 if koru else 0): low.data.uv_layers.remove(low.data.uv_layers[-1])
    if not koru: low.data.uv_layers.new(name='UV')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if koru: bpy.ops.uv.select_all(action='SELECT')
    else: bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.006 if px >= 2048 else .012, area_weight=.3, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.004 if px >= 2048 else .01, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    ex = .05 if px >= 2048 else .035
    if ek: ex = ek[0]
    mg = px // 64; az = ek[2] if len(ek) > 2 else 1.; nr = lambda n: max(1, round(n * az))   # az: gürültüsüz (doku kopyalayan) malzemede örnek payı
    if getattr(kh, 'cikartma', None): kh.cikartma.visible_shadow = kh.cikartma.visible_diffuse = False
    hi.hide_render = False; low.hide_render = False; low.visible_camera = True
    for a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'): setattr(low, a, False)
    all_modes('beauty'); nrm = bake(low, [hi], px, 'NORMAL', nr(8), mg, ex, clear=(.5, .5, 1, 1))
    all_modes('color'); alb = bake(low, [hi], px, 'EMIT', nr(12), mg, ex)
    if getattr(kh, 'cikartma', None):   # saydam çıkartma düzlemleri (yazı, şerit): rengi ve saydamlığı ayrı pişer, gövde renginin üstüne biner
        ck = kh.cikartma; c1 = bake(low, [ck], px, 'EMIT', nr(8), 0, ex, clear=(0, 0, 0, 0)); all_modes('alpha'); c2 = bake(low, [ck], px, 'EMIT', nr(8), 0, ex, clear=(0, 0, 0, 0))[..., :1]; alb[..., :3] = alb[..., :3] * (1 - c2) + c1[..., :3] * c2; ck.hide_render = True
    all_modes('emit'); emi = bake(low, [hi], px, 'EMIT', 1, mg, ex)
    all_modes('orm'); orm = bake(low, [hi], px, 'EMIT', nr(32), mg, ex)
    # iki kat pişir, küçült: derz ve cam kenarı tırtıklı kalmaz
    kucult = lambda a: a.reshape(px // 2, 2, px // 2, 2, 4).mean((1, 3)); alb, emi, nrm, orm = map(kucult, (alb, emi, nrm, orm)); px //= 2
    e = np.clip(emi[..., :3].max(-1) / 4., 0, 1); alb[..., 3] = e
    save_np(alb, os.path.join(OUT, name + '_albedo.png')); save_np(nrm, os.path.join(OUT, name + '_normal.png'), False); save_np(orm, os.path.join(OUT, name + '_orm.png'), False)
    me = low.data; me.calc_loop_triangles(); L = len(me.loops); T = len(me.loop_triangles)
    vi = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    no = np.empty(L * 3, np.float32); me.corner_normals.foreach_get('vector', no); uv = np.empty(L * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); tr = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tr)
    np.savez(os.path.join(OUT, name + '.npz'), pos=co.reshape(-1, 3)[vi], nrm=no.reshape(-1, 3), uv=uv.reshape(-1, 2), idx=tr)
    json.dump(dict(info, tris=T, hi=len(hi.data.polygons)), open(os.path.join(OUT, name + '.json'), 'w'))
    all_modes('beauty'); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), compress=True)
    print('BAKED', name, 'hi', len(hi.data.polygons), 'low', T, round(time.time() - t0, 1), 's', flush=True)
