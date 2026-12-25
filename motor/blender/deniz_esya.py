"""Deniz oyunu hazır eşyaları (fotoğraf gerçekliği): resif (mercan, yosun, kaya, batık), sahil ve yüzenlerin eşyası. from deniz_esya import DENIZ_ESYA
Taban z=0, metre. Kameraya bakan yüz -Y (oyunda +Z). Yüzenlerde (kayık, yelkenli, şamandıra) su hattı z=0. Tekneler x boyunca, burun +X.
Taranmış kaynaklar (Poly Haven, CC0), projede blender/modeller ve blender/dokular içinde bulunmalı (gametor kaynak al <ad> --coz 2k):
 model: boulder_01 namaqualand_boulder_02..06 ship_pinnace treasure_chest wooden_barrels_01 lambis_shell
 doku: rough_wood weathered_planks rust_coarse_01 palm_tree_bark painted_plaster_wall rough_linen"""
from lib import *
from malzeme import *
import yol as _yol
from mathutils.bvhtree import BVHTree
V_ = Vector; pi = math.pi; sin, cos = math.sin, math.cos

# ---------------------------------------------------------------- düğüm yardımcıları
def _xyz(m, v=None): x = m.n('ShaderNodeSeparateXYZ'); m.put(x.inputs[0], v or m.co()); return x.outputs
def _r(m, x, a, b):   # a..b arasını 0..1'e çeker (a > b olabilir)
    r = m.n('ShaderNodeMapRange'); m.put(r.inputs[0], x); r.inputs[1].default_value = a; r.inputs[2].default_value = b; return r.outputs[0]
def _kanal(m): x = m.n('ShaderNodeSeparateColor'); m.put(x.inputs[0], m.vcol()); return x.outputs
def _golge(m, c, d=.3, renk=(.42, .36, .40)): return m.mix(m.mix(c, renk, 1., 'MULTIPLY'), c, _r(m, m.ao(d, 8), .25, .9))   # oyuk kiri
def _aci(m, a, b): return m.math('ADD', m.math('DIVIDE', m.math('ARCTAN2', a, b), 2 * pi), .5)   # 0..1
def _T(m, a, b): return m.math('MULTIPLY', a, b)
def _A(m, a, b): return m.math('ADD', a, b)
def _leke(m, s, lo, hi, det=4, vec=None): return _r(m, m.noise(s, det, .62, vec), lo, hi)
def _foto(m, ad, boy=1., uv='Doku', oran=1., guc=1.):
    """taranmış yüzey: (renk, pürüz, parlaklık, normal). uv: _uv'nin yazdığı metre açılımı; None: üç yönden giydirme"""
    if uv: q = m.n('ShaderNodeUVMap'); q.uv_map = uv; mp = m.n('ShaderNodeMapping'); m.put(mp.inputs[0], q.outputs[0]); mp.inputs['Scale'].default_value = (1 / boy, 1 / (boy * oran), 1); v = mp.outputs[0]
    else: v = m.co((1 / boy,) * 3)
    def d(k, renkli):
        f = os.path.join(_yol.PROJE, 'blender', 'dokular', f'{ad}_{k}.jpg')
        if not os.path.exists(f): raise SystemExit(f'{f} yok: gametor kaynak al {ad} --coz 2k')
        t = m.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'sRGB' if renkli else 'Non-Color'
        if not uv: t.projection = 'BOX'; t.projection_blend = .25
        m.put(t.inputs[0], v); return t.outputs[0]
    c = d('renk', True); a = m.n('ShaderNodeSeparateColor'); m.put(a.inputs[0], d('arm', False))
    if uv: n = m.n('ShaderNodeNormalMap'); n.uv_map = uv; n.inputs[0].default_value = guc; m.put(n.inputs[1], d('normal', False)); n = n.outputs[0]
    else: n = m.bump(_gri(m, c), .5 * guc, .02 * boy)
    return c, a.outputs[1], a.outputs[2], n
def _gri(m, c): g = m.n('ShaderNodeRGBToBW'); m.put(g.inputs[0], c); return g.outputs[0]
def _kabuklu(m, c, r, n, yos=.5, pem=.5, kum=.5, s=1., sol=.6, val=1., pay=None):
    """denizde kalmış yüzey: kısa alg halısı, pembe kireçli alg, sünger kabuğu, kurt borusu ve midyecik, çökmüş kum. pay: 0..1 maske"""
    c = m.hsv(c, .5, sol, val); a = m.noise(1.3 * s, 9, .66, dist=.5); f = m.noise(8 * s, 7, .72); i = m.noise(75, 3, .7); z = m.normal('Z'); P = (lambda k: _T(m, k, pay)) if pay is not None else (lambda k: k); fk = _T(m, m.math('SUBTRACT', f, .5), .7)
    k = P(_r(m, _A(m, _A(m, a, _T(m, z, .12)), fk), .66 - .22 * yos, .80 - .22 * yos)); tuf = m.ramp(_A(m, i, fk), [(.25, hx('#26260f')), (.5, hx('#4f4c26')), (.75, hx('#8d8450'))]); c = m.mix(c, tuf, _T(m, k, .82))
    a2 = m.noise(1.9 * s, 8, .68, m.co((1, 1.02, .98), (1, 2, 3)), dist=.9); k2 = P(_r(m, _A(m, a2, fk), .64 - .14 * pem, .69 - .14 * pem)); c = m.mix(c, m.mix(hx('#6b3b48'), hx('#b9868f'), _r(m, _A(m, f, _T(m, i, .4)), .45, .95)), _T(m, k2, .8))
    a3 = m.noise(2.6 * s, 6, .6, m.co((1, 1, 1.1), (2, .5, 1)), dist=.6); k3 = P(_r(m, _A(m, a3, _T(m, fk, .5)), .69, .72)); c = m.mix(c, m.mix(hx('#7a2f10'), hx('#c4702a'), f), _T(m, k3, .85))
    v = m.voro(24); w = P(_T(m, _r(m, v, .22, .14), _leke(m, 2.2 * s, .56, .64, 5))); c = m.mix(c, m.mix(hx('#a89a84'), hx('#e6dccb'), i), _T(m, w, .85))
    tz = P(_T(m, _r(m, z, .55, .95), _leke(m, 2.1 * s, .62 - .25 * kum, .80 - .25 * kum, 6))); c = m.mix(c, m.mix(hx('#9c8b6a'), hx('#c9b994'), i), _T(m, tz, .75))
    c = _golge(m, c, .35 / s ** .5); h = _A(m, _T(m, k2, .5), _A(m, _T(m, k3, .8), _T(m, w, .9))); b = m.bump(h, .6, .025, m.bump(_T(m, i, _A(m, k, .25)), .7, .018, n)); return c, m.mix(r, .88, .7), b

# ---------------------------------------------------------------- malzemeler
@mat
def mercan(dip, orta, uc, sik=42., agiz='#3a2c1c', nk=.5, kab=.8, golge=.18, kir=.35):   # taş mercan: çanak çanak polip. Col.R dal boyunca 0..1, G rastgele
    m = M('mercan'); R, G, _ = _kanal(m); t = _A(m, R, _T(m, m.math('SUBTRACT', m.noise(4, 6, .65), .5), .55)); i = m.noise(60, 3, .7)
    c = m.ramp(t, [(.08, hx(dip)), (.5, hx(orta)), (.84, hx(orta)), (1., hx(uc))]); c = m.hsv(c, _A(m, .485, _T(m, G, .03)), _A(m, .8, _T(m, m.noise(3, 3), .4)), _A(m, .68, _A(m, _T(m, G, .3), _T(m, i, .35))))
    v = m.voro(sik); halka = m.ramp(v, [(.0, 0.), (.12, .05), (.24, 1.), (.5, .25), (.8, 0.)]); goz = _r(m, v, .17, .06); c = m.mix(c, m.hsv(c, .5, .75, 1.45), _T(m, halka, .4)); c = m.mix(c, hx(agiz), _T(m, goz, nk))
    y = _T(m, _r(m, _A(m, _T(m, R, -.9), m.noise(3.2, 7, .7)), .1, .4), kir); c = m.mix(c, m.mix(hx('#4a4426'), hx('#8f7a62'), i), y)
    return m.done(_golge(m, c, golge), .72, 0, m.bump(halka, kab, .012, m.bump(m.noise(11, 6, .7), .45, .03)), sss=.04)
@mat
def beyin(vadi='#3d4a1e', sirt='#a8894e', s=4.2):   # kıvrım: bükülmüş jiroid kesiti (eş genişlikte dolambaç); s: metredeki dalga
    m = M('beyin'); q = m.n('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); m.put(q.inputs[0], m.noise(s * .45, 1, .4, color=True)); q.inputs[1].default_value = (1.5,) * 3; m.put(q.inputs[2], m.co((s,) * 3)); v = q.outputs[0]; x, y, z = _xyz(m, v)[:3]; S = lambda a: m.math('SINE', _T(m, a, 2 * pi)); K = lambda a: m.math('COSINE', _T(m, a, 2 * pi)); w = _A(m, _A(m, _T(m, S(x), K(y)), _T(m, S(y), K(z))), _T(m, S(z), K(x))); k = _r(m, m.math('PINGPONG', _A(m, _T(m, w, .75), 5.), .5), .08, .34); i = m.noise(70, 3, .7); b = m.noise(1.6, 7, .7)
    septa = m.math('PINGPONG', _T(m, m.noise(26, 2, .5, dist=1.), 6.), .5); c = m.mix(hx(vadi), hx(sirt), k); c = m.mix(c, m.hsv(hx(sirt), .5, .8, 1.35), _T(m, _r(m, m.math('PINGPONG', _A(m, _T(m, w, .75), 5.), .5), .40, .5), .6)); c = m.hsv(c, .5, _A(m, .7, _T(m, b, .5)), _A(m, .55, _A(m, _T(m, b, .5), _T(m, i, .35)))); c = m.mix(c, hx('#8a5c66'), _T(m, _leke(m, 1.4, .64, .67, 7), .6)); c = m.mix(c, hx('#4c4828'), _T(m, _r(m, _A(m, _T(m, _xyz(m)[2], -1.2), m.noise(3, 7, .7)), .42, .62), .8))
    return m.done(_golge(m, c, .2), .7, 0, m.bump(septa, .3, .008, m.bump(k, .95, .28 / s)), sss=.04)
@mat
def sunger(dip, uc, ic):
    m = M('sunger'); R, G, B = _kanal(m); i = m.noise(50, 4, .7); c = m.mix(hx(dip), hx(uc), _r(m, _A(m, R, _T(m, m.noise(5, 6, .7), .5)), .1, 1.3)); c = m.hsv(c, _A(m, .485, _T(m, G, .03)), .95, _A(m, .6, _A(m, _T(m, G, .25), _T(m, i, .4)))); v = _r(m, m.voro(34), .06, .22); c = m.mix(m.mix(c, hx(ic), .7), c, v)
    c = m.mix(c, hx(ic), _r(m, B, .15, .9)); c = m.mix(c, hx('#5d5434'), _T(m, _r(m, _A(m, _T(m, R, -.8), m.noise(4, 6, .7)), .2, .5), .7)); return m.done(_golge(m, c, .2), .9, 0, m.bump(v, .8, .015, m.bump(m.noise(9, 6, .7), .6, .03)), sss=.05)
@mat
def yapragi(dip, uc, damar, n=26., rough=.5, kuru='#6a4a22', kp=.35):   # Col: R boyuna, G yaprak rastgelesi, B kenara uzaklık
    m = M('yaprak'); R, G, B = _kanal(m); f = m.noise(9, 6, .7); c = m.mix(hx(dip), hx(uc), _r(m, _A(m, R, _T(m, f, .45)), .1, 1.3)); c = m.hsv(c, _A(m, .48, _T(m, G, .04)), 1, _A(m, .6, _A(m, _T(m, G, .4), _T(m, f, .3))))
    w = _r(m, m.math('PINGPONG', _T(m, _A(m, R, _T(m, B, -.12)), n), .5), .3, .5); c = m.mix(c, hx(damar), _T(m, w, .22)); o = _r(m, B, .14, .04); c = m.mix(c, hx(damar), _T(m, o, .6))
    c = m.mix(c, hx(kuru), _T(m, _r(m, _A(m, _A(m, _T(m, B, .35), _T(m, R, .35)), m.noise(5, 7, .75)), .98, 1.12), kp)); c = m.mix(c, hx('#d8cdb0'), _T(m, _T(m, _r(m, m.voro(38), .16, .1), _leke(m, 2.5, .58, .64)), kp)); return m.done(c, rough, 0, m.bump(_A(m, o, _T(m, w, .5)), .5, .012, m.bump(f, .3, .02)), sss=.08)
@mat
def sedef(z=0., kir=0.):   # inci ve sedef
    m = M('sedef'); n = m.noise(2.2, 3, .5, dist=1.); w = m.noise(5, 3, dist=1.6); c = m.ramp(n, [(.3, hx('#dcc3c0')), (.46, hx('#eee6da')), (.6, hx('#f3efe6')), (.78, hx('#c3cfd2'))]); c = m.mix(c, hx('#c9bcd0'), _T(m, _r(m, w, .55, .75), .6)); c = m.mix(c, hx('#8f7d5e'), _T(m, _leke(m, 3, .5, .75, 7), kir))
    return m.done(_golge(m, c, .3) if kir else c, .45 if kir else .18, 0, m.bump(m.noise(4, 3), .12, .02), coat=.1 if kir else .5, emit=z)
@mat
def altin(e=.12):
    m = M('altin'); n = m.noise(9, 6, .7); c = m.mix(hx('#f0b83c'), hx('#a8691c'), _r(m, n, .48, .8)); c = m.hsv(c, .5, 1, _A(m, .75, _T(m, m.island(), .4))); c = m.mix(c, hx('#ffe39a'), _T(m, m.edge(.012, .02, .2), .7)); c = m.mix(c, hx('#4a3416'), _T(m, _leke(m, 21, .58, .7, 5), .6))
    return m.done(_golge(m, c, .05, (.35, .22, .12)), _A(m, .24, _T(m, n, .2)), .75, m.bump(n, .3, .01, m.bump(m.noise(60, 3), .2, .004)), emit=e)
@mat
def ahsap(doku='rough_wood', boy=1.2, renk='', sat=1., val=1., boya='', asin=.5, su=None, deniz=0., guc=1.):
    """taranmış tahta (_uv ile lif yönü verilir). boya: aşınmış boya; su: bu kotun altı yosun ve midye; deniz: batık örtüsü 0..1"""
    m = M('ahsap'); c, r, _, n = _foto(m, doku, boy, guc=guc); g = _gri(m, c); isl = m.island(); c = m.hsv(c, _A(m, .49, _T(m, isl, .02)), sat, _T(m, _A(m, .75, _T(m, isl, .5)), val))
    if renk: c = m.mix(c, hx(renk), 1., 'MULTIPLY'); c = m.hsv(c, .5, 1, 1.7)
    if boya:
        i = m.noise(5, 8, .72); k = _r(m, _A(m, _A(m, i, _T(m, g, -1.1 * asin)), _T(m, m.edge(.02), -.35 * asin)), .30, .36); p = m.hsv(hx(boya), .5, _A(m, .8, _T(m, m.noise(1.7, 5), .3)), _A(m, .68, _A(m, _T(m, i, .35), _T(m, isl, .18)))); p = m.mix(p, hx('#4e4434'), _T(m, _leke(m, 2.3, .52, .82, 8), .45)); c = m.mix(c, p, k); r = m.mix(r, .55, k); n = m.bump(k, .4, .006, n)
    if su is not None:
        z = _A(m, _xyz(m)[2], _T(m, m.math('SUBTRACT', m.noise(2.2, 7, .7), .5), 1.1)); k = _r(m, z, su + .55, su + .25); c = m.mix(c, hx('#1f1e12'), _T(m, _r(m, z, su + .95, su + .45), .6)); c2, r, n = _kabuklu(m, c, r, n, .8, .3, 0., 1., .7, .8, k); c = c2
    if deniz: c, r, n = _kabuklu(m, c, r, n, .35 + .5 * deniz, .45, .5, .8, .75, 1.)
    else: c = _golge(m, c, .12, (.45, .40, .36))
    return m.done(c, r, 0, n)
@mat
def boyali(col, rough=.4, kir=.4, pas=0., coat=.1, su=None):   # boyalı sac, plastik, polyester: solma, çizik, akıntı kiri
    m = M('boyali'); n = m.noise(2.6, 8, .68); f = m.noise(26, 5, .7); ak = m.noise(3, 6, .7, m.co((3, 3, .25))); c = m.hsv(hx(col), .5, _A(m, .82, _T(m, n, .25)), _A(m, .72, _A(m, _T(m, n, .3), _T(m, f, .12)))); c = m.mix(c, hx('#5a4a34'), _T(m, _r(m, _A(m, ak, _T(m, f, .2)), .62, .9), kir)); r = _A(m, rough - .05, _T(m, f, .2)); b = m.bump(f, .12, .006)
    if pas:
        k = _r(m, _A(m, _A(m, n, _T(m, f, .4)), _T(m, m.edge(.02), .4)), 1.02 - .3 * pas, 1.06 - .3 * pas); c = m.mix(c, m.ramp(f, [(.3, hx('#3c1a0c')), (.55, hx('#84401a')), (.75, hx('#b5672e'))]), k); c = m.mix(c, hx('#7a4320'), _T(m, _r(m, ak, .55, .8), .5 * pas)); r = m.mix(r, .9, k); b = m.bump(_A(m, k, _T(m, f, k)), .5, .01, b)
    if su is not None: k = _r(m, _A(m, _xyz(m)[2], _T(m, m.math('SUBTRACT', m.noise(4, 7, .7), .5), .35)), su + .07, su - .05); c, r, b = _kabuklu(m, c, r, b, .9, .2, 0., 1.6, 1., 1., k)
    return m.done(_golge(m, c, .1, (.45, .40, .36)), r, 0, b, coat=coat)
@mat
def pasli(renk='', deniz=0.):
    m = M('pasli'); c, r, _, n = _foto(m, 'rust_coarse_01', 1.1, None); f = m.noise(12, 7, .7); c = m.mix(m.hsv(c, .5, .75, .8), hx('#3a2a20'), _r(m, f, .5, .75)); n = m.bump(f, .6, .02, n)
    if deniz: c, r, n = _kabuklu(m, c, r, n, .4, .5, .5, 1.6, .9)
    return m.done(_golge(m, c, .12), .88, .15, n)
@mat
def kumas(cols, eks='X', n=6., bas=0., boy=.5, kir=.4):   # taranmış keten dokusu üstünde solmuş şeritler; cols '#a,#b'; eks X Y Z ya da A (açı)
    m = M('kumas'); q, r, _, _n = _foto(m, 'rough_linen', boy, None); L = [hx(c) for c in cols.split(',')]; x = _xyz(m); x = x['XYZ'.index(eks)] if eks in 'XYZ' else _aci(m, x[1], x[0]); f = m.math('FRACT', _A(m, _T(m, x, n / len(L)), 50. + bas)); c = m.ramp(f, [(i / len(L), v) for i, v in enumerate(L)], 'CONSTANT') if len(L) > 1 else L[0]
    g = _r(m, _gri(m, q), .25, .55); b = m.noise(2.4, 8, .68); c = m.hsv(c, .5, _A(m, .72, _T(m, b, .3)), _T(m, _A(m, .72, _T(m, b, .35)), _A(m, .75, _T(m, g, .3)))); c = m.mix(c, hx('#7c6a4c'), _T(m, _leke(m, 1.6, .5, .85, 8), kir)); return m.done(_golge(m, c, .1, (.55, .5, .5)), .92, 0, m.bump(g, .35, .003, m.bump(m.noise(6, 4), .25, .02)), sheen=.2)
@mat
def siva(cols='#c9c3b6,#a8332a', bant=2.4, bas=0.):   # deniz feneri gövdesi: kabaran boya, yağmur akıntısı
    m = M('siva'); q, r, _, _n = _foto(m, 'painted_plaster_wall', 2.2, None); L = [hx(c) for c in cols.split(',')]; z = _xyz(m)[2]; f = m.math('FRACT', _A(m, m.math('DIVIDE', z, bant * len(L)), 20. + bas)); c = m.ramp(f, [(i / len(L), v) for i, v in enumerate(L)], 'CONSTANT'); g = _r(m, _gri(m, q), .2, .6); n = m.noise(1.1, 9, .7); d = m.noise(5, 8, .72); ak = m.noise(2.2, 7, .7, m.co((3, 3, .16)))
    c = m.hsv(c, .5, _A(m, .72, _T(m, n, .4)), _T(m, _A(m, .72, _T(m, n, .4)), _A(m, .7, _T(m, g, .5)))); k = _r(m, _A(m, d, _T(m, n, .5)), .90, .92); c = m.mix(c, m.mix(hx('#8f8778'), hx('#b9ae9a'), d), k); c = m.mix(c, hx('#4a4336'), _T(m, _r(m, ak, .54, .8), .5)); c = m.mix(c, hx('#7a4a28'), _T(m, _r(m, m.noise(3, 7, .7, m.co((4, 4, .1), (0, 0, 1))), .66, .8), .5)); return m.done(_golge(m, c, .3), .82, 0, m.bump(m.math('SUBTRACT', 1., k), .5, .012, m.bump(d, .25, .02)))
@mat
def kum():
    m = M('kum'); n = m.noise(5, 7, .72); f = m.noise(210, 2, .8); c = m.mix(hx('#a98a5c'), hx('#d6bd8e'), n); c = m.mix(c, hx('#6f5636'), _T(m, _r(m, f, .56, .72), .55)); c = m.mix(c, hx('#efe2c4'), _T(m, _r(m, f, .42, .3), .4)); return m.done(_golge(m, c, .1, (.5, .42, .36)), .96, 0, m.bump(f, .6, .004, m.bump(n, .5, .02)))
@mat
def sisme(cols, n=8., bas=0., eks='A'):   # şişme PVC: dikiş, dikiş çevresi kırışık, solma
    m = M('sisme'); x, y, z = _xyz(m)[:3]; a = _A(m, _aci(m, y, x), bas) if eks == 'A' else _A(m, m.math('DIVIDE', {'X': x, 'Y': y}[eks], 2.), .5 + bas); L = [hx(c) for c in cols.split(',')]; f = m.math('FRACT', _T(m, a, n / len(L))); c = m.ramp(f, [(i / len(L), q) for i, q in enumerate(L)], 'CONSTANT') if len(L) > 1 else L[0]; w = m.math('PINGPONG', _T(m, a, n), .5); d = _r(m, w, .022, .008); b = m.noise(3, 7, .68); kr = _T(m, _r(m, w, .22, .0), m.noise(16, 4, .6, dist=1.2))
    c = m.mix(c, m.hsv(c, .5, .75, 1.25), d); c = m.hsv(c, .5, .92, _A(m, .72, _T(m, b, .38))); c = m.mix(c, hx('#8a7a5c'), _T(m, _leke(m, 2.6, .55, .85, 8), .25)); return m.done(_golge(m, c, .06, (.55, .45, .45)), _A(m, .24, _T(m, b, .18)), 0, m.bump(kr, .4, .012, m.bump(d, .4, .005)), coat=.35)
@mat
def kabukm():   # dev istiridyenin dışı
    m = M('kabuk'); R, G, B = _kanal(m); w = m.math('PINGPONG', _T(m, _A(m, R, _T(m, m.noise(5, 5), .08)), 11.), .5); c = m.mix(hx('#7d6f5c'), hx('#cfc2aa'), _r(m, w, .05, .42)); c, r, b = _kabuklu(m, c, .8, m.bump(w, .7, .025, m.bump(m.noise(16, 6, .7), .5, .02)), .55, .5, .3, 2., .9); return m.done(c, r, 0, b)
@mat
def midyecik(): m = M('midyecik'); n = m.noise(22, 5, .7); return m.done(_golge(m, m.mix(hx('#8d8170'), hx('#d5cbb8'), n), .05), .8, 0, m.bump(n, .6, .01))

# ---------------------------------------------------------------- biçim yardımcıları
def _P(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def _Pyaz(o, P): o.data.vertices.foreach_set('co', np.asarray(P, float).ravel()); o.data.update(); return o
def _boya(o, R, G=0., B=0.):
    n = len(o.data.vertices); a = np.ones((n, 4), np.float32); a[:, 0] = R; a[:, 1] = G; a[:, 2] = B; q = o.data.color_attributes.get('Col') or o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', a.ravel()); return o
def _uv(o, eks=0, tohum=0):   # lif yönü eks (0 x, 1 y, 2 z) olan kutu açılımı, metre; v lif boyunca
    me = o.data; L = len(me.loops); vi = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', vi); P = _P(o)[vi]; N = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', N); N = np.abs(N.reshape(-1, 3)); s = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', s); d = np.repeat(N.argmax(1), s); r = np.random.RandomState(tohum); diger = [i for i in range(3) if i != eks]
    u = np.where(d == eks, P[:, diger[0]], np.where(d == diger[0], P[:, diger[1]], P[:, diger[0]])); v = np.where(d == eks, P[:, diger[1]], P[:, eks]); q = me.uv_layers.get('Doku') or me.uv_layers.new(name='Doku'); q.data.foreach_set('uv', (np.stack([u, v], 1) + r.uniform(0, 9, 2)).astype(np.float32).ravel()); return o
def _uvk(o, U):   # köşe başına (u, v)
    me = o.data; vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); q = me.uv_layers.get('Doku') or me.uv_layers.new(name='Doku'); q.data.foreach_set('uv', np.asarray(U, np.float32)[vi].ravel()); return o
_sy = [0]
def _tah(k, olcu, yer, eks=0, mt=None, rot=(0, 0, 0), bevel=.012, warp=.004, tohum=None):   # tek tahta: lif yönü eks
    _sy[0] += 1; t = tohum if tohum is not None else int(abs(yer[0] * 131 + yer[1] * 717 + yer[2] * 1931)) % 9973
    o = k.box(olcu, (0, 0, 0), (0, 0, 0), mt, bevel, warp=warp, seed=t); _uv(o, eks, t); o.data.transform(Matrix.Translation(yer) @ Euler(rot).to_matrix().to_4x4()); return o
def _halka(k, C, R, seg, mt, T=None, G=.5, B=None, wob=None, ucu=.7, yass=1.):
    """C merkezleri boyunca halkalar (paralel taşınan çerçeve). ucu>0: ucu yuvarla. Col: R=T, G, B; Doku uv: çevre, boy (metre)"""
    C = [V_(c) for c in C]; R = list(R); T = list(T) if T is not None else [i / (len(C) - 1) for i in range(len(C))]; B = list(B) if B is not None else [0.] * len(C)
    if ucu: d = (C[-1] - C[-2]).normalized(); C += [C[-1] + d * R[-1] * ucu]; R += [R[-1] * .5]; T += [T[-1]]; B += [B[-1]]
    v = []; f = []; U = []; up = si = None; n = len(C); s = 0.; r0 = max(R)
    for i in range(n):
        t = C[min(n - 1, i + 1)] - C[max(0, i - 1)]; t = t.normalized() if t.length > 1e-6 else (up.cross(si) if up else (C[-1] - C[0]).normalized()); s += (C[i] - C[i - 1]).length if i else 0
        if up is None: up = t.cross(V_((0, 1, 0))); up = up.normalized() if up.length > .1 else V_((1, 0, 0))
        q = up - t * up.dot(t); up = q.normalized() if q.length > 1e-3 else t.orthogonal().normalized(); si = t.cross(up)
        for j in range(seg): a = 2 * pi * j / seg; w = wob(a, T[i]) if wob else 1.; v.append(C[i] + (up * cos(a) + si * sin(a) * yass) * R[i] * w); U.append((r0 * min(a, 2 * pi - a), s))
    for i in range(n - 1): f += [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for j in range(seg)]
    f += [tuple(range(seg))[::-1], tuple((n - 1) * seg + j for j in range(seg))]; o = k.add(v, f, mt)
    if len(o.data.vertices) == n * seg: _boya(o, np.repeat(T, seg), G, np.repeat(B, seg)); _uvk(o, U)
    return o
def _egri(P, sm, *ek):   # Catmull-Rom sıklaştırma; ek listeler doğrusal
    P = [V_(p) for p in P]; n = len(P); g = lambda j: P[max(0, min(n - 1, j))]; Q = []; E = [[] for _ in ek]
    for i in range(n - 1):
        for q in range(sm):
            t = q / sm; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
            for e, l in zip(E, ek): e.append(l[i] * (1 - t) + l[i + 1] * t)
    Q.append(P[-1]); [e.append(l[-1]) for e, l in zip(E, ek)]; return (Q, *E)
def _dal(k, P, R, mt, seg=5, sm=1, T=None, G=.5, **kw):
    R = R if hasattr(R, '__len__') else [R] * len(P); T = T or [i / (len(P) - 1) for i in range(len(P))]; C, R, T = _egri(P, sm * (4 if k.hi else 1), R, T); return _halka(k, C, R, seg * (3 if k.hi else 1), mt, T, G, **kw)
def _cali(r, kok, yon, L, R, kat, aci, yuk, duz=1., n=(2, 2), t=0., top=3, ince=.76):
    """çatallanan dallar: [(noktalar, yarıçaplar, t0, t1, uç mu)]"""
    d = yon.normalized(); q = (d + V_((r.uniform(-.2, .2), r.uniform(-.2, .2) * duz, yuk))).normalized(); a = kok + d * L * .5; b = a + q * L * .5; dt = 1 / top; out = [([kok, a, b], [R, R * .9, R * ince], t, t + dt, kat == 0)]
    if kat:
        m = r.randint(*n); az = r.uniform(0, 6.28); u = q.orthogonal().normalized(); w = q.cross(u)
        for i in range(m):
            s = az + 2 * pi * i / m; e = aci * r.uniform(.6, 1.3)
            if duz < .5: x = V_((q.z, 0, -q.x)) * (1 if i % 2 else -1) * (0 if m == 3 and i == 2 else 1); nd = q * cos(e) + x * sin(e) + V_((0, r.uniform(-duz, duz), 0))
            else: nd = q * cos(e) + (u * cos(s) + w * sin(s)) * sin(e)
            nd.z = max(nd.z, .05); out += _cali(r, b - q * R * .3, nd, L * r.uniform(.62, 1.), R * ince, kat - 1, aci, yuk, duz, n, t + dt, top, ince)
    return out
def _ek(k, D, mt, seg=5, sm=1, r=None):
    for P, R, a, b, uc in D: g = (r or random).random(); _dal(k, P, R, mt, seg, sm, [a, (a + b) / 2, b], g, ucu=.8 if uc else 0, wob=lambda q, t, g=g: 1 + .06 * sin(3 * q + g * 9 + t * 7))
def _kil(k, C, D, h, r0, r1, mt, R=.8):   # yalnız ince ağda: binlerce kısa polip tek ağ olarak
    n = len(C); D = D / np.linalg.norm(D, axis=1)[:, None]; r = np.random.RandomState(4); H = h * r.uniform(.7, 1.3, n)[:, None]; u = np.cross(D, (0, 1., 0)); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(D, u); L = []
    for t, q in ((-.3, r0), (.8, r1), (1., r1 * .6)): L += [C + D * H * t + (u * cos(a) + w * sin(a)) * q for a in [j * pi / 3 for j in range(6)]]
    V = np.stack(L, 1).reshape(-1, 3); f = [(b + i * 6 + j, b + i * 6 + (j + 1) % 6, b + i * 6 + 6 + (j + 1) % 6, b + i * 6 + 6 + j) for b in range(0, n * 18, 18) for i in (0, 1) for j in range(6)] + [tuple(b + 12 + j for j in range(6)) for b in range(0, n * 18, 18)]; return _boya(k.add(V.tolist(), f, mt), np.tile(np.repeat([R - .3, R, 1.], 6), n), np.repeat(r.uniform(0, 1, n), 18))
class _C:   # n bölümlü eğri
    def __init__(s, n, f): s.n = n; s.f = f
    def __call__(s, t): return s.f(t)
def _yap(k, C, yan, en, mt, kal=.012, G=.5, cukur=0., kesit=2):
    """ince yaprak: C(t) orta çizgi, yan(t) en yönü, en(t) yarı en; mercek kesitli, iki yüzlü"""
    n = C.n * (3 if k.hi else 1); m = kesit * (4 if k.hi else 1); v = []; T = []; B = []; e = 1e-3
    for i in range(n + 1):
        t = i / n; c = V_(C(t)); d = (V_(C(min(1, t + e))) - V_(C(max(0, t - e)))).normalized(); y = V_(yan(t)); y = (y - d * y.dot(d)).normalized(); N = d.cross(y); w = en(t)
        for s, q in [(-1 + 2 * j / m, 1) for j in range(m + 1)] + [(1 - 2 * j / m, -1) for j in range(1, m)]: v.append(c + y * w * s + N * (q * kal * (1 - s * s) + cukur * w * s * s)); T.append(t); B.append(abs(s))
    p = 2 * m; f = [(i * p + j, i * p + (j + 1) % p, (i + 1) * p + (j + 1) % p, (i + 1) * p + j) for i in range(n) for j in range(p)] + [tuple(range(p))[::-1], tuple(n * p + j for j in range(p))]
    o = k.add(v, f, mt); o.data.set_sharp_from_angle(angle=3.2); return _boya(o, T, G, B)
def _h3(i, j, k, s): n = (i * 374761393 + j * 668265263 + k * 1274126177 + s * 144269504) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
def _g3(P, s=1., tohum=0):
    Q = P * s; I = np.floor(Q).astype(np.int64); f = Q - I; u = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + _h3(I[:, 0] + a, I[:, 1] + b, I[:, 2] + c, tohum) * (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
    return o
def _f3(P, s=1., okt=4, tohum=0): return sum(_g3(P + 7.7 * i, s * 2 ** i, tohum + i) * .5 ** i for i in range(okt)) / sum(.5 ** i for i in range(okt))
def _yumru(k, r, f, yer, mt, det=2, ez=(1, 1, 1), gur=.0, R=.5):   # yontulmuş, gürültülü yumru
    o = k.yonta(r, f, (0, 0, 0), mt, det + (2 if k.hi else 0)); P = _P(o); N = P / (np.linalg.norm(P, axis=1)[:, None] + 1e-9); P = (P + N * ((_f3(P, 2.2 / r, 4, 3) - .5) * gur * r)[:, None]) * ez + yer if gur else P * ez + yer; _Pyaz(o, P); o.data.set_sharp_from_angle(angle=3.2); return _boya(o, R)
def _duzle(o): o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=3.2); return o
def _degis(o, tur, **kw):
    m = o.modifiers.new('d', tur)
    for a, b in kw.items(): setattr(m, a, b)
    dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = nm; return o
def _indir(o, n):   # oyun ağı: üçgen sayısını n'e indir
    o.data.calc_loop_triangles(); q = len(o.data.loop_triangles)
    if q > n: _degis(o, 'DECIMATE', ratio=n / q)
    return _duzle(o)
def _kaynat(k, parca, vox, mt, kabar=None, yum=3, taban=None):
    """parçaları (biçim 'b' küre 'k' küp 's' silindir, merkez, yarı ölçüler, dönüş) tek yüzeyde kaynat, kabar(P, N) kadar it. İki çözünürlükte aynı ağ: çağıran _indir eder"""
    bm = bmesh.new()
    for b, c, s, *d in parca:
        X = Matrix.Translation(c) @ Euler(d[0] if d else (0, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((*s, 1))
        if b == 'b': bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1., matrix=X)
        elif b == 's': bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=1., radius2=.78, depth=2., matrix=X)
        else: bmesh.ops.create_cube(bm, size=2., matrix=X)
    me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('k', me); link(o); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; q = o.modifiers.new('s', 'SMOOTH'); q.iterations = yum; q.factor = .5
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); n = len(me.vertices); P = np.empty(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N = np.empty(n * 3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    if kabar: P = P + N * np.asarray(kabar(P, N))[:, None]
    if taban is not None: P[:, 2] = np.maximum(P[:, 2], taban)
    me.vertices.foreach_set('co', P.ravel()); me.update(); return _duzle(k.add(me, None, mt))
def _yon(n): return tuple(V_(n).to_track_quat('Z', 'Y').to_euler())
def _cevir(k, i0, X):
    for o in k.obs[i0:]: o.data.transform(X)
def _X(yer=(0, 0, 0), rot=(0, 0, 0), s=1.): return Matrix.Translation(yer) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*(s if hasattr(s, '__len__') else (s, s, s)), 1))
# taranmış model
def _tara(k, dosya, at=()):   # kalıp: bir kez yüklenir, sahneye konmaz
    D = k.__dict__.setdefault('_kalip', {}); key = (dosya, at)
    if key not in D:
        o = k.tarama(dosya + '.glb', at); k.obs.pop(); D[key] = o.data; bpy.data.objects.remove(o)
        for mt in D[key].materials:   # doku açık adla UV katmanına bağlansın: birleşince katman karışmaz
            s = M.all[mt.name]
            for n in list(s.nt.nodes):
                if n.type == 'TEX_IMAGE' and not n.inputs[0].links: q = s.n('ShaderNodeUVMap'); q.uv_map = 'UV'; s.nt.links.new(q.outputs[0], n.inputs[0])
                if n.type == 'NORMAL_MAP': n.uv_map = 'UV'
    return D[key]
def _giydir(me, fn):   # taranmış malzemenin üstüne katman: fn(m, c, r, n) -> (c, r, n)
    for mt in me.materials:
        s = M.all[mt.name]
        if getattr(s, 'giyik', 0): continue
        s.giyik = 1; b = s.bsdf.inputs['Normal']; n = b.links[0].from_socket if b.links else None; c, r, n = fn(s, s.ch['color'], s.ch['rough'], n); s.ch.update(color=c, rough=r); s.put(s.bsdf.inputs['Base Color'], c); s.put(s.bsdf.inputs['Roughness'], r); s.put(b, n)
def _koy(k, dosya, X, fn=None, at=(), kes=None):
    me = _tara(k, dosya, at)
    if fn: _giydir(me, fn)
    me = me.copy(); me.transform(X); o = bpy.data.objects.new('t', me); link(o); k.obs.append(o)
    if X.determinant() < 0: me.flip_normals()
    if kes: _kes(o, kes)
    return o
def _kes(o, fn):   # fn(yüz merkezleri) -> atılacaklar
    c = np.empty(len(o.data.polygons) * 3); o.data.polygons.foreach_get('center', c); x = fn(c.reshape(-1, 3)); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(x)[0]], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def _tekyuz(k, i0, vox, n, taban=-.25):   # oyun ağı: i0'dan sonraki taramaları tek kapalı yüzeye kaynatıp indir
    bpy.context.view_layer.update(); L = k.obs[i0:]; del k.obs[i0:]; o = join(L, 'tek') if len(L) > 1 else L[0]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=vox * .05); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free()
    o.modifiers.clear(); mt = o.data.materials[0]; _degis(o, 'REMESH', mode='VOXEL', voxel_size=vox); o.data.materials.clear(); o.data.materials.append(mt); _kes(o, lambda c: c[:, 2] < taban); _indir(o, n); k.obs.append(o); return o
def _yer(k, i0, r, n, sart, ara):   # taranmış yüzeyde açık (üstü örtülmemiş), birbirinden uzak n nokta
    V, F, N = [], [], []; b = 0
    for o in k.obs[i0:]: P = _P(o); q = np.empty(P.size); o.data.vertices.foreach_get('normal', q); V.append(P); N.append(q.reshape(-1, 3)); F += [[b + i for i in p.vertices] for p in o.data.polygons]; b += len(P)
    V = np.concatenate(V); N = np.concatenate(N); T = BVHTree.FromPolygons([tuple(p) for p in V], F); L = np.nonzero(sart(V.T, N.T))[0].tolist(); r.shuffle(L); out = []
    for i in L:
        p, d = V_(V[i]), V_(N[i])
        if any((p - q).length < ara for q, _ in out): continue
        if any(T.ray_cast(p + d * .03, V_(u))[0] for u in ((0, -.45, .9), (0, -1, .15), tuple(d))): continue
        out.append((p, d))
        if len(out) >= n: break
    return out
def _hortum(k, p, d, L, R, mt, seg=8, G=.5, yat=(0, 0, 0), bol=4):   # ağzı açık boru sünger
    p, d = V_(p), V_(d).normalized(); y = V_(yat); f = lambda t: p + d * L * t + y * t * t; n = bol * (3 if k.hi else 1); S = [i / n for i in range(n + 1)]; ra = lambda t: R * (.70 + .30 * t + .12 * sin(t * 9 + G * 6) + .05 * sin(t * 23 + G * 3)); C = [f(t) for t in S] + [f(1.015), f(.985), f(.8), f(.55)]; Q = [ra(t) for t in S] + [ra(1) * .88, ra(1) * .70, ra(1) * .6, ra(1) * .3]
    return _halka(k, C, Q, seg * (3 if k.hi else 1), mt, S + [1, .9, .3, 0], G, [0] * len(S) + [.05, .4, 1, 1], ucu=0, wob=lambda a, t: 1 + .06 * sin(a * 3 + G * 9) + .04 * sin(a * 5 + t * 8))
def _yildiz(k, p, n, r, col='#a8481e', don=0.):   # deniz yıldızı
    q = 2 if k.hi else 1; v = []; H = []; N = 10 * q
    for i in range(N): a = 2 * pi * i / N + don; u = abs(((i / q) % 2) - 1); R = r * (.30 + .70 * u ** 1.4); H.append((R * cos(a), R * sin(a)))
    for z, s in ((0, 1.), (.10 * r, .94), (.17 * r, .55)): v += [(x * s, y * s, z) for x, y in H]
    v.append((0, 0, .22 * r)); f = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(2) for j in range(N)] + [(2 * N + j, 2 * N + (j + 1) % N, 3 * N) for j in range(N)] + [tuple(range(N))[::-1]]
    return _boya(k.add(v, f, mercan('#6a2a14', col, '#d09a62', 90., '#5a2010', .3, .7, .05, .1), p, _yon(n)), [.45] * (3 * N) + [.9])
def _mid(k, p, n, r, tohum=0):   # midyecik kümesinin iri olanı
    return k.lathe([(r, -r * .3), (r * .78, r * .5), (r * .34, r), (r * .26, r * .92), (r * .1, r * .5)], 6, p, _yon(n), midyecik(), wob=lambda a, z: 1 + .10 * cos(6 * a + tohum))
TUR_ = {'d': (('#5d4a2c', '#9a7a4a', '#d9cdb4'), ('#4a4030', '#7d7058', '#b9b0c4'), ('#5a3a2c', '#a5694a', '#e0b9a0')), 'b': (('#3d4a1e', '#a8894e'), ('#4a3a24', '#9a8f60')), 'h': (('#8a6418', '#cfa234', '#3a2408'), ('#4a3350', '#8d6a94', '#1e1024'), ('#7a3216', '#b55f2c', '#2a0e06'))}
def _suslu(k, L, r, s=1., tur='bdyhm', kucuk=1.):   # yüzeye tutunan canlılar; L: _yer çıktısı
    for i, (p, d) in enumerate(L):
        t = tur[i % len(tur)]; q = s * r.uniform(.7, 1.3); p = p - d * .03 * s; yuk = (d + V_((0, 0, .9))).normalized(); c = TUR_.get(t); c = c[(i // len(tur) + i) % len(c)] if c else None
        if t == 'b': _yumru(k, .17 * q, lambda a, e: 1 + .08 * sin(3 * a), p, beyin(*c, 12.), 2, (1.1, 1, .8), .25)
        elif t == 'd':
            m = mercan(*c, 60. / s ** .5)
            for j in range(5): _ek(k, _cali(r, p, d + V_((cos(j * 1.3), sin(j * 1.3), .8)) * .75, .17 * q, .030 * q, 1, .6, .4, top=2), m, 4, 1, r)
        elif t == 'h': [_hortum(k, p + V_((cos(j * 2.1), sin(j * 2.1), 0)) * .08 * q, yuk + V_((cos(j * 2.1), sin(j * 2.1), 0)) * .3, .30 * q * (1 - .22 * j), .050 * q, sunger(*c), 6, r.random(), bol=2) for j in range(3)]
        elif t == 'y': _yildiz(k, p + d * .03 * s, d, .15 * q, ('#a8481e', '#8c2f3a', '#8a6a3a')[i % 3], r.random())
        else:
            u = d.orthogonal().normalized(); w = d.cross(u)
            for j in range(4): _mid(k, p + (u * cos(j * 1.7) + w * sin(j * 1.7)) * .07 * q * (j > 0) + d * .02, d, .05 * q * r.uniform(.7, 1.2), j)

# ---------------------------------------------------------------- mercanlar
def mercan_dal(k):   # geyik boynuzu (Acropora cervicornis): boz-taba dal, soluk lavanta uç
    r = random.Random(4); mt = mercan('#4d3d28', '#8f7048', '#d9d0cf', 46., '#4a3826', .5); D = []
    for i in range(9): a = i * 2.4 + .4; e = (.3, .65, 1.0)[i % 3]; D += _cali(r, V_((.14 * cos(a), .14 * sin(a), .02)), V_((cos(a) * e, sin(a) * e, 1.)), r.uniform(.40, .58), .055, 2, .62, .3, n=(2, 3), ince=.82)
    _ek(k, D, mt, 5, 1, r); _yumru(k, .30, lambda a, e: 1 - (.35 if e > 0 else 0), (0, 0, .04), mt, 2, (1.2, 1, .7), .5, .05)
def mercan_beyin(k):
    B = beyin()
    for q, (x, y, z, s, m) in enumerate(((0, 0, .16, .70, B), (.60, -.26, .06, .38, B), (-.55, -.30, .04, .33, beyin('#54442a', '#a59a6e', 5.5)))):
        o = _yumru(k, s, lambda a, e, q=q: 1 + .04 * sin(2 * a + q), (x, y, z), m, 3, (1, 1, .92), .34); P = _P(o); P[:, 2] = np.maximum(P[:, 2], 0); _Pyaz(o, P)
def mercan_yelpaze(k):   # deniz yelpazesi (Gorgonia): xz düzleminde sık ağ, y ince
    r = random.Random(11); mt = mercan('#3a2236', '#7a4a78', '#a87ba6', 90., '#c9b070', .45, .5, .08, .3); S = [4, 8, 13, 18, 23, 28, 33, 37, 40, 42]; W = 1.08; kat = []; nk = len(S); D = lambda x, z: .07 * sin(x * 2.4 + z * 1.6)
    for i, n in enumerate(S): h = .26 + 1.52 * (i / (nk - 1)) ** .95; L = [(W * (2 * (j + .5) / n - 1) + r.uniform(-.55, .55) * W / n, h * (1 + r.uniform(-.045, .045)) * (1 + .05 * sin(j * 14 / n) * i / nk)) for j in range(n)]; kat.append([V_((sin(a) * q * (1 + .06 * sin(q * 3)), D(sin(a) * q, q) + r.uniform(-.012, .012), .08 + cos(a) * q)) for a, q in L])
    _dal(k, [(0, 0, 0), (.02, 0, .10), (0, 0, .17)], [.12, .055, .045], mt, 6, 1, [0, .05, .1], ucu=0); sg = 2 if k.hi else 3
    for i, L in enumerate(kat):
        for j, p in enumerate(L):
            u = V_((0, 0, .13)) if i == 0 else min(kat[i - 1], key=lambda q: (q - p).length); a = .036 * .86 ** i + .004; son = i == nk - 1; _dal(k, [u, p + (p - u) * (.25 if son else 0)], [a * 1.1, a * .9], mt, sg, 1, [i / nk, (i + 1) / nk], r.random(), ucu=0)
            if i and j and r.random() < .88: _dal(k, [L[j - 1], p], [a * .75] * 2, mt, sg, 1, [(i + .8) / nk] * 2, r.random(), ucu=0)
def mercan_boru(k):   # sarı boru sünger (Aplysina)
    S = sunger('#7d5c18', '#cda63a', '#3a2606'); r = random.Random(3)
    for i, (x, y, L, R) in enumerate(((0, .05, 1.42, .13), (-.30, -.02, 1.08, .12), (.32, .0, 1.18, .125), (.10, -.28, .78, .11), (-.22, -.30, .55, .10), (.42, -.26, .50, .09), (-.50, .12, .62, .10), (.02, .34, .92, .11), (.24, .24, .66, .10))): _hortum(k, (x * .55, y * .55, 0), (x * .5, y * .4, 1), L, R, S, 9, r.random(), (x * .25, y * .2, 0))
    _yumru(k, .34, lambda a, e: 1., (0, 0, 0), S, 2, (1.2, 1, .45), .6, .1)
def mercan_masa(k):   # tabla mercanı (Acropora hyacinthus)
    r = random.Random(8); mt = mercan('#46402c', '#8a7a52', '#cfc6a4', 40., '#40341e', .4)
    for q, (x, y, z, R) in enumerate(((0, .1, .74, 1.15), (.45, -.35, .40, .72))):
        w = lambda a, zz, q=q: 1 + .09 * sin(3 * a + q) + .06 * sin(7 * a + 2 * q) + .035 * sin(13 * a); o = k.lathe([(.24, -z), (.13, -z * .6), (.17, -.20), (R * .55, -.07), (R * .97, .015), (R, .04), (R * .95, .06), (R * .5, .03), (0, .0)], 22, (x, y, z), mat=mt, wob=lambda a, zz, w=w: w(a, zz) if zz > -.1 else 1 + .1 * sin(3 * a)); P = _P(o); d = np.hypot(P[:, 0] - x, P[:, 1] - y) / R; P[:, 2] += (P[:, 2] > z - .15) * (_f3(P, 2.2, 3, q) - .5) * .16; _Pyaz(o, P); _duzle(o); _boya(o, np.clip(d, 0, 1) ** 1.5 * .9, .5)
        nn = int(78 * R)
        for i in range(nn): t = math.sqrt((i + .5) / nn) * .97; a = i * 2.39996; e = R * t * w(a, 0); h = r.uniform(.07, .14) * (1.1 - .3 * t); c = V_((x + e * cos(a), y + e * sin(a), z)); c.z += (_f3(np.array([tuple(c)]), 2.2, 3, q)[0] - .5) * .16; d = V_((cos(a) * t * .6 + r.uniform(-.2, .2), sin(a) * t * .6 + r.uniform(-.2, .2), 1)); _dal(k, [c, c + d * h], [.030, .017], mt, 3, 1, [.45, 1.], r.random(), ucu=.8)
        if k.hi:
            nn = int(1100 * R * R); t = np.sqrt((np.arange(nn) + .5) / nn) * .985; a = np.arange(nn) * 2.39996 + 1.; e = R * t * np.array([w(b, 0) for b in a]); C = np.stack([x + e * np.cos(a), y + e * np.sin(a), z + 0 * a], 1); C[:, 2] += (_f3(C, 2.2, 3, q) - .5) * .16 + .05 * t ** 2 + .005; _kil(k, C, np.stack([np.cos(a) * t * .5, np.sin(a) * t * .5, 1 + 0 * a], 1), .042, .016, .010, mt, .8)
def mercan_mantar(k):   # yumuşak deri mercan (Sarcophyton): kıvrık şapka, kısa polipler
    r = random.Random(5); mt = mercan('#6d5a40', '#a8906a', '#d8cfae', 70., '#e8e2c8', .25, .4, .14, .2)
    for q, (x, y, H, R) in enumerate(((0, .05, .72, .56), (.62, -.12, .42, .38), (-.55, -.18, .32, .34))):
        nu, nv = (96, 20) if k.hi else (26, 6); kv = lambda a, t: .24 * R * t ** 3 * sin(4 * a + q + .6 * sin(a * 2)) + .10 * R * t ** 4 * sin(9 * a + 2 * q); v = []; T = []; g = lambda a, t: 1 + t * (.09 * sin(3 * a + q) + .05 * sin(5 * a)); rings = [(rr_ * R / .5, z, 0, .1) for rr_, z in ((.27, -H), (.21, -H * .55), (.25, -.22 * R / .56))]
        for i in range(nv + 1): t = i / nv; rings.append((R * (.5 + .5 * t), -.14 * R / .5 + .16 * R * t, .5 + .5 * t, .2 + .25 * t))
        for i in range(1, nv + 1): t = 1 - i / nv; rings.append((R * t, .05 + .08 * R * (1 - t * t) + .06 * R * t, t, .5 + .3 * (1 - t)))
        for rr_, z, t, c in rings:
            for j in range(nu): a = 2 * pi * j / nu; v.append((x + rr_ * g(a, t) * cos(a), y + rr_ * g(a, t) * sin(a), H + z + kv(a, t))); T.append(c)
        n = len(rings); o = _duzle(k.add(v, [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(n - 1) for j in range(nu)] + [tuple(range(nu))[::-1]], mt)); _boya(o, T[:len(o.data.vertices)], .5); nn = int(130 * R)
        for i in range(nn): t = math.sqrt((i + .5) / nn) * .98; a = i * 2.39996; e = R * t * g(a, t); c = V_((x + e * cos(a), y + e * sin(a), H + .05 + .08 * R * (1 - t * t) + .06 * R * t + kv(a, t) - .02)); d = V_((cos(a) * t * .9, sin(a) * t * .9, 1)).normalized(); _dal(k, [c, c + d * r.uniform(.04, .075)], [.010, .016], mt, 3, 1, [.7, 1.], r.random(), ucu=.6)
        if k.hi:
            nn = int(1900 * R * R); t = np.sqrt((np.arange(nn) + .5) / nn) * .99; a = np.arange(nn) * 2.39996 + .7; C = np.array([(x + R * p * g(b, p) * cos(b), y + R * p * g(b, p) * sin(b), H + .045 + .08 * R * (1 - p * p) + .06 * R * p + kv(b, p)) for p, b in zip(t, a)]); _kil(k, C, np.stack([np.cos(a) * t * .6, np.sin(a) * t * .6, 1 + 0 * a], 1), .028, .007, .011, mt, .9)
def mercan_ates(k):   # kırmızı mercan (Corallium): koyu kırmızı dal, beyaz polip
    r = random.Random(21); mt = mercan('#4a1512', '#9c2c1e', '#cf6a4a', 64., '#e8d8cc', .5, .5, .12, .3); D = []
    for i in range(9): x = (i - 4) * .11; D += _cali(r, V_((x * .7, r.uniform(-.14, .14), .0)), V_((x * 1.7, r.uniform(-.4, .4), 1.)), r.uniform(.32, .50) * (1.1 - abs(i - 4) * .05), .052, 2, .55, .45, .3, (2, 3), ince=.78)
    _ek(k, D, mt, 5, 1, r); _yumru(k, .32, lambda a, e: 1., (0, 0, 0), mt, 2, (1.2, 1, .45), .5, .05)
def anemon(k):   # dokunaçlar düz duruşta yukarı-dışa; dalgayı oyun verir. her dokunaç 5 bölüm
    r = random.Random(9); mt = mercan('#5a5a3a', '#9a9a6c', '#b87aa4', 60., '#c9c4a0', .15, .15, .08, .1); G = mercan('#6a2f34', '#9a4e4c', '#b98478', 22., '#c9a890', .4, .4)
    o = k.lathe([(.36, 0), (.30, .08), (.27, .26), (.36, .40), (.40, .45), (.30, .47), (0, .40)], 14, mat=G, wob=lambda a, z: 1 + .05 * sin(7 * a) + .03 * sin(3 * a)); _boya(o, _P(o)[:, 2] * 1.6, .5)
    for i in range(48):
        t = math.sqrt((i + 1.5) / 49.5); a = i * 2.39996; e = .37 * t; L = r.uniform(.40, .62) * (1.12 - .22 * t); u = V_((cos(a), sin(a), 0)); w = V_((-sin(a), cos(a), 0)) * r.uniform(-.12, .12); c = u * e + V_((0, 0, .42)); d = r.uniform(.7, 1.2) * t
        _dal(k, [c, c + u * L * .22 * d + V_((0, 0, L * .30)), c + u * L * .50 * d + w * .4 + V_((0, 0, L * .58)), c + u * L * .74 * d + w * .8 + V_((0, 0, L * .83)), c + u * L * .92 * d + w * .7 + V_((0, 0, L * 1.05))], [.030, .027, .024, .021, .025], mt, 5, 1, [0, .2, .45, .68, 1.], r.random(), ucu=.8)
def midye_dev(k):   # açık dev istiridye: menteşe arkada (+Y), ağzı kameraya (-Y); inci yeri (0, -.05, .42)
    nu, nv = (140, 34) if k.hi else (32, 7); K = 5; L = 1.35; A = 1.38; DIS = kabukm(); IC = sedef(0., .8); y0 = .62
    def nokta(u, v, ic, ust):
        a = A * (2 * u - 1); R = L * (.52 + .48 * cos(a * .92)) * (1 + .05 * cos(K * pi * (2 * u - 1))); rib = cos(K * pi * (2 * u - 1)); d = R * v; h = .42 * sin(pi * min(1, v * .96)) * (1 - abs(a / A) ** 3) - .075 * rib * v ** 1.2 * (1 if not ust else -1) * (-1); kal = .075 * (1 - v ** 5) + .012; pul = 0 if ic else .02 * ((v * 9) % 1) * v
        return V_((sin(a) * d * .95, -cos(a) * d, -h - pul + (kal if ic else 0)))
    for ust in (0, 1):
        X = Matrix.Translation((0, y0, .42)) @ (Matrix.Rotation(math.radians(-46), 4, 'X') @ Matrix.Diagonal((1, 1, -1, 1)) if ust else Matrix.Rotation(math.radians(4), 4, 'X'))
        for ic in (0, 1):
            v = [X @ nokta(i / nu, .04 + .96 * j / nv, ic, ust) for j in range(nv + 1) for i in range(nu + 1)]; f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
            me = bpy.data.meshes.new('m'); me.from_pydata(v, [], f); me.update()
            if (sum((p.normal * p.area for p in me.polygons), V_()).dot(X.to_3x3() @ V_((0, 0, 1))) > 0) == (ic == 0): me.flip_normals()
            o = bpy.data.objects.new('m', me); link(o); me.materials.append(IC if ic else DIS); _duzle(o); k.obs.append(o); _boya(o, [.04 + .96 * j / nv for j in range(nv + 1) for i in range(nu + 1)], .5)
        mt = mercan('#1c2a34', '#2f6470', '#8a9460', 30., '#0f2c44', .8, .3, .06, 0.); P = [X @ (nokta(u, .84, 1, ust) + V_((0, 0, .02))) for u in [.06 + .88 * i / 22 for i in range(23)]]; _dal(k, P, [.03] + [.052] * 21 + [.03], mt, 6, 1, [.35 + .4 * (i % 2) for i in range(23)], ucu=0, yass=.7)
    _yumru(k, .20, lambda a, e: 1., (0, y0 + .02, .42), DIS, 2, (1.9, .75, .85), .4, .2); _yumru(k, .34, lambda a, e: 1 + .08 * sin(5 * a), (0, .0, .15), mercan('#a07868', '#c8a08c', '#dcc4b0', 12., '#a87a6a', .15, .1, .1, 0.), 2, (1.25, 1., .28), .2)
def inci(k): k.ball(.175, mat=sedef(.12), sub=3)

# ---------------------------------------------------------------- yosunlar
def yosun_uzun(k):   # kelp, 7 m
    r = random.Random(2); mt = yapragi('#2f3210', '#7d7424', '#a89a48', 12., .42); S = lambda z: V_((.22 * sin(z * .85), .10 * sin(z * .7 + 1), z)); sap = mercan('#2f2c10', '#5a5220', '#857a34', 30., '#3a3414', .2, .2); n = 19 * (3 if k.hi else 1); _halka(k, [S(6.3 * i / n) for i in range(n + 1)], np.linspace(.045, .020, n + 1), 9 if k.hi else 3, sap, ucu=0)
    for i in range(22):
        z = .4 + 5.85 * i / 21; s = -1 if i % 2 else 1; e = r.uniform(-.6, .6); L = r.uniform(1.3, 2.1) * (1 - .25 * i / 21); u = V_((s * cos(e), sin(e), 0)); g = r.random(); yuk = r.uniform(.5, 1.5); c = S(z)
        _yap(k, _C(5, lambda t, c=c, u=u, L=L, yuk=yuk, g=g: c + u * L * (.98 - .30 * yuk) * (t - .12 * t * t) + V_((0, .06 * sin(t * 8 + g * 9), L * (.8 * yuk * t - .38 * t * t * yuk + .045 * sin(t * 8 + g * 6))))), lambda t, s=s, g=g: V_((-s * .5, .5 * sin(t * 5 + g * 6), 1)), lambda t, g=g: 1.35 * .115 * (sin(pi * min(1, t * .93 + .07)) ** .6) * (1 + .14 * sin(t * 13 + g * 9)) + .004, mt, .012, g, .18)
def yosun_ot(k):   # deniz çayırı öbeği
    r = random.Random(6); mt = yapragi('#2c4a1c', '#7d9440', '#a8b060', 5.)
    for i in range(20):
        a = i * 2.4; e = .19 * math.sqrt((i + .5) / 20); L = r.uniform(.50, .94); b = r.uniform(.08, .42); q = r.uniform(-.7, .7); c = V_((e * cos(a) * 1.3, e * sin(a), 0)); u = V_((cos(a), sin(a) * .7, 0)); w = r.uniform(.014, .021)
        _yap(k, _C(4, lambda t, c=c, u=u, L=L, b=b, a=a: c + u * b * t * t + V_((.02 * sin(t * 6 + a), 0, L * t * (1 - .35 * t * b)))), lambda t, q=q: V_((cos(q + t * .8), sin(q + t * .8), 0)), lambda t, w=w: w * (1 - t ** 4 * .8), mt, .004, r.random())
def yosun_kirmizi(k):   # ince çatallı kırmızı yosun (Gracilaria)
    r = random.Random(14); mt = mercan('#2c1016', '#742632', '#a8504e', 40., '#4a1a20', .15, .15, .06, .15); D = []
    for i in range(10): a = i * 2.4 + .5; D += _cali(r, V_((.05 * cos(a), .05 * sin(a), 0)), V_((cos(a) * r.uniform(.15, .6), sin(a) * r.uniform(.1, .4), 1.)), r.uniform(.34, .46), .015, 2, .42, .25, .6, (2, 3), ince=.80)
    _ek(k, D, mt, 3, 1, r)
# ---------------------------------------------------------------- kayalar: taranmış kaya + deniz örtüsü
B1, B2, B3, B4, B5, B6 = 'boulder_01', *(f'namaqualand_boulder_0{i}' for i in range(2, 7))
def _kaya(parca, ucgen, vox, tohum, sus, ara, s=1., tur='bdyhm', yos=.55, pem=.5, sart=lambda p, n: (n[2] > .15) & (n[1] < .5) & (p[2] > .3), val=.9, taban=-.12, hs=1.):
    def f(k):
        r = random.Random(tohum); fn = lambda m, c, q, n: _kabuklu(m, c, q, n, yos, pem, .5, hs, .45, val)
        for ad, yer, rot, o in parca: _koy(k, ad, _X(yer, rot, o), fn)
        L = _yer(k, 0, r, sus, sart, ara)
        if not k.hi: _tekyuz(k, 0, vox, ucgen, taban)
        else:
            for o in k.obs: _kes(o, lambda c: c[:, 2] < taban - .3)
        _suslu(k, L, r, s, tur)
    return f
kaya_a = _kaya([(B1, (0, 0, .0), (0, 0, .4), (1.75, 1.35, 1.6))], 900, .045, 3, 6, .5)
kaya_b = _kaya([(B4, (.05, .1, -.05), (0, .05, .5), (.82, .75, 1.15)), (B6, (-.75, -.25, -.05), (.1, 0, 1.2), 1.5), (B5, (.75, -.35, -.05), (0, 0, .5), 1.2)], 900, .045, 8, 6, .5)
kaya_c = _kaya([(B2, (-.1, 0, -.05), (0, 0, .1), (1.15, 1.2, 1.1)), (B1, (.95, .15, -.05), (0, 0, 2.2), .75)], 1000, .045, 15, 6, .5)
kaya_buyuk = _kaya([(B4, (0, .3, -.3), (0, 0, .3), (1.9, 1.5, 1.7)), (B1, (-1.4, -.5, -.2), (0, 0, 1.), 1.7), (B6, (1.7, -.6, -.2), (0, 0, .4), 2.6), (B3, (.1, .2, 2.2), (.1, .1, 1.9), (1.05, .95, 1.5)), (B1, (.5, -.1, 3.2), (.2, .1, 3.9), (1.7, 1.5, 1.8)), (B4, (-.15, .2, 4.1), (.06, -.1, 2.4), (1.15, 1.0, 1.35)), (B1, (-.55, .0, 5.2), (0, -.2, .2), (1.45, 1.3, 1.5)), (B6, (.35, .2, 5.7), (.3, .1, 2.), (2.6, 2.1, 3.1)), (B1, (.05, .15, 7.2), (0, .1, 5.), (1.15, 1.1, 1.75))], 2700, .10, 5, 13, 1.1, 2., 'hdbmdb', .6, .5, lambda p, n: (n[2] > .1) & (n[1] < .35) & (p[2] > .5), .85, hs=.6)
# çapraz kemer: sol ayak arkada (+Y), sağ ayak önde (-Y); aradan x yönünde (|y| < 1.8, z < 4.8) geçilir, kamera kemeri açık görür
kaya_kemer = _kaya([(B1, (-4.7, 3.9, -.3), (0, 0, .5), (2.0, 1.55, 2.0)), (B4, (-4.4, 3.7, 1.0), (0, .1, 1.), (1.0, .85, 1.35)), (B1, (-4.2, 3.4, 2.9), (0, .15, 2.), (1.45, 1.3, 1.9)), (B3, (-3.4, 2.9, 4.6), (0, .35, .7), (.95, .85, 1.2)), (B4, (-2.0, 1.75, 5.3), (0, .2, -.7), (1.15, .95, 1.05)), (B2, (-.6, .5, 5.9), (0, .02, -.65), (1.75, 1.7, 1.7)), (B1, (-.2, .2, 6.1), (0, 0, 2.4), (1.6, 1.4, 1.75)), (B2, (1.2, -1.0, 5.9), (0, -.05, 2.45), (1.6, 1.7, 1.6)), (B3, (2.6, -2.3, 5.0), (0, -.25, 2.), (1.05, .9, 1.35)),
    (B1, (3.8, -3.1, 4.3), (0, -.2, 4.), (1.35, 1.25, 1.7)), (B4, (4.2, -3.5, 2.6), (0, -.1, .2), (.95, .85, 1.25)), (B1, (4.4, -3.7, 1.2), (0, 0, 3.), (1.5, 1.4, 1.7)), (B4, (4.6, -3.9, -.3), (0, 0, 2.), (1.25, 1.05, 1.15)), (B6, (5.6, -4.0, -.2), (0, 0, .4), 1.9), (B5, (-5.5, 3.0, -.1), (0, 0, .9), 1.7)], 4300, .11, 12, 20, 1.2, 1.9, 'dhbmdb', .6, .55, lambda p, n: (n[2] > .1) & (n[1] < .4) & (p[2] > .5), .85, hs=.6)

# ---------------------------------------------------------------- batık ve define
def _gemi(m, c, r, n): return _kabuklu(m, m.mix(c, hx('#9a8a72'), .25), r, n, .62, .42, .55, .75, .6, 1.15)
def batik(k):   # 16 m, burun +X, kameraya (-Y) yatık, ortadan kırık. gövde: taranmış ship_pinnace (direk ve yelken atılır)
    S = .43; at = ('rigging', 'sails'); G = Matrix.Rotation(pi / 2, 4, 'Z') @ Matrix.Diagonal((S, S, S, 1)); W = ahsap('rough_wood', 1.4, '', .8, .85, deniz=.6); r = random.Random(3); x0 = .7
    def d(c): return c[:, 0] - x0 + (_f3(c, .9, 3, 4) - .5) * 3.2
    def delik(c): h = np.zeros(len(c), bool); [h.__ior__(((c - np.array(m)) ** 2 / np.array(e) ** 2).sum(1) + (_f3(c, 1.6, 3, 9) - .5) * 1.5 < 1) for m, e in (((4.0, -1.6, .9), (1.3, 1.2, .75)), ((-4.2, -1.7, .7), (1.2, 1.1, .6)), ((-2.0, 1.7, 1.6), (1.1, 1.1, .8)))]; return h
    XB = _X((.35, .1, .30), (.40, .07, .03)); XA = _X((-.35, .0, .55), (.22, -.10, -.05))
    for X, y in ((XB, 1), (XA, -1)): _koy(k, 'ship_pinnace', G, _gemi, at, lambda c: ((d(c) * y < .35) | delik(c)) & (c[:, 1] > -90)); _cevir(k, len(k.obs) - 1, X)
    for o in k.obs: _kes(o, lambda c: c[:, 2] < -.35)
    L = _yer(k, 0, r, 22, lambda p, n: (n[2] > .1) & (n[1] < .3) & (p[2] > .3), .9)
    bpy.context.view_layer.update()
    if not k.hi: q = join(k.obs[:], 'g'); k.obs[:] = [q]; bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bm.to_mesh(q.data); bm.free(); _indir(q, 7600)
    for i in range(7):   # kırığın ağzında kaburgalar
        x = x0 - 1.1 + .42 * i; X = XB if i > 3 else XA; b = 1.65; h = r.uniform(.55, 1.); P = [X @ V_((x + r.uniform(-.05, .05), b * sin(a) * 1.02, -.75 + 2.5 * (1 - cos(a)))) for a in [-1.35 * h + (1.35 * h + 1.25 * r.uniform(.6, 1.)) * j / 7 for j in range(8)]]; _dal(k, P, [.055, .07, .075, .08, .08, .075, .065, .045], W, 5, 1, ucu=.3, yass=.8)
    m0 = XB @ V_((3.2, 0, 1.6)); _dal(k, [m0 + V_((0, 0, -.6)), m0 + V_((.1, -.5, 1.2)), m0 + V_((.3, -1.1, 2.9))], [.19, .17, .13], W, 8, 2, ucu=.25, wob=lambda a, t: 1 + (.25 * sin(5 * a) if t > .97 else .02 * sin(3 * a)))   # kırık ön direk
    _dal(k, [(-5.6, -1.2, 1.9), (-3.0, -2.2, 1.75), (0, -3.1, 1.0), (3.4, -4.0, .12)], [.17, .165, .14, .10], W, 8, 2, ucu=.3); _dal(k, [(-1.5, -1.3, .75), (-.7, -2.9, 1.28), (.3, -4.6, .12)], [.06, .085, .06], W, 6, 2, ucu=.3)   # devrilmiş ana direk ve sereni
    def bez(u, v): t = u - .5; x, y = -1.45 + u * 1.7, -1.4 - u * 3.1; s = v * (1.0 + .5 * sin(u * 9)) * (1 - .35 * abs(sin(u * 14))); return (x + .35 * s + .08 * sin(v * 7 + u * 9), y - .25 * s - .10 * sin(u * 17) * v, max(.03, .85 + .62 * sin(u * 2.9) - s * 1.15) + .02 * sin(v * 9 + u * 21))
    if k.hi: _duzle(k.grid(bez, 30, 14, kumas('#8a8268', kir=.7), thick=.03))
    else: _duzle(k.grid(bez, 14, 6, kumas('#8a8268', kir=.7), thick=.03))
    fn = lambda m, c, q, n: _kabuklu(m, c, q, n, .5, .5, .5, 1.6, .7, 1.); i0 = len(k.obs); parca = tuple(f'piece{i:02d}' for i in range(1, 18)); _koy(k, 'wooden_barrels_01', _X((4.6, -3.3, .28), (1.45, .1, .5)) @ Matrix.Translation((-1.47, -1.56, 0)), fn, parca + ('barrel02',)); _koy(k, 'wooden_barrels_01', _X((-2.6, -3.7, .0), (0, 0, .5), 1.1) @ Matrix.Translation((.75, 0, 0)), fn, ('barrel01', 'barrel02', *parca[1:]))
    if not k.hi: [_indir(o, 420) for o in k.obs[i0:]]
    for i in range(9): _tah(k, (r.uniform(.9, 2.2), r.uniform(.12, .2), .045), (r.uniform(-4, 6), r.uniform(-4.6, -2.6), r.uniform(.03, .12)), 0, W, (r.uniform(-.15, .15), r.uniform(-.12, .12), r.uniform(-1.2, 1.2)))
    _suslu(k, L, r, 1.35, 'dbhmdy')
def _sikke(k, X, mt, seg): o = k.cyl(.034, .006, mat=mt, seg=seg, bevel=0); o.data.transform(X); return o
def sandik(k):   # 1,1 m; önü -Y, kapağı arkaya açık. taranmış treasure_chest
    fn = lambda m, c, q, n: (lambda t: (m.mix(t[0], c, .45), t[1], t[2]))(_kabuklu(m, c, q, n, .3, .3, .3, 2., .85, 1.)); S = Matrix.Diagonal((1.14, 1.14, 1.14, 1)); P = ('bottom', 'handle', 'lock', 'lid'); _koy(k, 'treasure_chest', S, fn, ('lid',)); _koy(k, 'treasure_chest', S @ Matrix.Translation((0, .26, .42)) @ Matrix.Rotation(math.radians(-108), 4, 'X') @ Matrix.Translation((0, -.26, -.42)), fn, ('bottom', 'handle', 'lock'))
    if not k.hi: _indir(k.obs[0], 1500); _indir(k.obs[1], 700)
    ic = ahsap('rough_wood', .6, '#a07a58', 1.2, .7); _tah(k, (.96, .012, .40), (0, .255, .26), 0, ic); [_tah(k, (.012, .5, .40), (x, 0, .26), 1, ic) for x in (-.49, .49)]; _tah(k, (.96, .012, .40), (0, -.255, .26), 0, ic)   # iç tahtalar
    A = altin(); r = random.Random(4); H = lambda x, y: .42 + .15 * (1 - (x / .5) ** 2) * (1 - (y / .29) ** 2) + .018 * sin(x * 17 + 1) * cos(y * 21); n = 24 if k.hi else 10; _duzle(k.grid(lambda u, v: ((u - .5) * .97, (v - .5) * .51, H((u - .5) * .97, (v - .5) * .51) - .012), n if not k.hi else 24, n // 2, A))
    for i in range(520 if k.hi else 44): x, y = r.uniform(-.46, .46), r.uniform(-.24, .24); z = H(x, y); _sikke(k, _X((x, y, z + (.006 if i < 44 else -.004)), (r.uniform(-.55, .55), r.uniform(-.55, .55), 0) if i < 44 else (r.uniform(-.3, .3), r.uniform(-.3, .3), 0)), A, 9 if not k.hi else 7)
    for x, y, c in ((-.22, -.12, '#8a1420'), (.12, -.16, '#1c6a3c'), (.28, .02, '#1c3f8a')): k.lathe([(0, -.03), (.03, 0), (.024, .014), (0, .016)], 7, (x, y, H(x, y) + .02), (.5, .2, 0), boyali(c, .08, 0., coat=.6))
    _dal(k, [(-.05, -.20, H(-.05, -.2) + .012), (.05, -.10, H(.05, -.1) + .02), (.2, -.12, H(.2, -.12) + .015), (.33, -.22, .455), (.36, -.285, .49), (.36, -.31, .40), (.33, -.312, .30)], .011, sedef(), 6, 2, wob=lambda a, t: 1 + .3 * sin(t * 170) if k.hi else 1.)
    for x, y, a in ((-.62, -.30, .3), (-.30, -.42, 1.), (.55, -.38, 2.)): _sikke(k, _X((x, y, .012), (.12, .1, a)), A, 9)
def altin_(k):   # sikke: merkez orijin, yüzü ±Y
    A = altin(.2); w = lambda a, z: 1 + .005 * sin(5 * a + 1) + .003 * sin(11 * a); k.lathe([(0, -.014), (.180, -.014), (.186, -.024), (.214, -.025), (.225, -.012), (.225, .012), (.214, .025), (.186, .024), (.180, .014), (0, .014)], 24, rot=(pi / 2, 0, 0), mat=A, wob=w)
    B = [(-.125, .0), (-.08, .045), (-.01, .066), (.055, .05), (.095, .012), (.14, .062), (.132, .0), (.14, -.062), (.095, -.012), (.055, -.05), (-.01, -.066), (-.08, -.045)]; n = len(B)
    for s in (-1, 1): o = k.add([(x, s * .008, z) for x, z in B] + [(x * .96, s * .024, z * .92) for x, z in B], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], A, bevel=.006)
    if k.hi:
        for s in (-1, 1): [k.ball(.0065, (.163 * cos(i * pi / 20), s * .014, .163 * sin(i * pi / 20)), A, sub=1) for i in range(40)]; k.ball(.008, (-.085, s * .024, .012), A, sub=1)
def capa(k):   # yana yatık, 1,9 m; paslı, midyeli
    R = pasli('', .6); r = random.Random(6); _dal(k, [(0, 0, .0), (0, 0, .6), (0, 0, 1.55)], [.095, .075, .06], R, 7, 2, ucu=.2, yass=.7); _dal(k, [(-.68, 0, .62), (-.62, 0, .34), (-.36, 0, .10), (0, 0, .0), (.36, 0, .10), (.62, 0, .34), (.68, 0, .62)], [.03, .055, .075, .09, .075, .055, .03], R, 7, 2, ucu=.3); _dal(k, [(0, -.62, 1.36), (0, 0, 1.38), (0, .62, 1.36)], [.04, .055, .04], R, 7, 2, ucu=.3)
    for s in (-1, 1): k.ball(.062, (0, s * .65, 1.36), R, sub=2); k.add([(s * .66, 0, .74), (s * .52, -.12, .40), (s * .47, 0, .33), (s * .52, .12, .40), (s * .60, 0, .38)], [(0, 1, 2), (0, 2, 3), (0, 4, 1), (0, 3, 4), (1, 4, 2), (2, 4, 3)], R)
    k.tube([(.15 * cos(a), 0, 1.70 + .15 * sin(a)) for a in [i * pi / 5 for i in range(10)]], .028, R, 6, 1, closed=True); _dal(k, [(.1, 0, 1.6), (.35, -.12, 1.0), (.42, -.2, .4), (.2, -.32, .08), (-.25, -.42, .05), (-.55, -.36, .05)], .024, ahsap('rough_linen', .3, '#8a7250', 1., 1., deniz=.4), 6, 3, wob=lambda a, t: 1 + .15 * sin(3 * a + t * 160) if k.hi else 1.)
    _cevir(k, 0, _X((0, 0, .12), (.55, .22, .3))); P = [_P(o) for o in k.obs[:3]]; _cevir(k, 0, Matrix.Translation((0, 0, -min(p[:, 2].min() for p in P) - .06)))
def amfora(k):   # yarı gömülü, eğik; ,95 m
    m = M('amfora'); n = m.noise(5, 8, .7); z = _xyz(m)[2]; c = m.mix(hx('#7d4a2c'), hx('#b07a50'), n); c = m.hsv(c, .5, .9, 1.); c, r, b = _kabuklu(m, c, .85, m.bump(m.wave(9, .6, axis='Z', detail=2), .12, .01, m.bump(n, .4, .02)), .4, .5, .4, 1.8, .85); mt = m.done(c, r, 0, b); w = lambda a, z: 1 + .012 * sin(3 * a + z * 7)
    k.lathe([(0, 0), (.035, .01), (.045, .07), (.10, .17), (.185, .36), (.215, .52), (.19, .64), (.105, .73), (.075, .80), (.078, .90), (.105, .915), (.108, .95), (.085, .955), (.06, .92), (.055, .80), (0, .74)], 18, mat=mt, wob=w)
    for s in (-1, 1): _dal(k, [(s * .075, 0, .885), (s * .16, 0, .89), (s * .205, 0, .80), (s * .195, 0, .70), (s * .155, 0, .635)], [.022, .021, .020, .021, .026], mt, 6, 2, ucu=0, yass=1.4)
    _cevir(k, 0, _X((0, 0, .02), (.30, .62, .2)))

# ---------------------------------------------------------------- sahil
def _urgan(k, P, R=.022, sm=3): return _dal(k, P, R, ahsap('rough_linen', .25, '#a08a62', 1., 1.), 5, sm, ucu=0, wob=(lambda a, t: 1 + .16 * sin(3 * a + t * len(P) * 90)) if k.hi else None)
def iskele(k):   # 8 m x boyunca uç uca eklenir; güverte üstü z=1.2
    r = random.Random(12); T = ahsap('rough_wood', 1.1, '', .9, 1.15); D = ahsap('rough_wood', 1.3, '', .9, .85, su=-.1); n = 40; w = 8. / n
    for i in range(n): _tah(k, (w - r.uniform(.008, .022), 2.6 + r.uniform(-.07, .07), .055), (-4 + w * (i + .5), r.uniform(-.02, .02), 1.1725 + r.uniform(-.006, .005)), 1, T, (r.uniform(-.006, .006), 0, r.uniform(-.008, .008)), .006, .004, i)
    if k.hi:
        for i in range(n): [k.cyl(.011, .006, (-4 + w * (i + .5) + r.uniform(-.03, .03), y, 1.202), mat=pasli(), seg=5, bevel=0) for y in (-1.02, -.98, 1.0)]
    for y in (-1.0, 0, 1.0): _tah(k, (8.0, .12, .22), (0, y, 1.03), 0, D)
    for x in (-3., 1.):   # 4 m'de bir ayak çifti
        _tah(k, (.16, 2.7, .20), (x, 0, .82), 1, D); _tah(k, (.10, 2.9, .16), (x + .14, 0, -.55), 1, D, (.42, 0, 0))
        for y in (-1.08, 1.08): ust = 1.02 if y < 0 else 2.15; e = r.uniform(-.06, .06); Z = [-9, -7, -5, -3, -1.6, -.6, .2, .9, ust]; _halka(k, _egri([(x + e * (z - 1) * .1, y + (.10 if y > 0 else 0), z) for z in Z], 3 if k.hi else 1)[0], [.17 if z < 0 else .145 for z in _egri([(0, 0, z) for z in Z], 3 if k.hi else 1, Z)[1]], 27 if k.hi else 9, D, wob=lambda a, t, e=e: 1 + .035 * sin(2 * a + e * 50) + .03 * sin(5 * a + t * 19), ucu=.12)
    _urgan(k, [(-4, 1.18, 1.78), (-3, 1.05, 1.98), (-1, 1.16, 1.62), (1, 1.05, 1.98), (2.6, 1.16, 1.62), (4, 1.18, 1.78)], .026); [k.tube([(x + .17 * cos(a), 1.18 + .17 * sin(a), 1.98) for a in [i * pi / 4 for i in range(8)]], .026, ahsap('rough_linen', .25, '#a08a62', 1., 1.), 5, 1, closed=True) for x in (-3, 1)]
def _tekne(k, kesit, nu, nv, kal, mt, p=.75, q=1.15, bini=0):
    """tekne kabuğu: kesit(u) -> (x, yarı en, omurga z, küpeşte z); içi boş, kalınlıklı. Col: R küpeşteye 0..1, G iç, B boy; bini: üst üste binen kaplama sırası"""
    nu, nv = (nu * 3, nv * 3) if k.hi else (nu, nv); v = []; C = []; U = []; n = 2 * nv + 1
    for i in range(nu + 1):
        u = i / nu; x, b, zk, zt = kesit(u)
        for ic in (0, 1):
            s0 = 0.; e = None
            for j in range(n):
                s = -1 + 2 * j / (n - 1); a = abs(s); bb = max(.012, b - kal * ic); z0 = zk + kal * ic * 1.3; o = bini and k.hi and not ic; ek = .016 * ((a * bini) % 1.) if o else 0; y = math.copysign(1, s) * (bb * sin(a * pi / 2) ** p + ek * (b > .05)) if a > 1e-6 else 0.; P = V_((x, y, z0 + (zt - z0) * (1 - cos(a * pi / 2)) ** q)); s0 += (P - e).length if e else 0; e = P; v.append(P); C.append((a, ic, u)); U.append((s0, x))
    m = 2 * n; I = lambda i, ic, j: i * m + ic * n + j; f = []
    for i in range(nu):
        for j in range(n - 1): f += [(I(i, 0, j), I(i + 1, 0, j), I(i + 1, 0, j + 1), I(i, 0, j + 1)), (I(i, 1, j), I(i, 1, j + 1), I(i + 1, 1, j + 1), I(i + 1, 1, j))]
        f += [(I(i, 0, 0), I(i, 1, 0), I(i + 1, 1, 0), I(i + 1, 0, 0)), (I(i, 0, n - 1), I(i + 1, 0, n - 1), I(i + 1, 1, n - 1), I(i, 1, n - 1))]
    for i in (0, nu): f += [(I(i, 0, j), I(i, 0, j + 1), I(i, 1, j + 1), I(i, 1, j)) for j in range(n - 1)]
    o = k.add(v, f, mt); C = np.array(C); _boya(o, C[:, 0], C[:, 1], C[:, 2]); _uvk(o, U); return o
@mat
def tekneboya(govde, kusak, ic, alt='#5c2a22', asin=.5, kus=.86, sade=0):
    m = M('tekneboya'); R, G, B = _kanal(m); c, r, _, n = _foto(m, 'rough_wood', 1.1, guc=.2 if sade else .8); g = _gri(m, c); i = m.noise(4, 9, .72); z = _xyz(m)[2]; p = m.mix(hx(govde), hx(kusak), _r(m, R, kus - .008, kus + .008)); p = m.mix(p, hx(alt), _r(m, z, .055, .035)); p = m.mix(p, hx(ic), _r(m, G, .4, .6)); p = m.hsv(p, .5, _A(m, .8, _T(m, i, .25)), _A(m, .70, _T(m, i, .42)))
    p = m.mix(p, hx('#5a4a34'), _T(m, _r(m, m.noise(3, 7, .7, m.co((2.5, 2.5, .3))), .55, .85), .55)); k = _r(m, _A(m, _A(m, i, _T(m, g, -1. * asin)), _T(m, m.edge(.02), -.3 * asin)), .28, .34); c = m.mix(m.hsv(c, .5, 1, 1.05), p, k); su = _r(m, _A(m, z, _T(m, m.math('SUBTRACT', m.noise(5, 7, .7), .5), .3)), .06, -.06); su = _T(m, su, _r(m, G, .6, .4)); c, r, n = _kabuklu(m, c, m.mix(r, .5, k), m.bump(k, .35, .005, n), .75, .15, 0., 1.6, 1., 1., su); return m.done(_golge(m, c, .15), r, 0, n)
def kayik(k):   # 6 m, burun +X; su hattı z=0
    e = lambda u: abs(2 * u - 1); K = lambda u: (-3 + 6 * u, .86 * max(0, 1 - e(u) ** (2.3 if u > .5 else 3.6) * (1 if u > .5 else .52)), -.70 + (.62 * e(u) ** 5 if u > .5 else .22 * e(u) ** 4), .46 + (.50 * e(u) ** 2.4 if u > .5 else .16 * e(u) ** 2)); r = random.Random(2)
    B = tekneboya('#c9c4b4', '#2f6d8a', '#7fa0a0', '#6a2c22', .75); _tekne(k, K, 18, 5, .035, B, bini=7); x, b, zk, zt = K(0); _tah(k, (.05, 1.0, .62), (-2.985, 0, .28), 1, ahsap('rough_wood', 1., boya='#2f6d8a', asin=.7)); W = ahsap('rough_wood', 1., '#b8926a', 1.1, 1.); W2 = ahsap('rough_wood', 1.1, boya='#c9c4b4', asin=.9)
    for s in (-1, 1): _dal(k, [(K(u)[0], s * (K(u)[1] + .012), K(u)[3] + .005) for u in [i / 10 for i in range(11)]], .036, W, 5, 1, ucu=.2)
    for u in (.24, .46, .68): x, b, _, zt = K(u); _tah(k, (.26, 2 * b * .96, .04), (x, 0, zt - .20), 1, W2)
    for i in range(5): _tah(k, (3.9, .155, .025), (-.35, -.34 + .17 * i, -.36), 0, W, (0, -.0, r.uniform(-.006, .006)))
    for u in (.12, .2, .3, .38, .52, .6, .76, .84): x, b, zk, zt = K(u); _dal(k, [(x, (b - .05) * sin(a * pi / 2) ** .75 * (1 if a > 0 else 1) if a >= 0 else -(b - .05) * sin(-a * pi / 2) ** .75, zk + .07 + (zt - zk - .07) * (1 - cos(abs(a) * pi / 2)) ** 1.15) for a in (-.97, -.7, -.4, 0, .4, .7, .97)], .020, W, 4, 1, ucu=0)
    for s, a in ((-1, .10), (1, -.05)):   # kürekler
        p, q = V_((-1.9, s * .28, .40)), V_((1.5, s * .52 + a, .58)); _dal(k, [p, (p + q) / 2, q], [.022, .025, .022], W, 6, 1); d = (q - p).normalized(); _yap(k, _C(3, lambda t, q=q, d=d: q + d * .72 * t), lambda t: V_((0, 1, .15)), lambda t: .035 + .055 * sin(min(1, t * 1.4) * pi / 2), W, .014).data.materials[0] = ahsap('rough_wood', 1., boya='#a8382a', asin=.8); _uv(k.obs[-1], 0)
    ag = agm(); _yumru(k, .44, lambda a, e: 1., (-1.95, .05, -.02), ag, 3, (1.15, 1.1, .75), .9); [k.lathe([(.022, -.05), (.05, -.03), (.055, 0), (.05, .03), (.022, .05)], 8, (-1.95 + .40 * cos(a), .05 + .38 * sin(a), .20 + .06 * sin(3 * a)), (r.uniform(0, 3), r.uniform(0, 3), 0), boyali('#c8641e', .5)) for a in (.3, 1.3, 2.6, 3.9, 5.0)]; _urgan(k, [(2.45, 0, .62), (2.2, .15, .1), (1.85, -.1, -.05), (2.0, -.25, -.1), (2.2, -.05, -.08), (1.9, .12, -.02)], .018)
    k.cyl(.13, .26, (1.55, .2, -.20), mat=boyali('#2f5a9a', .4), seg=10, r2=.15)
@mat
def agm():   # balık ağı yığını
    m = M('ag'); v = m.mixvec(m.co(), .16); w1 = m.math('PINGPONG', _T(m, _A(m, _xyz(m, v)[0], _xyz(m, v)[2]), 14.), .5); w2 = m.math('PINGPONG', _T(m, m.math('SUBTRACT', _xyz(m, v)[0], _xyz(m, v)[1]), 14.), .5); h = m.math('MAXIMUM', _r(m, w1, .14, .04), _r(m, w2, .14, .04)); f = m.noise(6, 6, .7); c = m.mix(hx('#14211c'), m.mix(hx('#2f6a56'), hx('#6f8a70'), f), h); return m.done(_golge(m, c, .15), .85, 0, m.bump(h, .9, .015, m.bump(f, .8, .05)))
@mat
def yelkenm():
    m = M('yelken'); x, y, z = _xyz(m)[:3]; q, r, _, _n = _foto(m, 'rough_linen', .5, None); b = m.noise(1.2, 8, .68); t = _A(m, z, _T(m, x, .18)); c = m.ramp(m.math('DIVIDE', t, 12.), [(0, hx('#d9d3c4')), (.27, hx('#b5402c')), (.36, hx('#d9d3c4')), (.40, hx('#c98a2c')), (.47, hx('#d9d3c4')), (.51, hx('#27506e')), (.62, hx('#d9d3c4'))], 'CONSTANT'); d = _r(m, m.math('PINGPONG', _T(m, t, 1.1), .5), .022, .010); c = m.mix(m.hsv(c, .5, .88, _A(m, .76, _T(m, b, .34))), hx('#8f8672'), _T(m, d, .5)); c = m.mix(c, hx('#8a7a5a'), _T(m, _leke(m, .9, .5, .85, 8), .35)); return m.done(c, .8, 0, m.bump(d, .3, .01, m.bump(m.noise(1.3, 4, .6, m.co((1, 1, .4))), .4, .08)))
def yelkenli(k):   # 9 m, burun +X, direk ucu ~11 m; su hattı z=0
    e = lambda u: abs(2 * u - 1); K = lambda u: (-4.5 + 9 * u, 1.45 * max(0, 1 - e(u) ** 2.2) if u > .5 else 1.45 * (1 - .42 * e(u) ** 2.4), -.55 + (.62 * e(u) ** 3 if u > .5 else .42 * e(u) ** 3), .92 + (.32 * e(u) ** 2 if u > .5 else .02)); r = random.Random(1); H = tekneboya('#cfccc2', '#1f3f5c', '#cfccc2', '#6e2a24', .12, .9, 1); _tekne(k, K, 18, 5, .05, H, .62, 1.0)
    D = ahsap('weathered_planks', 1.2, '#c9a27a', 1.2, 1.5); F = boyali('#d5d1c6', .35, .35); CM = boyali('#1a2228', .12, .3, coat=.6); ALU = boyali('#9aa0a2', .35, .3); nn = 12 * (2 if k.hi else 1)
    v = []; [v.extend([(K(u)[0], -K(u)[1] + .04, K(u)[3] - .06), (K(u)[0], 0, K(u)[3] - .01), (K(u)[0], K(u)[1] - .04, K(u)[3] - .06)]) for u in [i / nn for i in range(nn + 1)]]; o = k.add(v, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(nn) for j in (0, 1)], D); _uv(o, 0, 3)
    if o.data.polygons[0].normal.z < 0: o.data.flip_normals()
    _tah(k, (.06, 1.62, .80), (-4.47, 0, .50), 1, F); loft(k, [[(x, y * w, .88 + (z + .5) * h) for y, z in rr(1, .5, 16, 5.)] for x, w, h in ((-1.55, .82, .55), (-1.5, .88, .62), (.6, .80, .56), (1.75, .52, .34), (2.0, .44, .14))], F, .02)   # kamara
    for s in (-1, 1): [_tah(k, (.62 - .1 * i, .02, .16), (-.95 + .82 * i, s * (.885 - .035 * i), 1.30 - .02 * i), 0, CM, (0, 0, s * .0)) for i in range(3)]; _dal(k, [(K(u)[0], s * (K(u)[1] - .03), K(u)[3] + .02) for u in [i / 10 for i in range(11)]], .032, ahsap('rough_wood', 1., '#a87a4c', 1.2, 1.), 5, 1); [k.cyl(.014, .6, (K(u)[0], s * (K(u)[1] - .08), K(u)[3] + .28), mat=ALU, seg=5) for u in (.05, .3, .52, .74, .9)]; _dal(k, [(K(u)[0], s * (K(u)[1] - .08), K(u)[3] + .57) for u in (.05, .3, .52, .74, .9, .97)], .010, ALU, 4, 1, ucu=0)
    _tah(k, (1.9, 1.25, .30), (-2.9, 0, .86), 0, boyali('#3a3a36', .8)); [_tah(k, (1.9, .30, .10), (-2.9, s * .62, 1.04), 0, D) for s in (-1, 1)]; k.tube([(-3.35, .34 * cos(a), 1.45 + .34 * sin(a)) for a in [i * pi / 6 for i in range(12)]], .016, ALU, 5, 1, closed=True); [_dal(k, [(-3.35, -.33 * cos(a), 1.45 - .33 * sin(a)), (-3.35, .33 * cos(a), 1.45 + .33 * sin(a))], .010, ALU, 4, 1, ucu=0) for a in (0, 1.05, 2.1)]; k.cyl(.05, .6, (-3.38, 0, 1.15), mat=F, seg=7)
    loft(k, [[(x * w + dx, y * .11, z) for x, y in rr(1, 1, 10, 2.4)] for z, w, dx in ((-.35, .85, .3), (-1.0, .70, .15), (-1.7, .55, .0), (-1.78, .45, .0))], tekneboya('#6e2a24', '#6e2a24', '#6e2a24', '#6e2a24', .3)); _tah(k, (.42, .05, 1.1), (-4.25, 0, -.45), 2, tekneboya('#6e2a24', '#6e2a24', '#6e2a24', '#6e2a24', .3))
    _dal(k, [(.75, 0, .9), (.72, 0, 5.), (.62, 0, 11.)], [.075, .07, .045], ALU, 8, 2, ucu=.2); _dal(k, [(.72, 0, 2.05), (-3.3, -.35, 2.0)], .05, ALU, 7, 1); [_dal(k, P, .009, ALU, 4, 1, ucu=0) for P in ([(4.4, 0, 1.3), (.63, 0, 10.6)], [(-4.4, 0, 1.0), (.62, 0, 10.9)], [(.6, 1.35, .95), (.68, 0, 8.)], [(.6, -1.35, .95), (.68, 0, 8.)])]
    ne, nb = (24, 40) if k.hi else (7, 12); Y = yelkenm()
    def ana(u, v): g = 3.75 * (1 - v) ** .86 + .10 * v; x = .60 - u * g; return (x, -.35 * u * (1 - v) - .55 * sin(pi * min(1, u * .9 + .05)) * (1 - v * .75) * (.35 + v * .9), 2.15 + v * 8.45 + .12 * u * (1 - v))
    def flok(u, v): a = V_((4.25, 0, 1.5)).lerp(V_((.75, 0, 10.1)), v); g = 3.3 * (1 - v) ** 1.03; return (a.x - u * g, -.10 * u - .62 * sin(pi * min(1, u * .92)) * (1 - v) ** .6 * .8, a.z + .10 * u * (1 - v))
    for fn in (ana, flok):
        me = bpy.data.meshes.new('y'); N = ne + 1; me.from_pydata([fn(i / ne, j / nb) for j in range(nb + 1) for i in range(N)], [], [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(nb) for i in range(ne)]); o = bpy.data.objects.new('y', me); link(o); _degis(o, 'SOLIDIFY', thickness=.024, offset=0); me = o.data; bpy.data.objects.remove(o); _duzle(k.add(me, None, Y))
def semsiye(k):   # 2,4 m, eğik
    F = kumas('#c9c2b0,#2f6f8c', 'A', 8., 0., .35); AL = boyali('#b9b2a2', .4, .3, .25); n = 48 if k.hi else 24; nr = 12 if k.hi else 4; R = 1.28; v = []
    z = lambda a, t: 2.32 - .46 * t ** 1.75 - .055 * t * abs(sin(4 * a)) ** .8; rr_ = lambda a, t: R * t * (1 - .045 * abs(sin(4 * a)))
    for j in range(nr + 1):
        for i in range(n): a = 2 * pi * i / n; t = max(.02, j / nr); v.append((rr_(a, t) * cos(a), rr_(a, t) * sin(a), z(a, t)))
    for q in (1, 2):
        for i in range(n): a = 2 * pi * i / n; v.append((rr_(a, 1) * (1.005 + .01 * sin(12 * a) * q) * cos(a), rr_(a, 1) * (1.005 + .01 * sin(12 * a) * q) * sin(a), z(a, 1) - .085 * q + (q == 2) * .03 * abs(sin(12 * a))))
    me = bpy.data.meshes.new('s'); me.from_pydata(v, [], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(nr + 2) for i in range(n)]); o = bpy.data.objects.new('s', me); link(o); _degis(o, 'SOLIDIFY', thickness=.012, offset=0); me = o.data; bpy.data.objects.remove(o); k.add(me, None, F)
    k.cyl(.019, 2.42, (0, 0, 1.21), mat=AL, seg=8); k.lathe([(.03, 0), (.035, .03), (.012, .10), (0, .11)], 8, (0, 0, 2.30), mat=AL)
    for i in range(8): a = i * pi / 4; _dal(k, [(rr_(a, t) * cos(a), rr_(a, t) * sin(a), z(a, t) - .022) for t in (.03, .5, .99)], .007, AL, 3, 1, ucu=0); _dal(k, [(.02 * cos(a), .02 * sin(a), 1.82), (rr_(a, .45) * cos(a), rr_(a, .45) * sin(a), z(a, .45) - .02)], .006, AL, 3, 1, ucu=0)
    _cevir(k, 0, Matrix.Translation((0, 0, -.03)) @ Matrix.Rotation(.16, 4, 'Y') @ Matrix.Rotation(.10, 4, 'X')); _yumru(k, .20, lambda a, e: 1., (0, 0, 0), kum(), 2, (1.3, 1.2, .38), .5)
def sezlong(k):   # ahşap şezlong, x boyunca 1,95 m; baş yastığı -X
    W = ahsap('rough_wood', .9, '#c09a70', 1.1, 1.15); F = kumas('#c4bba4,#3f7f8a,#c4bba4', 'Y', 26., .1, .3, .5)
    for s in (-1, 1): _tah(k, (1.95, .045, .075), (0, s * .31, .30), 0, W); [_tah(k, (.05, .05, .30), (x, s * .285, .15), 2, W) for x in (-.72, .82)]; _tah(k, (.72, .035, .05), (-.60, s * .27, .50), 0, W, (0, .60, 0)); _tah(k, (.42, .03, .035), (-.68, s * .27, .40), 0, W, (0, -1.0, 0))
    for i in range(10): _tah(k, (.085, .60, .018), (-.22 + .118 * i, 0, .345), 1, W)
    for x in (-.72, .82): _tah(k, (.045, .60, .05), (x, 0, .18), 1, W)
    def mind(u, v):
        s = u * 1.95; x = .95 - s; b = max(0., -.22 - x) if x < -.22 else 0.; e = 1 - (2 * abs(v - .5)) ** 8; t = b / math.cos(.6) if b else 0; return (x if not b else -.22 - b * cos(.60), (v - .5) * .58, .385 + b * sin(.60) + .035 * e + .012 * sin(u * 34) * e)
    _duzle(k.grid(mind, 16, 4, F, thick=.05))
    _degis(k.box((.30, .46, .10), (-.80, 0, .83), (0, .6, 0), F, 0), 'SUBSURF', levels=2, render_levels=2)
def havlu(k):   # 1,8 x 0,9 kuma serili
    def f(u, v): x, y = (u - .5) * 1.8, (v - .5) * .9; h = .022 * sin(x * 5 + y * 3) + .016 * sin(y * 13 - x * 4) + .012 * sin(x * 17 + 2 * y); kv = max(0, u - .90) * 1.4 * max(0, v - .55); return (x - kv * .5 + .012 * sin(y * 9), y + .012 * sin(x * 8), .032 + h * .75 + kv)
    H = havlum(); _duzle(k.grid(f, 26, 12, H, thick=.018))
    for s in (0, 1): [_dal(k, [f(s, (i + .5) / 22), V_(f(s, (i + .5) / 22)) + V_(((s * 2 - 1) * .05, .006 * sin(i * 7), -.012))], [.007, .005], H, 3, 1, ucu=0) for i in range(22)]
@mat
def havlum():
    m = M('havlu'); x, y, z = _xyz(m)[:3]; f = m.noise(190, 2, .8); b = m.noise(2.5, 8, .7); a = m.math('ABSOLUTE', x); c = m.ramp(m.math('FRACT', m.math('DIVIDE', a, .92)), [(0, hx('#b9b2a0')), (.16, hx('#a8482f')), (.30, hx('#b9b2a0')), (.36, hx('#c0803a')), (.50, hx('#b9b2a0')), (.56, hx('#2f6a72')), (.80, hx('#b9b2a0')), (.85, hx('#2f6a72')), (.90, hx('#b9b2a0'))], 'CONSTANT'); c = m.hsv(c, .5, .9, _A(m, .55, _A(m, _T(m, f, .4), _T(m, b, .4)))); c = m.mix(c, hx('#c0a678'), _T(m, _leke(m, 3, .55, .75, 8), .6)); return m.done(_golge(m, c, .05, (.5, .45, .45)), 1., 0, m.bump(f, .9, .006), sheen=.4)
def kumdan_kale(k):   # 1,1 m
    r = random.Random(5); P = [('b', (0, 0, -.04), (.62, .56, .16))]
    for x, y, R, h in ((0, .05, .15, .52), (-.36, -.24, .105, .31), (.36, -.24, .105, .33), (-.34, .30, .10, .30), (.35, .30, .10, .29)):
        P.append(('s', (x, y, h / 2 + .05), (R, R, h / 2))); [P.append(('k', (x + R * .72 * cos(a), y + R * .72 * sin(a), h + .068), (.021, .021, .026), (0, 0, a))) for a in [j * 2 * pi / (7 if R > .12 else 5) for j in range(7 if R > .12 else 5)]]
    for (x, y), (a, b) in (((0, -.25), (.30, .035)), ((0, .30), (.30, .035)), ((-.35, .02), (.035, .24)), ((.36, .02), (.035, .24))): P.append(('k', (x, y, .14), (a, b, .11))); [P.append(('k', (x + (a - .06) * t * (a > b), y + (b - .06) * t * (b > a), .262), (.026, .026, .022))) for t in (-.5, 0, .5)]
    o = _kaynat(k, P, .0125, kum(), lambda p, n: (_f3(p, 9, 4, 3) - .5) * .032 + (_f3(p, 45, 2, 5) - .5) * .008 - .016 * smooth(.62, .8, _g3(p, 11, 8)), 1, 0.)
    _kes(o, lambda c: c[:, 2] < .004)
    if not k.hi: _indir(o, 2300)
    k.add([(-.042, -.302, .05), (.042, -.302, .05), (.042, -.302, .13), (0, -.302, .165), (-.042, -.302, .13)] + [(-.042, -.27, .05), (.042, -.27, .05), (.042, -.27, .13), (0, -.27, .165), (-.042, -.27, .13)], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)], ahsap('rough_wood', .4, '', 1, .7)); _uv(k.obs[-1], 2)
    _dal(k, [(0, .05, .55), (.004, .05, .84)], .006, ahsap('rough_wood', .3), 5, 1); k.grid(lambda u, v: (.004 + u * .15, .05 + .012 * sin(u * 8), .83 - .05 * u + (v - 1) * .10 * (1 - u * .85)), 6, 2, kumas('#a8382a', kir=.3), thick=.004)
    _koy(k, 'lambis_shell', _X((-.12, -.42, .125), (.5, .2, 2.2)))
def palmiye(k):   # hindistan cevizi, 7 m
    r = random.Random(17); G = [(0, 0, -.35), (.04, 0, .3), (.20, 0, 1.6), (.52, 0, 3.4), (.86, 0, 5.2), (1.02, 0, 6.5)]; sm = 12 if k.hi else 3; C, R = _egri(G, sm, [.34, .24, .155, .13, .115, .13]); _halka(k, C, R, 30 if k.hi else 9, palmgovde(), ucu=.3, wob=(lambda a, t: 1 + .035 * abs(sin(t * 105)) + .03 * sin(3 * a)) if k.hi else (lambda a, t: 1.02 + .03 * sin(3 * a)))
    T = V_((1.03, 0, 6.55)); Y = yapragi('#33441a', '#6f7e30', '#a8a058', 3., .45, '#8f7040', .8); K = yapragi('#5a4426', '#94784a', '#a89468', 3., .8, '#4a3820', .8); sap = mercan('#7a6a34', '#8f8a42', '#9a944c', 30., '#6a5a2a', .1, .1)
    _yumru(k, .20, lambda a, e: 1., T, K, 2, (1, 1, 1.25), .4)
    for i in range(14):
        kuru = i > 11; a = i * 2.39996 + r.uniform(-.2, .2); el = (1.25 - 1.55 * (i / 11) ** .8 + r.uniform(-.1, .1)) if not kuru else -1.1; L = r.uniform(2.7, 3.3) if not kuru else 2.0; dus = r.uniform(1.0, 1.45) if not kuru else .4; u = V_((cos(a), sin(a), 0)); g = r.random(); mt = K if kuru else Y
        ek = lambda t: el - dus * t; P = [T.copy()]; m = 10
        for j in range(m): P.append(P[-1] + (u * cos(ek((j + .5) / m)) + V_((0, 0, sin(ek((j + .5) / m))))) * L / m)
        at = lambda t: P[min(m - 1, int(t * m))].lerp(P[min(m - 1, int(t * m)) + 1], t * m - min(m - 1, int(t * m)))
        _dal(k, [P[0], P[3], P[6], P[10]], [.040, .028, .018, .006], sap if not kuru else K, 3, 1, ucu=0); n = 12
        for s in (-1, 1):
            for j in range(n):
                t = .13 + .86 * (j + r.uniform(0, .5)) / n; p = at(t); d = (at(min(1, t + .05)) - at(t - .05)).normalized(); y = V_((-sin(a), cos(a), 0)) * s; up = d.cross(y) * (1 if d.cross(y).z > 0 else -1); l = .98 * sin(pi * (.16 + .74 * t)) ** .7 * r.uniform(.85, 1.1) * (.6 if kuru else 1); b = .058 + .026 * sin(pi * t); e = (y * .86 + d * .55 + up * .10).normalized(); q = p + e * l * .5 + V_((0, 0, -.06 * l)); uc = p + e * l * .92 + V_((0, 0, -.42 * l)); N = up * .012; v = [p - d * b * .5, p - N * 1.5, p + d * b * .5, q - d * b, q - N * 2 - up * .02, q + d * b, uc]
                o = k.add(v, [(0, 1, 4, 3), (1, 2, 5, 4), (0, 3, 5, 2), (3, 4, 6), (4, 5, 6), (3, 6, 5)], mt); _boya(o, [.1, .1, .1, .5, .5, .5, 1.], (g + r.random() * .5) / 1.5, [.7, 0, .7, .8, 0, .8, .9])
    for i in range(5): a = i * 1.3; _yumru(k, .13, lambda a, e: 1 + .05 * cos(3 * a), T + V_((.24 * cos(a), .24 * sin(a), -.22 - .05 * (i % 2))), yapragi('#4a4a1c', '#8a8038', '#a08a4a', 2., .5), 1, (1, 1, 1.2), .1)
@mat
def palmgovde():
    m = M('palmgovde'); c, r, _, n = _foto(m, 'palm_tree_bark', .75, oran=2.); R, G, B = _kanal(m); b = m.noise(1.5, 7, .7); c = m.hsv(c, .5, .9, _A(m, .72, _T(m, b, .5))); return m.done(_golge(m, c, .15), r, 0, n)
def deniz_feneri(k):   # 16 m, kapısı -Y
    B = siva(bant=2.15, bas=.05); T = siva('#a39a88', 4.); D = pasli(); DK = boyali('#2a2c2c', .5, .4, .5); w = lambda a, z: 1.
    k.lathe([(2.75, -.3), (2.7, .55), (2.45, .62), (2.38, .70)], 28, mat=T); k.lathe([(2.05, .6), (1.98, 1.0), (1.72, 4.), (1.50, 7.5), (1.36, 10.6), (1.34, 11.3), (1.62, 11.62), (1.66, 11.75)], 28, mat=B); k.lathe([(1.4, 11.7), (2.0, 11.74), (2.02, 11.90), (1.3, 11.92)], 28, mat=T)
    n = 14
    for i in range(n): a = 2 * pi * i / n; k.cyl(.026, 1.02, (1.90 * cos(a), 1.90 * sin(a), 12.40), mat=DK, seg=5)
    for z in (12.4, 12.92): k.tube([(1.90 * cos(a), 1.90 * sin(a), z) for a in [2 * pi * i / 24 for i in range(24)]], .026, DK, 4, 1, closed=True)
    k.lathe([(1.12, 11.9), (1.12, 12.55), (1.18, 12.58), (1.18, 12.66), (1.0, 12.67)], 20, mat=boyali('#8f2c22', .5, .5, .4)); k.lathe([(1.0, 12.6), (1.0, 14.25)], 16, mat=glass('#33464a')); k.lathe([(0, 12.7), (.34, 12.75), (.46, 13.1), (.50, 13.4), (.46, 13.7), (.34, 14.1), (0, 14.15)], 12, mat=glow('#ffdf9a', 2.6))
    for i in range(8): a = 2 * pi * i / 8; _tah(k, (.07, .07, 1.62), (1.03 * cos(a), 1.03 * sin(a), 13.45), 2, DK, (0, 0, a))
    k.tube([(1.03 * cos(a), 1.03 * sin(a), 13.45) for a in [2 * pi * i / 16 for i in range(16)]], .03, DK, 4, 1, closed=True); k.lathe([(1.0, 14.22), (1.30, 14.22), (1.30, 14.32), (1.02, 14.62), (.66, 15.05), (.22, 15.32), (.15, 15.40), (.15, 15.5), (0, 15.56)], 20, mat=boyali('#8f2c22', .5, .6, .5)); k.ball(.12, (0, 0, 15.62), DK, sub=1); k.cyl(.018, .5, (0, 0, 15.85), mat=DK, seg=4)
    K = ahsap('rough_wood', 1.2, boya='#2f5a50', asin=.8); y = -2.0; k.box((1.35, .5, 2.45), (0, y + .12, 1.75), mat=T, bevel=.04); k.box((1.55, .62, .16), (0, y + .10, 3.02), mat=T, bevel=.03); [_tah(k, (.185, .05, 2.05), (-.37 + .185 * i, y - .15, 1.66), 2, K) for i in range(5)]; [_tah(k, (.94, .03, .13), (0, y - .185, z), 0, D) for z in (1.1, 2.2)]; [k.box((1.9 - .0 * i, .42, .2), (0, -2.55 - .36 * i, .52 - .2 * i), mat=T, bevel=.03) for i in range(3)]
    for z, a in ((5.0, -pi / 2), (8.4, -pi / 2), (6.6, -.2), (3.8, pi - .6)):
        R = float(np.interp(z, [1, 4, 7.5, 10.6], [1.98, 1.72, 1.5, 1.36])); i0 = len(k.obs); k.box((.72, .16, 1.05), (0, 0, 0), mat=T, bevel=.03); k.box((.48, .10, .80), (0, -.05, 0), mat=glass(), bevel=0); _tah(k, (.045, .05, .8), (0, -.10, 0), 2, K); _tah(k, (.48, .05, .045), (0, -.10, .05), 0, K); k.box((.84, .22, .09), (0, -.03, -.56), mat=T, bevel=.02); _cevir(k, i0, Matrix.Translation(((R - .02) * cos(a), (R - .02) * sin(a), z)) @ Matrix.Rotation(a + pi / 2, 4, 'Z'))
def samandira(k):   # su hattı z=0; tepe ışığı z~2,3
    S = boyali('#a8301e', .5, .5, .6, su=.05); D = boyali('#8f2a1c', .5, .5, .9); W = boyali('#c4bfae', .5, .6, .5)
    k.lathe([(0, -.55), (.52, -.55), (.66, -.40), (.68, .0), (.68, .20), (.60, .32), (.30, .36), (0, .36)], 20, mat=S); k.lathe([(.68, .055), (.725, .07), (.725, .15), (.68, .165)], 20, mat=boyali('#26241f', .8)); k.lathe([(.10, -1.1), (.12, -.5)], 8, mat=pasli())
    for i in range(4): a = pi / 4 + i * pi / 2; _dal(k, [(.46 * cos(a), .46 * sin(a), .33), (.17 * cos(a), .17 * sin(a), 1.85)], .026, D, 5, 1, ucu=0); b = a + pi / 2; [_dal(k, [(q * cos(a), q * sin(a), z), (q2 * cos(b), q2 * sin(b), z2)], .016, D, 4, 1, ucu=0) for q, z, q2, z2 in ((.37, .82, .37, .82), (.46, .36, .37, .82), (.26, 1.38, .26, 1.38), (.37, .82, .26, 1.38))]
    k.cyl(.23, .05, (0, 0, 1.87), mat=D, seg=12); k.lathe([(.10, 1.89), (.11, 1.98), (.13, 2.0)], 10, mat=pasli()); k.lathe([(.12, 1.99), (.125, 2.10), (.11, 2.22), (.06, 2.28), (0, 2.29)], 12, mat=glow('#ff5a3a', 3.)); [_tah(k, (.40, .012, .42), (.0, s * .20, 1.40), 0, W, (s * -.165, 0, 0)) for s in (-1, 1)]; k.tube([(.12 * cos(a) + .0, 0, .42 + .10 * sin(a)) for a in [i * pi / 5 for i in range(10)]], .02, pasli(), 5, 1, closed=True)
def kulube(k):   # plaj kabini; kapısı -Y, tepe 2,75
    r = random.Random(7); W, D_, H = 1.7, 1.7, 1.95; A = ahsap('rough_wood', 1.1, boya='#c9c3b2', asin=.75); B = ahsap('rough_wood', 1.1, boya='#3d7088', asin=.75); K = ahsap('rough_wood', 1.1, boya='#b0573a', asin=.7); G = ahsap('rough_wood', 1.3, '', .9, .9); cat = lambda x: H + .20 + (W / 2 - abs(x)) * .72; n = 10; w = W / n
    k.box((W - .06, D_ - .06, H - .02), (0, 0, .20 + H / 2), mat=G, bevel=0); _uv(k.obs[-1], 2)
    for i in range(n):
        x = -W / 2 + w * (i + .5); mt = A if i % 2 else B
        for y in (-D_ / 2, D_ / 2): z1 = cat(x) - .03; _tah(k, (w - .008, .03, z1 - .20), (x, y, (.20 + z1) / 2), 2, mt, tohum=i)
        for s in (-1, 1): _tah(k, (.03, w - .008, H), (s * W / 2, x, .20 + H / 2), 2, mt, tohum=i + 20)
    for s in (-1, 1):
        for i in range(5): t = (i + .5) / 5; x = s * (W / 2 + .14) * (1 - t); _tah(k, (.255, D_ + .36, .025), (x, 0, H + .23 + (W / 2 - abs(x)) * .72 + .02 * (1 - t)), 1, G, (0, s * .624 - s * .05, 0), tohum=i + 40)
        for y in (-1, 1): _tah(k, (1.30, .035, .12), (s * .50, y * (D_ / 2 + .19), H + .42 + .06), 0, K, (0, s * .624, 0))
    for x in (-W / 2, W / 2): [_tah(k, (.08, .08, H + .1), (x, y, .20 + H / 2), 2, K) for y in (-D_ / 2, D_ / 2)]
    y = -D_ / 2 - .03; [_tah(k, (.148, .03, 1.62), (-.296 + .148 * i, y, 1.06), 2, K, tohum=i + 60) for i in range(5)]; [_tah(k, (.72, .025, .09), (0, y - .025, z), 0, K) for z in (.5, 1.62)]; [_tah(k, (.07, .05, 1.74), (s * .41, y, 1.09), 2, A) for s in (-1, 1)]; _tah(k, (.90, .05, .08), (0, y, 1.93), 0, A); k.ball(.025, (.27, y - .045, 1.05), metal('#8a7a4a', .4), sub=1); k.box((.26, .02, .26), (0, y - .018, 1.38), mat=glass(), bevel=0)
    for i in range(6): _tah(k, (.31, D_ + .5, .04), (-.80 + .32 * i, -.18, .18), 1, G, tohum=i + 70)
    [_tah(k, (.12, .12, .22), (x, y, .07), 2, G) for x in (-.8, .8) for y in (-1.0, 0, .75)]; _tah(k, (.95, .28, .04), (0, -1.28, .09), 0, G)
    k.tube([(.655 + .155 * cos(a), -D_ / 2 - .065, 1.35 + .155 * sin(a)) for a in [i * pi / 8 for i in range(16)]], .042, boyali('#b5442c', .5, .5), 7, 1, closed=True)

# ---------------------------------------------------------------- yüzenlerin eşyası
def _halkam(R, r, n): return [(R * cos(a), R * sin(a), 0) for a in [2 * pi * i / n for i in range(n)]]
@mat
def karpuzm():   # karpuz desenli can simidi
    m = M('karpuzsimit'); x, y, z = _xyz(m)[:3]; q = m.math('SQRT', _A(m, _T(m, x, x), _T(m, y, y))); a = _aci(m, y, x); b = m.noise(3, 7, .68); c = m.ramp(q, [(0, hx('#b83232')), (.468, hx('#d8d4b4')), (.492, hx('#7d9a4a')), (.51, hx('#2f5a2c'))], 'CONSTANT'); st = _T(m, _r(m, _A(m, m.math('PINGPONG', _T(m, a, 18.), .5), _T(m, m.noise(14, 4), .25)), .34, .38), _r(m, q, .51, .512)); c = m.mix(c, hx('#7da352'), st)
    ad = m.math('PINGPONG', _T(m, a, 20.), .5); s = _T(m, _r(m, m.math('SQRT', _A(m, m.math('POWER', _T(m, m.math('SUBTRACT', .5, ad), .145), 2.), m.math('POWER', _T(m, m.math('SUBTRACT', q, .415), .55), 2.))), .015, .012), _r(m, m.math('ABSOLUTE', z), .05, .06)); c = m.mix(c, hx('#1c1410'), s); w = m.math('PINGPONG', _T(m, a, 3.), .5); d = _r(m, w, .008, .003)
    kr = m.noise(15, 4, .6, dist=1.2); c = m.mix(m.hsv(c, .5, .92, _A(m, .72, _T(m, b, .36))), hx('#d8d0c0'), _T(m, d, .3)); return m.done(_golge(m, c, .06, (.55, .45, .45)), _A(m, .24, _T(m, b, .18)), 0, m.bump(kr, .18, .012, m.bump(d, .5, .005)), coat=.35)
def simit_a(k): k.tube(_halkam(.4675, .1575, 24), .1575, karpuzm(), 12, 1, closed=True); k.cyl(.013, .03, (.30, 0, .105), (0, -.8, 0), boyali('#c9c4b4', .4), 7)
def simit_b(k):   # flamingo; başı +Y
    P = sisme('#d07a8c', 6.); k.tube(_halkam(.4675, .1575, 24), .1575, P, 12, 1, closed=True); N = sisme('#d07a8c', 1., eks='X'); _dal(k, [(0, .47, .06), (0, .64, .26), (0, .68, .44), (0, .59, .60), (0, .52, .74), (0, .56, .87), (0, .67, .90)], [.125, .105, .088, .080, .078, .088, .092], N, 9, 3, ucu=.75)
    _dal(k, [(0, .70, .90), (0, .80, .865), (0, .865, .79)], [.072, .050, .036], sisme('#cfc8b8', 1., eks='X'), 8, 2); _dal(k, [(0, .85, .81), (0, .875, .765), (0, .87, .70)], [.040, .034, .010], sisme('#1c1a1a', 1., eks='X'), 8, 2)
    for s in (-1, 1): k.ball(.016, (s * .080, .655, .925), boyali('#120e0c', .12, 0., coat=.5), (.5, 1, 1), 1); _yumru(k, .20, lambda a, e: 1., (0, 0, 0), P, 2, (.30, 1.25, .62), .08); k.obs[-1].data.transform(_X((s * .50, -.12, .17), (.18, s * .35, s * .12)))
    _yumru(k, .13, lambda a, e: 1., (0, -.58, .15), P, 2, (.9, .9, .7), .1)
def deniz_yatagi(k):   # 1,9 (x) x 0,8 (y): boyuna kanallar; yastık +X
    A, B_ = sisme('#2f7fa0', 5., 0., 'X'), sisme('#cfc9ba', 5., 0., 'X')
    for i in range(6): y = -.3325 + .133 * i; w = (lambda a, t: 1 + .05 * abs(sin(t * pi * 6)) - .03) if k.hi else None; _dal(k, [(-.93, y, 0), (-.80, y, 0), (-.45, y, 0), (0, y, 0), (.45, y, 0), (.80, y, 0), (.93, y, 0)], [.040, .066, .069, .069, .069, .066, .040], B_ if i % 2 else A, 10, 2, ucu=.4, wob=w)
    _dal(k, [(.74, -.38, .06), (.74, -.30, .07), (.74, 0, .075), (.74, .30, .07), (.74, .38, .06)], [.055, .10, .112, .10, .055], A, 10, 2, ucu=.4); k.cyl(.012, .03, (-.80, .2, .075), mat=boyali('#c9c4b4', .4), seg=6)
def plaj_topu(k):
    k.ball(.225, mat=sisme('#c4bfb2,#b5362a,#c4bfb2,#2a5f94,#c4bfb2,#c9962c', 6.), sub=3); [k.lathe([(.034, 0), (.032, .004), (0, .005)], 10, (0, 0, s * .2225), (0 if s > 0 else pi, 0, 0), sisme('#c4bfb2', 1.)) for s in (-1, 1)]
@mat
def biskuvi():
    m = M('biskuvi'); x, y, z = _xyz(m)[:3]; a = _aci(m, y, x); w = lambda s: m.math('PINGPONG', _A(m, _T(m, a, 8.), _T(m, z, 26. * s)), .5); h = m.math('MAXIMUM', _r(m, w(1), .13, .05), _r(m, w(-1), .13, .05)); n = m.noise(16, 7, .7); c = m.mix(hx('#8a5524'), hx('#c98f4c'), _A(m, _T(m, h, .55), _T(m, n, .5))); c = m.mix(c, hx('#5c3010'), _T(m, _leke(m, 9, .56, .74, 7), .6)); return m.done(_golge(m, c, .02), .8, 0, m.bump(h, .8, .006, m.bump(m.noise(120, 3), .4, .002)))
@mat
def dondurmam(col, cip=''):
    m = M('dondurma'); n = m.noise(11, 8, .75); f = m.noise(55, 5, .75); c = m.hsv(hx(col), .5, _A(m, .85, _T(m, n, .3)), _A(m, .72, _A(m, _T(m, n, .3), _T(m, f, .2))))
    if cip: c = m.mix(c, hx(cip), _T(m, _r(m, m.voro(95, rnd=1.), .30, .22), _leke(m, 40, .5, .54, 2)))
    return m.done(_golge(m, c, .02, (.65, .5, .45)), .42, 0, m.bump(f, .7, .005, m.bump(n, .7, .015)), sss=.15, coat=.15)
def dondurma(k):   # külah, 0,35 m
    k.lathe([(0, 0), (.008, .002), (.028, .10), (.047, .195), (.052, .200), (.052, .218), (.045, .218), (.02, .19)], 16, mat=biskuvi())
    def top(r, z, col, cip, t):
        o = k.yonta(r, lambda a, e: 1., (0, 0, 0), dondurmam(col, cip), 5 if k.hi else 3); P = _P(o); N = P / r; et = np.exp(-((N[:, 2] + .55) / .22) ** 2); a = np.arctan2(P[:, 1], P[:, 0]); P = P * (1 + .10 * (_f3(P, 30, 4, t) - .5) + et * (.13 + .07 * np.sin(5 * a + t) + .05 * np.sin(11 * a)))[:, None]; P[:, 2] = np.maximum(P[:, 2], -r * .72); _Pyaz(o, P + (0, 0, z)); _duzle(o)
    top(.058, .247, '#d8c49a', '#3a2412', 1); top(.050, .312, '#b56a72', '', 5)
    P = np.concatenate([_P(o) for o in k.obs]); [_Pyaz(o, _P(o) * (.35 / P[:, 2].max())) for o in k.obs]
@mat
def ekmek():
    m = M('ekmek'); R, G, B = _kanal(m); R = _T(m, R, _r(m, m.math('ABSOLUTE', m.normal('Z')), .75, .45)); f = m.noise(42, 6, .75); v = _r(m, m.voro(48), .05, .3); c = m.mix(hx('#b99a68'), hx('#e2d0a6'), f); c = m.mix(hx('#8f6c3c'), c, v); c = m.mix(c, m.mix(hx('#6a3a16'), hx('#a8692e'), m.noise(14, 6, .7)), _r(m, R, .4, .6)); return m.done(_golge(m, c, .015), .92, 0, m.bump(m.mix(v, 1., _r(m, R, .4, .6)), .5, .004, m.bump(f, .3, .004)))
def sandvic(k):   # üçgen sandviç, kesik yüzü -Y; taban z=0
    A = [(-.15, -.06), (.15, -.06), (.02, .11), (-.02, .11)]; E = ekmek(); r = random.Random(1)
    def kat(z, h, s, mt, dal=0., ek=(0, 0), kabuk=1):
        n = 40 if k.hi else 8; Q = []
        for i in range(4): p, q = V_(A[i]), V_(A[(i + 1) % 4]); Q += [p.lerp(q, j / n) for j in range(n)]
        N = len(Q); v = []; T = []
        for zz, t in ((0, .985), (.25, 1.), (.75, 1.), (1, .985)):
            for i, p in enumerate(Q): w = 1 + dal * (sin(i / n * 2 * pi * 2) * .6 + sin(i / n * 2 * pi * 3 + 1) * .4); v.append((p.x * s * t * w + ek[0], (p.y - .02) * s * t * w + .02 + ek[1], z + h * zz + dal * .10 * sin(i / n * 2 * pi * 3))); T.append(1. if i >= n and kabuk else 0.)
        o = k.add(v, [(a * N + i, a * N + (i + 1) % N, (a + 1) * N + (i + 1) % N, (a + 1) * N + i) for a in range(3) for i in range(N)] + [tuple(range(N))[::-1], tuple(3 * N + i for i in range(N))], mt); return _boya(o, T)
    kat(0, .030, 1, E); kat(.031, .007, 1.05, yapragi('#4a6a24', '#8aa84a', '#b9c47a', 6., .5), .10, (0, -.006), 0); kat(.040, .010, .98, boyali('#d9a23a', .45, .1), 0, (.004, -.004), 0); [k.cyl(.036, .010, (x, -.028, .056), mat=mercan('#8f2618', '#b53a24', '#c85a3a', 60., '#d8a060', .3, .1, .02, 0.), seg=12, bevel=0) for x in (-.085, -.005, .075)]; kat(.062, .007, 1.02, boyali('#c08a7a', .45, .1), .04, (0, -.004), 0); kat(.069, .005, 1.05, yapragi('#4a6a24', '#8aa84a', '#b9c47a', 6., .5), .12, (0, -.005), 0); kat(.074, .030, 1, E)
@mat
def karpuzic():
    m = M('karpuz'); x, y, z = _xyz(m)[:3]; zz = m.math('SUBTRACT', z, .175); q = m.math('SQRT', _A(m, _T(m, x, x), _T(m, zz, zz))); f = m.noise(45, 6, .75); b = m.noise(9, 6, .7); q2 = _A(m, q, _T(m, m.math('SUBTRACT', b, .5), .008)); c = m.mix(hx('#a82a22'), hx('#cf4a3a'), _A(m, _T(m, f, .6), _T(m, b, .4))); c = m.mix(c, hx('#d8a894'), _r(m, q2, .140, .150)); c = m.mix(c, hx('#c9cf9c'), _r(m, q2, .150, .156)); c = m.mix(c, hx('#7d9a4a'), _r(m, q2, .163, .168)); st = _r(m, _A(m, m.math('PINGPONG', _T(m, _aci(m, x, zz), 22.), .5), _T(m, m.noise(30, 5), .3)), .36, .44); k = _r(m, q, .1705, .1715); c = m.mix(c, m.mix(hx('#22421e'), hx('#5f8038'), st), k)
    return m.done(c, m.mix(.32, .45, k), 0, m.bump(f, .4, .003), sss=.1, coat=.2)
def karpuz(k):   # yarım ay dilim, yüzü ±Y, kabuğu altta
    n = 42 if k.hi else 18; H = [(-.175 * cos(pi * i / n), -.175 * sin(pi * i / n)) for i in range(n + 1)]; N = n + 1; v = [(x * s, y, .175 + z * s) for y, s in ((-.022, .985), (-.018, 1.), (.018, 1.), (.022, .985)) for x, z in H]; f = [(a * N + i, a * N + (i + 1) % N, (a + 1) * N + (i + 1) % N, (a + 1) * N + i) for a in range(3) for i in range(N)] + [tuple(range(N))[::-1], tuple(3 * N + i for i in range(N))]; k.add(v, f, karpuzic()); r = random.Random(3); S = boyali('#1c120c', .25, 0., coat=.4)
    for s in (-1, 1):
        for i in range(13): a = pi * (i + .5 + r.uniform(-.2, .2)) / 13; q = r.choice((.075, .10, .12)); k.ball(.0052, (-q * cos(a), s * .0222, .175 - q * sin(a)), S, (.8, .5, 1.5), 0, (0, r.uniform(-.6, .6), 0))

DENIZ_ESYA = dict(
    mercan_dal=(512, mercan_dal, 3300, .02), mercan_beyin=(512, mercan_beyin, 1200, .06), mercan_yelpaze=(512, mercan_yelpaze, 3400, .015), mercan_boru=(512, mercan_boru, 2000, .03), mercan_masa=(512, mercan_masa, 3200, .05), mercan_mantar=(512, mercan_mantar, 3750, .07), mercan_ates=(512, mercan_ates, 3300, .02), anemon=(512, anemon, 3400, .035), midye_dev=(512, midye_dev, 2600, .035), inci=(128, inci, 330, .01),
    yosun_uzun=(512, yosun_uzun, 1350, .08), yosun_ot=(256, yosun_ot, 750, .008), yosun_kirmizi=(256, yosun_kirmizi, 2400, .01),
    kaya_a=(512, kaya_a, 1800, .10), kaya_b=(512, kaya_b, 1800, .10), kaya_c=(512, kaya_c, 1800, .10), kaya_buyuk=(1024, kaya_buyuk, 3750, .22), kaya_kemer=(1024, kaya_kemer, 6000, .24),
    batik=(1024, batik, 13000, .06), sandik=(512, sandik, 3800, .02), altin=(128, altin_, 330, .01), capa=(512, capa, 1100, .03), amfora=(256, amfora, 900, .02),
    iskele=(1024, iskele, 2600, .03), kayik=(512, kayik, 3600, .03), yelkenli=(1024, yelkenli, 4000, .04), semsiye=(512, semsiye, 1500, .055), sezlong=(512, sezlong, 1500, .035), havlu=(256, havlu, 1900, .012), kumdan_kale=(512, kumdan_kale, 3000, .04), palmiye=(1024, palmiye, 3900, .03), deniz_feneri=(1024, deniz_feneri, 5000, .06), samandira=(512, samandira, 1500, .03), kulube=(512, kulube, 2300, .03),
    simit_a=(256, simit_a, 640, .02), simit_b=(256, simit_b, 1600, .02), deniz_yatagi=(256, deniz_yatagi, 1700, .02), plaj_topu=(256, plaj_topu, 700, .01), dondurma=(256, dondurma, 1900, .008), sandvic=(256, sandvic, 1300, .008), karpuz=(256, karpuz, 700, .005))
