"""Gülle: açık çöl. Tezgâh ve üstündekiler src/main.js içinde fizik cismi; burada yalnız dünya var (dere yok, tepsi yok)."""
AYAR = dict(dunya='acik', zeminler=['kum', 'kaya', 'kaya', 'kum'], durak=None, yaprak=(2.3, 1.75, .95), gok=dict(zemin='#c9a06a', tepe='#a5683f'))
MAPS = {'ilk': dict(title='Kızıl Vadi', seed=8, size=88, engebe=1.8, kumul=(1.5, 13), density=.36, kaya=.45, bitki={'*': 0, 'grass': .22}, gunes=(-.60, .30, .50), gunes_renk=(1.0, .86, .66), hills=[(-28, 24, 5, 9), (26, 28, 6, 10), (32, -14, 4, 8), (-33, -8, 4, 8)],
    roads=[dict(w=4.5, closed=False, pts=[(0, -18), (0, -10), (0, -2), (0, 8)])], duraklar=[dict(id='bas', at=(0, -11), face=(0, 0))],
    serp=[('kaktus', 26, .7, 1.5, dict(yol=3, bosluk=1.5, egim=.05))],
    props=[('log', 13, 1, .9, 1.3), ('sign', 4.5, -13, .4, 1.2)])}
