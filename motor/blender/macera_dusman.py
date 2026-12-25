"""Macera oyununun düşmanları (MACERA içinde gelir). Baş +Y, yer z=0. Parçalar oyunda ayrı oynatılır: motor/js/maceraDusman.js"""
from lib import *
from malzeme import *

@mat
def deri(ust, alt, benek=None, rough=.42, sik=5., esik=.22):   # canlı derisi: sırt koyu, karın açık, istenirse benek
    m = M('deri'); nz = m.normal('Z'); n = m.noise(4, 5, .6); x = m.math('ADD', m.math('MULTIPLY', nz, .5), m.math('ADD', .38, m.math('MULTIPLY', n, .24)))
    c = m.mix(hx(alt), hx(ust), m.ramp(x, [(.30, 0.), (.58, 1.)])); c = m.hsv(c, .5, 1., m.math('ADD', .78, m.math('MULTIPLY', n, .44))); p = m.voro(sik, rnd=.9)
    if benek: c = m.mix(c, hx(benek), m.math('MULTIPLY', m.ramp(p, [(esik, 1.), (esik + .05, 0.)]), m.ramp(nz, [(.05, 0.), (.3, 1.)])))
    c = m.mix(c, m.hsv(c, .5, 1.1, .45), m.ramp(m.ao(.10), [(.35, .85), (.85, 0.)]))   # kıvrım gölgesi
    return m.done(c, m.math('ADD', rough - .06, m.math('MULTIPLY', n, .16)), 0, m.bump(m.noise(46, 3, .6), .28, .012), coat=.3)
@mat
def kanatkin(a='#0f6e5c', b='#b5752a'):   # sert ve parlak böcek kabuğu: yeşilden bakıra döner, boyuna ince oluklar
    m = M('kin'); nz = m.normal('Z'); n = m.noise(3, 4); c = m.mix(hx(b), hx(a), m.ramp(m.math('ADD', nz, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), .5)), [(.05, 0.), (.75, 1.)]))
    w = m.wave(5.2, .25, m.co((1, .02, .02)), 1); c = m.mix(c, m.hsv(c, .5, 1.1, .45), m.ramp(w, [(.0, .75), (.3, 0.)])); c = m.mix(c, hx('#120d08'), m.ramp(m.ao(.08), [(.3, .8), (.8, 0.)]))
    return m.done(c, .24, .35, m.bump(m.ramp(w, [(.0, 0.), (.35, 1.)]), .35, .012), coat=.5)
@mat
def sarmal(a='#c98a4a', b='#6b3d1f', c_='#efdcae'):   # salyangoz kabuğu: büyüme çizgileri ve yosun
    m = M('sarmal'); n = m.noise(3.5, 5); f = m.noise(16, 4, .7); c = m.mix(hx(a), hx(b), m.ramp(n, [(.38, 0.), (.62, 1.)])); c = m.mix(c, hx(c_), m.ramp(m.voro(7, rnd=1), [(.12, .9), (.2, 0.)]))
    c = m.mix(c, hx('#2a180c'), m.ramp(m.ao(.12), [(.3, .95), (.85, 0.)])); c, r, b_ = mossed(m, c, .34, m.bump(f, .3, .015), .72, .9, 3.); return m.done(c, r, 0, b_, coat=.3)

def goz(k, p, r, d=(0, 1, 0), iris='#d98a1c', kapak=None, kiz=0., s=1):
    """d'ye bakan göz: ak, iris, bebek, ışık noktası; kapak verilirse üst göz kapağı, kiz>0 çatık"""
    p, d = Vector(p), Vector(d).normalized(); N = 3 if r > .06 else 2; k.ball(r, p, plain('#f7f1e2', .12, 0, .02), sub=N); k.ball(r * .70, p + d * r * .42, plain(iris, .15, 0, .05), sub=2); k.ball(r * .50, p + d * r * .66, plain('#0a0706', .08, 0, .02), sub=2)
    k.ball(r * .15, p + d * r * 1.02 + Vector((s * r * .2, 0, r * .3)), plain('#ffffff', .1, 0, .0), sub=1)
    if kapak: q = (-d).to_track_quat('Y', 'Z').to_euler(); k.lathe([(r * 1.13, .0), (r * 1.08, r * .45), (r * .72, r * .90), (0, r * 1.14)], 12, p, (q[0] - .42, s * kiz, q[2]), kapak)

def bocek(k):   # geyik böceği: parlak kın kanat, kıskaçlı baş
    K, D, P = kanatkin(), plain('#1d1512', .28), kanatkin('#15493f', '#7a4a1c')
    for s in (-1, 1): k.ball(.40, (s * .035, -.16, .33), K, (.92, 1.28, .82), 3, (0, 0, s * .03))
    k.ball(.37, (0, -.14, .24), D, (1.04, 1.22, .55), 3); k.tube([(0, -.64, .42), (0, -.42, .602), (0, -.15, .664), (0, .10, .625)], [.008, .012, .012, .010], D, 5, 3)
    k.ball(.30, (0, .30, .33), P, (1.16, .62, .80), 3); k.lathe([(.325, -.02), (.35, 0), (.325, .02)], 20, (0, .20, .33), (math.pi / 2, 0, 0), D, scale=(1., .80, 1.)); k.ball(.19, (0, .52, .29), D, (1.25, .85, .8), 3)
    for s in (-1, 1):
        k.tube([(s * .10, .62, .27), (s * .25, .80, .31), (s * .23, 1.00, .36), (s * .07, 1.09, .39)], [.055, .05, .036, .008], plain('#4a2414', .22), 7, 3); k.lathe([(.028, 0), (0, .09)], 5, (s * .23, .88, .33), (0, -s * 1.3, 0), plain('#4a2414', .22))
        goz(k, (s * .17, .60, .38), .088, (s * .45, 1, .12), '#e8a92a', P, .42, s); k.tube([(s * .19, .58, .30), (s * .36, .74, .42), (s * .44, .70, .50)], .013, D, 5, 2); k.ball(.034, (s * .44, .70, .51), plain('#c98a3a', .4), sub=1)
def bocekbacak(k):   # bir yandaki üç bacak (x+)
    D = plain('#2a1a14', .3)
    for y, a in ((.24, .30), (-.08, .02), (-.40, -.30)): k.tube([(.22, y, .24), (.46, y + a * .35, .36), (.60, y + a * .75, .20), (.66, y + a, .03), (.76, y + a * 1.15, .015)], [.055, .058, .034, .026, .012], D, 7, 2)

def salyangoz(k):   # yumuşak gövde; kabuk ayrı parça
    G = deri('#8f8a55', '#e3d3a0', '#5f6136', .3, 9., .16); k.tube([(0, -.72, .03), (0, -.45, .09), (0, -.05, .13), (0, .28, .16), (0, .46, .34), (0, .52, .52)], [.03, .12, .19, .185, .15, .15], G, 14, 3); k.ball(.30, (0, -.10, .05), G, (.86, 2.0, .22), 3); k.ball(.175, (0, .55, .56), G, (1., 1.08, .92), 3)
    k.tube([(-.10, .69, .50), (-.04, .728, .475), (.05, .728, .475), (.11, .69, .505)], .012, plain('#3a2a18', .5), 5, 2)
    for s in (-1, 1): k.tube([(s * .08, .56, .66), (s * .14, .60, .80), (s * .17, .64, .92)], [.045, .036, .04], G, 7, 2); goz(k, (s * .175, .66, .97), .088, (s * .22, 1, 0), '#7a5a24', G, .15, s); k.tube([(s * .09, .68, .57), (s * .16, .82, .54)], [.022, .012], G, 5, 1)
def kabuk(k):   # sarmal kabuk: merkezi (0, -.16, .52)
    A = 2.6 * 2 * math.pi; a1 = -math.pi / 2; R = lambda q: .30 * math.exp(-.115 * q); n = 30; P = []; W = []
    for i in range(n): q = A * (1 - i / (n - 1)); rc = R(q); a = a1 - q; P.append((.05 * math.sin(i * .2), -.16 + rc * math.cos(a), .52 + rc * math.sin(a))); W.append(rc * .47 + .012)
    P += [(0, -.02, .20), (0, .10, .22)]; W += [.165, .175]; S = sarmal(); k.tube(P, W, S, 14, 1); k.ball(.20, (0, -.16, .52), S, (.62, 1, 1), 3)

def kurbaga(k, z=False):   # z: havadaki duruş
    G = deri('#5d9a24', '#ecdf9c', '#2f5e18', .24, 5.5, .20); B = deri('#efe2a6', '#efe2a6'); a = .10 if z else .34
    k.ball(.34, (0, -.08, .34), G, (1.05, 1.20, .84), 3, (a, 0, 0)); k.ball(.27, (0, .04, .28), B, (.98, 1.06, .80), 3, (a, 0, 0)); k.ball(.29, (0, .26, .50), G, (1.22, 1., .70), 3); k.ball(.20, (0, .36, .38), B, (1.15, .82, .72), 3)
    k.tube([(-.31, .38, .50), (-.20, .52, .455), (0, .575, .445), (.20, .52, .455), (.31, .38, .50)], .014, plain('#35300f', .5), 5, 3)
    for s in (-1, 1):
        k.ball(.125, (s * .19, .31, .68), G, (1, 1, 1), 3); goz(k, (s * .20, .37, .70), .105, (s * .35, 1, .05), '#e2951c', G, .12, s); k.ball(.018, (s * .05, .545, .53), plain('#2f4012', .5), sub=1)
        if z:
            k.tube([(s * .22, -.28, .30), (s * .36, -.52, .34), (s * .24, -.80, .20), (s * .30, -1.02, .10)], [.14, .10, .055, .04], G, 9, 3); k.tube([(s * .20, .20, .28), (s * .32, .42, .22), (s * .34, .56, .26)], [.07, .05, .04], G, 7, 2); F = ((s * .30, -1.02, .10), -1.)
            H = ((s * .34, .56, .26), .6)
        else:
            k.ball(.20, (s * .33, -.16, .21), G, (.62, 1.25, 1.), 3, (.35, 0, 0)); k.tube([(s * .36, -.34, .10), (s * .42, -.10, .045), (s * .46, .10, .035)], [.06, .05, .04], G, 7, 2); k.tube([(s * .22, .18, .32), (s * .33, .26, .18), (s * .31, .36, .045)], [.08, .055, .045], G, 8, 2); F = ((s * .46, .10, .035), 1.); H = ((s * .31, .36, .045), .75)
        for (p, u) in (F, H):
            for t in (-.55, 0, .55): e = Vector(p) + Vector((math.sin(t + s * .25) * .17, math.cos(t + s * .25) * .17 * u, -.01)); k.tube([p, tuple(e)], [.026, .018], G, 5, 1); k.ball(.032, tuple(e), G, (1, 1, .6), 1)

def tirtil(k):   # baş; boğumlar ayrı parça
    G = deri('#c8501e', '#f0b050', None, .3); D = plain('#2a1510', .35); k.ball(.25, (0, 0, .27), G, (1.06, .96, 1.), 3); k.ball(.052, (0, .245, .25), deri('#e0803a', '#e0803a'), sub=2); k.tube([(-.09, .225, .155), (0, .235, .13), (.09, .225, .155)], .012, D, 5, 2)
    for s in (-1, 1):
        goz(k, (s * .115, .185, .33), .092, (s * .25, 1, .05), '#4c7a1e', G, .32, s); k.tube([(s * .09, .02, .49), (s * .15, .06, .64), (s * .22, .12, .70)], [.020, .015, .012], D, 6, 2); k.ball(.042, (s * .22, .12, .71), plain('#f0b030', .3), sub=2)
def tirtilbogum(k):
    G = deri('#79a823', '#e6e08a', None, .32); T = plain('#e0701c', .4); k.ball(.215, (0, 0, .235), G, (1.08, .82, 1.), 3); k.lathe([(.205, -.03), (.232, 0), (.205, .03)], 18, (0, 0, .235), (math.pi / 2, 0, 0), plain('#3d5c14', .4), scale=(1.03, .97, 1))
    for s in (-1, 1): k.ball(.05, (s * .215, .02, .27), T, (.45, 1, 1), 2); k.lathe([(.045, 0), (.03, -.06), (.036, -.09)][::-1], 7, (s * .12, 0, .09), (0, 0, 0), plain('#2a1510', .4))
    for i, a in enumerate((-.55, -.2, .2, .55)): k.lathe([(.013, 0), (.008, .10), (0, .17)], 4, (math.sin(a) * .2, .03 * (-1) ** i, .235 + math.cos(a) * .2), (.18 * (-1) ** i, a, 0), plain('#f3e6a8', .6))

def kutukcuk(k):   # huysuz ağaç kütüğü; ayaklar ayrı parça
    B = bark('#80624a', '#35251a', .45); w = lambda a, z: 1 + .05 * math.sin(3 * a + 1) + .03 * math.sin(8 * a); k.lathe([(0, .10), (.27, .10), (.34, .17), (.32, .38), (.315, .56), (.36, .68), (.34, .715)], 20, mat=B, wob=w); k.lathe([(.335, .70), (.2, .725), (0, .72)], 20, mat=endgrain(), wob=w)
    for s in (-1, 1):
        goz(k, (s * .125, .29, .46), .098, (s * .12, 1, 0), '#f0a81e', None, 0, s); k.tube([(s * .27, .27, .61), (s * .14, .365, .575), (s * .02, .36, .505)], [.035, .052, .036], B, 7, 2)
        k.tube([(s * .31, .02, .42), (s * .47, .10, .36), (s * .55, .22, .44)], [.05, .036, .024], B, 7, 2)
        for t in (-.5, .5): k.tube([(s * .55, .22, .44), (s * (.55 + t * .10), .30, .52)], [.02, .009], B, 5, 1)
    k.tube([(0, .30, .36), (.01, .43, .37), (.02, .52, .40)], [.055, .042, .026], B, 7, 2); k.tube([(-.16, .305, .225), (-.06, .335, .255), (.06, .335, .255), (.16, .305, .225)], .030, plain('#140c08', .6), 6, 2)
    for x in (-.07, .06): k.box((.035, .03, .045), (x, .352, .262), mat=plain('#e9dcb8', .4), bevel=.008)
    L = deri('#5c9a1e', '#a8cf4a', None, .4); k.tube([(-.10, -.05, .70), (-.12, -.04, .84), (-.08, -.02, .95)], [.022, .018, .012], plain('#5f7f24', .5), 6, 2); k.ball(.13, (-.19, -.02, .98), L, (1, .55, .14), 2, (0, .45, .2)); k.ball(.15, (.05, .0, 1.02), L, (1, .55, .14), 2, (0, -.5, -.2))
    for a, z in ((2.6, .3), (4.2, .5)): k.lathe([(0, 0), (.12, .01), (.10, .04), (0, .055)], 10, (.32 * math.cos(a), .32 * math.sin(a), z), mat=mushcap('#d98a2e', False))
def kutukayak(k): B = bark('#80624a', '#35251a', .6); k.ball(.125, (0, .05, .075), B, (.95, 1.45, .62), 3); k.tube([(0, 0, .08), (0, -.01, .24)], [.075, .07], B, 8, 1)

DUSMANLAR = {'bocek': (512, bocek, 2400, .02), 'bocekbacak': (128, bocekbacak, 360, .02), 'salyangoz': (512, salyangoz, 2200, .02), 'kabuk': (512, kabuk, 1300, .03), 'kurbaga': (512, kurbaga, 2600, .02), 'kurbagaz': (512, lambda k: kurbaga(k, True), 2600, .02),
    'tirtil': (256, tirtil, 1500, .02), 'tirtilbogum': (256, tirtilbogum, 520, .02), 'kutukcuk': (512, kutukcuk, 2400, .02), 'kutukayak': (128, kutukayak, 200, .02)}
