"""Deniz canlıları 2: yeşil deniz kaplumbağası, benekli kartal vatozu, ahtapot, ay ve pusula denizanası, yengeç, denizatı, denizyıldızı, deniz kestanesi, gümüş martı, ak pelikan ve yenmeyecek çöpler. Baş +Y, yukarı +Z.
Yüzeyler numpy ile tek parça kurulur (F(U,V) -> nokta); desen yüksek ağın köşe rengine, ince deri/tüy ayrıntısı kabartmaya gider ve dokuya pişer."""
from lib import *
from malzeme import *
from lib import _h

# ---------------------------------------------------------------- kurucular
r_ = lambda h: np.array(hx(h)) if isinstance(h, str) else np.asarray(h, float)
def kar(a, b, t): t = np.clip(np.asarray(t, float), 0, 1)[..., None]; return r_(a) * (1 - t) + r_(b) * t   # iki rengi karıştır
def cr(P, t):   # Catmull-Rom: P (n, c) satırları, t 0..1
    P = np.asarray(P, float); n = len(P); x = np.clip(t, 0, 1) * (n - 1); i = np.clip(np.floor(x).astype(int), 0, n - 2); f = (x - i)[..., None]; g = lambda j: P[np.clip(j, 0, n - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - 3 * c + d - a) * f ** 3)
def birim(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def gov(S, e=1.):   # y boyunca gövde; satır: (y, yarı en, üst, alt, merkez z)
    def F(U, V):
        q = cr(S, V); a = 2 * np.pi * U; c, s = np.cos(a), np.sin(a); c, s = np.sign(c) * abs(c) ** e, np.sign(s) * abs(s) ** e
        return np.stack([np.maximum(q[..., 1], 0) * c, q[..., 0], q[..., 4] + np.maximum(np.where(s > 0, q[..., 2], q[..., 3]), 0) * s], -1)
    return F
def boru(P, R, yan=(1, 0, 0), q=(1, 1)):   # yol boyunca, yassılığı ayarlı kesit
    R = np.asarray(R, float)[:, None]
    def F(U, V):
        C = cr(P, V); h = 1e-3; t = birim(cr(P, np.minimum(V + h, 1)) - cr(P, np.maximum(V - h, 0))); y = np.broadcast_to(np.asarray(yan, float), t.shape); y = birim(y - t * (t * y).sum(-1, keepdims=True)); n = np.cross(y, t); a = 2 * np.pi * U; r = np.maximum(cr(R, V), 0)
        return C + r * (y * (np.cos(a) * q[0])[..., None] + n * (np.sin(a) * q[1])[..., None])
    return F
def kan(K, up=(0, 0, 1)):   # kanat, yüzgeç; satır: (ön kenar xyz, arka kenar xyz, kalınlık)
    def F(U, V):
        q = cr(K, V); a = 2 * np.pi * U; c = ((1 + np.cos(a)) / 2)[..., None]; return q[..., 3:6] * (1 - c) + q[..., :3] * c + np.asarray(up, float) * (.5 * np.maximum(q[..., 6:7], .002) * np.sin(a)[..., None] * (.35 + .75 * np.sqrt(c)))
    return F
def ay(F, s): return lambda U, V: F(U, V) * np.array([s, 1, 1])
def yuz(k, F, nu, nv, mt, renk=None, kab=None, H=(200, 260), mas=None):
    """halka halka kapalı yüzey. renk(P, U, V) doğrusal rgb, mas(P, U, V) malzemeye ikinci maske, kab(P, U, V) yalnız ince ağda dışa kabartma"""
    if k.hi: nu, nv = H
    U, V = np.meshgrid(np.arange(nu) / nu, np.linspace(0, 1, nv + 1)); P = F(U, V); c = np.broadcast_to(renk(P, U, V), P.shape) if renk and k.hi else None; w = mas(P, U, V) if mas and k.hi else None
    if kab and k.hi:
        N = birim(np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), np.gradient(P, axis=0))); N *= 1 if (N * (P - P.mean(1, keepdims=True))).sum() > 0 else -1; P = P + N * np.asarray(kab(P, U, V))[..., None]
    j, i = np.meshgrid(np.arange(nv), np.arange(nu), indexing='ij'); g = lambda a, b: (a * nu + b % nu).ravel(); f = np.stack([g(j, i), g(j, i + 1), g(j + 1, i + 1), g(j + 1, i)], 1).tolist() + [tuple(range(nu))[::-1], tuple(nv * nu + q for q in range(nu))]
    me = bpy.data.meshes.new('y'); me.from_pydata(P.reshape(-1, 3).tolist(), [], f)
    for ad, d in (('Col', c), ('Mas', None if w is None else np.repeat(np.broadcast_to(w, U.shape)[..., None], 3, -1))):
        if d is not None: boya(me, d, ad)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(me); bm.free(); o = k.add(me, None, mt)
    bm = bmesh.new(); bm.from_mesh(o.data); ters = bm.calc_volume(signed=True) < 0; bm.free()
    if ters: o.data.flip_normals()   # Blender'ın yön düzeltmesi basık kapalı yüzeyde (kaplumbağa kabuğu) ters dönebiliyor; pişince kara çıkar
    if k.hi: o.data.set_sharp_from_angle(angle=math.pi)
    return o
def boya(me, d, ad='Col'): d = np.asarray(d).reshape(-1, 3); me.color_attributes.new(ad, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([np.clip(d, 0, 1), np.ones((len(d), 1))], -1).astype(np.float32).ravel())
def tasi(k, M_):   # kurulan her şeyi birlikte taşı/ölçekle
    for o in k.obs: o.data.transform(M_)

# ---------------------------------------------------------------- malzeme
def _ince(m, c, oy, kir):   # üç ölçekte ton oynaması: düz renk kalmaz
    n, f = m.noise(3.5, 6, .65), m.noise(34, 5, .7); c = m.hsv(c, .5, m.math('ADD', .88, m.math('MULTIPLY', n, .24)), m.math('ADD', 1 - oy, m.math('ADD', m.math('MULTIPLY', n, oy), m.math('MULTIPLY', f, oy))))
    return (m.mix(c, hx('#3d3a26'), m.math('MULTIPLY', m.ramp(m.math('ADD', m.math('MULTIPLY', n, .7), m.math('MULTIPLY', f, .3)), [(.50, 0.), (.68, 1.)]), kir)) if kir else c), n, f
@mat
def boyali(rough=.42, kab=.3, sik=60., coat=.2, emit=0., oy=.22, kir=0., goz_=0.):   # köşe renginden canlı deri; goz_ gözenek kabartması
    m = M('boyali'); c, n, f = _ince(m, m.vcol(), oy, kir); b = m.bump(m.noise(sik, 5, .65), kab, .012); b = m.bump(f, kab * .7, .02, b)
    if goz_: b = m.bump(m.ramp(m.voro(sik * 1.3), [(.1, 0.), (.6, 1.)]), goz_, .01, b)
    return m.done(c, m.math('ADD', rough - .10, m.math('MULTIPLY', f, .22)), 0, b, coat=coat, emit=emit)
@mat
def pullu(iri=12., ufak=44.):   # kaplumbağa derisi: açık ağ içinde koyu boynuzsu pullar; Mas 1 iri pul, .5 ufak pul, 0 çıplak buruşuk deri
    m = M('pullu'); w = m.co(); w2 = m.n('ShaderNodeVectorMath', operation='ADD'); m.put(w2.inputs[0], w); q = m.n('ShaderNodeVectorMath', operation='SCALE'); m.put(q.inputs[0], m.noise(6, 3, .5, color=True)); q.inputs['Scale'].default_value = .035; m.put(w2.inputs[1], q.outputs[0]); w = w2.outputs[0]
    a = m.vcol('Mas'); E = []; T = []
    for s in (iri, ufak): E.append(m.ramp(m.voro(s, w, 'DISTANCE_TO_EDGE'), [(.018, 0.), (.075, 1.)])); T.append(m.math('MULTIPLY', m.voro(s, w, out='Color'), 1.))
    buyuk = m.ramp(a, [(.60, 0.), (.75, 1.)]); e = m.mix(E[1], E[0], buyuk); t = m.mix(T[1], T[0], buyuk); var = m.ramp(a, [(.10, 0.), (.45, 1.)]); v = m.vcol(); koyu = m.hsv(m.mix(hx('#2c2718'), hx('#5d4a2a'), t), .5, 1., m.math('ADD', .75, m.math('MULTIPLY', m.noise(20, 5, .7), .6)))
    c = m.mix(v, m.mix(m.hsv(v, .5, 1.05, .92), koyu, e), var); c, n, f = _ince(m, c, .2, .25); kr = m.noise(26, 5, .7, m.co((1, .45, 1)), 1.2)
    b = m.bump(m.math('MULTIPLY', e, var), .55, .012); b = m.bump(kr, .45, .014, b); b = m.bump(m.noise(120, 3, .6), .25, .005, b); return m.done(c, m.math('ADD', .36, m.math('MULTIPLY', f, .25)), 0, b, coat=.15)
@mat
def ahtderi():   # ahtapot derisi: koyu oluklarla bölünmüş küçük yamalar, siğiller; Mas pürüz gücü
    m = M('ahtderi'); a = m.vcol('Mas'); c, n, f = _ince(m, m.vcol(), .3, 0); q = m.n('ShaderNodeVectorMath', operation='ADD'); m.put(q.inputs[0], m.co()); r = m.n('ShaderNodeVectorMath', operation='SCALE'); m.put(r.inputs[0], m.noise(14, 3, .6, color=True)); r.inputs['Scale'].default_value = .03; m.put(q.inputs[1], r.outputs[0])
    e = m.ramp(m.voro(58, q.outputs[0], 'DISTANCE_TO_EDGE'), [(.0, 0.), (.22, 1.)]); e2 = m.ramp(m.voro(130, q.outputs[0], 'DISTANCE_TO_EDGE'), [(.01, 0.), (.2, 1.)]); c = m.mix(c, m.hsv(c, .49, 1.15, .42), m.math('MULTIPLY', m.math('SUBTRACT', 1., e), m.math('MULTIPLY', a, .42))); c = m.mix(c, m.hsv(c, .5, .8, 1.7), m.math('MULTIPLY', m.ramp(m.voro(21), [(.10, 1.), (.17, 0.)]), m.math('MULTIPLY', a, .55)))
    b = m.bump(m.math('MULTIPLY', e, a), .55, .010); b = m.bump(m.math('MULTIPLY', e2, a), .4, .006, b); b = m.bump(f, .5, .018, b); return m.done(c, m.math('ADD', .30, m.math('MULTIPLY', f, .22)), 0, b, coat=.25)
@mat
def kabuklu(sik=95., rough=.42):   # yengeç kabuğu: ince taneli, yer yer aşınmış
    m = M('kabuklu'); c, n, f = _ince(m, m.vcol(), .3, .35); g = m.ramp(m.voro(sik), [(.12, 1.), (.45, 0.)]); c = m.mix(c, m.hsv(c, .51, .9, 1.55), m.math('MULTIPLY', g, .45)); b = m.bump(g, .55, .006); b = m.bump(f, .4, .015, b); return m.done(c, m.math('ADD', rough - .12, m.math('MULTIPLY', f, .28)), 0, b, coat=.2)
@mat
def tuylu(ax=1, rough=.72, olc=1.):   # tüy: tüy sapına yakın yönde ince teller
    m = M('tuylu'); sc = [(.10, 1, 1), (1, .10, 1), (1, 1, .10)][ax]; t = m.noise(85 * olc, 4, .7, m.co(sc)); n = m.noise(4, 5, .6); c = m.hsv(m.vcol(), .5, 1., m.math('ADD', .84, m.math('ADD', m.math('MULTIPLY', t, .18), m.math('MULTIPLY', n, .14)))); return m.done(c, m.math('ADD', rough - .08, m.math('MULTIPLY', t, .16)), 0, m.bump(t, .4, .006 / olc))
@mat
def gozm(p, r, d, iris, yatik=False, beb=.45, ak='#1a1410'):   # ıslak doğal göz: bebek, telli iris, koyu halka
    m = M('goz'); D = Vector(d).normalized(); Y = (Vector((0, 0, 1)) - D * D.z).normalized()
    def nok(v): a = m.n('ShaderNodeVectorMath', operation='SUBTRACT'); m.put(a.inputs[0], m.co()); a.inputs[1].default_value = p; b = m.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); m.put(b.inputs[0], a.outputs[0]); b.inputs[1].default_value = tuple(v / r); return b.outputs['Value']
    s = m.math('SQRT', m.math('SUBTRACT', 1.0001, m.math('MULTIPLY', nok(D), nok(D)), clamp=True)); c = m.mix(m.hsv(hx(iris), .5, 1., m.math('ADD', .55, m.math('MULTIPLY', m.noise(1.2 / r, 4, .7), .9))), hx(ak), m.ramp(s, [(.70, 0.), (.80, 1.)]))
    bb = m.math('MAXIMUM', m.math('DIVIDE', m.math('ABSOLUTE', nok(Y)), .20), m.math('DIVIDE', s, .62)) if yatik else m.math('DIVIDE', s, beb); return m.done(m.mix(hx('#050506'), c, m.ramp(m.math('MULTIPLY', bb, .5), [(.46, 0.), (.54, 1.)])), .06, 0, None, coat=1.)
def goz2(k, p, r, d, iris, kapak, yatik=False, beb=.45, ak='#1a1410', kal=.24, olc=1.):
    """doğal göz: tek küre + göz kapağı halkası; ışıltısı pürüzsüz yüzeyden gelir"""
    v = Vector(d).normalized(); k.lathe([(r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in (115, 85, 55, 27, 0)], 10, p, v.to_track_quat('Z', 'Y').to_euler(), gozm(tuple(c * olc for c in p), r * olc, tuple(d), iris, yatik, beb, ak))
    if kapak: y = (Vector((0, 0, 1)) - v * v.z).normalized(); x = y.cross(v); q = Vector(p) + v * r * .30; k.tube([tuple(q + x * math.cos(a) * r * 1.06 + y * math.sin(a) * r * .92 + v * r * .10 * abs(math.sin(a))) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], r * kal, kapak, 5, 1, closed=True)

def benek(P, sik, r, jit=.9, tohum=0, ek=(0, 1)): d = cells(P[..., ek[0]] * sik + 31.7, P[..., ek[1]] * sik + 17.3, tohum, jit); return smooth(r, r * .72, d[0] + .16 * (d[2] - .5)), d
def hb(U, su, y, ok=4, seed=0): t = smooth(.80, 1., U); return fbm(U * su + 50, y, ok, seed) * (1 - t) + fbm((U - 1) * su + 50, y, ok, seed) * t   # halka boyunca dikişsiz gürültü
def cizik(d, w): return smooth(w, w * .45, np.abs(d))   # ince çizgi maskesi

# ---------------------------------------------------------------- yüzenler (boy 2: y -1..1)
def kaplumbaga(k):   # yeşil deniz kaplumbağası
    KM, DM = boyali(.46, .4, 80, .12, 0., .3, .5), pullu(15., 46.); PL = np.array([(0, .47), (0, .22), (0, -.05), (0, -.32), (0, -.56)] + [(s * x, y) for s in (-1, 1) for x, y in ((.29, .36), (.345, .09), (.325, -.20), (.215, -.46))])
    def plaka(P, U, V):
        x = P[..., 0] + .014 * (vnoise(P[..., 1] * 7, P[..., 0] * 7, 11) - .5); y = P[..., 1] + .03 * (vnoise(P[..., 0] * 6, P[..., 1] * 6, 12) - .5); s = np.sin(2 * np.pi * U); D = np.stack([np.hypot((x - a) * (1.02 if a else 1.18), y - b) for a, b in PL], -1); i = D.argmin(-1); E = np.sort(D, -1); ic = E[..., 1] - E[..., 0]; kn = (s - .33) * .30; m = np.abs((V * 12.5 % 1) - .5); return s, i, np.where(kn > 0, np.minimum(ic, kn), np.where(s > .02, np.minimum(-kn, (.5 - m) * .11), .05)), E[..., 0], kn
    def rk(P, U, V):
        s, i, b, d0, kn = plaka(P, U, V); q = PL[i]; a = np.arctan2(P[..., 1] - q[..., 1] + .06, P[..., 0] - q[..., 0]); isin = .30 * vnoise(a * 4 + i * 9.1, d0 * 5, 3) + .38 * vnoise(a * 13 + i * 5.3, d0 * 7, 8) + .32 * vnoise(a * 34 + i * 3.7, d0 * 14, 13) + .10 * (vnoise(P[..., 0] * 40, P[..., 1] * 40, 14) - .5); n = fbm(P[..., 0] * 5, P[..., 1] * 5, 5, 6)
        c = kar('#2a2418', '#5e4d2f', smooth(.36, .54, isin)); c = kar(c, '#93794a', smooth(.54, .70, isin) * .8); c = np.where((kn < 0)[..., None], kar('#4a3c22', '#8a7446', smooth(.35, .7, vnoise(P[..., 0] * 13, P[..., 1] * 13, 5))), c); c = kar(c, '#4a5236', smooth(.46, .66, n) * .5); c = kar(c, '#7d745c', smooth(.60, .72, fbm(P[..., 0] * 12, P[..., 1] * 12, 4, 21)) * .5)
        c = kar(c, '#8f7d50', smooth(.024, .008, b) * .45); c = kar('#1d1810', c, smooth(.0015, .006, b)); alt = kar(kar('#d8c896', '#c0a96c', n), '#8f7c4c', cizik((P[..., 1] * 4.2) % 1 - .5, .022) * .7 + cizik(P[..., 0], .007) * .7); return np.where((s < .02)[..., None], alt, c)
    def kb(P, U, V): s, i, b, d0, kn = plaka(P, U, V); return np.where(s > .02, .0075 * smooth(0, .014, b) + .010 * smooth(.2, 0, d0) * (kn > 0) + .0006 * np.sin(b * 330 + 5 * vnoise(P[..., 0] * 9, P[..., 1] * 9, 17)) * smooth(.012, .03, b) * smooth(.12, .05, b) * (kn > 0) + .008 * (fbm(P[..., 0] * 6, P[..., 1] * 6, 4, 2) - .5), 0)
    G = gov([(.62, 0, 0, 0, .02), (.605, .15, .055, .035, .025), (.53, .34, .135, .07, .025), (.38, .485, .225, .10, .015), (.15, .565, .275, .115, .005), (-.10, .57, .275, .115, 0), (-.34, .49, .225, .10, -.005), (-.56, .325, .14, .065, -.015), (-.72, .15, .06, .03, -.025), (-.80, 0, 0, 0, -.03)])
    def kf(U, V): P = G(U, V); s = np.sin(2 * np.pi * U); w = np.exp(-((s - .08) / .17) ** 2); P[..., 0] *= 1 + .06 * w; P[..., 2] -= .02 * w; P[..., 2] += .012 * np.exp(-(P[..., 0] / .05) ** 2) * (s > 0) * np.sin(np.pi * V); return P
    yuz(k, kf, 28, 16, KM, rk, kb, (560, 560)); KREM = '#d6cca0'
    def bas(P, U, V): y, z = P[..., 1], P[..., 2]; g = np.clip((.985 - y) / .20, 0, 1.3); c = kar('#c2b98a', KREM, smooth(.02, -.04, z)); c = kar(c, '#a89866', smooth(.935, .965, y) * .8); ag = .022 + .030 * g ** 1.6 - .03 * smooth(.03, .0, 1 - y); return kar(c, '#17130c', cizik(z - ag, .0048) * smooth(.79, .82, y))
    def bm_(P, U, V): y, z = P[..., 1], P[..., 2]; g = np.clip((.985 - y) / .20, 0, 1.3); return np.where(y > .60, 1., .5) * smooth(.0, .03, z - .015 - .03 * g ** 1.6 * smooth(.76, .82, y)) * smooth(.965, .93, y) + .5 * smooth(-.075, -.03, z) * (y < .74) * (z < .05)
    yuz(k, gov([(1.0, 0, 0, 0, .030), (.992, .026, .030, .030, .032), (.955, .064, .066, .056, .040), (.89, .100, .098, .076, .046), (.80, .116, .108, .084, .046), (.71, .104, .092, .080, .038), (.61, .098, .078, .080, .022), (.50, .13, .085, .085, .010), (.38, .14, .06, .07, .01)], .94), 16, 12, DM, bas, lambda P, U, V: .006 * (fbm(P[..., 1] * 16, P[..., 0] * 5 + P[..., 2] * 5, 3, 4) - .5) * smooth(.72, .62, P[..., 1]) * 2, (360, 420), bm_)
    dy = lambda P, U, V: kar('#c6bc8c', KREM, smooth(.1, -.2, np.sin(2 * np.pi * U))); dm = lambda P, U, V: np.where(np.sin(2 * np.pi * U) > -.15, np.where(np.cos(2 * np.pi * U) > -.55, 1., .5) * smooth(.30, .46, np.abs(P[..., 0]) + .3 * (P[..., 1] < 0)), .8 * smooth(.55, .85, np.cos(2 * np.pi * U)) + .5 * smooth(.6, 1.1, np.abs(P[..., 0])))
    for s in (-1, 1):
        goz2(k, (s * .087, .868, .073), .029, (s * 1., .32, .18), '#3a2a18', kapakm('#8a7d58'), beb=.62, kal=.30)
        yuz(k, ay(kan([(.28, .50, -.01, .28, .24, -.01, .13), (.46, .555, -.005, .48, .255, -.005, .105), (.66, .555, .0, .68, .235, .0, .080), (.88, .48, .0, .88, .175, .0, .058), (1.08, .345, .0, 1.05, .085, .0, .042), (1.25, .165, .0, 1.20, -.01, .0, .028), (1.36, .0, .0, 1.33, -.075, .0, .016), (1.39, -.075, .0, 1.38, -.095, .0, .005)]), s), 10, 12, DM, dy, H=(260, 420), mas=dm)
        yuz(k, ay(kan([(.30, -.50, -.03, .14, -.60, -.03, .09), (.43, -.60, -.03, .20, -.73, -.03, .06), (.53, -.74, -.03, .27, -.85, -.03, .042), (.54, -.88, -.03, .33, -.95, -.03, .026), (.47, -.985, -.03, .39, -1.0, -.03, .008)]), s), 8, 6, DM, dy, H=(180, 220), mas=lambda P, U, V: np.where(np.sin(2 * np.pi * U) > -.15, .9, .5) * smooth(.12, .24, np.abs(P[..., 0])))
    yuz(k, boru([(0, -.68, -.04), (0, -.80, -.05), (0, -.90, -.055)], [.05, .030, .004]), 6, 3, DM, dy, H=(60, 60), mas=lambda P, U, V: .5 + 0 * U)
@mat
def kapakm(col, rough=.45): m = M('kapak'); c, n, f = _ince(m, hx(col), .3, .2); return m.done(c, rough, 0, m.bump(f, .5, .006), coat=.3)

def vatoz(k):   # benekli kartal vatozu
    D = boyali(.34, .22, 110, .4, 0., .26, 0., .12); W = 1.18; K = np.array([(0, .72, .0, .245), (.12, .705, .0, .225), (.24, .645, .015, .16), (.40, .555, .075, .10), (.56, .455, .130, .066), (.72, .325, .142, .046), (.86, .175, .065, .030), (.94, .055, -.015, .018), (.985, -.035, -.075, .010), (1., -.075, -.09, .004)])
    def F(U, V):
        x = (V * 2 - 1); a = np.abs(x); t = np.interp(a, K[:, 0], np.linspace(0, 1, len(K))); q = cr(K[:, 1:], t); c = (1 + np.cos(2 * np.pi * U)) / 2; s = np.sin(2 * np.pi * U)
        return np.stack([x * W, q[..., 1] + (q[..., 0] - q[..., 1]) * c, q[..., 2] * .5 * s * np.where(s > 0, 1.08, .75) * (.42 + .78 * np.sqrt(c) * (1 - .25 * c))], -1)
    def sirt(P):
        x, y = P[..., 0] + .035 * vnoise(P[..., 0] * 8, P[..., 1] * 8, 31) + .012 * vnoise(P[..., 0] * 26, P[..., 1] * 26, 33), P[..., 1] + .035 * vnoise(P[..., 0] * 8, P[..., 1] * 8, 32) + .012 * vnoise(P[..., 0] * 26, P[..., 1] * 26, 34); d = cells(x * 13.5 + 31.7, y * 13.5 + 17.3, 2, .75); R = .17 + .19 * (d[2] * 7.3 % 1); h = d[2] > .66; b = np.where(h, smooth(R + .10, R + .02, d[0]) * smooth(R * .40, R * .80, d[0]) * .85, smooth(R * .95, R * .60, d[0])) * smooth(.93, .80, y)
        c = kar('#25282b', '#413c35', smooth(.3, .7, fbm(x * 4, y * 4, 4, 1))); c = kar(c, '#4d4a42', smooth(.5, .75, fbm(x * 14, y * 14, 4, 5)) * .5); return kar(c, '#d9d8cc', b * (.72 + .28 * vnoise(x * 40, y * 40, 6)))
    alt_ = lambda P: kar(kar('#e4e1d6', '#cfcac0', fbm(P[..., 0] * 6, P[..., 1] * 6, 4, 3)), '#5d5a58', smooth(.80, 1.12, np.abs(P[..., 0])) * .8)
    def rk(P, U, V):
        s = np.sin(2 * np.pi * U); al = alt_(P); xa, y = np.abs(P[..., 0]), P[..., 1]
        for j in range(5): al = kar(al, '#6a5a55', cizik(y - .50 + .055 * j + .25 * (xa - .15) ** 2, .006) * smooth(.045, .035, np.abs(xa - .17 + .008 * j)))   # solungaç yarıkları
        return np.where((s > -.06)[..., None], sirt(P), al)
    yuz(k, F, 14, 30, D, rk, lambda P, U, V: .006 * (fbm(P[..., 0] * 9, P[..., 1] * 5, 4, 8) - .5) + .0028 * np.sin(P[..., 0] * 46 + 3 * P[..., 1]) * smooth(.25, .5, np.abs(P[..., 0])), H=(420, 860))
    def bas(P, U, V):
        y, z, x = P[..., 1], P[..., 2], np.abs(P[..., 0]); c = kar(alt_(P), kar(sirt(P), '#33312f', smooth(.70, .82, y) * .8), smooth(-.018, .002, z + .01 * vnoise(y * 20, x * 20, 4))); c = kar(c, '#0c0b0b', smooth(1., .55, np.hypot((y - .665) / .040, (z - .062) / .018)) * (x > .06)); return kar(c, '#3a2a28', cizik(y - .80 - .12 * x, .008) * (z < 0) * smooth(.085, .07, x))
    yuz(k, gov([(1., 0, 0, 0, -.018), (.988, .055, .018, .016, -.018), (.94, .088, .034, .030, -.015), (.88, .106, .062, .050, -.006), (.80, .122, .108, .075, .004), (.70, .134, .126, .088, .006), (.55, .132, .116, .085, .003), (.36, .11, .10, .07, .0), (.16, .06, .045, .035, 0)]), 16, 10, D, bas, H=(360, 420))
    for s in (-1, 1):
        goz2(k, (s * .108, .775, .050), .024, (s * 1, .15, .10), '#4a4436', kapakm('#35322f'), beb=.55)
        yuz(k, ay(kan([(.10, .08, 0, .0, .05, 0, .05), (.165, .0, 0, .03, -.04, 0, .035), (.175, -.10, 0, .07, -.115, 0, .02), (.14, -.165, 0, .11, -.17, 0, .006)]), s), 6, 4, D, rk, H=(120, 120))
    yuz(k, boru([(0, .16, 0), (0, .0, .0), (0, -.17, .0), (0, -.38, .0), (0, -.60, .0), (0, -.80, .0), (0, -1.0, .0)], [.050, .032, .020, .015, .011, .008, .003]), 6, 18, D, lambda P, U, V: kar('#242325', '#4a4844', vnoise(P[..., 1] * 30, U * 4, 3) * smooth(.2, -.4, P[..., 1])), H=(60, 420))
    yuz(k, kan([(0, .06, .012, 0, -.05, .012, .024), (0, .01, .055, 0, -.075, .055, .016), (0, -.04, .078, 0, -.085, .078, .005)], (1, 0, 0)), 6, 3, D, lambda P, U, V: r_('#2a2a2c'), H=(60, 60)); k.lathe([(.009, 0), (.007, .07), (0, .16)], 5, (0, -.06, .018), (1.42, 0, 0), kapakm('#b8b09a'))

def ahtapot(k):   # adi ahtapot; vantuzlar yalnız ince ağda, dokuya pişer
    D = ahtderi()
    def ten(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; n = fbm(x * 3.2 + z * 2.1 + 5, y * 3.2 - z * 1.7, 5, 2); m = fbm(x * 9 + z * 7, y * 9 + z * 3 + 4, 4, 9); c = kar('#5e2f1f', '#9a5a38', smooth(.36, .60, n)); c = kar(c, '#b5876a', smooth(.50, .66, m) * .7); c = kar(c, '#3d1f18', smooth(.44, .30, m) * .6); return kar(c, '#d8c3a6', smooth(.54, .72, .6 * fbm(x * 5 + z * 4 + 9, y * 5 + 2, 3, 15) + .4 * fbm(x * 22 + z * 15, y * 22, 3, 16)) * .6)
    def bas(P, U, V): x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; c = ten(P); return kar(c, '#c9a88c', smooth(-.06, -.24, z) * .7)
    def sig(P, U, V): d = cells(P[..., 0] * 9 + P[..., 2] * 3, P[..., 1] * 9, 5, .9); e = cells(P[..., 0] * 22 + P[..., 2] * 8, P[..., 1] * 22, 6, .9); return (.016 * smooth(.32, .0, d[0]) * (d[2] > .55) + .006 * smooth(.4, .1, e[0])) * smooth(-.16, .05, P[..., 2]) + .02 * (fbm(P[..., 0] * 5 + P[..., 2] * 4, P[..., 1] * 5, 3, 3) - .5)
    KQ = np.array([.74, .70, .74]); KY = np.array([0, .30, 0]); kucuk = lambda F: (lambda U, V: F(U, V) * KQ + KY)   # başı küçült, kollara yer aç
    G = gov([(1.0, 0, 0, 0, .05), (.985, .085, .07, .08, .048), (.93, .180, .150, .175, .040), (.82, .255, .215, .255, .022), (.68, .275, .235, .285, .005), (.54, .245, .21, .255, .0), (.42, .185, .165, .19, .005), (.33, .165, .170, .155, .01), (.24, .175, .180, .150, .01), (.14, .185, .160, .155, 0), (.02, .175, .145, .15, 0), (-.10, .12, .10, .11, 0), (-.18, 0, 0, 0, 0)])
    yuz(k, kucuk(G), 20, 15, D, bas, sig, (460, 480), lambda P, U, V: .55 + .45 * smooth(-.2, .05, P[..., 2]))
    for s in (-1, 1):
        yuz(k, (lambda U, V, s=s, g=kucuk(gov([(.395, 0, 0, 0, .125), (.38, .035, .04, .04, .13), (.33, .068, .072, .06, .138), (.26, .070, .072, .06, .138), (.20, .035, .04, .04, .13), (.18, 0, 0, 0, .12)])): g(U, V) + np.array([s * .088, 0, 0])), 9, 6, D, bas, sig, (140, 140), lambda P, U, V: 1. + 0 * U)
        goz2(k, (s * .116, .505, .113), .033, (s * 1., .10, .22), '#c9a24a', kapakm('#7a4630'), True, ak='#3a2418', kal=.30); yuz(k, kucuk(boru([(s * .10, .40, -.12), (s * .165, .34, -.10), (s * .195, .27, -.095), (s * .20, .22, -.10)], [.03, .040, .032, .026], (0, 0, 1))), 7, 3, D, bas, H=(80, 60)) if s > 0 else None   # sifon
    for i in range(8):
        a = (i + .5) * math.pi / 4; e = np.array([math.cos(a), 0, math.sin(a)]); y = np.array([0, 1., 0]); t = np.cross(e, y); L = [1., .93, .97, .90, .95, 1., .92, .96][i]; fz = i * 1.9; w = [.03, .045, .035, .05, .04, .03, .05, .035][i]
        ys = [.40, .24, .08, -.10, -.28, -.46, -.63, -.78, -.91, -1.]; rs = [.060, .105, .145, .185, .225, .265, .300, .325, .335, .330]; R = [.066, .072, .067, .059, .050, .041, .032, .023, .014, .004]
        Q = [e * q * 1.12 + y * (.40 + (v - .40) * L) + (t * math.sin(j * .95 + fz) + e * .6 * math.cos(j * 1.1 + fz)) * w * 1.5 * min(1, j / 4) for j, (q, v) in enumerate(zip(rs, ys))]; Q = [np.array([p[0], p[1], p[2] * .84]) for p in Q]; F = boru(Q, R, t); ic = lambda U: smooth(-.35, -.75, np.sin(2 * np.pi * U))
        yuz(k, F, 8, 20, D, lambda P, U, V: kar(kar(ten(P), '#cfb096', ic(U) * .9), '#3d1f18', .35 * cizik((V * 26 + .3 * np.sin(U * 6.28 * 2)) % 1 - .5, .13) * smooth(-.1, .5, np.sin(2 * np.pi * U))), lambda P, U, V: sig(P + [0, 0, .3], U, V) * .55 * smooth(-.2, .4, np.sin(2 * np.pi * U)) * (1 - V), (110, 560), lambda P, U, V: 1 - ic(U))
        if k.hi:   # iki sıra vantuz: açık renkli çanak, ortası çukur
            vs = [.09]
            while vs[-1] < .955: vs.append(vs[-1] + max(.009, float(cr(np.array(R)[:, None], np.array([vs[-1]]))[0, 0]) * .33))
            for v in vs:
                r = float(cr(np.array(R)[:, None], np.array([v]))[0, 0]); q = r * .30
                for g in (-1, 1): p = F(np.array([.75 + g * .068]), np.array([v + (.006 if g > 0 else 0)]))[0]; m_ = Vector(p - cr(Q, np.array([v]))[0]).normalized(); k.hi = False; k.lathe([(q * .8, -q * .3), (q, q * .22), (q * .92, q * .42), (q * .62, q * .34), (q * .40, q * .02), (0, -q * .05)], 14, Vector(p), m_.to_track_quat('Z', 'Y').to_euler(), vantuz()); k.hi = True
@mat
def vantuz(): m = M('vantuz'); c = m.mix(hx('#dccab2'), hx('#a8745c'), m.ramp(m.ao(.012), [(.3, 1.), (.8, 0.)])); return m.done(c, .3, 0, m.bump(m.noise(120, 3), .2, .003), coat=.5)

# ---------------------------------------------------------------- dikey duranlar (z -1..1)
def _can(k, S, mt, rk, seg, nv, dilim=0, dal=.0, H=(560, 320), kab=None):   # çan: dış yüz + içeri dönen kenar; S (yarıçap, z)
    def F(U, V): q = cr(S, V); a = 2 * np.pi * U; e = smooth(.3, .55, V) * smooth(.98, .7, V); w = 1 + dal * np.cos(a * dilim) * e; r = q[..., 0].clip(0) * w; return np.stack([r * np.cos(a), r * np.sin(a), q[..., 1] + dal * .6 * np.sin(a * 3 + .7) * e], -1)
    yuz(k, F, seg, nv, mt, rk, kab, H)
def _firfir(k, J, a, zu, za, r0, r1, g0, g1, renk, n=15, dal=.05):   # fırfırlı ağız kolu
    e = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-e[1], e[0], 0]); KK = []
    for j in range(n): f = j / (n - 1); w = g0 * (1 - f) + g1 * f; w *= .75 + .35 * math.sin(j * 2.3 + a * 5); c = e * (r0 * (1 - f) + r1 * f + .025 * math.sin(f * 7 + a)) + t * .035 * math.sin(f * 5 + a * 3) + np.array([0, 0, zu + (za - zu) * f]); g = dal * (-1) ** j * (.35 + f * .5) * (1 - f * .4); KK.append((*(c + e * w + t * g), *(c - e * w * .4 - t * g * .5), .034 * (1 - f * .7)))
    yuz(k, kan(KK, t), 6, int(n * 1.5), J, renk, lambda P, U, V: .012 * np.sin(V * 150 + 9 * np.cos(2 * np.pi * U)) * np.cos(np.pi * U) ** 4 + .008 * (hb(U, 14, V * 60, 1, 3) - .5), H=(120, 520))
def denizanasi(k):   # ay denizanası: süt mavisi çan, dört nal biçimli üreme halkası, ince saçak
    J = boyali(.16, .12, 16, .9, .30, .12); S = [(0, 1.), (.20, .985), (.40, .925), (.58, .815), (.72, .665), (.80, .51), (.825, .40), (.80, .36), (.72, .40), (.60, .54), (.42, .66), (.20, .73), (0, .75)]
    def rk(P, U, V):
        r = np.hypot(P[..., 0], P[..., 1]); th = 2 * np.pi * U; d_ = V > .56; c = kar('#c3d6e4', '#8fb0ca', smooth(.05, .45, V)); c = kar(c, '#a9a6cf', smooth(.35, .52, V) * .5); q = np.abs((U * 32 + .5 * (hb(U, 60, V * 6, 2, 21) - .5)) % 1 - .5); c = kar(c, '#e9f3fa', cizik(q, .10) * smooth(.12, .3, V) * .55); q2 = np.abs((U * 96 + .9 * (hb(U, 110, V * 14, 2, 22) - .5)) % 1 - .5); c = kar(c, '#dceaf5', cizik(q2, .16) * smooth(.28, .42, V) * .45); c = kar(c, '#f4f8fb', smooth(.47, .52, V) * smooth(.60, .55, V) * .8)
        g = 1e3 + 0 * r
        for j in range(4):   # nal: merkeze açık halka
            b = j * np.pi / 2 + .4; X, Y = P[..., 0] - .225 * np.cos(b), P[..., 1] - .225 * np.sin(b); al = X * np.cos(b) + Y * np.sin(b); hl = np.abs(np.hypot(al * 1.12, Y * np.cos(b) - X * np.sin(b)) - .118); g = np.minimum(g, hl + .5 * smooth(-.055, -.105, al))
        g = g + .012 * (vnoise(th * 9, r * 40, 5) - .5); c = kar(c, '#9a5f9e', smooth(.040, .018, g) * (V < .5) * .85); c = kar(c, '#e2c4e0', smooth(.052, .042, g) * smooth(.030, .042, g) * (V < .5) * .6); return np.where(d_[..., None], kar('#9dbcd4', '#6f8fb4', smooth(.6, .95, V)), c)
    _can(k, S, J, rk, 32, 15, 8, .025, kab=lambda P, U, V: .006 * np.cos(U * 2 * np.pi * 32) * smooth(.25, .5, V) * (V < .6) + .008 * (hb(U, 12, V * 9, 3, 5) - .5))
    sac = lambda P, U, V: kar('#dfeaf4', '#9fb8d4', V)
    for i in range(44):
        a = i * 2 * math.pi / 44 + .03 * math.sin(i * 7); e = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-e[1], e[0], 0]); L = .24 + .10 * math.sin(i * 4.7) + .05 * math.sin(i * 1.3); Q = [e * (.802 - .05 * f * math.sin(i * 1.7 + 2)) + t * .03 * math.sin(f * 5 + i) + np.array([0, 0, .42 - L * f]) for f in (0, .35, .7, 1)]; yuz(k, boru(Q, [.0085, .0065, .005, .002], t), 3, 3, J, sac, H=(8, 40))
    for i in range(4): _firfir(k, J, i * math.pi / 2 + .4, .74, -1. + .10 * (i % 3), .09, .15, .10, .022, lambda P, U, V: kar(kar('#d3dfec', '#a9b4d8', V), '#f6f9fc', smooth(.80, 1, np.abs(np.cos(2 * np.pi * U))) * .8), 17)
def denizanasi2(k):   # pusula denizanası: kahverengi V ışınlar, uzun kıvrımlı kollar
    J = boyali(.18, .12, 16, .9, .26, .14); S = [(0, 1.), (.17, .985), (.33, .93), (.465, .83), (.555, .69), (.60, .53), (.61, .41), (.585, .36), (.52, .39), (.45, .53), (.33, .67), (.16, .74), (0, .755)]
    def rk(P, U, V):
        m = np.abs((U * 16) % 1 - .5) * 2; c = kar('#ecd9b4', '#d9b582', smooth(.05, .45, V)); n = hb(U, 40, V * 12, 4, 3); ac = .10 + .75 * smooth(.16, .50, V); vv = smooth(.16, .06, np.abs((1 - m) - ac * .8 + .10 * (n - .5))) * smooth(.15, .21, V) * smooth(.50, .47, V); c = kar(c, '#7a3f1c', vv * .85); c = kar(c, '#7a3f1c', smooth(.045, .02, np.abs(V - .085 + .01 * (n - .5))) * .7); c = kar(c, '#a8683a', smooth(.48, .72, hb(U, 60, V * 30, 4, 8)) * .35 * (V < .5)); c = kar(c, '#5e2c16', smooth(.43, .49, V + .05 * (n - .5)) * smooth(.57, .53, V) * smooth(.15, .85, m) * .85); return np.where((V > .57)[..., None], kar('#d9b07a', '#9a6238', smooth(.6, .95, V)), c)
    _can(k, S, J, rk, 32, 15, 16, .028, kab=lambda P, U, V: .006 * np.cos(U * 2 * np.pi * 16) * smooth(.2, .45, V) * (V < .56) + .008 * (hb(U, 10, V * 9, 3, 5) - .5))
    for i in range(12):
        a = (i + .5) * math.pi / 6; e = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-e[1], e[0], 0]); L = (1., .78, .9, .70, .96, .84)[i % 6]; zs = [.40, .18, -.04, -.26, -.48, -.70, -.87, -1.]; Q = [e * (.575 - .018 * j + .035 * math.sin(j * 1.3 + i * 2.1)) + t * .05 * math.sin(j * 1.15 + i * 1.7) + np.array([0, 0, .40 + (z - .40) * L]) for j, z in enumerate(zs)]; yuz(k, boru(Q, [.014, .010, .009, .008, .008, .007, .005, .002], t), 4, 13, J, lambda P, U, V: kar('#a06a44', '#dcc09c', V), H=(16, 260))
    for i in range(4): _firfir(k, J, i * math.pi / 2 + .2, .74, -.92 + .12 * (i % 3), .07, .14, .11, .028, lambda P, U, V: kar(kar('#f0dcc0', '#d3a578', V), '#fbf1e2', smooth(.80, 1, np.abs(np.cos(2 * np.pi * U))) * .8), 19, .06)

def denizati(k):   # kemik halkalı gövde, tutunan kıvrık kuyruk
    D = boyali(.48, .4, 90, .12, 0., .34, .25, .2); X = (1, 0, 0); p = lambda *q: [(0, y, z) for y, z in q]; N = 40
    def ten(P, U, V): y, z, x = P[..., 1], P[..., 2], np.abs(P[..., 0]); n = fbm(y * 4 + 2, z * 4 + x * 3, 5, 4); c = kar('#7a5424', '#c8953e', smooth(.34, .60, n)); c = kar(c, '#4a3018', smooth(.56, .72, fbm(y * 9 + 5, z * 9 + x * 6, 4, 9)) * .7); return kar(c, '#e9d7a0', smooth(.64, .70, fbm(y * 26, z * 26 + x * 20, 2, 12)) * .7)
    def rk(P, U, V): h = np.abs((V * N) % 1 - .5) * 2; s = np.sin(2 * np.pi * U); c = ten(P, U, V); c = kar(c, '#3a2512', smooth(.35, 0., h) * .45); c = kar(c, '#dcb970', smooth(.75, 1, h) * .45); return kar(c, '#d9bd80', smooth(.4, .9, s) * smooth(.40, .5, V) * smooth(.95, .85, V) * .5)
    def kb(P, U, V): h = np.abs((V * N) % 1 - .5) * 2; r = np.abs(np.cos(U * np.pi * 8)) ** 6; sc = .35 + .65 * smooth(.1, .6, V); return (.013 * h ** 3 + .012 * r + .014 * r * h ** 6 - .006) * sc
    Q = p((.10, -.745), (.165, -.685), (.245, -.72), (.255, -.83), (.16, -.935), (.01, -.95), (-.105, -.83), (-.125, -.63), (-.075, -.40), (.0, -.17), (.05, .05), (.035, .27), (-.03, .46), (-.075, .60), (-.06, .72)); R = [.012, .020, .027, .035, .043, .052, .062, .076, .100, .140, .168, .150, .108, .088, .082]
    yuz(k, boru(Q, R, X, (.74, 1)), 12, 40, D, rk, kb, (260, 1000))
    def bas(P, U, V): y, z, x = P[..., 1], P[..., 2], np.abs(P[..., 0]); c = ten(P, U, V); return kar(c, '#4a3018', cizik((y * 17) % 1 - .5, .13) * smooth(.20, .25, y) * .5)
    yuz(k, boru(p((-.155, .70), (-.145, .72), (-.075, .745), (.02, .755), (.10, .735), (.17, .700), (.27, .665), (.38, .630), (.455, .607), (.475, .601), (.478, .600)), [0, .055, .100, .108, .080, .046, .034, .033, .043, .036, 0], X, (.80, 1)), 12, 15, D, bas, lambda P, U, V: .010 * (fbm(P[..., 1] * 14, P[..., 2] * 14 + np.abs(P[..., 0]) * 8, 3, 3) - .5), H=(260, 420))
    Y = kapakm('#a8803c', .55)
    for y, z, h, a in ((-.105, .83, .13, .45), (-.055, .845, .155, .12), (.0, .845, .11, -.22), (-.135, .77, .08, .95), (.055, .845, .05, -.4)): k.lathe([(.030, -.04), (.017, h * .45), (.020, h * .85), (.006, h)], 6, (0, y, z), (a, 0, 0), Y)
    fin = lambda P, U, V: kar(kar('#b98f4e', '#5a3a1a', cizik((V * 17) % 1 - .5, .16) * .7), '#e6d3a0', smooth(-.6, -1, np.cos(2 * np.pi * U)) * .6); fk = lambda P, U, V: .004 * np.cos(V * 34 * np.pi)
    yuz(k, kan([(0, -.105, .16, 0, -.15, .17, .014), (0, -.115, .09, 0, -.27, .14, .014), (0, -.13, .0, 0, -.32, .03, .014), (0, -.145, -.09, 0, -.30, -.09, .014), (0, -.165, -.17, 0, -.235, -.195, .012), (0, -.18, -.22, 0, -.195, -.23, .006)], X), 6, 9, D, fin, fk, (120, 320))
    for s in (-1, 1): goz2(k, (s * .070, .035, .775), .027, (s * 1, .22, .10), '#b98a3a', kapakm('#a07838'), beb=.6, kal=.22); yuz(k, ay(kan([(.055, -.055, .665, .055, -.055, .585, .012), (.085, -.105, .690, .085, -.105, .580, .012), (.105, -.150, .675, .105, -.145, .600, .006)], (1, .5, 0)), s), 6, 3, D, fin, fk, (60, 100))

# ---------------------------------------------------------------- dipte duranlar (taban z=0, metre)
def yten(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; c = kar('#6e2a18', '#a8502c', smooth(.36, .62, fbm(x * 9 + 3, y * 9 + z * 7, 5, 7))); c = kar(c, '#3f1c14', smooth(.55, .72, fbm(x * 22, y * 22 + z * 18, 4, 3)) * .6); return kar(c, '#d2a070', smooth(.60, .72, fbm(x * 30 + 7, y * 30 + z * 25, 3, 13)) * .5)
def yengec(k):   # çalı/pavurya yengeci: yelpaze kabuk, uçları kara kıskaçlar
    D = kabuklu()
    def F(U, V):
        a = 2 * np.pi * U; c, s = np.cos(a), np.sin(a); on = smooth(-.15, .25, s) * smooth(1.0, .90, s); R = np.stack([.262 * np.sign(c) * np.abs(c) ** .86, np.where(s > 0, .150 * np.abs(s) ** .92, -.165 * np.abs(s) ** 1.05)], -1); d = np.abs((U * 34) % 1 - .5) * 2; R = R * (1 + (.050 * d ** 1.5 - .02) * on)[..., None]; u = np.where(V < .62, V / .62, 1 - (V - .62) / .38 * .999); g = np.where(V < .62, np.sin(u * np.pi / 2), u); ust = .178 + .098 * (1 - np.clip(g, 0, 1) ** 2.4) ** .75; alt = .178 - .075 * (1 - np.clip(u, 0, 1) ** 3) ** .7; return np.concatenate([R * g[..., None], np.where(V < .62, ust, alt)[..., None]], -1)
    def kb(P, U, V): x, y = np.abs(P[..., 0]), P[..., 1]; o = cizik(np.hypot(x - .02, (y + .01) * .9) - .085, .012) * .7 + cizik(y - .02 - .55 * (x - .09), .008) * smooth(.08, .1, x) * .6; return np.where(V < .62, (-.005 * o + .010 * (fbm(P[..., 0] * 9, y * 9, 2, 5) - .5) + .0022 * smooth(.35, .1, cells(P[..., 0] * 44, y * 44, 5)[0])) * smooth(.62, .54, V), .004 * cizik((y * 16) % 1 - .5, .2))
    def rk(P, U, V): c = yten(P); c = kar(c, '#d9b98c', smooth(.175, .150, P[..., 2]) * .85); return kar(c, '#3f1c14', cizik(np.hypot(np.abs(P[..., 0]) - .02, (P[..., 1] + .01) * .9) - .085, .009) * (V < .62) * .5)
    yuz(k, F, 46, 9, D, rk, kb, (690, 300))
    uc = lambda a, b: (lambda P, U, V: kar(yten(P), '#1c1614', smooth(a, b, V))); tn = lambda P, U, V: .0022 * smooth(.4, .1, cells(P[..., 0] * 52 + P[..., 1] * 30, P[..., 2] * 52, 4)[0]) + .004 * (fbm(P[..., 0] * 11, P[..., 2] * 11, 2, 4) - .5)
    for s in (-1, 1):
        q = lambda *a: [(s * x, y, z) for x, y, z in a]; b = 1.08 if s > 0 else .95
        yuz(k, boru(q((.17, .09, .16), (.24, .15, .165), (.30, .20, .19), (.315, .215, .21)), [.036, .040, .044, .030], (0, 0, 1)), 8, 5, D, uc(2, 3), tn, (100, 120)); yuz(k, boru(q((.300, .19, .185), (.315, .215, .20), (.335, .235, .24), (.33, .235, .285), (.325, .23, .30)), [.020, .044, .050, .042, .02], (0, 1, 0)), 8, 5, D, uc(2, 3), tn, (100, 100))
        z = lambda v: .285 + (v - .285) * b
        yuz(k, boru(q((.328, .235, z(.275)), (.328, .235, z(.30)), (.338, .238, z(.355)), (.350, .24, z(.425)), (.345, .24, z(.49)), (.312, .24, z(.548)), (.268, .24, z(.575)), (.252, .24, z(.576))), [.018, .046, .072, .078, .050, .033, .017, .003], (0, 1, 0), (.62, 1)), 10, 12, D, uc(.68, .76), tn, (200, 260))
        yuz(k, boru(q((.315, .24, z(.425)), (.285, .24, z(.435)), (.252, .24, z(.470)), (.236, .24, z(.520)), (.243, .24, z(.562)), (.252, .24, z(.572))), [.028, .033, .030, .022, .012, .002], (0, 1, 0), (.66, 1)), 8, 7, D, uc(.52, .64), tn, (140, 160))
        k.tube([(s * .048, .128, .205), (s * .056, .142, .215), (s * .060, .150, .222)], [.016, .014, .012], kapakm('#8a4428'), 6, 1); goz2(k, (s * .062, .154, .227), .0155, (s * .5, 1, .3), '#1b1512', None, beb=.8); k.tube([(s * .025, .14, .19), (s * .05, .20, .215), (s * .085, .245, .20)], [.005, .003, .001], kapakm('#a8603a'), 4, 2)
        yuz(k, boru(q((.012, .135, .165), (.022, .158, .150), (.024, .155, .120), (.02, .13, .105)), [.02, .024, .022, .012], (1, 0, 0), (1, .5)), 6, 4, D, rk, H=(60, 60))
def yengec_bacak(k):   # x+ yanın dört bacağı
    D = kabuklu()
    for y, a, u in ((.055, .15, .97), (-.01, .04, 1.), (-.07, -.09, .97), (-.115, -.21, .86)): yuz(k, boru([(.18, y, .155), (.225, y + a * .16, .185), (.285 * u, y + a * .42, .228), (.325 * u, y + a * .58, .232), (.345 * u, y + a * .66, .215), (.372 * u, y + a * .78, .165), (.395 * u, y + a * .88, .110), (.405 * u, y + a * .92, .095), (.428 * u, y + a * .97, .045), (.45 * u, y + a, .003)], [.022, .026, .028, .020, .024, .021, .015, .016, .010, .001], (0, 1, 0), (1.15, .8)), 7, 14, D, lambda P, U, V: kar(kar(yten(P), '#d9b98c', (cizik(V - .335, .022) + cizik(V - .76, .02)) * .8), '#2a1a14', smooth(.90, .97, V)), lambda P, U, V: .004 * (fbm(P[..., 0] * 30, P[..., 2] * 30, 3, 4) - .5), (90, 300))

def denizyildizi(k):   # turuncu denizyıldızı: kol ortasında sıra dikenler
    D = boyali(.62, .55, 130, .05, 0., .34, .15, .35)
    def F(U, V):
        i = np.floor(U * 5); d = np.abs((U * 5) % 1 - .5) * 2; R = np.interp(d, [0, .3, .6, .8, .92, 1.], [.082, .094, .125, .180, .250, .300]) * (1 - (1 - np.array([1, .93, .98, 1, .95])[np.round(U * 5).astype(int) % 5]) * smooth(0, .5, d)); u = np.clip(V / .74, 0, 1); al = V > .74; g = np.where(al, 1 - (V - .74) / .26, np.sin(u * np.pi / 2) ** .9); r = R * g; th = 2 * np.pi * U; th = th + .25 * r / .3 * np.array([.3, -.5, .6, -.2, .4])[np.round(U * 5).astype(int) % 5] * smooth(0, .5, d); yks = (.018 + .058 * (1 - np.clip(r / .30, 0, 1)) ** .8); return np.stack([r * np.sin(th), r * np.cos(th), np.where(al, .0 + .006 * g * 0, yks * np.clip(1 - u ** 2.0, 0, 1) ** .62)], -1)
    def oz(P, U): r = np.hypot(P[..., 0], P[..., 1]); a = 2 * np.pi * (U - np.round(U * 5) / 5); return r, r * np.cos(a), np.abs(r * np.sin(a))
    def dug(P, U): r, b, e = oz(P, U); d = cells(P[..., 0] * 62, P[..., 1] * 62, 4, .8); return np.maximum(smooth(.0085, .004, np.hypot((b * 55 % 1 - .5) / 55, e)), smooth(.42, .2, d[0]) * (d[2] > .35) * .75)
    def rk(P, U, V): r, b, e = oz(P, U); c = kar('#b4501e', '#d9823a', smooth(.35, .62, fbm(P[..., 0] * 16, P[..., 1] * 16, 5, 3))); c = kar(c, '#7a2f16', smooth(.05, .0, r) * .4 + smooth(.55, .70, fbm(P[..., 0] * 38, P[..., 1] * 38, 3, 6)) * .5); c = kar(c, '#ead2a8', dug(P, U) * (V < .74) * smooth(.004, .018, P[..., 2]) * .85); return kar(c, '#e0c08e', smooth(.73, .76, V) * .8)
    yuz(k, F, 60, 9, D, rk, lambda P, U, V: .0055 * dug(P, U) * (V < .74) * smooth(.004, .018, P[..., 2]), (1000, 360))
def kirpi_deniz(k):   # mor deniz kestanesi
    D = boyali(.42, .3, 90, .25, 0., .25); yuz(k, lambda U, V: np.stack([.135 * np.sin(V * np.pi) * np.cos(2 * np.pi * U), .135 * np.sin(V * np.pi) * np.sin(2 * np.pi * U), np.maximum(0, .070 + .092 * np.cos(V * np.pi))], -1), 14, 7, D, lambda P, U, V: kar('#2a1826', '#5d3a52', smooth(.45, .2, cells(U * 60, V * 26, 3)[0])), lambda P, U, V: .004 * smooth(.45, .2, cells(U * 60, V * 26, 3)[0]), H=(260, 160))
    v, f, q = [], [], random.Random(4); n = 330; seg = 8 if k.hi else 3; c = []
    for i in range(n):
        z = 1 - (i + .5) / n * 1.42; a = i * 2.39996; h = math.sqrt(max(0, 1 - z * z)); d = Vector((h * math.cos(a), h * math.sin(a), z)); b = Vector((d.x * .125, d.y * .125, .070 + d.z * .085)); u = q.uniform(.095, .130) * (1 if i % 3 else .6); x = d.orthogonal().normalized(); y = d.cross(x); d = (d + Vector((q.uniform(-.2, .2), q.uniform(-.2, .2), q.uniform(.0, .2)))).normalized(); o = len(v); m_ = 6 if k.hi else 1; tn = q.random()
        for j in range(m_):
            t = j / m_; r = .0062 * (1 - t * .8)
            for g in range(seg): w = 2 * math.pi * g / seg; v.append(b + d * u * t + (x * math.cos(w) + y * math.sin(w)) * r); c.append((t, tn))
        v.append(b + d * u); c.append((1., tn))
        for j in range(m_ - 1): f += [(o + j * seg + g, o + j * seg + (g + 1) % seg, o + (j + 1) * seg + (g + 1) % seg, o + (j + 1) * seg + g) for g in range(seg)]
        f += [(o + (m_ - 1) * seg + g, o + (m_ - 1) * seg + (g + 1) % seg, len(v) - 1) for g in range(seg)]
    v = [(p[0], p[1], max(.002, p[2])) for p in v]; me = bpy.data.meshes.new('d'); me.from_pydata(v, [], f); t, tn = np.array(c).T; boya(me, kar(kar(kar('#24142a', '#3d2344', tn), '#6a4470', t * .8), '#a586a0', smooth(.8, 1, t) * .7)); k.add(me, None, D)

# ---------------------------------------------------------------- kuşlar
SIRA = [(.0, 6.5, .30), (.47, 8.5, .5), (.62, 12, .7), (.73, 17, .8), (.83, 24, .9), (.91, 32, .9)]   # (kiremit sırasının ucu, birimde tüy, eğiklik)
def tuyler(x, c, sira=SIRA):
    """kanat tüyleri kiremit gibi: x açıklık, c 1 ön kenar .. 0 arka. Döner: yükseklik, tüy tonu 0..1, uç/kenar açıklığı, sıra no, alt sıranın gölgesi"""
    h = np.zeros(x.shape); t = np.full(x.shape, .5); e = np.zeros(x.shape); n = np.zeros(x.shape, int); g = np.zeros(x.shape)
    for j, (uc, sk, eg) in enumerate(sira):
        q = x * sk + (1 - c) * eg * 1.6 + .2 * j; f = q % 1; i = np.floor(q); r = _h(i, i * 0 + j, 7); son = uc + .035 * (2 * f - 1) ** 2 + .022 * (r - .5) if j else np.full(x.shape, -1.); ic = c > son; ek = np.minimum(1 - f, f * 3)
        g = np.where(ic, 0., np.maximum(g, smooth(son - .035, son, c))); h = np.where(ic, j * .0 + .35 * f + .65 * smooth(0, .05, 1 - f) - .5 * cizik(f - .5, .03) * (j < 2), h - .6 * smooth(son - .02, son, c)); e = np.where(ic, np.maximum(smooth(.09, .02, 1 - f) * .7, smooth(.035, .0, c - son) if j else 0), e); t = np.where(ic, r, t); n = np.where(ic, j, n)
    return h, t, e, n, g
def gtuy(P, U, V, sik=15, en=20):   # gövde tüyü: küçük, yumuşak kiremit
    y = -P[..., 1] * sik; a = U * en; j = np.floor(y); f = y - j; u = (a + (j % 2) * .5) % 1 - .5; son = .55 + .45 * (1 - (2 * np.abs(u)) ** 2); return np.where(f < son, f / np.maximum(son, .3), .15), _h(np.floor(a + (j % 2) * .5), j, 5)
def _tel(k, s, D, a, b, z, w, rk, t=.012, eg=.0, H=(48, 200)):   # tek uçma tüyü: a kökünden b ucuna
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); K = []
    for f, g in ((0, .85), (.35, 1.), (.72, .95), (.92, .62), (1., .10)): p = a + (b - a) * f + n * eg * math.sin(f * math.pi); K.append((*(p + n * w * g * .75), z, *(p - n * w * g * 1.25), z, t * (1 - f * .6)))
    yuz(k, ay(kan(K), s), 6, 4, D, lambda P, U, V: rk(P * [s, 1, 1], U, V), lambda P, U, V: .0025 * cizik((1 + np.cos(2 * np.pi * U)) / 2 - .62, .05) + .0008 * np.sin(V * 260 + 12 * np.cos(2 * np.pi * U)), H)
def _ayak(k, y, z, col, r=1.):   # toplanmış ayak: karnın altında arkaya uzanır
    O = kapakm(col)
    for s in (-1, 1): k.tube([(s * .06, y, z), (s * .06, y - .15, z - .008), (s * .055, y - .30, z + .012)], [.014 * r, .011 * r, .011 * r], O, 5, 1); yuz(k, ay(kan([(.066, y - .28, z + .014, .044, y - .28, z + .014, .018), (.088, y - .37, z + .016, .022, y - .37, z + .016, .012), (.095, y - .45, z + .02, .016, y - .45, z + .02, .005)]), s), 6, 2, O, H=(24, 24))
GRI, AK, KARA = '#8f9aa3', '#e9e8e3', '#1b1b1d'
def _marti_bas_renk(P, y0, z0, U): return kar(AK, '#b9b4a8', smooth(.55, .75, fbm(P[..., 1] * 24, P[..., 2] * 9 + np.abs(P[..., 0]) * 9, 3, 6)) * .35)
def _gaga(k, D, yol_, R, nok):   # sarı gaga, alt çenede kızıl leke
    def rk(P, U, V):
        s = np.sin(2 * np.pi * U); c = kar('#d9a52e', '#e6c45a', vnoise(P[..., 1] * 30, U * 6, 3)); c = kar(c, '#b07c22', smooth(.3, 0, V) * .5); c = kar(c, '#b8371c', smooth(.021, .012, np.hypot(P[..., 1] - nok[0], P[..., 2] - nok[1]))); c = kar(c, '#4a3010', cizik(s + .12, .06) * smooth(.80, .70, V)); return kar(c, '#2a1d10', smooth(1, .6, np.hypot((V - .42) / .10, (s - .35) / .16)))
    yuz(k, boru(yol_, R, q=(.55, 1)), 8, 7, D, rk, lambda P, U, V: -.003 * cizik(np.sin(2 * np.pi * U) + .12, .08) * (V < .8), (140, 200))
def marti(k):   # gümüş martı
    D, G, T = tuylu(1), kapakm('#d9a52e', .35), boyali(.35, .15, 60, .3, 0., .15)
    def gv(P, U, V):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; h, r = gtuy(P, U, V, 25, 36); m = smooth(.045, .085, z + .02 * (h - .5)) * smooth(.46, .38, y + .03 * h) * smooth(-.50, -.42, y); c = kar(kar(AK, '#d3d2cd', r * .30 + .15 * (1 - h)), '#c9c4b8', smooth(-.05, -.2, z) * .3); c = kar(c, '#b0a898', smooth(.58, .74, fbm(P[..., 0] * 14 + z * 9, y * 22, 3, 6)) * .35 * smooth(.35, .55, y)); return kar(c, kar('#87929c', '#a0aab2', r * .7 + .3 * h), m)
    S = [(.865, 0, 0, 0, .075), (.855, .040, .040, .036, .076), (.81, .082, .082, .070, .080), (.735, .105, .104, .092, .080), (.64, .104, .100, .102, .070), (.53, .120, .108, .125, .050), (.38, .170, .135, .165, .025), (.18, .205, .150, .190, .005), (-.06, .195, .140, .175, 0), (-.30, .140, .105, .125, .008), (-.50, .080, .060, .070, .016), (-.66, 0, 0, 0, .02)]
    yuz(k, gov(S), 16, 15, D, gv, lambda P, U, V: .0013 * gtuy(P, U, V, 25, 36)[0] * smooth(.80, .5, P[..., 1]) + .010 * (fbm(P[..., 1] * 5, U * 8, 3, 4) - .5), H=(420, 640))
    _gaga(k, T, [(0, .825, .070), (0, .88, .070), (0, .93, .067), (0, .968, .060), (0, .990, .044), (0, 1.0, .026)], [.044, .037, .034, .030, .017, .002], (.952, .046))
    for s in (-1, 1): goz2(k, (s * .078, .775, .105), .0195, (s * 1, .28, .10), '#d8c878', kapakm('#c98a2c'), beb=.42, ak='#c9b86a', kal=.16)
    X = [.08, .28, .50, .72, .94, 1.14, 1.32, 1.50, 1.64]; ON = [.30, .37, .44, .485, .49, .455, .39, .29, .19]; AR = [-.14, -.17, -.155, -.13, -.11, -.10, -.09, -.05, .02]; TT = [.085, .088, .078, .064, .054, .046, .038, .028, .014]; Z = .055; K = [(x, a, Z, x + .02, b, Z, t) for x, a, b, t in zip(X, ON, AR, TT)]
    def kr(P, U, V):
        x = np.abs(P[..., 0]); c = (1 + np.cos(2 * np.pi * U)) / 2; ust = np.sin(2 * np.pi * U) > -.03; h, t, e, n, g = tuyler(x, c); a = kar('#7f8a94', '#9aa4ac', t * .7 + .3 * h); a = kar(a, '#c3c9cd', e * .55); a = kar(a, '#ecebe6', (n == 0) * smooth(.13, .08, c + .02 * (t - .5)) * smooth(1.5, 1.35, x)); a = kar(a, '#59626b', g * .55); a = kar(a, '#dcdcd8', smooth(.955, .985, c))
        b = kar(kar(AK, '#c6cacb', .5 * t + .5 * (n == 0) * smooth(.45, .2, c)), '#a9adb0', g * .6 + .3 * (1 - h) * (n == 0)); b = kar(b, '#55585c', (n < 2) * smooth(1.46, 1.6, x + .12 * (1 - c)) * smooth(.5, .35, c)); return np.where(ust[..., None], a, b)
    kk = lambda P, U, V: .0045 * tuyler(np.abs(P[..., 0]), (1 + np.cos(2 * np.pi * U)) / 2)[0]
    UC = [((1.38, .04), (1.60, -.22)), ((1.43, .09), (1.74, -.235)), ((1.47, .135), (1.88, -.235)), ((1.51, .17), (2.02, -.215)), ((1.54, .20), (2.14, -.175)), ((1.56, .235), (2.24, -.115))]
    for s in (-1, 1):
        yuz(k, ay(kan(K), s), 10, 18, D, kr, kk, (420, 1100))
        for i, (a, b) in enumerate(UC):
            def rk(P, U, V, i=i): u = np.sin(2 * np.pi * U) > 0; c = kar('#8f9aa3' if i < 5 else KARA, KARA, smooth(.66 - i * .13, .74 - i * .13, V)); c = kar(c, '#eeede8', smooth(.955, .985, V) * (i < 5)); c = kar(c, '#eeede8', smooth(.09, .07, np.abs(V - .83)) * (i > 3)); c = kar(c, '#5a5550', cizik((1 + np.cos(2 * np.pi * U)) / 2 - .62, .03) * .6); return np.where(u[..., None], c, kar(c, '#8f9294', .45))
            _tel(k, s, D, a, b, Z - .012 + i * .004, .088 - i * .008, rk, eg=.035)
    def kuy(P, U, V): f = (P[..., 0] * 24 + .5) % 1; r = _h(np.floor(P[..., 0] * 24 + .5), 0 * U, 3); return kar(kar('#efeee9', '#d5d5d0', r * .6 + .4 * (1 - f)), '#a5a6a4', cizik(f - .02, .05) * smooth(-.55, -.7, P[..., 1]) * .8)
    yuz(k, kan([(.075, -.42, .02, -.075, -.42, .02, .06), (.10, -.58, .02, -.10, -.58, .02, .04), (.145, -.78, .02, -.145, -.78, .02, .022), (.185, -.945, .02, -.185, -.945, .02, .012), (.15, -1.0, .02, -.15, -1.0, .02, .005)]), 12, 5, D, kuy, lambda P, U, V: .005 * ((P[..., 0] * 24 + .5) % 1) * smooth(-.5, -.65, P[..., 1]), H=(400, 260)); _ayak(k, -.26, -.115, '#c79a90')
def marti_yuzen(k):   # suya konmuş gümüş martı: 2 birimlik uzayda kurulur, metreye iner; z=0 su hattı
    D, T = tuylu(1, .72, 3.2), boyali(.35, .15, 190, .3, 0., .15)
    def gv(P, U, V): h, r = gtuy(P, U, V, 24, 40); c = kar(AK, '#cfcec9', r * .3 + .15 * (1 - h)); return kar(c, '#a9a698', smooth(.07, .0, P[..., 2]) * .6)
    yuz(k, gov([(.60, 0, 0, 0, .23), (.585, .085, .08, .10, .23), (.50, .18, .15, .20, .215), (.32, .250, .20, .25, .20), (.08, .275, .215, .26, .20), (-.18, .255, .20, .24, .21), (-.42, .19, .15, .17, .24), (-.62, .11, .08, .09, .28), (-.78, 0, 0, 0, .30)]), 16, 12, D, gv, lambda P, U, V: .0016 * gtuy(P, U, V, 24, 40)[0] * smooth(.04, .16, V) + .012 * (fbm(P[..., 1] * 5, U * 8, 3, 4) - .5), H=(420, 520))
    yuz(k, boru([(0, .28, .24), (0, .40, .37), (0, .475, .50), (0, .53, .605), (0, .62, .668), (0, .72, .662), (0, .775, .650), (0, .785, .648)], [.17, .150, .118, .108, .115, .090, .044, 0], q=(.92, 1)), 14, 13, D, lambda P, U, V: kar(kar(AK, '#d0cfca', .18 * (1 - gtuy(P, U, V, 34, 34)[0])), '#a89f8c', smooth(.56, .72, fbm(P[..., 0] * 22, P[..., 2] * 13 + P[..., 1] * 12, 3, 6)) * .45), lambda P, U, V: .0010 * gtuy(P, U, V, 34, 34)[0], H=(320, 360))
    _gaga(k, T, [(0, .745, .650), (0, .80, .648), (0, .85, .642), (0, .888, .632), (0, .910, .615), (0, .92, .597)], [.044, .037, .034, .030, .017, .002], (.872, .620))
    def kr(P, U, V):
        c = (1 + np.cos(2 * np.pi * U)) / 2; h, t, e, n, g = tuyler(V * 1.9, c * .9 + .08, SR); a = kar('#7f8a94', '#9aa4ac', t * .6 + .4 * h); a = kar(a, '#c3c9cd', e * .6); a = kar(a, '#59626b', g * .5); a = kar(a, '#ecebe6', smooth(.60, .625, V) * smooth(.685, .66, V)); a = kar(a, KARA, smooth(.665, .69, V + .03 * c)); return kar(a, '#eeede8', smooth(.04, .022, np.hypot((V - .80) * 1.9, (c - .45) * .3)) + smooth(.04, .022, np.hypot((V - .915) * 1.9, (c - .5) * .3)))
    SR = [(.0, 5, 1.6), (.40, 7, 1.6), (.58, 10, 1.4), (.72, 14, 1.2), (.84, 20, 1.)]
    for s in (-1, 1):
        goz2(k, (s * .086, .672, .695), .021, (s * 1, .28, .10), '#d8c878', kapakm('#c98a2c'), beb=.42, ak='#c9b86a', kal=.16, olc=.3125)
        yuz(k, boru([(s * .13, .44, .28), (s * .185, .37, .30), (s * .235, .16, .325), (s * .220, -.10, .335), (s * .155, -.36, .345), (s * .075, -.62, .355), (s * .0, -.86, .365), (s * -.035, -1.0, .372)], [0, .09, .150, .152, .118, .062, .034, .003], (0, 0, 1), (1, .36)), 10, 13, D, kr, lambda P, U, V: .0035 * tuyler(V * 1.9, ((1 + np.cos(2 * np.pi * U)) / 2) * .9 + .08, SR)[0], H=(300, 620))
    yuz(k, gov([(.36, 0, 0, 0, .36), (.33, .09, .05, .05, .37), (.12, .17, .075, .06, .385), (-.14, .16, .070, .06, .385), (-.40, .09, .045, .04, .375), (-.56, 0, 0, 0, .37)]), 10, 6, D, lambda P, U, V: kar('#7f8a94', '#9fa9b1', gtuy(P, U, V, 13, 16)[1] * .6 + .4 * gtuy(P, U, V, 13, 16)[0]), lambda P, U, V: .0025 * gtuy(P, U, V, 13, 16)[0], H=(240, 300))
    yuz(k, kan([(.08, -.55, .29, -.08, -.55, .29, .06), (.11, -.74, .30, -.11, -.74, .30, .03), (.11, -.88, .31, -.11, -.88, .31, .008)]), 8, 3, D, lambda P, U, V: r_('#e6e5e0'), H=(80, 80)); tasi(k, Matrix.Scale(.3125, 4))
    for o in k.obs:
        for v in o.data.vertices: v.co.z = max(v.co.z, -.012)
def pelikan(k):   # ak pelikan: tüy beyaz, uçma tüyleri kara, sarı kese
    D, T = tuylu(1), boyali(.42, .3, 60, .25, 0., .22); BY = '#ebe5d8'
    def gv(P, U, V): y, z = P[..., 1], P[..., 2]; h, r = gtuy(P, U, V, 20, 32); c = kar(BY, '#d2c9b8', r * .3 + .18 * (1 - h)); return kar(c, '#d8b26a', smooth(.20, .06, np.hypot(y - .20, z + .13)) * .45)
    yuz(k, gov([(.32, 0, 0, 0, .0), (.30, .095, .085, .095, 0), (.20, .185, .15, .18, -.01), (.02, .245, .18, .225, -.015), (-.20, .235, .17, .215, -.015), (-.44, .165, .125, .15, 0), (-.64, .09, .07, .08, .01), (-.80, 0, 0, 0, .02)]), 16, 12, D, gv, lambda P, U, V: .0017 * gtuy(P, U, V, 20, 32)[0] * smooth(.04, .15, V) + .014 * (fbm(P[..., 1] * 4, U * 7, 3, 4) - .5), H=(420, 520))
    def by(P, U, V): h, r = gtuy(P, U, V, 32, 30); c = kar(BY, '#d8cfbe', .3 * r + .3 * (1 - h)); return kar(c, '#d9a083', smooth(1, .55, np.hypot((P[..., 1] - .468) / .075, (P[..., 2] - .205) / .042)) * .9)
    yuz(k, boru([(0, .02, .02), (0, .14, .05), (0, .23, .115), (0, .285, .185), (0, .365, .215), (0, .455, .200), (0, .525, .185), (0, .53, .184)], [.17, .135, .092, .080, .086, .072, .040, 0], q=(.90, 1)), 14, 13, D, by, lambda P, U, V: .0012 * gtuy(P, U, V, 32, 30)[0] * (P[..., 1] < .4), H=(320, 380))
    def gg(P, U, V): x, y = np.abs(P[..., 0]), P[..., 1]; w = np.interp(-y, [-1., -.45], [.045, .055]); c = kar('#8d98a4', '#c0a58a', fbm(y * 9, x * 30, 4, 3)); c = kar(c, '#d0906e', smooth(.55, .95, x / w) * .8); c = kar(c, '#5b6674', cizik(x - .018, .005) * .7); return kar(c, '#c4562c', smooth(.965, .98, y))
    yuz(k, gov([(1.0, 0, 0, 0, .070), (.992, .020, .010, .030, .078), (.95, .036, .014, .014, .097), (.80, .036, .018, .014, .124), (.64, .040, .026, .018, .152), (.52, .050, .036, .026, .178), (.45, .04, .025, .02, .185)]), 10, 10, T, gg, lambda P, U, V: .004 * smooth(.012, .004, np.abs(P[..., 0])), H=(200, 420))
    def ks(P, U, V): y, z = P[..., 1], P[..., 2]; c = kar('#d99a34', '#e8bd5c', fbm(y * 10, z * 14, 4, 3)); c = kar(c, '#b8643a', smooth(.62, .8, fbm(y * 26 + z * 9, z * 5, 3, 7)) * .55); return kar(c, '#a58a78', smooth(.10, .13, z - (.6 - y) * -.0) * .25)
    yuz(k, gov([(.965, 0, 0, 0, .082), (.94, .024, .006, .012, .088), (.84, .036, .006, .030, .108), (.72, .046, .006, .056, .130), (.60, .054, .006, .085, .150), (.50, .054, .01, .090, .165), (.42, .038, .01, .055, .16), (.36, 0, 0, 0, .15)]), 12, 11, T, ks, lambda P, U, V: .0035 * np.sin((P[..., 1] * 1.2 + P[..., 2] * .8) * 190 + 5 * vnoise(P[..., 1] * 20, P[..., 2] * 20, 3)) * smooth(-.1, -.6, np.sin(2 * np.pi * U)), H=(260, 460))
    for s in (-1, 1): goz2(k, (s * .066, .452, .222), .0165, (s * 1, .25, .12), '#5a2a1c', kapakm('#d6a088'), beb=.5, kal=.2)
    X = [.12, .36, .62, .88, 1.14, 1.38, 1.60, 1.76]; ON = [.20, .31, .385, .415, .395, .325, .215, .12]; AR = [-.36, -.41, -.385, -.35, -.325, -.31, -.25, -.15]; TT = [.11, .11, .095, .078, .062, .05, .036, .016]; Z = .06; K = [(x, a, Z, x, b, Z, t) for x, a, b, t in zip(X, ON, AR, TT)]; SP = [(.0, 6.5, .30), (.50, 8, .4), (.65, 11, .6), (.76, 15, .8), (.86, 22, .9)]
    def kr(P, U, V):
        x = np.abs(P[..., 0]); c = (1 + np.cos(2 * np.pi * U)) / 2; ust = np.sin(2 * np.pi * U) > -.03; h, t, e, n, g = tuyler(x, c, SP); sy = kar(kar('#201e20', '#38343a', t * .7 + .3 * h), '#6a6460', e * .35); a = kar(kar(BY, '#cfc6b5', t * .5 + .4 * (1 - h)), '#f3efe6', e * .4); xq = np.floor(x * 6.5 + (1 - c) * .48) / 6.5; sec = (n == 0) * (xq > .42) + (n == 1) * (np.floor(x * 8 + (1 - c) * .64 + .2) / 8 > 1.2); xq = xq > .1; a = kar(a, '#9a9184', g * .5); a = kar(a, sy, sec); b = kar(kar(BY, '#d0c8b9', t * .5 + .3 * (1 - h)), sy, (n == 0) * xq); return np.where(ust[..., None], a, b)
    UC = [((1.52, -.08), (1.68, -.40)), ((1.58, -.03), (1.84, -.42)), ((1.64, .015), (2.00, -.40)), ((1.68, .055), (2.14, -.32)), ((1.71, .09), (2.24, -.21)), ((1.73, .125), (2.28, -.08))]
    for s in (-1, 1):
        yuz(k, ay(kan(K), s), 10, 17, D, kr, lambda P, U, V: .0050 * tuyler(np.abs(P[..., 0]), (1 + np.cos(2 * np.pi * U)) / 2, SP)[0], (420, 1000))
        for i, (a, b) in enumerate(UC): _tel(k, s, D, a, b, Z - .012 + i * .004, .070 - i * .004, lambda P, U, V: kar(kar('#1d1b1d', '#39353a', V * .6), '#8a8478', cizik((1 + np.cos(2 * np.pi * U)) / 2 - .62, .03) * .6), eg=.03)
    kuy = lambda P, U, V: kar(kar(BY, '#d0c7b6', _h(np.floor(P[..., 0] * 20 + .5), 0 * U, 3) * .7), '#a59c8b', cizik((P[..., 0] * 20 + .5) % 1 - .02, .05) * smooth(-.6, -.75, P[..., 1]) * .8)
    yuz(k, kan([(.09, -.56, .02, -.09, -.56, .02, .07), (.13, -.72, .02, -.13, -.72, .02, .04), (.18, -.88, .02, -.18, -.88, .02, .02), (.165, -.965, .02, -.165, -.965, .02, .01), (.10, -1.0, .02, -.10, -1.0, .02, .004)]), 12, 5, D, kuy, lambda P, U, V: .005 * ((P[..., 0] * 20 + .5) % 1), H=(400, 220)); _ayak(k, -.32, -.145, '#c98a5a', 1.4)

# ---------------------------------------------------------------- çöpler (merkez orijin, ~0,7 m)
def cop_sise(k):   # ezik pet şişe, kapak +Y
    B = boyali(.14, .10, 40, 1., .05, .10)
    S = [(-.35, 0), (-.345, .06), (-.325, .098), (-.29, .108), (-.24, .100), (-.20, .108), (-.15, .108), (-.08, .100), (-.02, .096), (.04, .100), (.09, .108), (.13, .104), (.18, .078), (.225, .046), (.25, .036), (.30, .036), (.302, 0)]
    def F(U, V):
        q = cr(S, V); y, r = q[..., 0], np.maximum(q[..., 1], 0); a = 2 * np.pi * U; e = 1 - .36 * np.exp(-((y - .0) / .07) ** 2) * np.maximum(0, np.cos(a - .5)) ** 2 - .22 * np.exp(-((y + .17) / .05) ** 2) * np.maximum(0, np.cos(a - 3.4)) ** 2 - .15 * np.exp(-((y - .11) / .04) ** 2) * np.maximum(0, np.cos(a - 2.)) ** 2; r = r * e * (1 + .05 * np.sin(5 * a) * smooth(-.30, -.34, y)); return np.stack([r * np.cos(a) + .03 * np.sin((y + .35) * 4.5) - .02, y, r * np.sin(a)], -1)
    et_ = lambda a, y: (y > -.115 + .02 * np.sin(a * 6.28 * 3) + .014 * (hb(a, 14, y * 0, 3, 4) - .5) * 4) & (y < .075 + .006 * np.sin(a * 6.28 * 2 + 1)); kiv = lambda a, y: np.abs(hb(a, 10, y * 13, 4, 7) - .5)
    def rk(P, U, V):
        y = P[..., 1]; a = U; c = kar('#8fb0b8', '#c5d8da', smooth(.35, .7, hb(a, 9, y * 14, 3, 3))); c = kar(c, '#eef6f6', smooth(.016, .002, kiv(a, y)) * .6 + cizik(a - .20, .016) * .5); c = kar(c, '#5f8790', cizik((y * 22) % 1 - .5, .10) * ((y < -.14) | (y > .09)) * (y < .15) * .6); yz = np.abs(y + .02 + .012 * np.sin(a * 12.57))
        L = kar('#a83028', '#c8584a', hb(a, 8, y * 20, 3, 5)); L = kar(L, '#e6e0d2', smooth(.030, .026, yz) * (vnoise(a * 46, 0 * y, 5) > .42)); L = kar(L, '#d8b040', cizik(y - .058, .008)); L = kar(L, '#e4ddd0', smooth(.60, .66, hb(a, 12, y * 22, 4, 15)) * .8); c = np.where(et_(a, y)[..., None], L, c); return kar(c, '#565a34', smooth(.54, .70, hb(a, 7, y * 12, 5, 9)) * .7)
    yuz(k, F, 18, 24, B, rk, lambda P, U, V: .0015 * et_(U, P[..., 1]) - .0016 * smooth(.03, 0, kiv(U, P[..., 1])) - .004 * cizik((P[..., 1] * 22) % 1 - .5, .12) * (P[..., 1] < -.14), H=(420, 620)); C = kapakm('#2f5f9a', .4)
    k.lathe([(.046, 0), (.050, .006), (.050, .046), (.044, .056), (0, .057)], 14, (.018, .293, 0), (-math.pi / 2, 0, 0), C, wob=(lambda a, z: 1 + .025 * math.cos(a * 24)) if k.hi else None); k.lathe([(.040, 0), (.052, .004), (.052, .012), (.040, .014)], 14, (.018, .268, 0), (-math.pi / 2, 0, 0), C)
def cop_poset(k):   # süzülen market poşeti: kulplar yukarı, ağzı açık, kırışık
    B = boyali(.34, .10, 30, .3, .14, .08); S = [(0, -.345), (.10, -.335), (.185, -.27), (.215, -.16), (.21, -.04), (.195, .06), (.20, .125), (.182, .122), (.155, .04), (.13, -.08), (0, -.12)]
    def kv(U, V): a = 2 * np.pi * U; return a, .5 * np.sin(5 * a + 1.3) + .35 * np.sin(9 * a + V * 7) + .25 * np.sin(14 * a - V * 9)
    def F(U, V): q = cr(S, V); a, w = kv(U, V); r = np.maximum(q[..., 0], 0) * (1 + .10 * w * smooth(0, .25, V)); z = q[..., 1]; return np.stack([r * np.cos(a) * 1.02 + .05 * z, r * np.sin(a) * .62 + .03 * np.sin(z * 9), z + .02 * w * smooth(.35, .6, V)], -1)
    kiv = lambda U, V: np.abs(hb(U, 26, V * 11, 4, 7) - .5)
    def rk(P, U, V):
        a, w = kv(U, V); x, z = P[..., 0], P[..., 2]; c = kar('#dfe4e2', '#b3c0c2', smooth(.2, -.8, w)); c = kar(c, '#f5f7f5', smooth(.05, .0, kiv(U, V)) * .7); se = smooth(.40, .46, np.abs((z * 9.5) % 1 - .5) * 2) * (z > -.24) * (z < .055) * (hb(U, 30, V * 30, 3, 8) > .36); c = kar(c, '#a8433c', se * .75); c = kar(c, '#6a6c48', smooth(.55, .75, hb(U, 9, V * 6, 4, 19)) * .45); return np.where((V > .67)[..., None], kar('#b4c0c1', '#6f8186', smooth(.72, 1, V)), c)
    yuz(k, F, 32, 14, B, rk, lambda P, U, V: .005 * smooth(.07, 0, kiv(U, V)) + .004 * np.sin(U * 2 * np.pi * 31 + V * 22 + 3 * np.sin(V * 17)), (640, 420))
    for s in (-1, 1): x0 = s * .110; yuz(k, kan([(x0 + s * a + s * .06 * max(0, g - .1), y, g, x0 + s * b + s * .06 * max(0, d - .1), y, d, .012) for a, b, y, g, d in ((.060, -.020, .058, .03, .03), (.070, .010, .076, .19, .17), (.062, .014, .065, .285, .245), (.045, .012, .0, .345, .290), (.060, .014, -.065, .285, .245), (.070, .010, -.076, .19, .17), (.060, -.020, -.058, .03, .03))], (1, .1, .0)), 6, 16, B, lambda P, U, V: kar('#dfe4e2', '#aebcbf', smooth(.4, .6, hb(U, 6, V * 20, 3, 4))), lambda P, U, V: .004 * np.sin(np.cos(2 * np.pi * U) * 14 + V * 9), H=(80, 260))
def cop_kutu(k):   # ezik teneke kutu, üst +Y
    B = boyali(.28, .10, 70, .4, 0., .14, .25)
    S = [(-.33, 0), (-.325, .10), (-.345, .115), (-.345, .128), (-.31, .158), (-.27, .168), (-.18, .168), (-.09, .168), (0, .168), (.09, .168), (.18, .168), (.26, .168), (.305, .150), (.335, .134), (.345, .128), (.342, .118), (.322, .112), (.32, 0)]
    def F(U, V):
        q = cr(S, V); y, r = q[..., 0], np.maximum(q[..., 1], 0); a = 2 * np.pi * U; ic = np.exp(-((y + .02 + .02 * np.sin(a * 2)) / .085) ** 2); e = 1 - ic * (.32 * np.maximum(0, np.cos(a - .4)) ** 1.5 + .24 * np.maximum(0, np.cos(a - 3.3)) ** 2 + .07 * np.abs(np.sin(a * 3.5))) - .14 * np.exp(-((y - .17) / .05) ** 2) * np.maximum(0, np.cos(a - 2.2)) ** 3; r = r * e; x, z = r * np.cos(a), r * np.sin(a); g = .30 * np.tanh(y / .10); return np.stack([x + .035 * np.cos(y * 5), y * .93 + x * g * .44 * (1 - ic), z], -1)
    kiv = lambda a, y: np.abs(hb(a, 14, y * 11, 3, 7) - .5)
    def rk(P, U, V):
        y = cr(S, V)[..., 0]; a = U; d = kar('#1d6a3c', '#2f8a50', hb(a, 6, y * 8, 4, 2)); dl = .09 * np.sin(a * 6.283 * 2); c = kar(d, '#d8d6cc', cizik(y - dl, .055)); c = kar(c, '#c9a23a', cizik(y - dl - .085, .014)); m_ = kar('#8f979c', '#b9c0c4', hb(a, 20, y * 20, 3, 5)); c = kar(c, m_, smooth(.022, .004, kiv(a, y)) * smooth(.22, .1, np.abs(y)) * .9); c = kar(c, m_, smooth(.66, .69, hb(a, 24, y * 26, 4, 12))); c = kar(c, m_, smooth(.262, .268, np.abs(y))); return kar(c, '#7a4526', smooth(.52, .68, hb(a, 8, y * 9 + 4, 5, 6)) * .75)
    yuz(k, F, 22, 24, B, rk, lambda P, U, V: -.003 * smooth(.030, 0, kiv(U, cr(S, V)[..., 0])) * smooth(.26, .1, np.abs(cr(S, V)[..., 0])), H=(480, 620)); T = kapakm('#a9b0b4', .3)
    k.lathe([(0, 0), (.036, 0), (.036, .004), (0, .005)], 10, (.02, .300, -.055), (-math.pi / 2, 0, 0), plain('#121314', .5), scale=(1, 1.25, 1)); k.tube([(.02 + .030 * math.cos(a), .312, .035 + .042 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .0085, T, 5, 1, closed=True)

CANLI2 = dict(kaplumbaga=(1024, kaplumbaga, 3600, .025), vatoz=(1024, vatoz, 2400, .02), ahtapot=(1024, ahtapot, 4500, .03), denizanasi=(512, denizanasi, 3200, .02), denizanasi2=(512, denizanasi2, 3600, .02), yengec=(512, yengec, 2900, .010), yengec_bacak=(256, yengec_bacak, 800, .008),
    denizati=(512, denizati, 2800, .025), denizyildizi=(512, denizyildizi, 1100, .010), kirpi_deniz=(256, kirpi_deniz, 1100, .006), marti=(1024, marti, 3300, .015), marti_yuzen=(512, marti_yuzen, 2400, .0035), pelikan=(1024, pelikan, 3300, .015), cop_sise=(512, cop_sise, 1100, .010), cop_poset=(512, cop_poset, 1300, .010), cop_kutu=(512, cop_kutu, 1300, .018))
