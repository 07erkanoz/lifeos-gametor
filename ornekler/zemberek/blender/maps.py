"""Zemberek haritası. props 6. değeri = başlangıç durağına göre yükseklik (platform zinciri)"""
AYAR = dict(isik_orta=('tabla',), isik_yuksek=dict(yay=.8, bayrak=2.), lamba='lamp')
T = lambda x, y, z, a=0.: ('tabla', x, y, a, 1.0, z)
MAPS = {'golet': dict(title='Paslı Gölet', seed=5, size=72, tone='moss', engebe=2.2, density=.36, bitki=dict(mossA=1.2, mossB=1.2, flower=2, mushA=2),
    stream=[(-42, 8), (-28, 6), (-14, 3), (0, 1), (14, 3), (28, 7), (42, 8)], stream_w=2.6, level=(1.2, -.4), pond=(0, 1, 11), hills=[(-24, -20, 3, 9), (24, -22, 2.5, 8), (22, 26, 4, 9), (-22, 25, 3.5, 9)],
    roads=[dict(w=1.5, closed=False, pts=[(-6, -31), (-2, -26), (1, -20), (0, -14)]), dict(w=1.5, closed=False, pts=[(-1, 17), (3, 22), (0, 28), (-6, 31)])],
    places=[], duraklar=[dict(id='bas', at=(-3.23, -28.81)), dict(id='son', at=(-1.88, 30.14))],
    props=[T(0, -12, .5), T(3.8, -9.6, 1.3, .2), T(7.6, -7, 2.1), T(7.2, -2.6, 2.9, -.15), ('yay', 7.2, -2.6, 0, 1., 2.9), T(3, .6, 6.2), T(-1.4, -1, 6.9, .1), T(-9.4, -1.2, 6.9), T(-11, 3.4, 5.9, .3), T(-7.6, 6.8, 4.9), T(.6, 7.2, 4.9, -.1), T(3.4, 11, 3.6), T(.4, 14.4, 2.2, .15),
        ('bayrak', -4.4, 29.2, 0, 1.0), ('stump', -14, -20, .4, 1.1), ('stump', 14, 20, 2, 1.2), ('log', 12, -22, .7, 1.1), ('tree', -22, -12, 0, 1.6), ('tree', 23, 14, 1, 1.7), ('tree', -20, 18, 2, 1.4), ('tree', 18, -28, 3, 1.5), ('pencil', -10, 24, .9, 1.3), ('bottlecap', 8, 26, 0, 1.3), ('pinecone', -8, -22, 0, 1.4), ('sign', 2.6, -24, .5, 1.1), ('fence', 4.5, -17, 1.4, 1.1), ('fence', -4, -17, 1.6, 1.1)])}
