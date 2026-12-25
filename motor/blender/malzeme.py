"""Malzeme ve biçim kitaplığı: taş, ahşap, boya, metal, seramik, kabuk, kumaş... Ön yön = +Y, yukarı = +Z."""
from lib import *

def hx(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

_m = {}
def mat(fn):
    def w(*a, **k):
        key = (fn.__name__, a, tuple(sorted(k.items())))
        try: ok = key in _m and _m[key].name is not None
        except ReferenceError: ok = False
        if not ok: _m[key] = fn(*a, **k)
        return _m[key]
    return w

def mossmask(m, lo=.45, hi=.75, nscale=2.2):
    nz = m.normal('Z'); n = m.noise(nscale, 5, .65); n2 = m.noise(nscale * 9, 3, .6)
    x = m.math('ADD', m.math('MULTIPLY', nz, .55), m.math('MULTIPLY', m.math('SUBTRACT', n, .5), 1.3))
    x = m.math('ADD', x, m.math('MULTIPLY', m.math('SUBTRACT', n2, .5), .5))
    return m.ramp(x, [(lo, 0.), (hi, 1.)])
def mosscol(m):
    f = m.noise(28, 4, .7); g = m.noise(1.7, 3)
    a = m.ramp(f, [(.25, hx('#1f2a08')), (.5, hx('#4d6312')), (.75, hx('#94a832'))])
    return m.mix(a, hx('#6f7f1a'), m.ramp(g, [(.4, 0.), (.7, .6)]))
def mossed(m, col, rough, bumpn, lo=.5, hi=.72, nscale=2.2):
    k = mossmask(m, lo, hi, nscale)
    c = m.mix(col, mosscol(m), k); r = m.mix(rough, .95, k)
    h = m.math('MULTIPLY', m.math('ADD', m.noise(45, 3, .7), m.math('MULTIPLY', m.voro(16), .8)), k)
    return c, r, m.bump(h, .9, .05, bumpn)

@mat
def stone(tone=0, moss=.5):
    m = M(f'tas{tone}{moss}')
    pal = [('#4c4a45', '#7d7a70', '#aaa595'), ('#4d3f33', '#806c58', '#b09c82'), ('#3a4145', '#66707a', '#98a3a8')][tone % 3]
    n = m.noise(1.6, 8, .62, dist=.6); f = m.noise(14, 6, .7); s = m.noise(60, 2, .6)
    c = m.ramp(n, [(.3, hx(pal[0])), (.52, hx(pal[1])), (.75, hx(pal[2]))])
    c = m.mix(c, m.ramp(f, [(.3, .25), (.7, .85)]), .4, 'OVERLAY')
    c = m.mix(c, hx('#d8d2c0'), m.ramp(s, [(.66, 0.), (.7, .55)]))
    lich = m.math('MULTIPLY', m.ramp(m.voro(3.1, vec=m.co((1, 1, 1))), [(.16, 1.), (.24, 0.)]), m.ramp(m.noise(22, 4, .7), [(.42, 0.), (.55, 1.)]))
    c = m.mix(c, hx('#a7ab7a' if tone != 1 else '#c08a3a'), m.math('MULTIPLY', lich, .7))
    b = m.bump(n, .7, .12); b = m.bump(f, .55, .035, b); b = m.bump(s, .3, .008, b)
    c, r, b = mossed(m, c, m.ramp(f, [(.3, .6), (.7, .9)]), b, .78 - moss * .5, .95 - moss * .5)
    return m.done(c, r, 0, b)
@mat
def wood(a='#b98a52', b='#7a4f28', axis='Y', scale=1., gloss=.62, moss=0., wear=True, paint=None):
    m = M('ahsap'); sc = {'X': (.18, 1, 1), 'Y': (1, .18, 1), 'Z': (1, 1, .18)}[axis]
    v = m.co(sc); isl = m.island()
    n = m.noise(7 * scale, 7, .62, v, .7); f = m.noise(42 * scale, 4, .7, m.co({'X': (.04, 1, 1), 'Y': (1, .04, 1), 'Z': (1, 1, .04)}[axis]))
    c = m.ramp(n, [(.28, hx(b)), (.62, hx(a))]); c = m.mix(c, hx(b), m.ramp(f, [(.5, 0.), (.68, .75)]))
    c = m.hsv(c, .5, .95, m.math('ADD', .72, m.math('MULTIPLY', isl, .5)))
    r = m.math('ADD', gloss - .1, m.math('MULTIPLY', f, .25)); 
    if paint:
        k = m.ramp(m.math('ADD', m.math('ADD', m.noise(5, 6, .7), m.math('MULTIPLY', f, .35)), m.math('MULTIPLY', m.edge(.04), .5)), [(.74, 1.), (.8, 0.)])
        pc = m.hsv(hx(paint), .5, 1, m.math('ADD', .75, m.math('MULTIPLY', m.noise(3, 4), .5))); c = m.mix(c, pc, k); r = m.mix(r, .55, k)
    elif wear: c = m.mix(c, hx('#e2c79a'), m.math('MULTIPLY', m.edge(.03), .45))
    c = m.mix(c, hx('#2c1c0e'), m.math('MULTIPLY', m.ramp(m.noise(1.3, 5, .7), [(.55, 0.), (.8, 1.)]), .55))
    bp = m.bump(f, .5, .02); bp = m.bump(n, .4, .03, bp)
    if moss: c, r, bp = mossed(m, c, r, bp, .8 - moss * .4, 1. - moss * .4)
    return m.done(c, r, 0, bp)
@mat
def paint(col='#c8432b', rough=.32, under='#8b8579', wear=1., metal_under=.6, dust=.6):
    m = M('boya'); big = m.noise(2.5, 6, .65); f = m.noise(24, 5, .7)
    c = m.hsv(hx(col), .5, m.math('ADD', .85, m.math('MULTIPLY', big, .3)), m.math('ADD', .72, m.math('MULTIPLY', big, .5)))
    e = m.math('ADD', m.math('MULTIPLY', m.edge(.035, .01, .12), .55 * wear), m.math('MULTIPLY', f, .75))
    k = m.ramp(e, [(.66, 0.), (.69, 1.)]); k2 = m.ramp(e, [(.61, 0.), (.63, 1.)])
    c = m.mix(c, hx('#e9dcc4'), m.math('MULTIPLY', k2, .8)); c = m.mix(c, hx(under), k)
    d = m.math('MULTIPLY', m.ramp(m.co_z(), [(.25, 1.), (.62, 0.)]) if hasattr(m, 'co_z') else .3, m.ramp(m.noise(6, 6, .7), [(.35, 0.), (.6, 1.)]))
    c = m.mix(c, hx('#8a6f4a'), m.math('MULTIPLY', d, dust))
    r = m.math('ADD', rough - .08, m.math('MULTIPLY', m.noise(9, 5, .7), .22)); r = m.mix(r, .5, k); r = m.mix(r, .9, d)
    h = m.math('SUBTRACT', 1., k2); b = m.bump(h, .5, .012); b = m.bump(m.noise(90, 2), .06, .01, b)
    return m.done(c, r, m.math('MULTIPLY', k, metal_under), b, coat=.15)
def _co_z(m):
    tc = m.n('ShaderNodeTexCoord'); x = m.n('ShaderNodeSeparateXYZ'); m.put(x.inputs[0], tc.outputs['Object']); return x.outputs['Z']
M.co_z = _co_z
@mat
def metal(col='#c9a24b', rough=.32, tarn='#4b3a1e', amt=.5):
    m = M('metal'); n = m.noise(6, 7, .7); f = m.noise(50, 3)
    k = m.ramp(n, [(.42, 0.), (.68, amt)])
    c = m.mix(hx(col), hx(tarn), k); r = m.math('ADD', rough, m.math('ADD', m.math('MULTIPLY', k, .4), m.math('MULTIPLY', f, .1)))
    return m.done(c, r, m.math('SUBTRACT', 1., m.math('MULTIPLY', k, .5)), m.bump(m.math('ADD', n, m.math('MULTIPLY', f, .2)), .15, .02))
@mat
def rubber():
    m = M('lastik'); n = m.noise(8, 6, .7)
    c = m.mix(hx('#1e1d1b'), hx('#6d5a41'), m.ramp(n, [(.45, 0.), (.72, .6)]))
    return m.done(c, m.math('ADD', .7, m.math('MULTIPLY', n, .3)), 0, m.bump(m.noise(60, 3), .2, .01))
@mat
def glass(tint='#14201f'):
    m = M('cam'); n = m.noise(5, 5, .7)
    return m.done(m.mix(hx(tint), hx('#5a5a48'), m.ramp(n, [(.5, 0.), (.85, .35)])), m.ramp(n, [(.4, .06), (.8, .3)]), 0, coat=.5)
@mat
def glow(col='#ffb650', e=2.2):
    m = M('isik'); n = m.noise(4, 3)
    return m.done(m.mix(hx(col), hx('#ff8a2a'), m.ramp(n, [(.35, 0.), (.8, .8)])), .3, 0, emit=e)
@mat
def paper(col='#e8dcc0', line=None, stripe=None):
    m = M('kagit'); n = m.noise(4, 7, .7); f = m.noise(110, 3, .8, m.co((1, .3, 1)))
    c = m.mix(hx(col), hx('#a98d5c'), m.ramp(n, [(.45, 0.), (.85, .7)])); c = m.mix(c, hx('#fff6e0'), m.math('MULTIPLY', m.ramp(f, [(.5, 0.), (.75, 1.)]), .3))
    c = m.mix(c, hx('#f3ead6'), m.math('MULTIPLY', m.edge(.03), .7))
    return m.done(c, .85, 0, m.bump(m.math('ADD', n, m.math('MULTIPLY', f, .3)), .3, .03))
@mat
def ceramic(col='#dfe4dc', band='#2f6f7c'):
    m = M('seramik'); z = m.co_z(); n = m.noise(2, 5)
    w = m.math('ADD', z, m.math('MULTIPLY', m.math('SUBTRACT', m.noise(5, 3), .5), .12))
    k = m.ramp(m.math('PINGPONG', m.math('MULTIPLY', w, .7), .5), [(.36, 0.), (.4, 1.)])
    c = m.mix(hx(col), hx(band), k)
    dots = m.ramp(m.voro(2.4, rnd=.35), [(.13, 1.), (.16, 0.)]); c = m.mix(c, hx('#c9553a'), m.math('MULTIPLY', dots, m.math('SUBTRACT', 1., k)))
    crack = m.ramp(m.voro(5, feature='DISTANCE_TO_EDGE'), [(.004, 1.), (.014, 0.)]); c = m.mix(c, hx('#7a6a50'), m.math('MULTIPLY', crack, .4))
    c = m.mix(c, hx('#8d5b3b'), m.ramp(m.math('ADD', m.math('MULTIPLY', m.edge(.05), .4), m.noise(9, 5, .7)), [(.72, 0.), (.75, 1.)]))
    c, r, b = mossed(m, c, m.math('ADD', .12, m.math('MULTIPLY', n, .2)), m.bump(n, .15, .06), .66, .8, 1.4)
    return m.done(c, r, 0, b, coat=.4)
@mat
def leather():
    m = M('deri'); n = m.noise(2.2, 7, .7); v = m.voro(16, feature='DISTANCE_TO_EDGE'); f = m.noise(30, 4, .7)
    c = m.ramp(n, [(.3, hx('#3b2010')), (.55, hx('#7a4522')), (.8, hx('#a86c3a'))]); c = m.mix(c, hx('#d0a673'), m.math('MULTIPLY', m.edge(.06), .6))
    cr = m.ramp(v, [(0., 0.), (.1, 1.)]); c = m.mix(m.hsv(c, .5, 1, .55), c, cr)
    c, r, b = mossed(m, c, m.math('ADD', .42, m.math('MULTIPLY', f, .3)), m.bump(cr, .35, .02, m.bump(n, .4, .08)), .7, .85, 1.5)
    return m.done(c, r, 0, b)
@mat
def bark(a='#6b5238', b='#2c2015', moss=.5, axis='Z'):
    m = M('kabuk'); sc = {'X': (.3, 1, 1), 'Y': (1, .3, 1), 'Z': (1, 1, .3)}[axis]; v = m.co(sc)
    e = m.voro(4.5, m.mixvec(v, .25), 'DISTANCE_TO_EDGE'); n = m.noise(9, 7, .7, v)
    h = m.math('ADD', m.ramp(e, [(0., 0.), (.25, 1.)]), m.math('MULTIPLY', n, .6))
    c = m.mix(hx(b), hx(a), m.ramp(h, [(.35, 0.), (1., 1.)])); c = m.mix(c, hx('#a59a82'), m.ramp(m.noise(3, 6, .7), [(.6, 0.), (.75, .6)]))
    c, r, bb = mossed(m, c, .85, m.bump(h, .9, .09), .8 - moss * .45, .98 - moss * .45)
    return m.done(c, r, 0, bb)
def _mixvec(m, v, amt):
    n = m.noise(3, 4, .6, v, color=True); a = m.n('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); m.put(a.inputs[0], n); a.inputs[1].default_value = (amt,) * 3; m.put(a.inputs[2], v); return a.outputs[0]
M.mixvec = _mixvec
@mat
def endgrain():
    m = M('halka'); v = m.mixvec(m.co(), .22); w = m.wave(3.2, 1.2, v, 4, 'Z', 'RINGS')
    c = m.mix(hx('#7a5530'), hx('#c79c62'), w); c = m.mix(c, hx('#3b2612'), m.ramp(m.noise(4, 6, .7), [(.5, 0.), (.8, .8)]))
    c, r, b = mossed(m, c, .8, m.bump(w, .4, .02), .74, .9, 1.2)
    return m.done(c, r, 0, b)
@mat
def mushcap(col='#a62a18', dots=True, z0=0.):
    m = M('sapka'); n = m.noise(2, 5)
    c = m.mix(hx(col), hx('#d9702c'), m.ramp(n, [(.4, 0.), (.8, .7)]))
    h = n
    if dots:
        k = m.ramp(m.math('ADD', m.voro(1.9, rnd=.8), m.math('MULTIPLY', m.noise(9, 4), .12)), [(.27, 1.), (.31, 0.)]); c = m.mix(c, hx('#efe3c8'), k); h = m.math('ADD', n, k)
    c = m.mix(c, hx('#3a2a14'), m.math('MULTIPLY', m.ramp(m.noise(7, 6, .75), [(.6, 0.), (.75, 1.)]), .5))
    return m.done(c, m.math('ADD', .25, m.math('MULTIPLY', n, .3)), 0, m.bump(h, .6, .05), sss=.1)
@mat
def mushstem(col='#e6d8b8'):
    m = M('sap'); f = m.noise(20, 5, .7, m.co((1, 1, .12))); n = m.noise(2, 5)
    c = m.mix(hx(col), hx('#a48a5c'), m.ramp(f, [(.45, 0.), (.75, .8)])); c = m.mix(c, hx('#6b5230'), m.ramp(n, [(.55, 0.), (.85, .7)]))
    c, r, b = mossed(m, c, .75, m.bump(f, .5, .04), .8, .95, 1.6)
    return m.done(c, r, 0, b, sss=.1)
@mat
def fabric(a='#5b7a6a', b='#d9c79c'):
    m = M('kumas'); w1 = m.wave(22, 0, axis='X', detail=0); w2 = m.wave(22, 0, axis='Y', detail=0); s = m.ramp(m.wave(1.5, 0, axis='X', detail=0), [(.6, 0.), (.65, 1.)])
    c = m.mix(hx(a), hx(b), s); h = m.math('ADD', w1, w2); c = m.mix(c, hx('#20180e'), m.math('MULTIPLY', m.ramp(m.noise(4, 6, .7), [(.5, 0.), (.9, 1.)]), .6))
    return m.done(c, .95, 0, m.bump(h, .4, .015), sheen=.3)
@mat
def kordura(col='#4a4b35'):   # sık dokuma naylon (yelek, çanta)
    m = M('kordura'); n = m.noise(9, 5, .7); f = m.noise(260, 2)
    return m.done(m.hsv(hx(col), .5, 1, m.math('ADD', .72, m.math('MULTIPLY', n, .55))), .86, 0, m.bump(f, .25, .002, m.bump(n, .2, .01)))
@mat
def foto(ad, boy=2., renk=None):
    """taranmış gerçek yüzey (gametor kaynak al <ad>); boy: dokunun kapladığı metre. Üç yönden giydirilir, açılım gerekmez."""
    import yol; m = M('foto_' + ad); co = m.co((1 / boy,) * 3)
    def d(k, renkli):
        f = os.path.join(yol.PROJE, 'blender', 'dokular', f'{ad}_{k}.jpg')
        if not os.path.exists(f): return None
        t = m.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'sRGB' if renkli else 'Non-Color'; t.projection = 'BOX'; t.projection_blend = .2; m.put(t.inputs[0], co); return t.outputs[0]
    c = d('renk', True)
    if c is None: raise SystemExit(f'{ad} dokusu yok: gametor kaynak al {ad}')
    if renk: x = m.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs['Factor'].default_value = 1.; m.put(x.inputs[6], c); m.put(x.inputs[7], hx(renk)); c = x.outputs[2]
    g = m.n('ShaderNodeRGBToBW'); m.put(g.inputs[0], c); r, me = .8, 0.; a = d('arm', False)
    if a is not None: q = m.n('ShaderNodeSeparateColor'); m.put(q.inputs[0], a); r, me = q.outputs[1], q.outputs[2]
    return m.done(c, r, me, m.bump(g.outputs[0], .45, .02))
@mat
def plain(col, rough=.5, metalv=0., nb=.2):
    m = M('duz'); n = m.noise(6, 6, .7)
    return m.done(m.hsv(hx(col), .5, 1, m.math('ADD', .7, m.math('MULTIPLY', n, .6))), rough, metalv, m.bump(n, nb, .02))
@mat
def honey():
    m = M('bal'); n = m.noise(3, 3); return m.done(m.mix(hx('#d98a12'), hx('#8a4306'), n), .1, 0, coat=.5)

def text(k, s, size, loc, rot, mt, depth=.02):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = depth; cu.resolution_u = 4 if k.hi else 1
    o = bpy.data.objects.new('t', cu); link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    me.materials.clear(); return k.add(me, None, mt, loc, rot)

def rr(hw, hh, n=16, e=4.):
    """yuvarlatılmış dikdörtgen kesit (süperelips)"""
    r = []
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n; c, s = math.cos(a), math.sin(a)
        r.append((math.copysign(abs(c) ** (2 / e), c) * hw, math.copysign(abs(s) ** (2 / e), s) * hh))
    return r
def loft(k, secs, mt, bevel=0, **kw):
    n = len(secs[0]); v = [p for s in secs for p in s]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(secs) - 1) for j in range(n)]
    f += [tuple(range(n))[::-1], tuple((len(secs) - 1) * n + j for j in range(n))]
    return k.add(v, f, mt, bevel=bevel, **kw)
