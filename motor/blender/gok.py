"""Açık dünya çevresi: gökyüzü, ufka uzanan zemin ve uzak tepeler. AYAR['gok'] = dict(zemin='#c9a877', tepe='#a8744a', tepeler=14, boy=(30, 90), bulanik=1.) ile ayarlanır; tamamen başka çevre için blender/cevre.py yaz."""
from lib import *
import malzeme as A, maps
def kur(s, k):
    G = dict(zemin='#c9a877', tepe='#a8744a', tepeler=16, boy=(28, 95), hava=1., toz=1.2, guc=.24); G.update(getattr(maps, 'AYAR', {}).get('gok', {})); g = np.array(next(iter(maps.MAPS.values())).get('gunes', (-.56, .42, .714))); g = g / np.linalg.norm(g); R_ = random.Random(5)
    nt = s.world.node_tree; t = nt.nodes.new('ShaderNodeTexSky'); t.sky_type = 'NISHITA'; t.sun_disc = False; t.sun_elevation = math.asin(g[2]); t.sun_rotation = math.atan2(g[0], g[1]); t.air_density = G['hava']; t.dust_density = G['toz']; nt.links.new(t.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = G['guc']
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 5.; l.color = (1, .88, .7); o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = Vector(g).to_track_quat('Z', 'Y').to_euler()
    m = M('zemin'); z = A.hx(G['zemin']); k.box((9000, 9000, 1), (0, 0, -.6), mat=m.done(m.mix(z, tuple(c * .72 for c in z), m.noise(.006, 5, .6)), .95))
    m = M('tepe'); c = A.hx(G['tepe']); f = m.noise(.03, 6, .65, m.co((.15, .15, 1.6))); mt = m.done(m.mix(tuple(q * .62 for q in c), c, f), .95)
    for i in range(G['tepeler']):   # aşınmış uzak tepeler
        a = 6.283 * (i + R_.uniform(-.35, .35)) / G['tepeler']; d = R_.uniform(520, 1300); h = R_.uniform(*G['boy']) * d / 700; w = h * R_.uniform(.9, 2.2); sec = R_.uniform(0, 9); n = 40; V = []; F = []
        for j, (r, y) in enumerate(((1.5, -.02), (1.12, .28), (.98, .34), (.86, .78), (.78, .96), (.0, 1.))):
            for q in range(n): b = 6.283 * q / n; rr = r * w * (1 + .28 * math.sin(b * 3 + sec) * .6 + .16 * math.sin(b * 7 + sec * 2) + .07 * math.sin(b * 17 + sec)); V.append((d * math.cos(a) + rr * math.cos(b), d * math.sin(a) + rr * math.sin(b) * .7, y * h))
            if j: F += [((j - 1) * n + q, (j - 1) * n + (q + 1) % n, j * n + (q + 1) % n, j * n + q) for q in range(n)]
        k.add(V, F, mt)
