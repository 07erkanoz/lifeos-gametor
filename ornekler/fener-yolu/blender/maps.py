"""Oyun hattı y = 0 boyunca soldan sağa; kamera y = -15'ten bakar, arka plan +y tarafında."""
AYAR = dict(isik_orta=('tabla',), isik_yuksek=dict(yay=.8, bayrak=2., fener=1.6))
T = lambda x, z: ('tabla', x, 0, 0, 1., z)
F = lambda x, y=2.3: ('fener', x, y, 1.57, 1.)
MAPS = {'yol': dict(title='Fener Yolu', seed=11, size=72, tone='autumn', engebe=1.1, density=.4, bitki=dict(mushA=2, mushB=2),
    stream=[(-14, 42), (-9, 26), (-4, 12), (0, 0), (5, -12), (14, -26), (20, -42)], stream_w=2.6, level=(1., -.4), pond=(0, 0, 10), hills=[(-20, 22, 4, 9), (22, 21, 5, 10), (3, 31, 5, 8), (-31, 12, 3, 7)],
    roads=[dict(w=3.4, closed=False, pts=[(-33, 0), (-26, 0), (-19, 0), (-12.5, 0)]), dict(w=3.4, closed=False, pts=[(12.5, 0), (19, 0), (26, 0), (33, 0)])], places=[], duraklar=[dict(id='bas', at=(-30, 0), face=(-20, 0))],
    props=[T(-8.6, -0.31), T(-4.6, 0.69), T(4.6, 0.69), T(8.6, -0.21), T(-20, 0.69), T(20.5, 0.89), T(24.4, 2.39), F(-27), F(-15), F(14.5), F(27.5), ('yay', 16.8, 0, 0, 1.), ('bayrak', 31, .5, 0, 1.), ('tree', -24, 9, 0, 1.6), ('tree', 12, 13, 1, 1.8), ('tree', 28, 10, 2, 1.5), ('tree', -12, 17, 2, 1.5), ('stump', -17, 7, .4, 1.3), ('log', 19, 6.5, .3, 1.2), ('fence', -23, 3.4, 0, 1.1), ('fence', 23, 3.6, 0, 1.1)])}
