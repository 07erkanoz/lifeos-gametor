"""Böcek Avı arenası: ortada açıklık (sandıklar canlı fizik cismi, src/main.js), çevrede dere ve kayalar"""
AYAR = dict(durak=None)
MAPS = {'bahce': dict(title='Arka Bahçe', seed=23, size=72, tone='autumn', engebe=1.6, density=.36, bitki=dict(leafA=.5, leafB=.5, fernA=1.4), gunes=(-.62, .30, .62), gunes_renk=(1.0, .78, .52),
    stream=[(-42, 26), (-26, 23), (-10, 25), (6, 22), (22, 25), (42, 22)], stream_w=2.4, level=(.6, -.5), pond=(-14, 24, 6), hills=[(-30, -26, 5, 9), (30, -28, 4, 9), (31, 6, 3, 7)],
    roads=[dict(w=3.2, closed=True, pts=[(-12, -14), (0, -17), (12, -14), (16, -3), (12, 9), (0, 12), (-12, 9), (-16, -3)]), dict(w=2.4, closed=False, pts=[(-16, -3), (-7, -2), (0, -2), (8, -2), (16, -3)])],
    places=[], duraklar=[dict(id='orta', at=(0, -2.9))],
    props=[('stump', -20, -14, 0, 1.2), ('stump', 20, 12, 1, 1.3), ('log', 0, -24, 1.5, 1.4), ('log', -22, 10, .3, 1.2), ('tree', -24, -4, 0, 1.6), ('tree', 24, -14, 1, 1.7), ('tree', 8, 30, 2, 1.5), ('tree', -8, -31, 3, 1.4), ('pinecone', 21, 2, 0, 1.8), ('pencil', 12, 18, 1.2, 1.4), ('bottlecap', -14, 15, 0, 1.4), ('fence', -9, -21, .2, 1.2), ('fence', 9, -21, -.2, 1.2), ('fence', 20, -7, 1.4, 1.2)])}
