"""Hazır birinci şahıs seti (kollar + parçalı silah + klipler, tek GLB) -> motor biçimi. Blender gerekmez.
python3 -I elseti.py <iş klasörü> <ad>=<dosya.glb> ...
Kol ağı setler arasında aynıysa bir kez yazılır (el_kol); farklıysa sete özel olur (el_<ad>_kol). Silahın her düğümü ayrı parça kalır.
Çıktı: karakter/el_*.npz + png'ler (paketle bunları karakter gibi işler), elseti.json + elseti.bin (düğümler, klipler)."""
import sys, os, io, json, struct
import numpy as np
from PIL import Image
CIK = sys.argv[1]; HZ = 30; os.makedirs(CIK + '/karakter', exist_ok=True)
TUR = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1', 5122: '<i2', 5120: 'i1'}; BOY = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
class Glb:
    def __init__(s, f):
        d = open(f, 'rb').read()
        if d[:4] != b'glTF': sys.exit(f'{f}: GLB değil')
        n = struct.unpack('<I', d[12:16])[0]; s.j = json.loads(d[20:20 + n]); s.b = d[20 + n + 8:]; s.N = s.j['nodes']; s.ust = [-1] * len(s.N)
        for i, x in enumerate(s.N):
            for c in x.get('children', []): s.ust[c] = i
    def al(s, i):
        x = s.j['accessors'][i]; v = s.j['bufferViews'][x['bufferView']]; t = np.dtype(TUR[x['componentType']]); c = BOY[x['type']]; o = v.get('byteOffset', 0) + x.get('byteOffset', 0); ad = v.get('byteStride', 0)
        if ad and ad != t.itemsize * c: a = np.lib.stride_tricks.as_strided(np.frombuffer(s.b, 'u1')[o:].view(), (x['count'], t.itemsize * c), (ad, 1)).copy().view(t).reshape(-1, c)
        else: a = np.frombuffer(s.b, t, x['count'] * c, o).reshape(-1, c)
        return a.astype('f4') / np.iinfo(t).max if x.get('normalized') else a
    def resim(s, i, renk=None):
        if i is None: return None
        v = s.j['bufferViews'][s.j['images'][s.j['textures'][i]['source']]['bufferView']]; o = v.get('byteOffset', 0); return Image.open(io.BytesIO(s.b[o:o + v['byteLength']])).convert('RGB')
def doku(g, m, ad):   # albedo, normal, orm (r: örtme, g: pürüz, a: .5 + metal/2)
    M = g.j['materials'][m]; p = M.get('pbrMetallicRoughness', {}); ix = lambda q: q['index'] if q else None; r = g.resim(ix(p.get('baseColorTexture'))); n = g.resim(ix(M.get('normalTexture'))); o = g.resim(ix(p.get('metallicRoughnessTexture'))); ao = g.resim(ix(M.get('occlusionTexture')))
    k = p.get('baseColorFactor', [1, 1, 1, 1]); S = (r or n or o or Image.new('RGB', (64, 64))).size; r = r or Image.new('RGB', S, tuple(int(255 * v ** (1 / 2.2)) for v in k[:3])); n = n or Image.new('RGB', S, (128, 128, 255))
    o = np.asarray((o or Image.new('RGB', S, (255, 255, 255))).resize(S), np.float32) / 255; a = np.asarray(ao.resize(S), np.float32)[..., 0] / 255 if ao else np.ones(o.shape[:2], np.float32); R = o[..., 1] * p.get('roughnessFactor', 1); E = o[..., 2] * p.get('metallicFactor', 1)
    r.save(f'{CIK}/karakter/{ad}_albedo.png', compress_level=1); n.save(f'{CIK}/karakter/{ad}_normal.png', compress_level=1); Image.fromarray((np.dstack([a, R, E, .5 + E * .5]) * 255 + .5).astype('u1'), 'RGBA').save(f'{CIK}/karakter/{ad}_orm.png', compress_level=1)
yb = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)   # glTF -> Blender ekseni (paketleyici geri çevirir)
def topla(g, L):
    P, N_, U, I, J, W, k = [], [], [], [], [], [], 0
    for m, jo in L:
        for p in g.j['meshes'][m]['primitives']:
            a = p['attributes']; v = g.al(a['POSITION']); n = len(v); P.append(yb(v)); N_.append(yb(g.al(a['NORMAL']))); u = g.al(a['TEXCOORD_0']); U.append(np.stack([u[:, 0], 1 - u[:, 1]], 1)); I.append(g.al(p['indices']).astype('i4').ravel() + k if 'indices' in p else np.arange(n) + k); k += n
            if jo is None: J.append(g.al(a['JOINTS_0']).astype('i4')); W.append(g.al(a['WEIGHTS_0']))
            else: q = np.zeros((n, 4), 'i4'); q[:, 0] = jo; J.append(q); w = np.zeros((n, 4), 'f4'); w[:, 0] = 1; W.append(w)
    return dict(pos=np.concatenate(P), nrm=np.concatenate(N_), uv=np.concatenate(U), idx=np.concatenate(I), joint=np.concatenate(J), wt=np.concatenate(W), kemik=np.zeros((0, 3)), hiza=np.zeros((0, 4)))
def ornekle(T, V, yol, t):
    i = np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 1); j = np.minimum(i + 1, len(T) - 1); a = np.clip((t - T[i]) / np.maximum(T[j] - T[i], 1e-9), 0, 1)[:, None]; A, B = V[i], V[j]
    if yol == 'rotation': B = np.where((A * B).sum(1, keepdims=True) < 0, -B, B); o = A * (1 - a) + B * a; return o / np.linalg.norm(o, axis=1, keepdims=True)
    return A * (1 - a) + B * a
SET = {}; blob = b''; kollar = []
for s in sys.argv[2:]:
    ad, f = s.split('=', 1); g = Glb(f); N = g.N; sk = g.j['skins'][0]; kn = next(i for i, x in enumerate(N) if 'skin' in x)
    if len(sk['joints']) > 52: sys.exit(f'{ad}: kol iskeleti {len(sk["joints"])} kemik, en çok 52')
    K = topla(g, [(N[kn]['mesh'], None)]); esit = next((n for n, z in kollar if all(z[k].shape == K[k].shape and np.array_equal(z[k], K[k]) for k in ('pos', 'uv', 'idx', 'joint'))), None)
    if not esit: esit = 'el_kol' if not kollar else f'el_{ad}_kol'; kollar.append((esit, K)); np.savez(f'{CIK}/karakter/{esit}.npz', **K); json.dump(dict(el=1), open(f'{CIK}/karakter/{esit}.json', 'w')); doku(g, g.j['meshes'][N[kn]['mesh']]['primitives'][0]['material'], esit)
    PR = [i for i, x in enumerate(N) if 'mesh' in x and i != kn]
    if len(PR) > 52: sys.exit(f'{ad}: {len(PR)} parça, en çok 52')
    mt = {p['material'] for i in PR for p in g.j['meshes'][N[i]['mesh']]['primitives']}
    if len(mt) != 1: sys.exit(f'{ad}: silahın bütün parçaları tek malzeme kullanmalı ({len(mt)} var)')
    np.savez(f'{CIK}/karakter/el_{ad}.npz', **topla(g, [(N[i]['mesh'], k) for k, i in enumerate(PR)])); json.dump(dict(el=1), open(f'{CIK}/karakter/el_{ad}.json', 'w')); doku(g, mt.pop(), 'el_' + ad)
    kv = next((i for i in PR if N[i].get('name') == 'Casing'), None)
    if kv is not None: np.savez(f'{CIK}/karakter/el_{ad}_kovan.npz', **topla(g, [(N[kv]['mesh'], 0)])); json.dump(dict(el=1, doku='el_' + ad), open(f'{CIK}/karakter/el_{ad}_kovan.json', 'w'))   # yere düşen kovan ayrı ağ, dokusu silahınki
    ib = g.al(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)[:, :3].reshape(-1, 12); olay = {}
    yan = os.path.splitext(f)[0] + '.anim.json'
    if os.path.exists(yan): olay = {k: [[e['t'], e['name']] for e in c.get('events', [])] for k, c in json.load(open(yan)).get('clips', {}).items()}
    klip = {}
    for a in g.j.get('animations', []):
        sure = max(g.al(q['input']).max() for q in a['samplers']); n = max(2, int(round(sure * (60 if sure < .5 else HZ))) + 1); t = np.linspace(0, sure, n); iz = []
        for c in a['channels']:
            q = a['samplers'][c['sampler']]; y = c['target']['path']; i = c['target'].get('node')
            if y not in ('translation', 'rotation', 'scale'): continue
            V = g.al(q['output']).astype('f8'); V = V[1::3] if q.get('interpolation') == 'CUBICSPLINE' else V; v = ornekle(g.al(q['input']).ravel().astype('f8'), V, y, t); x = N[i]; ilk = np.array(x.get(y, dict(translation=[0, 0, 0], rotation=[0, 0, 0, 1], scale=[1, 1, 1])[y]))
            if np.abs(v - v[:1]).max() < 1e-5: v = v[:1]   # duran kanal tek değerdir; duruşla aynıysa hiç yazılmaz
            if len(v) == 1 and min(np.abs(v[0] - ilk).max(), np.abs(v[0] + ilk).max() if y == 'rotation' else 9) < 1e-5: continue
            k = {'translation': 0, 'rotation': 1, 'scale': 2}[y]; iz.append([i, k, len(blob), len(v)]); blob += np.round(v * [8192, 32767, 8192][k]).clip(-32767, 32767).astype('<i2').tobytes()
        klip[a['name']] = dict(n=n, sure=round(float(sure), 4), dongu=a['name'] in ('Idle', 'Sprint', 'Walk') or None, olay=olay.get(a['name'], []), iz=iz)
    SET[ad] = dict(kol=esit, kovan=f'el_{ad}_kovan' if kv is not None else None, parca=PR, eklem=sk['joints'], ters=np.round(ib, 6).tolist(), dugum=[dict(ad=x.get('name', str(i)), ust=g.ust[i], t=x.get('translation', [0, 0, 0]), r=x.get('rotation', [0, 0, 0, 1]), s=x.get('scale', [1, 1, 1])) for i, x in enumerate(N)], klip=klip)
    print('ELSETI', ad, 'kol', esit, 'parça', [N[i]['name'] for i in PR], 'klip', {k: v['sure'] for k, v in klip.items()})
open(CIK + '/elseti.bin', 'wb').write(blob); json.dump(SET, open(CIK + '/elseti.json', 'w'), separators=(',', ':')); print('klip', len(blob) >> 10, 'KB')
