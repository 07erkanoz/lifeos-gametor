"""Yakından bakılan eller: taktik eldiven ve kıvrımlı kol. karakterler.py tarifinde:
  'kollar': dict(yalniz='kol', giy=['ceket', 'eldiven'], yumusat={'ceket': 2, 'eldiven': 2}, islet={'ceket': kol_kivrim('#5d5c42'), 'eldiven': eldiven('#8b7452')}, ekle=el_techizat(), ucgen=13000, doku=2048)
islet fonksiyonu (nesne, yer): köşeleri gerçekten kabartır, 'ham' köşe rengini yazar (R avuç, G dikiş) ve malzemeyi kurar."""
import math, numpy as np
from mathutils import Vector, bvhtree
from lib import M, vnoise, fbm, smooth
from malzeme import hx, mat, plain, rubber
P4 = ('index', 'middle', 'ring', 'pinky')
def el(yer, s):
    """elin ekseni: bilek, parmak yönü F, başparmak yanı S, el sırtı N"""
    w = yer[f'hand_{s}']; F = (yer[f'middle_01_{s}'] - w).normalized(); S = yer[f'index_01_{s}'] - yer[f'pinky_01_{s}']; S = (S - F * S.dot(F)).normalized(); return w, F, S, (S.cross(F) if s == 'l' else F.cross(S)).normalized()
def _diz(o):
    me = o.data; n = len(me.vertices); c = np.empty(n * 3); me.vertices.foreach_get('co', c); v = np.empty(n * 3); me.vertices.foreach_get('normal', v); return c.reshape(-1, 3), v.reshape(-1, 3)
def _yaz(o, c, ham):
    me = o.data; me.vertices.foreach_set('co', c.ravel()); a = me.color_attributes.new('ham', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(c), 4), np.float32); q[:, :ham.shape[1]] = ham; a.data.foreach_set('color', q.ravel()); me.update()
def _agirlik(o, ad):
    g = {x.index: x.name for x in o.vertex_groups}; w = np.zeros(len(o.data.vertices))
    for v in o.data.vertices: w[v.index] = sum(x.weight for x in v.groups if g.get(x.group, '').startswith(ad))
    return w
def eldiven(sirt='#8b7452', avuc='#3b332a'):
    def f(o, yer):
        c, n = _diz(o); h = np.zeros(len(c)); ham = np.zeros((len(c), 3), np.float32)
        for s in 'lr':
            w, F, S, N = (np.array(x) for x in el(yer, s)); yan = (c[:, 0] * w[0]) > 0; q = c - w; d = n @ N; ham[yan, 0] = smooth(.12, -.12, d)[yan]
            dik = np.exp(-(d / .09) ** 2) * (q @ F > .02); ham[:, 1] = np.where(yan, dik, ham[:, 1]); h += np.where(yan, dik * .0005, 0)   # yan dikiş
            for p in (*P4, 'thumb'):   # boğum kıvrımları
                gw = _agirlik(o, p); J = [np.array(yer[f'{p}_0{i}_{s}']) for i in (1, 2, 3)]
                for i in (1, 2):
                    a = J[i] - J[i - 1]; a /= np.linalg.norm(a); t = (c - J[i]) @ a; yk = (np.linalg.norm(c - J[i], axis=1) < .022) & yan & (gw > .4)
                    h += np.where(yk, -.0009 * np.exp(-(t / .0016) ** 2) - .0006 * np.exp(-((t - .0048) / .0013) ** 2) - .0006 * np.exp(-((t + .0048) / .0013) ** 2), 0)
            t = q @ F; k = q @ S; h += np.where(yan & (t < .07), .0011 * (vnoise(k * 60 + 9, t * 190 + 2 * vnoise(k * 40, t * 40, 3), 5) - .5) * smooth(.07, .02, t), 0)   # el sırtında ve bilekte ince buruşma
        c = c + n * h[:, None]; gr = {x.index: x for x in o.vertex_groups}
        for s in 'lr':   # konç kolun içinde kalır: bilekten geriye doğru önkola sarılır, önkolla bükülür
            w, F, S, N = (np.array(x) for x in el(yer, s)); L = np.array(yer[f'lowerarm_{s}']); d = (w - L) / np.linalg.norm(w - L); t = (c - w) @ d; yan = c[:, 0] * w[0] > 0; u = c - w - t[:, None] * d; r = np.linalg.norm(u, axis=1) + 1e-9
            k = smooth(.012, -.012, t) * yan; hedef = np.minimum(r, .0265 + .002 * smooth(-.02, .01, t)); c = c - u * (k * (1 - hedef / r))[:, None]
            kol = o.vertex_groups.get(f'lowerarm_{s}') or o.vertex_groups.new(name=f'lowerarm_{s}')
            for i in np.nonzero(k > .05)[0]:
                i = int(i); v = [(x.group, x.weight) for x in o.data.vertices[i].groups]; q = float(k[i])
                for g_, a_ in v: gr[g_].add([i], a_ * (1 - q), 'REPLACE') if g_ in gr else None
                kol.add([i], q, 'ADD')
        _yaz(o, c, ham); _malz(o, sirt, avuc)
    return f
def _malz(o, sirt, avuc):
    m = M('eldiven'); x = m.n('ShaderNodeSeparateColor'); m.put(x.inputs[0], m.vcol('ham')); av, dk = x.outputs[0], x.outputs[1]; n = m.noise(55, 5, .7); ince = m.noise(1500, 2); g = m.voro(420, rnd=1); av = m.ramp(m.math('ADD', av, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), .15)), [(.42, 0.), (.52, 1.)])
    a = m.hsv(hx(sirt), .5, 1, m.math('ADD', .62, m.math('MULTIPLY', n, .72))); b = m.hsv(hx(avuc), .5, 1, m.math('ADD', .55, m.math('MULTIPLY', n, .9))); c = m.mix(a, b, av); c = m.mix(c, m.hsv(c, .5, 1, .42), m.math('MULTIPLY', dk, .75)); c = m.mix(c, m.hsv(c, .5, .8, .45), m.math('SUBTRACT', 1., m.ao(.006, 8)))
    b1 = m.bump(ince, .35, .0004); b1 = m.bump(m.math('MULTIPLY', g, av), .5, .0006, b1); o.data.materials.clear(); o.data.materials.append(m.done(c, m.mix(.92, .8, av), 0, b1))
def kamuflaj(a='#6b6748', b='#4a4a30', c='#8c8260', d='#2f2c20', boy=1.):
    m = M('kamuflaj'); n = [m.noise(s / boy, 2.5, .55, m.co((1, 1, 1.7 if i % 2 else .8), (0, 0, i * 1.3)), .6) for i, s in enumerate((13, 17, 21))]; x = m.mix(hx(a), hx(b), m.ramp(n[0], [(.5, 0.), (.515, 1.)])); x = m.mix(x, hx(c), m.ramp(n[1], [(.56, 0.), (.575, 1.)])); x = m.mix(x, hx(d), m.ramp(n[2], [(.62, 0.), (.63, 1.)])); return m, x
def kol_kivrim(renk=None, **kam):
    """ceket kolu: dirsekte ve bilekte toplanan kıvrımlar, manşet, yırtılmaz kumaş dokusu. renk verilmezse kamuflaj"""
    def f(o, yer):
        c, n = _diz(o); h = np.zeros(len(c)); ham = np.zeros((len(c), 3), np.float32)
        for s in 'lr':
            A, B, C = (np.array(yer[f'{k}_{s}']) for k in ('upperarm', 'lowerarm', 'hand')); yan = c[:, 0] * C[0] > 0
            for i, (p, q) in enumerate(((A, B), (B, C))):
                L = np.linalg.norm(q - p); d = (q - p) / L; v = c - p; t = v @ d; u = v - t[:, None] * d; e = np.cross(d, [0, 1., 0]); e /= np.linalg.norm(e); g = np.cross(d, e); an = np.arctan2(u @ e, u @ g); ic = yan & (t > -.02) & (t <= L + .02) & (np.linalg.norm(u, axis=1) < .11)
                top = np.maximum(np.exp(-((t - (L if i == 0 else 0)) / .075) ** 2), np.exp(-((t - L * .86) / .06) ** 2) * .8 if i else 0) * .75 + .35; x = np.cos(an) * 1.6; y = np.sin(an) * 1.6; z = t * 34 + 1.1 * np.sin(an + 1.2 * i) + 1.6 * fbm(x * 1.1 + 5, y * 1.1 + t * 9, 2, 3)
                r = smooth(.15, .95, 1 - np.sqrt((2 * vnoise(z, x * .8 + y * .5 + 7, 11 + i) - 1) ** 2 + .02)); k = (r - .4) * .0065 * top + (fbm(x * 1.5 + t * 22, y * 1.5 + t * 14, 2, 21) - .5) * .003; h += np.where(ic, k, 0); ham[:, 0] = np.where(ic, np.clip(r ** 2 * top, 0, 1), ham[:, 0])
                if i: mn = smooth(L - .062, L - .058, t); h += np.where(ic, mn * .0016 - .0022 * np.exp(-((t - L + .061) / .0022) ** 2), 0); ham[:, 1] = np.where(ic, np.exp(-((t - L + .052) / .0012) ** 2) + np.exp(-((t - L + .066) / .0012) ** 2), ham[:, 1])   # manşet
        _yaz(o, c + n * h[:, None], ham)
        if renk: m = M('kol'); x = m.hsv(hx(renk), .5, 1, m.math('ADD', .7, m.math('MULTIPLY', m.noise(30, 5, .7), .6)))
        else: m, x = kamuflaj(**kam)
        q = m.n('ShaderNodeSeparateColor'); m.put(q.inputs[0], m.vcol('ham')); x = m.hsv(x, .5, 1, m.math('ADD', .78, m.math('MULTIPLY', q.outputs[0], .5))); x = m.mix(x, m.hsv(x, .5, .9, .4), m.math('SUBTRACT', 1., m.ao(.02, 8))); x = m.mix(x, m.hsv(x, .5, 1, .5), m.math('MULTIPLY', q.outputs[1], .7)); x = m.mix(x, m.hsv(x, .5, .8, 1.5), m.math('MULTIPLY', m.noise(700, 2), .35))
        rip = [m.ramp(m.wave(31, 0, axis=a, detail=0), [(.93, 0.), (.99, 1.)]) for a in 'XZ']; b = m.bump(m.math('MAXIMUM', *rip), .3, .0004, m.bump(m.noise(900, 2), .4, .0005)); o.data.materials.clear(); o.data.materials.append(m.done(x, .93, 0, b))
    return f
@mat
def _tpu(col='#26251f'):
    m = M('tpu'); n = m.noise(90, 5, .7); return m.done(m.hsv(hx(col), .5, 1, m.math('ADD', .7, m.math('MULTIPLY', n, .7))), m.math('ADD', .48, m.math('MULTIPLY', n, .25)), 0, m.bump(m.noise(900, 2), .3, .0003))
def el_techizat(koruma='#26251f', sirt='#75613f'):
    """boğum koruması, parmak pedleri, el sırtı dolgusu; hepsi eldivenin yüzeyine ışınla oturur"""
    def f(k, yer, g):
        T, D = _tpu(koruma), _tpu(sirt); bag = {}
        def yama(fn, nu, nv, mt, kalin, kem): k.grid(fn, nu, nv, mt, thick=kalin); bag[len(k.obs) - 1] = kem
        for s in 'lr':
            w, F, S, N = el(yer, s); B = g.tum
            def yuz(p, d, pay, yed=.012):   # p'ye d yönünden bakınca ilk yüzey
                h = B.ray_cast(p + d * .05, -d, .08)[0]; return (h if h else p + d * yed) + d * pay
            K = [yer[f'{p}_01_{s}'] for p in P4]
            def bogum(u, v):
                x = u * 3.3 - .15; i = min(2, max(0, int(x))); a = x - i; p = K[i].lerp(K[i + 1], a) if 0 <= a <= 1 else K[i] + (K[i + 1] - K[i]) * a; t = abs(x - round(x)); e = min(u, 1 - u, v, 1 - v); tep = math.exp(-(t / .27) ** 2) * math.exp(-((v - .5) / .27) ** 2); return yuz(p + F * ((v - .5) * .03 - .001), N, .0004 + .0032 * min(1, e / .12) ** .5 + .0042 * tep)
            yama(bogum, 26, 9, T, .0016, f'hand_{s}')
            def dolgu(u, v):
                p = w + F * (.03 + v * .036) + S * ((u - .5) * (.046 + .012 * v) + .002); e = min(u, 1 - u, v, 1 - v); r = abs(math.sin(u * math.pi * 3)); return yuz(p, N, .0002 + .0026 * min(1, e / .1) ** .5 * (.35 + .65 * min(1, r * 2.2)))
            yama(dolgu, 18, 8, D, .0012, f'hand_{s}')
            for p in P4 + ('thumb',):
                J = [yer[f'{p}_0{i}_{s}'] for i in (1, 2, 3)]; J.append(J[2] + (J[2] - J[1]) * .8)
                for i in ((0, 1) if p != 'thumb' else (1,)):
                    a, b = J[i], J[i + 1]; d = (b - a).normalized(); M_ = N if p != 'thumb' else (N * .75 + S * .65); y = (M_ - d * M_.dot(d)).normalized(); z = d.cross(y); e0, e1 = (.34, .84) if i == 0 else (.2, .74); en = .0128 if p != 'pinky' else .0108
                    def ped(u, v, a=a, b=b, y=y, z=z, e0=e0, e1=e1, en=en): e = min(u, 1 - u, v, 1 - v); return yuz(a.lerp(b, e0 + (e1 - e0) * v) + z * ((u - .5) * en), y, .0002 + .0019 * min(1, e / .16) ** .5)
                    yama(ped, 5, 6, T, .001, f'{p}_0{i + 1}_{s}')
        return bag
    return f
