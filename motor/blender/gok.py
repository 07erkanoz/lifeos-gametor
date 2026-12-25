"""Açık dünya çevresi: gökyüzü, ufka uzanan zemin ve uzak tepeler. AYAR['gok'] = dict(resim='<gametor kaynak al ile alınan gökyüzü>', zemin='#c9a877', tepe='#a8744a', tepeler=14, boy=(30, 90), bulanik=1.) ile ayarlanır; tamamen başka çevre için blender/cevre.py yaz."""
from lib import *
import malzeme as A, maps
def kur(s, k):
    G = dict(zemin='#c9a877', tepe='#a8744a', tepeler=16, boy=(28, 95), hava=1., toz=1.2, guc=.24); G.update(getattr(maps, 'AYAR', {}).get('gok', {})); g = np.array(next(iter(maps.MAPS.values())).get('gunes', (-.56, .42, .714))); g = g / np.linalg.norm(g); R_ = random.Random(5)
    nt = s.world.node_tree
    if G.get('resim'):   # fotoğraf gökyüzü: resimdeki güneş haritanın güneşine döndürülür
        import yol; im = bpy.data.images.load(os.path.join(yol.PROJE, 'blender', 'gok', G['resim'] + '.hdr')); W, H = im.size; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); L = px.reshape(H, W, 4)[..., :3].mean(-1); L = L[:H // 8 * 8, :W // 8 * 8].reshape(H // 8, 8, W // 8, 8).mean((1, 3)); L[:H // 16] = 0; j, i = np.unravel_index(L.argmax(), L.shape); az = (.5 - (i + .5) / L.shape[1]) * 2 * math.pi; el = ((j + .5) / L.shape[0] - .5) * math.pi; hedef = math.atan2(g[1], g[0])
        t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = im; mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2] = az - hedef; nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0])
        c = nt.nodes.new('ShaderNodeVectorMath'); c.operation = 'MINIMUM'; c.inputs[1].default_value = (12, 12, 12); nt.links.new(t.outputs[0], c.inputs[0]); nt.links.new(c.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = G.get('resimGuc', 1.); print('GOK', G['resim'], 'güneş yüksekliği', round(math.degrees(el)), 'haritada', round(math.degrees(math.asin(g[2]))), flush=True)
    else: t = nt.nodes.new('ShaderNodeTexSky'); t.sky_type = 'NISHITA'; t.sun_disc = False; t.sun_elevation = math.asin(g[2]); t.sun_rotation = math.atan2(g[0], g[1]); t.air_density = G['hava']; t.dust_density = G['toz']; nt.links.new(t.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = G['guc']
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 5.; l.color = (1, .88, .7); o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = Vector(g).to_track_quat('Z', 'Y').to_euler()
    m = M('zemin'); z = A.hx(G['zemin']); k.box((9000, 9000, 1), (0, 0, -.6), mat=m.done(m.mix(z, tuple(c * .72 for c in z), m.noise(.006, 5, .6)), .95))
    if G.get('dag', 150): return daglar(k, G)
    m = M('tepe'); c = A.hx(G['tepe']); f = m.noise(.03, 6, .65, m.co((.15, .15, 1.6))); mt = m.done(m.mix(tuple(q * .62 for q in c), c, f), .95)
    for i in range(G['tepeler']):   # aşınmış uzak tepeler
        a = 6.283 * (i + R_.uniform(-.35, .35)) / G['tepeler']; d = R_.uniform(520, 1300); h = R_.uniform(*G['boy']) * d / 700; w = h * R_.uniform(.9, 2.2); sec = R_.uniform(0, 9); n = 40; V = []; F = []
        for j, (r, y) in enumerate(((1.5, -.02), (1.12, .28), (.98, .34), (.86, .78), (.78, .96), (.0, 1.))):
            for q in range(n): b = 6.283 * q / n; rr = r * w * (1 + .28 * math.sin(b * 3 + sec) * .6 + .16 * math.sin(b * 7 + sec * 2) + .07 * math.sin(b * 17 + sec)); V.append((d * math.cos(a) + rr * math.cos(b), d * math.sin(a) + rr * math.sin(b) * .7, y * h))
            if j: F += [((j - 1) * n + q, (j - 1) * n + (q + 1) % n, j * n + (q + 1) % n, j * n + q) for q in range(n)]
        k.add(V, F, mt)

def daglar(k, G):
    """ufku çeviren aşınmış sıradağlar: tek halka yükselti ağı; sırtlar, dereler, eğime göre kaya/kum, uzaklık pusu. dag: en yüksek tepe (m), 0 ise eski mesalar"""
    na, nr = 1440, 150; a = np.linspace(0, 2 * math.pi, na, endpoint=False); r = 240 * (3600 / 240) ** (np.linspace(0, 1, nr)); A_, R = np.meshgrid(a, r); X, Y = R * np.cos(A_), R * np.sin(A_); sd = G.get('tohum', 5)
    wx, wy = (fbm(X / 420, Y / 420, 3, sd + 1) - .5) * 260, (fbm(X / 420, Y / 420, 3, sd + 2) - .5) * 260; h = np.zeros_like(X); am = 1.; w = 1.; t = 0
    for o in range(6): q = 1 - np.abs(2 * vnoise((X + wx) / 520 * 2.03 ** o + 31.7 * o, (Y + wy) / 520 * 2.03 ** o - 11.3 * o, sd + 10 + o) - 1); q = q * q * w; h += q * am; t += am; w = np.clip(q * 1.9, 0, 1); am *= .43   # sırtlı gürültü: yamaçlar dallanır
    h = h / t; yer = smooth(.36, .68, fbm(np.cos(A_) * 1.7 + 4, np.sin(A_) * 1.7 + 4, 3, sd + 3)); z = G.get('dag', 150) * (h ** 1.25) * 1.9 * (.16 + .84 * yer) * smooth(330, 1500, R) * (.75 + .5 * smooth(1200, 3200, R)) - 1.2
    i = np.arange(na * nr).reshape(nr, na); j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new('dag'); me.from_pydata(np.stack([X, Y, z], -1).reshape(-1, 3).tolist(), [], F.tolist()); me.shade_smooth(); o = link(bpy.data.objects.new('dag', me))
    m = M('dag'); c = A.hx(G['tepe']); zc = A.hx(G['zemin']); koyu = tuple(q * .42 for q in c); co = m.co((.004, .004, .03)); kaya = m.mix(koyu, c, m.ramp(m.noise(6, 8, .68, co, 1.2), [(.32, 0.), (.66, 1.)])); eg = m.ramp(m.math('ADD', m.normal('Z'), m.math('MULTIPLY', m.math('SUBTRACT', m.noise(.05, 6, .65), .5), .35)), [(.78, 0.), (.93, 1.)]); x = m.mix(kaya, tuple(q * .9 for q in zc), eg)
    cd = m.n('ShaderNodeCameraData'); pus = m.math('SUBTRACT', 1., m.math('EXPONENT', m.math('MULTIPLY', cd.outputs['View Distance'], -1. / G.get('pus', 4200)))); m.done(x, .95, 0, m.bump(m.noise(.06, 9, .7), 1., 9.)); em = m.n('ShaderNodeEmission'); m.put(em.inputs[0], G.get('pusRenk', (.42, .52, .66))); em.inputs[1].default_value = .75; mx = m.n('ShaderNodeMixShader'); m.put(mx.inputs[0], pus); m.nt.links.new(m.bsdf.outputs[0], mx.inputs[1]); m.nt.links.new(em.outputs[0], mx.inputs[2]); m.nt.links.new(mx.outputs[0], m.out.inputs[0]); me.materials.append(m.mat)
