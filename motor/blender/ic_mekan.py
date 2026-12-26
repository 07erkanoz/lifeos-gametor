"""Camın arkasındaki odalar: 8 dükkân + 8 ev/iş yeri. Her oda pencerenin önündeki tek noktadan pişer; renk RGB'ye, camdan uzaklık alfaya yazılır.
Gölgelendirici (sehir.frag, ic_mekan) uzaklıkla ışını yürütüp gerçek derinlik verir. Çıktı: work/ic_a.png (4096 x 2048: üstte 4x2 dükkân, altta 8 ev).
kullanım: blender -b -P ic_mekan.py -- <çıktı klasörü> [ad,ad] [--ornek 40] [--is 0/2]     Oda: x sağa, y içeri, z yukarı; pencere y = 0 düzlemi."""
import bpy, sys, os, json, math, random
import numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; O = os.path.abspath(A[0]); bay = lambda n, d: A[A.index(n) + 1] if n in A else d; SEC = [a for a in A[1:2] if not a.startswith('--')]; ORN = int(bay('--ornek', 40)); IS, ISN = map(int, bay('--is', '0/1').split('/')); os.makedirs(O + '/ic', exist_ok=True)
D = os.path.expanduser(os.environ.get('GAMETOR_KAYNAK', '~/.cache/gametor-kaynak'))
DUKKAN = dict(W=4.2, H=3.1, D=5.0, K=4.0, px=(1024, 768)); EV = dict(W=3.6, H=2.7, D=3.8, K=3.4, px=(512, 512))   # K: kameranın camdan uzaklığı; sehir.frag aynı sayıları kullanır
S = bpy.context.scene; C = None; R = random.Random(1); ONB = {}
def temiz():
    bpy.ops.wm.read_factory_settings(use_empty=True); global S, C; S = bpy.context.scene; C = S.collection; ONB.clear()
def renk(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1,)
def mal(ad, h='cccccc', puruz=.6, metal=0, isik=0, doku=None, karo=1., normal=True, tint=None):
    k = f'{ad}{h}{doku}{isik}'; m = bpy.data.materials.get(k)
    if m: return m
    m = bpy.data.materials.new(k); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = renk(h); b.inputs['Roughness'].default_value = puruz; b.inputs['Metallic'].default_value = metal
    if isik: b.inputs['Emission Color'].default_value = renk(h); b.inputs['Emission Strength'].default_value = isik
    if doku:
        t = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / karo,) * 3; l.new(t.outputs['Object'], mp.inputs[0])
        def im(q, renkli):
            i = n.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{D}/ambientcg/{doku}_1K/{q}.jpg', check_existing=True); i.projection = 'BOX'; i.projection_blend = .1; i.image.colorspace_settings.name = 'sRGB' if renkli else 'Non-Color'; l.new(mp.outputs[0], i.inputs[0]); return i.outputs[0]
        c = im('Color', True)
        if h != 'ffffff': mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; l.new(c, mx.inputs[6]); mx.inputs[7].default_value = renk(h); c = mx.outputs[2]
        l.new(c, b.inputs['Base Color']); p = f'{D}/ambientcg/{doku}_1K/NormalGL.jpg'
        if os.path.exists(p): nm = n.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .7; l.new(im('NormalGL', False), nm.inputs[1]); l.new(nm.outputs[0], b.inputs['Normal'])
    return m
def ag(ad, V, F, m, duz=False):
    me = bpy.data.meshes.new(ad); me.from_pydata(V, [], F); me.materials.append(m); me.update(); o = bpy.data.objects.new(ad, me); C.objects.link(o)
    if duz: me.shade_smooth()
    return o
def kutu(x0, y0, z0, x1, y1, z1, m, pah=0):
    V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; o = ag('k', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    if pah: b = o.modifiers.new('b', 'BEVEL'); b.width = pah; b.segments = 2
    return o
def donel(P, m, x, y, z, ex=1, ey=1, n=20):   # döndürülmüş kesit: şişe, tabak, manken
    V = [(x + r * ex * math.cos(a * 2 * math.pi / n), y + r * ey * math.sin(a * 2 * math.pi / n), z + h) for r, h in P for a in range(n)]; F = [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(len(P) - 1) for a in range(n)]; return ag('d', V, F, m, True)
MD = lambda ad: next(os.path.join(a, f) for c in ('1k', '2k') for a, _, L in os.walk(f'{D}/polyhaven/{ad}_{c}') for f in L if f.endswith('.glb'))
def koy(ad, x, y, yon=0, s=1, z=0, asili=False):
    """Poly Haven modeli: tabanı z'de, ortası x, y'de; yon derece (0: yüzü cama)"""
    if ad not in ONB:
        e = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=MD(ad)); Y = [o for o in bpy.data.objects if o not in e]; bpy.context.view_layer.update(); M = [o for o in Y if o.type == 'MESH']; P = [o.matrix_world @ v.co for o in M for v in o.data.vertices]; mn = [min(p[i] for p in P) for i in range(3)]; mx = [max(p[i] for p in P) for i in range(3)]
        T = Matrix.Translation((-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mx[2] if asili else -mn[2])); ONB[ad] = [(o.data, T @ o.matrix_world) for o in M]
        for o in Y: bpy.data.objects.remove(o)
    G = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yon), 4, 'Z') @ Matrix.Scale(s, 4)
    for d, m in ONB[ad]: o = bpy.data.objects.new(ad, d); o.matrix_world = G @ m; C.objects.link(o)
def isik(x, y, z, guc, boy=.4, r='ffdfb8', by=None):
    l = bpy.data.lights.new('i', 'AREA'); l.energy = guc; l.size = boy; l.color = renk(r)[:3]; l.shape = 'RECTANGLE'; l.size_y = by or boy; o = bpy.data.objects.new('i', l); o.location = (x, y, z); C.objects.link(o); o.visible_camera = False
def kabuk(q, duvar='d8d0c2', zemin=('WoodFloor051', 1.6), tavan='e6e4de', arka=None, zr='ffffff', supur='efece4'):
    W, H, d = q['W'] / 2, q['H'], q['D']; z = mal('zemin', zr, .45, doku=zemin[0], karo=zemin[1]); w = mal('duvar', duvar, .85); a = mal('duvar', arka or duvar, .85); t = mal('tavan', tavan, .9); s = mal('supur', supur, .5)
    ag('z', [(-W, -.3, 0), (W, -.3, 0), (W, d, 0), (-W, d, 0)], [(0, 1, 2, 3)], z); ag('t', [(-W, -.3, H), (-W, d, H), (W, d, H), (W, -.3, H)], [(0, 1, 2, 3)], t); ag('a', [(-W, d, 0), (W, d, 0), (W, d, H), (-W, d, H)], [(0, 1, 2, 3)], a)
    ag('s', [(-W, -.3, 0), (-W, d, 0), (-W, d, H), (-W, -.3, H)], [(0, 1, 2, 3)], w); ag('g', [(W, d, 0), (W, -.3, 0), (W, -.3, H), (W, d, H)], [(0, 1, 2, 3)], w); kutu(-W, d - .02, 0, W, d, .1, s); kutu(-W, 0, 0, -W + .02, d, .1, s); kutu(W - .02, 0, 0, W, d, .1, s)
RK = '8a2f2a 2d4f6e c49a3a 3e5d43 6b4a35 d8cdb8 a65a3a 4a3a52 27303a b8b0a2 7a8a86 963d4e e6e0d2 55614a'.split(); CANLI = 'c8382c e0a020 2a6cb0 3c9050 f0ece0 e07a28 7a3a8a d84a70 f0d040 2aa0a8'.split(); SOLUK = 'f2f4f4 dfe9ee cfe3d8 f6f0e4 e4eef6 a8cfc0 88b4d0 f0f0f0'.split()
def mallar(x0, x1, y, z, h, tur, der=.24):
    """bir rafın üstünü doldurur: kitap, kutu, sise, konserve, kumas, ilac"""
    x = x0
    while x < x1 - .02:
        if tur == 'kitap':
            w = R.uniform(.018, .05); b = h * R.uniform(.62, .92); c = R.choice(RK)
            if R.random() < .06: x += R.uniform(.04, .14); continue
            kutu(x, y + R.uniform(0, .03), z, min(x + w, x1), y + der * .75, z + b, mal('kt', c, .55)); R.random() < .5 and kutu(x + w * .15, y - .001, z + b * .72, x + w * .85, y + .03, z + b * .8, mal('kt', 'd8b860', .4)); x += w + .002
        elif tur in ('kutu', 'ilac'):
            c = R.choice(CANLI if tur == 'kutu' else SOLUK); w = R.uniform(.09, .2) if tur == 'kutu' else R.uniform(.05, .13); b = h * R.uniform(.5, .88) if tur == 'kutu' else h * R.uniform(.35, .7); k = R.randint(1, 3); m = mal('ku', c, .4); e = mal('ku', R.choice(CANLI if tur == 'ilac' else ['f4f0e6', '222428', 'f0d040']), .4)
            for i in range(k):
                if x + w > x1: break
                kutu(x, y, z, x + w - .006, y + der * .8, z + b, m); kutu(x + w * .12, y - .002, z + b * .5, x + w * .8, y + .01, z + b * .78, e); kutu(x + w * .2, y - .002, z + b * .2, x + w * .6, y + .01, z + b * .27, e); x += w
            x += .012
        elif tur == 'sise':
            r = R.uniform(.028, .045); b = h * R.uniform(.7, .92); m = mal('ss', R.choice('2f4a2a 5a2f18 1f2d3a a83020 d8a030 e8e4d8 6a1a24'.split()), .15); donel([(0, 0), (r, 0), (r, b * .6), (r * .38, b * .78), (r * .36, b), (0, b)], m, x + r, y + .08, z, n=10); donel([(r * 1.02, b * .2), (r * 1.02, b * .48)], mal('et', R.choice(['f0e8d0', 'd0a040', 'c03028', 'f4f4f0']), .6), x + r, y + .08, z, n=10); x += r * 2 + .008
        elif tur == 'konserve':
            r = .04; m = mal('kn', R.choice(CANLI), .3); k = R.randint(1, 4)
            for i in range(k):
                if x + r * 2 > x1: break
                for j in range(1 + (h > .24)): donel([(0, 0), (r, 0), (r, .105), (0, .105)], m, x + r, y + .07, z + j * .108, n=12)
                x += r * 2 + .004
            x += .02
        elif tur == 'kumas':
            w = .27; c = R.choice(RK + ['f0ede6', '1c1e22', 'a9b4bd'])
            for j in range(R.randint(2, 6)): kutu(x + R.uniform(0, .012), y + R.uniform(0, .02), z + j * .036, x + w, y + der, z + j * .036 + .033, mal('ks', c if R.random() < .6 else R.choice(RK), .95, doku='Fabric030', karo=.3), .012)
            x += w + .05
def raf(x0, x1, y, h, katlar, tur, m=None, der=.32, yan=True, z0=.12):
    """duvar rafı; y: ön yüzü, içeri der kadar"""
    m = m or mal('raf', 'ffffff', .5, doku='Wood049', karo=1.2); kutu(x0, y + der - .015, 0, x1, y + der, h, m)
    if yan: kutu(x0 - .03, y, 0, x0, y + der, h, m); kutu(x1, y, 0, x1 + .03, y + der, h, m)
    ad = (h - z0) / katlar
    for i in range(katlar + 1):
        z = z0 + i * ad; kutu(x0, y, z - .03, x1, y + der, z, m)
        if i < katlar and tur: mallar(x0 + .02, x1 - .02, y + .03, z, ad - .05, tur[i % len(tur)] if isinstance(tur, (list, tuple)) else tur, der - .08)
def yan_raf(sol, y0, y1, h, katlar, tur, m, W, der=.35):   # yan duvara dönük raf: raf() yapılıp döndürülür
    e = set(C.objects); raf(-(y1 - y0) / 2, (y1 - y0) / 2, 0, h, katlar, tur, m, der); G = Matrix.Translation((-W / 2 + der if sol else W / 2 - der, (y0 + y1) / 2, 0)) @ Matrix.Rotation(math.radians(90 if sol else -90), 4, 'Z')
    for o in set(C.objects) - e: o.matrix_world = G @ o.matrix_world
def giysi(x, y, z, boy, c, yon=0, en=.44):
    """askıda giysi: omuzdan inen kıvrımlı kumaş, yüzü x-z düzleminde"""
    n, k = 14, 12; f = R.uniform(0, 6); V, F = [], []
    for s in (-1, 1):
        for i in range(k + 1):
            t = i / k; w = en / 2 * (.86 + .22 * t)
            for j in range(n + 1): u = j / n * 2 - 1; V.append((u * w, s * (.035 + .02 * t) * math.sqrt(max(0, 1 - u ** 4)) + .014 * t * math.sin(u * 9 + f + s), -t * boy - .10 * abs(u) ** 1.6 * (1 - t)))
    q = (k + 1) * (n + 1)
    for s in range(2):
        for i in range(k):
            for j in range(n): a = s * q + i * (n + 1) + j; F.append((a, a + 1, a + n + 2, a + n + 1))
    o = ag('gy', V, F, mal('gy', c, .95, doku='Fabric048', karo=.25), True); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yon), 4, 'Z')
def aski(x0, x1, y, h, boy=.8, yonlu=True, ara=.075):
    m = mal('mt', '2a2a2c', .35, 1); kutu(x0, y - .012, h, x1, y + .012, h + .025, m); [kutu(x - .012, y - .012, 0, x + .012, y + .012, h, m) for x in (x0, x1)]; x = x0 + .08; c = R.choice(RK)
    while x < x1 - .06:
        if R.random() < .35: c = R.choice(RK + ['1c1e22', 'f0ede6', 'a9b4bd'])
        giysi(x, y, h - .05, boy * R.uniform(.85, 1.1), c, 90 + R.uniform(-14, 14)); x += ara * R.uniform(.8, 1.3)
def manken(x, y, c1, c2, etek=False, z=0):
    ten = mal('mk', 'e8e2da', .35); m = mal('mt', '2a2a2c', .35, 1); donel([(0, 0), (.17, 0), (.17, .012), (.014, .02), (.012, .75)], m, x, y, z)
    k = mal('u', c1, .95, doku='Fabric048', karo=.25); donel([(0, 1.60), (.045, 1.60), (.052, 1.57), (.056, 1.47)], ten, x, y, z)   # başsız vitrin mankeni
    donel([(.06, 1.50), (.10, 1.485), (.16, 1.45), (.195, 1.40), (.19, 1.30), (.17, 1.18), (.148, 1.06), (.168, .92), (.182, .84)], k, x, y, z, 1, .6, 28)
    for s in (-1, 1):   # omuzdan inen, dirsekte hafif kırık kol
        V, F = [], []
        for i, (dx, h, r) in enumerate(((.13, 1.45, .045), (.185, 1.42, .058), (.215, 1.34, .056), (.235, 1.18, .048), (.235, 1.02, .042), (.215, .88, .036))):
            V += [(x + s * dx + r * math.cos(a * math.pi / 6), y - (.05 * max(0, i - 3)) + r * math.sin(a * math.pi / 6), z + h) for a in range(12)]
        ag('kol', V, [(i * 12 + a, i * 12 + (a + 1) % 12, (i + 1) * 12 + (a + 1) % 12, (i + 1) * 12 + a) for i in range(5) for a in range(12)], k, True); donel([(.026, 0), (.03, -.07), (.018, -.15), (0, -.16)], ten, x + s * .215, y - .10, z + .89, 1, .6)
    if etek: donel([(.17, .98), (.24, .75), (.29, .5), (.28, .5)], mal('a', c2, .95, doku='Fabric030', karo=.3), x, y, z, 1, .75, 28)
    else: [donel([(.10, .92), (.088, .5), (.07, .10), (0, .10)], mal('a', c2, .95, doku='Fabric030', karo=.3), x + s * .09, y, z) for s in (-1, 1)]
def tablo(x, y, z, w, h, c, m='2a211a'):   # duvar resmi: çerçeve ve renk lekeleri
    kutu(x - w / 2, y - .025, z - h / 2, x + w / 2, y, z + h / 2, mal('ce', m, .5)); kutu(x - w / 2 + .03, y - .03, z - h / 2 + .03, x + w / 2 - .03, y - .02, z + h / 2 - .03, mal('pp', 'ece6d8', .8))
    for i in range(5): a, b = R.uniform(-.38, .1) * w, R.uniform(-.38, .1) * h; kutu(x + a, y - .032 - i * .0005, z + b, x + a + w * R.uniform(.12, .28), y - .02, z + b + h * R.uniform(.12, .3), mal('pr', R.choice(c), .8))
def lambalar(L, z, guc, ad='hanging_industrial_lamp', s=.8, H=3.1, r='ffd9a8'):
    for x, y in L: koy(ad, x, y, 0, s, H, True); isik(x, y, z, guc, .25, r); donel([(0, 0), (.055 * s / .8, .03), (.06 * s / .8, .08), (0, .11)], mal('amp', 'ffe6c0', isik=9), x, y, z + .03)
def spot(L, H, guc, r='fff0dc'):
    for x, y in L: donel([(.075, 0), (.075, -.02), (.055, -.02), (.05, -.005), (0, -.005)], mal('hl', 'f4f4f0', .4), x, y, H); donel([(0, -.008), (.05, -.008)], mal('sp', 'fff2dd', isik=14), x, y, H); isik(x, y, H - .03, guc, .16, r)
def panel(x, y, H, w, d, guc): kutu(x - w / 2, y - d / 2, H - .03, x + w / 2, y + d / 2, H - .01, mal('pn', 'f4f8ff', isik=5)); isik(x, y, H - .05, guc, w, 'f0f5ff', d)
def bitki(x, y, s=1, z=0):   # iri yapraklı salon bitkisi
    donel([(0, 0), (.13 * s, 0), (.17 * s, .3 * s), (.15 * s, .3 * s), (0, .27 * s)], mal('sk', R.choice(['d8d4cc', '7a4a34', '3a3c40']), .6), x, y, z); m = mal('yp', R.choice(['2f5a2a', '3a6a34', '27502c']), .45)
    for i in range(26):
        a = R.uniform(0, 6.28); e = R.uniform(.25, 1.25); L = s * R.uniform(.45, .85); w = L * .13; V, F = [], []
        for j in range(8): t = j / 7; r = L * t * math.cos(e * (1 - t * .55)); h = L * 1.25 * t * math.sin(e) - .35 * L * t * t * t; b = w * math.sin(math.pi * min(1, t * .92 + .06)); V += [(x + r * math.cos(a) - b * math.sin(a), y + r * math.sin(a) + b * math.cos(a), z + .28 * s + h), (x + r * math.cos(a) + b * math.sin(a), y + r * math.sin(a) - b * math.cos(a), z + .28 * s + h)]
        ag('yp', V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(7)], m, True)
def hali(x, y, w, d, c): kutu(x - w / 2, y - d / 2, 0, x + w / 2, y + d / 2, .012, mal('hl', c, .98, doku='Carpet013', karo=.6)); kutu(x - w / 2 + .1, y - d / 2 + .1, 0, x + w / 2 - .1, y + d / 2 - .1, .0135, mal('hl', 'e2d8c4', .98, doku='Carpet013', karo=.6)); kutu(x - w / 2 + .16, y - d / 2 + .16, 0, x + w / 2 - .16, y + d / 2 - .16, .015, mal('hl', c, .98, doku='Carpet013', karo=.6))
def tezgah(x0, x1, y, d=.6, h=1.05, on='6a4630', ust='e8e4dc'): kutu(x0, y, 0, x1, y + d, h - .04, mal('tz', on, .5, doku='Wood049', karo=1.1)); kutu(x0 - .03, y - .04, h - .04, x1 + .03, y + d + .02, h, mal('tu', ust, .25), .008)
def tabak(x, y, z, ad=None, n=1): donel([(0, 0), (.07, 0), (.12, .018), (.115, .02), (0, .008)], mal('tb', 'f4f2ec', .2), x, y, z); [koy(ad, x + R.uniform(-.03, .03), y + R.uniform(-.03, .03), R.uniform(0, 360), 1, z + .012 + i * .03) for i in range(n) if ad]
def ekranli(x, y, z, w, h, c): kutu(x - w / 2, y, z, x + w / 2, y + .03, z + h, mal('ek', '101114', .3)); kutu(x - w / 2 + .012, y - .002, z + .012, x + w / 2 - .012, y + .01, z + h - .012, mal('ekr', c, .3, isik=1.6)); kutu(x - w * .3, y - .004, z + h * .3, x + w * .05, y + .01, z + h * .7, mal('ekr', R.choice(['f0f4ff', 'ffd080', '80d0ff']), .3, isik=1.8))
def kapi(x, y, c='e4e0d6'): kutu(x - .47, y - .05, 0, x + .47, y, 2.12, mal('kp', 'f0ece2', .5)); kutu(x - .40, y - .06, 0, x + .40, y - .02, 2.05, mal('kp', c, .45)); [kutu(x - .28, y - .066, a, x + .28, y - .02, b, mal('kp', c, .6)) for a, b in ((.2, .9), (1.05, 1.88))]; donel([(0, 0), (.025, 0), (.025, .05), (0, .05)], mal('mt', 'b8b0a0', .3, 1), x + .33, y - .09, .98)

def giyim(q):
    kabuk(q, 'e8e2d8', ('WoodFloor051', 1.8), arka='3a4a4c'); W = q['W']; kutu(-1.9, .12, 0, 1.9, .95, .16, mal('pl', 'e8e4da', .5)); manken(-1.35, .5, '963d4e', '27303a', True, .16); manken(-.45, .55, 'd8cdb8', '2d4f6e', False, .16); manken(1.25, .5, '2d4f6e', 'd8cdb8', False, .16); koy('Ottoman_01', .45, .5, 0, .7, .16)
    aski(-1.95, -.6, 2.2, 1.45); aski(.55, 1.95, 2.0, 1.45); aski(-1.9, -.3, 4.55, 1.9, 1.0); raf(.5, 2.05, 4.6, 2.2, 5, 'kumas'); yan_raf(True, 2.7, 4.2, 2.1, 5, 'kumas', None, W); koy('ornate_mirror_01', .1, 4.96, 0, 1.9, .55); tezgah(-.2, .9, 3.4, .5); koy('CashRegister_01', .2, 3.65, 180, .7, 1.05); hali(0, 1.6, 1.0, 1.1, '963d4e'); spot([(x, y) for x in (-1.4, 0, 1.4) for y in (.7, 2.2, 3.8)], q['H'], 34)
def kafe(q):
    kabuk(q, 'b8a68c', ('WoodFloor043', 1.6), arka='2f4a44', tavan='4a4440'); [(koy('round_wooden_table_01', x, y, 0, .62), [koy('bar_chair_round_01', x + .5 * math.cos(a), y + .5 * math.sin(a), 0, .85) for a in (.4, 2.7)], tabak(x, y, .625, 'croissant', 1)) for x, y in ((-1.35, .85), (1.2, .8), (-1.4, 2.1))]
    tezgah(-.9, 2.1, 3.0, .65, 1.08, '7a5238'); koy('CashRegister_01', 1.6, 3.3, 180, .7, 1.08); [tabak(-.6 + i * .34, 3.2, 1.08, a, k) for i, (a, k) in enumerate((('croissant', 3), ('carrot_cake', 1), ('croissant', 2), ('carrot_cake', 1)))]; kutu(.75, 3.15, 1.08, 1.3, 3.55, 1.5, mal('es', 'b0b4b8', .25, 1), .02); kutu(.8, 3.13, 1.2, 1.25, 3.16, 1.32, mal('es', '202224', .3))
    kutu(-.7, 4.94, 1.75, 1.0, 4.98, 2.75, mal('kr', '1c2422', .9)); [kutu(-.6 + (i % 2) * .8, 4.93, 2.6 - (i // 2) * .13, -.6 + (i % 2) * .8 + R.uniform(.3, .6), 4.945, 2.63 - (i // 2) * .13, mal('tbs', 'e8e4d8', .9)) for i in range(12)]; raf(1.2, 2.05, 4.65, 2.5, 5, ['sise', 'konserve']); [kutu(-2.1, 4.7, h, 1.1, 4.98, h + .03, mal('raf', 'ffffff', .5, doku='Wood049', karo=1.2)) for h in (1.35,)]; mallar(-1.9, 1.0, 4.75, 1.38, .3, 'sise'); koy('CoffeeCart_01', -1.3, 4.2, 0, .55); bitki(1.8, .35, .9); tablo(-1.5, 4.98, 2.25, .55, .7, RK); koy('potted_plant_04', -1.95, .3, 0, 1.3); lambalar([(-1.35, .85), (1.2, .8), (0, 3.1), (1.4, 3.1)], 1.95, 46); spot([(-1, 4.3), (1, 4.3), (0, 2)], q['H'], 22)
def kitapci(q):
    kabuk(q, 'd6cbb4', ('WoodFloor051', 1.6), arka='5a4636'); W = q['W']; raf(-2.0, 0, 4.6, 2.75, 7, 'kitap'); raf(.06, 2.05, 4.6, 2.75, 7, 'kitap'); yan_raf(True, .9, 4.5, 2.6, 7, 'kitap', None, W); yan_raf(False, 1.2, 4.5, 2.6, 7, 'kitap', None, W); m = mal('raf', 'ffffff', .5, doku='Wood049', karo=1.2)
    for x, y in ((-.55, 2.5), (.75, 3.2)):
        kutu(x - .55, y - .35, .72, x + .55, y + .35, .76, m); [kutu(x + a - .02, y + b - .02, 0, x + a + .02, y + b + .02, .72, m) for a in (-.5, .5) for b in (-.3, .3)]; [[kutu(x + a, y + b, .76 + j * .03, x + a + .15, y + b + .21, .785 + j * .03, mal('kt', R.choice(RK), .5)) for j in range(R.randint(1, 6))] for a in (-.5, -.3, -.1, .1, .3) for b in (-.32, .06)]
    kutu(-1.6, .2, .0, 1.6, .75, .55, mal('pl', '7a5a40', .5, doku='Wood049', karo=1.)); 
    for i in range(12): x = -1.5 + i * .265; c = R.choice(CANLI + RK); o = kutu(-.085, 0, 0, .085, .03, .25, mal('kt', c, .45)); e = kutu(-.06, -.002, .13, .06, .01, .19, mal('kt', 'f0e8d0', .5)); [setattr(w, 'matrix_world', Matrix.Translation((x, .3 + (i % 2) * .22, .55)) @ Matrix.Rotation(-.28, 4, 'X')) for w in (o, e)]
    koy('ArmChair_01', 1.35, 1.25, -35); koy('wall_clock', 0, 4.58, 0, 1.4, 2.62); lambalar([(-.55, 2.4), (.8, 3.1), (0, 1.0)], 2.2, 60); spot([(-1.2, 3.8), (1.2, 3.8)], q['H'], 34)
def market(q):
    kabuk(q, 'e6e6e0', ('Tiles074', 1.2), arka='3c7a4c'); W = q['W']; g = mal('rg', 'd8dadc', .4); raf(-2.05, 2.05, 4.6, 2.3, 6, ['kutu', 'sise', 'konserve', 'kutu'], g); yan_raf(True, .4, 4.4, 2.1, 6, ['konserve', 'kutu', 'sise'], g, W); 
    for x in (.35,): raf(x - .75, x + .75, 2.4, 1.6, 5, ['kutu', 'konserve', 'sise'], g, .4)
    for i in range(3):
        x = -1.15 + i * .62; kutu(x - .28, .25, 0, x + .28, .85, .45, mal('ks', '9a7a50', .7, doku='Wood049', karo=.8)); [koy(('food_apple_01', 'lemon', 'food_pomegranate_01')[i], x + (a % 5 - 2) * .10, .32 + (a // 5) * .105, R.uniform(0, 360), 1.15, .45 + .012 * (a // 5) + (.07 if a > 24 else 0)) for a in range(25)]; kutu(x - .1, .22, .5, x + .1, .23, .62, mal('fy', 'f4f0d8', .6))
    tezgah(1.0, 2.05, 1.1, .55, .95, '3c7a4c', 'd0d4d6'); koy('CashRegister_01', 1.5, 1.4, 180, .75, .95); [kutu(-.9 + i * .35, 4.55, 2.45, -.62 + i * .35, 4.57, 2.75, mal('af', c, .6)) for i, c in enumerate(CANLI[:6])]; [panel(x, y, q['H'], .3, 1.4, 70) for x in (-1.1, 1.1) for y in (1.2, 3.4)]
def eczane(q):
    kabuk(q, 'f2f4f2', ('Tiles074', 1.0), arka='dcebe4'); W = q['W']; b = mal('ra', 'f6f8f8', .35); raf(-2.05, -.62, 4.6, 2.5, 7, 'ilac', b); raf(.62, 2.05, 4.6, 2.5, 7, 'ilac', b); yan_raf(True, 1.0, 4.3, 2.3, 7, 'ilac', b, W); yan_raf(False, 1.0, 4.3, 2.3, 7, ['ilac', 'sise'], b, W); g = mal('ys', '1c9a5a', isik=3); kutu(-.08, 4.93, 1.9, .08, 4.98, 2.5, g); kutu(-.3, 4.93, 2.12, .3, 4.98, 2.28, g); 
    kutu(-1.3, 3.0, 0, 1.3, 3.55, 1.0, mal('tz', 'f4f6f6', .3)); kutu(-1.35, 2.96, 1.0, 1.35, 3.6, 1.04, mal('tu', '88c4a4', .2)); ekranli(-.6, 3.2, 1.04, .42, .3, '3070a0'); koy('CashRegister_01', .7, 3.3, 180, .6, 1.04); raf(-1.75, -.55, .35, .95, 3, 'ilac', b, .35); raf(.55, 1.75, .35, .95, 3, ['ilac', 'sise'], b, .35); mallar(-1.7, -.6, .4, .96, .28, 'sise'); koy('potted_plant_04', 1.1, .5, 0, 1.4, .96); [panel(x, y, q['H'], .6, .6, 62) for x in (-1.1, 1.1) for y in (1.0, 2.6, 4.1)]
def lokanta(q):
    kabuk(q, 'c8a888', ('Tiles093', 1.4), arka='7a3428'); W = q['W']
    for x, y, r in ((-1.05, 1.0, 0), (1.15, 1.1, 0), (-1.05, 2.9, 0), (1.15, 3.0, 0)):
        koy('dining_table', x, y, 90, .5, 0); z = .435 * 1.0; m = mal('or', 'f0ebe0', .9, doku='Fabric030', karo=.4); kutu(x - .42, y - .55, .70, x + .42, y + .55, .73, m, .01); kutu(x - .44, y - .57, .50, x + .44, y + .57, .705, m); [kutu(x + a, y + b, 0, x + a + .05, y + b + .05, .7, mal('ay', '4a3020', .5)) for a in (-.4, .35) for b in (-.52, .47)]
        koy('dining_chair_02', x, y - .82, 180, .95); koy('dining_chair_02', x, y + .82, 0, .95); [tabak(x + a, y + b, .73, 'carrot_cake' if R.random() < .3 else None) for a, b in ((0, -.3), (0, .3))]; donel([(0, 0), (.035, 0), (.03, .1), (.036, .13)], mal('br', 'e8f0f0', .1), x + .22, y, .73); koy('ceramic_vase_03', x - .2, y, 0, .45, .73)
    tezgah(-1.3, 1.3, 4.3, .5, 1.1, '5a3424'); raf(-1.0, 1.0, 4.75, 2.4, 4, ['sise'], None, .22, z0=1.3); [tablo(s * 1.65, 4.98, 1.75, .5, .65, RK) for s in (-1, 1)]; lambalar([(-1.05, 1.0), (1.15, 1.1), (-1.05, 2.9), (1.15, 3.0)], 1.9, 46, s=.7); spot([(0, 4.2), (0, 2)], q['H'], 26); bitki(-1.85, .3, .9)
def elektronik(q):
    kabuk(q, 'dfe3e6', ('Tiles074', 1.3), arka='28384a'); W = q['W']; b = mal('rb', 'f0f2f4', .35)
    for x in (-1.35, 0, 1.35): ekranli(x, 4.93, 1.55, 1.15, .66, R.choice(['2050a0', 'a04020', '208070', '6030a0']))
    raf(-2.0, 2.0, 4.55, 1.2, 3, 'kutu', b, .4); yan_raf(True, 1.2, 4.3, 2.2, 5, 'kutu', b, W); yan_raf(False, 1.2, 4.3, 2.2, 5, 'kutu', b, W)
    for x, y in ((-.75, 2.4), (.75, 2.4), (0, 3.5)): kutu(x - .6, y - .3, 0, x + .6, y + .3, .88, b, .01); koy('classic_laptop', x - .28, y, 0, .62, .88); ekranli(x + .28, y, .9, .4, .27, '3878c0')
    kutu(-1.9, .2, 0, 1.9, .75, .5, b, .01); koy('boombox', -1.4, .48, 0, 1, .5); koy('Television_01', -.55, .48, 0, 1, .5); koy('television_02', .3, .48, 0, 1, .5); ekranli(1.25, .5, .55, .9, .55, '3060b0'); [panel(x, y, q['H'], .25, 1.3, 58) for x in (-1.2, 0, 1.2) for y in (1.2, 3.4)]
def antika(q):
    kabuk(q, 'b8a890', ('WoodFloor043', 1.7), arka='3f4c3c'); koy('sofa_03', -.75, 3.6, 0, .85); koy('mid_century_lounge_chair', 1.35, 1.2, -25, .9); koy('ArmChair_01', -1.4, 1.1, 25); koy('CoffeeTable_01', -.1, 1.55, 0, .8); koy('ceramic_vase_01', -.25, 1.55, 0, 1, .425); koy('marble_bust_01', .2, 1.5, 0, .8, .425); koy('vintage_grandfather_clock_01', 1.75, 4.6); koy('drawer_cabinet', .85, 4.65); koy('Chandelier_02', -.2, 2.2, 0, 1, 3.1, True); isik(-.2, 2.2, 2.1, 60, .4); koy('painted_wooden_cabinet', 1.6, 3.2, -70); koy('marble_bust_01', 1.6, 3.2, 0, 1, 1.18); koy('ornate_mirror_01', -.6, 4.97, 0, 1.7, 1.55); koy('hanging_picture_frame_01', -1.6, 4.98, 0, .9, 1.6); koy('fancy_picture_frame_01', .15, 4.98, 0, 1.0, 1.9); hali(-.1, 1.6, 2.6, 1.9, '7a2f2a'); koy('wooden_display_shelves_01', -1.85, 2.7, 0, 1); koy('ceramic_vase_03', -1.85, 2.5, 0, 1, 1.56); koy('Ottoman_01', .5, .7, 10, .8); spot([(x, y) for x in (-1.4, 1.4) for y in (.7, 2.4, 4.0)], q['H'], 30)
def _ev(q, duvar, arka, zemin='WoodFloor051', guc=55): kabuk(q, duvar, (zemin, 1.6), arka=arka); koy('modern_ceiling_lamp_01', 0, 1.9, 0, .7, q['H'], True); isik(0, 1.9, q['H'] - .75, guc, .4)
def salon1(q): _ev(q, 'd8d0c0', 'c4b8a4'); hali(0, 2.0, 2.2, 1.6, '6a7a80'); koy('sofa_02', -.2, 3.2); koy('throw_pillows_01', -.6, 3.15, 0, .7, .42); koy('CoffeeTable_01', -.1, 2.0, 0, .7); koy('ceramic_vase_01', 0, 2.0, 0, .7, .37); bitki(1.4, 3.3, 1.2); tablo(-.5, 3.79, 1.75, .8, .55, RK); tablo(.35, 3.79, 1.75, .5, .55, RK); koy('modern_arm_chair_01', -1.3, 1.5, 60, .9)
def salon2(q): _ev(q, 'b9c0ba', '5d6f6a', 'WoodFloor043'); koy('sofa_03', -.2, 3.2, 0, .85); hali(0, 2.0, 2.4, 1.5, '8a4a34'); koy('Ottoman_01', .1, 1.9); koy('vintage_grandfather_clock_01', 1.5, 3.5, 0, .9); koy('hanging_picture_frame_02', -.4, 3.79, 0, 1.3, 1.5); koy('mid_century_lounge_chair', -1.25, 1.4, 50, .8); koy('potted_plant_04', 1.4, 1.2, 0, 1.6)
def salon3(q): _ev(q, 'e4dccc', 'd4b89c'); raf(-1.75, -.1, 3.5, 2.3, 6, 'kitap', None, .28); koy('modern_wooden_cabinet', .85, 3.5, 0, .72); ekranli(.85, 3.6, .75, 1.15, .66, '28508a'); koy('ArmChair_01', -.8, 2.0, 160); koy('Sofa_01', .7, 1.6, 180); bitki(1.5, 2.6, 1.0); hali(.1, 2.2, 2.2, 1.6, '4a5a6a')
def yatak(q):
    _ev(q, 'd4ccd0', '8a94a0'); m = mal('yt', 'f0ece6', .95, doku='Fabric030', karo=.5); kutu(-.95, 1.65, 0, .85, 3.7, .32, mal('ky', '6a4a34', .5, doku='Wood049', karo=1)); kutu(-.92, 1.62, .3, .82, 3.68, .56, m, .06); kutu(-.96, 1.58, .34, .86, 3.0, .60, mal('yo', '5a6e84', .95, doku='Fabric048', karo=.5), .05); [kutu(x - .33, 3.1, .56, x + .33, 3.5, .72, m, .07) for x in (-.5, .4)]; kutu(-1.0, 3.7, 0, .9, 3.78, 1.15, mal('bs', '4a4e58', .9, doku='Fabric048', karo=.4), .03)
    koy('painted_wooden_nightstand', 1.2, 3.5); donel([(.02, 0), (.02, .2), (.11, .2), (.08, .38)], mal('ab', 'ffe2b8', isik=2.2), 1.2, 3.5, .62); koy('hanging_picture_frame_01', 0, 3.79, 0, .8, 1.55); koy('drawer_cabinet', -1.5, 2.2, 90, .8)
def mutfak(q):
    _ev(q, 'e6e0d0', 'cfd8d2', 'Tiles074', 60); k = mal('dl', '5f7a74', .4); u = mal('tu', 'e8e2d6', .25); x = -1.75
    for i in range(6): w = .5; kutu(x + .01, 3.2, .1, x + w - .01, 3.8, .86, k, .004) if i != 3 else koy('electric_stove', x + .25, 3.5, 0, 1); kutu(x + .15, 3.18, .72, x + w - .15, 3.2, .735, mal('mt', 'c8b890', .3, 1)) if i != 3 else None; (kutu(x + .01, 3.45, 1.5, x + w - .01, 3.8, 2.2, k, .004) if i != 3 else kutu(x + .02, 3.4, 1.65, x + w - .02, 3.8, 1.8, mal('dv', 'b0b4b8', .3, 1))); x += w
    kutu(-1.75, 3.16, .86, -.25, 3.8, .9, u); kutu(.25, 3.16, .86, 1.25, 3.8, .9, u); [koy(a, b, 3.5, 0, 1.2, .9) for a, b in (('wicker_basket_01', -1.3), ('ceramic_vase_03', .5), ('potted_plant_04', 1.05))]; [koy('food_apple_01', -1.36 + i * .07, 3.48, 0, 1.2, .95) for i in range(3)]; kutu(1.27, 3.05, 0, 1.78, 3.8, 1.9, mal('bz', 'dfe2e4', .3), .02); koy('dining_table', -.2, 1.7, 0, .62); [koy('dining_chair_02', x, y, r, .95) for x, y, r in ((-.55, 1.15, 180), (.2, 1.15, 180), (-.55, 2.3, 0), (.2, 2.3, 0))]; koy('ceramic_vase_01', -.2, 1.7, 0, .8, .54)
def ofis1(q):
    kabuk(q, 'e0e2e2', ('Carpet008', 1.0), arka='b8c4cc'); [(kutu(x - .7, y - .35, .70, x + .7, y + .35, .74, mal('ms', 'e8e2d6', .4)), [kutu(x + a - .02, y - .3, 0, x + a + .02, y + .3, .7, mal('mt', '3a3c40', .4, 1)) for a in (-.65, .65)], ekranli(x - .2, y + .1, .82, .5, .32, R.choice(['3060a0', '406080', '205050'])), kutu(x - .23, y + .1, .74, x - .17, y + .14, .84, mal('mt', '3a3c40', .4, 1)), kutu(x - .4, y - .2, .74, x, y - .06, .76, mal('kl', '2a2c30', .5)), koy('modern_arm_chair_01', x, y + .8, 0, .85)) for x, y in ((-.9, 1.0), (.95, 1.0), (-.9, 2.6))]
    raf(.35, 1.7, 3.45, 2.1, 5, 'kitap', mal('ra', 'e8eaea', .4), .3); bitki(1.45, 2.3, 1.0); tablo(-.8, 3.79, 1.7, 1.1, .7, SOLUK + RK[:3]); [panel(x, y, q['H'], .55, .55, 30) for x in (-.9, .9) for y in (1.0, 2.8)]
def ofis2(q): kabuk(q, 'd4d4ce', ('Carpet013', 1.0), arka='4a5660'); koy('metal_office_desk', -.3, 2.0, 180); koy('classic_laptop', -.4, 2.0, 180, .7, .79); koy('desk_lamp_arm_01', .4, 2.1, 0, .7, .79); koy('mid_century_lounge_chair', -.3, 2.9, 0, .8); raf(-1.75, -.7, 3.48, 2.2, 6, 'kitap', None, .28); tablo(.3, 3.79, 1.65, .9, .65, RK); koy('drawer_cabinet', 1.3, 3.5, 0, .75); bitki(1.4, .8, 1.0); [panel(x, y, q['H'], .55, .55, 32) for x in (-.8, .8) for y in (1.2, 2.8)]
def yemek(q): _ev(q, 'dccfb8', 'a8553c', 'WoodFloor043'); koy('dining_table', 0, 2.0, 0, .85); [koy('dining_chair_02', x, y, r) for x, y, r in ((-.5, 1.2, 180), (.5, 1.2, 180), (-.5, 2.8, 0), (.5, 2.8, 0))]; koy('ceramic_vase_01', 0, 2.0, 0, 1, .74); [tabak(x, y, .74) for x in (-.5, .5) for y in (1.7, 2.3)]; koy('painted_wooden_cabinet', -1.1, 3.5); koy('marble_bust_01', -1.1, 3.5, 0, .7, 1.18); koy('ornate_mirror_01', .5, 3.79, 0, 1.3, 1.2); bitki(1.45, 3.3, 1.1)

LISTE = [(f, DUKKAN) for f in (giyim, kafe, kitapci, market, eczane, lokanta, elektronik, antika)] + [(f, EV) for f in (salon1, salon2, salon3, yatak, mutfak, ofis1, ofis2, yemek)]
def pisir(i, f, q):
    global R; temiz(); R = random.Random(i * 7 + 3); f(q); W, H = q['W'], q['H']; S.render.engine = 'CYCLES'; S.cycles.samples = ORN; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.sample_clamp_indirect = 4; S.render.threads_mode = 'FIXED'; S.render.threads = max(2, (os.cpu_count() or 8) // ISN - 1)
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35   # camdan giren gün ışığı
    k = bpy.data.cameras.new('k'); k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 36; k.lens = 36 * q['K'] / W; k.clip_start = q['K'] - .02; o = bpy.data.objects.new('k', k); o.location = (0, -q['K'], H / 2); o.rotation_euler = (math.pi / 2, 0, 0); C.objects.link(o); S.camera = o
    S.render.resolution_x, S.render.resolution_y = q['px']; S.render.resolution_percentage = 100; or_ = (W / H) / (q['px'][0] / q['px'][1]); S.render.pixel_aspect_x, S.render.pixel_aspect_y = (or_, 1) if or_ >= 1 else (1, 1 / or_)
    S.view_settings.view_transform = 'Standard'; S.view_layers[0].use_pass_z = True; S.use_nodes = True; n = S.node_tree.nodes; n.clear(); rl = n.new('CompositorNodeRLayers'); fo = n.new('CompositorNodeOutputFile'); fo.base_path = O + '/ic'; fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '32'; fo.file_slots.clear()
    for a, s in (('r', 'Image'), ('z', 'Depth')): fo.file_slots.new(f'{f.__name__}_{a}_'); S.node_tree.links.new(rl.outputs[s], fo.inputs[-1])
    S.render.filepath = O + '/ic/_bos'; bpy.ops.render.render(); L = {}
    for a in 'rz':
        p = f'{O}/ic/{f.__name__}_{a}_0001.exr'; im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; L[a] = np.array(im.pixels[:], np.float32).reshape(q['px'][1], q['px'][0], 4)[::-1]
    c = np.maximum(L['r'][..., :3], 0); y = c @ np.array([.2126, .7152, .0722], np.float32); c *= .30 / max(np.exp(np.log(y + 1e-3).mean()), 1e-3) * .62; c = c / (1 + np.maximum(c.max(-1, keepdims=True) - .6, 0) * .9); c = np.clip(c, 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    z = np.clip((L['z'][..., 0] - q['K']) / q['D'], 0, 1); np.save(f'{O}/ic/{f.__name__}.npy', (np.dstack([c, z]) * 255 + .5).astype(np.uint8)); print('ODA', f.__name__, 'ortalama', round(float(c.mean()), 3), 'uzaklık', round(float(z.min()), 2), round(float(z.max()), 2), flush=True)
for i, (f, q) in enumerate(LISTE):
    if i % ISN == IS and (not SEC or f.__name__ in SEC[0].split(',')): pisir(i, f, q)
