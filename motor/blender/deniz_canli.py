"""Deniz canlıları, belgesel gerçekliğinde: büyük beyaz köpek balığı, balıklar, yunus, kambur balina.
Boy tam 2,0 (y -1..+1), baş +Y, yukarı +Z, merkez orijinde, düz duruş. Gövde kesit tablosundan (y, yarı en, üst z, alt z) tek akıcı yüzeydir;
çene aynı yüzeyin ağız çizgisi altında kalan parçasıdır, o yüzden kapalıyken dikişsiz oturur. Albedoda ışık yoktur.
Çene menteşeleri (y, z): KOPEK_MENTESE, FENER_MENTESE; x ekseni çevresinde döner."""
from lib import *
from malzeme import *

KOPEK_MENTESE = (.70, -.088); FENER_MENTESE = (.28, -.13)
PI = math.pi

# ---------------------------------------------------------------- eğri ve ağ
def pchip(X, Y):   # taşmayan yumuşak eğri (X artan)
    X = np.array(X, float); Y = np.array(Y, float); h = np.diff(X); d = np.diff(Y) / h; g = np.zeros_like(Y); g[0], g[-1] = d[0], d[-1]
    for i in range(1, len(X) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; g[i] = (a + b) / (a / d[i - 1] + b / d[i])
    def f(x):
        x = min(max(x, X[0]), X[-1]); i = min(int(np.searchsorted(X, x, 'right')) - 1, len(h) - 1); t = (x - X[i]) / h[i]; t2, t3 = t * t, t * t * t
        return float((2 * t3 - 3 * t2 + 1) * Y[i] + (t3 - 2 * t2 + t) * h[i] * g[i] + (3 * t2 - 2 * t3) * Y[i + 1] + (t3 - t2) * h[i] * g[i + 1])
    return f
def yegri(T, y0=None):   # [(y, değer)], y azalan; y0 verilirse uç kökle yuvarlanır
    q = (lambda y: math.sqrt(max(0, y0 - y))) if y0 is not None else (lambda y: -y); f = pchip([q(a) for a, _ in T], [b for _, b in T]); return lambda y: f(q(y))
def cr(P, t):   # Catmull-Rom, t 0..1
    n = len(P) - 1; i = min(int(t * n), n - 1); u = t * n - i; a, b, c, d = [np.array(P[max(0, min(n, i + j))], float) for j in (-1, 0, 1, 2)]
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - 3 * c + d - a) * u ** 3)
def ekle(k, v, f, mt, yon=None):
    """ağı kaynaklayıp ekler; yon(yüz merkezi) -> o yüzün bakması gereken yön (açık yüzeylerde ters dönmeyi önler)"""
    me = bpy.data.meshes.new('d'); me.from_pydata([tuple(map(float, p)) for p in v], [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(me); bm.free(); me.validate(); o = k.add(me, None, mt)
    if yon and sum(Vector(yon(p.center)).dot(p.normal) * p.area for p in o.data.polygons) < 0: o.data.flip_normals()
    return o
def serit(R, kapali=False):   # eşit uzunlukta satırlar -> köşe, yüz
    n = len(R[0]); q = n if kapali else n - 1; return [p for r in R for p in r], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(R) - 1) for j in range(q)]

class Govde:
    """P: [(y, yarı en, üst, alt[, en geniş z])], burundan kuyruğa; e: kesit köşeliliği (2 elips)"""
    def __init__(s, P, e=2.):
        s.y0, s.y1, s.e = P[0][0], P[-1][0], e; g = lambda f: yegri([(p[0], f(p)) for p in P], s.y0); s.w, s.t, s.b, s.c = g(lambda p: p[1]), g(lambda p: p[2]), g(lambda p: p[3]), g(lambda p: p[4] if len(p) > 4 else (p[2] + p[3]) / 2)
    def kes(s, y, a):
        c, n, q = math.cos(a), math.sin(a), 2 / s.e; C = s.c(y); return Vector((math.copysign(abs(c) ** q, c) * s.w(y), y, C + math.copysign(abs(n) ** q, n) * ((s.t(y) - C) if n > 0 else (C - s.b(y)))))
    def x(s, y, z):   # yan yüzeyin o yükseklikteki yarı eni
        C = s.c(y); r = (z - C) / max(1e-6, abs((s.t(y) - C) if z > C else (s.b(y) - C))); return s.w(y) * max(0, 1 - min(1, abs(r)) ** s.e) ** (1 / s.e)
    def dis(s): return lambda p: (p[0], (1. if p[1] > s.y0 - .01 else 0), p[2] - s.c(p[1]))
    def kur(s, k, mt, n=12, m=12):
        h = 3 if k.hi else 1; n *= h; m *= h; R = []
        for i in range(n + 1): y = s.y0 - (s.y0 - s.y1) * (i / n) ** 1.45; R.append([s.kes(y, 2 * PI * (j + .5) / m) for j in range(m)])
        v, f = serit(R, True); f.append(tuple(n * m + j for j in range(m))); return ekle(k, v, f, mt)

class Agizli(Govde):
    """Ağzı açılan gövde. zm: ağız çizgisi [(y, z)], yh: menteşe (ağız köşesi), yj: çene ucu, cene: [(y, çene altı z)]"""
    def __init__(s, P, zm, yh, yj, cene=None, e=2.):
        super().__init__(P, e); s.zm = yegri(zm); s.yh, s.yj = yh, yj; s.cb = yegri(cene, yj) if cene else s.b; s.ah = s.am(yh)
    def am(s, y):   # ağız çizgisinin kesitteki açısı
        if y >= s.yj and s.yj < s.y0: return -PI / 2
        C, z = s.c(y), s.zm(y); r = (z - C) / (max(1e-6, s.t(y) - C) if z > C else max(1e-6, C - s.b(y))); return math.copysign(math.asin(min(1, abs(r)) ** (s.e / 2)), r)
    def dudak(s, y): p = s.kes(y, s.am(y)); return p.x, p.z
    def alt(s, y, j, m):   # çene yayının j. noktası
        a = s.am(y); p = s.kes(y, a + (-PI - 2 * a) * j / m); z = s.zm(y); d = z - s.b(y)
        if s.cb is not s.b: p.z = z + (p.z - z) * ((z - s.cb(y)) / d if d > 1e-5 else 1)
        return p
    def aralik(s, a, b, n, us=1.): return [a + (b - a) * (i / n) ** us for i in range(n + 1)]
    def ust(s, k, mt, n=(4, 9, 12), mu=18, ml=10):
        h = 3 if k.hi else 1; n = [i * h for i in n]; mu *= h; ml *= h; v = []; f = []
        Y = (s.aralik(s.y0, s.yj, n[0], 1.7)[:-1] if s.yj < s.y0 else []) + s.aralik(s.yj, s.yh, n[1], 1.5); q = len(Y); Y += s.aralik(s.yh, s.y1, n[2])[1:]; T = mu + ml
        for i, y in enumerate(Y):
            a = s.am(y) if i < q else s.ah; v += [s.kes(y, a + (PI - 2 * a) * j / mu) for j in range(mu + 1)]; v += [s.kes(y, a - (PI + 2 * a) * (ml - j) / ml) for j in range(1, ml)] if i >= q - 1 else [v[-1]] * (ml - 1)
        for i in range(len(Y) - 1):
            for j in range(mu if i < q - 1 else T): f.append((i * T + j, i * T + (j + 1) % T, (i + 1) * T + (j + 1) % T, (i + 1) * T + j))
        f.append(tuple((len(Y) - 1) * T + j for j in range(T))); return ekle(k, v, f, mt, s.dis())
    def tavan(s, k, mt, n=9, m=8, d=.07, isaret=1, gen=.12):   # damak (isaret 1) ya da çene içi (-1)
        h = 3 if k.hi else 1; R = []
        for y in s.aralik(s.yj, s.yh, n * h, 1.5): w, z = s.dudak(y); g = d * min(1, w / gen); R.append([(q * w, y, z + isaret * g * (1 - abs(q) ** (5 if isaret > 0 else 2.2))) for q in [2 * j / (m * h) - 1 for j in range(m * h + 1)]])
        v, f = serit(R); return ekle(k, v, f, mt, lambda p: (0, 0, -isaret))
    def cene(s, k, mt, ic, n=9, m=12, d=.08, gen=.12):
        h = 3 if k.hi else 1; m *= h; R = [[s.alt(y, j, m) for j in range(m + 1)] for y in s.aralik(s.yj, s.yh, n * h, 1.5)]; v, f = serit(R); ekle(k, v, f, mt, lambda p: (p[0], .3 * (p[1] > s.yj - .05), p[2] - s.zm(p[1])))
        s.tavan(k, ic, n, 8, d, -1, gen); r = R[-1]; w, z = s.dudak(s.yh); ekle(k, r + [(-q * w, s.yh, z - d * min(1, w / gen) * (1 - abs(q) ** 2.2)) for q in (-.8, -.4, 0, .4, .8)], [tuple(range(len(r) + 5))], ic, lambda p: (0, -1, 0))
    def torba(s, k, mt, r0=.22, a0=-.3, a1=.76, n=8, m=8, ic=.25, pay=.02):
        """açılan çenenin arasını dolduran yanak ve boğaz: kapalıyken çenenin içinde saklıdır"""
        h = 3 if k.hi else 1; n *= h; m *= h; zh = s.zm(s.yh); F = []; Y1 = []; Y2 = []
        def nk(r, a): return s.yh + r * math.cos(a), zh - r * math.sin(a)
        def en(y, z):
            zm = s.zm(y)
            if z > zm: return .90 * s.x(y, z)
            d, D = zm - s.b(y), zm - s.cb(y); return .90 * s.x(y, zm - (zm - z) * d / max(D, 1e-5)) if z > s.cb(y) else 0
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; r = r0
            while a > 0 and r > .01 and nk(r, a)[1] < s.cb(nk(r, a)[0]) + pay: r *= .96
            F.append([(u * en(*nk(r, a)), *nk(r * (ic + (1 - ic) * u ** 4) - (1 - u * u) * r0 * .22, a)) for u in [2 * j / m - 1 for j in range(m + 1)]])
            for sg, Q in ((-1, Y1), (1, Y2)): Q.append([(sg * en(*nk(r * j / 3, a)), *nk(r * j / 3, a)) for j in range(4)])
        v, f = serit(F); ekle(k, v, f, mt, lambda p: (0, 1, 0))
        for sg, Q in ((-1, Y1), (1, Y2)): v, f = serit(Q); ekle(k, v, f, mt, lambda p, sg=sg: (sg, 0, 0))
    def dudakcizgi(s, k, mt, r=.009, n=14, uz=(), ic=1., dz=0.):   # ağız kenarı boyunca ince et; uz: köşeden sonra devam eden kıvrım
        D = [(s.dudak(y), y) for y in s.aralik(s.yj, s.yh, n, 1.6)]; R = [(w * ic, y - (1 - ic) * .09, z + dz) for (w, z), y in D]; w, y, z = R[-1]; K = [(s.x(y + a, z + b) + .001, y + a, z + b) for a, b in uz]
        P = [(-a, b, c) for a, b, c in K[::-1] + R[::-1]] + R[1:] + K; k.tube(P, [r * .3] + [r] * (len(P) - 2) + [r * .3], mt, 5, 1)
    def disler(s, k, yler, en, boy, mt, isaret=-1, ic=.90, sivri=1., kal=.25, geri=.15, r=None, kok=.12):   # yassı üçgen dişler, dudağa teğet dizilir
        for i, y in enumerate(yler):
            w, z = s.dudak(y); w2, _ = s.dudak(max(s.yh, y - .008)); w3, _ = s.dudak(min(s.yj, y + .008)); T = Vector(((w2 - w3) * ic, -.016, 0)).normalized(); o = 1 - .55 * (i / max(1, len(yler) - 1)) ** 1.4
            for sg in ((-1, 1) if w > .004 else (1,)):
                g = (r.uniform(.8, 1.15) if r else 1); e, b = en * o * g, boy * o * g; t = Vector((sg * T.x, T.y, 0)); N = Vector((-t.y * sg, t.x * sg, 0)); N = N if N.x * sg >= 0 else -N; p = Vector((sg * w * ic, y, z - isaret * boy * kok)); R = []; n = 9 if k.hi else 3
                for a in range(n + 1):
                    u = a / n; q = e / 2 * (1 - u ** sivri) * (1 - .12 * math.sin(PI * u)) + 1e-5; c = p + Vector((0, 0, isaret * b * u)) - N * (b * geri * u * u); R.append([c + t * q, c + N * q * 2 * kal, c - t * q, c - N * q * 2 * kal])
                v, f = serit(R, True); ekle(k, v, f, mt)

U3, U5, U7 = (0, .3, 1), (0, .12, .38, .72, 1), (0, .05, .16, .34, .56, .8, 1)
def kanat(k, on, arka, kal, mt, N=(1, 0, 0), n=6, U=U3, yuv=1.):
    """yüzgeç: kökten uca ön kenar ve arka kenar eğrisi, yuv: uç köşesinin yuvarlaklığı, kalınlık listesi, kalınlık yönü; kesiti damla biçimli"""
    if k.hi: n *= 3; U = [i / 14 for i in range(15)]
    N = np.array(N, float); N /= np.linalg.norm(N); R = []; pr = lambda u: 0 if u in (0, 1) else 2.46 * math.sqrt(u) * (1 - u) ** .85
    for i in range(n + 1):
        a, b, q = cr(on, i / n), cr(arka, i / n), float(cr([(x,) for x in kal], i / n)[0]); d = .5 * yuv * max(0, (i / n - .72) / .28) ** 2.6; a, b = a + (b - a) * d * .5, b + (a - b) * d * .5; p = [(a + (b - a) * u, pr(u) * q) for u in U]; R.append([c + N * d for c, d in p] + [c - N * d for c, d in p[-2:0:-1]])
    v, f = serit(R, True); m = len(R[0]); f += [tuple(range(m)), tuple(n * m + j for j in range(m))]; return ekle(k, v, f, mt)
def ayna(P, s): return [(s * p[0], *p[1:]) for p in P]
def hilal(k, y0, h0, y1, ust, alt, catal, kal, mt, n=8, U=U3, yatay=False, egik=.5, alty=None):
    """hilal kuyruk: y0'da gövdeye oturur, uçlar (y1, ust) ve (alty, -alt), ortası catal'a dek oyuk; yatay: yunus ve balina"""
    g = lambda y, z: (z, y, 0) if yatay else (0, y, z); c = catal; y2 = alty or y1; A = lambda y, u: y0 + (y - y0) * u; B = lambda y, u: c + (y - c) * u
    on = [g(y2, -alt), g(A(y2, .62), -alt * .72), g(A(y2, .22), -alt * .34 - h0 * .3), g(y0 + .05, 0), g(A(y1, .22), ust * .34 + h0 * .3), g(A(y1, .62), ust * .72), g(y1, ust)]
    ar = [g(y2 - .001, -alt), g(B(y2, egik * 1.1), -alt * .66), g(B(y2, egik * .32), -alt * .30), g(c, 0), g(B(y1, egik * .32), ust * .30), g(B(y1, egik * 1.1), ust * .66), g(y1 - .001, ust)]
    return kanat(k, on, ar, [kal * .15, kal * .5, kal * .85, kal, kal * .85, kal * .5, kal * .15], mt, (0, 0, 1) if yatay else (1, 0, 0), n, U, 0)

# ---------------------------------------------------------------- düğüm yardımcıları
def xyz(m): x = m.n('ShaderNodeSeparateXYZ'); m.put(x.inputs[0], m.co()); return x.outputs
def ss(m, v, a, b, p=0., q=1.):   # yumuşak geçiş: v a'dan b'ye giderken p'den q'ya
    r = m.n('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'
    if a > b: a, b, p, q = b, a, q, p
    m.put(r.inputs[0], v)
    for i, x in enumerate((a, b, p, q)): r.inputs[i + 1].default_value = x
    return r.outputs[0]
def top(m, *a):
    r = a[0]
    for x in a[1:]: r = m.math('ADD', r, x)
    return r
def carp(m, *a):
    r = a[0]
    for x in a[1:]: r = m.math('MULTIPLY', r, x)
    return r
def eksi(m, a, b): return m.math('SUBTRACT', a, b)
def mut(m, a): return m.math('ABSOLUTE', a)
def enb(m, *a):
    r = a[0]
    for x in a[1:]: r = m.math('MAXIMUM', r, x)
    return r
def yari(m, v): return top(m, carp(m, v, .5), .5)
def nz0(m, sc, det=5, r=.6, vec=None): return eksi(m, m.noise(sc, det, r, vec), .5)   # -.5...5 gürültü
def egri(m, y, T): return eksi(m, carp(m, m.ramp(yari(m, y), [((a + 1) / 2, (b + 1) / 2) for a, b in T], 'EASE'), 2.), 1.)   # [(y, değer)] artan y
def sinus(m, v, f, faz=0.): return m.math('SINE', top(m, carp(m, v, f), faz))
def uzak(m, p, olcek=(1, 1, 1), iki=False):   # noktaya uzaklık (olcek: eksen esnetme; iki: x aynalı)
    x, y, z = xyz(m); x = mut(m, x) if iki else x; return m.math('SQRT', top(m, *[m.math('POWER', carp(m, eksi(m, a, b), c), 2.) for a, b, c in zip((x, y, z), p, olcek)]))
def bant(m, v, a, b, y=.008): return carp(m, ss(m, v, a - y, a + y), ss(m, v, b + y, b - y))
def ton(m, c, v, a=.8, b=.4): return m.hsv(c, .5, 1., top(m, a, carp(m, v, b)))   # gürültüyle parlaklık oynatma
def cizik(m, s=2.6, uz=(1, .28, 1), esik=.60):   # ince uzun eski çizikler
    f = lambda a, b: ss(m, mut(m, nz0(m, a, 1.5, .4, m.co(uz, b))), .0075, .002); return carp(m, enb(m, f(s * 1.6, (.35, 0, 0)), f(s * 2.3, (-.5, .3, 0))), ss(m, m.noise(4.2, 5, .75), esik - .02, esik + .05))
def pul(m, s, uz=1.):
    """üst üste binen pul dizisi (baklava düzen): kabartma, pul kenarı, pul başına rastgele"""
    v = m.mixvec(m.co((.35, .82 * uz, 1), (PI / 4, 0, 0)), .06); g = lambda o: m.voro(s, v, 'F1', o, .30); a = m.n('ShaderNodeVectorMath', operation='SUBTRACT'); m.put(a.inputs[0], v); m.put(a.inputs[1], g('Position')); b = m.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); m.put(b.inputs[0], a.outputs[0]); b.inputs[1].default_value = (0, .7071 * s, .7071 * s)
    d = g('Distance'); q = m.n('ShaderNodeSeparateColor'); m.put(q.inputs[0], g('Color')); return top(m, ss(m, d, .72, .30), carp(m, b.outputs['Value'], -.5)), ss(m, d, .42, .66), q.outputs[0]

def derib(ust, orta, alt, cizgi_=((-1, 0), (1, 0)), pulb=16., pulg=.3, dalga=.02, sirt=.25, desen=None, puruz=.34, metal_=0., bas=(.62, 0, .16, .24), kab=.45, pars=.25, lekeli=.3, kapak=1.):
    """balık derisi: sırt, yan, karın tonu, pul, solungaç kapağı (bas: y, z, yarı boy, yarı yükseklik); gümüş parıltı metal_ ve pul başına değişen pürüzle. desen(m, c, x, y, z) üstüne boyar"""
    m = M('derib'); x, y, z = xyz(m); n = m.noise(5, 6, .65); n2 = m.noise(23, 5, .65); d = top(m, eksi(m, z, egri(m, y, cizgi_)), carp(m, nz0(m, 6), dalga * 3), carp(m, eksi(m, n2, .5), dalga * 1.6))
    su = ss(m, d, sirt * .2, sirt * 1.2); c = m.mix(hx(alt), hx(orta), ss(m, d, -.10, .05)); c = m.mix(c, hx(ust), su); c = ton(m, c, n, 1 - lekeli / 2, lekeli)
    if desen: c = desen(m, c, x, y, z)
    k, e, rs = pul(m, pulb); u = top(m, uzak(m, (0, bas[0], bas[1]), (0, 1 / bas[2], 1 / bas[3])), carp(m, nz0(m, 7, 4), .16), carp(m, eksi(m, z, bas[1]), .5)); arka = ss(m, u, 1.0, 1.10); onde = ss(m, y, bas[0] - .02, bas[0] + .10); gov = carp(m, arka, eksi(m, 1., onde))   # başta pul yok
    c = m.mix(c, m.hsv(c, .5, 1.08, .55), carp(m, e, gov, pulg)); c = m.hsv(c, .5, 1., top(m, 1 - pars / 2, carp(m, m.mix(.5, rs, gov), pars))); yb = ss(m, y, bas[0] + bas[2] * .25, bas[0] - bas[2] * .45); hat = carp(m, ss(m, mut(m, eksi(m, u, 1.03)), .055, .0), yb, kapak); hat2 = carp(m, ss(m, mut(m, eksi(m, u, .62)), .09, .0), ss(m, y, bas[0] + bas[2] * .1, bas[0] - bas[2] * .3), ss(m, z, bas[1] + bas[3] * .5, bas[1] - bas[3] * .1), kapak)
    c = m.mix(c, m.hsv(c, .5, 1.1, .35), carp(m, hat, .8)); c = m.mix(c, m.hsv(c, .5, 1.05, .65), carp(m, hat2, .4)); c = m.mix(c, m.hsv(c, .5, .8, .6), carp(m, ss(m, m.noise(34, 4, .7), .58, .72), .25))
    b = m.bump(m.noise(90, 3, .7), .12, .004); b = m.bump(carp(m, k, gov), kab, .22 / pulb, b); b = m.bump(top(m, carp(m, ss(m, u, 1.06, .96), yb, kapak), carp(m, ss(m, u, .66, .55), .3 * kapak), carp(m, n, .45)), .55, .012, b)
    r = top(m, puruz - .10, carp(m, rs, gov, .14), carp(m, n2, .14), carp(m, su, .08)); return m.done(c, r, carp(m, eksi(m, 1., carp(m, su, .6)), ss(m, m.noise(12, 4), .25, .6, .6, 1.), metal_) if metal_ else 0, b, coat=.25)
def yuzmat(kok, uc, p=(0, 0, 0), r=(.2, .7), isin='Y', sik=60., kenar=None, met=0., koyu=.45):
    """yüzgeç zarı: kökten uca renk, dallanan ışınlar arası yarı saydam zar; kenar: ucun şeridi"""
    m = M('yuzgec'); u = uzak(m, p); n = m.noise(6, 6, .7); u2 = top(m, u, carp(m, eksi(m, n, .5), .12)); c = ton(m, m.mix(hx(kok), hx(uc), ss(m, u2, r[0], r[1])), n, .78, .44)
    X = xyz(m); a, b = dict(Y=(1, 2), Z=(2, 1), F=(1, 0))[isin]; t = top(m, m.math('ARCTAN2', eksi(m, X[a], p[a]), eksi(m, X[b], p[b])), carp(m, nz0(m, 4, 3), .05)); w = yari(m, sinus(m, t, sik)); w2 = yari(m, sinus(m, t, sik * 2)); w = m.mix(w, w2, ss(m, u, r[0] + .4 * (r[1] - r[0]), r[1])); bogum = yari(m, sinus(m, u, 190.))
    c = m.mix(m.hsv(c, .5, 1.05, 1 - koyu), c, ss(m, w, .1, .75)); c = m.mix(c, m.hsv(c, .5, 1., .8), carp(m, bogum, ss(m, w, .5, .9), .5))
    if kenar: c = m.mix(c, hx(kenar), ss(m, u2, r[1] * .93, r[1] * 1.01))
    return m.done(c, top(m, .34, carp(m, n, .2)), met, m.bump(top(m, w, carp(m, bogum, .15)), .5, .006, m.bump(m.noise(70, 3), .15, .004)), coat=.2)

def gozmat(p, d, r, iris, iris2, ri=.88, rb=.52, halka='#0c0d0e', met=.45):
    """gerçek balık gözü: madeni iris (iki ton, ince ışınlı), iç kenarında parlak halka, kara bebek; ıslak saydam tabaka"""
    m = M('goz'); p, d = Vector(p), Vector(d).normalized()
    def V(op, a, b, o=0): n = m.n('ShaderNodeVectorMath', operation=op); m.put(n.inputs[0], a); m.put(n.inputs[1], b); return n.outputs[o]
    v = V('SUBTRACT', m.co(), tuple(p)); q = m.n('ShaderNodeVectorMath', operation='SCALE'); m.put(q.inputs[0], v); q.inputs['Scale'].default_value = 1 / r; v = q.outputs[0]; t = V('DISTANCE', v, tuple(d), 'Value'); n = m.noise(.8 / r, 5, .7); sx = V('DOT_PRODUCT', v, (0, 0, 1), 'Value')
    i = m.mix(hx(iris), hx(iris2), top(m, carp(m, ss(m, sx, .5, -.5), .5), carp(m, ss(m, n, .4, .65), .5))); i = m.mix(i, m.hsv(hx(iris), .5, .7, 1.7), ss(m, mut(m, eksi(m, t, rb + .05)), .05, .01)); c = m.mix(i, hx(halka), ss(m, t, ri - .12, ri)); b = ss(m, t, rb + .015, rb - .015); c = m.mix(c, (.004, .005, .007), b)
    return m.done(c, .06, carp(m, eksi(m, 1., b), ss(m, t, ri, ri - .1), met), None, coat=1.)
def yonel(d): return Vector(d).normalized().to_track_quat('Z', 'Y').to_euler()
def kubbe(k, p, r, d, aci, mt, seg=12, n=4, ic=None):   # küre takkesi; ic: kenarı bu yarıçapa kıvrılır (göz kapağı kalınlığı)
    P = [(r * math.sin(aci * i / n), r * math.cos(aci * i / n)) for i in range(n, -1, -1)]; P[-1] = (0, r)
    if ic: P = [(ic * math.sin(aci * .97), ic * math.cos(aci * .97))] + P
    return k.lathe(P, seg, p, yonel(d), mt)
def halka(k, p, d, r, t, mt, seg=12):   # gözü saran deri kıvrımı
    d = Vector(d).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); k.tube([Vector(p) + (u * math.cos(a) + w * math.sin(a)) * r for a in [2 * PI * i / seg for i in range(seg)]], t, mt, 4 if not k.hi else 6, 1, closed=True)
def ikigoz(k, G, y, z, r, d=(1, .25, .06), gom=.62, cev=None, seg=12, n=3, iris='#b9a25a', iris2='#6d5a2c', **kw):
    """gövdeye gömülü iki göz; gom: gömülme payı, cev: çevre derisi malzemesi"""
    for s in (-1, 1):
        D = Vector((s * d[0], d[1], d[2])).normalized(); p = Vector((s * G.x(y, z), y, z)) - D * r * gom; kubbe(k, p, r, D, 1.5, gozmat(p, D, r, iris, iris2, **kw), seg, n)
        if cev: halka(k, p + D * r * (gom - .04), D, r * .93, r * .13, cev, seg)

def disma(): m = M('dis'); n = m.noise(30, 4); z = xyz(m)[2]; return m.done(m.mix(hx('#f4efe2'), hx('#d9cdb0'), n), .22, 0, m.bump(m.noise(120, 2, .5, m.co((1, 1, .15))), .15, .002), coat=.5)
def etma(a='#b8626a', b='#7c3038', s=16., kab=.3): m = M('et'); n = m.noise(s, 6, .7); v = m.voro(s * 5); return m.done(m.mix(hx(b), hx(a), ss(m, n, .3, .7)), top(m, .20, carp(m, n, .2)), 0, m.bump(v, kab * .5, .003, m.bump(n, kab, .008)), coat=.5)   # ıslak diş eti, dil
def agizici(y0, boy=.1, renk='#c98a86', dip='#3a1216'):   # ağız içi: öne doğru soluk pembe, boğaza doğru koyu
    m = M('agiz'); x, y, z = xyz(m); n = m.noise(14, 6, .7); c = m.mix(hx(dip), hx(renk), ss(m, top(m, y, carp(m, eksi(m, n, .5), boy * .5)), y0, y0 + boy)); c = ton(m, c, n, .72, .56); w = yari(m, sinus(m, top(m, y, carp(m, nz0(m, 9, 3), .03)), 150.)); return m.done(c, top(m, .22, carp(m, n, .2)), 0, m.bump(w, .3, .004, m.bump(n, .5, .008)), coat=.5)

# ---------------------------------------------------------------- büyük beyaz (Lokma)
KP = [(1., 0, .012, .012), (.988, .021, .030, -.014), (.950, .049, .059, -.040), (.905, .074, .086, -.062), (.84, .104, .120, -.096), (.77, .131, .145, -.126), (.70, .150, .162, -.150), (.58, .174, .186, -.180), (.44, .194, .208, -.203), (.26, .205, .222, -.216), (.06, .197, .214, -.212), (-.16, .164, .180, -.180), (-.36, .114, .130, -.128), (-.52, .070, .080, -.076), (-.63, .047, .049, -.045), (-.71, .042, .036, -.032), (-.78, .022, .026, -.022)]
def kopekgovde(): return Agizli(KP, [(1., -.062), (.905, -.062), (.86, -.076), (.80, -.089), (.75, -.093), KOPEK_MENTESE, (-1, 0)], KOPEK_MENTESE[0], .905, [(.905, -.062), (.893, -.092), (.86, -.118), (.80, -.140), (.70, -.150)], 2.05)
def kopektenk(m, c1='#5f6970', c2='#3a4349'):   # sırt: mavi-kurşuni, alacalı
    n, n2 = m.noise(3.2, 7, .68), m.noise(17, 6, .7); c = m.mix(hx(c2), hx(c1), ss(m, top(m, n, carp(m, eksi(m, n2, .5), .5)), .30, .70)); c = m.mix(c, hx('#6e6a5f'), carp(m, ss(m, m.noise(1.9, 4), .5, .72), .35)); return m.mix(c, hx('#2c3338'), carp(m, ss(m, m.noise(30, 4, .7), .56, .72), .45))
def kopekbitir(m, c, ek=None, cz=None):   # deri dişçiği kabartması, ıslak ama mat deri
    n2 = m.noise(26, 5, .7); b = m.bump(m.voro(190, m.co((1, .6, 1))), .16, .0012); b = m.bump(n2, .16, .004, b); b = m.bump(m.noise(6, 4), .35, .016, b); b = m.bump(m.noise(2.6, 3, .5, m.co((1, .45, 1))), .5, .05, b)
    if cz is not None: c = m.mix(c, hx('#a9adab'), carp(m, cz, .55)); b = m.bump(cz, -.35, .003, b)
    if ek is not None: b = m.bump(ek, .9, .012, b)
    return m.done(c, top(m, .40, carp(m, n2, .24)), 0, b, coat=.12)
def kopekderi():
    m = M('kopek'); x, y, z = xyz(m); ax = mut(m, x); L = egri(m, y, [(-1., .0), (-.68, .0), (-.45, -.028), (-.15, -.075), (.2, -.075), (.42, -.045), (.60, -.040), (.74, -.052), (.86, -.040), (.95, -.012), (1., .0)])
    d = top(m, eksi(m, z, L), carp(m, nz0(m, 3.1, 4, .6), .13), carp(m, nz0(m, 11, 6, .7), .045), carp(m, nz0(m, 34, 4, .7), .018)); s = kopektenk(m); s = m.mix(s, m.hsv(s, .5, .9, .78), ss(m, z, .08, .21)); s = m.mix(s, hx('#8b9293'), carp(m, ss(m, d, .075, .0), .45))
    a = m.mix(hx('#e9e6de'), hx('#cfcac0'), ss(m, m.noise(7, 6, .7), .4, .7)); a = m.mix(a, hx('#b9a89c'), carp(m, ss(m, m.noise(2.6, 5, .7), .55, .75), .4)); a = m.mix(a, hx('#8c9090'), carp(m, ss(m, m.voro(13, rnd=1), .16, .08), ss(m, d, -.13, -.02), ss(m, m.noise(4, 3), .45, .6), .8)); c = m.mix(a, s, ss(m, d, -.004, .006))
    c = m.mix(c, hx('#23282b'), carp(m, ss(m, uzak(m, (.17, .30, -.135), (.6, 1., 1.5), True), .06, .035), .85))   # göğüs yüzgeci altındaki kara leke
    g = top(m, carp(m, y, 1.), carp(m, m.math('POWER', top(m, z, .01), 2.), 2.4), carp(m, z, .16), carp(m, nz0(m, 6, 3), .024)); t = carp(m, eksi(m, .578, g), 1 / .031); fr = m.math('FRACT', t); bolge = carp(m, ss(m, t, .0, .02), ss(m, t, 4.92, 4.55), ss(m, ax, .06, .10)); ucu = carp(m, ss(m, top(m, z, carp(m, t, .008), carp(m, nz0(m, 9, 2), .04)), .105, .060), ss(m, eksi(m, z, carp(m, t, .006)), -.142, -.105)); bolge = carp(m, bolge, ucu)   # beş solungaç yarığı: önden kalkan kapakçık, arkasında karanlık yarık
    yar = carp(m, bolge, ss(m, fr, .20, .06), ss(m, fr, .0, .02)); c = m.mix(c, hx('#1a1414'), carp(m, yar, .94)); c = m.mix(c, m.hsv(c, .5, 1., .72), carp(m, bolge, ss(m, fr, .45, .15), .7)); kab = eksi(m, carp(m, bolge, ss(m, fr, .1, 1.), .6), carp(m, yar, 1.1))
    por = carp(m, ss(m, m.voro(58, rnd=.9), .20, .12), ss(m, y, .80, .90), ss(m, m.noise(9, 3), .42, .55)); c = m.mix(c, hx('#22262a'), carp(m, por, .75))   # burundaki duyu gözenekleri
    br = ss(m, top(m, uzak(m, (.050, .938, -.024), (1., .75, 2.6), True), carp(m, nz0(m, 30, 2), .004)), .017, .011); c = m.mix(c, hx('#0d0e10'), br); goz = ss(m, uzak(m, (.10, .868, .036), (0, 1, 1), True), .040, .022); c = m.mix(c, m.hsv(c, .5, 1., .6), carp(m, goz, .6))
    return kopekbitir(m, c, eksi(m, eksi(m, kab, carp(m, br, 1.2)), carp(m, por, .12)), cizik(m))
def kopekyuz(p, r, alt=False):   # yüzgeç derisi: uca koyulaşır, arka kenarı yıpranmış; alt: göğüs yüzgecinin ak alt yüzü, kara ucu
    m = M('kopekyuz'); u = top(m, uzak(m, p), carp(m, nz0(m, 7, 6, .7), .08)); c = kopektenk(m); c = m.mix(c, m.hsv(c, .5, .9, .62), ss(m, u, r * .45, r))
    if alt: a = m.mix(hx('#e4e1d9'), hx('#c2beb5'), m.noise(8, 6, .7)); a = m.mix(a, hx('#26292c'), ss(m, u, r * .80, r * .86)); c = m.mix(a, c, ss(m, m.normal('Z'), -.18, .02))
    return kopekbitir(m, c, None, cizik(m, 4., (1, .6, .6), .58))

def kopek(k):
    G = kopekgovde(); D = kopekderi(); I = agizici(KOPEK_MENTESE[0] - .02, .12); T = disma(); E = etma(); G.ust(k, D, (7, 13, 30), 34, 16); G.tavan(k, I, 13, 10, .042, 1, .07); G.torba(k, I, .10, n=8, m=10, pay=.012); G.dudakcizgi(k, plain('#4c4644', .35), .0030, 18, ((-.012, -.004), (-.026, -.012)))
    r = random.Random(3); G.dudakcizgi(k, E, .0065, 16, (), .84, .0065); G.disler(k, [.8985, .8915, .881, .868, .853, .837, .820, .803, .786, .769, .752, .736], .0185, .0250, T, -1, .89, 1.1, r=r); G.disler(k, [.889, .872, .850, .826, .800, .775], .015, .017, T, -1, .76, 1.1, geri=.4, r=r)
    kanat(k, [(0, .30, .195), (0, .20, .270), (0, .10, .345), (0, .015, .405), (0, -.035, .425)], [(0, -.02, .190), (0, .015, .225), (0, .000, .300), (0, -.020, .375), (0, -.055, .418)], [.024, .022, .016, .009, .004], kopekyuz((0, .15, .2), .30), n=14, U=U7); kanat(k, [(0, .04, .205), (0, -.03, .213)], [(0, -.01, .19), (0, -.065, .205)], [.010, .003], D, n=3)   # arka uç serbest
    kanat(k, [(0, -.40, .112), (0, -.425, .138), (0, -.445, .150)], [(0, -.455, .092), (0, -.455, .115), (0, -.475, .140)], [.007, .005, .002], kopekyuz((0, -.42, .1), .08), n=4, U=U5); kanat(k, [(0, -.44, -.095), (0, -.47, -.128), (0, -.49, -.142)], [(0, -.495, -.075), (0, -.50, -.105), (0, -.515, -.134)], [.007, .005, .002], kopekyuz((0, -.45, -.09), .08), n=4, U=U5)
    for s in (-1, 1):
        kanat(k, ayna([(.150, .445, -.115), (.255, .395, -.145), (.365, .310, -.172), (.470, .190, -.195), (.530, .080, -.207), (.545, .035, -.210)], s), ayna([(.140, .235, -.130), (.235, .225, -.150), (.330, .195, -.174), (.430, .120, -.195), (.505, .045, -.206), (.538, .012, -.210)], s), [.026, .022, .017, .011, .006, .003], kopekyuz((s * .15, .36, -.12), .52, True), (0, 0, 1), 15, U7)
        kanat(k, ayna([(.075, -.155, -.150), (.125, -.200, -.180), (.160, -.255, -.196)], s), ayna([(.050, -.275, -.130), (.100, -.265, -.172), (.150, -.280, -.194)], s), [.011, .008, .003], kopekyuz((s * .07, -.2, -.15), .14, True), (0, 0, 1), 6, U5)
        kanat(k, ayna([(.030, -.56, .0), (.060, -.66, .0), (.050, -.76, .0), (.018, -.85, .0)], s), ayna([(.0, -.56, .0), (.0, -.66, .0), (.0, -.76, .0), (.0, -.85, .0)], s), [.006, .013, .011, .004], D, (0, 0, 1), 8, U5)   # kuyruk sapı omurgası
        y, z, q = .868, .036, .0185; d = Vector((s * .93, .30, .10)).normalized(); p = Vector((s * G.x(y, z), y, z)) - d * q * .60; kubbe(k, p, q, d, 1.5, gozmat(p, d, q, '#1b2430', '#0c1016', .95, .60, met=0.), 18, 5); halka(k, p + d * q * .55, d, q * .92, q * .17, D, 16)
    hilal(k, -.70, .034, -1., .345, .285, -.822, .017, kopekyuz((0, -.72, 0), .42), 26, U7, egik=.62, alty=-.955)
def kopek_cene(k):
    G = kopekgovde(); I = agizici(KOPEK_MENTESE[0], .07); G.cene(k, kopekderi(), I, 14, 22, .030, .07); r = random.Random(8); G.dudakcizgi(k, etma(), .0062, 14, (), .80, -.0065); G.disler(k, [.8965, .888, .877, .863, .847, .830, .812, .794, .776, .758], .0125, .0235, disma(), 1, .84, 1.25, r=r)
    k.lathe([(0, -.012), (.6, -.010), (1., 0), (.92, .010), (.5, .014), (0, .013)], 16, (0, .775, -.112), (.05, 0, 0), etma('#c49a94', '#94625e', 24.), scale=(.055, .080, .9))

# ---------------------------------------------------------------- küçük balıklar
def agizyarik(k, G, y0, z0, y1, z1, mt, r=.006, seg=4):   # kapalı ağzın yarığı: burun ucundan geriye iner
    Q = [(y1 + (y0 - y1) * t, z1 + (z0 - z1) * t ** .8) for t in (0, .4, .75)]; P = [(-G.x(y, z) - .0005, y, z) for y, z in Q] + [(0, y0 + .001, z0)] + [(G.x(y, z) + .0005, y, z) for y, z in Q[::-1]]; k.tube(P, [r * .3, r * .6, r * .7, r * .7, r * .7, r * .6, r * .3], mt, seg, 1)
def hamsi(k):
    def ds(m, c, x, y, z): c = m.mix(c, hx('#f3f6f4'), carp(m, bant(m, top(m, z, carp(m, y, -.01)), .005, .045, .012), .8)); return m.mix(c, hx('#caa04a'), carp(m, ss(m, uzak(m, (0, .66, .03), (0, .8, 1)), .14, .03), .35))
    G = Govde([(1., 0, .035, .035), (.96, .036, .062, -.012), (.84, .062, .092, -.075), (.58, .082, .122, -.128), (.25, .088, .132, -.150), (-.12, .074, .110, -.125), (-.45, .046, .072, -.076), (-.70, .020, .040, -.038), (-.76, .014, .036, -.034)]); G.kur(k, derib('#1f4a55', '#a9bcc4', '#e6ebec', ((-1, -.02), (1, .0)), 26., .2, .008, .10, ds, .30, .75, (.62, 0, .17, .16), .5, .45), 11, 8)
    F = yuzmat('#8e9a98', '#5b6a6c', (0, -.68, 0), (.1, .4), 'Z', 40., None, .2); hilal(k, -.70, .035, -1., .235, .235, -.80, .012, F, 6, egik=.7); kanat(k, [(0, .12, .115), (0, -.04, .235)], [(0, -.12, .105), (0, -.10, .165)], [.008, .003], F, n=1); kanat(k, [(0, -.24, -.10), (0, -.32, -.165)], [(0, -.52, -.055), (0, -.50, -.09)], [.007, .003], F, n=1)
    for s in (-1, 1): kanat(k, ayna([(.068, .44, -.085), (.13, .26, -.11)], s), ayna([(.066, .37, -.10), (.11, .23, -.12)], s), [.008, .003], F, (0, 0, 1), 1)
    ikigoz(k, G, .84, .035, .042, (1, .12, .05), .6, None, 7, 2, '#d6dad6', '#8b8d80', rb=.55)
def palyaco(k):
    def ds(m, c, x, y, z):
        for a, b, q, w in ((.36, .50, .45, .030), (-.16, .05, -.75, .034), (-.64, -.55, 0, .022)): v = top(m, y, carp(m, m.math('POWER', z, 2.), q), carp(m, nz0(m, 5, 3), .05)); c = m.mix(c, hx('#120e0c'), bant(m, v, a - w, b + w)); c = m.mix(c, m.mix(hx('#f1efe8'), hx('#c9d3da'), m.noise(9, 4)), bant(m, v, a, b))
        return c
    G = Govde([(1., 0, .0, .0), (.965, .055, .060, -.068), (.86, .108, .165, -.165), (.66, .150, .268, -.262), (.36, .172, .352, -.345), (.02, .160, .358, -.352), (-.28, .118, .275, -.272), (-.50, .068, .175, -.172), (-.66, .034, .128, -.126)]); B = derib('#d2470a', '#ef7016', '#f59a3a', ((-1, -.12), (1, -.14)), 34., .22, .03, .35, ds, .36, 0, (.56, -.02, .19, .24)); G.kur(k, B, 15, 14)
    F = lambda p, r, i='Y': yuzmat('#ec6c14', '#e8650f', p, (.05, r), i, 60., '#14100e'); kanat(k, [(0, -.60, -.115), (0, -.72, -.185), (0, -.88, -.205), (0, -1., -.10)], [(0, -.60, .115), (0, -.72, .185), (0, -.88, .205), (0, -1., .10)], [.020, .014, .008, .003], F((0, -.52, 0), .43, 'Z'), n=6, U=U5)
    kanat(k, [(0, .38, .33), (0, .28, .455), (0, .08, .470), (0, -.08, .420), (0, -.24, .475), (0, -.42, .430), (0, -.50, .30)], [(0, .36, .30), (0, .24, .32), (0, .06, .31), (0, -.10, .29), (0, -.24, .25), (0, -.38, .19), (0, -.47, .15)], [.006, .012, .011, .010, .010, .008, .004], F((0, -.02, -.05), .50), n=12); kanat(k, [(0, -.14, -.31), (0, -.24, -.455), (0, -.38, -.445), (0, -.47, -.30)], [(0, -.12, -.28), (0, -.24, -.24), (0, -.35, -.20), (0, -.45, -.15)], [.006, .011, .009, .004], F((0, -.1, -.05), .47), n=6)
    for s in (-1, 1): kanat(k, ayna([(.155, .34, -.05), (.27, .27, .0), (.36, .15, .0), (.375, .06, -.04)], s), ayna([(.150, .22, -.15), (.22, .10, -.18), (.29, .04, -.15), (.35, .02, -.09)], s), [.012, .010, .007, .003], F((s * .15, .28, -.1), .28, 'F'), (.4 * s, .3, 1), 5, U5); kanat(k, ayna([(.05, .24, -.33), (.09, .12, -.47), (.10, .02, -.51)], s), ayna([(.04, .08, -.33), (.08, .02, -.43), (.10, -.01, -.50)], s), [.009, .006, .003], F((s * .05, .17, -.3), .23), n=3)
    ikigoz(k, G, .745, .075, .050, (1, .22, .06), .62, B, 12, 3, '#d9702a', '#7a3410', rb=.60); agizyarik(k, G, .985, -.015, .875, -.055, plain('#6a2408', .4), .008)
def cerrah(k):
    def ds(m, c, x, y, z):
        w = carp(m, nz0(m, 4, 3), .05); u = lambda p, o: top(m, uzak(m, p, o), w); q = ss(m, u((0, -.03, .09), (0, 1., 1.75)), .63, .60); ic = ss(m, u((0, .08, -.03), (0, 1., 2.5)), .32, .345); kuy = ss(m, y, -.26, -.32); q = carp(m, q, enb(m, ic, kuy), ss(m, z, -.17, -.14)); q = enb(m, q, carp(m, ss(m, y, -.20, -.32), ss(m, top(m, mut(m, z), carp(m, y, .25)), .06, .03))); c = m.mix(c, hx('#0b0f26'), q)
        return m.mix(c, hx('#f2c414'), ss(m, top(m, y, carp(m, mut(m, z), 1.4), w), -.52, -.55))
    G = Govde([(1., 0, -.055, -.055), (.965, .036, .000, -.108), (.84, .070, .130, -.205), (.62, .102, .288, -.320), (.26, .122, .392, -.400), (-.12, .108, .372, -.378), (-.44, .066, .222, -.226), (-.62, .032, .090, -.090), (-.72, .020, .066, -.066)]); B = derib('#123a9c', '#1f56c8', '#3f79d6', ((-1, -.3), (1, -.3)), 40., .12, .03, .4, ds, .40, 0, (.60, -.04, .13, .26), .3, .14); G.kur(k, B, 15, 14)
    F = yuzmat('#1c4fc0', '#143a9a', (0, 0, 0), (.3, .53), 'Y', 130., '#0a0e20'); S = yuzmat('#f2c414', '#e0a80a', (0, -.55, 0), (.1, .5), 'Z', 60.); hilal(k, -.64, .06, -1., .315, .315, -.885, .012, S, 9)
    kanat(k, [(0, .54, .315), (0, .34, .432), (0, .02, .482), (0, -.28, .442), (0, -.52, .33), (0, -.62, .18)], [(0, .48, .28), (0, .30, .33), (0, .02, .345), (0, -.26, .28), (0, -.46, .18), (0, -.58, .09)], [.005, .010, .010, .009, .007, .003], F, n=10); kanat(k, [(0, .14, -.385), (0, -.05, -.475), (0, -.30, -.435), (0, -.52, -.31), (0, -.62, -.17)], [(0, .12, -.35), (0, -.05, -.34), (0, -.26, -.28), (0, -.46, -.18), (0, -.58, -.09)], [.005, .010, .009, .007, .003], F, n=8)
    P = yuzmat('#1f56c8', '#e8c02a', (0, .30, -.05), (.14, .32), 'F', 60.)
    for s in (-1, 1): kanat(k, ayna([(.110, .40, .02), (.21, .32, .06), (.29, .17, .05)], s), ayna([(.110, .28, -.07), (.17, .15, -.09), (.27, .11, -.01)], s), [.010, .007, .003], P, (.4 * s, .3, 1), 5, U5); kanat(k, ayna([(.04, .30, -.38), (.06, .16, -.50)], s), ayna([(.03, .20, -.38), (.05, .13, -.49)], s), [.007, .003], F, n=2)
    ikigoz(k, G, .70, .085, .040, (1, .15, .06), .62, B, 12, 3, '#6a5a4a', '#2c2630', rb=.62); agizyarik(k, G, .990, -.068, .935, -.088, plain('#0c1c4c', .4), .007)
def kelebek(k):   # mavi yanaklı kelebek balığı
    def ds(m, c, x, y, z):
        v = top(m, y, carp(m, m.math('POWER', mut(m, z), 1.6), .30), carp(m, nz0(m, 4, 2), .035)); w = ss(m, sinus(m, v, 62.), .45, .85); c = m.mix(c, hx('#c96a08'), carp(m, w, ss(m, y, .52, .42), ss(m, y, -.62, -.5), .8)); return m.mix(c, hx('#3b4a60'), carp(m, ss(m, top(m, uzak(m, (0, .56, -.035), (0, .72, 1.25)), carp(m, nz0(m, 9, 4), .06)), .145, .105), .92))
    G = Govde([(1., 0, -.085, -.085), (.97, .022, -.060, -.112), (.88, .038, -.012, -.142), (.76, .058, .095, -.210), (.58, .082, .300, -.350), (.28, .104, .500, -.505), (-.05, .100, .555, -.540), (-.36, .070, .430, -.415), (-.57, .036, .200, -.192), (-.68, .022, .104, -.104), (-.75, .017, .10, -.10)]); B = derib('#e2a806', '#f3c211', '#f7d44e', ((-1, -.4), (1, -.4)), 33., .20, .02, .9, ds, .38, 0, (.58, -.06, .13, .22)); G.kur(k, B, 15, 14)
    F = yuzmat('#f0bd10', '#e09c08', (0, -.05, 0), (.42, .67), 'Y', 130., '#f7df80'); kanat(k, [(0, -.68, -.095), (0, -.78, -.155), (0, -.92, -.205), (0, -1., -.185)], [(0, -.68, .095), (0, -.78, .155), (0, -.92, .205), (0, -1., .185)], [.014, .010, .006, .003], yuzmat('#f0bd10', '#f3d25a', (0, -.55, 0), (.15, .42), 'Z', 60., '#e8e2c8'), n=5, U=U5)
    kanat(k, [(0, .44, .42), (0, .24, .62), (0, -.06, .69), (0, -.36, .66), (0, -.60, .50), (0, -.66, .24)], [(0, .38, .38), (0, .2, .47), (0, -.08, .50), (0, -.33, .40), (0, -.50, .25), (0, -.62, .12)], [.005, .011, .011, .010, .008, .003], F, n=10); kanat(k, [(0, .10, -.52), (0, -.08, -.64), (0, -.36, -.645), (0, -.60, -.48), (0, -.66, -.23)], [(0, .08, -.47), (0, -.10, -.48), (0, -.33, -.38), (0, -.50, -.24), (0, -.62, -.12)], [.005, .011, .010, .008, .003], F, n=8)
    for s in (-1, 1): kanat(k, ayna([(.092, .36, -.05), (.18, .28, -.01), (.25, .14, -.01)], s), ayna([(.092, .25, -.14), (.15, .12, -.16), (.23, .09, -.08)], s), [.008, .006, .002], yuzmat('#f0bd10', '#f3dc90', (0, .28, -.1), (.1, .3), 'F', 60.), (.4 * s, .3, 1), 5, U5); kanat(k, ayna([(.03, .32, -.46), (.05, .16, -.63), (.055, .06, -.70)], s), ayna([(.025, .16, -.47), (.045, .07, -.61), (.055, .035, -.68)], s), [.007, .005, .002], F, n=3)
    ikigoz(k, G, .665, .040, .044, (1, .16, .05), .62, B, 12, 3, '#4a4438', '#241f1c', rb=.62); agizyarik(k, G, .992, -.090, .935, -.098, plain('#6b4a10', .4), .006)
def papagan(k):
    def ds(m, c, x, y, z):
        _, e, _ = pul(m, 14.); c = m.mix(c, hx('#c2607e'), carp(m, ss(m, e, .15, .8), ss(m, y, .52, .40), ss(m, m.noise(3, 4), .25, .5), .75)); c = m.mix(c, hx('#c9a24a'), carp(m, ss(m, uzak(m, (0, .10, -.05), (0, .8, 1.5)), .34, .05), .40)); w = carp(m, nz0(m, 6, 4), .05); by = ss(m, y, .52, .60)
        for z0, eg in ((.150, -.12), (.050, .30), (-.085, .16)): c = m.mix(c, hx('#c8567e'), carp(m, bant(m, top(m, z, carp(m, eksi(m, y, .72), eg), w, w), z0 - .010, z0 + .010), by, ss(m, m.noise(7, 3), .30, .45), .7))
        return c
    G = Govde([(1., 0, -.02, -.02), (.97, .060, .050, -.090), (.87, .108, .152, -.172), (.66, .148, .252, -.262), (.34, .166, .306, -.310), (.0, .150, .284, -.286), (-.32, .102, .206, -.206), (-.56, .056, .140, -.138), (-.72, .030, .126, -.124)]); B = derib('#1f6f6a', '#3f9c86', '#7fbf9c', ((-1, -.16), (1, -.18)), 14., .2, .03, .3, ds, .34, .12, (.60, -.02, .17, .24), .6, .35); G.kur(k, B, 15, 14)
    F = lambda p, r, i='Y': yuzmat('#c4647a', '#2f8f94', p, r, i, 70., '#2a6fae'); hilal(k, -.66, .12, -1., .285, .285, -.90, .014, F((0, -.55, 0), (.15, .49), 'Z'), 9); kanat(k, [(0, .42, .30), (0, .28, .40), (0, -.08, .405), (0, -.40, .335), (0, -.56, .22)], [(0, .38, .26), (0, .24, .28), (0, -.08, .25), (0, -.36, .18), (0, -.52, .13)], [.005, .011, .011, .009, .003], F((0, -.03, -.1), (.34, .515)), n=9); kanat(k, [(0, .02, -.29), (0, -.14, -.385), (0, -.40, -.33), (0, -.56, -.22)], [(0, .0, -.26), (0, -.14, -.25), (0, -.36, -.175), (0, -.52, -.12)], [.005, .010, .008, .003], F((0, -.13, .1), (.32, .485)), n=6)
    for s in (-1, 1): kanat(k, ayna([(.155, .38, .02), (.28, .31, .08), (.38, .16, .08)], s), ayna([(.150, .25, -.08), (.23, .12, -.08), (.35, .10, .02)], s), [.012, .009, .003], F((s * .14, .31, -.04), (.05, .30), 'F'), (.4 * s, .3, 1), 5, U5); kanat(k, ayna([(.05, .28, -.29), (.08, .12, -.41)], s), ayna([(.04, .16, -.29), (.07, .09, -.40)], s), [.008, .003], F((0, .2, -.28), (.05, .16)), n=2)
    ikigoz(k, G, .735, .100, .040, (1, .2, .08), .62, B, 12, 3, '#c98a3a', '#6b3c1c', rb=.45); T = disma()   # kaynaşmış gaga dişler
    for z0, h in ((-.006, .026), (-.043, .022)): k.ball(.052, (0, .950, z0), T, (1.02, .96, h / .052), 1)

# ---------------------------------------------------------------- irice olanlar
def orkinos(k):   # mavi yüzgeçli orkinos
    def ds(m, c, x, y, z): c = m.mix(c, hx('#eef1f0'), carp(m, ss(m, m.voro(17, m.co((1, .6, 1)), rnd=1), .22, .10), ss(m, z, -.03, -.09), ss(m, y, .4, .2), .55)); v = ss(m, sinus(m, top(m, y, carp(m, nz0(m, 4, 3), .10)), 70.), .55, .95); c = m.mix(c, hx('#dfe6e8'), carp(m, v, ss(m, z, -.02, -.10), ss(m, y, .35, .2), .35)); return m.mix(c, hx('#c9a84a'), carp(m, bant(m, top(m, z, carp(m, nz0(m, 3, 3), .05)), .03, .07, .03), ss(m, y, .5, .3), .18))
    G = Govde([(1., 0, .0, .0), (.97, .036, .042, -.044), (.88, .090, .108, -.118), (.68, .152, .186, -.196), (.36, .186, .238, -.250), (.02, .178, .228, -.238), (-.30, .124, .160, -.164), (-.56, .064, .084, -.084), (-.76, .026, .032, -.032), (-.86, .018, .022, -.022)]); B = derib('#13243c', '#8d9ca8', '#dfe3e3', ((-1, .0), (1, .02)), 46., .14, .015, .13, ds, .30, .60, (.70, -.01, .19, .19), .28, .22); G.kur(k, B, 24, 22)
    D = yuzmat('#2b3846', '#161f2b', (0, .1, .1), (.1, .5), 'Y', 90.); S = yuzmat('#d6ac20', '#a87c10', (0, 0, 0), (.3, .7), 'Y', 60.); hilal(k, -.80, .024, -1., .335, .335, -.878, .015, yuzmat('#1a2430', '#26323e', (0, -.8, 0), (.05, .4), 'Z', 70.), 18, U5, egik=.62)
    kanat(k, [(0, .38, .222), (0, .31, .335), (0, .25, .365)], [(0, .02, .218), (0, .09, .262), (0, .22, .350)], [.010, .008, .003], D, n=6, U=U5); kanat(k, [(0, -.02, .215), (0, -.13, .320), (0, -.225, .385)], [(0, -.16, .185), (0, -.19, .275), (0, -.238, .378)], [.012, .008, .002], S, n=6, U=U5); kanat(k, [(0, -.08, -.215), (0, -.18, -.320), (0, -.275, -.385)], [(0, -.21, -.180), (0, -.24, -.270), (0, -.288, -.378)], [.012, .008, .002], S, n=6, U=U5)
    for i in range(8):
        y = -.29 - i * .060
        for sg in (-1, 1): z = G.t(y) if sg > 0 else G.b(y); kanat(k, [(0, y + .016, z - sg * .012), (0, y - .030, z + sg * .030)], [(0, y - .024, z - sg * .014), (0, y - .042, z + sg * .026)], [.005, .0015], S, n=1)
    for s in (-1, 1):
        kanat(k, ayna([(.158, .46, -.02), (.255, .33, -.035), (.325, .17, -.048), (.340, .09, -.052)], s), ayna([(.155, .34, -.045), (.225, .23, -.048), (.300, .13, -.052), (.333, .08, -.053)], s), [.012, .009, .005, .002], D, (.3 * s, 0, 1), 7, U5); kanat(k, ayna([(.06, .38, -.235), (.10, .26, -.330)], s), ayna([(.04, .27, -.235), (.09, .23, -.325)], s), [.008, .002], D, n=3); kanat(k, ayna([(.016, -.66, 0), (.056, -.76, 0), (.020, -.86, 0)], s), ayna([(.0, -.66, 0), (.0, -.76, 0), (.0, -.86, 0)], s), [.004, .009, .003], D, (0, 0, 1), 5)
    ikigoz(k, G, .83, .022, .033, (1, .18, .04), .66, B, 14, 4, '#b8b49c', '#5a5c58', rb=.56); agizyarik(k, G, .990, -.016, .845, -.060, plain('#161c22', .4), .0055, 5)
def kilic(k):   # kılıç balığı: yassı uzun gaga, iri göz, karın yüzgeci yok
    def ds(m, c, x, y, z): c = m.mix(c, hx('#2a2a2c'), ss(m, y, .52, .66)); return m.mix(c, hx('#8f7c66'), carp(m, ss(m, m.noise(3.5, 5, .7), .5, .75), .4))
    G = Govde([(1., 0, .012, .012), (.985, .009, .016, .008), (.80, .020, .023, .003), (.62, .029, .034, -.009), (.52, .043, .056, -.036), (.42, .074, .100, -.092), (.24, .108, .152, -.150), (-.02, .120, .172, -.170), (-.32, .092, .130, -.128), (-.58, .050, .070, -.068), (-.76, .022, .030, -.028), (-.84, .015, .02, -.02)]); B = derib('#2b2f38', '#7a7a78', '#c9c4ba', ((-1, .0), (.3, -.01), (.5, -.03), (1, -.08)), 70., .06, .03, .14, ds, .34, .35, (.32, -.01, .16, .15), .15, .1); G.kur(k, B, 26, 18)
    D = yuzmat('#33363e', '#1d1f26', (0, .1, .1), (.1, .4), 'Y', 80.); hilal(k, -.78, .022, -1., .320, .300, -.862, .013, yuzmat('#22252c', '#30343c', (0, -.78, 0), (.05, .36), 'Z', 70.), 18, U5, egik=.62)
    kanat(k, [(0, .28, .135), (0, .20, .260), (0, .115, .340), (0, .05, .365)], [(0, .02, .150), (0, .08, .205), (0, .065, .290), (0, .028, .355)], [.011, .008, .004, .0015], D, n=9, U=U5); kanat(k, [(0, -.56, .068), (0, -.615, .108)], [(0, -.64, .048), (0, -.65, .096)], [.005, .0015], D, n=2); kanat(k, [(0, -.28, -.125), (0, -.36, -.205), (0, -.42, -.240)], [(0, -.42, -.090), (0, -.415, -.155), (0, -.44, -.232)], [.008, .005, .002], D, n=5, U=U5); kanat(k, [(0, -.58, -.064), (0, -.625, -.098)], [(0, -.65, -.045), (0, -.655, -.088)], [.004, .0015], D, n=2)
    for s in (-1, 1): kanat(k, ayna([(.094, .20, -.085), (.175, .10, -.125), (.245, -.06, -.155), (.255, -.10, -.158)], s), ayna([(.090, .10, -.095), (.150, .02, -.125), (.225, -.09, -.153), (.250, -.11, -.158)], s), [.010, .007, .003, .0015], D, (.3 * s, 0, 1), 7, U5); kanat(k, ayna([(.014, -.64, 0), (.056, -.74, 0), (.018, -.83, 0)], s), ayna([(.0, -.64, 0), (.0, -.74, 0), (.0, -.83, 0)], s), [.004, .009, .003], D, (0, 0, 1), 5)
    ikigoz(k, G, .445, .020, .034, (1, .16, .04), .62, B, 14, 4, '#5c7488', '#26303a', rb=.62); agizyarik(k, G, .565, -.026, .385, -.046, plain('#1c1a1c', .4), .0045, 5)
def balonderi(sis):   # uzun dikenli balon balığı: kum rengi, kahverengi eyer lekeler, küçük kara benekler
    def ds(m, c, x, y, z):
        w = carp(m, nz0(m, 6, 5, .7), .12); g = .55 if sis else 1.; c = m.mix(c, hx('#8a6a42'), carp(m, ss(m, m.noise(6, 5, .7), .45, .65), ss(m, z, -.05, .05), .6)); q = None
        for p, o, e in (((0, .42, .34), (.45, 1.2, .8), .20), ((.30, .16, .20), (.9, 1.2, .8), .15), ((0, -.18, .30), (.5, 1.1, .8), .18), ((.22, .62, .06), (.8, 1.9, .55), .13)): p = (p[0] / g * .9, p[1], p[2] / g) if sis else p; a = ss(m, top(m, uzak(m, p, tuple(i * (.62 if sis else 1) for i in o), True), w), e + .015, e - .015); q = a if q is None else enb(m, q, a)
        c = m.mix(c, hx('#3f2814'), carp(m, q, .88)); return m.mix(c, hx('#1c130c'), carp(m, ss(m, m.voro(11. if not sis else 8., rnd=1), .15, .11), ss(m, z, -.12, .0), .85))
    return derib('#a8875a', '#c9ad7c', '#ece6d8', ((-1, -.05), (1, -.09)), 60., .0, .04, .35, ds, .40, 0, (.55, -.05, .06, .13), 0., .12, kapak=0.)
def balonyuz(k, G, y, z, r, d, S, yb, zb, w):   # iri göz, gaga ağız
    ikigoz(k, G, y, z, r, d, .55, S, 16, 4, '#c8a85a', '#5f6f4a', rb=.50); L = etma('#b98f74', '#8a5f4a', 20.); k.tube([(w * math.cos(a), yb - .4 * w * abs(math.cos(a)), zb + .52 * w * math.sin(a)) for a in [2 * PI * i / 10 for i in range(10)]], w * .24, L, 5, 1, closed=True); T = disma()
    for s in (-1, 1): k.ball(w * .8, (0, yb - w * .45, zb + s * w * .19), T, (.95, .75, .24), 1)
def balonyuzgec(k, x, y, z, g=1., yk=.14):
    F = lambda p, i='Y': yuzmat('#c9a870', '#b8945a', p, (.08, .30), i, 56.)
    for s in (-1, 1): kanat(k, ayna([(x, y, z + .07), (x + .10 * g, y - .02, z + .125), (x + .18 * g, y - .09, z + .10), (x + .20 * g, y - .15, z + .03)], s), ayna([(x, y - .08, z - .07), (x + .07 * g, y - .16, z - .10), (x + .14 * g, y - .19, z - .075), (x + .19 * g, y - .17, z - .01)], s), [.012, .010, .006, .003], F((s * x, y, z), 'F'), (.5 * s, .8, .4), 6, U5)
    kanat(k, [(0, -.68, -yk * .5), (0, -.78, -yk * .9), (0, -.92, -yk), (0, -1., -yk * .55)], [(0, -.68, yk * .5), (0, -.78, yk * .9), (0, -.92, yk), (0, -1., yk * .55)], [.018, .012, .007, .003], F((0, -.62, 0), 'Z'), n=6, U=U5); return F
def dikenma(): m = M('diken'); x = m.noise(20, 4); return m.done(m.mix(hx('#efe3c6'), hx('#b79a68'), x), .35, 0, m.bump(x, .2, .004), coat=.3)
def balon(k):
    G = Govde([(.965, 0, -.01, -.01), (.950, .062, .052, -.066), (.88, .145, .150, -.150), (.66, .238, .248, -.246), (.32, .246, .268, -.300), (-.02, .210, .240, -.275), (-.32, .140, .180, -.185), (-.56, .072, .108, -.100), (-.76, .032, .070, -.068)], 2.25); S = balonderi(False); G.kur(k, S, 20, 20); balonyuz(k, G, .70, .110, .070, (1, .32, .14), S, .975, -.012, .062); F = balonyuzgec(k, .235, .30, -.02)
    kanat(k, [(0, -.30, .175), (0, -.40, .305), (0, -.52, .315)], [(0, -.46, .125), (0, -.52, .21), (0, -.56, .28)], [.012, .008, .003], F((0, -.35, .12)), n=5, U=U5); kanat(k, [(0, -.36, -.165), (0, -.45, -.275), (0, -.55, -.285)], [(0, -.50, -.115), (0, -.55, -.19), (0, -.58, -.25)], [.011, .008, .003], F((0, -.4, -.11)), n=5, U=U5); r = random.Random(4); T = dikenma()
    for i in range(120):   # geriye yatık dikenler
        q = i / 120; y = .60 - 1.05 * q + r.uniform(-.02, .02); a = i * 2.39996; p = G.kes(y, a)
        if abs(p.x) > .20 and -.13 < p.z < .10 and .08 < y < .36 or y > .48 and abs(p.x) > .13 and p.z > .0: continue
        d = Vector((p.x / .25, -1.7, (p.z - G.c(y)) / .27)).normalized(); k.lathe([(.0075, -.012), (.006, .03), (0, .085 * (1 - .4 * q))], 3, p, yonel(d), T)
def balon_sis(k):
    G = Govde([(.965, 0, -.01, -.01), (.955, .070, .060, -.080), (.905, .205, .195, -.215), (.76, .430, .420, -.460), (.46, .625, .625, -.685), (.10, .680, .690, -.755), (-.24, .575, .590, -.640), (-.50, .340, .360, -.385), (-.66, .125, .150, -.140), (-.78, .040, .078, -.074)], 2.1); S = balonderi(True); G.kur(k, S, 20, 22); balonyuz(k, G, .755, .215, .082, (.85, .60, .22), S, .972, -.012, .080); F = balonyuzgec(k, .655, .14, -.02, .95, .14)
    kanat(k, [(0, -.38, .50), (0, -.48, .63), (0, -.60, .64)], [(0, -.54, .30), (0, -.61, .42), (0, -.65, .56)], [.013, .009, .003], F((0, -.44, .42)), n=5, U=U5); kanat(k, [(0, -.42, -.50), (0, -.52, -.62), (0, -.62, -.62)], [(0, -.56, -.30), (0, -.63, -.42), (0, -.67, -.55)], [.012, .008, .003], F((0, -.46, -.42)), n=5, U=U5); T = dikenma(); n = 165
    for i in range(n):   # altın açıyla dizilen dikik dikenler
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; y = .06 + z * .80; p = G.kes(y, a); d = Vector((p.x / .68 ** 2, (y - .1) / .74 ** 2, (p.z - G.c(y)) / .72 ** 2)).normalized()
        if y > .84 or y < -.58 or (y > .60 and .05 < p.z < .36 and abs(p.x) > .2) or (abs(p.x) > .57 and abs(p.z) < .12 and -.05 < y < .25): continue
        k.lathe([(.0145, -.02), (.0095, .06), (0, .165)], 4, p, yonel(d), T)
FP = [(.80, 0, .10, .10), (.785, .10, .175, .005), (.72, .19, .270, -.115), (.56, .290, .370, -.300), (.32, .350, .440, -.430), (.04, .345, .445, -.455), (-.24, .270, .375, -.375), (-.48, .165, .245, -.240), (-.66, .085, .140, -.130), (-.78, .045, .11, -.10)]
def fenergovde(): return Agizli(FP, [(.80, .10), (.70, .075), (.52, .0), (.38, -.075), FENER_MENTESE, (-1, 0)], FENER_MENTESE[0], .80, None, 2.1)
def fenerderi():   # derin su derisi: kadife karası kahve, kırışık, siğilli
    m = M('fener'); n = m.noise(4, 7, .7); w = m.noise(9, 6, .7, m.co((1, .5, 1.6)), 1.2); v = m.voro(26, rnd=1); c = m.mix(hx('#241a18'), hx('#5a4238'), ss(m, top(m, n, carp(m, eksi(m, w, .5), .5)), .32, .72)); c = m.mix(c, hx('#7d6252'), carp(m, ss(m, v, .22, .08), .5)); c = m.mix(c, hx('#120d0e'), carp(m, ss(m, w, .45, .32), .6))
    return m.done(c, top(m, .38, carp(m, n, .25)), 0, m.bump(m.noise(110, 3), .15, .003, m.bump(ss(m, v, .30, .06), .5, .010, m.bump(w, .8, .030))), coat=.25)
def fener(k):
    G = fenergovde(); D = fenerderi(); I = agizici(FENER_MENTESE[0], .30, '#6e4a48', '#120708'); T = disma(); G.ust(k, D, (0, 14, 12), 24, 14); G.tavan(k, I, 10, 8, .09, 1, .16); G.torba(k, I, .30, a1=.74, n=8, m=8); G.dudakcizgi(k, etma('#4a3430', '#241817'), .010, 12); r = random.Random(6); G.disler(k, [.745, .71, .665, .61, .55, .48, .41], .028, .095, T, -1, .84, .9, .45, .35, r)
    F = lambda p, rr, i='Y': yuzmat('#4a3630', '#2c1f1e', p, rr, i, 34., koyu=.6); kanat(k, [(0, -.64, -.10), (0, -.76, -.17), (0, -.91, -.20), (0, -1., -.11)], [(0, -.64, .10), (0, -.76, .18), (0, -.91, .21), (0, -1., .12)], [.022, .015, .009, .003], F((0, -.6, 0), (.1, .40), 'Z'), n=6, U=U5); kanat(k, [(0, -.26, .33), (0, -.36, .49), (0, -.50, .51), (0, -.60, .40)], [(0, -.44, .24), (0, -.50, .30), (0, -.57, .32), (0, -.61, .32)], [.014, .011, .007, .003], F((0, -.38, .25), (.08, .27)), n=5, U=U5); kanat(k, [(0, -.36, -.30), (0, -.46, -.42), (0, -.57, -.41)], [(0, -.50, -.21), (0, -.55, -.28), (0, -.60, -.34)], [.012, .009, .003], F((0, -.42, -.2), (.05, .24)), n=4, U=U5)
    for s in (-1, 1): kanat(k, ayna([(.315, .0, -.06), (.41, -.04, .0), (.47, -.13, -.01), (.48, -.20, -.06)], s), ayna([(.300, -.12, -.17), (.37, -.21, -.19), (.43, -.25, -.16), (.47, -.24, -.10)], s), [.016, .012, .008, .003], F((s * .30, -.05, -.12), (.08, .26), 'F'), (.6 * s, .7, .5), 6, U5)
    ikigoz(k, G, .545, .235, .042, (1, .55, .35), .60, D, 14, 4, '#5f6a68', '#20282a', rb=.58); k.tube([(0, .38, .40), (0, .40, .50), (0, .50, .61), (0, .72, .655), (0, .87, .60), (0, .925, .53)], [.028, .016, .011, .010, .009, .012], D, 7, 3)
    m = M('fenerisik'); u = top(m, uzak(m, (0, .945, .475)), carp(m, nz0(m, 24, 4), .02)); c = m.mix(hx('#c8f5e6'), hx('#2fa8a8'), ss(m, u, .035, .060)); k.ball(.056, (0, .943, .480), m.done(c, .18, 0, m.bump(m.noise(40, 3), .2, .004), emit=1.8, coat=.6), (1, 1, 1.18), 2); k.lathe([(.040, -.02), (.038, .008), (.018, .035)], 9, (0, .938, .525), (.25, 0, 0), D)
    for a in (-1, 0, 1): k.tube([(a * .015, .955, .43), (a * .03, .975, .39), (a * .042, .970, .345)], [.007, .005, .002], etma('#7ec8c0', '#3f7a78'), 4, 1)
def fener_cene(k):
    G = fenergovde(); G.cene(k, fenerderi(), agizici(FENER_MENTESE[0], .25, '#6e4a48', '#1c0c0d'), 13, 18, .12, .16); G.dudakcizgi(k, etma('#4a3430', '#241817'), .009, 12, (), .985); r = random.Random(9); G.disler(k, [.788, .762, .72, .665, .60, .53, .46], .026, .110, disma(), 1, 1.0, .9, .45, .12, r, 0.); k.lathe([(0, -.012), (.6, -.010), (1., 0), (.92, .012), (.5, .018), (0, .013)], 14, (0, .50, -.115), (.42, 0, 0), etma('#7a5450', '#472c2a'), scale=(.13, .19, 1.6))
def memeli(m, c, n, s=9., rr=.30, cz=.5):   # yunus ve balina derisi: pulsuz, kauçuk gibi düz, ince çizikli
    q = cizik(m, 3.4, (1, .3, 1), .56); c = m.mix(c, hx('#b4bcc0'), carp(m, q, cz)); return m.done(c, top(m, rr, carp(m, m.noise(s, 5, .7), .16)), 0, m.bump(q, -.25, .003, m.bump(m.noise(60, 4, .7), .10, .003, m.bump(n, .18, .010))), coat=.35)
def yunusderi():
    m = M('yunus'); x, y, z = xyz(m); n = m.noise(3.5, 6, .65); w = carp(m, eksi(m, n, .5), .09); L = egri(m, y, [(-1, -.03), (-.4, -.07), (0, -.115), (.4, -.115), (.65, -.075), (.8, -.062), (1, -.056)]); d = top(m, eksi(m, z, L), w)
    c = m.mix(hx('#d3cdc8'), hx('#8b949b'), ss(m, d, -.03, .035)); c = m.mix(c, hx('#4d5760'), ss(m, top(m, d, carp(m, sinus(m, y, 5.5, .6), .03)), .10, .24)); c = m.mix(c, hx('#394149'), carp(m, ss(m, z, .13, .20), .8)); c = m.mix(c, hx('#434c55'), carp(m, ss(m, mut(m, top(m, z, carp(m, eksi(m, y, .60), -.10), .0)), .030, .010), ss(m, y, .60, .64), ss(m, y, .82, .74), .35)); c = ton(m, c, m.noise(8, 6, .7), .86, .28); return memeli(m, c, n)
def yunus(k):   # şişe burunlu yunus
    G = Govde([(1., 0, -.050, -.050), (.985, .024, -.030, -.075), (.92, .036, -.018, -.088), (.84, .047, -.002, -.102), (.795, .062, .030, -.112), (.74, .092, .098, -.126), (.62, .132, .158, -.152), (.36, .174, .204, -.196), (.04, .180, .208, -.204), (-.26, .134, .164, -.156), (-.54, .070, .104, -.088), (-.76, .030, .060, -.044), (-.88, .018, .024, -.018)]); B = yunusderi(); G.kur(k, B, 26, 20)
    def yz():
        m = M('yunusyuz'); n = m.noise(5, 6, .7); return memeli(m, m.mix(hx('#565f67'), hx('#343b42'), ss(m, n, .3, .7)), n)
    D = yz(); kanat(k, [(0, .10, .190), (0, .01, .285), (0, -.085, .350), (0, -.15, .362)], [(0, -.16, .172), (0, -.125, .235), (0, -.135, .310), (0, -.168, .354)], [.018, .014, .008, .003], D, n=9, U=U5); hilal(k, -.82, .026, -1., .275, .275, -.945, .016, D, 16, U5, True, .3)
    for s in (-1, 1): kanat(k, ayna([(.140, .44, -.110), (.235, .37, -.150), (.320, .24, -.180), (.350, .16, -.190)], s), ayna([(.130, .29, -.115), (.205, .22, -.152), (.295, .16, -.180), (.342, .14, -.190)], s), [.018, .013, .007, .003], D, (0, 0, 1), 8, U5)
    ikigoz(k, G, .640, -.004, .017, (1, .18, .02), .60, B, 14, 4, '#3a2c22', '#1a1410', rb=.55, met=0.); N = plain('#2b3036', .45); Q = ((.690, -.058), (.72, -.074), (.78, -.078), (.86, -.062), (.94, -.056), (.98, -.053)); k.tube([(-G.x(y, z) - .0005, y, z) for y, z in Q] + [(0, .9995, -.050)] + [(G.x(y, z) + .0005, y, z) for y, z in Q[::-1]], [.0015] + [.0036] * 11 + [.0015], N, 5, 3); k.lathe([(0, -.006), (.020, -.003), (.022, -.001), (.016, .0008), (.010, -.001), (0, -.002)], 12, (0, .56, G.t(.56)), (0, 0, 0), N, scale=(1, .55, 1))
def balinaderi():
    m = M('balina'); x, y, z = xyz(m); n = m.noise(3, 7, .7); d = top(m, eksi(m, z, egri(m, y, [(-1, -.08), (-.3, -.13), (.2, -.16), (.6, -.14), (1, -.07)])), carp(m, eksi(m, n, .5), .20), carp(m, nz0(m, 18, 5, .7), .05)); c = m.mix(hx('#b9bab4'), hx('#30373d'), ss(m, d, -.02, .03)); c = ton(m, c, m.noise(9, 6, .75), .72, .56); c = m.mix(c, hx('#5a666c'), carp(m, ss(m, m.noise(5, 6, .75), .52, .7), .5))
    bar = carp(m, ss(m, m.voro(26, rnd=1), .26, .16), ss(m, m.noise(4.5, 3), .56, .64), ss(m, y, .0, .4)); c = m.mix(c, hx('#cfccbf'), carp(m, bar, .85))   # kaya midyeleri
    a = m.math('ARCTAN2', x, eksi(m, .10, z)); w = yari(m, sinus(m, top(m, a, carp(m, nz0(m, 3, 3), .05)), 46.)); bl = carp(m, ss(m, top(m, z, carp(m, y, .02)), -.055, -.085), ss(m, y, -.08, .05), ss(m, y, .97, .90)); c = m.mix(c, m.hsv(c, .5, 1., .30), carp(m, ss(m, w, .32, .06), bl, .85)); q = cizik(m, 3., (1, .5, 1), .54); c = m.mix(c, hx('#a4acae'), carp(m, q, .6))
    return m.done(c, top(m, .36, carp(m, n, .2), carp(m, bar, .25)), 0, m.bump(m.noise(50, 4, .7), .12, .004, m.bump(carp(m, w, bl), .9, .014, m.bump(bar, .8, .008, m.bump(n, .25, .012)))), coat=.25)
def balina(k):   # kambur balina
    G = Govde([(1., 0, -.03, -.03), (.985, .050, .000, -.072), (.92, .095, .036, -.130), (.76, .148, .080, -.196), (.50, .186, .130, -.232), (.20, .196, .168, -.226), (-.10, .164, .162, -.178), (-.40, .104, .124, -.112), (-.66, .054, .078, -.060), (-.84, .026, .038, -.028), (-.88, .02, .028, -.022)], 2.15); B = balinaderi(); G.kur(k, B, 26, 22)
    def yz(ak):
        m = M('balinayuz'); n = m.noise(5, 7, .7); c = m.mix(hx('#2b3238'), hx('#4a545b'), ss(m, n, .35, .7)); a = m.mix(hx('#c9cac4'), hx('#8e9496'), ss(m, m.noise(12, 6, .7), .4, .7)); c = m.mix(a, c, enb(m, ss(m, m.normal('Z'), -.2, .15), ss(m, n, .60, .66))); x = ss(m, m.voro(24, rnd=1), .24, .14); x = carp(m, x, ss(m, m.noise(5, 3), .54, .6)); return memeli(m, m.mix(c, hx('#cfccbf'), carp(m, x, .8)), top(m, n, x), 9., .34)
    D = yz(0); hilal(k, -.80, .03, -1., .335, .335, -.935, .016, D, 18, U5, True, .3); kanat(k, [(0, -.20, .145), (0, -.28, .195), (0, -.35, .215)], [(0, -.44, .105), (0, -.40, .155), (0, -.375, .205)], [.020, .013, .004], D, n=5, U=U5)
    yum = lambda i: .012 * (-1) ** i   # ön kenardaki yumrular
    O = [(.165, .40), (.25, .385), (.34, .345), (.43, .285), (.52, .205), (.60, .115), (.665, .020), (.690, -.04)]; A = [(.155, .23), (.24, .225), (.33, .205), (.42, .155), (.50, .085), (.575, .015), (.645, -.040), (.683, -.055)]
    for s in (-1, 1): kanat(k, ayna([(x, y + (yum(i) if 0 < i < 7 else 0), -.135 - x * .10) for i, (x, y) in enumerate(O)], s), ayna([(x, y, -.135 - x * .10) for x, y in A], s), [.022, .020, .018, .015, .012, .009, .006, .002], D, (0, 0, 1), 14, U5)
    ikigoz(k, G, .615, -.052, .015, (1, .15, .02), .55, B, 10, 3, '#2c241e', '#120e0c', met=0.); N = plain('#14181b', .45); Q = ((.590, -.090), (.64, -.092), (.74, -.066), (.86, -.044), (.95, -.034)); k.tube([(-G.x(y, z) - .0005, y, z) for y, z in Q] + [(0, .9995, -.030)] + [(G.x(y, z) + .0005, y, z) for y, z in Q[::-1]], [.0015] + [.0050] * 9 + [.0015], N, 5, 2); Y = plain('#3c444a', .5); r = random.Random(2)
    for i in range(26):   # başın üstündeki kıllı yumrular
        s = (-1, 0, 1)[i % 3]; y = .95 - .33 * (i // 3) / 8 + r.uniform(-.01, .01); a = PI / 2 - s * (.95 + r.uniform(-.1, .1)); p = G.kes(y, a); k.ball(.0095 + r.uniform(0, .004), p, Y, (1, 1.15, .8), 0)
    for s in (-1, 1): k.ball(.020, (s * .015, .46, G.t(.46) - .004), N, (.45, 1.5, .5), 1)

CANLI = dict(kopek=(2048, kopek, 13000), kopek_cene=(512, kopek_cene, 3000), hamsi=(256, hamsi, 320), palyaco=(512, palyaco, 1350), cerrah=(512, cerrah, 1350), kelebek=(512, kelebek, 1350), papagan=(512, papagan, 1350), orkinos=(1024, orkinos, 3000), kilic=(1024, kilic, 2600),
    balon=(512, balon, 2800), balon_sis=(1024, balon_sis, 3700), fener=(1024, fener, 3750), fener_cene=(512, fener_cene, 1400), yunus=(1024, yunus, 3000), balina=(1024, balina, 3400))
CANLI = {a: (*q, .012 if a.startswith('kopek') else .016 if q[0] >= 1024 or 'fener' in a else .022) for a, q in CANLI.items()}   # pişirme payı: ince diş, dudak ve yüzgeç birbirine bulaşmasın
