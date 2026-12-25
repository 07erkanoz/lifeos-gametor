"""Teçhizat yardımcıları: gövdenin yüzeyini ışınla ölçüp üstüne oturan yelek, kayış, cep, zırh kurar. Hangi boy/kilo olursa olsun gömülmez, havada durmaz.
karakterler.py içindeki ekle(k, yer, g): k parça kurucu (Kit), yer kemik konumları, g bu sınıf."""
import math, numpy as np
from mathutils import Vector, bvhtree, kdtree
KOL = ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'head')
class Govde:
    def __init__(s, obs, yer):
        s.yer = yer; V, F = [], []; s.ag = []; s.kd = kdtree.KDTree(sum(len(o.data.vertices) for o in obs)); i0 = 0
        for o in obs:
            ad = {g.index: g.name for g in o.vertex_groups}; b = []
            for v in o.data.vertices:
                w = {ad[g.group]: g.weight for g in v.groups if g.weight > .01 and g.group in ad}; s.ag.append(w); V.append(v.co.copy()); s.kd.insert(v.co, i0 + v.index); b.append(max(w, key=w.get).startswith(KOL) if w else True)
            F += [[i0 + i for i in p.vertices] for p in o.data.polygons if not any(b[i] for i in p.vertices)]; i0 += len(o.data.vertices)
        s.kd.balance(); s.b = bvhtree.BVHTree.FromPolygons(V, F); s.tum = bvhtree.BVHTree.FromPolygons(V, [[j + b for j in p.vertices] for o, b in zip(obs, np.cumsum([0] + [len(o.data.vertices) for o in obs[:-1]]).tolist()) for p in o.data.polygons])
    def eksen(s, z):   # verilen kotta omurganın yeri
        P = [s.yer[k] for k in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck')]; return Vector((0, float(np.interp(z, [p.z for p in P], [p.y for p in P])), z))
    def uzak(s, p, d, en=.34):   # p'den d yönünde en dıştaki yüzey uzaklığı
        t, r = 0., 0.
        while t < en:
            h = s.b.ray_cast(p + d * t, d, en - t)
            if h[0] is None: break
            t = (h[0] - p).length + .0005; r = t
        return r
    def nokta(s, a, z, pay=0.):   # a: 0 ön, pi arka, + sağ (x+)
        d = Vector((math.sin(a), math.cos(a), 0)); p = s.eksen(z); return p + d * (max(s.uzak(p, d), .08) + pay)
    def _yumusat(s, R, n=2, kapali=False):
        for _ in range(n):
            Q = np.pad(R, 1, mode='edge')
            if kapali: Q[1:-1, 0] = R[:, -2]; Q[1:-1, -1] = R[:, 1]
            R = np.maximum(R, (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 4)
        return R
    def _izgara(s, k, R, nokta, kalin, mat):   # ölçülen yarıçap tablosundan yüzey
        nv, nu = R.shape
        def f(u, v):
            x, y = u * (nu - 1), v * (nv - 1); i, j = min(int(x), nu - 2), min(int(y), nv - 2); a, b = x - i, y - j; r = (R[j, i] * (1 - a) + R[j, i + 1] * a) * (1 - b) + (R[j + 1, i] * (1 - a) + R[j + 1, i + 1] * a) * b; return nokta(u, v, r)
        k.grid(f, nu - 1, nv - 1, mat, thick=kalin)
    def kabuk(s, k, z0, z1, mat, a0=-math.pi, a1=math.pi, pay=.016, kalin=.02, nu=20, nv=8, dar=0.):
        """z0..z1 arasında gövdeyi saran parça; a0..a1 açı aralığı (varsayılan tam tur), dar: yukarı doğru daralma (radyan)"""
        def yon(u, v): m, h = (a0 + a1) / 2, (a1 - a0) / 2 - dar * v; a = m + h * (2 * u - 1); return Vector((math.sin(a), math.cos(a), 0))
        R = np.array([[max(s.uzak(s.eksen(z0 + (z1 - z0) * j / nv), yon(i / nu, j / nv)), .08) for i in range(nu + 1)] for j in range(nv + 1)]); R = s._yumusat(R, 3, a1 - a0 > 6.2) + pay
        s._izgara(k, R, lambda u, v, r: s.eksen(z0 + (z1 - z0) * v) + yon(u, v) * r, kalin, mat)
    def aski(s, k, x, z0, z1, mat, en=.05, pay=.014, kalin=.014, t0=.0, t1=math.pi):
        """omuzdan geçen kayış: x yanında, önde z0'dan arkada z1'e"""
        zc = min(z0, z1) - .02; n = 16; c = lambda e: s.eksen(zc) + Vector((x + e, 0, 0)); d = lambda t: Vector((0, math.cos(t), math.sin(t)))
        R = np.array([[max(s.uzak(c(e * en / 2), d(t0 + (t1 - t0) * j / n), .4), .06) for e in (-1, 0, 1)] for j in range(n + 1)]); R = s._yumusat(R, 3) + pay
        s._izgara(k, R, lambda u, v, r: c((u - .5) * en) + d(t0 + (t1 - t0) * v) * r, kalin, mat)
    def cep(s, k, a, z, boy, mat, pay=.024, kapak=None, bevel=.01):
        """yüzeye yapışık kutu; boy (en, derinlik, yükseklik)"""
        q = s.nokta(a, z, pay + boy[1] / 2); k.box(boy, q, (0, 0, -a), mat=mat, bevel=bevel)
        if kapak: d = Vector((math.sin(a), math.cos(a), 0)); k.box((boy[0] * 1.04, boy[1] * 1.12, boy[2] * .3), q + d * .002 + Vector((0, 0, boy[2] * .38)), (0, 0, -a), mat=kapak, bevel=.006)
        return q
    def agirlik(s, o, tek, tum=False):   # parçaya altındaki gövdenin ağırlığını ver; tek: parça bükülmesin
        co = [v.co for v in o.data.vertices]; G = {}
        def al(p):
            t = {}
            for _, i, d in s.kd.find_n(p, 4):
                for b, x in s.ag[i].items():
                    if tum or not b.startswith(KOL[1:]): t[b] = t.get(b, 0) + x / (d + .004)
            n = sum(t.values()) or 1; return {b: x / n for b, x in t.items()} or {'spine_03': 1.}
        sabit = al(sum(co, Vector()) / len(co)) if tek else None
        for i, p in enumerate(co):
            for b, x in (sabit or al(p)).items(): G.setdefault(b, []).append((i, x))
        for b, L in G.items():
            g = o.vertex_groups.new(name=b)
            for i, x in L: g.add([i], x, 'REPLACE')
