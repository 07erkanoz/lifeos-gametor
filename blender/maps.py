"""Harita tanımları (Blender düzlemi: x sağ, y ileri; birim = oyun birimi). Oyun ekseni: X=x, Y=z, Z=-y"""
# Motorun harita üreticisine oyuna özgü ayarlar
AYAR = dict(taban=dict(post=3.7, teapot=3.7, boot=3.7), isik_buyuk=('post', 'bakery', 'teapot', 'mill', 'lantern', 'boot'), doner=[dict(ev='mill', varlik='millwheel', yer=(-2.75, 0, 1.15), hiz=.7)])
MAPS = {
 'vadi': dict(
    title='Yosun Vadisi', seed=11, size=120, tone='moss',
    stream=[(-66, 40), (-50, 35), (-36, 30), (-24, 19), (-16, 9), (-5, -3), (8, -11), (22, -19), (36, -29), (48, -37), (66, -45)], stream_w=2.5, level=(3.4, -0.6), pond=(22, -19, 9.5),
    hills=[(17, 19, 8.5, 13), (-46, 8, 4, 12), (-20, -52, 3.5, 11), (52, 44, 5, 13), (46, -56, 3, 9)],
    roads=[dict(w=2.1, closed=True, pts=[(-40, -30), (-22, -37), (-2, -34), (16, -40), (34, -47), (48, -48), (52, -36), (49, -20), (46, -4), (47, 12), (40, 26), (24, 38), (6, 41), (-10, 34), (-22, 21), (-34, 6), (-46, -8), (-47, -22)]),
           dict(w=1.8, closed=False, pts=[(-2, -34), (-3, -22), (1, -6), (7, 6), (22, 6), (36, 2), (46, -4)]),
           dict(w=1.7, closed=False, pts=[(22, 6), (30, 12), (28, 24), (17, 27), (10, 20), (14, 14)])],
    bridges=[dict(road=0, at=(-20, 14.5)), dict(road=1, at=(1.4, -7.5))], fords=[dict(road=0, at=(51.5, -39))],
    places=[dict(id='post', name='Kibrit Postanesi', at=(-37, -40.5), face=(-35.5, -31.5)), dict(id='bakery', name='Mantar Fırın', at=(26, 49), face=(22, 39)), dict(id='teapot', name='Çaydanlık Ev', at=(56, 4.5), face=(46, 3)),
            dict(id='mill', name='Tıpa Değirmeni', at=(-27.6, 27.1), face=(-15.5, 28.6), wheel=True), dict(id='lantern', name='Makara Feneri', at=(18.6, 17.8), face=(13.2, 15.6)), dict(id='boot', name='Çizme Tamirhanesi', at=(6, -48), face=(8.5, -37.2))],
    props=[('stump', -4, 14, 0.4, 1.25), ('stump', 40, -10, 2.0, 1.0), ('log', -30, -12, .7, 1.25), ('log', 33, 31, 2.2, 1.0), ('tree', -52, 26, 0, 1.6), ('tree', 34, 51, 1, 1.4), ('tree', 35, 14, 2.4, 1.2), ('tree', -12, -48, 4, 1.5), ('tree', -10, 50, 5, 1.7), ('tree', 26, -53, .5, 1.3), ('tree', -30, -22, 1.8, 1.15),
           ('pinecone', -14, -26, 0, 1.6), ('pinecone', 13, 48, 1, 1.3), ('pinecone', 54, -13, 2, 1.8), ('pencil', 14, -30, .9, 1.4), ('bottlecap', -8, -42, 0, 1.3), ('bottlecap', 40, 38, 0, 1.2), ('sign', -5.6, -30.6, .5, 1.1), ('sign', 43, -.6, 2.6, 1.1), ('sign', -26.6, 21.5, 4, 1.1), ('sign', 20, 9.5, 1, 1.1), ('sign', 45.5, -44.5, 0, 1.1),
           ('fence', -27, -39, -.15, 1.1), ('fence', -23.4, -39.9, -.1, 1.1), ('fence', 49.8, 9, 1.5, 1.1), ('fence', 50, 12.6, 1.6, 1.1), ('fence', 32.5, 41, -1.0, 1.1), ('fence', 34, 38, -.9, 1.1), ('fence', 20.5, -44.6, -.45, 1.1)],
    density=1.0,
    kameralar=[('posta', 0, (-33, -33.5), 8.5, 4.2, -2.5), ('kopru', 0, (-15, 18.8), 8.2, 4.0, -2.5), ('golet', 0, (47.5, -28), 9, 4.2, 3, 2, 36, True), ('fener', 2, (28, 22), 8.5, 4, 2)]),
 'gecit': dict(
    title='Bakır Güz Geçidi', seed=37, size=120, tone='autumn',
    stream=[(10, 66), (6, 50), (10, 36), (2, 24), (-6, 12), (2, -2), (14, -12), (10, -26), (-2, -38), (-8, -52), (-8, -66)], stream_w=2.4, level=(4.2, -1.0), pond=(3, 1, 8.5),
    hills=[(-34, 22, 11, 15), (38, 30, 7, 14), (42, -34, 9, 14), (-38, -42, 5, 13), (-50, -6, 4, 9)],
    roads=[dict(w=2.0, closed=True, pts=[(-30, -30), (-14, -34), (4, -38), (22, -44), (40, -50), (52, -36), (50, -16), (38, -4), (40, 12), (52, 26), (46, 44), (26, 46), (6, 44), (-14, 48), (-32, 44), (-50, 34), (-52, 14), (-38, 2), (-40, -16)]),
           dict(w=1.7, closed=False, pts=[(-38, 2), (-24, 8), (-20, 20), (-30, 30), (-42, 26), (-41, 17), (-34, 17)]),
           dict(w=1.8, closed=False, pts=[(-24, 8), (-12, 14), (-4, 17), (10, 16), (24, 10), (38, 6)])],
    bridges=[dict(road=0, at=(7.3, 44.4)), dict(road=2, at=(-2.5, 17.5))], fords=[dict(road=0, at=(-1, -36.8))],
    places=[dict(id='post', name='Kibrit Postanesi', at=(-42, -34), face=(-33, -26)), dict(id='bakery', name='Mantar Fırın', at=(28, 55), face=(26, 47)), dict(id='teapot', name='Çaydanlık Ev', at=(28, -34), face=(27, -43.5)),
            dict(id='mill', name='Tıpa Değirmeni', at=(12.4, -30.6), face=(14, -39.8), wheel=True), dict(id='lantern', name='Makara Feneri', at=(-31, 21.5), face=(-35.6, 17.4)), dict(id='boot', name='Çizme Tamirhanesi', at=(47, 4), face=(40.2, 4))],
    props=[('stump', -10, 30, 0, 1.3), ('stump', 24, -20, 1, 1.2), ('log', 18, 28, .7, 1.4), ('log', -22, -46, 2, 1.2), ('log', 30, 20, 2.8, 1.1), ('tree', -48, 46, 0, 1.6), ('tree', 16, 52, 1, 1.4), ('tree', 54, 14, 2.4, 1.5), ('tree', -24, -12, 4, 1.7), ('tree', 34, -56, 5, 1.4), ('tree', -52, -26, .5, 1.5), ('tree', 18, 2, 1.8, 1.2),
           ('pinecone', -16, 0, 0, 2.0), ('pinecone', 34, 38, 1, 1.6), ('pinecone', -20, -40, 2, 1.8), ('pencil', 44, 20, .9, 1.4), ('bottlecap', -44, -8, 0, 1.3), ('bottlecap', 14, -48, 0, 1.2), ('sign', -36, 5, .5, 1.1), ('sign', 36, 8.5, 2.6, 1.1), ('sign', -20.6, 11, 4, 1.1),
           ('fence', -33, -24, 1.2, 1.1), ('fence', 42.7, 9, 1.4, 1.1), ('fence', 31, 49.5, 0, 1.1)],
    density=.85,
    kameralar=[('posta', 0, (-30, -30), 8.5, 4.2, -2.5), ('kopru', 0, (12, 44), 8.2, 4.0, -2.5), ('fener', 1, (-28, 30), 8.5, 4, 2)]),
}
