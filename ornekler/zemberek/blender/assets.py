"""Zemberek: kurmalı robotun platform oyunu. Oyuna özgü varlıklar; gerisi motorun doğa kitaplığından."""
from lib import *
from malzeme import *
from doga import *

def govde(k):   # robot gövdesi: ayak hizası z=0, yüz +Y
    T = paint('#2f7f8c', .3, '#b9b6ae', 1.1, .8); P = metal(); k.box((.62, .46, .5), (0, 0, .72), mat=T, bevel=.09); k.box((.5, .06, .3), (0, .23, .72), mat=paint('#e9dcc0', .35, wear=.6), bevel=.03)
    k.lathe([(0, 0), (.07, 0), (.07, .05), (0, .06)], 10, (0, .255, .72), (-math.pi / 2, 0, 0), glow('#ffb040', 2.4)); k.cyl(.12, .1, (0, 0, 1.01), mat=P, seg=12)
    k.box((.56, .46, .38), (0, 0, 1.22), mat=T, bevel=.12)
    for x in (-.13, .13): k.lathe([(.1, 0), (.1, .05), (.075, .06)], 14, (x, .22, 1.24), (-math.pi / 2, 0, 0), P); k.lathe([(0, .055), (.075, .045), (.075, 0)], 12, (x, .22, 1.24), (-math.pi / 2, 0, 0), glow('#bff4ff', 3.))
    k.tube([(0, 0, 1.4), (.02, 0, 1.55)], .02, P, 6, 1); k.ball(.055, (.02, 0, 1.6), glow('#ff5030', 3.), sub=2); k.cyl(.05, .2, (0, -.28, .76), (math.pi / 2, 0, 0), P, 8)
    return dict(cyl=[(0, 0, .4)])
def uzuv(k):   # kol/bacak: eksen z=0, aşağı sarkar
    P = metal(); k.ball(.085, (0, 0, 0), P, sub=2); k.tube([(0, 0, 0), (0, 0, -.32)], .05, rubber(), 8, 1); k.box((.17, .26, .12), (0, .04, -.4), mat=paint('#c8432b', .35), bevel=.045)
def bacak(k):  # kalçadan bileğe, boy 1 (oyunda uzatılıp kısalır)
    P = metal(); k.ball(.08, (0, 0, 0), P, sub=2); k.cyl(.05, 1., (0, 0, -.5), mat=rubber(), seg=10)
def ayak(k):   # taban z=0, burun +Y
    k.box((.19, .32, .12), (0, .05, .06), mat=paint('#c8432b', .35), bevel=.045); k.ball(.07, (0, 0, .13), metal(), sub=2)
def anahtar(k):   # sırtta dönen kurma kolu: eksen Y
    P = metal(); k.cyl(.035, .22, (0, -.1, 0), (math.pi / 2, 0, 0), P, 8)
    for s in (-1, 1): k.tube([(s * .15 + .11 * math.cos(a), -.2, .11 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], .035, P, 6, 1, closed=True)
def tabla(k):   # basılan üst yüz z=0
    W = wood('#c99a5e', '#7d5128', 'X', 1.1)
    for i in range(5): k.box((2.5, .47, .16), (0, -1.0 + .5 * i, -.08), mat=W, bevel=.03, seed=i)
    B = wood('#8a5f38', '#4c3018', 'Y'); 
    for x in (-.85, .85): k.box((.18, 2.4, .16), (x, 0, -.24), mat=B)
    k.tube([(0, 0, -.2), (.05, .03, -4), (0, 0, -9)], [.2, .23, .3], bark(moss=.55), 9, 2); return dict(boxes=[(0, 0, 1.25, 1.25)], kalin=.34)
def asansor(k):   # hareketli tabla: konserve kapağı
    k.lathe([(0, -.2), (1.2, -.2), (1.3, -.14), (1.3, -.02), (1.24, 0), (1.1, -.03), (0, -.03)], 30, mat=metal('#b8bcc0', .3, '#5a4a38')); k.lathe([(0, -.25), (.35, -.5), (.12, -.55), (0, -.55)], 12, mat=paint('#c8432b')); return dict(cyl=[(0, 0, 1.3)], kalin=.25)
def yay(k):   # zıplatan yay: üst yüz z=.6
    k.tube([(.45 * math.cos(a), .45 * math.sin(a), .05 + a * .026) for a in np.linspace(0, 6 * math.pi, 40)], .05, metal('#c0c4c8', .25), 7, 1); k.lathe([(0, .5), (.62, .5), (.68, .55), (.62, .6), (0, .6)], 20, mat=paint('#d9a52a', .3)); k.lathe([(.0, 0), (.6, 0), (.6, .06), (0, .06)], 16, mat=wood()); return dict(cyl=[(0, 0, .62)], kalin=.6)
def disli(k):   # toplanan çark
    n = 10; P = metal('#e0a83a', .25)
    wob = lambda a, z: 1 + .11 * (1 if math.cos(n * a) > 0 else -1); k.lathe([(.13, -.05), (.34, -.05), (.34, .05), (.13, .05), (.13, -.05)], n * 4, (0, 0, .4), (math.pi / 2, 0, 0), P, wob=lambda a, z: wob(a, z))
def bayrak(k):
    k.tube([(0, 0, -.3), (0, 0, 3.2)], .06, wood('#e0c08c', '#a87a44', 'Z'), 8, 1); k.ball(.13, (0, 0, 3.25), metal(), sub=2); k.grid(lambda u, v: (.05 + u * 1.3, .12 * math.sin(u * 7), 2.25 + v * .85 * (1 - u * .25)), 14, 6, fabric('#c8432b', '#efe3c6'), thick=.02); return dict(cyl=[(0, 0, .1)])

ASSETS = {'govde': (512, govde, 1600, .02), 'uzuv': (256, uzuv, 240, .02), 'bacak': (256, bacak, 200, .02), 'ayak': (256, ayak, 260, .02), 'anahtar': (256, anahtar, 320, .02), 'tabla': (512, tabla, 700), 'asansor': (512, asansor, 500), 'yay': (256, yay, 700), 'disli': (256, disli, 420, .02), 'bayrak': (512, bayrak, 520), **{k: v for k, v in DOGA.items() if k != 'bridge'}}
