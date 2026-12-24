"""Haritalar (metre; x sağ, y ileri). Ayrıntı: motor/README.md"""
AYAR = dict()
MAPS = {'ilk': dict(title='İlk Harita', seed=3, size=72, tone='moss', engebe=2., density=.36,
    stream=[(-42, 14), (-20, 11), (0, 13), (20, 11), (42, 14)], stream_w=2.4, level=(1., -.4), hills=[(-24, -20, 3, 9), (24, -22, 3, 9)],
    roads=[dict(w=2.4, closed=True, pts=[(-10, -14), (0, -17), (10, -14), (14, -4), (8, 4), (-8, 4), (-14, -4)])],
    places=[], duraklar=[dict(id='bas', at=(0, -17))],
    props=[('stump', -16, -10, 0, 1.2), ('log', 16, 2, .6, 1.2), ('tree', -22, 4, 0, 1.6), ('sign', 3, -10, 0, 1.)])}
