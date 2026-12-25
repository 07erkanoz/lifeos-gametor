"""Macera (Mario tarzı yandan bakışlı oyun) hazır eşyaları: from macera_esya import MACERA; ASSETS = {**DOGA, **MACERA}
Karşılığı: motor/js/macera.js MODEL tablosu. Kutular 1 m, kökleri alt yüzün ortasında; kameraya bakan yüz -Y (oyunda +Z)."""
from lib import *
from malzeme import *
from plants import dev_dallar, ULU_DAL
from macera_esya_tac import TAC
from macera_dusman import DUSMANLAR

def _kutu(k, W, C, r=.055):   # çerçeveli ahşap küp
    k.box((.90, .90, .90), (0, 0, .5), mat=W, bevel=.03)
    for a in (-1, 1):
        for b in (-1, 1):
            k.box((.13, .13, 1.), (a * .435, b * .435, .5), mat=C, bevel=r * .5); k.box((.76, .13, .13), (0, a * .435, .5 + b * .435), mat=C, bevel=r * .5); k.box((.13, .76, .13), (a * .435, 0, .5 + b * .435), mat=C, bevel=r * .5)
def _yaprak(k, y, s, G, yon):   # yüzde parlayan çınar yaprağı
    P = [(0, -.30), (.04, -.12), (.20, -.17), (.17, -.07), (.31, .02), (.21, .05), (.23, .17), (.11, .12), (0, .33)]; P = P + [(-x, z) for x, z in P[-2:0:-1]]; n = len(P)
    V = [(x * s * yon, y, .5 + z * s) for x, z in P] + [(x * s * yon, y + .05 * yon, .5 + z * s) for x, z in P]; k.add(V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], G, bevel=.008)
def surpriz(k):   # alttan vurulan sürpriz kutusu
    _kutu(k, wood('#e2b066', '#a8743a', 'Z', 1.4), metal('#e0a83a', .28)); G = glow('#fff0a0', 3.2)
    _yaprak(k, -.475, 1.12, G, -1); _yaprak(k, .475, 1.12, G, 1)
def bos(k): _kutu(k, wood('#6d5136', '#3a2817', 'Z', 1.4), wood('#4c3823', '#2a1c10', 'Z', 1.2))
def sandik(k):   # kırılabilen kasa
    W, X = wood('#c0905a', '#74491f', 'X', 1.5), wood('#8f6338', '#4c3018', 'Z', 1.4)
    for i in range(4): k.box((.94, .94, .225), (0, 0, .125 + .25 * i), mat=W, bevel=.022, warp=.004, seed=i)
    for a in (-1, 1):
        for b in (-1, 1): k.box((.12, .12, 1.), (a * .44, b * .44, .5), mat=X, bevel=.02)
        k.box((1.12, .06, .12), (0, a * .475, .5), (0, .78, 0), X, .015); k.box((.06, 1.12, .12), (a * .475, 0, .5), (.78, 0, 0), X, .015)
def tas(k):   # yosunlu taş blok: kırılmaz
    k.box((.98, .98, .98), (0, 0, .5), mat=stone(1, .75), bevel=.07, warp=.02, seed=3)
def palamut(k):   # toplanan altın palamut, ortası z=.35
    A = metal('#f0b030', .2, '#8a5510', .25); k.lathe([(0, 0), (.05, .03), (.17, .13), (.225, .30), (.21, .44)], 14, mat=A); k.lathe([(.22, .40), (.265, .43), (.25, .54), (.15, .64), (.03, .67), (0, .67)], 14, mat=metal('#b8752a', .42, '#4c2c10', .5), wob=lambda a, z: 1 + .035 * math.sin(a * 9 + z * 40)); k.tube([(0, 0, .66), (.02, 0, .74), (.06, 0, .79)], .03, metal('#8a5a24', .5), 6, 1)
def tohum(k):   # ışık tohumu: büyük toplanacak
    G = glow('#c8ff7a', 3.4); H = glow('#fff6c0', 4.)
    k.lathe([(0, 0), (.13, .08), (.24, .28), (.20, .52), (.07, .74), (0, .82)], 10, mat=G)
    for i in range(5):
        a = i * 2 * math.pi / 5; k.tube([(.12 * math.cos(a), .12 * math.sin(a), .04), (.34 * math.cos(a), .34 * math.sin(a), .20), (.36 * math.cos(a), .36 * math.sin(a), .46), (.20 * math.cos(a), .20 * math.sin(a), .66)], [.03, .045, .035, .012], metal('#d8b04a', .3), 6, 2)
    k.ball(.07, (0, 0, .9), H, sub=2)
def mantar(k):   # büyüten mantar
    k.tube([(0, 0, 0), (0, 0, .16), (0, 0, .34)], [.17, .15, .13], mushstem(), 12, 2); k.lathe([(.12, .28), (.36, .26), (.41, .33), (.34, .50), (.18, .62), (0, .66)], 18, mat=mushcap('#c8281c', True))
    for s in (-1, 1): k.ball(.028, (s * .06, -.155, .19), plain('#120c08', .2), (1, .6, 1.7), 2)
def zipzip(k):   # üstüne basınca fırlatan iri mantar: üst z=1
    k.tube([(0, 0, -.3), (.03, 0, .2), (0, 0, .72)], [.42, .33, .36], mushstem(), 14, 2); k.lathe([(.30, .60), (.86, .56), (.98, .66), (.90, .84), (.62, .96), (0, 1.)], 24, mat=mushcap('#e08a1e', True)); k.lathe([(.33, .46), (.47, .43), (.44, .50), (.33, .52)], 16, mat=mushstem()); return dict(cyl=[(0, 0, .85)], kalin=.42)
def disk(k):   # hareketli tabla: yosunlu kütük dilimi, üst z=0
    w = lambda a, z: 1 + .035 * math.sin(a * 3 + 1) + .02 * math.sin(a * 8); k.lathe([(0, -.42), (1.05, -.42), (1.24, -.34), (1.28, -.05), (1.22, 0)], 28, mat=bark(moss=.75), wob=w); k.lathe([(1.22, -.02), (.7, .0), (0, 0)], 28, mat=endgrain(), wob=w)
    for a in (.5, 2.4, 4.2): k.lathe([(0, 0), (.26, .02), (.24, .06), (0, .1)], 10, (1.24 * math.cos(a), 1.24 * math.sin(a), -.2), mat=plain('#c98d4d', .7, 0, .7))
def curuk(k):   # basınca sallanıp düşen tahta, üst z=0
    W = wood('#9a7a52', '#5a4128', 'X', 1.3, moss=.35)
    for i in range(3): k.box((1.7 - .1 * (i % 2), .50, .13), (.03 * (i - 1), -.54 + .54 * i, -.07), (0, 0, .02 * (i - 1)), W, .02, seed=i + 4)
    for x in (-.5, .5): k.box((.14, 1.6, .11), (x, 0, -.18), mat=wood('#7c5c3a', '#40291a', 'Y', 1.2))
    k.tube([(-.55, -.86, -.12), (-.5, -.88, .05), (-.44, -.86, -.12)], .035, fabric('#b79b6a', '#8a6f45'), 6, 2); k.tube([(.45, -.86, -.12), (.5, -.88, .05), (.56, -.86, -.12)], .035, fabric('#b79b6a', '#8a6f45'), 6, 2)
def kirpi(k):   # dikenli: üstüne basılmaz. baş +Y
    F = plain('#b98d63', .85, nb=.6); K = plain('#4a3322', .6); U = plain('#d9c6a4', .5); k.ball(.40, (0, -.05, .36), K, (1.02, 1.22, .88), 3); k.ball(.25, (0, .40, .27), F, (.95, 1.15, .88), 3); k.lathe([(.14, 0), (.09, .12), (.045, .2)], 10, (0, .60, .24), (-math.pi / 2, 0, 0), F); k.ball(.055, (0, .82, .25), plain('#1a1210', .2), sub=2)
    for s in (-1, 1):
        k.ball(.045, (s * .12, .60, .36), plain('#0b0908', .12), sub=2); k.ball(.075, (s * .19, .38, .47), F, (1, .5, 1.1), 2)
        for y in (.24, -.32): k.ball(.085, (s * .22, y, .06), F, (.9, 1.3, .75), 2)
    n = 96
    for i in range(n):
        t = (i + .5) / n; e = math.asin(1 - t * 1.12); a = i * 2.39996; d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
        if d.y > .72 and d.z < .55: continue
        p = Vector((0, -.05, .36)) + Vector((d.x * .38, d.y * .46, d.z * .33)); d = (d + Vector((0, -.35, .12))).normalized(); q = d.to_track_quat('Z', 'Y').to_euler(); k.lathe([(.040, -.05), (.026, .12), (0, .27)], 5, p, tuple(q), U if i % 3 else K)
def ari(k):   # yaban arısı, baş +Y, orta z=0
    S = plain('#f0b21e', .45); D = plain('#20180f', .4); k.lathe([(0, -.46), (.09, -.36), (.20, -.20), (.245, -.02), (.19, .14), (0, .20)], 18, (0, -.10, 0), (-math.pi / 2, 0, 0), S)
    for z, r in ((-.27, .172), (-.10, .243), (.05, .238)): k.lathe([(r - .02, z - .035), (r + .012, z - .03), (r + .014, z + .03), (r - .02, z + .035)], 18, (0, -.10, 0), (-math.pi / 2, 0, 0), D)
    k.ball(.17, (0, .22, .03), D, sub=3); k.ball(.15, (0, .42, .03), S, sub=3); k.lathe([(.035, 0), (0, .16)], 6, (0, -.54, 0), (math.pi / 2, 0, 0), D)
    for s in (-1, 1): k.ball(.07, (s * .09, .51, .06), plain('#120c08', .1), sub=2); k.tube([(s * .05, .50, .15), (s * .11, .62, .27), (s * .13, .72, .25)], .014, D, 5, 2); k.tube([(s * .08, .2, -.12), (s * .13, .16, -.26), (s * .10, .06, -.33)], .016, D, 5, 1)
def kanat(k):   # tek kanat: kökten +X
    k.add([(0, -.05, 0), (.20, -.15, .01), (.46, -.13, .02), (.56, .0, .02), (.44, .11, .02), (.18, .08, .01), (0, .05, 0)] + [(0, -.05, .014), (.20, -.15, .024), (.46, -.13, .034), (.56, .0, .034), (.44, .11, .034), (.18, .08, .024), (0, .05, .014)], [tuple(range(6, -1, -1)), tuple(range(7, 14))] + [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)], plain('#dfe9ec', .12))
def fener(k):   # kontrol noktası: dalda asılı fener
    B = bark(moss=.5); k.tube([(0, 0, -.4), (.05, 0, .8), (-.03, 0, 1.75), (.14, 0, 2.2), (.55, 0, 2.32), (.80, 0, 2.22)], [.15, .11, .09, .075, .06, .035], B, 9, 3); k.tube([(.72, 0, 2.24), (.72, 0, 2.08)], .012, metal('#6b5a44', .5), 5, 1); P = metal('#a8813c', .35)
    k.lathe([(.17, 0), (.17, .04), (.06, .13), (.02, .17), (0, .17)], 10, (.72, 0, 1.92), mat=P); k.lathe([(0, 0), (.16, 0), (.16, .05), (.10, .06)], 10, (.72, 0, 1.55), mat=P)
    for i in range(4): a = i * math.pi / 2 + .4; k.tube([(.72 + .135 * math.cos(a), .135 * math.sin(a), 1.58), (.72 + .135 * math.cos(a), .135 * math.sin(a), 1.94)], .012, P, 5, 1)
    for a in (.5, 2.6, 4.4): k.ball(.16, (.2 * math.cos(a), .2 * math.sin(a), .02), stone(0, .7), (1.2, 1, .7), 2)
def alev(k): k.lathe([(0, 0), (.075, .04), (.085, .12), (.045, .23), (0, .31)], 10, mat=glow('#ffc060', 4.))
def ulu(k):   # yolun sonundaki Ulu Meşe: kovuğu -Y yüzünde, kabuğunda ışık damarları
    w = lambda a, z: 1 + .07 * math.sin(3 * a + 1) + .055 * math.sin(7 * a + z * .3) + .025 * math.sin(13 * a - z * .8); B = bark('#7a6044', '#2f2317', .6)
    k.lathe([(4.1, -.8), (3.2, .1), (2.55, 1.2), (2.2, 3.), (2.05, 5.5), (2.15, 8.), (2.5, 9.6), (2.3, 11.)], 30, mat=B, wob=w)
    for i in range(9):
        a = .35 + i * 2 * math.pi / 9; r = 1 + .18 * math.sin(i * 2.7)
        if math.sin(a) < -.8: continue
        k.tube([(2.2 * math.cos(a), 2.2 * math.sin(a), 1.7), (3.2 * r * math.cos(a), 3.2 * r * math.sin(a), .55), (4.6 * r * math.cos(a + .12), 4.6 * r * math.sin(a + .12), .12), (6. * r * math.cos(a + .2), 6. * r * math.sin(a + .2), -.45)], [.75, .55, .32, .08], B, 9, 3)
    for a, z, l in ULU_DAL: k.tube([(1.2 * math.cos(a), 1.2 * math.sin(a), z), (l * .5 * math.cos(a), l * .5 * math.sin(a), z + 1.3), (l * .8 * math.cos(a + .2), l * .8 * math.sin(a + .2), z + 1.7), (l * math.cos(a + .1), l * math.sin(a + .1), z + 2.8)], [.8, .5, .34, .12], B, 9, 3)
    R_ = lambda z: 1.09 * float(np.interp(z, [-.8, .1, 1.2, 3., 5.5], [4.1, 3.2, 2.55, 2.2, 2.05])); on = lambda x, z, c=0.: (x, -math.sqrt(R_(z) ** 2 - x * x) - c, z)   # gövdenin ön yüzü
    k.tube([(0, -(R_(z) - r + c), z) for z, r, c in ((-.1, .84, .75), (.5, .84, .55), (1.1, .84, .36), (1.7, .76, .24), (2.15, .5, .14))], [.84, .84, .84, .76, .5], glow('#ffdf8a', 1.6), 20, 3)
    k.tube([on(x, z, c) for x, z, c in ((-1.02, -.2, .45), (-1.02, .7, .28), (-.86, 1.6, .14), (-.36, 2.25, .1), (.36, 2.28, .1), (.88, 1.6, .14), (1.04, .7, .28), (1.02, -.2, .45))], [.34, .30, .27, .24, .24, .27, .30, .34], bark(moss=.7), 9, 3)
    for a, z in ((-2.05, 3.4), (-1.05, 3.9), (-1.6, 5.1)): k.ball(.16, (2.3 * math.cos(a), 2.3 * math.sin(a), z), glow('#c8ff7a', 2.6), (1, .6, 1.5), 2)
    return dict(cyl=[(0, 0, 2.3)])
def dev(sec):   # ormanın dev gövdeleri: tepesi kadrajın dışında
    def f(k):
        r = random.Random(sec); w = lambda a, z: 1 + .10 * math.sin(3 * a + sec) + .06 * math.sin(8 * a + sec * 2); B = bark('#76604a', '#2b2118', .55 + .1 * sec); D, e = dev_dallar(sec)
        k.tube([(0, 0, -1), (e * .2, 0, 2.5), (e, .2, 7), (e * .7, 0, 12), (e * 1.4, 0, 17)], [1.25, .86, .70, .55, .22], B, 14, 4)
        for i in range(6): a = i * math.pi / 3 + sec; q = r.uniform(.85, 1.25); k.tube([(.7 * math.cos(a), .7 * math.sin(a), 1.25), (1.35 * q * math.cos(a), 1.35 * q * math.sin(a), .38), (2.3 * q * math.cos(a + .15), 2.3 * q * math.sin(a + .15), -.35)], [.42, .30, .08], B, 8, 2)
        for a, z, l in D: k.tube([(e * .8, 0, z), (l * .5 * math.cos(a) + e * .8, l * .5 * math.sin(a), z + .6), (l * math.cos(a) + e * .8, l * math.sin(a), z + 1.5)], [.24, .15, .05], B, 7, 2)
        return dict(cyl=[(0, 0, 1.)])
    return f
def egik(k):   # yatık yosunlu gövde: önü ve arkası dolduran süs
    k.tube([(-3.4, 0, .1), (-1.2, .1, .55), (1.2, 0, .95), (3.3, -.1, 1.6)], [.52, .46, .38, .2], bark(moss=.8, axis='X'), 11, 3); k.tube([(.6, .1, .9), (.9, .3, 1.7), (1.4, .4, 2.1)], [.16, .10, .04], bark(moss=.6), 7, 2)
    for x, z in ((-1.6, .92), (-1.1, .98), (.2, 1.18)): k.lathe([(0, 0), (.20, .02), (.18, .07), (0, .11)], 10, (x, -.36, z - .35), (.4, 0, 0), plain('#d29a58', .7, 0, .7))
    return dict(boxes=[(0, 0, 3.2, .5)])
def tabla(k):   # sabit iskele: basılan üst yüz z=0
    W = wood('#c99a5e', '#7d5128', 'X', 1.1, moss=.15)
    for i in range(5): k.box((2.5, .47, .16), (0, -1.0 + .5 * i, -.08), mat=W, bevel=.03, seed=i)
    for x in (-.85, .85): k.box((.18, 2.4, .16), (x, 0, -.24), mat=wood('#8a5f38', '#4c3018', 'Y'))
    k.tube([(0, 0, -.2), (.05, .03, -4), (0, 0, -9)], [.2, .23, .3], bark(moss=.6), 9, 2); return dict(boxes=[(0, 0, 1.25, 1.25)], kalin=.34)
def kutuk(k):   # yolun üstünde atlanan kütük: üst z=1
    w = lambda a, z: 1 + .07 * math.sin(3 * a + 1) + .04 * math.sin(7 * a); k.lathe([(1.02, -.4), (.86, 0), (.74, .4), (.70, .92), (.66, .97)], 20, mat=bark(moss=.7), wob=w); k.lathe([(.665, .96), (.35, 1.), (0, 1.)], 20, mat=endgrain(), wob=w)
    for a in (.4, 2.1, 3.7, 5.2): k.tube([(.7 * math.cos(a), .7 * math.sin(a), .3), (1.1 * math.cos(a), 1.1 * math.sin(a), .06), (1.5 * math.cos(a + .2), 1.5 * math.sin(a + .2), -.15)], [.24, .16, .05], bark(moss=.7), 7, 2)
    return dict(boxes=[(0, 0, .72, .72)])

MACERA = {'surpriz': (512, surpriz, 1100, .02), 'bos': (256, bos, 500, .02), 'kasa': (512, sandik, 420, .02), 'tas': (256, tas, 160, .03), 'palamut': (256, palamut, 420, .02), 'tohum': (256, tohum, 700, .02), 'mantar': (256, mantar, 460, .02), 'zipzip': (512, zipzip, 700, .03), 'disk': (512, disk, 620, .03), 'curuk': (256, curuk, 260, .02),
    **DUSMANLAR, 'kirpi': (512, kirpi, 2000, .03), 'ari': (256, ari, 900, .02), 'kanat': (128, kanat, 40, .02), 'fener': (512, fener, 900, .02), 'alev': (128, alev, 120, .02), 'ulu': (1024, ulu, 5200, .08), 'dev0': (1024, dev(0), 1500, .08), 'dev1': (1024, dev(1), 1500, .08), 'egik': (512, egik, 520, .05), 'tabla': (512, tabla, 700), 'kutuk': (512, kutuk, 520, .05)}
