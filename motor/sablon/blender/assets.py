"""Oyuna özgü 3B varlıklar. Ad: (doku boyu, kuran işlev, hedef üçgen). Doğa varlıkları motordan hazır gelir."""
from lib import *
from malzeme import *
from doga import *

def oyuncu(k):   # ayak hizası z=0, yüz +Y
    k.lathe([(0, 0), (.3, 0), (.36, .1), (.3, .75), (.16, .95), (0, 1.)], 20, mat=paint('#2f7f8c', .3)); k.ball(.26, (0, 0, 1.15), paint('#e9dcc0', .4), sub=3)
    for x in (-.1, .1): k.ball(.045, (x, .23, 1.2), glow('#30261a', .2), sub=2)

ASSETS = {'oyuncu': (512, oyuncu, 700, .02), **DOGA}
