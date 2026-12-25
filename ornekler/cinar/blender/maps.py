"""Yeşil Vadi: oyun hattı y = 0 boyunca soldan sağa, kamera -y'den bakar, orman +y'de derinleşir. Hat üstündeki parçalar oyunla ortak dosyadan: src/bolum.json"""
import json, math, os, random
from macera_esya_tac import TAC
B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'bolum.json')))
AYAR = dict(dunya='acik', zeminler=['moss', 'dirt', 'pebbles', 'litter'], durak=None, tac=TAC, birikinti=None, yolpayi={'dev0': 1.6, 'dev1': 1.6, 'egik': 1.2, 'ulu': 0, 'kutuk': 0},
    gok=dict(resim='whipple_creek_regional_park_04', dag=0, tepeler=0, zemin='#2c3a18', resimGuc=1.15), isik_buyuk=('ulu',), isik_orta=('tabla', 'kutuk', 'dev0', 'dev1', 'egik'), isik_yuksek=dict(ulu=(10., 4.5), dev0=(9.5, 3.2), dev1=(9.5, 3.2), egik=1.9))
r = random.Random(12); AGAC = []
DERE = [(-36, -90), (-34, -40), (-31, -14), (-30, 0), (-26, 9), (-14, 15), (0, 13), (9, 8), (15, 2), (23, 9), (34, 13), (43, 8), (45, 0), (46, -14), (49, -40), (52, -90)]
def kuru(x, y):   # suya basmayan yer
    d = math.hypot(x - 15, y) - 7
    for (a, b), (c, e) in zip(DERE, DERE[1:]): t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2))); d = min(d, math.hypot(x - a - t * (c - a), y - b - t * (e - b)))
    return d > 5
def bos(x, y, a): return kuru(x, y) and all(math.hypot(x - p[1], y - p[2]) > a for p in AGAC) and math.hypot(x - B['son'], y - 4) > 9
def dik(ad, y0, y1, adet, a, k0, k1):
    n = t = 0
    while n < adet and t < 4000:
        t += 1; x, y = r.uniform(-68, 68), r.uniform(y0, y1)
        if bos(x, y, a): AGAC.append((ad() if callable(ad) else ad, round(x, 2), round(y, 2), round(r.uniform(0, 6.28), 2), round(r.uniform(k0, k1), 2))); n += 1
dev = lambda: r.choice(('dev0', 'dev1'))
dik(dev, 7.5, 13, 15, 6.5, .8, 1.05); dik(dev, 15, 30, 30, 5.2, 1., 1.4); dik(dev, 32, 52, 30, 5.5, 1.2, 1.7); dik('tree', 5.5, 20, 13, 5., .8, 1.25); dik('egik', 4., 10, 8, 4.5, .7, 1.15); dik('stump', 4.5, 12, 5, 4., .55, .8); dik('pinecone', 2.6, 5, 5, 3., .55, .8)
MAPS = {'vadi': dict(title='Yeşil Vadi', seed=23, size=144, tone='moss', engebe=1.5, density=.62, yastik=1, serit=(-9, 46), gorus=.27, kenar=2, kaya=.9, gunes=(-.62, -.34, .70), gunes_renk=(1., .88, .66), bitki=dict(mossA=1.5, mossB=1.5, flower=5, mushA=3.4, mushB=3.2, fernA=3.6, fernB=3.4, clover=3, grass=3.2, spore=2, acorn=.4, leafA=.5, leafB=.5),
    stream=DERE, stream_w=2.5, level=(-.8, -1.0), pond=(15, 0, 10),
    hills=[(-52, 24, 5, 12), (-34, 34, 6, 13), (-6, 34, 6, 12), (20, 32, 5, 12), (44, 30, 6, 13), (66, 26, 5, 12)] + [(x, 60, 15, 18) for x in range(-64, 65, 16)] + [(-66, 14, 9, 9), (-66, 28, 11, 12), (-65, 44, 13, 14), (68, 15, 9, 9), (67, 30, 11, 12), (66, 45, 13, 14), (70.5, 12, 11, 8), (-70.5, 11, 9, 7)],
    roads=[dict(w=2.3, closed=False, pts=p) for p in ([(-71, 0), (-60, 0), (-48, 0), (-37, 0)], [(-23.5, 0), (-14, 0), (-5, 0), (2, 0)], [(28.5, 0), (32, 0), (36, 0), (40, 0)], [(49.8, 0), (54, 0), (60, .4), (70, 1)])],
    duraklar=[dict(id='bas', at=(B['x0'], 0))],
    props=[('tabla', x, 0, 0, 1., z) for x, z in B['tablalar']] + [('kutuk', x, 0, x % 3, 1., round((k - 1.), 2)) for x, k in B['kutukler']] + [('ulu', B['son'], 4.4, 0, 1.)] + AGAC)}
