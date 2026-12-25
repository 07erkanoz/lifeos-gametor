"""Kapalı mekân ve platform oyunlarının hazır eşyası (platformOyunu bu adları kullanır). Oyunun assets.py dosyasında:
  from sahne_esya import SAHNE; ASSETS = {**SAHNE}"""
from lib import *
from malzeme import *
DEMIR = lambda: metal('#4d4036', .55, '#2a1d14', .8)
PIRINC = lambda: metal('#b98a3c', .34, '#4b3417', .6)
def kavanoz(k):   # elde taşınan ışık: orijin askının üstü
    c = glow('#ffb24a', 2.4); k.lathe([(.0, -.21), (.050, -.21), (.060, -.195), (.062, -.10), (.054, -.075), (.040, -.062), (.040, -.055)], 16, mat=c)
    P = PIRINC(); k.cyl(.046, .022, (0, 0, -.052), mat=P, bevel=.004); k.cyl(.064, .008, (0, 0, -.207), mat=P, bevel=.003); k.lathe([(.0, -.028), (.030, -.036), (.045, -.043)], 14, mat=P)
    k.tube([(-.046, 0, -.055), (-.04, 0, -.012), (0, 0, .004), (.04, 0, -.012), (.046, 0, -.055)], .0035, P)
    for i in range(4): a = i * 1.571 + .785; k.tube([(.047 * math.cos(a), .047 * math.sin(a), -.06), (.066 * math.cos(a), .066 * math.sin(a), -.11), (.064 * math.cos(a), .064 * math.sin(a), -.205)], .0028, P)
def asa(k):   # nöbetçinin asası: orijin elin tuttuğu yer, ucu yukarıda kıvrık; fener ucundan sarkar (js 'fener')
    T = wood('#5b3d25', '#2b1a10', 'Z', gloss=.7); k.tube([(0, 0, -1.02), (.008, 0, -.5), (0, 0, 0), (-.008, 0, .5), (0, .0, .80), (0, .035, .96), (0, .13, 1.05), (0, .25, 1.03), (0, .30, .94), (0, .27, .87)], [.017, .018, .019, .019, .021, .022, .021, .018, .014, .011], T, seg=8)
    P = DEMIR()
    for z in (-1.0, .16, .74): k.cyl(.026, .04, (0, 0, z), mat=P, bevel=.006)
    k.tube([(0, .27, .875), (0, .285, .85), (0, .27, .825), (0, .255, .85)], .004, P, closed=True)
def fener(k):   # camgöbeği kandil; orijin halkası
    P = DEMIR(); c = glow('#7fe9dc', 2.4); k.lathe([(0, -.03), (.02, -.035), (.055, -.075), (.085, -.10), (.088, -.112)], 6, mat=P); k.cyl(.078, .018, (0, 0, -.345), mat=P, seg=6); k.lathe([(0, -.39), (.03, -.38), (.05, -.352)], 6, mat=P); k.tube([(0, 0, -.03), (.018, 0, -.012), (0, 0, .006), (-.018, 0, -.012)], .004, P, closed=True)
    for i in range(6): a = i * math.pi / 3; k.cyl(.006, .235, (.070 * math.cos(a), .070 * math.sin(a), -.225), mat=P, seg=6, bevel=0)
    k.lathe([(0, -.335), (.045, -.335), (.056, -.29), (.056, -.17), (.04, -.12), (0, -.115)], 12, mat=c)
def kaide(k):   # kolun taş yuvası
    S = stone(0, .25); D = DEMIR(); k.box((.62, .42, .30), (0, 0, .15), mat=S, bevel=.03, taper=.86, warp=.008); k.cyl(.13, .20, (0, 0, .34), (math.pi / 2, 0, 0), mat=D); k.cyl(.05, .30, (0, 0, .34), (math.pi / 2, 0, 0), mat=PIRINC())
def kolu(k):   # dönen kol: orijin mili
    D = DEMIR(); k.tube([(0, 0, 0), (0, 0, .35), (0, 0, .70)], [.026, .022, .02], D); k.cyl(.035, .16, (0, 0, .74), mat=wood('#6b4527', '#35200f', 'Z', gloss=.6)); k.ball(.04, (0, 0, .83), PIRINC())
def kapi(k):   # inip kalkan demir parmaklık: 5 m boy, 1.9 derinlik
    D = DEMIR()
    for i in range(7): y = -.87 + i * .29; k.cyl(.032, 4.8, (0, y, 2.6), mat=D, seg=8, bevel=0); k.lathe([(0, 0), (.042, .16), (.034, .24)], 8, (0, y, 0), mat=D)
    for z in (.55, 1.55, 2.55, 3.55, 4.55): k.box((.055, 1.86, .10), (0, 0, z), mat=D, bevel=.012)
def mesale(k):   # duvar kandili: orijin duvar bağlantısı, +Y öne
    D = DEMIR(); k.box((.10, .03, .26), (0, .015, 0), mat=D, bevel=.01); k.tube([(0, .03, -.06), (0, .16, -.10), (0, .24, -.02)], .013, D); k.lathe([(0, -.02), (.05, 0), (.085, .07), (.09, .09), (.075, .085), (0, .05)], 12, (0, .24, .0), mat=D); k.lathe([(0, .05), (.03, .07), (.036, .11), (.018, .17), (0, .23)], 10, (0, .24, .0), mat=glow('#ffb050', 2.4))
def orgu(k):   # örgünün bir boğumu: orijin ortada, uzunluğu Z
    S = plain('#1d1412', .5)
    for a in (0, 1): k.ball(.032, ((-1) ** a * .011, 0, .006 * (-1) ** a), S, scale=(.78, .86, 1.05), rot=(0, .55 * (-1) ** a, 0))
def kurdele(k):   # örgünün ucundaki kırmızı kurdele ve altındaki tutam
    R = plain('#b5301f', .8); k.ball(.017, (0, 0, 0), R)
    for a in (-1, 1): k.ball(.034, (a * .036, 0, .006), R, scale=(1., .38, .72), rot=(0, a * -.3, 0)); k.tube([(0, -.004, 0), (a * .018, -.008, -.03), (a * .026, -.006, -.062)], [.009, .010, .006], R)
    k.lathe([(0, -.095), (.010, -.080), (.021, -.045), (.020, -.02), (.012, 0)], 12, mat=plain('#1d1412', .5))
def sandik(k):   # itilen ahşap sandık, 0.95 m
    T = wood('#7a5230', '#3a2413', 'X', gloss=.6); K = wood('#5f3e24', '#2b1a0e', 'Z', gloss=.6); D = DEMIR(); k.box((.89, .89, .89), (0, 0, .475), mat=T, bevel=.012)
    for a in (-1, 1):
        for b in (-1, 1):
            k.box((.11, .11, .95), (a * .42, b * .42, .475), mat=K, bevel=.014); k.box((.74, .10, .11), (0, a * .425, .475 + b * .42), mat=K, bevel=.014); k.box((.10, .74, .11), (a * .425, 0, .475 + b * .42), mat=K, bevel=.014); k.box((.03, .03, .14), (a * .465, b * .465, .88), mat=D, bevel=.004)
def kristal(k):   # kayadan çıkan ışıklı kristal demeti: orijin dibi
    c = glow('#8fe9ff', 1.8)
    for x, y, h, r, e, d in ((0, 0, .52, .075, 0, 0), (.09, .03, .34, .052, .42, .3), (-.10, .02, .38, .055, -.38, 1.2), (.02, .10, .27, .045, .2, 1.9), (-.05, .09, .22, .04, -.6, 2.4)): k.lathe([(0, 0), (r * .8, 0), (r, h * .3), (r * .92, h * .78), (0, h)], 6, (x, y, 0), rot=(0, e, d), mat=c)
SAHNE = {'orgu': (256, orgu, 260, .004), 'kurdele': (256, kurdele, 500, .004), 'kavanoz': (512, kavanoz, 900, .004), 'asa': (512, asa, 900, .01), 'fener': (512, fener, 900, .004), 'kaide': (512, kaide, 700, .02), 'kolu': (256, kolu, 400, .01), 'kapi': (512, kapi, 1600, .01), 'mesale': (512, mesale, 700, .006), 'sandik': (512, sandik, 700, .02), 'kristal': (256, kristal, 260, .01)}
