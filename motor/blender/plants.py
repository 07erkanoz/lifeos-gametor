"""Bitki kart ağları (oyunda ve Cycles sahnesinde aynı geometri). uv: 4x4 atlas hücresi, renk: (ao, salınım)"""
import numpy as np, math
class B:
    def __init__(s): s.p = []; s.n = []; s.u = []; s.c = []; s.i = []
    def grid(s, fn, nu, nv, uv, ao=(.35, 1), sway=(0, 1), up=.5):
        """fn(a,b)->konum; uv=(u0,v0,u1,v1) hücre birimi; b boyunca ao ve salınım artar"""
        k = len(s.p); P = [[np.array(fn(i / nu, j / nv), float) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv + 1):
            for i in range(nu + 1):
                a = P[j][min(i + 1, nu)] - P[j][max(i - 1, 0)]; b = P[min(j + 1, nv)][i] - P[max(j - 1, 0)][i]; n = np.cross(a, b); n /= np.linalg.norm(n) + 1e-9; n = n if n[2] >= 0 else -n; n = n * (1 - up) + np.array([0, 0, up]); n /= np.linalg.norm(n)
                t = j / nv; s.p.append(P[j][i]); s.n.append(n); s.u.append((uv[0] + (uv[2] - uv[0]) * i / nu, uv[1] + (uv[3] - uv[1]) * t)); s.c.append((ao[0] + (ao[1] - ao[0]) * t, sway[0] + (sway[1] - sway[0]) * t ** 1.5))
        for j in range(nv):
            for i in range(nu): q = k + j * (nu + 1) + i; s.i += [q, q + 1, q + nu + 2, q, q + nu + 2, q + nu + 1]
    def out(s): return dict(pos=np.array(s.p, np.float32), nrm=np.array(s.n, np.float32), uv=np.array(s.u, np.float32) / 4, col=np.array(s.c, np.float32).clip(0, 1), idx=np.array(s.i, np.int32))
def rot(a): c, s_ = math.cos(a), math.sin(a); return lambda p: (p[0] * c - p[1] * s_, p[0] * s_ + p[1] * c, p[2])
def fern(n, cell, L, w, seed, seg=5):
    b = B(); r = np.random.RandomState(seed)
    for k in range(n):
        R = rot(2 * math.pi * k / n + r.uniform(-.25, .25)); l = L * r.uniform(.75, 1.08); el = r.uniform(.85, 1.2); dr = r.uniform(.9, 1.35)
        def f(a, t):
            th = el - dr * t * 1.15; y = l * (t * math.cos(el - dr * t * .5)); z = l * t * math.sin(el - dr * t * .55); x = (a - .5) * w * l; return R((x, y, z + abs(a - .5) * .28 * w * l))
        b.grid(f, 2, seg, (cell + .02, .03, cell + .98, 1.97), (.25, 1.), (0, 1.), .35)
    return b.out()
def stemmed(n, uv, size, h, spread, seed, stemuv=(2.09, .2, 2.11, 1.4), tilt=.35):
    b = B(); r = np.random.RandomState(seed)
    for k in range(n):
        a = 2.4 * k + r.uniform(-.3, .3); d = spread * math.sqrt((k + .4) / n); top = np.array([d * math.cos(a), d * math.sin(a), h * r.uniform(.55, 1.05)]); sz = size * r.uniform(.75, 1.15); ya = r.uniform(0, 6.28); tx, ty = tilt * math.cos(a) + r.normal() * .12, tilt * math.sin(a) + r.normal() * .12
        w = .018; b.grid(lambda u, t: (top[0] * t ** 1.4 + (u - .5) * w * 2, top[1] * t ** 1.4, top[2] * t - .02), 1, 2, stemuv, (.25, .8), (0, .8), .6)
        c, s_ = math.cos(ya), math.sin(ya)
        def f(u, v): x, y = (u - .5) * sz, (v - .5) * sz; X, Y = x * c - y * s_, x * s_ + y * c; return (top[0] + X, top[1] + Y, top[2] - X * tx - Y * ty + .25 * (x * x + y * y) / sz)
        k0 = len(b.c); b.grid(f, 2, 2, uv, (.95, 1.), (.8, .9), .4)
    return b.out()
def grass(seed=3, n=11):
    b = B(); r = np.random.RandomState(seed)
    for k in range(n):
        R = rot(2.4 * k + r.uniform(-.4, .4)); l = r.uniform(.75, 1.75); w = r.uniform(.045, .075); o = r.uniform(.02, .22); bend = r.uniform(.25, .95); i = r.randint(6); u0 = 2.09 + .164 * i
        b.grid(lambda a, t: R(((a - .5) * w * 2 * (1 - .92 * t ** 1.8), o + bend * l * t * t * .75, l * t * (1 - .28 * bend * t) - .03)), 1, 4, (u0 - .045, .05, u0 + .045, 1.9), (.2, 1.), (0, 1.), .45)
    return b.out()
def cross(uv, n, w, h, lean, seed=0, curve=.15):
    b = B(); r = np.random.RandomState(seed)
    for k in range(n):
        a = math.pi * 2 * k / n + .3; R = rot(a); o = w * .16
        b.grid(lambda u, t: R(((u - .5) * w, o + lean * t * h + curve * (abs(u - .5) * 2) ** 2 * w * .3, h * t - .03)), 1, 1, uv, (.35, 1.), (0, .35), .75)
    return b.out()
def leaf(uv, sz=.8):
    b = B(); b.grid(lambda u, v: ((u - .5) * sz * .8, (v - .5) * sz, .10 * sz * ((u - .5) * 2) ** 2 + .12 * sz * math.sin(v * 3.1) + .02), 2, 3, uv, (.85, 1.), (0, 0), .2); return b.out()
def canopy(seed=5):
    """bonzai yaprak kümeleri: tree varlığının dal uçları"""
    b = B(); r = np.random.RandomState(seed)
    for (cx, cy, cz), R_ in (((-2.0, .35, 3.45), 1.0), ((1.9, -.6, 4.35), 1.0), ((-.3, 1.7, 4.9), .95), ((1.0, 1.5, 2.8), .75), ((-.6, -1.6, 4.0), .85), ((0, 0, 5.5), 1.25), ((-.9, .4, 4.6), .8)):
        for k in range(9):
            d = r.normal(size=3); d /= np.linalg.norm(d); d[2] = abs(d[2]) * .8 + .1; d /= np.linalg.norm(d); c = np.array([cx, cy, cz]) + d * R_ * np.array([.62, .62, .34]); t = np.cross(d, r.normal(size=3)); t /= np.linalg.norm(t); q = np.cross(d, t); s_ = R_ * r.uniform(1.0, 1.35); lo = .45 + .5 * d[2]
            k0 = len(b.p); b.grid(lambda u, v: c + t * (u - .5) * s_ + q * (v - .5) * s_ - d * .25 * s_ * ((u - .5) ** 2 + (v - .5) ** 2) * 2, 1, 1, (2.03, 3.03, 2.97, 3.97), (lo, lo), (.55, .55), .0)
            for j in range(k0, len(b.n)): b.n[j] = d * .75 + np.array([0, 0, .35])
    return b.out()
def all_plants():
    return dict(fernA=fern(8, 0, 2.3, .46, 1), fernB=fern(7, 1, 1.9, .5, 2, 4), clover=stemmed(9, (.02, 2.02, .98, 2.98), .52, .85, .62, 4), grass=grass(), flower=stemmed(4, (3.02, 2.02, 3.98, 2.98), .42, 1.05, .4, 6), spore=cross((3.03, 3.0, 3.97, 3.98), 3, .62, .75, .12, 7),
        leafA=leaf((1.02, 2.0, 1.98, 3.0)), leafB=leaf((2.02, 2.0, 2.98, 3.0)), twig=leaf((1.1, 3.0, 1.9, 4.0), 1.6), mossA=cross((3.02, .0, 3.98, .95), 3, .52, .36, .35, 8), mossB=cross((3.02, 1.0, 3.98, 1.95), 3, .5, .38, .35, 9), canopy=canopy())
if __name__ == '__main__':
    for k, v in all_plants().items(): print(k, len(v['pos']), len(v['idx']) // 3)
