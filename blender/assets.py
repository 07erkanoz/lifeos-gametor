"""Yosun Postası'na özgü varlıklar: kamyon, binalar, yükler. Malzemeler ve doğa varlıkları motordan gelir."""
from lib import *
from malzeme import *
from doga import *

# ================================================================= ARAÇ
RF = lambda cy: .47 if cy > 0 else .43
def truck(k):
    red = paint('#d1482a'); cream = paint('#eadfc3', dust=.4); br = metal(); dark = metal('#4a4640', .5, '#1d1712'); W = wood('#c99a5e', '#83552c', 'Y', 1.6)
    N = 32 if k.hi else 16
    k.box((.62, 2.45, .12), (0, -.02, .43), mat=dark, bevel=.02)
    # gövde (y boyunca)
    secs = []
    for y, hw, z0, z1 in ((1.34, .40, .47, .80), (1.31, .47, .42, .88), (1.2, .53, .40, .94), (.95, .57, .39, .98), (.70, .60, .38, 1.02), (.3, .62, .37, 1.03), (-.02, .62, .37, 1.03), (-.07, .58, .40, 1.0)):
        secs.append([(x, y, (z0 + z1) / 2 + z) for x, z in rr(hw, (z1 - z0) / 2, N, 5)])
    loft(k, secs, red)
    k.box((.03, .5, .02), (0, 1.0, 1.0), rot=(-.10, 0, 0), mat=br, bevel=.008)
    # kabin
    secs = []
    for z, hw, y0, y1 in ((.98, .59, -.05, .70), (1.12, .585, -.045, .655), (1.5, .54, -.02, .50), (1.60, .53, -.01, .47)):
        secs.append([(x, (y0 + y1) / 2 + y, z) for x, y in rr(hw, (y1 - y0) / 2, N, 6)])
    loft(k, secs, red)
    secs = []
    for z, s, dy in ((1.585, 1.05, .0), (1.63, 1.08, .0), (1.69, 1.0, 0), (1.725, .8, 0), (1.735, .4, 0)):
        secs.append([(x * s, .24 + y * s, z) for x, y in rr(.54, .27, N, 5)])
    loft(k, secs, cream)
    g = glass()
    # camlar
    k.box((.90, .012, .36), (0, .588, 1.315), rot=(math.radians(22), 0, 0), mat=cream, bevel=.01)
    k.box((.82, .02, .30), (0, .595, 1.315), rot=(math.radians(22), 0, 0), mat=g, bevel=.02)
    k.box((.72, .02, .26), (0, -.052, 1.33), rot=(math.radians(-4), 0, 0), mat=g, bevel=.02)
    for s in (-1, 1):
        k.box((.012, .46, .34), (s * .572, .25, 1.31), rot=(0, s * math.radians(-7), 0), mat=cream, bevel=.01)
        k.box((.02, .39, .28), (s * .577, .25, 1.31), rot=(0, s * math.radians(-7), 0), mat=g, bevel=.02)
        k.box((.015, .52, .5), (s * .618, .28, .74), mat=red, bevel=.012)
        k.box((.03, .1, .025), (s * .635, .1, .86), mat=br, bevel=.01)
        k.box((.012, .56, .05), (s * .63, .28, .94), mat=cream, bevel=.005)
        # far
        k.lathe([(.0, -.1), (.08, -.09), (.125, -.02), (.135, .03), (.12, .045), (.115, .03)], 12, (s * .36, 1.33, .76), (-math.pi / 2, 0, 0), br)
        k.lathe([(.112, .0), (.09, .03), (.05, .048), (0, .052)], 12, (s * .36, 1.35, .76), (-math.pi / 2, 0, 0), glow('#fff0c8', 1.2))
        # çamurluk
        for cy in (.86, -.86):
            a0, a1 = (.12, .92) if cy > 0 else (.14, .86)
            k.grid(lambda u, v, cy=cy, s=s: (s * (.47 + .32 * v), cy + math.cos(math.pi * (a0 + (a1 - a0) * u)) * (RF(cy) - .05 * (v * 2 - 1) ** 2), .37 + math.sin(math.pi * (a0 + (a1 - a0) * u)) * (RF(cy) - .05 * (v * 2 - 1) ** 2)), 9, 3, cream if cy > 0 else dark, thick=.03)
        k.ball(.05, (s * .5, -1.40, .58), glow('#ff3018', .8), (1, .6, 1), 1)
        k.box((.02, .08, .1), (s * .69, .60, 1.12), mat=br, bevel=.01); k.tube([(s * .58, .55, 1.08), (s * .69, .59, 1.09)], .012, br, 5, 2)
    for i in range(5): k.box((.025, .03, .26), (-.12 + .06 * i, 1.345, .64), mat=br, bevel=.008)
    k.box((.34, .02, .32), (0, 1.335, .64), mat=dark, bevel=.02)
    k.tube([(-.60, 1.33, .42), (-.35, 1.46, .43), (0, 1.48, .43), (.35, 1.46, .43), (.60, 1.33, .42)], .055, bark('#8a6a45', '#3d2a18', .1, 'X'), 8, 3)
    # kasa
    for i in range(6): k.box((.215, 1.32, .055), (-.55 + .22 * i, -.76, .775), mat=W, bevel=.012, seed=i)
    for y in (-.2, -.76, -1.32): k.box((1.3, .09, .07), (0, y, .715), mat=W, bevel=.012)
    for s in (-1, 1):
        for z in (.91, 1.07): k.box((.045, 1.32, .12), (s * .645, -.76, z), mat=W, bevel=.012, seed=int(z * 100))
        for y in (-.17, -.76, -1.35): k.box((.05, .07, .4), (s * .685, y, .95), mat=W, bevel=.012)
    for y in (-.13, -1.40):
        for z in (.91, 1.07): k.box((1.3, .04, .12), (0, y, z), mat=wood('#c99a5e', '#83552c', 'X', 1.6), bevel=.012)
    for y in (-.2, -1.32): k.box((.8, .08, .2), (0, y, .58), mat=dark, bevel=.02)
    # tavan: rulo kilim + ip
    k.tube([(-.42, .2, 1.83), (0, .2, 1.835), (.42, .2, 1.83)], .1, fabric(), 10, 2)
    for s in (-1, 1): k.tube([(s * .25, .2 + .107 * math.cos(a), 1.83 + .107 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .014, plain('#b08a50', .9), 5, 2, closed=True)
    # kurma anahtarı yuvası, egzoz
    k.cyl(.07, .1, (0, -1.30, .46), (math.pi / 2, 0, 0), br, 10)
    k.tube([(.38, -.9, .36), (.42, -1.3, .36), (.44, -1.46, .38)], .035, dark, 7, 2)
    return dict(solid=1)
def wheel(k):
    """x ekseni etrafında döner"""
    R = .36; seg = 20
    o = k.lathe([(.20, -.115), (.29, -.125), (.345, -.10), (.36, -.05), (.36, .05), (.345, .10), (.29, .125), (.20, .115)], seg, rot=(0, math.pi / 2, 0), mat=rubber())
    if k.hi:
        for i in range(26):
            a = 2 * math.pi * i / 26
            for s in (-1, 1): k.box((.105, .045, .035), (s * .058, math.cos(a + s * .06) * .362, math.sin(a + s * .06) * .362), (a + s * .06 - math.pi / 2, 0, s * .25), rubber(), .01)
    cr = paint('#eadfc3', dust=.9)
    k.lathe([(0, .055), (.05, .062), (.12, .05), (.17, .075), (.205, .12), (.215, .12), (.215, -.12), (.205, -.12), (.17, -.075), (.12, -.05), (.05, -.062), (0, -.055)], 16, rot=(0, math.pi / 2, 0), mat=cr)
    for s in (-1, 1):
        k.lathe([(.07, .05), (.075, .09), (.05, .115), (0, .12)], 10, rot=(0, s * math.pi / 2, 0), mat=metal())
        for i in range(5):
            a = 2 * math.pi * i / 5; k.ball(.016, (s * .068, math.cos(a) * .125, math.sin(a) * .125), metal(), sub=1)
def key(k):
    br = metal('#d2ab52', .28)
    k.cyl(.03, .26, (0, -.13, 0), (math.pi / 2, 0, 0), br, 8); k.cyl(.05, .04, (0, -.2, 0), (math.pi / 2, 0, 0), br, 10)
    for s in (-1, 1): k.tube([(s * (.14 + .10 * math.cos(a)), -.27, .115 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .032, br, 6, 2, closed=True)

# ================================================================= YAPILAR
def door(k, loc, w, h, col, rz=0., glowwin=True):
    """yerel: kapı -Y'ye bakar; rz ile döndürülür"""
    R = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z'); n0 = len(k.obs)
    W = wood('#a87945', '#5e3b1d', 'Z', 1.2, paint=col); F = wood('#8a6238', '#4a2e16', 'Z')
    for i in range(4): k.box((w / 4 - .02, .08, h), (-w * 3 / 8 + i * w / 4, 0, h / 2), mat=W, bevel=.015, seed=i)
    for s in (-1, 1): k.box((.12, .16, h + .1), (s * (w / 2 + .05), .0, h / 2), mat=F, bevel=.025)
    k.box((w + .4, .2, .14), (0, 0, h + .1), mat=wood('#8a6238', '#4a2e16', 'X'), bevel=.025)
    k.ball(.05, (w * .32, -.07, h * .48), metal(), sub=1); k.box((w + .3, .5, .12), (0, -.2, .02), mat=stone(0, .3), bevel=.04)
    if glowwin: k.box((w * .4, .03, w * .3), (0, -.045, h * .76), mat=glow(), bevel=.02)
    for o in k.obs[n0:]: o.data.transform(R)
def window(k, loc, w, h, rz=0., tilt=0.):
    R = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X'); n0 = len(k.obs); F = wood('#8a6238', '#4a2e16', 'X')
    k.box((w, .06, h), mat=glow(), bevel=.01)
    for s in (-1, 1): k.box((.1, .14, h + .1), (s * w / 2, -.01, 0), mat=F, bevel=.02); k.box((w + .2, .15, .1), (0, -.01, s * h / 2), mat=F, bevel=.02)
    k.box((.05, .1, h), (0, -.01, 0), mat=F, bevel=.01); k.box((w, .1, .05), (0, -.01, 0), mat=F, bevel=.01)
    for o in k.obs[n0:]: o.data.transform(R)

def post(k):
    """Kibrit kutusu postane: iki kutu gövde, açık çekmece balkon, ters açık kitap çatı, kurşun kalem sütunlar"""
    P = paper('#d8b98a'); B = paper('#2f5d6e'); C = paper('#efe3c6')
    k.box((5.0, 3.4, .25), (0, 0, .1), mat=stone(1, .5), bevel=.08, warp=.05)
    k.box((4.4, 2.8, 2.9), (0, .0, 1.65), mat=P, bevel=.04, warp=.02); k.box((4.46, 2.4, .9), (0, .0, .75), mat=B, bevel=.02)
    for s in (-1, 1): k.box((.06, 2.5, 2.7), (s * 2.22, 0, 1.65), mat=plain('#4a2c1c', .95, 0, .8), bevel=.01)
    # çekmece balkon
    k.box((3.0, 1.3, .08), (0, -1.75, 2.35), mat=C, bevel=.02)
    for s in (-1, 1): k.box((.08, 1.3, .5), (s * 1.5, -1.75, 2.56), mat=C, bevel=.02)
    k.box((3.06, .08, .5), (0, -2.4, 2.56), mat=C, bevel=.02)
    # kitap çatı
    a = math.radians(38)
    for s in (-1, 1):
        k.box((3.1, 3.9, .09), (s * 1.18, 0, 4.12), (0, s * a, 0), paper('#9c3427'), .03)
        k.box((2.9, 3.7, .28), (s * 1.06, 0, 3.95), (0, s * a, 0), C, .02)
    k.tube([(0, -1.97, 5.05), (0, 0, 5.08), (0, 1.97, 5.05)], .16, paper('#7f2a20'), 8, 2)
    k.add([(-1.9, -1.38, 3.05), (1.9, -1.38, 3.05), (0, -1.38, 4.75), (-1.9, 1.38, 3.05), (1.9, 1.38, 3.05), (0, 1.38, 4.75)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], P)
    # kalem sütunlar
    for s in (-1, 1):
        k.cyl(.17, 2.1, (s * 1.35, -2.2, 1.27), (0, 0, .2), paint('#e0a52a', .4, '#c99a5e', .5, 0., .3), 6, .02)
        k.lathe([(.17, 0), (.06, .28), (0, .36)], 6, (s * 1.35, -2.2, 2.3), mat=wood('#dcb27a', '#b98a52', 'Z'))
    door(k, (-.55, -1.42, .22), 1.1, 1.75, '#c8432b'); window(k, (1.25, -1.42, 1.3), .9, .9); window(k, (0, -1.40, 3.6), .75, .75)
    window(k, (2.24, .2, 1.8), 1.0, 1.0, math.pi / 2); window(k, (-2.24, .2, 1.8), 1.0, 1.0, -math.pi / 2)
    k.box((1.9, .07, .55), (0, -2.47, 2.62), mat=wood('#e4d3a8', '#b99c66', 'X'), bevel=.03); text(k, 'POSTA', .5, (0, -2.52, 2.61), (math.pi / 2, 0, 0), plain('#7f2a20', .6))
    # posta kutusu + mektuplar
    k.box((.5, .45, .7), (2.25, -2.0, .95), mat=paint('#c8432b'), bevel=.06); k.cyl(.07, .6, (2.25, -2.0, .3), mat=metal('#6a655c', .5)); k.box((.32, .02, .05), (2.25, -2.235, 1.12), mat=plain('#120e0a'))
    for i in range(3): k.box((.62, .42, .035), (-2.0 + .06 * i, -2.0, .26 + .05 * i), (0.05, .04, i * .35), C, .008)
    return dict(boxes=[(0, 0, 2.3, 1.55)], cyl=[(-1.35, -2.2, .2), (1.35, -2.2, .2), (2.25, -2, .35)], pad=(0, -5.2))
def bakery(k):
    """Mantar fırın"""
    S = mushstem(); C = mushcap()
    wob = lambda a, z: 1 + .05 * math.sin(3 * a + z) + .03 * math.sin(5 * a + 2)
    k.lathe([(2.1, -.4), (2.25, .2), (1.95, 1.2), (1.7, 2.3), (1.62, 3.2), (1.75, 3.7), (.5, 4.0), (0, 4.05)], 20, mat=S, wob=wob)
    k.lathe([(1.6, 3.35), (2.6, 3.05), (3.2, 2.85), (3.3, 2.95), (3.22, 3.45), (2.75, 4.3), (1.9, 5.05), (.9, 5.45), (0, 5.55)], 24, mat=C, wob=lambda a, z: 1 + .04 * math.sin(2 * a + 1) + .025 * math.sin(5 * a))
    k.lathe([(0, 3.5), (1.5, 3.45), (2.6, 3.12), (3.2, 2.92)][::-1], 24, mat=plain('#e2cfa2', .8, 0, .8))
    if k.hi:
        for i in range(90):
            a = 2 * math.pi * i / 90; k.box((1.55, .02, .22), (2.42 * math.cos(a), 2.42 * math.sin(a), 3.12), (0, .24, a), plain('#e2cfa2', .8, 0, .8), 0)
    k.lathe([(1.68, 2.62), (2.0, 2.45), (2.08, 2.28), (1.9, 2.4), (1.66, 2.5)], 20, mat=S, wob=wob)
    door(k, (0, -2.12, .1), 1.05, 1.7, '#3f7a5a'); window(k, (1.35, -1.42, 1.55), .75, .75, math.radians(45)); window(k, (-1.35, -1.42, 1.55), .75, .75, math.radians(-45)); window(k, (0, -3.02, 4.0), .6, .6, 0, -.55)
    th = metal('#b9b6ae', .3, '#4c4a45'); k.lathe([(.42, 0), (.40, .1), (.34, .6), (.27, .85), (0, .92)], 14, (1.45, .6, 4.55), (0, .25, 0), th)
    k.lathe([(1.9, .0), (1.95, .16), (0, .2)], 14, (0, -2.9, -.1), mat=stone(1, .4), scale=(1, .55, 1))
    # küçük mantarlar
    for x, y, s in ((2.7, -.9, .75), (3.05, .1, .5), (-2.5, -1.2, .6)):
        k.lathe([(.22 * s, 0), (.16 * s, .8 * s), (.18 * s, 1.2 * s)], 10, (x, y, 0), mat=S); k.lathe([(.12 * s, 1.1 * s), (.75 * s, 1.0 * s), (.7 * s, 1.3 * s), (.35 * s, 1.6 * s), (0, 1.68 * s)], 14, (x, y, 0), mat=C)
    # asılı tabela
    k.tube([(-1.6, -1.6, 2.55), (-1.9, -2.3, 2.7), (-2.0, -2.7, 2.6)], .05, bark(moss=.1), 6, 2)
    k.lathe([(0, -.08), (.26, -.1), (.4, -.02), (.26, .1), (0, .12)], 12, (-1.98, -2.6, 2.1), (math.pi / 2, 0, 0), plain('#c98838', .7, 0, .6), scale=(1.25, .5, .8))
    k.tube([(-1.98, -2.6, 2.6), (-1.98, -2.6, 2.4)], .012, metal(), 4, 1)
    return dict(cyl=[(0, 0, 2.25), (2.7, -.9, .3), (3.05, .1, .2), (-2.5, -1.2, .25)], pad=(0, -5.6))
def teapot(k):
    C = ceramic()
    k.lathe([(1.5, 0), (1.75, .1), (1.8, .25), (2.5, .9), (2.95, 1.9), (2.9, 2.9), (2.3, 3.75), (1.5, 4.1), (1.42, 4.25)], 26, mat=C)
    k.lathe([(1.55, 4.2), (1.6, 4.3), (1.3, 4.6), (.7, 4.85), (.3, 4.95), (.22, 5.1), (.38, 5.3), (.3, 5.55), (0, 5.62)], 22, mat=C)
    k.tube([(2.5, .6, 1.4), (3.4, .7, 1.6), (3.9, .8, 2.5), (4.5, .95, 3.5), (4.75, 1.0, 3.7)], [.62, .5, .36, .27, .30], C, 12, 3)
    k.tube([(-2.5, -.1, 3.1), (-3.5, -.2, 3.5), (-4.15, -.25, 2.7), (-3.9, -.2, 1.7), (-2.75, -.1, 1.15)], [.27, .25, .24, .24, .28], C, 10, 3)
    door(k, (0, -2.62, .1), 1.15, 1.75, '#d59a2f'); window(k, (1.78, -2.45, 2.3), .85, .85, math.radians(36), 0); window(k, (-1.78, -2.45, 2.3), .85, .85, math.radians(-36), 0); window(k, (0, -2.86, 3.1), .6, .5, 0, -.42)
    k.lathe([(2.6, -.25), (2.75, .02), (2.65, .16), (0, .18)], 18, mat=wood('#a87945', '#5e3b1d', 'X', .5, moss=.5), scale=(1.15, 1.1, 1))
    for i in range(3): k.box((1.5 - .1 * i, .5, .16), (0, -3.5 + .32 * i, -.02 + .12 * i), mat=stone(0, .4), bevel=.05, warp=.03, seed=i)
    return dict(cyl=[(0, 0, 2.9), (3.3, .7, .6)], pad=(0, -6.0))
def mill(k):
    """Mantar tıpa değirmen: gövde şişe mantarı, çatı kozalak pulları"""
    ck = plain('#b98d5c', .9, 0, 1.); k.lathe([(1.75, -1.2), (1.8, 0), (1.68, 1.6), (1.62, 3.1), (1.55, 3.2)], 20, mat=corkm())
    k.lathe([(2.25, 3.0), (1.9, 3.5), (1.1, 4.5), (.3, 5.5), (0, 5.75)], 18, mat=bark('#7a5a3a', '#3a2616', .3))
    sc = wood('#8f6a42', '#4d331c', 'Z', 1.); rows = 6 if k.hi else 5
    for i in range(rows):
        t = i / rows; r = 2.3 * (1 - t) + .18; z = 3.05 + 2.55 * t; n = max(6, int(17 * (1 - t) + 4))
        for j in range(n):
            a = 2 * math.pi * (j + .5 * (i % 2)) / n
            k.box((.09, 2 * math.pi * r / n * 1.02, .75), ((r - .1) * math.cos(a), (r - .1) * math.sin(a), z + .22), (0, -math.radians(40), a), sc, .03, seed=i * 40 + j)
    door(k, (0, -1.78, .1), .95, 1.6, '#3d6b86'); window(k, (1.18, -1.3, 1.9), .65, .65, math.radians(42)); window(k, (-1.18, -1.3, 1.9), .65, .65, math.radians(-42))
    k.tube([(-1.2, 0, 1.15), (-3.3, 0, 1.15)], .1, bark(moss=.2, axis='X'), 8, 1)
    for y in (-.55, .55): k.tube([(-3.15, y * 1.6, -1.4), (-3.12, y * .2, 1.25)], .09, bark(moss=.3), 7, 1)
    k.lathe([(2.3, -.3), (2.35, .05), (0, .1)], 14, mat=stone(0, .6))
    return dict(cyl=[(0, 0, 1.95)], pad=(0, -5.0))
@mat
def corkm():
    m = M('mantar'); v = m.voro(7); n = m.noise(12, 6, .75); h = m.ramp(m.math('ADD', v, m.math('MULTIPLY', n, .5)), [(.3, 0.), (.5, 1.)])
    c = m.mix(hx('#5d3d22'), hx('#c79a68'), h); c = m.mix(c, hx('#e0bd8c'), m.ramp(m.noise(30, 3), [(.55, 0.), (.75, .6)]))
    c, r, b = mossed(m, c, .92, m.bump(h, .7, .06), .72, .9, 1.4); return m.done(c, r, 0, b)
def millwheel(k):
    """x ekseninde döner; dondurma çubuklarından"""
    W = wood('#c39a66', '#7d5630', 'Y', 1.2, moss=.25); R = 1.65
    for x in (-.32, .32):
        for i in range(12):
            a = 2 * math.pi * (i + .5) / 12; k.box((.07, .9, .2), (x, math.cos(a) * R * .93, math.sin(a) * R * .93), (a + math.pi / 2, 0, 0), W, .02, seed=i)
        for i in range(6):
            a = math.pi * i / 6 * 1; k.box((.06, R * 1.9, .13), (x * .9, 0, 0), (a, 0, 0), W, .02, seed=i)
    for i in range(12):
        a = 2 * math.pi * i / 12; k.box((.72, .52, .05), (0, math.cos(a) * R, math.sin(a) * R), (a, 0, 0), wood('#c39a66', '#7d5630', 'X', 1.2, moss=.25), .015, seed=i)
    k.cyl(.2, .9, rot=(0, math.pi / 2, 0), mat=bark(moss=.1), seg=10)
def lantern(k):
    """Tepe feneri: üst üste dikiş makaraları + eski fener"""
    W = wood('#c9a470', '#8b623a', 'Z', 1., moss=.35)
    th = lambda c: threadm(c)
    z = 0
    for r, h, c in ((1.55, 1.9, '#2f6f7c'), (1.2, 1.7, '#c46a2c')):
        k.lathe([(r, z), (r * 1.02, z + .12), (r * .97, z + .3), (r * .6, z + .42)], 20, mat=W)
        k.lathe([(r * .82, z + .36), (r * .88, z + h * .5), (r * .82, z + h - .36)], 20, mat=th(c))
        k.lathe([(r * .6, z + h - .42), (r * .97, z + h - .3), (r * 1.02, z + h - .12), (r, z + h), (0, z + h)], 20, mat=W); z += h
    B = metal('#a98a4c', .38); k.lathe([(1.0, z), (1.02, z + .1), (.8, z + .3), (.72, z + .34), (0, z + .35)], 16, mat=B)
    k.lathe([(.60, z + .34), (.66, z + .7), (.62, z + 1.35), (.55, z + 1.5)], 14, mat=glow('#ffc870', 3.))
    for i in range(4):
        a = math.pi / 4 + math.pi / 2 * i; c, s = math.cos(a), math.sin(a); k.tube([(c * .78, s * .78, z + .3), (c * .8, s * .8, z + 1.0), (c * .72, s * .72, z + 1.55)], .045, B, 6, 2)
    for zz in (.65, 1.2): k.tube([(.77 * math.cos(a), .77 * math.sin(a), z + zz) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .025, B, 5, 1, closed=True)
    k.lathe([(.9, z + 1.5), (.95, z + 1.56), (.7, z + 1.85), (.3, z + 2.1), (.25, z + 2.25), (.32, z + 2.32), (0, z + 2.45)], 16, mat=B)
    k.tube([(-.4 * 1, 0, z + 2.1), (-.42, 0, z + 2.6), (0, 0, z + 2.95), (.42, 0, z + 2.6), (.4, 0, z + 2.1)], .035, B, 6, 3)
    door(k, (0, -1.42, .05), .8, 1.35, '#c8432b')
    k.lathe([(2.3, -.5), (2.2, .0), (1.9, .06), (0, .08)], 14, mat=stone(0, .5), wob=lambda a, z: 1 + .06 * math.sin(4 * a))
    return dict(cyl=[(0, 0, 1.7)], pad=(0, -5.0))
@mat
def threadm(c):
    m = M('iplik'); z = m.co_z(); w = m.math('PINGPONG', m.math('MULTIPLY', m.math('ADD', z, m.math('MULTIPLY', m.noise(3, 3), .1)), 14), .5)
    k = m.ramp(w, [(0., 0.), (.3, 1.)]); col = m.mix(m.hsv(hx(c), .5, 1, .3), m.hsv(hx(c), .5, .9, 1.3), k); return m.done(m.mix(col, hx('#5b4a30'), m.ramp(m.noise(2, 5, .7), [(.5, 0.), (.9, .7)])), .8, 0, m.bump(k, .7, .03), sheen=.3)
def boot(k):
    """Çizme tamirhanesi"""
    L = leather(); n = 14 if not k.hi else 40
    secs = []
    for t in np.linspace(0, 1, 15):  # bacak: aşağıdan yukarı
        z = .55 + 4.2 * t; hw = 1.12 + .28 * smooth(.35, 1, t) - .1 * math.sin(math.pi * t); hy = 1.25 + .35 * smooth(.4, 1, t); cy = .55 - .15 * math.sin(math.pi * t)
        secs.append([(x, cy + y, z + .12 * math.sin(3 * t * 4 + x)) for x, y in rr(hw, hy, n, 2.3)])
    loft(k, secs, L)
    secs = []
    for y, hw, z1 in ((1.75, .85, 1.2), (1.4, 1.12, 1.5), (.2, 1.18, 2.1), (-.6, 1.12, 2.05), (-1.4, 1.2, 1.65), (-2.2, 1.3, 1.45), (-2.9, 1.15, 1.25), (-3.25, .75, .95), (-3.35, .4, .75)):
        secs.append([(x, y, (.3 + z1) / 2 + z) for x, z in rr(hw, (z1 - .3) / 2, n, 2.8)])
    loft(k, secs, L)
    S = plain('#3a2a1c', .8, 0, .8)
    out = lambda e, z: [(x * (1.42 + (.12 * math.sin((y / 2.75) * 2.2 + .4))) * e, -.8 + y * e, z) for x, y in rr(1, 2.75, n, 2.6)]
    loft(k, [out(.97, 0), out(1.0, .08), out(1.0, .3), out(.95, .36)], S); k.box((2.5, 1.7, .5), (0, 1.0, -.1), mat=S, bevel=.08)
    k.tube([(1.44 * math.cos(a), .55 + 1.62 * math.sin(a), 4.75) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .14, L, 8, 2, closed=True)
    # bağcık
    lace = plain('#d8c49a', .9)
    for i in range(5):
        z = 1.95 + .5 * i; y = (-1.0, -.86, -.80, -.80, -.84)[i]
        k.tube([(-.55, y + .1, z), (0, y - .14, z + .13), (.55, y + .1, z + .28)], .05, lace, 6, 2); k.tube([(.55, y + .1, z), (0, y - .12, z + .11), (-.55, y + .1, z + .28)], .05, lace, 6, 2)
    # çatı
    k.lathe([(2.0, 4.65), (1.5, 5.25), (.6, 6.3), (0, 6.75)], 14, (0, .55, 0), mat=wood('#9b6a3c', '#54351b', 'Z', 1., moss=.5, paint='#4c7a78')); k.cyl(.2, 1.1, (.75, 1.1, 6.0), mat=stone(1, .3), seg=8)
    door(k, (1.23, .2, .32), .95, 1.5, '#4c7a78', math.pi / 2); window(k, (1.32, .7, 3.3), .8, .8, math.pi / 2); window(k, (-1.32, .7, 3.3), .8, .8, -math.pi / 2); window(k, (1.22, -1.9, 1.0), .5, .4, math.radians(88), -.1)
    k.box((.9, .6, .14), (1.8, .2, .1), mat=stone(0, .4), bevel=.04)
    return dict(boxes=[(0, -.7, 1.5, 2.8)], pad=(5.4, 0), front=math.pi / 2)
# yükler (0.55 birim civarı)
def c_letters(k):
    C = [paper('#efe3c6'), paper('#d8c49a'), paper('#cfd8cf')]
    for i in range(7): k.box((.68, .46, .05), (0, 0, .03 + .055 * i), (0, 0, .09 * math.sin(i * 2.3)), C[i % 3], .008, seed=i)
    k.box((.07, .5, .42), (0, 0, .2), mat=plain('#b8402a', .7), bevel=.005); k.box((.72, .07, .42), (0, 0, .2), mat=plain('#b8402a', .7), bevel=.005); k.lathe([(0, 0), (.09, .0), (.08, .03), (0, .035)], 10, (0, 0, .41), mat=plain('#8a1a14', .3))
def c_basket(k):
    k.lathe([(.26, 0), (.3, .05), (.36, .34), (.38, .38), (.34, .36), (.0, .3)], 14, mat=weave())
    for i, (x, y) in enumerate(((0, 0), (.17, .08), (-.15, .12), (.02, -.19), (-.17, -.08))): k.lathe([(0, 0), (.1, .06), (.12, .17), (.1, .22)], 8, (x, y, .27), (.5 * math.sin(i), .5 * math.cos(i * 2), 0), nutm()); k.lathe([(.12, .19), (.14, .21), (.09, .3), (0, .32)], 8, (x, y, .27), (.5 * math.sin(i), .5 * math.cos(i * 2), 0), capm())
    k.tube([(-.36, 0, .34), (-.28, 0, .62), (0, 0, .76), (.28, 0, .62), (.36, 0, .34)], .03, weave(), 6, 2)
@mat
def weave():
    m = M('hasir'); a = m.wave(9, .3, axis='Z', detail=1); b = m.wave(9, .3, axis='DIAGONAL', detail=1); h = m.mix(a, b, .5); return m.done(m.ramp(h, [(.2, hx('#4c3216')), (.7, hx('#c89b58'))]), .8, 0, m.bump(h, .8, .04))
def c_honey(k):
    k.lathe([(.28, 0), (.33, .05), (.34, .38), (.27, .47), (.26, .5)], 16, mat=honey()); k.lathe([(.29, .48), (.38, .44), (.3, .56), (0, .58)], 14, mat=fabric('#c8432b', '#efe3c6')); k.tube([(.285 * math.cos(a), .285 * math.sin(a), .5) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .018, plain('#d8c49a', .9), 5, 1, closed=True); k.grid(lambda u, v: (.35 * math.sin((u - .5) * 1.5), -.35 * math.cos((u - .5) * 1.5), .12 + .2 * v), 5, 1, paper('#efe3c6'), thick=.008)
def c_spool(k):
    W = wood('#c9a470', '#8b623a', 'Z', 1.5); k.lathe([(.34, 0), (.35, .05), (.32, .09), (.2, .12)], 16, mat=W); k.lathe([(.27, .1), (.3, .3), (.27, .5)], 16, mat=threadm('#7b3f7a')); k.lathe([(.2, .48), (.32, .51), (.35, .55), (.34, .6), (0, .6)], 16, mat=W)
def c_cup(k):
    k.lathe([(.4, 0), (.44, .04), (.42, .07), (.0, .05)], 18, mat=ceramic()); k.lathe([(.14, .05), (.2, .1), (.29, .26), (.31, .42), (.285, .42), (.25, .3), (0, .3)], 18, mat=ceramic()); k.tube([(.28, 0, .36), (.42, 0, .37), (.44, 0, .22), (.25, 0, .16)], .03, ceramic(), 6, 2)

# ad: (atlas karesi, kurucu, LOD0 hedef üçgen[, pişirme ışın payı])
ASSETS = {
    'truck': (1024, truck, 6500, .02), 'post': (1024, post, 3200), 'bakery': (1024, bakery, 3200), 'teapot': (1024, teapot, 3200), 'mill': (1024, mill, 3400),
    'lantern': (1024, lantern, 3400), 'boot': (1024, boot, 3400), 'bridge': DOGA['bridge'],
    'wheel': (512, wheel, 900, .035), **{k: DOGA[k] for k in ('rock0', 'rock1', 'rock2', 'rock3', 'rock4', 'rock5', 'stump', 'log', 'sign', 'button', 'pinecone', 'mushA')}, 'millwheel': (512, millwheel, 700), 'tree': DOGA['tree'],
    'key': (256, key, 420, .02), **{k: DOGA[k] for k in ('lamp', 'acorn', 'mushB', 'bottlecap', 'fence', 'pencil')},
    'c_letters': (256, c_letters, 220, .02), 'c_basket': (256, c_basket, 700, .02), 'c_honey': (256, c_honey, 420, .02), 'c_spool': (256, c_spool, 420, .02), 'c_cup': (256, c_cup, 500, .02),
}

# Blender referans karelerinde kameranın izlediği kahraman: (varlık, yerel konumlar)
KAHRAMAN = [('truck', [(0, 0, 0)]), ('key', [(0, -1.3, .46)]), ('wheel', [(a, b, .36) for a in (-.6, .6) for b in (.86, -.86)])]
KAHRAMAN_OLCU = (1.2, 1.72)   # iz genişliği, dingil arası (zemine oturtma)
