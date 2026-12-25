"""Alan fonksiyonundan yüzey: f(P)<0 içeri. Gürültüsüz sık ağ (yüzey ağı + Newton izdüşümü), alanla kesme, içeri gömme, derz.
Ağ = (V, N, T): nokta, normal, üçgen (numpy). Araç gövdesi gibi yumuşak ama keskin çizgili biçimler için."""
from lib import *

def egri(nok, yum=.05, n=4096):
    """noktalardan geçen yumuşak eğri (tek değişkenli tablo); yum: gauss yuvarlatma (m)"""
    p = np.array(sorted(nok), float); x, y = p[:, 0], p[:, 1]; h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]; pay = 4 * yum + .01; X = np.linspace(x[0] - pay, x[-1] + pay, n); i = np.clip(np.searchsorted(x, X) - 1, 0, len(h) - 1); t = (X - x[i]) / h[i]
    Y = (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]
    Y = np.where(X < x[0], y[0] + (X - x[0]) * m[0], np.where(X > x[-1], y[-1] + (X - x[-1]) * m[-1], Y))
    if yum:
        s = yum / (X[1] - X[0]); r = int(3 * s) + 1; g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); g /= g.sum()
        Z = np.concatenate([Y[0] + (np.arange(-r, 0)) * (Y[1] - Y[0]), Y, Y[-1] + np.arange(1, r + 1) * (Y[-1] - Y[-2])]); Y = np.convolve(Z, g, 'valid')
    e0, e1, dx = (Y[1] - Y[0]), (Y[-1] - Y[-2]), X[1] - X[0]
    return lambda q: np.interp(q, X, Y) + np.minimum(q - X[0], 0) * e0 / dx + np.maximum(q - X[-1], 0) * e1 / dx
def smax(*a, k=.03):
    r = a[0]
    for b in a[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * h * k / 6
    return r
def smin(*a, k=.03): return -smax(*[-x for x in a], k=k)
def kutu2(u, v, u0, u1, v0, v1, r=.02):
    """köşesi yuvarlak dikdörtgenin işaretli uzaklığı"""
    a = np.abs(u - (u0 + u1) / 2) - (u1 - u0) / 2 + r; b = np.abs(v - (v0 + v1) / 2) - (v1 - v0) / 2 + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
def cokgen(u, v, nok, r=0.):
    """çokgenin işaretli uzaklığı (saat yönü önemsiz); r: köşe yuvarlatma"""
    p = np.array(nok, float); n = len(p); al = sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n)); p = p if al > 0 else p[::-1]
    if r:   # kenarları r kadar içeri çek, sonra şişir
        q = []
        for i in range(n):
            a, b, c = p[i - 1], p[i], p[(i + 1) % n]; e, g = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b); ne, ng = np.array([-e[1], e[0]]), np.array([-g[1], g[0]]); q.append(b + (ne + ng) * r / max(.2, 1 + ne @ ng))
        p = np.array(q)
    d = np.full(np.shape(u), 1e9); w = np.zeros(np.shape(u), bool)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]; e = b - a; x, y = u - a[0], v - a[1]; t = np.clip((x * e[0] + y * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - t * e[0], y - t * e[1]))
        c = (a[1] <= v) != (b[1] <= v); w ^= c & (u < a[0] + (v - a[1]) * e[0] / (e[1] if e[1] else 1e-9))
    return np.where(w, -d, d) - r

def turev(f, P, h=.002):
    return np.stack([(f(P + e) - f(P - e)) / (2 * h) for e in np.eye(3) * h], 1)
def otur(f, P, adim=6, enc=.03):
    """noktaları f=0 yüzeyine indirir; (nokta, birim normal)"""
    for _ in range(adim): g = turev(f, P); d = f(P) / np.maximum((g * g).sum(1), .05); P = P - np.clip(d, -enc, enc)[:, None] * g
    g = turev(f, P, .003); return P, g / np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]
def ag_cikar(f, lo, hi, h):
    lo, hi = np.array(lo, float), np.array(hi, float); B = 8; nb = np.ceil((hi - lo) / h / B).astype(int); n = nb * B + 1
    c = np.stack(np.meshgrid(*[lo[a] + (np.arange(nb[a]) + .5) * B * h for a in range(3)], indexing='ij'), -1).reshape(-1, 3); fc = f(c); S = np.repeat(np.repeat(np.repeat(fc.reshape(nb), B, 0), B, 1), B, 2); S = np.pad(S, ((0, 1),) * 3, 'edge').astype(np.float32)
    ak = np.argwhere(np.abs(fc.reshape(nb)) < h * B * 1.9); o = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
    for i in range(0, len(ak), 1200): q = (ak[i:i + 1200, None] * B + o[None]).reshape(-1, 3); S[q[:, 0], q[:, 1], q[:, 2]] = f(lo + q * h)
    I = S < 0; k = np.zeros(n - 1, np.int8); KO = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    for a, b, c in KO: k += I[a:n[0] - 1 + a, b:n[1] - 1 + b, c:n[2] - 1 + c]
    H = np.argwhere((k > 0) & (k < 8)); no = np.full(n - 1, -1, np.int32); no[H[:, 0], H[:, 1], H[:, 2]] = np.arange(len(H)); T_ = np.zeros((len(H), 3)); W = np.zeros(len(H)); D = {q: S[H[:, 0] + q[0], H[:, 1] + q[1], H[:, 2] + q[2]] for q in KO}
    for p in KO:
        for a in range(3):
            if p[a]: continue
            q = list(p); q[a] = 1; x, y = D[p], D[tuple(q)]; m = (x < 0) != (y < 0); t = np.where(m, x / np.where(m, x - y, 1), 0); e = np.zeros(3); e[a] = 1; T_ += m[:, None] * (np.array(p) + t[:, None] * e); W += m
    V = lo + (H + T_ / W[:, None]) * h; Q = []
    for a in range(3):
        s = [slice(1, -1)] * 3; s[a] = slice(0, -1); r = list(s); r[a] = slice(1, None); x, y = I[tuple(s)], I[tuple(r)]; E = np.argwhere(x != y); ic = x[tuple(E.T)]; E = E + np.array([0 if b == a else 1 for b in range(3)]); b, c = (a + 1) % 3, (a + 2) % 3; eb, ec = np.eye(3, dtype=int)[b], np.eye(3, dtype=int)[c]
        g = np.stack([no[tuple((E - v).T)] for v in (0 * eb, eb, eb + ec, ec)], 1); g[~ic] = g[~ic][:, ::-1]; Q.append(g)
    Q = np.concatenate(Q); V, N = otur(f, V); T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); return V, N, T

def _yenile(V, N, T): u, i = np.unique(T, return_inverse=True); return V[u], N[u], i.reshape(-1, 3)
def birles(*ag):
    o = 0; R = ([], [], [])
    for V, N, T in ag: R[0].append(V); R[1].append(N); R[2].append(T + o); o += len(V)
    return tuple(np.concatenate(r) for r in R)
def kes(ag, s):
    """nokta başına s alanının sıfırından böler: (s<0 parçası, s>=0 parçası, kesim kenarları (A, B, normalA, normalB))"""
    V, N, T = ag; s = np.where(np.abs(s) < 1e-7, 1e-7, s); i = s < 0; c = i[T].sum(1); ic, di = [T[c == 3]], [T[c == 0]]; v0 = len(V); X = T[(c == 1) | (c == 2)]
    if not len(X): bos = np.zeros((0, 3)); return _yenile(V, N, ic[0]), _yenile(V, N, di[0]), (bos,) * 4
    tek = (i[X].sum(1) == 1); L = i[X] == tek[:, None]; j = L.argmax(1); r = np.arange(len(X)); a, b, d = X[r, j], X[r, (j + 1) % 3], X[r, (j + 2) % 3]
    ke = np.concatenate([np.stack([a, b], 1), np.stack([a, d], 1)]); ks = np.sort(ke, 1); u, inv = np.unique(ks, axis=0, return_inverse=True); inv = inv.reshape(-1); t = (s[u[:, 0]] / (s[u[:, 0]] - s[u[:, 1]]))[:, None]
    V = np.concatenate([V, V[u[:, 0]] * (1 - t) + V[u[:, 1]] * t]); M_ = N[u[:, 0]] * (1 - t) + N[u[:, 1]] * t; N = np.concatenate([N, M_ / np.maximum(np.linalg.norm(M_, axis=1), 1e-6)[:, None]]); p, q = v0 + inv[:len(X)], v0 + inv[len(X):]
    uc = np.stack([a, p, q], 1); dt = np.concatenate([np.stack([p, b, d], 1), np.stack([p, d, q], 1)]); t2 = np.concatenate([tek, tek]); ic += [uc[tek], dt[~t2]]; di += [uc[~tek], dt[t2]]
    A, B = np.where(tek, p, q), np.where(tek, q, p); return _yenile(V, N, np.concatenate(ic)), _yenile(V, N, np.concatenate(di)), (V[A], V[B], N[A], N[B])
def duvar(kn, d):
    """kesim kenarından içeri d kadar inen duvar"""
    A, B, na, nb = kn; n = len(A)
    if not n: return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)
    V = np.concatenate([A, B, B - nb * d, A - na * d]); w = np.cross(B - A, -na); w /= np.maximum(np.linalg.norm(w, axis=1), 1e-9)[:, None]; r = np.arange(n); return V, np.tile(w, (4, 1)), np.concatenate([np.stack([r, r + n, r + 2 * n], 1), np.stack([r, r + 2 * n, r + 3 * n], 1)])
def it(ag, d): return ag[0] - ag[1] * d, ag[1], ag[2]
def derz(ag, sf, w=.005, d=.014):
    """sf(V)=0 çizgisi boyunca w yarı genişlikte oluk açar: (kalan yüzey, oluk)"""
    ic, di, k1 = kes(ag, sf(ag[0]) - w)
    if not len(ic[2]): return di, None
    oz, hal, k2 = kes(ic, sf(ic[0]) + w); k2 = (k2[1], k2[0], k2[3], k2[2]); return birles(oz, di) if len(oz[2]) else di, birles(it(hal, d), duvar(k1, d), duvar(k2, d))
def nesne(k, ag, mat, ad='y', renk=None):
    """ağı Kit'e ekler; normaller olduğu gibi kalır. renk: nokta başına gri ton (öznitelik 'ton')"""
    V, N, T = ag
    if not len(T): return None
    me = bpy.data.meshes.new(ad); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(T) * 3); me.loops.foreach_set('vertex_index', T.astype(np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, len(T) * 3, 3, dtype=np.int32)); me.update(calc_edges=True); me.materials.append(mat); me.shade_smooth()
    if renk is not None: me.attributes.new('ton', 'FLOAT', 'POINT').data.foreach_set('value', renk.astype(np.float32))
    me.normals_split_custom_set_from_vertices(N.astype(np.float32)); o = bpy.data.objects.new(ad, me); link(o); k.obs.append(o); return o
def sadelestir(ag, ucgen, f, aci=.55):
    """sık ağı az üçgene indirir, noktaları yüzeye geri oturtur, köşe normallerini alandan alır; nesne döner (malzemesiz)"""
    V, N, T = ag; me = bpy.data.meshes.new('d'); me.from_pydata(V.tolist(), [], T.tolist()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=float(np.median(np.linalg.norm(V[T[:, 0]] - V[T[:, 1]], axis=1))) * .3); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('d', me); link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ucgen / len(T); m.use_collapse_triangulate = True; bm = bmesh.new(); bm.from_mesh(me); ker = [v.index for v in bm.verts if v.is_boundary]; bm.free(); vg = o.vertex_groups.new(name='k'); ker and vg.add(ker, 1., 'REPLACE'); m.vertex_group = 'k' if ker else ''; m.invert_vertex_group = True; select_only([o]); bpy.ops.object.modifier_apply(modifier='d')
    for _ in range(6):   # yüzeye oturt; yönü bozulan kıymık üçgenlerin en kısa kenarını kapat
        P = np.array([v.co[:] for v in me.vertices]); Q, N = otur(f, P, 3, .004); me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.update(); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ke = []
        for q in bm.faces:
            q.normal_update(); a = q.calc_area(); u = max(e.calc_length() for e in q.edges)
            if q.normal.dot(Vector(N[[v.index for v in q.verts]].mean(0))) < .35 or 2 * a / u < .0018:
                e = min(q.edges, key=lambda e: e.calc_length() + (9 if any(x.is_boundary for v in e.verts for x in v.link_edges) and not e.is_boundary else 0)); ke.append(e)
        if ke: bmesh.ops.collapse(bm, edges=list(set(ke))); bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 3]); bm.to_mesh(me); me.update()
        bm.free()
        if not ke: break
    P = np.array([v.co[:] for v in me.vertices]); N = otur(f, P, 0)[1]; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50)); me.update()
    L = len(me.loops); vi = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', vi); cn = np.empty(L * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); g = N[vi]; bm = bmesh.new(); bm.from_mesh(me); o['kenar'] = [v.index for v in bm.verts if v.is_boundary] or [-1]; bm.free(); o.vertex_groups.clear(); me.normals_split_custom_set(np.where(((g * cn).sum(1) > aci)[:, None], g, cn).tolist()); return o
def isin(f, p, d, en=6., adim=.01):
    """p'den d yönünde giden ışının yüzeye değdiği yer ve normali"""
    p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d); t = np.arange(0, en, adim); v = f(p + t[:, None] * d); i = np.argmax(v < 0)
    if v[i] >= 0: raise ValueError(f'ışın ıskaladı {p} {d}')
    a, b = t[max(0, i - 1)], t[i]
    for _ in range(18): m = (a + b) / 2; a, b = (a, m) if f((p + m * d)[None])[0] < 0 else (m, b)
    q = p + b * d; g = turev(f, q[None], .003)[0]; return q, g / np.linalg.norm(g)
