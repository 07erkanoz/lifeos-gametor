"""Böcek Avı: oyuncak ok tabancalı birinci şahıs oyunu"""
from lib import *
from malzeme import *
from doga import *

def tabanca(k):   # namlu +Y yönünde, kabza aşağı; kabza üstü (0,0,0)
    O = paint('#e07a1f', .28, '#b9b6ae', .5, .2); T = paint('#2f7f8c', .3, '#b9b6ae', .5, .2); P = metal()
    k.box((.13, .62, .17), (0, .16, .06), mat=O, bevel=.035); k.box((.10, .16, .34), (0, -.08, -.14), (.28, 0, 0), T, .035); k.cyl(.062, .5, (0, .66, .08), (math.pi / 2, 0, 0), T, 14); k.lathe([(.075, 0), (.095, .03), (.095, .1), (.06, .12), (.05, .02)], 16, (0, .98, .08), (math.pi / 2, 0, 0), O)
    k.lathe([(.0, -.09), (.1, -.09), (.115, -.06), (.115, .06), (.1, .09), (0, .09)], 14, (0, .3, .02), (math.pi / 2, 0, 0), P); k.tube([(0, .04, -.04), (0, .12, -.12), (0, .2, -.04)], .014, P, 6, 2); k.box((.03, .05, .06), (0, .8, .17), mat=P, bevel=.008); k.box((.07, .04, .05), (0, -.1, .17), mat=P, bevel=.008); k.lathe([(0, 0), (.05, 0), (.05, .02), (0, .03)], 12, (.066, .1, .07), (0, math.pi / 2, 0), glow('#7dff9a', 2.5))
def okcuk(k):   # vantuzlu ok, uç +Y
    k.cyl(.035, .34, (0, 0, 0), (math.pi / 2, 0, 0), paint('#e9b32a', .4, wear=.3), 8); k.lathe([(0, 0), (.04, 0), (.085, .07), (.075, .07), (0, .03)], 12, (0, .17, 0), (-math.pi / 2, 0, 0), paint('#c8432b', .5, wear=.2))
def bocek(k):   # kurmalı teneke böcek, baş +Y, yer z=0
    S = paint('#b32f22', .2, '#b9b6ae', 1., .8); D = metal('#3a3d42', .35); prof = lambda s: [(0, 0), (.5 * s, .02), (.56 * s, .1), (.48 * s, .3), (.28 * s, .44), (0, .5)]
    k.lathe(prof(1.), 24, (0, -.08, .26), mat=S, scale=(1., 1.28, 1.)); k.box((.02, 1.2, .5), (0, -.08, .52), mat=D, bevel=.005); k.ball(.27, (0, .62, .4), D, (1.1, .8, .85), 3)
    for s in (-1, 1):
        k.ball(.09, (s * .14, .82, .47), glow('#ffd23a', 4.), sub=2); k.tube([(s * .1, .75, .58), (s * .22, .95, .85), (s * .3, 1.12, .88)], .018, D, 6, 2)
        for x, y in ((.26, .1), (.3, -.32), (.16, -.55)): k.lathe([(0, 0), (.09, 0), (.08, .02), (0, .025)], 12, (s * x, y, .26 + .5 * math.sqrt(max(0, 1 - (x / .56) ** 2 - ((y + .08) / .72) ** 2)) * .92), (-y * .5, s * x * 1.4, 0), D)
    k.cyl(.03, .18, (0, -.1, .8), mat=metal(), seg=8)
    for s in (-1, 1): k.tube([(s * .1 + .075 * math.cos(a), -.1, .92 + .075 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .022, metal(), 6, 1, closed=True)
def bacaklar(k):   # böceğin bir yanındaki üç bacak (x+)
    D = metal('#3a3d42', .35)
    for y, a in ((.3, .35), (-.08, 0), (-.46, -.35)): k.tube([(.3, y, .34), (.72, y + a * .5, .46), (.92, y + a, .02)], [.04, .035, .02], D, 7, 2)
def kasa(k):   # siper: ahşap sandık 1.6 x 1.6 x 1.2
    W = wood('#c39258', '#7a4f28', 'X', 1.2); D = wood('#8f6338', '#4c3018', 'Z', 1.2)
    for z in range(4):
        for s in (-1, 1): k.box((1.56, .08, .27), (0, s * .74, .16 + .29 * z), mat=W, bevel=.02, seed=z); k.box((.08, 1.42, .27), (s * .74, 0, .16 + .29 * z), mat=wood('#c39258', '#7a4f28', 'Y', 1.2), bevel=.02, seed=z + 9)
    for i in range(5): k.box((.3, 1.58, .07), (-.62 + .31 * i, 0, 1.18), mat=wood('#c39258', '#7a4f28', 'Y', 1.2), bevel=.02, seed=i)
    for x in (-.74, .74):
        for y in (-.74, .74): k.box((.16, .16, 1.2), (x, y, .6), mat=D)
    return dict(boxes=[(0, 0, .82, .82)])
def pil(k):   # can: pil
    k.lathe([(0, 0), (.2, 0), (.22, .03), (.22, .62), (.19, .66), (.08, .66), (.08, .72), (0, .72)], 18, mat=paint('#3f9a4a', .25, wear=.4)); k.lathe([(.225, .42), (.225, .6)], 18, mat=metal()); k.lathe([(.226, .1), (.226, .16)], 18, mat=glow('#9dff7a', 2.))

ASSETS = {'tabanca': (512, tabanca, 1500, .02), 'okcuk': (256, okcuk, 160, .02), 'bocek': (512, bocek, 1500, .025), 'bacaklar': (256, bacaklar, 300, .02), 'kasa': (512, kasa, 420), 'pil': (256, pil, 260, .02), **{k: v for k, v in DOGA.items() if k != 'bridge'}}
