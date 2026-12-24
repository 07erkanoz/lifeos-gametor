"""Ortak doğa ve maket varlıkları: her oyun bunları doğrudan kullanabilir. DOGA: ad -> (atlas karesi, kurucu, LOD0 üçgen[, ışın payı])"""
from lib import *
from malzeme import *

def bridge(k):
    """y boyunca 11 birim; tahta kotu fn ile: z = 1.1*(1-(y/5.5)^2)"""
    W = wood('#c39a66', '#74502c', 'X', 1., moss=.22); H = lambda y: .95 * (1 - (y / 5.5) ** 2); n = 26
    for i in range(n):
        y = -5.35 + 10.7 * i / (n - 1); r = random.Random(i)
        k.box((3.5 + r.uniform(-.15, .15), .37, .12), (r.uniform(-.05, .05), y, H(y) - .06), (math.atan(-2 * .95 * y / 30.25), r.uniform(-.012, .012), r.uniform(-.02, .02)), W, .025, seed=i)
    T = bark('#7d6244', '#38281a', .35, 'Y')
    for s in (-1, 1):
        k.tube([(s * 1.35, y, H(y) - .27) for y in (-5.5, -2.7, 0, 2.7, 5.5)], .16, T, 8, 3)
        for y in (-5.0, -2.5, 0, 2.5, 5.0): k.tube([(s * 1.72, y, H(y) - .55), (s * 1.76, y + .03, H(y) + .85)], [.11, .085], bark(moss=.4), 7, 1)
        for h_, r in ((.78, .05), (.42, .04)):
            pts = []
            for a, b in zip((-5.0, -2.5, 0, 2.5), (-2.5, 0, 2.5, 5.0)): pts += [(s * 1.76, a, H(a) + h_), (s * 1.76, (a + b) / 2, H((a + b) / 2) + h_ - .16)]
            k.tube(pts + [(s * 1.76, 5.0, H(5) + h_)], r, plain('#b89a68', .95, 0, .6), 6, 2)
    return dict()
def rock(i, ton=None, yosun=None):   # çöl/kar kayası için: rock(0, ton=1, yosun=0.)
    def f(k):
        r = np.random.RandomState(100 + i * 7); me = bpy.data.meshes.new('r'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); bm.to_mesh(me); bm.free()
        v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        planes = r.normal(size=(9 + i % 3 * 4, 3)); planes /= np.linalg.norm(planes, axis=1)[:, None]; dd = r.uniform(.55, .95, len(planes))
        rad = np.ones(len(v)); sft = .03 if i < 4 else .12
        for p, d in zip(planes, dd):
            c = v @ p; lim = np.where(c > .05, d / np.maximum(c, .05), 9); h = np.clip(.5 + .5 * (rad - lim) / sft, 0, 1); rad = rad * (1 - h) + lim * h - sft * h * (1 - h)
        a = np.arctan2(v[:, 1], v[:, 0]); n = fbm(v[:, 0] * 1.8 + 5 + i, v[:, 1] * 1.8 + v[:, 2] * 1.3, 5, i) + fbm(v[:, 2] * 1.8 + 9, v[:, 0] * 1.5 - v[:, 1], 5, i + 40)
        rad = rad * (.86 + .16 * n) + .05 * (fbm(v[:, 0] * 7 + v[:, 2] * 3, v[:, 1] * 7 - v[:, 2] * 4, 4, i + 80) - .5)
        sx, sy, sz = [(1.15, .9, .72), (.9, 1.1, 1.05), (1.3, .85, .55), (.8, .85, 1.4), (1.1, 1.0, .5), (1.0, .95, .75)][i]
        v = v * rad[:, None] * (sx, sy, sz); me.vertices.foreach_set('co', v.ravel()); me.update()
        o = k.add(me, None, stone(i % 3 if ton is None else ton, (.55, .45, .6, .5, .15, .2)[i] if yosun is None else yosun))
        if not k.hi:
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 460 / len(o.data.polygons); dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = nm; nm.shade_smooth(); nm.set_sharp_from_angle(angle=3.2)
        return dict(cyl=[(0, 0, .9)])
    return f
def stump(k):
    wob = lambda a, z: 1 + (.10 * math.sin(3 * a + 1) + .07 * math.sin(7 * a)) * max(.35, 1 - z * .4)
    k.lathe([(2.0, -.5), (1.75, 0), (1.35, .5), (1.2, 1.2), (1.18, 1.9), (1.12, 1.98)], 22, mat=bark(moss=.65), wob=wob)
    k.lathe([(1.13, 1.96), (.6, 2.0), (0, 2.0)], 22, mat=endgrain(), wob=wob)
    for a in (.4, 2.1, 3.7, 5.2): k.tube([(1.2 * math.cos(a), 1.2 * math.sin(a), .5), (2.0 * math.cos(a + .1), 2.0 * math.sin(a + .1), .12), (2.9 * math.cos(a + .25), 2.9 * math.sin(a + .25), -.2)], [.45, .28, .1], bark(moss=.65), 8, 2)
    for a, z, r in ((1.2, 1.1, .5), (1.5, .8, .38), (.9, 1.45, .3)): k.lathe([(0, -.06), (r, -.02), (r * .97, .04), (r * .5, .12), (0, .14)], 12, (1.25 * math.cos(a), 1.25 * math.sin(a), z), mat=plain('#c98d4d', .7, 0, .7))
    return dict(cyl=[(0, 0, 1.7)])
def log(k):
    k.tube([(0, -3, .5), (.1, -1, .55), (0, 1, .5), (-.12, 3, .52)], [.55, .5, .52, .46], bark(moss=.6, axis='Y'), 12, 3); k.cyl(.44, .03, (0, -3.01, .5), (math.pi / 2, 0, 0), endgrain(), 14); k.cyl(.38, .03, (-.12, 3.01, .52), (math.pi / 2, 0, 0), endgrain(), 14)
    k.tube([(.3, .6, .8), (.7, .9, 1.4), (.75, 1.1, 1.8)], [.16, .11, .07], bark(moss=.5), 7, 2); return dict(boxes=[(0, 0, .6, 3.1)])
def sign(k):
    k.tube([(0, 0, -.4), (.03, 0, 1.2), (-.02, 0, 2.35)], [.11, .095, .08], bark(moss=.4), 8, 2)
    for z, a, s in ((1.95, .1, 1), (1.5, -.15, -1)):
        k.add([(-.75, -.04, -.17), (.55, -.04, -.17), (.82, -.04, 0), (.55, -.04, .17), (-.75, -.04, .17), (-.75, .04, -.17), (.55, .04, -.17), (.82, .04, 0), (.55, .04, .17), (-.75, .04, .17)], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], wood('#d7b783', '#94693c', 'X', 1.2), (0, -.1, z), (0, a, 0 if s > 0 else math.pi), .02)
    return dict(cyl=[(0, 0, .15)])
def lamp(k):
    k.box((.16, .16, 2.3), (0, 0, 1.05), mat=wood('#e0c08c', '#b08650', 'Z'), bevel=.02); k.lathe([(0, -.24), (.16, -.2), (.21, 0), (.17, .17), (.08, .27), (0, .3)], 10, (0, 0, 2.35), mat=glow('#ffb04a', 2.5)); k.lathe([(.12, .2), (.3, .16), (.12, .36), (0, .42)], 10, (0, 0, 2.35), mat=metal('#7d5a3a', .5)); return dict(cyl=[(0, 0, .14)])
def button(k):
    P = plain('#c9a56a', .35); P = buttonm(); k.lathe([(0, .0), (1.9, 0), (2.05, .06), (2.05, .2), (1.92, .28), (1.7, .24), (1.55, .16), (0, .14)], 32, mat=P)
    for x, y in ((.42, .42), (-.42, .42), (.42, -.42), (-.42, -.42)): k.cyl(.17, .02, (x, y, .15), mat=plain('#1c130b', .9), seg=10)
    for s in (-1, 1): k.tube([(s * .42, -.42, .14), (s * .42, -.2, .22), (s * .42, .2, .22), (s * .42, .42, .14)], .07, plain('#d8d0b8', .9), 6, 2)
@mat
def buttonm():
    m = M('dugme'); w = m.wave(1.1, 5, detail=4); n = m.noise(3, 5); c = m.ramp(m.math('ADD', m.math('MULTIPLY', w, .22), m.math('MULTIPLY', n, .78)), [(.1, hx('#8a5a2c')), (.5, hx('#b98a4e')), (.9, hx('#d9b47c'))]); c = m.mix(c, hx('#4a3a20'), m.ramp(m.noise(6, 6, .75), [(.55, 0.), (.75, .7)]))
    return m.done(c, m.math('ADD', .22, m.math('MULTIPLY', m.noise(8, 5), .35)), 0, m.bump(n, .1, .03), coat=.3)
def acorn(k):
    k.lathe([(0, 0), (.06, .04), (.26, .2), (.36, .5), (.36, .8), (.3, .95)], 14, mat=nutm()); k.lathe([(.36, .72), (.43, .78), (.42, .98), (.28, 1.15), (.06, 1.2), (0, 1.2)], 14, mat=capm()); k.tube([(0, 0, 1.18), (.03, 0, 1.35), (.09, 0, 1.45)], .04, bark(moss=0.), 6, 1); return dict(cyl=[(0, 0, .35)])
@mat
def nutm():
    m = M('palamut'); f = m.noise(16, 5, .6, m.co((1, 1, .1))); return m.done(m.mix(hx('#6b3f17'), hx('#c08a45'), m.ramp(f, [(.35, 0.), (.7, 1.)])), .28, 0, m.bump(f, .2, .02), coat=.3)
@mat
def capm():
    m = M('kapak'); v = m.voro(11, rnd=.5); k = m.ramp(v, [(.1, 1.), (.5, 0.)]); return m.done(m.mix(hx('#3c2a18'), hx('#9a7a50'), k), .85, 0, m.bump(k, .9, .05))
def pinecone(k):
    S = wood('#8a5f38', '#3c2614', 'Z', 1.5); k.lathe([(.1, 0), (.42, .2), (.5, .7), (.3, 1.4), (.05, 1.75)], 8, mat=S); n = 70
    for i in range(n):
        t = i / n; a = i * 2.39996; r = .75 * math.sin(math.pi * (.16 + .8 * t)) ** .8; z = .1 + 1.65 * t
        k.box((.42, .34 * (1.15 - t * .5), .075), (r * .78 * math.cos(a), r * .78 * math.sin(a), z + .05), (0, -.35 - t * .7, a), S, .03, seed=i)
    return dict(cyl=[(0, 0, .8)])
def mush(col, n):
    def f(k):
        r = random.Random(n); P = [(0, 0, 1.), (.62, .25, .7), (-.45, .45, .55), (.1, -.6, .45)][:n]
        for x, y, s in P:
            t = r.uniform(-.12, .12); k.tube([(x, y, -.1), (x + t * .5, y, .5 * s), (x + t, y, 1.15 * s)], [.13 * s, .1 * s, .11 * s], mushstem(), 9, 2)
            k.lathe([(.08 * s, 1.08 * s), (.52 * s, 1.0 * s), (.56 * s, 1.06 * s), (.48 * s, 1.27 * s), (.26 * s, 1.45 * s), (0, 1.52 * s)], 14, (x + t, y, 0), mat=mushcap(col, col == '#a62a18'))
        return dict(cyl=[(0, 0, .16)])
    return f
def bottlecap(k):
    n = 21; wob = lambda a, z: 1 + (.045 * math.cos(n * a) if z < .16 else 0); k.lathe([(1.02, 0), (.98, .1), (.9, .22), (.8, .3), (0, .31)], 42, mat=paint('#2f6f7c', .3, '#b9b6ae', 1.3, .8), wob=wob); k.lathe([(.95, .01), (.85, .2), (0, .22)], 21, mat=metal('#b9b6ae', .4, '#6a4424'))
def fence(k):
    for x in (-1.2, 0, 1.2): k.tube([(x, 0, -.4), (x + .04, .02, .5), (x - .02, 0, 1.0 + .1 * math.sin(x * 5))], [.1, .08, .06], bark(moss=.35), 7, 1)
    k.tube([(-1.6, -.08, .72), (0, -.1, .78), (1.6, -.08, .7)], .06, bark(moss=.35, axis='X'), 6, 2); k.tube([(-1.6, -.08, .35), (0, -.1, .32), (1.6, -.08, .38)], .055, bark(moss=.35, axis='X'), 6, 2); return dict(boxes=[(0, 0, 1.6, .12)])
def pencil(k):
    k.cyl(.2, 4.6, (0, 0, .2), (math.pi / 2, 0, .0), paint('#3f7a5a', .35, '#c99a5e', .8, 0.), 6, .015); k.lathe([(.2, 0), (.05, .42), (0, .52)], 6, (0, -2.3, .2), (math.pi / 2, 0, 0), wood('#dcb27a', '#b98a52', 'Z')); k.cyl(.205, .3, (0, 2.35, .2), (math.pi / 2, 0, 0), metal(), 12); k.cyl(.19, .28, (0, 2.6, .2), (math.pi / 2, 0, 0), plain('#d98d84', .9), 12); return dict(boxes=[(0, 0, .25, 2.7)])
def tree(k):
    B = bark('#6b5238', '#2c2015', .55); k.tube([(0, 0, -.5), (.1, .05, 1.1), (-.25, 0, 2.5), (.2, .1, 3.9), (.0, .0, 5.2)], [.55, .36, .3, .2, .09], B, 10, 3)
    for p, r in (([(-.2, 0, 2.3), (-1.1, .3, 3.0), (-2.0, .35, 3.3)], (.17, .12, .06)), ([(.05, .05, 3.1), (1.0, -.4, 3.9), (1.9, -.6, 4.2)], (.16, .1, .05)), ([(.15, .1, 3.7), (-.1, 1.0, 4.4), (-.3, 1.7, 4.7)], (.13, .09, .05)), ([(0, 0, 1.8), (.6, .9, 2.4), (1.0, 1.5, 2.6)], (.13, .09, .04)), ([(-.1, 0, 2.8), (-.4, -1.0, 3.5), (-.6, -1.6, 3.8)], (.13, .09, .04))): k.tube(p, r, B, 7, 2)
    for a in (.3, 1.7, 3.1, 4.6): k.tube([(.3 * math.cos(a), .3 * math.sin(a), .2), (.8 * math.cos(a), .8 * math.sin(a), 0), (1.4 * math.cos(a + .2), 1.4 * math.sin(a + .2), -.25)], [.28, .17, .06], B, 7, 2)
    return dict(cyl=[(0, 0, .5)])

DOGA = {
    'bridge': (1024, bridge, 2600), **{f'rock{i}': (512, rock(i), 460, .09) for i in range(6)}, 'stump': (512, stump, 900), 'log': (512, log, 420), 'sign': (512, sign, 260),
    'button': (512, button, 500), 'pinecone': (512, pinecone, 900), 'mushA': (512, mush('#a62a18', 4), 800), 'tree': (512, tree, 1100), 'lamp': (256, lamp, 200), 'acorn': (256, acorn, 420),
    'mushB': (256, mush('#c98838', 3), 600), 'bottlecap': (256, bottlecap, 380), 'fence': (256, fence, 300), 'pencil': (256, pencil, 160),
}
def atlas_rects(ASSETS, size=0):
    """2'nin katı kareleri sıralı yerleştir (morton); atlas boyu gereken en küçük kareye iner"""
    n2 = sum((v[0] // 256) ** 2 for v in ASSETS.values()); size = size or next(s for s in (1024, 2048, 4096, 8192) if (s // 256) ** 2 >= n2 and s >= max(v[0] for v in ASSETS.values())); out = {}; idx = 0
    for n, v in sorted(ASSETS.items(), key=lambda kv: -kv[1][0]):
        px = v[0]; u = px // 256; c = idx; idx += u * u; x = y = 0
        for b in range(6): x |= ((c >> (2 * b)) & 1) << b; y |= ((c >> (2 * b + 1)) & 1) << b
        out[n] = (x * 256 / size, y * 256 / size, px / size)
    return out, size
