"""Araç önizleme: blender -b -P arac_onizle.py -- sedan [--h .02] [--n 24] [--yer /tmp/x] [--acilar on,yan,arka,ust,yakin] [--pismis] [--ag] [--renk .5,.05,.05]
--pismis: work/assets içindeki düşük ağ ve dokular; --maske: far, stop, plaka tint almaz; --ag: düşük ağın kendisi (dokusuz)."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
arg = sys.argv[sys.argv.index('--') + 1:]; opt = lambda n, d=None: arg[arg.index(n) + 1] if n in arg else d
os.environ['ARAC_H'] = opt('--h', '.018')
if '--boya' in arg: os.environ['ARAC_RENK'] = opt('--boya')
from lib import *
import hazir_arac as H
ad = arg[0]; yer = opt('--yer', '/tmp/arac-deneme/kare'); os.makedirs(yer, exist_ok=True); t0 = time.time(); sc = reset(int(opt('--n', 24)), 6); renk = [float(x) for x in opt('--renk', '1,1,1').split(',')]
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; nt = W.node_tree; sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'NISHITA'; sk.sun_elevation = math.radians(38); sk.sun_rotation = math.radians(float(opt('--gunes', 140))); sk.sun_intensity = .35; sk.sun_size = math.radians(2); nt.links.new(sk.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .16
g = link(bpy.data.objects.new('yer', bpy.data.meshes.new('yer'))); g.data.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); m = M('yer'); m.done(m.ramp(m.noise(30, 4, .7), [(.3, .10), (.7, .16)]), .9); g.data.materials.append(m.mat)
def pismis(ad):
    D = os.path.join(WORK, 'assets', ad); z = dict(np.load(D + '.npz')); z['idx'] = z['idx'].reshape(-1, 3); me = bpy.data.meshes.new(ad); me.from_pydata(z['pos'].tolist(), [], z['idx'].tolist()); uv = me.uv_layers.new(name='UV'); uv.data.foreach_set('uv', z['uv'][z['idx'].ravel()].ravel()); me.shade_smooth(); me.normals_split_custom_set(z['nrm'][z['idx'].ravel()].tolist()); o = link(bpy.data.objects.new(ad, me))
    mt = bpy.data.materials.new(ad); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; T = {}
    for x in ('albedo', 'normal', 'orm'): n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{D}_{x}.png'); n.image.alpha_mode = 'CHANNEL_PACKED'; n.image.colorspace_settings.name = 'sRGB' if x == 'albedo' else 'Non-Color'; T[x] = n.outputs[0]
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[2].default_value = (*(renk if not ad.startswith('teker') else (1, 1, 1)), 1); nt.links.new(T['albedo'], mx.inputs[1]); AL = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0].outputs[1]
    if '--maske' in arg: q = nt.nodes.new('ShaderNodeMath'); q.operation = 'LESS_THAN'; q.inputs[1].default_value = .03; nt.links.new(AL, q.inputs[0]); nt.links.new(q.outputs[0], mx.inputs[0])   # ışıklı parçalar boyanmasın (motorda da önerilir)
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(T['orm'], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(T['normal'], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal']); me.materials.append(mt); print('PISMIS', ad, len(z['idx'])); return o
def kur(ad):
    if '--pismis' in arg: return pismis(ad)
    k = Kit('--ag' not in arg); f = (H.ARACLAR.get(ad) or H.TEKERLER[ad])[1]; f(k); o = join(k.obs, ad); o.data.calc_loop_triangles(); print('AG', ad, len(o.data.loop_triangles), round(time.time() - t0, 1)); return o
o = kur(ad); q = H.OLCU.get(ad)
if q and q.get('teker') in getattr(H, 'TEKERLER', {}):
    w = kur(q['teker'])
    for s in (-1, 1):
        for y in q['dingil']: c = link(bpy.data.objects.new('t', w.data)); c.location = (s * q['iz'] / 2, y, q['teker_r']); c.rotation_euler = (0, 0, 0 if s > 0 else math.pi)
    w.hide_render = True
if '--ag' in arg and '--tel' in arg:
    c = link(o.copy()); c.data = o.data.copy(); wm = c.modifiers.new('w', 'WIREFRAME'); wm.thickness = .006; km = M('tel'); km.done((0, 0, 0), .9); c.data.materials.clear(); c.data.materials.append(km.mat)
for q_ in M.all.values():   # gündüz: ışıklar sönük
    if hasattr(q_, 'bsdf') and q_.bsdf.inputs['Emission Strength'].default_value: q_.bsdf.inputs['Emission Strength'].default_value = 0
cam = bpy.data.cameras.new('c'); co = link(bpy.data.objects.new('c', cam)); sc.camera = co; bb = np.array([v.co[:] for v in o.data.vertices]); c = (bb.min(0) + bb.max(0)) / 2; B = float(np.linalg.norm(bb.max(0) - bb.min(0)))
sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(opt('--poz', 0)); sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.use_persistent_data = True
YON = dict(on=((.72, 1., .30), 60, 1.55), yan=((1, 0, .10), 85, 2.35), arka=((-.8, -1., .38), 60, 1.55), ust=((.25, .12, 1.), 60, 1.6), onduz=((0, 1, .12), 85, 1.6), arkaduz=((0, -1, .12), 85, 1.6), yakin=((.55, 1., .15), 70, .95), arkayakin=((-.6, -1., .12), 70, 1.), alcak=((-.7, -1., -.03), 60, 1.5), sol=((-1, 0, .10), 85, 2.35))
for a in opt('--acilar', 'on,yan,arka,ust').split(','):
    d, f, u = YON[a]; d = Vector(d).normalized(); cam.lens = f; hd = Vector(c) + (Vector((.2 * q['en'], q['boy'] * .33, -.2)) if a == 'yakin' else Vector((-.2 * q['en'], -q['boy'] * .33, -.1)) if a == 'arkayakin' else Vector((0, 0, -.05))); co.location = hd + d * B * u; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{yer}/{ad}{opt("--ek", "")}_{a}.png'; bpy.ops.render.render(write_still=True)
print('KARE', round(time.time() - t0, 1), 's')
