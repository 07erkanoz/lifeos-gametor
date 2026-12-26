"""Gerçek insanlar: Microsoft Rocketbox (MIT, 115 karakter, 417 hareket). Fotoğraf dokulu, iskeleti hazır; pişirme yok, dokular tek karoda birleşir.
  oyun.json "karakterler": ["Male_Adult_01", "Business_Female_02", ...]  →  gametor karakter    (kaynak ilk istekte ~/.cache/gametor-kaynak/rocketbox altına iner)
  hareketler: blender -b -P rocketbox.py -- hareket cikti_klasoru        (seçme: hareket/insan-klipler.json) → insan.json + insan.bin"""
import sys, os, json, math, subprocess, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np; from mathutils import Matrix, Quaternion, Vector; from kemik import *
ADRES = 'https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/'; YER = (os.environ.get('GAMETOR_KAYNAK') or os.path.expanduser('~/.cache/gametor-kaynak')) + '/rocketbox'
LISTE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rocketbox.json')))   # ad → klasör (115 karakter)
def al(yol, sart=True):
    f = f'{YER}/{yol}'
    if not os.path.exists(f):
        os.makedirs(os.path.dirname(f), exist_ok=True); r = subprocess.run(['curl', '-sfL', '--retry', '3', '-o', f + '.yarim', ADRES + yol]); 
        if r.returncode and not sart: return None
        r.returncode and sys.exit(f'indirilemedi ({r.returncode}): {yol}'); os.replace(f + '.yarim', f)
    return f
def klasor(ad): return f'Assets/Avatars/{LISTE[ad]}/{ad}'
def on_yon(rest):   # yüzün baktığı yön: iki ayağın ortalaması (tek ayak dışa dönük olduğu için bedeni çevirirdi)
    y = sum(((rest[f'ball_{s}'] - rest[f'foot_{s}']).normalized() for s in 'lr'), Vector((0, 0, 0))); return math.atan2(y.x, y.y)
def ac(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.fbx(filepath=f); arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.data.bones)); return arm, eslestir([b.name for b in arm.data.bones])
g = lambda v: np.array([v.x, v.z, -v.y])   # Blender → oyun ekseni
def karakter(ad, q, work, motor):
    arm, E = ac(al(f'{klasor(ad)}/Export/{ad}.fbx')); arm.animation_data_clear(); [setattr(b, 'matrix_basis', Matrix()) for b in arm.pose.bones]; W = arm.matrix_world; yer = {k: W @ arm.data.bones[v].head_local for k, v in E.items()}; Z = Matrix.Rotation(on_yon(yer), 4, 'Z'); yer = {k: Z @ v for k, v in yer.items()}
    o = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons)); ters = {v: k for k, v in E.items()}; ata = {}
    for b in arm.data.bones:   # yüz ve burulma kemiği en yakın tanınan atasına gider
        p = b
        while p and p.name not in ters: p = p.parent
        ata[b.name] = ters[p.name] if p else 'pelvis'
    me = o.data; no0 = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', no0); R3 = np.array((Z @ o.matrix_world).to_3x3().normalized()); no = no0.reshape(-1, 3) @ R3.T; M4 = np.array(Z @ o.matrix_world); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ M4[:3, :3].T + M4[:3, 3]
    kay = -np.array(((yer['foot_l'] + yer['foot_r']) / 2)[:]); kay[2] = -co[:, 2].min(); co += kay; yer = {k: v + Vector(kay) for k, v in yer.items()}
    me.calc_loop_triangles(); L = len(me.loops); vi = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', vi); uv = np.empty(L * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); kod = next(m.name for m in me.materials if 'body' in m.name).split('_body')[0]; sac = al(f'{klasor(ad)}/Textures/{kod}_opacity_color.tga', False); mal = [('govde' if 'body' in m.name else 'sac' if sac and 'opacity' in m.name else 'bas') for m in me.materials]; kare = dict(govde=(0, 0, 2 / 3, 1), bas=(2 / 3, .5, 1 / 3, .5), sac=(2 / 3, 0, 1 / 3, .5)); say = {}
    for p in me.polygons:   # tek karo 3:2 — gövde solda tam boy, baş sağ üstte, saç sağ altta
        I = list(p.loop_indices); k = mal[p.material_index]; t = uv[I]; uv[I] = (t - np.floor(t.mean(0))).clip(.001, .999) * kare[k][2:] + kare[k][:2]; say[k] = say.get(k, 0) + 1
    tr = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tr); ix = {x: ADLAR.index(x) for x in ADLAR}; J = np.zeros((len(me.vertices), 4), np.uint8); w_ = np.zeros((len(me.vertices), 4), np.float32); gn = [x.name for x in o.vertex_groups]
    for v in me.vertices:
        d = {}
        for x in v.groups:
            if x.weight > .001: k = ix[ata.get(gn[x.group], 'pelvis')]; d[k] = d.get(k, 0) + x.weight
        s = sorted(((x, k) for k, x in d.items()), reverse=True)[:4] or [(1., 0)]; t = sum(x for x, _ in s)
        for i, (x, k) in enumerate(s): J[v.index, i] = k; w_[v.index, i] = x / t
    no = no / (np.linalg.norm(no, axis=1)[:, None] + 1e-9); P = {k: g(v) for k, v in yer.items()}
    for k in ADLAR:
        if k not in P: P[k] = P[UST[k]]
    durus = json.load(open(motor + '/hareket/hareket.json'))['durus']; H = hizala(yonler({k: g(v) for k, v in yer.items()}), durus); D = work + '/karakter'; os.makedirs(D, exist_ok=True)
    np.savez_compressed(f'{D}/{ad}.npz', pos=co[vi].astype(np.float32), nrm=no.astype(np.float32), uv=uv, idx=tr.reshape(-1, 3), joint=J[vi], wt=w_[vi], kemik=np.stack([P[k] for k in ADLAR]).astype(np.float32), hiza=np.stack([H[k] for k in ADLAR]).astype(np.float32))
    # dokular: Blender görüntüleri (alttan üste), sRGB değerler olduğu gibi taşınır
    B = q.get('doku', 2048); y = B // 2; EN = B + y
    def oku(ne, y):
        i = bpy.data.images.load(al(f'{klasor(ad)}/Textures/{kod}_{ne}.tga')); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)
        for ax, n in ((0, h), (1, w)): a = a.repeat(y // n, ax) if n < y else a.reshape(*((y, n // y, w) if ax == 0 else (y, y, n // y)), 4).mean(1 if ax == 0 else 2) if n > y else a
        return a   # bazı dokular 512
    A = np.zeros((B, EN, 4), np.float32); N = np.zeros_like(A); O = np.zeros_like(A); A[..., 3] = 1; N[:] = (.5, .5, 1, 1); O[:] = (1, .8, 0, .5)
    for s, b, ne in ((np.s_[:, :B], B, 'body'), (np.s_[y:, B:], y, 'head')):
        A[s][..., :3] = oku(ne + '_color', b)[..., :3]; n = oku(ne + '_normal', b)[..., :3]; n[..., 0] = ((n[..., 0] - .5) * 1.5 + .5).clip(0, 1); N[s][..., :3] = n   # açılım yatayda 1,5 kat dar: teğet eğimi geri verilir
        sp = oku(ne + '_specular', b)[..., :3].mean(-1); O[s][..., 1] = np.clip((.86 if ne == 'body' else .66) - sp * 1.1, .2, 1)
    if 'sac' in mal: a = oku('opacity_color', y); s = np.s_[:y, B:]; A[s][..., :3] = a[..., :3]; O[s][..., 1] = .62; O[s][..., 3] = np.where(a[..., 3] > .42, .5, 0)
    def yaz(a, f): i = bpy.data.images.new('o', EN, B, alpha=True); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(a.reshape(-1)); i.filepath_raw = f; i.file_format = 'PNG'; i.save()
    for a, n in ((A, 'albedo'), (N, 'normal'), (O, 'orm')): yaz(a, f'{D}/{ad}_{n}.png')
    json.dump(dict(ucgen=len(tr) // 3, boy=float(co[:, 2].max()), doku=B, foto=1, stil='kadin' if 'Female' in ad else 'erkek', kaynak='Microsoft Rocketbox, MIT, (c) 2020 Microsoft'), open(f'{D}/{ad}.json', 'w')); print('BAKED', ad, 'üçgen', len(tr) // 3, 'boy', round(float(co[:, 2].max()), 2), say, 'kemik', len(E), flush=True)
KIVRIM = dict(index=(10, 20, 10), middle=(12, 26, 10), ring=(16, 26, 12), pinky=(18, 24, 12), thumb=(4, 8, 10))
def hareketler(cikti, ref='Male_Adult_01'):
    """Duruş, hareket dosyasından değil karakterden alınır: dosyadaki 'duruş' hareketin ilk karesidir."""
    SEC = json.load(open(cikti + '/insan-klipler.json')); DURUS = json.load(open(cikti + '/hareket.json'))['durus']; klip, veri, off = {}, [], 0; R = {}
    for cins, a in (('m', ref), ('f', 'Female_Adult_01')):
        arm, E = ac(al(f'{klasor(a)}/Export/{a}.fbx')); W = arm.matrix_world; rest = {k: (W @ arm.data.bones[v].matrix_local) for k, v in E.items()}; don = Quaternion((0, 0, 1), on_yon({k: m.translation for k, m in rest.items()})); R[cins] = ({k: m.to_quaternion() for k, m in rest.items()}, {k: Quaternion((q[3], q[0], -q[2], q[1])) for k, q in hizala(DURUS, yonler({k: g(don @ m.translation) for k, m in rest.items()})).items()}, don, rest['pelvis'].translation.copy(), rest['pelvis'].translation.z - min(rest[f'foot_{s}'].translation.z for s in 'lr'))
    for ad, q in SEC.items():
        rest, DZ, don, p0, hz = R[ad[0]]; arm, E = ac(al(f"Assets/Animations/all_animations_max_motextr_{q['tur']}/{ad}.max.fbx")); s = bpy.context.scene; W = arm.matrix_world; act = arm.animation_data.action; a, b = act.frame_range; HZ = q.get('hz', 30); n = max(2, int(round((b - a) / 30 * HZ)) + 1); K = np.zeros((n, len(ADLAR), 4), np.float32); P = np.zeros((n, 3), np.float32)
        for f in range(n):
            t = a + (b - a) * f / (n - 1); s.frame_set(int(t), subframe=t - int(t)); DQ = {}
            EK = {}   # kayıtta parmaklar düz: gevşek elin doğal kıvrımı boğumun kendi menteşe ekseninde (yerel z) eklenir; el işareti yapan kliplerde az
            for k in ADLAR:
                G_ = (W @ arm.pose.bones[E[k]].matrix).to_quaternion(); pr = k.split('_')[0]
                if pr in KIVRIM: u = EK.get(UST[k], Quaternion()); Y = u @ G_ @ Quaternion((0, 0, 1), math.radians(KIVRIM[pr][int(k[-3]) - 1] * q.get('kivrim', .45 if 'gestic' in ad or 'phone' in ad or 'wave' in ad else 1))); EK[k] = Y @ G_.inverted(); G_ = Y
                DQ[k] = don @ (G_ @ rest[k].inverted()) @ don.inverted() @ DZ[k]
            for i, k in enumerate(ADLAR): x = DQ[UST[k]].inverted() @ DQ[k] if UST[k] else DQ[k]; K[f, i] = (x.x, x.z, -x.y, x.w)
            v = don @ ((W @ arm.pose.bones[E['pelvis']].matrix).translation - p0); P[f] = (v.x, v.z, -v.y)
        yol = P[-1] - P[0]; hiz = float(np.hypot(yol[0], yol[2]) / ((b - a) / 30))
        if q['tur'] != 'static' and q.get('dongu', 1): u = np.arange(n)[:, None] / (n - 1); P[:, [0, 2]] -= (yol[[0, 2]] * u + P[:, [0, 2]][:1])   # yol çıkarılır, salınım kalır
        if q['tur'] != 'static' and q.get('dongu', 1):   # evre: her döngü sol ayağın topuk vuruşuyla başlar; yürüyüşler birbirine bacak ters düşmeden geçer
            yy = np.zeros((n - 1, 3))
            for f in range(n - 1): t = a + (b - a) * f / (n - 1); s.frame_set(int(t), subframe=t - int(t)); G_ = lambda k: don @ ((W @ arm.pose.bones[E[k]].matrix).translation); yy[f] = (G_('foot_l') - G_('pelvis'))[:]
            k0 = int(np.argmax(yy[:, 1])); K = np.concatenate([np.roll(K[:-1], -k0, 0), K[k0:k0 + 1]]); P = np.concatenate([np.roll(P[:-1], -k0, 0), P[k0:k0 + 1]])   # yüz +y: sol ayağın en önde olduğu kare
        for i in range(len(ADLAR)):
            for f in range(1, n):
                if (K[f, i] * K[f - 1, i]).sum() < 0: K[f, i] *= -1
        P = P / hz; b_ = np.clip(np.round(K * 32767), -32767, 32767).astype('<i2').tobytes() + np.clip(np.round(P * 8192), -32767, 32767).astype('<i2').tobytes(); b_ += b'\0' * (-len(b_) % 4)
        klip[ad] = dict(n=n, off=off, dongu=bool(q.get('dongu', 1)), hz=HZ, hiz=round(hiz / hz, 4)); veri.append(b_); off += len(b_); print('KLIP', ad, n, 'hız', round(hiz, 2), 'm/sn', 'yön', yol.round(2).tolist(), flush=True)
    open(cikti + '/insan.bin', 'wb').write(b''.join(veri)); json.dump(dict(klip=klip, kaynak='Microsoft Rocketbox, MIT, (c) 2020 Microsoft'), open(cikti + '/insan.json', 'w')); print('TOPLAM', len(klip), off >> 10, 'KB')
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]
    if A[0] == 'hareket': hareketler(A[1])
