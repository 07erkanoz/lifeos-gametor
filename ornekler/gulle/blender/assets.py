"""Gülle: fizik bulmacası. Ölçüler src/main.js içindeki cisimlerle birebir aynı olmalı (kökler kütle merkezinde)."""
from lib import *
from malzeme import *
from doga import *

def kutu(k):   # 1 x 1 x 1 ahşap küp
    W = wood('#c99a5e', '#7d5128', 'X', 1.1); D = wood('#9a6b3e', '#573619', 'Z', 1.1); k.box((.9, .9, .9), mat=W, bevel=.02)
    for a in (-.45, .45):
        for b in (-.45, .45): k.box((.1, .1, 1.), (a, b, 0), mat=D, bevel=.015); k.box((1., .1, .1), (0, a, b), mat=D, bevel=.015); k.box((.1, 1., .1), (a, 0, b), mat=D, bevel=.015)
def kalas(k):  # 3 x 1 x 0.25 kalas
    k.box((3., 1., .25), mat=wood('#b98a52', '#6c4422', 'X', 1.2), bevel=.03)
    for x in (-1.3, 1.3): k.cyl(.05, .27, (x, 0, 0), mat=metal(), seg=10)
def teneke(k): # r .35, boy .9 hedef teneke
    k.lathe([(0, -.45), (.33, -.45), (.35, -.42), (.35, .42), (.33, .45), (.30, .42), (0, .42)], 26, mat=metal('#c4c8cc', .28)); k.lathe([(.353, -.3), (.353, .3)], 26, mat=paint('#c8432b', .35)); k.lathe([(.356, -.07), (.356, .07)], 26, mat=paint('#efe3c6', .4))
def gulle(k):  # r .32
    k.ball(.32, (0, 0, 0), metal('#4a4d52', .35), sub=4)
def govde(k):  # topun ayağı, yer z=0
    W = wood('#8a5f38', '#4c3018', 'Y')
    for x in (-.42, .42): k.box((.14, 1.7, .5), (x, -.1, .55), (.12, 0, 0), W, .04); k.lathe([(.1, -.06), (.5, -.06), (.5, .06), (.1, .06), (.1, -.06)], 24, (x * 1.32, .1, .5), (0, math.pi / 2, 0), wood()); k.cyl(.1, .2, (x * 1.32, .1, .5), (0, math.pi / 2, 0), metal(), 12)
    k.cyl(.07, 1.2, (0, .1, .5), (0, math.pi / 2, 0), metal(), 10)
def namlu(k):  # dönme noktası kökte, ağız +Y
    P = metal('#c08a3c', .3); k.lathe([(0, -.62), (.12, -.6), (.12, -.5), (.4, -.42), (.42, 0), (.36, 1.3), (.44, 1.36), (.44, 1.5), (.34, 1.52), (.33, .4), (0, .4)], 26, (0, 0, 0), (-math.pi / 2, 0, 0), P); k.cyl(.1, .95, (0, 0, 0), (0, math.pi / 2, 0), P, 12)
def tezgah(k): # 11 x 7 x 0.4 düz ahşap tezgâh
    for i in range(7): k.box((11., .97, .4), (0, -3 + i, 0), mat=wood('#a87c4c', '#5f3d1f', 'X', .9), bevel=.03, seed=i)

def kaktus(k):
    m = M('kaktus'); f = m.noise(9, 5, .6); mt = m.done(m.ramp(f, [(.3, hx('#3f5a2c')), (.55, hx('#5f7f42')), (.8, hx('#8fa566'))]), .7, 0, m.bump(m.noise(40, 3), .4, .02)); rib = lambda a, z: 1 + .09 * math.cos(a * 9)
    def kol(P, r): k.tube(P, r, mt, 18, 4)
    k.lathe([(0, -.2), (.3, -.2), (.33, .4), (.35, 1.4), (.33, 2.3), (.24, 2.75), (.1, 2.92), (0, 2.95)], 54, mat=mt, wob=rib); kol([(.25, 0, 1.0), (.7, 0, 1.05), (.92, 0, 1.4), (.95, 0, 2.05), (.94, 0, 2.2)], [.17, .19, .2, .19, .08]); kol([(-.25, .05, 1.35), (-.62, .05, 1.42), (-.8, .05, 1.7), (-.82, .05, 2.3), (-.81, .05, 2.42)], [.14, .16, .17, .16, .07]); return dict(cyl=[(0, 0, .4)])

ASSETS = {'kaktus': (512, kaktus, 700), **{f'rock{i}': (512, rock(i, 1, -.6), 460, .09) for i in range(6)}, 'kutu': (512, kutu, 260), 'kalas': (512, kalas, 160), 'teneke': (256, teneke, 420, .02), 'gulle': (256, gulle, 420, .02), 'govde': (512, govde, 800), 'namlu': (512, namlu, 700), 'tezgah': (1024, tezgah, 400), **{k: v for k, v in DOGA.items() if k in ('log', 'sign', 'tree')}}
