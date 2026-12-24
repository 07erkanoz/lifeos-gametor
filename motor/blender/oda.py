"""Varsayılan çevre: bulanık atölye odası. Oyun kendi çevresini isterse blender/cevre.py içinde aynı adlı kur(s, k, draft) işlevini tanımlar."""
from lib import *
import malzeme as A
def kur(s, k):
    """bulanık atölye: pencere, raflar, masa"""
    R_ = random.Random(3)
    k.box((1400, 1400, 4), (0, 0, -14), mat=A.wood('#a5713f', '#5b381c', 'Y', .012, .35, wear=False)); wall = A.plain('#c9bda6', .9); D = 620
    k.box((2 * D, 10, 900), (0, D, 300), mat=wall); k.box((2 * D, 10, 900), (0, -D, 300), mat=wall); k.box((10, 2 * D, 900), (D, 0, 300), mat=wall); k.box((10, 2 * D, 900), (-D, 0, 300), mat=wall); k.box((2 * D, 2 * D, 10), (0, 0, 700), mat=A.plain('#e8e2d4', .9))
    # pencere (güneş yönünde, -x +y)
    def em(c, e): m = M('em'); m.mat = m.done(c, .5, 0, emit=e); return m.mat
    for x0 in (-430, -190): k.box((205, 6, 420), (x0, D - 8, 330), mat=em((.72, .86, 1.), 17)); k.box((14, 14, 430), (x0, D - 14, 330), mat=A.plain('#f0e8d8')); k.box((215, 14, 14), (x0, D - 14, 360), mat=A.plain('#f0e8d8'))
    for y0 in (-120, 180): k.box((6, 230, 420), (-D + 8, y0, 330), mat=em((.80, .90, 1.), 13)); k.box((14, 14, 430), (-D + 14, y0, 330), mat=A.plain('#f0e8d8'))
    k.box((900, 40, 14), (0, D - 34, 105), mat=A.plain('#d9c7a5'))
    cols = ['#b5462e', '#2f6f7c', '#d59a2f', '#5b7a4a', '#7b3f5a', '#e2d3b0', '#4a4038', '#8a5a34']
    for wz in (70, 200, 330, 460):   # raflar: +x ve -y duvarları
        k.box((70, 1000, 10), (D - 40, 0, wz), mat=A.plain('#8a5f38')); k.box((1000, 70, 10), (0, -D + 40, wz), mat=A.plain('#8a5f38')); y = -480
        while y < 480: b = R_.uniform(14, 52); h = R_.uniform(40, 105); k.box((R_.uniform(30, 55), b * .92, h), (D - 40, y + b / 2, wz + 5 + h / 2), mat=A.plain(R_.choice(cols), R_.uniform(.3, .9))); y += b + (R_.random() < .2) * 30
        x = -480
        while x < 480: b = R_.uniform(14, 60); h = R_.uniform(35, 105); k.box((b * .92, R_.uniform(30, 55), h), (x + b / 2, -D + 40, wz + 5 + h / 2), mat=A.plain(R_.choice(cols), R_.uniform(.3, .9))); x += b + (R_.random() < .2) * 30
    for i in range(9): k.ball(9, (D - 90, -400 + 100 * i, 560 + 14 * math.sin(i * 2)), em((1., .62, .26), 40), sub=2); k.ball(9, (-400 + 100 * i, -D + 90, 560 + 14 * math.cos(i * 2)), em((1., .62, .26), 40), sub=2)
    lf = A.plain('#4d7a34', .6)   # pencere önü bitkileri
    for x0 in (-520, -310, -60, 60, 230):
        k.lathe([(22, 0), (32, 50), (30, 52), (0, 48)], 14, (x0, D - 60, 112), mat=A.plain('#b8663c', .8))
        for i in range(16): a = R_.uniform(0, 6.28); e = R_.uniform(.5, 1.3); k.box((13, 60, 2), (x0 + 28 * math.cos(a), D - 60 + 28 * math.sin(a), 185 + 26 * e), (e, 0, a - 1.57), lf)
    k.lathe([(38, 0), (44, 60), (43, 95), (0, 90)], 24, (330, 260, -12), mat=A.ceramic('#dfe4dc', '#b5462e')); k.box((160, 110, 22), (-330, -280, 0), (0, 0, .4), A.plain('#2f6f7c')); k.box((150, 100, 18), (-325, -284, 20), (0, 0, .25), A.plain('#c9a24b')); k.cyl(5, 190, (260, -300, -6), (math.pi / 2, 0, .7), A.plain('#e0a52a'), 6)
    l = bpy.data.lights.new('l', 'AREA'); l.energy = 5.5e6; l.size = 500; l.color = (1, .9, .78); link(bpy.data.objects.new('l', l)).location = (0, 0, 690)
