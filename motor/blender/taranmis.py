"""Taranmış bitki -> oyun ağacı. Yüz binlerce üçgenlik tarama; gövdesi sadeleştirilmiş gerçek ağ, tacı da kendi dallarının fotoğrafını taşıyan kart kümeleri olur.
Kullanım: blender -b -P taranmis.py -- <ad>   (work/agac/<ad>.npz, _a.png yaprak atlası, _k.png kabuk)"""
import bpy, sys, os, numpy as np, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import yol
# ölçek, küme sayısı, gövde malzemesi, gövde üçgeni, yaprak renk çarpanı
TUR = {'tree_small_02': (1.5, 72, 'tree_small_02_trunk', 1500, (1, 1, 1)), 'jacaranda_tree': (.42, 72, 'jacaranda_tree_trunk', 1800, (1, 1, 1)), 'island_tree_01': (1.35, 72, 'island_tree_01', 1600, (1, 1, 1))}
N = 2048; KN = 14; KS = 10; BY = 512   # atlas: üst şerit dört 512'lik bütün ağaç, altta 14x10 küme gözü
def ac(ad):
    f = os.path.join(os.environ.get('GAMETOR_KAYNAK') or os.path.expanduser('~/.cache/gametor-kaynak'), 'polyhaven', ad + '_1k_blend', ad + '.blend')
    if not os.path.exists(f): sys.exit(f'{ad} inmemiş: gametor kaynak al {ad} --blend')
    bpy.ops.wm.open_mainfile(filepath=f, load_ui=False, use_scripts=False)
def oku(o):
    m = o.data; m.calc_loop_triangles(); n = len(m.loop_triangles); v = np.zeros(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = v @ M[:3, :3].T
    t = np.zeros(n * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); l = np.zeros(n * 3, np.int32); m.loop_triangles.foreach_get('loops', l); k = np.zeros(n, np.int32); m.loop_triangles.foreach_get('material_index', k); u = np.zeros(len(m.loops) * 2, np.float32); m.uv_layers.active.data.foreach_get('uv', u); return v, t.reshape(-1, 3), u.reshape(-1, 2)[l].reshape(-1, 3, 2), k, [x.name for x in m.materials]
def ada(t, n):   # bağlı parçalar: en küçük etiket yayılır
    e = np.arange(n)
    while 1:
        q = e[t].min(1); y = e.copy(); np.minimum.at(y, t.ravel(), np.repeat(q, 3)); y = y[y]
        if (y == e).all(): return e
        e = y
def kume(P, w, K, tur=22):
    r = np.random.RandomState(3); C = [P[r.randint(len(P))]]
    for _ in range(K - 1): d = np.min([((P - c) ** 2).sum(1) for c in C[-1:]] + ([d] if len(C) > 1 else []), 0); C.append(P[r.choice(len(P), p=d * w / (d * w).sum())])
    C = np.array(C)
    for _ in range(tur):
        s = np.concatenate([((p[:, None] - C[None]) ** 2).sum(-1).argmin(1) for p in np.array_split(P, 1 + len(P) // 20000)])
        for i in range(K):
            m = s == i
            if m.any(): C[i] = (P[m] * w[m, None]).sum(0) / w[m].sum()
    return s
def isik_malz(renk):   # her malzeme: kendi rengi x yakın kapanma, saydamlık dokudan
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        T = m.node_tree; I = [n for n in T.nodes if n.type == 'TEX_IMAGE' and n.image]; d = next((n for n in I if 'diff' in n.image.name), None); a = next((n for n in I if 'alpha' in n.image.name), None)
        if d is None: continue
        o = T.nodes.new('ShaderNodeOutputMaterial'); [setattr(n, 'is_active_output', False) for n in T.nodes if n.type == 'OUTPUT_MATERIAL']; o.is_active_output = True; em = T.nodes.new('ShaderNodeEmission'); ao = T.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 4; ao.inputs['Distance'].default_value = .13; k = T.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = .62; k.inputs[2].default_value = .38; T.links.new(ao.outputs['AO'], k.inputs[0])
        x = T.nodes.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; T.links.new(d.outputs['Color'], x.inputs[0]); T.links.new(k.outputs[0], x.inputs['Scale']); y = T.nodes.new('ShaderNodeVectorMath'); y.operation = 'MULTIPLY'; y.inputs[1].default_value = renk if a else (1, 1, 1); T.links.new(x.outputs[0], y.inputs[0]); T.links.new(y.outputs[0], em.inputs['Color']); s = em.outputs[0]
        if a: tr = T.nodes.new('ShaderNodeBsdfTransparent'); mx = T.nodes.new('ShaderNodeMixShader'); T.links.new(a.outputs['Color'], mx.inputs[0]); T.links.new(tr.outputs[0], mx.inputs[1]); T.links.new(s, mx.inputs[2]); s = mx.outputs[0]
        T.links.new(s, o.inputs['Surface'])
def nesne(P, U, k, mats):   # P: (n,3,3) üçgen köşeleri
    n = len(P); m = bpy.data.meshes.new('d'); m.vertices.add(n * 3); m.vertices.foreach_set('co', P.astype(np.float32).ravel()); m.loops.add(n * 3); m.loops.foreach_set('vertex_index', np.arange(n * 3, dtype=np.int32)); m.polygons.add(n); m.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype=np.int32)); [m.materials.append(bpy.data.materials[a]) for a in mats]; m.polygons.foreach_set('material_index', k.astype(np.int32)); m.uv_layers.new(name='UVMap').data.foreach_set('uv', U.astype(np.float32).ravel()); m.update(); o = bpy.data.objects.new('d', m); bpy.context.scene.collection.objects.link(o); return o
def ciz(f):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 40; S.cycles.use_denoising = False; S.cycles.use_adaptive_sampling = False; S.cycles.max_bounces = 0; S.cycles.transparent_max_bounces = 64; S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = N; S.render.resolution_percentage = 100; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0; S.view_settings.gamma = 1; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.use_nodes = False; S.render.threads_mode = 'FIXED'; S.render.threads = 4
    c = bpy.data.objects.new('k', bpy.data.cameras.new('k')); S.collection.objects.link(c); c.data.type = 'ORTHO'; c.data.ortho_scale = N / 146; c.location = (N / 292, N / 292, 50); c.data.clip_end = 100; S.camera = c; S.render.filepath = f; bpy.ops.render.render(write_still=True)
def pis(ad):
    t0 = time.time(); olc, K, gm, gt, renk = TUR[ad]; ac(ad); v, t, U, k, mat = oku(bpy.data.objects[ad + '_LOD1']); D = yol.WORK + '/agac'; os.makedirs(D, exist_ok=True); v = v * olc; gi = mat.index(gm); g = k == gi; z0 = v[t[g].ravel(), 2].min(); v[:, 2] -= z0; ta = t[g]; q = v[ta]; alt = q[..., 2].min(1) < .5; O = q[alt].reshape(-1, 3).mean(0); v[:, :2] -= O[:2]
    e = ada(t[~g], len(v)); T = t[~g]; UT = U[~g]; kt = k[~g]; P = v[T]; al = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) + 1e-9; id_, ix = np.unique(e[T[:, 0]], return_inverse=True); W = np.bincount(ix, al); M = np.stack([np.bincount(ix, al * P.mean(1)[:, i]) for i in range(3)], 1) / W[:, None]
    boyu = np.zeros(len(id_)); mx = np.full((len(id_), 3), -1e9); mn = -mx; [np.maximum.at(mx, ix, P[:, j]) or np.minimum.at(mn, ix, P[:, j]) for j in range(3)]; uz = np.linalg.norm(mx - mn, axis=1); buyuk = uz > .9 * np.ptp(v[T.ravel(), 2]) * .22   # uzun dallar üçgen üçgen, yapraklar bütün hâlinde bölünür
    B = buyuk[ix]; SP = np.concatenate([M[~buyuk], P[B].mean(1)]); SW = np.concatenate([W[~buyuk], al[B] * .3]); s = kume(SP, SW, K); sk = np.zeros(len(id_), int); sk[~buyuk] = s[:(~buyuk).sum()]; ku = sk[ix]; ku[B] = s[(~buyuk).sum():]; print('küme', len(id_), 'parça', round(time.time() - t0, 1), 'sn', flush=True)
    yp, yu, yk = [], [], []; kart = []   # kart: köşe (4,3), uv (4,2), normal, küme merkezi
    def yerlestir(Q, uq, kq, c, E, gx, gy, gs, pay=.03):   # Q üçgenleri E tabanında gözün içine
        L = (Q - c) @ E.T; lo = np.array([np.percentile(L[..., i], .2) for i in (0, 1)]); hi = np.array([np.percentile(L[..., i], 99.8) for i in (0, 1)]); m = (lo + hi) / 2; h = (hi - lo) / 2; r = (gs / 2 - pay) / h.max(); ic = (np.abs(L[..., :2] - m) <= h * 1.03).all((1, 2)); L = L[ic]; X = np.empty_like(L); X[..., 0] = (L[..., 0] - m[0]) * r + gx + gs / 2; X[..., 1] = (L[..., 1] - m[1]) * r + gy + gs / 2; X[..., 2] = L[..., 2] * r; yp.append(X); yu.append(uq[ic]); yk.append(kq[ic]); S = N / 146
        return np.array([c + (m[0] + a * h[0]) * E[0] + (m[1] + b * h[1]) * E[1] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), np.array([((gx + gs / 2 + a * h[0] * r) / S, (gy + gs / 2 + b * h[1] * r) / S) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    say = 0
    for i in range(K):
        m = ku == i
        if m.sum() < 30: continue
        Q = P[m]; w = al[m]; C = Q.mean(1); c = (C * w[:, None]).sum(0) / w.sum(); X = C - c; _, E = np.linalg.eigh((X * w[:, None]).T @ X / w.sum()); E = E.T[::-1]
        for b in ((0, 1), (0, 2)): A = np.array([E[b[0]], E[b[1]], np.cross(E[b[0]], E[b[1]])]); y, u = yerlestir(Q, UT[m], kt[m], c, A, say % KN, say // KN, 1.); say += 1; kart.append((y, u, A[2], c))
    uzak = []; c = np.array([0, 0, 0.]); S5 = 512 / 146
    for i, a in enumerate((0, np.pi / 3, 2 * np.pi / 3)):   # uzak hâl: gövdesiyle bütün ağaç, üç açı
        A = np.array([[np.cos(a), np.sin(a), 0], [0, 0, 1], [np.sin(a), -np.cos(a), 0]]); y, u = yerlestir(v[t], U, k, c, A, i * S5, 1536 / 146, S5, .06); uzak.append((y, u, A[2], c))
    o = [x for x in bpy.data.objects]; [bpy.data.objects.remove(x) for x in o]; isik_malz(renk); nesne(np.concatenate(yp), np.concatenate(yu), np.concatenate(yk), mat); print('çizim', say, 'göz', sum(map(len, yp)), 'üçgen', flush=True); ciz(f'{D}/{ad}_a.png')
    # gövde: aynı noktaları birleştir, sadeleştir
    gv, gi2 = np.unique(ta, return_inverse=True); m = bpy.data.meshes.new('g'); m.from_pydata(v[gv].tolist(), [], gi2.reshape(-1, 3).tolist()); m.uv_layers.new(name='UVMap').data.foreach_set('uv', U[g].ravel()); o = bpy.data.objects.new('g', m); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, gt / len(ta)); d.use_collapse_triangulate = True; x = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); x.calc_loop_triangles(); L = np.array([l for f in x.loop_triangles for l in f.loops]); vi = np.array([x.loops[l].vertex_index for l in L]); u = np.array([x.uv_layers[0].data[l].uv for l in L]); gp = np.array([w.co for w in x.vertices])[vi]; gn = np.array([w.normal for w in x.vertices])[vi]
    im = next(n.image for n in bpy.data.materials[gm].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and 'diff' in n.image.name and 'branch' not in n.image.name); im.scale(1024, 1024); im.filepath_raw = f'{D}/{ad}_k.png'; im.file_format = 'PNG'; im.save()
    # tam hâl (masaüstü, yakın): her yaprak kendi yerinde dört köşe; konum = A·uv + b en küçük karelerle bulunur
    ya = [i for i, a in enumerate(mat) if 'leaves' in a]; ym = np.isin(kt, ya); _, j = np.unique(ix[ym], return_inverse=True); n = j.max() + 1; X = P[ym].reshape(-1, 3); q = UT[ym].reshape(-1, 2); J = np.repeat(j, 3); say_ = np.bincount(J, minlength=n)[:, None]; or2 = lambda a: np.stack([np.bincount(J, a[:, i], n) for i in range(a.shape[1])], 1) / say_; um, xm = or2(q), or2(X); dq, dx = q - um[J], X - xm[J]
    S2 = np.zeros((n, 2, 2)); R2 = np.zeros((n, 3, 2)); [[S2.__setitem__((slice(None), a, b), np.bincount(J, dq[:, a] * dq[:, b], n)) for b in (0, 1)] for a in (0, 1)]; [[R2.__setitem__((slice(None), a, b), np.bincount(J, dx[:, a] * dq[:, b], n)) for b in (0, 1)] for a in (0, 1, 2)]; S2 += np.eye(2) * 1e-9; A2 = R2 @ np.linalg.inv(S2); lo = np.full((n, 2), 9.); hi = -lo; np.minimum.at(lo, J, q); np.maximum.at(hi, J, q); ku4 = np.stack([np.stack([lo[:, 0], lo[:, 1]], 1), np.stack([hi[:, 0], lo[:, 1]], 1), np.stack([hi[:, 0], hi[:, 1]], 1), np.stack([lo[:, 0], hi[:, 1]], 1)], 1); lp = xm[:, None] + np.einsum('nij,nkj->nki', A2, ku4 - um[:, None]); sag = np.abs(lp - xm[:, None]).max((1, 2)) < 1.2; print('yaprak', n, 'sağlam', sag.sum(), flush=True); lp, ku4 = lp[sag], ku4[sag]
    dm = ~np.isin(kt, ya); DP, DU = P[dm], UT[dm]; r = np.random.RandomState(5); lim = 90000
    if len(DP) > lim: b2 = al[dm]; e2 = ix[dm]; W2 = np.bincount(e2, b2, len(id_)); sira = np.argsort(-W2); top = np.cumsum(np.bincount(e2, minlength=len(id_))[sira]); tut = np.zeros(len(id_), bool); tut[sira[top < lim]] = 1; DP, DU = DP[tut[e2]], DU[tut[e2]]
    dn = np.cross(DP[:, 1] - DP[:, 0], DP[:, 2] - DP[:, 0]); dn /= np.linalg.norm(dn, axis=1, keepdims=True) + 1e-9
    yi = next(n for n in bpy.data.materials[mat[ya[0]]].node_tree.nodes if n.type == 'TEX_IMAGE' and 'diff' in n.image.name).image; ai = next(n for n in bpy.data.materials[mat[ya[0]]].node_tree.nodes if n.type == 'TEX_IMAGE' and 'alpha' in n.image.name).image; w, h = yi.size; px = np.zeros(w * h * 4, np.float32); yi.pixels.foreach_get(px); pa = np.zeros(ai.size[0] * ai.size[1] * 4, np.float32); ai.pixels.foreach_get(pa); px = px.reshape(h, w, 4); px[..., 3] = pa.reshape(h, w, 4)[..., 0]; y2 = bpy.data.images.new('y', w, h, alpha=True); y2.alpha_mode = 'STRAIGHT'; y2.pixels.foreach_set(px.ravel()); y2.filepath_raw = f'{D}/{ad}_y.png'; y2.file_format = 'PNG'; y2.save()
    f = lambda L, i: np.array([q[i] for q in L], np.float32); np.savez(f'{D}/{ad}.npz', lp=lp.astype(np.float32), lu=ku4.astype(np.float32), dp=DP.astype(np.float32), dn=dn.astype(np.float32), du=DU.astype(np.float32), kp=f(kart, 0), ku=f(kart, 1), kn=f(kart, 2), kc=f(kart, 3), up=f(uzak, 0), uu=f(uzak, 1), un=f(uzak, 2), gp=gp.astype(np.float32), gn=gn.astype(np.float32), gu=u.astype(np.float32)); print('AGAC', ad, 'kart', len(kart), 'gövde', len(gp) // 3, 'boy', round(float(v[:, 2].max()), 2), 'uv', u.min(0).round(2), u.max(0).round(2), round(time.time() - t0, 1), 'sn', flush=True)
def ot():   # çim öbekleri: 8 tutam, ikişer açıdan yan görünüş; 4x4 göz, 1024 piksel
    global N
    N = 1024; ad = 'grass_medium_01'; ac(ad); D = yol.WORK + '/agac'; os.makedirs(D, exist_ok=True); G = N / 146 / 4; yp, yu, yk, B = [], [], [], []; mat = None
    for i, n in enumerate(('large_a', 'large_b', 'large_c', 'mid_a', 'mid_b', 'mid_c', 'tall_a', 'tall_b')):
        v, t, U, k, mat = oku(bpy.data.objects[f'{ad}_geonodes_{n}_LOD0']); c = v[t].reshape(-1, 3).mean(0); c[2] = 0; P = v[t] - c; h = P[..., 2].max(); w = np.percentile(np.linalg.norm(P[..., :2], axis=-1), 98); r = (G - .08) / max(h, 2 * w); B.append([round(float(2 * w), 3), round(float(h), 3), round(float(G / r), 4)])
        for a in (0, 1): e = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]] if a == 0 else [[0, 1, 0], [0, 0, 1], [1, 0, 0]], float); L = P @ e.T * r; j = i * 2 + a; L[..., 0] += (j % 4 + .5) * G; L[..., 1] += (j // 4) * G + .03; yp.append(L); yu.append(U); yk.append(k)
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; isik_malz((1, 1, 1)); nesne(np.concatenate(yp), np.concatenate(yu), np.concatenate(yk), mat); ciz(f'{D}/ot_a.png'); import json; json.dump(B, open(f'{D}/ot.json', 'w')); print('AGAC ot', B, flush=True)
if __name__ == '__main__' and sys.argv[-1] == 'ot': ot()
elif __name__ == '__main__': pis(sys.argv[sys.argv.index('--') + 1])
