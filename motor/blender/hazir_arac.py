"""Motorla gelen araçlar (kendi üretimimiz, markasız). assets.py: from hazir_arac import ARACLAR; ASSETS = {..., **ARACLAR}
Gövde: orijin yerde ve araç ortasında, ön +Y (oyunda -Z). Boyası beyaz pişer: { id: 'sedan', tint: [r, g, b, 0] }. Tekerler ayrı varlıktır:
aks +X (dış yüz +X), orijin göbekte; yerleri OLCU[ad]: dingil=(ön y, arka y), x = ±iz/2, z = teker_r. Sol tekeri z ekseninde 180° çevir. glow verilirse far ve stoplar yanar."""
from yuzey import *
from malzeme import mat, hx

OLCU = {
    'kompakt': dict(boy=3.9, en=1.74, yuk=1.49, dingil=(1.24, -1.24), iz=1.50, teker_r=.31, teker='teker_kompakt'),
    'sedan': dict(boy=4.5, en=1.80, yuk=1.45, dingil=(1.36, -1.34), iz=1.56, teker_r=.33, teker='teker_sedan'),
    'kamyonet': dict(boy=5.2, en=1.90, yuk=1.82, dingil=(1.66, -1.56), iz=1.62, teker_r=.39, teker='teker_kamyonet'),
    'otobus': dict(boy=10.5, en=2.52, yuk=3.05, dingil=(2.75, -2.75), iz=2.14, teker_r=.48, teker='teker_otobus'),
    'spor': dict(boy=4.45, en=1.92, yuk=1.26, dingil=(1.30, -1.30), iz=1.62, teker_r=.345, teker='teker_spor'),
}
OLCU['taksi'] = dict(OLCU['sedan'], yuk=1.57)

# ---------------------------------------------------------------- malzeme
@mat
def boya(col='#e4e4e2', temiz=False):
    col = os.environ.get('ARAC_RENK', col); m = M('arac_boya'); z = m.co_z(); n = m.noise(3, 5, .6); kir = m.math('MULTIPLY', m.ramp(z, [(.2, 1.), (.62, 0.)]), m.ramp(n, [(.3, .15), (.7, .5)]))
    if temiz: return m.done(hx(col), m.mix(.19, .22, n), 0, coat=.8)
    return m.done(m.mix(hx(col), hx('#8f8779'), kir), m.mix(.24, .6, kir), 0, coat=.6)
@mat
def plastik(col='#17181a', r=.62): m = M('arac_plastik'); n = m.noise(160, 2); return m.done(m.mix(hx(col), hx('#4a463f'), m.math('MULTIPLY', m.ramp(m.co_z(), [(.15, 1.), (.5, 0.)]), .35)), r, 0, m.bump(n, .12, .002))
@mat
def DERZ(): return duz('#8f8f8f', .8)   # panel aralığı: dokudaki çizgi gerçeğinden geniştir, bu yüzden siyah değil; açık ve renksiz olduğu için araç rengini alır, koyu tonu gibi görünür
def duz(col, r=.4, me=0., e=0., coat=0.): m = M('arac_duz'); return m.done(hx(col), r, me, emit=e, coat=coat)
@mat
def camm():
    """koyu cam; 'ton' özniteliği içerinin seçilen silueti"""
    m = M('arac_cam'); t = m.n('ShaderNodeAttribute', attribute_name='ton').outputs['Fac']; return m.done(m.ramp(t, [(0., hx('#07090a')), (.5, hx('#23292b')), (1., hx('#66706f'))]), .05, 0, coat=.5)
@mat
def stop(col='#8e0a0c', e=1.6, ac='#d8262a'):
    m = M('arac_stop'); w = m.wave(14, 0, axis='Z', detail=0); v = m.voro(70, rnd=.1); return m.done(m.mix(hx(col), hx(ac), m.math('MULTIPLY', w, m.ramp(v, [(.1, .9), (.6, .1)]))), .12, 0, m.bump(v, .3, .003), emit=e, coat=.5)
SIYAH = lambda: duz('#08090a', .75); PARLAK = lambda: duz('#0b0c0e', .16, coat=.4); KROM = lambda: duz('#c9ccd0', .16, .95); AYNA = lambda: duz('#aeb4b8', .12, .9)

# ---------------------------------------------------------------- gövde alanı
class Oto:
    """Binek/pikap gövdesi: yan siluet (ust, kab), plan (plan), ön/arka yüz (on, arka) ve omuz çizgisinden alan üretir."""
    def __init__(s, ad, t):
        s.ad = ad; s.o = OLCU['sedan' if ad == 'taksi' else ad]; s.t = t; s.L = s.o['boy'] / 2; s.R = s.o['teker_r']; s.Ra = s.R + t.get('bosluk', .045); s.xi = s.o['iz'] / 2 - .19; s.wy = s.o['dingil']
        s.ust, s.kab, s.plan = egri(t['ust'], .05), egri(t['kab'], t.get('kabyum', .07)), egri(t['plan'], .10); s.omuz = egri(t['omuz'], .15); s.yan = egri(t['yan'], .03); s.on = egri(t['on'], .025); s.arka = egri(t['arka'], .02); s.alt = egri(t['alt'], .08); s.yk = egri(t['kabyan'], .05); s.kp = egri(t['kabplan'], .15)
    def ky(s, x, y):   # ön ve arka camın plan kavsi: köşeler ortaya doğru kayar
        o = s.t.get('orta', -.3); g = smooth(-.3, .3, y - o); a, b = s.t.get('kavis', (.17, .12)); return y + x * x * (a * g - b * (1 - g))
    def ra(s, y, z): return np.minimum(np.hypot(y - s.wy[0], z - s.R), np.hypot(y - s.wy[1], z - s.R))
    def X(s, y, z):   # alt gövde yarı genişliği
        zs = s.omuz(y); q = np.clip((z - .18) / (zs - .18), -.3, 1.3); p = s.plan(y); r = s.ra(y, z); orta = smooth(.05, .3, r - s.Ra) * smooth(s.wy[0], s.wy[0] - .4, y) * smooth(s.wy[1], s.wy[1] + .4, y)
        a = p + s.yan(q) - s.t.get('gocuk', .014) * orta * np.exp(-((q - .42) / .2) ** 2); b = p + s.t.get('cizgi', .004) - s.t.get('omuzegim', .55) * (z - zs) - .35 * np.maximum(z - zs, 0) ** 2
        return smin(a, b, k=.012) + s.t.get('camur', .017) * np.exp(-(np.maximum(r - s.Ra, 0) / .085) ** 2) * smooth(-.25, .0, z - s.R + .2)
    def Z(s, x, y): e = s.t.get('kaputkavis', .075) * (1 if 'kes' not in s.t else .35 + .65 * smooth(-.9, .3, y)); return s.ust(y) - e * (np.abs(x) / .8) ** 2.4 + s.t.get('kasik', .012) * np.exp(-((np.abs(x) - .60) / .10) ** 2) * smooth(.6, 1.1, y)
    def YO(s, x, z): u = np.abs(x) / (s.o['en'] / 2); return s.on(z) - s.t.get('burun', .34) * u ** 2.6 - .05 * u * u
    def YA(s, x, z): u = np.abs(x) / (s.o['en'] / 2); return s.arka(z) - s.t.get('kic', .20) * u ** 3 - .03 * u * u
    def KZ(s, x, y): return s.kab(s.ky(x, y)) - s.t.get('tavankavis', .055) * (np.abs(x) / .6) ** 2.2
    def KX(s, y, z): return s.kp(y) + s.yk(z)
    def altg(s, P):
        x, y, z = P.T; ax = np.abs(x); f = smax(ax - s.X(y, z), (z - s.Z(x, y)) / 1.05, k=s.t.get('kenar', .10)); f = smax(f, y - s.YO(x, z), k=.10); f = smax(f, -y - s.YA(x, z), k=.08); return smax(f, s.alt(y) - z, k=.05)
    def kabin(s, P): x, y, z = P.T; f = smax((z - s.KZ(x, y)) * .88, np.abs(x) - s.KX(y, z), k=s.t.get('tavankenar', .11)); f = smax(smax(f, s.ust(y) - .12 - z, k=.01), -y - s.YA(x, z), k=.06); return smax(f, s.t['kes'](x, y, z), k=.05) if 'kes' in s.t else f
    def tam(s, P): f = smin(s.altg(P), s.kabin(P), k=.03); return s.t['ek'](s, P, f) if 'ek' in s.t else f
    def __call__(s, P): return s.tam(P)
    def kuyu(s, V): return np.maximum(s.ra(V[:, 1], V[:, 2]) - s.Ra, s.xi + .001 - np.abs(V[:, 0]))   # teker boşluğu
    # bölge alanları (yüzey noktasında; <0 içeri)
    def yancam(s, P, pay=0.):
        x, y, z = P.T; t = s.t['yancam']; h = s.kab(s.ky(.62, y)) - t.get('tavan', .115); return np.maximum(smax(t['kot'](y) - z, z - h, *([t['arka'](y, z)] if 'arka' in t else []), k=.05) + pay, .45 - np.abs(x))
    def oncam(s, P, pay=0.): x, y, z = P.T; q = s.ky(x, y); a, b = s.t['oncam']; return np.maximum(.8 - z, smax(np.abs(x) - s.KX(y, z) + .055, a - q, q - b, k=.07) + pay)
    def arkacam(s, P, pay=0.): x, y, z = P.T; q = s.ky(x, y); a, b = s.t['arkacam']; r = smax(np.abs(x) - s.KX(y, z) + s.t.get('arkapay', .075), a - q, q - b, k=.08) + pay; return np.maximum(r, s.t.get('arkacamalt', .9) - z)
    def ic(s, V): return s.altg(V) < -.035   # kasa içi: dış kabukta olmayan yüzey
    def u(s, P): return np.abs(P[:, 0]) + .85 * np.maximum(s.L - .06 - np.abs(P[:, 1]), 0)   # ön/arka yüzden yana dönen uzunluk

YAN = [(-.3, -.06), (0, -.034), (.12, -.012), (.30, -.002), (.45, -.004), (.70, -.017), (.88, -.012), (1., .002), (1.3, .012)]
TASLAK = {
 'sedan': dict(
    ust=[(-2.3, 1.035), (-2.16, 1.045), (-1.95, 1.03), (-1.6, 1.0), (-1., .97), (0, .95), (.9, .97), (1.2, .95), (1.6, .905), (1.95, .845), (2.15, .795), (2.3, .74)],
    kab=[(-2.35, .72), (-2.1, .90), (-1.88, 1.035), (-1.5, 1.225), (-1.15, 1.365), (-.8, 1.43), (-.4, 1.45), (-.05, 1.435), (.22, 1.375), (.5, 1.245), (1.2, .875), (1.5, .70)],
    plan=[(-2.3, .80), (-2.0, .855), (-1.5, .888), (-.8, .893), (.4, .893), (1.4, .888), (1.9, .855), (2.3, .78)], kabplan=[(-2.2, .66), (-1.6, .725), (-.8, .785), (0, .80), (.8, .80), (1.3, .77)], kabyan=[(.7, .02), (.95, 0), (1.1, -.045), (1.25, -.105), (1.4, -.185), (1.5, -.25)],
    omuz=[(-2.3, .90), (-1.3, .875), (0, .835), (1.3, .80), (2.3, .765)], yan=YAN, on=[(.12, 2.12), (.22, 2.20), (.35, 2.24), (.50, 2.25), (.64, 2.245), (.74, 2.215), (.82, 2.13), (1.0, 1.8)], arka=[(.12, 2.08), (.28, 2.19), (.42, 2.24), (.56, 2.25), (.66, 2.238), (.80, 2.205), (.95, 2.195), (1.03, 2.21), (1.1, 2.2)],
    alt=[(-2.3, .29), (-1.8, .21), (-1.2, .18), (1.2, .18), (1.9, .19), (2.3, .22)],
    yancam=dict(kot=egri([(-1.8, 1.02), (-1., .985), (0, .955), (1., .93)], .1), arka=lambda y, z: (-1.50 - y) * .8 + (z - 1.0) * .35), oncam=(.27, 1.04), arkacam=(-1.86, -1.03),
    kapilar=((.80, -.16), (-.16, -1.12)), kaput=(1.06, 2.14), bagaj=(-1.86, .72, .60), izgara=(.47, .52, .705), alt_izgara=(.50, .245, .37), far=[(.53, .655), (.66, .635), (1.02, .69), (1.16, .765), (.90, .765), (.55, .728)], stop=[(.36, .80), (.95, .775), (1.10, .83), (1.04, .90), (.36, .875)], plaka=(.445, .50), tampon=(.60, .635)),
 'kompakt': dict(
    ust=[(-2., 1.03), (-1.6, 1.02), (-1., .985), (0, .96), (.7, .985), (1.0, .97), (1.35, .93), (1.65, .87), (1.85, .815), (2., .76)],
    kab=[(-2.08, .60), (-1.93, .97), (-1.80, 1.17), (-1.62, 1.345), (-1.35, 1.44), (-.9, 1.475), (-.4, 1.49), (.0, 1.465), (.24, 1.40), (.5, 1.265), (1.1, .905), (1.4, .70)],
    plan=[(-2., .80), (-1.7, .845), (-1.2, .863), (-.6, .863), (.4, .863), (1.2, .860), (1.6, .83), (2., .755)], kabplan=[(-2., .70), (-1.5, .745), (-.8, .77), (0, .78), (.8, .775), (1.2, .745)], kabyan=[(.7, .02), (.96, 0), (1.12, -.04), (1.28, -.095), (1.42, -.165), (1.55, -.25)],
    omuz=[(-2., .93), (-1.2, .90), (0, .85), (1.2, .81), (2., .78)], yan=YAN, on=[(.12, 1.83), (.22, 1.90), (.35, 1.94), (.50, 1.95), (.65, 1.94), (.76, 1.905), (.85, 1.81), (1., 1.55)], arka=[(.12, 1.80), (.28, 1.90), (.42, 1.945), (.56, 1.95), (.67, 1.93), (.85, 1.90), (1.0, 1.88), (1.15, 1.85), (1.4, 1.76)],
    alt=[(-2., .29), (-1.6, .21), (-1.1, .18), (1.1, .18), (1.7, .20), (2., .23)], orta=-.4, kavis=(.17, .10), kic=.17, burun=.30, arkapay=.09, arkacamalt=1.05,
    yancam=dict(kot=egri([(-1.8, 1.05), (-1., 1.005), (0, .965), (1., .94)], .1), arka=lambda y, z: (-1.34 - y) * .8 + (z - 1.0) * .42), oncam=(.26, .98), arkacam=(-1.90, -1.62),
    kapilar=((.72, -.27), (-.27, -1.02)), kaput=(1.0, 1.84), bagaj=None, kapak=(.66, .66, 1.44), izgara=(.42, .655, .725), alt_izgara=(.46, .25, .46), far=[(.46, .66), (.60, .635), (.92, .68), (1.10, .79), (.86, .795), (.49, .735)], stop=[(.50, .86), (.84, .82), (1.02, .88), (.98, 1.02), (.78, 1.03), (.52, .95)], plaka=(.545, .76), tampon=(.60, .635)),
}
def _pikap_ek(s, P, f):   # kasa boşluğu
    x, y, z = P.T; a = np.abs(x); kv = smax(a - .765, y + .99, -2.42 - y, .70 - z, k=.07); kv = smax(kv, -smax(np.hypot(y - s.wy[1], z - s.R) - s.Ra - .04, s.xi - .05 - a, k=.04), k=.04); return smax(f, -kv, k=.022)
TASLAK['kamyonet'] = dict(
    ust=[(-2.7, 1.17), (-1.5, 1.165), (-.9, 1.16), (0, 1.12), (.9, 1.14), (1.25, 1.135), (1.8, 1.10), (2.2, 1.06), (2.45, 1.015), (2.65, .95)],
    kab=[(-1.6, 1.76), (-.9, 1.785), (-.4, 1.815), (0, 1.82), (.35, 1.79), (.58, 1.715), (.8, 1.575), (1.35, 1.135), (1.65, .90)], kabyum=.06, kes=lambda x, y, z: (-.80 - y - .10 * (z - 1.1) - .05 * x * x),
    plan=[(-2.7, .915), (-1.5, .935), (0, .935), (1.4, .935), (2.0, .915), (2.6, .85)], kabplan=[(-1., .80), (0, .835), (.9, .835), (1.5, .80)], kabyan=[(.7, .02), (1.12, 0), (1.3, -.03), (1.5, -.085), (1.7, -.16), (1.9, -.27)],
    omuz=[(-2.7, 1.045), (-1.3, 1.03), (0, 1.0), (1.3, .975), (2.6, .95)], yan=YAN, on=[(.2, 2.46), (.32, 2.54), (.5, 2.585), (.62, 2.60), (.80, 2.585), (.95, 2.55), (1.05, 2.47), (1.2, 2.2)], arka=[(.2, 2.50), (.36, 2.56), (.45, 2.60), (.60, 2.595), (.70, 2.56), (.9, 2.55), (1.2, 2.55)],
    alt=[(-2.7, .44), (-2., .36), (-1.2, .31), (1.2, .31), (2., .33), (2.6, .38)], orta=.2, kavis=(.15, .02), burun=.24, kic=.02, tavankavis=.045, tavankenar=.10, kenar=.07, camur=.032, bosluk=.06, karart=.40, gocuk=.018, kasik=.02, kaputkavis=.055, ek=_pikap_ek,
    yancam=dict(kot=egri([(-1.8, 1.19), (-1., 1.185), (0, 1.155), (1.2, 1.14)], .1), arka=lambda y, z: -.655 - y - .06 * (z - 1.2), tavan=.125), oncam=(.52, 1.16), arkacam=(0, 0), arkacamf=lambda V: np.maximum(kutu2(V[:, 0], V[:, 2], -.62, .62, 1.24, 1.62, .06), np.maximum(V[:, 1] + .72, -.95 - V[:, 1])),
    kapilar=((1.02, .16), (.16, -.72)), kaput=(1.22, 2.47), bagaj=None, izgara=(.52, .66, .93), alt_izgara=(.52, .40, .52), far=[(.60, .80), (.74, .785), (1.06, .83), (1.16, .945), (.88, .955), (.60, .945)], stop=[(.73, .70), (1.0, .70), (1.05, .74), (1.05, 1.08), (1.0, 1.11), (.74, 1.11)], plaka=(.59, .54), tampon=(.63, .62), kolalt=-.035, pikap=True, koltuk=(.18, -.62))
TASLAK['taksi'] = TASLAK['sedan']

# ---------------------------------------------------------------- parçalar
def _cam(k, ag, sil=None): V, N, T = ag; nesne(k, it(ag, .003), camm(), 'cam', sil(V) if sil else np.full(len(V), .3))
def _icsil(g):
    """camdan seçilen iç: üstte açık gökyüzü bandı, koltuk başlıkları ve direksiyon koyu"""
    def ton(V):
        x, y, z = V.T; z = z - g.t['yancam']['kot'](0.) + .955; t = .42 * smooth(.95, 1.35, z) + .16; yan = np.abs(x) > .5
        for yk in g.t.get('koltuk', (-.15, -1.0)): t = np.where(yan, t - .30 * smooth(.02, -.02, kutu2(y, z, yk - .16, yk + .06, 1.10, 1.30, .05)) - .22 * smooth(.02, -.02, kutu2(y, z, yk - .24, yk + .10, .6, 1.13, .08)), t)
        for xk in (-.36, .36): t = np.where(yan, t, t - .28 * smooth(.02, -.02, kutu2(x, z, xk - .13, xk + .13, 1.08, 1.27, .05)))
        return np.clip(t, .02, 1)
    return ton
def davlumbaz(k, g, A, mt, ag=None):
    """tekerlek boşluğunu gövdeden keser, kemerden içeri duvar ve iç kapak örer; ag verilirse kesim kenarı ağın açık kenarından okunur"""
    if ag is None: _, A, (P, Q, _, _) = kes(A, g.kuyu(A[0]))
    else:
        me = ag.data; say = {}
        for t in me.polygons:
            v = t.vertices
            for i in range(3): e = (v[i], v[(i + 1) % 3]); say[tuple(sorted(e))] = (say.get(tuple(sorted(e)), (0,))[0] + 1, e)
        co = np.array([v.co[:] for v in me.vertices]); E = np.array([e for n, e in say.values() if n == 1]); P, Q = co[E[:, 1]], co[E[:, 0]]
    V, T = [], []
    for sx in (-1, 1):
        for wy in g.wy:
            m = (P[:, 0] * sx > 0) & (np.abs(P[:, 1] - wy) < g.Ra + .1) & ((np.abs(P[:, 0]) > g.xi + .02) | (np.abs(Q[:, 0]) > g.xi + .02)); p, q = P[m], Q[m]; pi, qi = p.copy(), q.copy(); pi[:, 0] = qi[:, 0] = sx * g.xi; o = np.tile([sx * g.xi, wy, g.alt(wy)], (len(p), 1))
            for tri in ((p, q, qi), (p, qi, pi), (pi, qi, o)):
                w = np.stack(tri, 1); n = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); d = np.array([sx * (g.xi + .1), wy, g.R]) - w.mean(1); ters = (n * d).sum(1) < 0; w[ters] = w[ters][:, ::-1]; w = w[np.linalg.norm(n, axis=1) > 1e-7]; V.append(w.reshape(-1, 3))
    V = np.concatenate(V); T = np.arange(len(V)).reshape(-1, 3); w = V.reshape(-1, 3, 3); n = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; nesne(k, (V, np.repeat(n, 3, 0), T), mt, 'davlumbaz')
    if ag is not None: bm = bmesh.new(); me = k.obs[-1].data; bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free(); select_only([k.obs[-1]]); bpy.ops.mesh.customdata_custom_splitnormals_clear(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40))
    return A
def _govde_yuksek(k, g):
    t = g.t; W = g.o['en'] / 2; L = g.L; A = ag_cikar(g, (-W - .06, -L - .08, .08), (W + .06, L + .08, g.o['yuk'] + .08), k.h); B, CB, S = boya(), plastik(), SIYAH(); gom = []; x_, y_, z_ = 0, 1, 2
    def bol(sf, d, mt, duv=None, **kw):
        nonlocal A
        ic, A, kn = kes(A, sf(A[0]))
        if len(ic[2]) and mt: nesne(k, it(ic, d) if d else ic, mt)
        if d: nesne(k, duvar(kn, d), duv or S)
        return ic
    A = davlumbaz(k, g, A, duz('#0c0c0d', .95))
    # camlar: parlak siyah çerçeve, içinde cam
    for sf, dar in ((g.yancam, .016), (g.oncam, .022), (t.get('arkacamf') and (lambda V, pay=0.: t['arkacamf'](V) + pay) or g.arkacam, .03)):
        ic = bol(sf, 0, None); cm = sf(ic[0], dar)
        if sf == g.yancam:   # B direği ve arka çıta
            for q in t.get('direk', [t['kapilar'][0][1], t['kapilar'][1][1] - .02]): cm = np.maximum(cm, .028 - np.abs(ic[0][:, 1] - q + .10 * (ic[0][:, 2] - 1.1)))
        c, cer, kn = kes(ic, cm); nesne(k, cer, PARLAK()); nesne(k, duvar(kn, .004), S); _cam(k, c, _icsil(g))
    def on(V): return V[:, 1] > 0
    # farlar ve stoplar
    F = t['far']; fs = lambda V: np.where(on(V), cokgen(g.u(V), V[:, 2], F, .022), 1.); ic = bol(fs, .045, duz('#1a1c1f', .3)); A, ol = derz(A, lambda V: fs(V) - .005, .003, .008); nesne(k, ol, DERZ())
    um = [p[0] for p in F]; u0, u1 = min(um), max(um); zc = np.mean([p[1] for p in F]); far_yap(k, g, u0, u1, zc, F)
    ss = lambda V: np.where(on(V), 1., np.maximum(-.03 - g.altg(V), cokgen(g.u(V), V[:, 2], t['stop'], .02))); ic = bol(ss, .006, None); A, ol = derz(A, lambda V: ss(V) - .005, .003, .006); ol and nesne(k, ol, DERZ()); V = ic[0]; u = g.u(V); sm = [p[0] for p in t['stop']]; sa, sb = min(sm), max(sm); zz = np.mean([p[1] for p in t['stop']])
    gv, dis, _ = kes(ic, np.maximum(np.abs(V[:, 2] - zz + .012) - .011, np.abs(u - (sa + .15)) - .13)); nesne(k, it(gv, .006), duz('#d9d4cc', .15, 0, .3, .5)); nesne(k, it(dis, .006), stop())
    # ızgaralar
    gx, z0, z1 = t['izgara']; gs = lambda V: np.where(on(V), kutu2(np.abs(V[:, 0]), V[:, 2], -gx, gx, z0, z1, .025), 1.); bol(gs, .04, S)
    ax, a0, a1 = t['alt_izgara']; al = lambda V: np.where(on(V), cokgen(np.abs(V[:, 0]), V[:, 2], [(-1, a0), (ax + .05, a0), (ax, a1), (-1, a1)], .025), 1.); bol(al, .05, S)
    yan = lambda V: np.where(on(V), cokgen(np.abs(V[:, 0]), V[:, 2], [(ax + .17, a0 + .02), (ax + .25, a0 + .05), (ax + .29, a1 + .11), (ax + .225, a1 + .115)], .015), 1.); bol(yan, .035, S)
    def cita(z, xa, xb, ic, r, mt, n=9):
        P = []
        for x in np.linspace(xa, xb, n): p, _ = isin(g, (x, L + .3, z), (0, -1, 0)); P.append((x, p[1] - ic, z))
        k.tube(P, r, mt, 6, 2)
    for i in range(4): cita(z0 + (z1 - z0) * (i + .5) / 4, -gx, gx, .014, .0065, PARLAK())
    cita(z1 - .004, -gx, gx, .001, .007, KROM(), 13); 
    for i in range(4): cita(a0 + (a1 - a0) * (i + .5) / 4, -ax, ax, .02, .008, CB)
    for sx in (-1, 1): p, n = isin(g, (sx * W * .74, -L - .3, .43 if 'kes' not in t else .52), (0, 1, 0)); k.box((.17, .008, .028), p + n * .002, (0, 0, math.atan2(n[1], n[0]) + math.pi / 2), duz('#7a0c0e', .2, 0, .3, .4), .004)   # reflektör
    # alt karartma ve difüzör
    kr = t.get('karart', .245); bol(lambda V: np.where((np.abs(V[:, 1]) > L - .5) & ~on(V), np.maximum(V[:, 2] - .36, np.abs(V[:, 0]) - .62), V[:, 2] - kr), 0, CB)
    if t.get('pikap'): ic = bol(lambda V: np.maximum(np.maximum(g.altg(V) + .035, V[:, 1] + .95), V[:, 2] - 1.12), 0, CB); A, ol = derz(A, lambda V: np.maximum(np.abs(V[:, 1] + .93) - 0., .3 - V[:, 2]) + .0, .005, .02); ol and nesne(k, ol, DERZ())
    # derzler
    Zu = lambda V: g.kab(g.ky(.62, V[:, 1])) - t['yancam'].get('tavan', .115) + .035; dz = []
    for i, (a, b) in enumerate(t['kapilar']):
        def kp(V, a=a, b=b): y, z = V[:, 1] - .10 * np.clip(V[:, 2] - 1.0, 0, 1) * (1 if a == t['kapilar'][0][0] else 1), V[:, 2]; return np.maximum(smax(y - a, b - y, .29 - z, z - Zu(V), g.Ra + .045 - g.ra(V[:, 1], z), k=.05), .4 - np.abs(V[:, 0]))
        dz.append(kp)
    ka, kb = t['kaput']; kx = lambda y: g.plan(y) - .125; dz.append(lambda V: smax(np.abs(V[:, 0]) - kx(V[:, 1]), ka - g.ky(V[:, 0], V[:, 1]), V[:, 1] + .34 * (np.abs(V[:, 0]) / W) ** 2.6 - kb, .5 - V[:, 2], k=.06))
    if t.get('bagaj'): ba, bz, bx = t['bagaj']; dz.append(lambda V: smax(np.abs(V[:, 0]) - bx - .06 * smooth(.85, 1., V[:, 2]), V[:, 1] - ba, bz - V[:, 2], k=.05))
    if t.get('kapak'): bx, b0, b1 = t['kapak']; dz.append(lambda V: smax(np.abs(V[:, 0]) - bx + .10 * np.clip(V[:, 2] - 1., 0, 1), b0 - V[:, 2], V[:, 2] - b1, V[:, 1] + 1.4, k=.05))
    to, ta = t['tampon']; dz.append(lambda V: smax(g.wy[0] + .2 - V[:, 1], V[:, 2] - to, k=.02)); dz.append(lambda V: smax(V[:, 1] - g.wy[1] + .2, V[:, 2] - ta, k=.02))
    dz.append(lambda V: np.where((V[:, 0] < 0) & ~g.ic(V), kutu2(V[:, 1], V[:, 2], g.wy[1] - .20, g.wy[1] - .04, g.R + g.Ra - .02 + .07, g.R + g.Ra + .19, .03), 1.))
    for sf in dz: A, ol = derz(A, sf, .003, .008); ol and nesne(k, ol, DERZ())
    nesne(k, A, B, 'govde')
    # kaput dibi, silecek
    for x0, x1, zt in ((.62, -.05, 0), (-.02, -.62, 0)):
        P = []
        for i in range(6): x = x0 + (x1 - x0) * i / 5; y = t['oncam'][1] - .03 - .05 * i / 5 - x * x * t.get('kavis', (.17, .12))[0]; p, n = isin(g, (x, y, 2.6), (0, 0, -1)); P.append(p + n * .012)
        k.tube(P, .010, SIYAH(), 6, 2)
    plaka(k, g, 1, t['plaka'][0]); plaka(k, g, -1, t['plaka'][1])
def far_yap(k, g, u0, u1, zc, F):
    """yansıtıcı kovan + mercek + gündüz ışığı çizgisi, cam yüzeyinin hemen altında"""
    def yer(u, z, ic):   # u uzunluğundaki yüzey noktası: öne bakan ışından çöz
        a, b = .2, g.o['en'] / 2 - .015
        for _ in range(24):
            m = (a + b) / 2
            p, n = isin(g.tam, (m, g.L + .3, z), (0, -1, 0)); a, b = (m, b) if g.u(p[None])[0] < u else (a, m)
        return p - n * ic, n
    for q in (.20, .36, .52):
        u = u0 + (u1 - u0) * q; z = zc + .010 + .03 * (q - .3)
        for s in (-1, 1):
            p, n = yer(u, z, .030); d = Vector((n[0] * .4 * s, 1., 0)).normalized(); R = d.to_track_quat('Z', 'Y').to_euler(); c = (p[0] * s, p[1], p[2])
            k.box((.050, .040, .016), c, R, AYNA(), .006); k.ball(.0155, np.array(c) + np.array(d) * .008, duz('#e8eef2', .06, .1, 1.8, .5), (1, 1, 1), 1)
    for s in (-1, 1):
        P = [];
        for q in np.linspace(.05, .80, 9): u = u0 + (u1 - u0) * q; p, _ = yer(u, np.interp(u, *zip(*sorted([F[0], F[1], F[2]]))) + .020, .012); P.append((p[0] * s, p[1], p[2]))
        k.tube(P, .0065, duz('#f2f5f6', .2, 0, 2.4), 6, 2)
def plaka(k, g, yon, z):
    p, n = isin(g.tam, (0, yon * (g.L + .4), z), (0, -yon, 0)); a = math.atan2(n[2], abs(n[1])); c = p + n * .006; k.box((.53, .012, .122), c, (a * yon, 0, 0), duz('#15161a', .5), .003); k.box((.515, .006, .108), c + n * .006, (a * yon, 0, 0), duz('#dcdcd6', .45, 0, .3), .002)
def kollar(k, g):
    for a, b in g.t['kapilar']:
        y = b + .20; z = g.omuz(y) - g.t.get('kolalt', -.028)
        for s in (-1, 1):
            p, n = isin(g.tam, (s * 1.4, y, z), (-s, 0, 0)); B = getattr(g, 'boya', boya)(); k.hi and k.ball(1., p - n * .012, B, (.018, .075, .028), 2); q = p + n * .015; k.box((.02, .215, .030), q, (0, -s * math.atan2(n[2], abs(n[0])), 0), B, .009)
def ayna(k, g):
    """dış dikiz aynası: gövde renginde kabuk, siyah ayak, arkada cam"""
    kollar(k, g)
    y = g.t.get('ayna', g.t['kapilar'][0][0] - .10); z = g.t['yancam']['kot'](y) + .065; hi = k.hi
    for s in (-1, 1):
        p, n = isin(g.tam, (s * 1.4, y, z - .055), (-s, 0, 0)); c = np.array((s * (abs(p[0]) + .135), y + .01, z + .02)); k.tube([p - n * .02, p + n * .05 + np.array((0, 0, .012)), c - np.array((s * .03, 0, .045))], [.028, .022, .024], plastik(), 6, 2)
        V = []; ns, nr = (28, 14) if hi else (16, 7) if g.ad == 'spor' else (10, 5)
        for j in range(nr + 1):
            t = j / nr; r = math.sin(t * math.pi / 2) ** .55; yy = .075 * math.cos(t * math.pi / 2) - .02
            for i in range(ns): a = 2 * math.pi * i / ns; e = 2 / 3.2; V.append((math.copysign(abs(math.cos(a)) ** e, math.cos(a)) * .108 * r * (1 + .0 * s), yy, math.copysign(abs(math.sin(a)) ** e, math.sin(a)) * .072 * r * (1 - .12 * s * math.cos(a))))
        T = [(j * ns + i, j * ns + (i + 1) % ns, (j + 1) * ns + (i + 1) % ns, (j + 1) * ns + i) for j in range(nr) for i in range(ns)]; k.add(V, T + [tuple(nr * ns + i for i in range(ns))], getattr(g, 'boya', boya)(), c, (0, 0, -s * .12))
        if hi: k.add([(v[0] * .88, -.022, v[2] * .86) for v in V[-ns:]] + [(v[0] * .88, -.03, v[2] * .86) for v in V[-ns:]], [tuple(range(ns)), tuple(range(ns, 2 * ns))], duz('#59636a', .05, .6), c, (0, 0, -s * .12))
def _govde_dusuk(k, g, ucgen):
    W = g.o['en'] / 2; L = g.L; A = ag_cikar(g, (-W - .06, -L - .08, .08), (W + .06, L + .08, g.o['yuk'] + .08), .03 if L < 4 else .045); _, A, _ = kes(A, g.kuyu(A[0])); o = sadelestir(A, ucgen, g)
    for v in o.data.vertices:   # kemer kenarı tam daireye
        for wy in g.wy:
            y, z = v.co.y - wy, v.co.z - g.R; q = math.hypot(y, z)
            if abs(q - g.Ra) < .035 and abs(v.co.x) > g.xi + .02 and z > -g.R * .6 and v.index in o['kenar']: v.co.y, v.co.z = wy + y * g.Ra / q, g.R + z * g.Ra / q
    del o['kenar']; o.data.materials.append(boya()); k.obs.append(o); davlumbaz(k, g, None, boya(), o); return o
def acilim(k, govde):
    """gövde: yön yön birkaç büyük ada; küçük parçalar kendi açılımıyla (LOD'da dikiş az kalsın)"""
    me = govde.data; me.uv_layers.new(name='UV'); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); Y = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); ag = np.array([1.12, 1.12, 1., 1., .72, 1.]); S = [int(np.argmax(Y @ np.array(f.normal) * ag)) for f in bm.faces]
    for _ in range(8):
        for f in bm.faces:
            q = {}
            for e in f.edges:
                for h in e.link_faces: q[S[h.index]] = q.get(S[h.index], 0) + (e.calc_length() if h is not f else e.calc_length() * .45)
            S[f.index] = max(q, key=q.get)
    gor = set()   # küçük adacıklar komşusuna katılır
    for f0 in bm.faces:
        if f0.index in gor: continue
        yig, ada = [f0], [f0]; gor.add(f0.index); kom = {}
        while yig:
            f = yig.pop()
            for e in f.edges:
                for h in e.link_faces:
                    if S[h.index] != S[f.index]: kom[S[h.index]] = kom.get(S[h.index], 0) + e.calc_length()
                    elif h.index not in gor: gor.add(h.index); yig.append(h); ada.append(h)
        if kom and sum(f.calc_area() for f in ada) < .12:
            for f in ada: S[f.index] = max(kom, key=kom.get)
    for e in bm.edges: e.seam = len(e.link_faces) == 2 and S[e.link_faces[0].index] != S[e.link_faces[1].index]
    al = np.array([S[f.index] == 5 for f in bm.faces]); bm.to_mesh(me); bm.free(); govde.data.update()
    for o in k.obs:
        while o is not govde and o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        if o is not govde: o.data.uv_layers.new(name='UV')
        select_only([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.004) if o is govde else bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
        if o.name.startswith('davlumbaz'):   # düz koyu yüzey: katlanıp küçük yere sığar
            T = lambda q, p: abs((q / p) % 2 - 1) * p
            for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; o.data.uv_layers['UV'].data[l.index].uv = (T(c.y + .83 * abs(c.x), .16), T(c.z + .41 * abs(c.x), .19))
        if o is govde:   # alt yüz tek düz koyu: dokuda yer yemesin diye katlanır
            uv = me.uv_layers['UV'].data; T = lambda q, p: abs((q / p) % 2 - 1) * p
            for p in me.polygons:
                if al[p.index]:
                    for l in p.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = (10 + T(c.x, .45), T(c.y, .55))
def oto(k, ad, ucgen=4000):
    g = Otobus() if ad == 'otobus' else Spor(ad, TASLAK[ad]) if ad == 'spor' else Oto(ad, TASLAK[ad]); k.h = HASSAS * (1.5 if ad == 'otobus' else 1)
    gv = (g.yuksek(k) if hasattr(g, 'yuksek') else _govde_yuksek(k, g)) if k.hi else _govde_dusuk(k, g, ucgen); (g.ayna if hasattr(g, 'ayna') else lambda k: ayna(k, g))(k); ekler(k, g, ad)
    if not k.hi: acilim(k, gv)
    return dict(boxes=[(0, 0, g.o['en'] / 2 - .03, g.L - .05)])

# ---------------------------------------------------------------- spor yarış arabası
def _spor_ek(s, P, f):
    """arka difüzör boşluğu: tabandan arkaya yükselen rampa"""
    x, y, z = P.T; return smax(f, -smax(np.abs(x) - .50, z - (.15 + .40 * np.maximum(-1.70 - y, 0)), y + 1.70, k=.03), k=.02)
TASLAK['spor'] = dict(
    ust=[(-2.25, .985), (-2.12, .972), (-1.95, .945), (-1.6, .915), (-1., .88), (0, .86), (.6, .85), (.95, .828), (1.3, .79), (1.7, .735), (2.0, .672), (2.225, .60)],
    kab=[(-2.35, .78), (-2.1, .905), (-1.85, .985), (-1.5, 1.080), (-1.1, 1.170), (-.7, 1.235), (-.35, 1.260), (-.08, 1.252), (.15, 1.200), (.40, 1.085), (.75, .875), (1.1, .66)], kabyum=.06,
    plan=[(-2.225, .845), (-1.9, .905), (-1.5, .938), (-1.2, .938), (-.6, .895), (0, .880), (.6, .888), (1.3, .933), (1.7, .918), (2.0, .875), (2.225, .80)], kabplan=[(-2.2, .46), (-1.7, .57), (-1.2, .665), (-.6, .74), (0, .77), (.6, .77), (1., .74)], kabyan=[(.7, .03), (.87, 0), (.96, -.03), (1.05, -.08), (1.15, -.145), (1.25, -.225)],
    omuz=[(-2.2, .87), (-1.3, .845), (-.5, .775), (0, .75), (.6, .74), (1.3, .745), (1.8, .69), (2.2, .62)], yan=YAN, gocuk=.034, camur=.018, bosluk=.034, kenar=.07, tavankavis=.050, tavankenar=.10,
    on=[(.10, 2.08), (.17, 2.17), (.27, 2.215), (.42, 2.225), (.53, 2.205), (.62, 2.14), (.71, 2.0), (.9, 1.6)], arka=[(.10, 2.0), (.20, 2.09), (.32, 2.17), (.44, 2.205), (.58, 2.205), (.70, 2.165), (.80, 2.150), (.89, 2.185), (.96, 2.225), (1.05, 2.225)], burun=.40, kic=.19,
    alt=[(-2.2, .235), (-1.8, .17), (-1.2, .15), (1.2, .15), (1.9, .155), (2.2, .165)], orta=-.25, ek=_spor_ek,
    yancam=dict(kot=egri([(-1.4, 1.0), (-.8, .945), (0, .905), (1., .875)], .1), arka=lambda y, z: (-1.02 - y) * .8 + (z - 1.0) * .55, tavan=.088), oncam=(.10, .70), arkacam=(-1.80, -.74), arkapay=.085, koltuk=(-.42,), direk=(-.60,),
    kapilar=((.66, -.60),), kaput=(.82, 2.0), alt_izgara=(.60, .180, .400), izgara=(.4, .5, .6), far=[(.44, .568), (.80, .588), (1.08, .640), (1.24, .700), (.88, .668), (.48, .610)], stop=[(-.2, .742), (.74, .742), (1.00, .728), (1.13, .752), (1.10, .800), (.74, .786), (-.2, .784)], tampon=(.52, .757), kolalt=-.035)
class Spor(Oto):
    """alçak, uzun kaputlu iki kapılı coupe; ön ve arka çamurluk sırtları kaputtan ve bagajdan yüksektir"""
    boya = staticmethod(lambda: boya(temiz=True)); EG = [(-.012, .13), (.010, .128), (.020, .085), (.021, .02), (.016, -.05), (.018, -.11), (.030, -.135), (.024, -.137), (.006, -.10), (-.004, -.05), (-.008, .02), (-.010, .085)]   # kanat kesiti (z, y)
    MERCEK = ((.68, .616), (.80, .628), (.92, .647))
    def Z(s, x, y):
        a = np.abs(x); on = smooth(.55, 1.2, y) * smooth(2.15, 1.55, y); ar = smooth(-.45, -1.15, y) * smooth(-2.2, -1.75, y)
        return s.ust(y) - .060 * (a / .8) ** 2.4 + .062 * on * np.exp(-((a - .73) / .13) ** 2) + .075 * ar * np.exp(-((a - .77) / .16) ** 2) - .014 * on * np.exp(-((a - .50) / .10) ** 2)
    ayna = lambda s, k: ayna(k, s)
    def yuksek(s, k):
        g = s; t = g.t; W = g.o['en'] / 2; L = g.L; A = ag_cikar(g, (-W - .06, -L - .08, .08), (W + .06, L + .08, g.o['yuk'] + .08), k.h); B, CB, S, PR = g.boya(), plastik('#121315', .5), SIYAH(), PARLAK(); on = lambda V: V[:, 1] > 0
        def bol(sf, d, mt, duv=None):
            nonlocal A
            ic, A, kn = kes(A, sf(A[0]))
            if len(ic[2]) and mt: nesne(k, it(ic, d) if d else ic, mt)
            if d: nesne(k, duvar(kn, d), duv or S)
            return ic
        def oluk(sf, w=.003, d=.008):
            nonlocal A
            A, ol = derz(A, sf, w, d); ol and nesne(k, ol, DERZ())
        A = davlumbaz(k, g, A, duz('#0c0c0d', .95))
        for sf, dar in ((g.yancam, .015), (g.oncam, .022), (g.arkacam, .026)):
            ic = bol(sf, 0, None); cm = sf(ic[0], dar)
            if sf == g.yancam: cm = np.maximum(cm, .020 - np.abs(ic[0][:, 1] + .66 + .10 * (ic[0][:, 2] - 1.1)))
            c, cer, kn = kes(ic, cm); nesne(k, cer, PR); nesne(k, duvar(kn, .003), S); _cam(k, c, _icsil(g))
        # stop: parlak siyah bant, içinde boydan boya ince ışık
        ark = lambda V: np.maximum(V[:, 1] + 1.55, -.05 - g.altg(V)); pn = lambda V: np.maximum(ark(V), kutu2(g.u(V), V[:, 2], -2., 1.19, .700, .826, .030)); ic = bol(pn, 0, None); V = ic[0]; st = np.maximum(cokgen(g.u(V), V[:, 2], t['stop'], .012), -9.)
        gv, dis, _ = kes(ic, st); nesne(k, dis, PR); nesne(k, gv, stop('#6a0507', 2.2, '#a30f13'))   # duvarsız: dokuda kenar parlaması kalmaz
        # farlar: koyu yuva, altında ince gündüz ışığı, üç küçük mercek
        F = t['far']; fs = lambda V: np.where(on(V), cokgen(g.u(V), V[:, 2], F, .012), 1.); ic = bol(fs, .012, None); V = ic[0]; u = g.u(V)
        zf = lambda V: V[:, 2] - np.interp(g.u(V), [q[0] for q in F[:4]], [q[1] for q in F[:4]]); alt_, ic, _ = kes(ic, zf(V) - .010); led, ic, _ = kes(ic, zf(ic[0]) - .023); nesne(k, it(alt_, .012), duz('#0d0e10', .2, coat=.5)); nesne(k, it(led, .006), duz('#f2f5f6', .2, 0, 3.)); V = ic[0]; u = g.u(V); me_ = np.min([np.hypot(u - a, V[:, 2] - b) for a, b in g.MERCEK], 0)
        mr, ic, _ = kes(ic, me_ - .0095); nesne(k, it(mr, .010), duz('#e8eef2', .06, .1, 2.4, .5)); hl, ic, _ = kes(ic, np.min([np.hypot(g.u(ic[0]) - a, ic[0][:, 2] - b) for a, b in g.MERCEK], 0) - .0130); nesne(k, it(hl, .008), AYNA()); nesne(k, it(ic, .012), duz('#0d0e10', .2, coat=.5))
        # ön alt ızgara ve yan hava girişleri
        ax, a0, a1 = t['alt_izgara']; bol(lambda V: np.where(on(V), cokgen(np.abs(V[:, 0]), V[:, 2], [(-1, a0), (ax + .08, a0), (ax + .06, a0 + .06), (ax - .10, a1), (-1, a1)], .02), 1.), .055, S)
        bol(lambda V: np.where(on(V), cokgen(g.u(V), V[:, 2], [(.80, .19), (1.04, .20), (1.15, .47), (1.07, .475), (.84, .33)], .018), 1.), .045, S)
        for i in range(4):
            z = a0 + (a1 - a0) * (i + .5) / 4; P = []
            for x in np.linspace(-1, 1, 11) * (ax + .04 - .13 * i / 4): p, _ = isin(g, (x, L + .3, z), (0, -1, 0)); P.append((x, p[1] - .022, z))
            k.tube(P, .006, PR, 6, 2)
        # kaput hava çıkışları (yarıklı), ön çamurluk arkası ve arka teker önü ağızları
        hv = [(.19, 1.16), (.41, 1.06), (.45, 1.20), (.25, 1.34)]; bol(lambda V: np.where(V[:, 2] > .6, cokgen(np.abs(V[:, 0]), V[:, 1], hv, .015), 1.), .030, S)
        for sx in (-1, 1):
            for i in range(3):
                c = np.array((.325, 1.135 + .055 * i)); e = np.array((.105 - .006 * i, -.046)); P = [isin(g, (sx * (c[0] + e[0] * q), c[1] + e[1] * q, 1.6), (0, 0, -1)) for q in (-1, 0, 1)]; k.tube([p - n * .010 for p, n in P], .009, CB, 6, 2)
        yv = lambda V, nk, r: np.where(np.abs(V[:, 0]) > .6, cokgen(V[:, 1], V[:, 2], nk, r), 1.)
        bol(lambda V: yv(V, [(.875, .40), (.835, .60), (.775, .64), (.80, .40)], .012), .030, S); bol(lambda V: yv(V, [(-.72, .42), (-.86, .56), (-.90, .70), (-.80, .70), (-.68, .52)], .014), .035, S)
        # arka: tampon köşesinde dik yarık, altta koyu difüzör bölgesi
        bol(lambda V: np.where(on(V), 1., cokgen(g.u(V), V[:, 2], [(1.00, .46), (1.07, .45), (1.15, .635), (1.07, .635)], .012)), .030, S)
        alt = lambda V: np.where(V[:, 1] < -1.75, smax(V[:, 2] - .435 - .045 * smooth(.47, .37, np.abs(V[:, 0])), g.u(V) - .90, k=.05), 1.)
        oluk(alt); bol(alt, .004, CB); bol(lambda V: V[:, 2] - .205, 0, CB)
        # derzler
        Zu = lambda V: g.kab(g.ky(.62, V[:, 1])) - t['yancam']['tavan'] + .028; a, b = t['kapilar'][0]
        oluk(lambda V: np.maximum(smax(V[:, 1] - .10 * np.clip(V[:, 2] - 1., 0, 1) - a - .06 * smooth(.3, .7, V[:, 2]) + .06, b - V[:, 1] - .10 * np.clip(.75 - V[:, 2], 0, 1), .27 - V[:, 2], V[:, 2] - Zu(V), k=.05), .4 - np.abs(V[:, 0])))
        ka, kb = t['kaput']; oluk(lambda V: smax(np.abs(V[:, 0]) - .50 - .13 * smooth(2.0, .9, V[:, 1]), ka - g.ky(V[:, 0], V[:, 1]), V[:, 1] + .25 * (np.abs(V[:, 0]) / W) ** 2.4 - kb, .5 - V[:, 2], k=.06))
        oluk(lambda V: smax(np.abs(V[:, 0]) - .60 - .05 * smooth(-1.6, -2.1, V[:, 1]), V[:, 1] + .66 - .12 * V[:, 0] ** 2, .79 - V[:, 2], k=.03))
        to, ta = t['tampon']; oluk(lambda V: smax(g.wy[0] + .2 - V[:, 1], V[:, 2] - to, k=.02)); oluk(lambda V: smax(V[:, 1] - g.wy[1] + .2, V[:, 2] - ta, k=.02))
        nesne(k, A, B, 'govde')
        for x0, x1 in ((.60, -.03), (.0, -.58)):   # silecekler
            P = [];
            for i in range(6): x = x0 + (x1 - x0) * i / 5; p, n = isin(g, (x, t['oncam'][1] - .02 - .05 * i / 5 - x * x * .17, 2.6), (0, 0, -1)); P.append(p + n * .010)
            k.tube(P, .008, S, 6, 2)
    def ekler(s, k):
        """iki ağda da olan parçalar: ön dudak, marşpiyel, difüzör kanatları, egzoz, arka kanat"""
        g = s; CB = plastik('#121315', .5); PR = PARLAK(); L = g.L
        def levha(dis, ic, z0, z1, mt):   # dış ve iç kenar çizgisi arasında kapalı levha
            n = len(dis); V = [(p[0], p[1], z) for p, q in zip(dis, ic) for p, z in ((p, z0), (p, z1), (q, z1), (q, z0))]; k.add(V, [(i * 4 + e, i * 4 + (e + 1) % 4, i * 4 + 4 + (e + 1) % 4, i * 4 + 4 + e) for i in range(n - 1) for e in range(4)] + [(3, 2, 1, 0), tuple(n * 4 - 4 + e for e in range(4))], mt, bevel=.004)
        X = np.linspace(-.90, .90, 15); Y = np.array([float(g.YO(np.array([x]), np.array([.17]))[0]) for x in X]); levha([(x, y + .050) for x, y in zip(X, Y)], [(x, y - .22) for x, y in zip(X, Y)], .122, .142, CB)
        for sx in (-1, 1):
            k.box((.010, .15, .045), (sx * .895, 1.79, .160), (0, 0, sx * .42), CB, .003)
            Y = np.linspace(-.89, .89, 9); D = [float(g.X(np.array([y]), np.array([.24]))[0]) + .022 for y in Y]; levha([(sx * d, y) for d, y in zip(D, Y)], [(sx * .72, y) for y in Y], .118, .150, CB)
        for x in (-.375, -.19, 0, .19, .375): k.box((.012, .44, .15), (x, -1.965, .225), (-.16, 0, 0), PR, .003)
        k.box((.075, .02, .030), (0, -2.192, .420), (0, 0, 0), stop('#6a0507', 2.2, '#a30f13'), .004)
        for sx in (-1, 1):   # egzoz: kalın ağızlı boru, içi siyah
            r, ri = .070, .058; o = torna(k, [(r - .004, 0), (r, .17), (r - .001, .222), (r - .005, .228), (ri + .001, .226), (ri, .215), (ri - .003, .06), (0, .06)], 18, (sx * .635, -1.965, .330), (math.pi / 2, 0, 0), duz('#8b8f96', .22, .95)); o.data.materials.append(SIYAH())
            for p in o.data.polygons: c = p.center; p.material_index = int(math.hypot(c[0] - sx * .635, c[2] - .330) < ri - .0005 and c[1] > -2.172)
        # arka kanat
        n = len(g.EG); xs = np.linspace(-.77, .77, 9 if not k.hi else 25); zk = lambda x: 1.185 - .030 * abs(x / .77) ** 3; V = [(x, -2.045 + y, zk(x) + z) for x in xs for z, y in g.EG]; m = len(xs)
        k.add(V, [(i * n + e, i * n + (e + 1) % n, (i + 1) * n + (e + 1) % n, (i + 1) * n + e) for i in range(m - 1) for e in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + e for e in range(n))], g.boya())
        for sx in (-1, 1):
            k.box((.014, .31, .115), (sx * .776, -2.045, 1.150), (0, 0, 0), PR, .005)
            V = [(sx * .40 + q * .009, y, z) for q in (-1, 1) for y, z in ((-1.86, .90), (-2.07, .90), (-2.10, 1.185), (-1.98, 1.185))]; k.add(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], PR, bevel=.003)

# ---------------------------------------------------------------- belediye otobüsü
class Otobus:
    """10,5 m alçak tabanlı otobüs; kapılar sağda (+X)"""
    def __init__(s): s.o = OLCU['otobus']; s.L = 5.25; s.R = .48; s.Ra = .55; s.wy = s.o['dingil']; s.xi = .74; s.t = {}; s.eg = egri([(.2, -.03), (.45, 0), (1.2, 0), (2., -.018), (2.7, -.06), (3., -.09)], .08); s.on = egri([(.2, 5.12), (.42, 5.22), (.75, 5.25), (1.1, 5.235), (1.8, 5.18), (2.5, 5.08), (3., 4.97)], .10); s.ar = egri([(.2, 5.15), (.45, 5.24), (.8, 5.25), (1.3, 5.235), (2.2, 5.20), (3., 5.14)], .10)
    ra = Oto.ra; kuyu = Oto.kuyu
    def alt(s, y): return .27 + .10 * smooth(3.6, 5.2, np.abs(y))
    def tam(s, P):
        x, y, z = P.T; a = np.abs(x); f = smax(a - 1.255 - s.eg(z) + .012 * smooth(4., 5.2, np.abs(y)), z - 2.86 + .05 * (a / 1.2) ** 2.5, k=.30); f = smax(f, y - s.on(z) + .26 * (a / 1.26) ** 2.8, k=.20); f = smax(f, -y - s.ar(z) + .10 * (a / 1.26) ** 3, k=.16); f = smax(f, s.alt(y) - z, k=.05)
        f = f - .012 * np.exp(-(np.maximum(s.ra(y, z) - s.Ra, 0) / .05) ** 2) * (z < 1.3)
        for y0, y1, w in ((1.2, 3.3, .88), (-3.9, -1.7, .88)): f = smin(f, smax(a - w + .25 * np.maximum(z - 2.86, 0), y0 - y + .4 * (z - 2.9), y - y1 + .4 * (z - 2.9), z - 3.04, 2.5 - z, k=.12), k=.05)
        return f
    def __call__(s, P): return s.tam(P)
    def u(s, P): return np.abs(P[:, 0]) + .85 * np.maximum(s.L - .06 - np.abs(P[:, 1]), 0)
    KAPI = ((3.52, 4.66), (-.62, .62))
    def yuksek(s, k):
        g = s; A = ag_cikar(g, (-1.35, -5.35, .15), (1.35, 5.35, 3.12), k.h); S, B = SIYAH(), boya(); C = plastik()
        A = davlumbaz(k, g, A, duz('#0c0c0d', .95)); kapi = lambda V, p=0.: np.where(V[:, 0] > .9, np.minimum(*[kutu2(V[:, 1], V[:, 2], a, b, .40, 2.44, .05) for a, b in g.KAPI]) + p, 1.)
        def sil(V): x, y, z = V.T; q = (y + 40) % .82 - .41; t = .16 + .42 * smooth(1.5, 2.4, z); return np.clip(t - .26 * smooth(.03, -.03, kutu2(q, z, -.20, .20, .8, 1.62, .08)) * (np.abs(x) > 1) + .25 * smooth(.02, 0, np.abs(z - 2.18) - .012) * (np.abs(x) > 1), .02, 1)
        def cam(ic, cm): c, cer, kn = kes(ic, cm); nesne(k, cer, PARLAK()); nesne(k, duvar(kn, .005), S); nesne(k, it(c, .004), camm(), 'cam', sil(c[0]))
        # kapılar: siyah kasalı iki kanat, boydan cam
        ic, A, kn = kes(A, kapi(A[0])); ic = it(ic, .03); nesne(k, duvar(kn, .03), S); V = ic[0]; q = np.full(len(V), 1.)
        for a, b in g.KAPI:
            m = (a + b) / 2
            for y0, y1 in ((a, m), (m, b)): q = np.minimum(q, kutu2(V[:, 1], V[:, 2], y0 + .055, y1 - .055, .56, 2.36, .05))
        cam(ic, q)
        for a, b in g.KAPI:
            m = (a + b) / 2; k.box((.02, .016, 2.0), (1.232, m, 1.42), mat=S, bevel=0)
            for s_ in (-1, 1): k.tube([(1.232, m + s_ * .09, .95), (1.262, m + s_ * .09, 1.0), (1.255, m + s_ * .09, 1.65), (1.215, m + s_ * .09, 1.7)], .013, duz('#e0b51c', .4), 6, 2)
        # yan camlar
        def bant(V): x, y, z = V.T; ar = -4.75 if True else 0; f = kutu2(y, z, ar, 4.70, 1.10, 2.40, .09); return np.where(np.abs(x) > .95, np.where(x > 0, np.maximum(f, .07 - kapi(V)), f), 1.)
        ic, A, _ = kes(A, bant(A[0])); V = ic[0]; y = V[:, 1]; d = [-3.45, -2.1, -.78, .78, 2.1, 3.36]; q = bant(V) + .03
        for y0 in d: q = np.maximum(q, .032 - np.abs(y - y0))
        cam(ic, q); A, ol = derz(A, lambda V: bant(V) - .012, .005, .006); nesne(k, ol, S)
        for sx in (-1, 1):   # açılır üst cam çizgisi
            for y0, y1 in zip([-4.72] + d, d + [4.68]):
                if sx > 0 and any(y0 < b and y1 > a for a, b in g.KAPI): continue
                p, n = isin(g, (sx * 1.6, (y0 + y1) / 2, 2.05), (-sx, 0, 0)); k.box((.008, y1 - y0 - .08, .022), p, mat=PARLAK(), bevel=.002)
        # ön cam + tabela
        on = lambda V: np.where(V[:, 1] > 4.2, kutu2(g.u(V), V[:, 2], -1.32, 1.32, 1.06, 2.70, .12), 1.); ic, A, _ = kes(A, on(A[0])); V = ic[0]; cam(ic, np.maximum(on(V) + .035, V[:, 2] - 2.38)); A, ol = derz(A, lambda V: on(V) - .01, .005, .006); nesne(k, ol, S)
        p, n = isin(g, (0, 6, 2.53), (0, -1, 0)); k.box((1.5, .03, .20), p + n * .001, (math.atan2(n[2], n[1]), 0, 0), duz('#0a0a0b', .25), .01); R = random.Random(4)
        for i, h in enumerate('KENT  MERKEZİ'.replace(' ', ' ')):
            if h != ' ':
                from malzeme import text; text(k, h, .125, p + (.53 - i * .088, .024, 0), (math.pi / 2 - math.atan2(n[2], n[1]) * 0, 0, math.pi), duz('#ffae2e', .5, 0, 3.), .002)
        # arka cam, motor ızgarası
        ab = lambda V: np.where(V[:, 1] < -4.6, kutu2(V[:, 0], V[:, 2], -.98, .98, 1.55, 2.45, .10), 1.); ic, A, _ = kes(A, ab(A[0])); cam(ic, ab(ic[0]) + .035)
        mo = lambda V: np.where(V[:, 1] < -4.6, kutu2(V[:, 0], V[:, 2], -.62, .62, .78, 1.12, .03), 1.); ic, A, kn = kes(A, mo(A[0])); nesne(k, it(ic, .03), S); nesne(k, duvar(kn, .03), S)
        for i in range(8): p, n = isin(g, (0, -6, .80 + .041 * i + .012), (0, 1, 0)); k.box((1.24, .03, .012), p + (0, .015, 0), (-.5, 0, 0), C, .003)
        # farlar, stoplar
        F = [(.74, .66), (1.12, .66), (1.30, .74), (1.30, .86), (1.12, .90), (.76, .84)]; fs = lambda V: np.where(V[:, 1] > 0, cokgen(g.u(V), V[:, 2], F, .04), 1.); ic, A, kn = kes(A, fs(A[0])); nesne(k, it(ic, .05), duz('#1a1c1f', .3)); nesne(k, duvar(kn, .05), S); far_yap(k, g, .74, 1.30, .775, F)
        st = lambda V: np.where(V[:, 1] < -4.6, np.minimum(np.minimum(kutu2(np.abs(V[:, 0]), V[:, 2], .92, 1.10, .82, .98, .03), kutu2(np.abs(V[:, 0]), V[:, 2], .92, 1.10, 1.01, 1.17, .03)), kutu2(np.abs(V[:, 0]), V[:, 2], .92, 1.10, 1.20, 1.34, .03)), 1.); ic, A, kn = kes(A, st(A[0])); nesne(k, duvar(kn, .008), S); hl, A, _ = kes(A, st(A[0]) - .018); nesne(k, hl, S); V = ic[0]; a, b, _ = kes(ic, V[:, 2] - .995); nesne(k, it(a, .008), stop()); a, b, _ = kes(b, b[0][:, 2] - 1.185); nesne(k, it(a, .008), duz('#d9801a', .15, 0, 1.2, .5)); nesne(k, it(b, .008), stop())
        for yy in (2.25, -2.8):
            for xx in (-.42, .42): k.cyl(.27, .02, (xx, yy, 3.04), (0, 0, 0), C, 14, .006); k.cyl(.235, .012, (xx, yy, 3.052), (0, 0, 0), S, 14, 0); k.cyl(.07, .02, (xx, yy, 3.056), (0, 0, 0), C, 8, 0); [k.box((.46, .018, .008), (xx, yy, 3.06), (0, 0, math.pi * i / 4), C, 0) for i in range(4)]
        # etek, tampon, bakım kapakları
        ic, A, _ = kes(A, A[0][:, 2] - .36 - .06 * smooth(4., 5.1, np.abs(A[0][:, 1]))); nesne(k, ic, C); D = [lambda V: smax(4.55 - V[:, 1], V[:, 2] - 1.0 + .0 * V[:, 0], k=.03), lambda V: smax(V[:, 1] + 4.72, V[:, 2] - .70, k=.03), lambda V: np.where(V[:, 1] < -4.6, kutu2(V[:, 0], V[:, 2], -.86, .86, .74, 1.47, .04), 1.)]
        for y0, y1 in ((-4.6, -3.4), (-2.1, -.72), (.72, 2.1)): D.append(lambda V, y0=y0, y1=y1: np.where(np.abs(V[:, 0]) > 1., kutu2(V[:, 1], V[:, 2], y0, y1, .42, .98, .02), 1.))
        for sf in D: A, ol = derz(A, sf, .004, .008); ol and nesne(k, ol, DERZ())
        nesne(k, A, B, 'govde')
        for sx in (-1, 1):
            for y in (-4.2, -1.4, 1.4, 4.85): p, n = isin(g, (sx * 1.6, y, .62), (-sx, 0, 0)); k.box((.012, .10, .035), p, mat=duz('#e08a1c', .2, coat=.4), bevel=.005)
        for x0, x1 in ((.95, .10), (-.02, -.88)):
            P = [isin(g, (x0 + (x1 - x0) * i / 5, 6, 1.10 + .07 * i / 5), (0, -1, 0)) for i in range(6)]; k.tube([p + n * .02 for p, n in P], .011, S, 6, 2)
        for z, y in ((.545, 1), (.60, -1)): plaka(k, g, y, z)
    def ayna(s, k):
        for sx in (-1, 1): p, n = isin(s.tam, (sx * 1.02, 6., 2.62), (0, -1, 0)); c = np.array((sx * 1.36, 5.24, 2.06)); k.tube([p - n * .03, p + (sx * .12, .17, .06), (sx * 1.35, 5.27, 2.55), c + (0, 0, .18)], .020, SIYAH(), 6, 2); k.box((.20, .10, .40), c, (0, 0, -sx * .25), plastik('#17181a', .5), .04, taper=.92); k.hi and k.box((.16, .01, .34), c - np.array((sx * .012, .048, 0)), (0, 0, -sx * .25), duz('#59636a', .05, .6), .01)
def ekler(k, g, ad):
    if ad == 'spor': return g.ekler(k)
    p, n = isin(g.tam, (0, 0 if ad == 'otobus' else -.95 if ad != 'kompakt' else -1.25, 2.6), (0, 0, -1)) if ad != 'otobus' else (0, 0)
    if ad in ('sedan', 'taksi', 'kompakt'): k.box((.035, .15, .055), p + np.array((0, -.02, .018)), (-.28, 0, 0), PARLAK(), .012, taper=.35)
    if ad == 'taksi':
        q, _ = isin(g.tam, (0, -.30, 2.6), (0, 0, -1)); k.box((.46, .15, .025), q + np.array((0, 0, .008)), mat=SIYAH(), bevel=.006); k.box((.42, .12, .105), q + np.array((0, 0, .07)), mat=duz('#f0c53a', .35, 0, 1.2), bevel=.018, taper=.86)
        if k.hi:
            for s in (-1, 1): 
                for i in range(8): k.box((.022, .004, .022), q + np.array((-.135 + i * .0386, s * .0565, .055 + .024 * (i % 2))), mat=duz('#101010', .5), bevel=0)
HASSAS = float(os.environ.get('ARAC_H', .0125))
def arac(tur, ucgen=None):
    """varlık kuran işlev döndürür: arac('sedan')(k)"""
    n = ucgen or 4000; f = lambda k: oto(k, tur, n); f.__doc__ = tur; return f

# ---------------------------------------------------------------- tekerlek
@mat
def lastik():
    m = M('arac_lastik'); n = m.noise(12, 5, .7); return m.done(m.mix(hx('#141415'), hx('#2b2926'), n), .82, 0, m.bump(m.noise(220, 2), .15, .002))
@mat
def jant(col='#a9adb2', r=.26, me=.85): m = M('arac_jant'); n = m.noise(8, 5, .7); return m.done(m.mix(hx(col), hx('#4b463f'), m.ramp(n, [(.5, 0.), (.9, .5)])), r, me)
TEKER = {'teker_kompakt': (.31, .195, .205, 7, 'tek'), 'teker_sedan': (.33, .215, .232, 5, 'cift'), 'teker_kamyonet': (.39, .255, .235, 6, 'kalin'), 'teker_otobus': (.48, .28, .29, 0, 'sac'), 'teker_spor': (.345, .250, .262, 10, 'ince')}   # yarıçap, en, jant yarıçapı, kol, biçim
def torna(k, prof, sg, loc, R, mt):
    """uçları açık döner yüzey (Kit.lathe uçları kapatır)"""
    n = sg * 3 if k.hi else sg; V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new('t'); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bm.to_mesh(me); bm.free(); return k.add(me, None, mt, loc, R)
def teker(ad):
    def kur(k):
        r, w, j, n, tip = TEKER[ad]; h = w / 2; R = (0, math.pi / 2, 0); hi = k.hi; sg = 28
        # lastik: yanak şişkin, omuz yuvarlak
        torna(k, [(j - .004, -h * .80), (j + .012, -h * .92), (j + (r - j) * .45, -h), (r - .022, -h * .93), (r - .005, -h * .74), (r, -h * .4), (r, h * .4), (r - .005, h * .74), (r - .022, h * .93), (j + (r - j) * .45, h), (j + .012, h * .92), (j - .004, h * .80)] if not hi else [(j - .004, -h * .80), (j + .012, -h * .92), (j + (r - j) * .45, -h), (r - .022, -h * .93), (r - .005, -h * .74)] + [(r - (.007 if abs(abs(q) - .44) < .05 or abs(q) < .05 else 0), h * q) for q in np.linspace(-.66, .66, 33)] + [(r - .005, h * .74), (r - .022, h * .93), (j + (r - j) * .62, h * .995), (j + (r - j) * .60, h * 1.012), (j + (r - j) * .42, h * 1.012), (j + (r - j) * .40, h), (j + .012, h * .92), (j - .004, h * .80)], sg, (0, 0, 0), R, lastik())
        if hi:   # omuz dişleri
            for i in range(72):
                a = 2 * math.pi * i / 72
                for s in (-1, 1): k.box((h * .22, .004, .012), (s * h * .69, math.cos(a) * (r - .0092), math.sin(a) * (r - .0092)), (a - math.pi / 2, 0, 0), SIYAH(), 0)
        J = jant() if tip != 'sac' else jant('#8e9194', .45, .5); J = jant('#33363b', .3, .8) if tip == 'ince' else J; KY = duz('#1b1c1e', .55, .4); d0 = h * .30   # d0: arka plan derinliği
        if tip != 'sac':
            torna(k, [(j - .022, d0 - .03), (j - .020, h * .62), (j - .012, h * .80), (j - .006, h * .90), (j + .005, h * .90), (j + .007, h * .76)], sg, (0, 0, 0), R, J); torna(k, [(j - .015, d0 - .045), (.03, d0 - .045)], sg, (0, 0, 0), R, KY)
            torna(k, [(j * .80, d0 - .035), (j * .80, d0 - .022), (j * .42, d0 - .022), (j * .40, d0 - .010), (.0, d0 - .010)], sg, (0, 0, 0), R, duz('#77797b', .35, .9))
            z1 = h * .62; w0, w1 = {'tek': (.030, .038), 'cift': (.020, .021), 'kalin': (.042, .050), 'ince': (.019, .024)}[tip]
            for i in range(n):
                for y in ((-1, 1) if tip == 'cift' else (0,)):
                    a = 2 * math.pi * i / n + math.pi / 2; V = []; m = 7 if hi else 3; F = []
                    for q in range(m + 1):
                        t = q / m; rr_ = .035 + (j - .014 - .035) * t; b = a + y * (.20 - .02 * t + .10 * t * t) * (1 if t > 0 else .8); zz = z1 + .012 + (h * .84 - z1 - .012) * t ** 1.6 - .010 * math.sin(math.pi * t); ww = (w0 + (w1 - w0) * t) / 2 * (1 + .25 * (2 * t - 1) ** 4); c, s_ = math.cos(b), math.sin(b)
                        for ofs, dz in ((-1.25, -.026), (-1, 0), (1, 0), (1.25, -.026)): V.append((zz + dz, c * rr_ - s_ * ofs * ww, s_ * rr_ + c * ofs * ww))
                    for q in range(m):
                        for e in range(3): F.append((q * 4 + e, q * 4 + e + 1, q * 4 + e + 5, q * 4 + e + 4))
                    k.add(V, F, J, smooth_=False) if not hi else k.add(V, F, J, bevel=.004)
            torna(k, [(.066, z1 - .022), (.064, z1 + .004), (.052, z1 + .014), (.030, z1 + .016), (.027, z1 + .021), (0, z1 + .022)], 14, (0, 0, 0), R, J)
            if tip == 'ince':   # disk delikleri (kaliper dönmez: ayrı varlık, kaliper())
                if hi:
                    for i in range(48): a = 2 * math.pi * (i // 2 + .5 * (i % 2)) / 24; k.cyl(.0045, .003, (d0 - .0215, math.cos(a) * j * (.70 if i % 2 else .55), math.sin(a) * j * (.70 if i % 2 else .55)), R, SIYAH(), 5, 0)
            if hi:
                for i in range(5): a = 2 * math.pi * i / 5 + .3; k.cyl(.0075, .016, (z1 + .010, math.cos(a) * .045, math.sin(a) * .045), R, KY, 6, .001)
                k.cyl(.024, .004, (z1 + .022, 0, 0), R, PARLAK(), 16, .001); tip != 'ince' and k.box((.05, .055, .11), (d0 - .005, -j * .62, .03), (.0, 0, 0), duz('#8c1f1a', .4), .012)
        else:
            torna(k, [(j + .007, h * .78), (j + .004, h * .92), (j - .012, h * .90), (j - .020, h * .66), (j - .045, h * .40), (j - .085, h * .34), (.125, h * .46), (.105, h * .50), (.100, h * .86), (.085, h * .96), (0, h * .98)], sg, (0, 0, 0), R, J)
            if hi:
                for i in range(10): a = 2 * math.pi * i / 10; k.cyl(.014, .035, (h * .54, math.cos(a) * .15, math.sin(a) * .15), R, KROM(), 6, .002)
                for i in range(8): a = 2 * math.pi * (i + .5) / 8; k.cyl(.022, .006, (h * .40, math.cos(a) * (j - .075), math.sin(a) * (j - .075)), R, SIYAH(), 10, 0)
        torna(k, [(j, -h * .78), (j - .02, -h * .5), (.02, -h * .5)], sg if hi else 14, (0, 0, 0), R, duz('#101011', .8)); return {}
    kur.__doc__ = ad; return kur
def kaliper(ad):
    """renkli fren kaliperi: tekerle aynı merkez, tekerle dönmez (OTO kaydında kaliper: 'kaliper_spor')"""
    def kur(k):
        r, w, j, n, tip = TEKER[ad]; d0 = w / 2 * .30; hi = k.hi
        V = []; KA = duz('#c8261a', .35, coat=.5); q = 10 if hi else 4
        for i in range(q + 1):
            a = math.radians(-38 + 76 * i / q) + math.pi
            for rr_, x in ((j * .56, d0 - .02), (j * .58, d0 + .022), (j * .86, d0 + .022), (j * .90, d0 - .02)): V.append((x, math.cos(a) * rr_, math.sin(a) * rr_))
        k.add(V, [(i * 4 + e, i * 4 + e + 1, i * 4 + e + 5, i * 4 + e + 4) for i in range(q) for e in range(3)] + [(3, 2, 1, 0), tuple(q * 4 + e for e in range(4))], KA, bevel=.005)
        return {}
    kur.__doc__ = 'kaliper'; return kur
TEKERLER = {**{ad: (512, teker(ad), 1500, .012) for ad in TEKER}, 'kaliper_spor': (128, kaliper('teker_spor'), 120, .012)}
TASLAK['otobus'] = {}
ARACLAR = {**{ad: (1024, arac(ad, {'otobus': 4300}.get(ad)), 6800, .05, 'uv') for ad in ('kompakt', 'sedan', 'kamyonet', 'otobus', 'taksi')}, 'spor': (2048, arac('spor', 5600), 9000, .05, 'uv'), **TEKERLER}
