"""Karakol: 4 m'lik bina parçaları (içine girilir), siperler ve silahlar. Ölçüler metre."""
from lib import *
from malzeme import *
from doga import *
from hazir_silah import SILAHLAR
SIVA = lambda: foto('painted_plaster_wall', 2.6); BETON = lambda r=None: foto('concrete_layers_02', 2.4, r); SAC = lambda r=None: foto('corrugated_iron_03', 2., r)
KA, YU = .12, 3.   # duvar yarı kalınlığı, kat yüksekliği
def _par(k, x0, x1, z0, z1, m=None): k.box((x1 - x0, KA * 2, z1 - z0), ((x0 + x1) / 2, 0, (z0 + z1) / 2), mat=m or SIVA(), bevel=.004); return ((x0 + x1) / 2, 0, (x1 - x0) / 2, KA, z0, z1)
def _supurge(k, x0, x1):
    for s in (-1, 1): k.box((x1 - x0, .02, .14), ((x0 + x1) / 2, s * (KA + .008), .07), mat=BETON('#8a8a86'), bevel=.004)
def duvar(k): _supurge(k, -2, 2); return dict(boxes=[_par(k, -2, 2, 0, YU)])
def kapi(k):
    B = [_par(k, -2, -.65, 0, YU), _par(k, .65, 2, 0, YU), _par(k, -.65, .65, 2.25, YU)]; M_ = paint('#4d5a4a', .5, wear=.6)
    for s in (-1, 1): k.box((.08, KA * 2 + .06, 2.29), (s * .67, 0, 1.145), mat=M_, bevel=.008); _supurge(k, *((-2, -.71) if s < 0 else (.71, 2)))
    k.box((1.42, KA * 2 + .06, .08), (0, 0, 2.29), mat=M_, bevel=.008); return dict(boxes=B)
def pencere(k):
    B = [_par(k, -2, -.8, 0, YU), _par(k, .8, 2, 0, YU), _par(k, -.8, .8, 0, .95), _par(k, -.8, .8, 2.1, YU)]; M_ = paint('#4d5a4a', .5, wear=.6); _supurge(k, -2, 2); k.box((1.72, KA * 2 + .14, .06), (0, 0, .97), mat=BETON(), bevel=.01)
    for s in (-1, 1): k.box((.06, .1, 1.15), (s * .79, 0, 1.52), mat=M_, bevel=.006)
    k.box((1.6, .1, .06), (0, 0, 2.08), mat=M_, bevel=.006); return dict(boxes=B)
def cati(k): k.box((4.02, 4.02, .22), (0, 0, .11), mat=BETON(), bevel=.008); return dict(boxes=[(0, 0, 2.01, 2.01, 0, .22)])
def doseme(k):
    k.box((4.0, 4.0, .2), (0, 0, -.05), mat=BETON('#cfc8bb'), bevel=.01); return dict(boxes=[(0, 0, 2., 2., -.15, .05)])   # oda zemini, üstü +5 cm
def lamba(k):   # tavan armatürü; asıldığı yer z=0
    k.box((.16, 1.1, .05), (0, 0, -.025), mat=paint('#d8d8d2', .4, wear=.2), bevel=.006); k.box((.11, 1.02, .03), (0, 0, -.06), mat=glow('#ffe2b0', 3.), bevel=.01)
def korkuluk(k): k.box((4.02, .2, .75), (0, 0, .375), mat=SIVA(), bevel=.01); k.box((4.04, .28, .07), (0, 0, .78), mat=BETON(), bevel=.01); return dict(boxes=[(0, 0, 2.01, .1, 0, .8)])
def merdiven(k):   # 3,22 m'ye çıkan dış merdiven; +Y yönünde yükselir, son basamak y=2.4
    n = 16; h = 3.22 / n; B = []
    for i in range(n): y = -2.4 + .3 * i; k.box((1.3, .32, h * (i + 1) if i < 3 else .55), (0, y + .15, h * (i + 1) - (h * (i + 1) if i < 3 else .55) / 2), mat=BETON(), bevel=.01, seed=i); B.append((0, y + .15, .65, .15, max(0, h * (i + 1) - .8), h * (i + 1)))
    for s in (-1, 1): k.tube([(s * .62, -2.3, .95), (s * .62, 2.3, 4.1)], .025, metal('#4a4d4a', .5), 6, 1); [k.cyl(.018, .95, (s * .62, -2.2 + 1.1 * j, .2 + .75 * j + .45), mat=metal('#4a4d4a', .5), seg=6) for j in range(5)]
    return dict(boxes=B)
def cevre(k):   # çevre duvarı 8 m
    k.box((8, .26, 2.6), (0, 0, 1.3), mat=BETON(), bevel=.02); k.box((8.02, .36, .12), (0, 0, 2.66), mat=BETON('#b5b2aa'), bevel=.02)
    for x in (-3.9, 0, 3.9): k.box((.36, .42, 2.62), (x, 0, 1.31), mat=BETON('#a9a69e'), bevel=.02)
    return dict(boxes=[(0, 0, 4, .16, 0, 2.7)])
def konteyner(k, renk=None):   # 6.1 x 2.44 x 2.6
    F = foto('container_side', 2.6, renk) if renk else foto('container_side', 2.6); C = paint('#5d6b58', .45, wear=.6) if renk is None else paint(renk, .5, wear=.6); W, D, H = 6.1, 2.44, 2.6
    def dalga(w, h, n): return lambda u, v: ((u - .5) * w, .018 * max(-1, min(1, 2.2 * math.sin(u * n * 6.283))), v * h)
    for s in (-1, 1): k.grid(dalga(W - .2, H - .3, 22), 88, 1, F, (0, s * (D / 2 - .05), .16), (0, 0, 0 if s > 0 else math.pi)); k.grid(dalga(D - .2, H - .3, 9), 36, 1, F, (s * (W / 2 - .05), 0, .16), (0, 0, -s * math.pi / 2))
    k.box((W - .1, D - .1, .05), (0, 0, H - .06), mat=F, bevel=.004); k.box((W - .05, D - .05, .14), (0, 0, .09), mat=C, bevel=.01)
    for x in (-1, 1):
        for y in (-1, 1): k.box((.14, .14, H), (x * (W / 2 - .07), y * (D / 2 - .07), H / 2), mat=C, bevel=.012)
        for z in (.09, H - .07): k.box((.14, D, .16), (x * (W / 2 - .07), 0, z), mat=C, bevel=.012)
        k.cyl(.02, H - .3, (W / 2 + .0, x * .35, H / 2), mat=metal(), seg=8); k.cyl(.02, H - .3, (W / 2 + .0, x * .85, H / 2), mat=metal(), seg=8)
    for y in (-1, 1):
        for z in (.09, H - .07): k.box((W, .14, .16), (0, y * (D / 2 - .07), z), mat=C, bevel=.012)
    return dict(boxes=[(0, 0, W / 2, D / 2, 0, H)])
def konteynerB(k): return konteyner(k, '#b5654a')
def kumtorba(k):   # 2.6 m'lik torba siper, boy 1.05
    r = random.Random(4); T = [fabric('#8d7a55', '#8d7a55'), fabric('#9a8660', '#9a8660')]; T = [kordura('#9a855c'), kordura('#8a7750')]
    for z in range(5):
        for i in range(5 - z % 2):
            for d in ((-.17, .17) if z < 4 else (0,)): k.ball(.5, ((i - 2 + .5 * (z % 2)) * .53 + r.uniform(-.02, .02), d, .11 + z * .205), T[r.random() > .5], (.62 + r.uniform(-.02, .03), .37, .25), 3)
    return dict(boxes=[(0, 0, 1.32, .34, 0, 1.03)])
def bariyer(k):   # beton yol bariyeri 2 m
    p = [(-.3, 0), (-.3, .1), (-.13, .34), (-.09, .85), (.09, .85), (.13, .34), (.3, .1), (.3, 0)]; n = len(p); V = [(x, y, z) for x in (-1, 1) for y, z in p]; F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]; k.add(V, F, BETON()); return dict(boxes=[(0, 0, 1, .26, 0, .85)])
def masa(k):
    W = wood('#a77c4c', '#6d4a28', 'X', 1.); [k.box((1.8, .24, .045), (0, -.36 + .24 * i, .76), mat=W, bevel=.006, seed=i) for i in range(4)]
    for x in (-.8, .8): k.box((.06, .84, .06), (x, 0, .7), mat=metal('#3f4240', .5), bevel=.006); [k.box((.05, .05, .72), (x, y, .36), mat=metal('#3f4240', .5), bevel=.006) for y in (-.38, .38)]
    return dict(boxes=[(0, 0, .92, .48, 0, .79)])
def mermi(k): k.lathe([(0, 0), (.02, .02), (.02, .5), (0, .6)], 6, (0, -.3, 0), (-math.pi / 2, 0, 0), glow('#ffd27a', 6.))
def cephane(k):
    G = paint('#4c5538', .55, wear=.5); k.box((.42, .24, .22), (0, 0, .11), mat=G, bevel=.012); k.box((.44, .26, .05), (0, 0, .24), mat=G, bevel=.01); k.tube([(-.1, 0, .26), (-.08, 0, .31), (.08, 0, .31), (.1, 0, .26)], .009, metal(), 6, 2); k.box((.2, .005, .06), (0, .122, .12), mat=glow('#ffc34a', 1.4), bevel=.001)
def saglik(k):
    W = paint('#e4e2da', .4, wear=.25); R = paint('#c23127', .4, wear=.1); k.box((.36, .2, .24), (0, 0, .12), mat=W, bevel=.025); k.box((.05, .206, .15), (0, 0, .13), mat=R, bevel=.002); k.box((.15, .206, .05), (0, 0, .13), mat=R, bevel=.002); k.tube([(-.07, 0, .24), (-.05, 0, .285), (.05, 0, .285), (.07, 0, .24)], .01, rubber(), 6, 2)
ASSETS = {'duvar': (512, duvar, 60), 'kapi': (512, kapi, 160), 'pencere': (512, pencere, 200), 'cati': (512, cati, 60), 'doseme': (512, doseme, 60), 'lamba': (256, lamba, 40, .01), 'korkuluk': (256, korkuluk, 60), 'merdiven': (512, merdiven, 700), 'cevre': (512, cevre, 160), 'konteyner': (1024, konteyner, 900), 'konteynerB': (1024, konteynerB, 900), 'kumtorba': (512, kumtorba, 1600, .03), 'bariyer': (512, bariyer, 60), 'masa': (256, masa, 300),
    **SILAHLAR, 'mermi': (64, mermi, 40, .01), 'cephane': (256, cephane, 260, .01), 'saglik': (256, saglik, 260, .01), **DOGA}
