"""Karakol: duvarlı üs. Binalar 4 m'lik parçalardan kurulur; '.' duvar, 'k' kapı, 'p' pencere, ' ' boş."""
import math
AYAR = dict(dunya='acik', zeminler=['foto_gravelly_sand', 'foto_sandy_gravel_02', 'foto_rocky_trail_02', 'foto_coast_sand_05'], durak=None, yaprak=(1.05, .92, .6), gok=dict(resim='kloofendal_48d_partly_cloudy_puresky', zemin='#b8a283', tepe='#b39a7c', dag=170), lambalar={'lamba': dict(guc=340, renk='#ffd7a0', yer=(0, 0, -.16))}, isik_buyuk=('doseme', 'cati', 'cevre'), isik_orta=('duvar', 'kapi', 'pencere', 'konteyner', 'konteynerB', 'merdiven', 'korkuluk'))
P = {'.': 'duvar', 'k': 'kapi', 'p': 'pencere'}
def bina(x0, y0, nx, ny, kuzey, guney, bati, dogu, ic=(), damda=True):
    L = []; ek = lambda c, x, y, a: L.append((P[c], x, y, a, 1., 0.)) if c in P else None
    for i, c in enumerate(kuzey): ek(c, x0 + 4 * i + 2, y0 + 4 * ny, 0)
    for i, c in enumerate(guney): ek(c, x0 + 4 * i + 2, y0, math.pi)
    for i, c in enumerate(bati): ek(c, x0, y0 + 4 * i + 2, math.pi / 2)
    for i, c in enumerate(dogu): ek(c, x0 + 4 * nx, y0 + 4 * i + 2, -math.pi / 2)
    for c, x, y, a in ic: ek(c, x0 + x, y0 + y, a)
    for i in range(nx):
        for j in range(ny): L += [('cati', x0 + 4 * i + 2, y0 + 4 * j + 2, 0, 1., 3.), ('doseme', x0 + 4 * i + 2, y0 + 4 * j + 2, 0, 1., 0.)]
    L += [('lamba', x0 + 2 * nx + (0 if nx < 3 else s * 3), y0 + 2 * ny, 0, 1., 2.99) for s in ((0,) if nx < 3 else (-1, 1))]
    if damda:
        for i in range(nx): L += [('korkuluk', x0 + 4 * i + 2, y0 + .1, 0, 1., 3.22), ('korkuluk', x0 + 4 * i + 2, y0 + 4 * ny - .1, 0, 1., 3.22)]
    return L
Q = math.pi / 2
K = lambda t, x, y, a=0., s=1., z=0.: (t, x, y, a, s, z)
B = bina(-22, 4, 3, 2, 'p.p', 'pkp', '.p', '.k', [('k', 8, 2, Q), ('.', 8, 6, Q)]) + [K('merdiven', -14, 1.45, -Q)][:0] + bina(10, 6, 2, 3, 'pp', 'k.', 'pkp', '.p.', [('k', 2, 8, 0), ('.', 6, 8, 0)], damda=False) + bina(8, -16, 2, 1, 'kp', 'p.', 'p', '.', damda=False)
C = [K('cevre', x, 24) for x in (-24, -16, -8, 0, 8, 16, 24)] + [K('cevre', x, -24) for x in (-24, -16, 16, 24)] + [K('cevre', -28, y, Q) for y in (-20, -12, -4, 4, 12, 20)] + [K('cevre', 28, y, Q) for y in (-20, -12, -4, 4, 12, 20)] + [K('cevre', -9, -24, 0, .5), K('cevre', 9, -24, 0, .5)]
S = [K('konteyner', -19, -6, .05), K('konteynerB', -13.2, -9.5, Q), K('konteyner', 23, -4, Q + .04), K('konteynerB', 1, 19.5, .02), K('kumtorba', 0, -9, .1), K('kumtorba', -5, -2, -.5), K('kumtorba', 5.2, 1.5, .4), K('kumtorba', -7, 14, Q), K('kumtorba', 3.5, 11, -.2), K('kumtorba', -20, -15, .3), K('kumtorba', 17, 2.5, 0),
     K('bariyer', -4.6, -20, .2), K('bariyer', 4.4, -19.3, -.15), K('bariyer', 1, -15, .05), K('bariyer', -8.2, -14, Q), K('bariyer', 6, -8, 1.2), K('bariyer', 22, 8, .2), K('bariyer', -2, 6, .1),
     K('masa', -19.5, 9.8, .05), K('masa', 14, 15.6, Q), K('masa', 13.5, -14, .1), *[K('wooden_crate_02', *q) for q in ((-15.5, 6, .3, 1.5), (-17, -3.9, .2, 1.6), (-16.1, -3.7, .5, 1.4), (12, 16.5, .1, 1.5), (3.2, -9.4, .4, 1.6), (21.2, -8.4, .1, 1.7), (-24.5, 19, .5, 1.8), (-23.4, 19.4, .1, 1.5), (6.5, 16.6, .3, 1.6), (-3.3, 1.3, .8, 1.5))],
     *[K('Barrel_01', *q) for q in ((-10.8, -6, 0), (-10.2, -6.6, 1), (25.4, 15, 2), (24.8, 15.6, 0), (4.6, 17, 1), (-25, 1, 0), (9.2, -10.6, 1), (17.2, -10.9, 2), (-2.5, -13.4, .5), (19.2, 19.4, 0), (18.6, 20.1, 1.4))]]
MAPS = {'us': dict(title='Karakol', seed=12, size=96, engebe=1.3, kumul=(.35, 13), density=.3, kaya=.3, bitki={'*': 0, 'grass': .12}, gunes=(-.55, -.42, .66), gunes_renk=(1.0, .92, .80), hills=[(-42, 40, 5, 8), (42, 40, 6, 9), (43, -40, 5, 8), (-43, -38, 5, 8), (0, 45, 4, 7)],
    roads=[dict(w=6., closed=False, pts=[(0, -44), (0, -30), (0, -18), (0, -4), (-1, 9)])], duraklar=[dict(id='bas', at=(0, -21), face=(0, 0))], props=B + C + S)}
