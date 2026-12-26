"""Ortak iskelet: 52 kemik. Her insan iskeletini (Unreal, Mixamo, Rigify, MakeHuman, Biped) adından tanır, eksik parmakları geçer.
Hareketler iskeletten bağımsız saklanır: her kemiğin duruş pozuna göre dönmesi. Bu yüzden bir hareket bütün karakterlerde çalışır."""
import re
PARMAK = ('index', 'middle', 'ring', 'pinky', 'thumb')
AGAC = [('pelvis', None), ('spine_01', 'pelvis'), ('spine_02', 'spine_01'), ('spine_03', 'spine_02'), ('neck', 'spine_03'), ('head', 'neck')]
for s in 'lr':
    AGAC += [(f'clavicle_{s}', 'spine_03'), (f'upperarm_{s}', f'clavicle_{s}'), (f'lowerarm_{s}', f'upperarm_{s}'), (f'hand_{s}', f'lowerarm_{s}')]
    for p in PARMAK: AGAC += [(f'{p}_0{i}_{s}', f'hand_{s}' if i == 1 else f'{p}_0{i - 1}_{s}') for i in (1, 2, 3)]
    AGAC += [(f'thigh_{s}', 'pelvis'), (f'calf_{s}', f'thigh_{s}'), (f'foot_{s}', f'calf_{s}'), (f'ball_{s}', f'foot_{s}')]
ADLAR = [a for a, _ in AGAC]; UST = {a: b for a, b in AGAC}
# çocuğa doğru yön: kolların ve bacakların duruş farkı (A pozu, T pozu) bununla giderilir
YON = {}
for s in 'lr':
    YON.update({f'upperarm_{s}': f'lowerarm_{s}', f'lowerarm_{s}': f'hand_{s}', f'thigh_{s}': f'calf_{s}', f'calf_{s}': f'foot_{s}'})
    for p in PARMAK: YON.update({f'{p}_01_{s}': f'{p}_02_{s}', f'{p}_02_{s}': f'{p}_03_{s}'})
def _yan(n):
    for d, s in (('left', 'l'), ('right', 'r')):
        if d in n: return n.replace(d, ''), s
    m = re.search(r'(^|[ ._\-:])([lr])($|[ ._\-:0-9])', n)
    if m: return n[:m.start(2)] + n[m.end(2):], m[2]
    return n, None
def eslestir(adlar):
    """{ortak ad: modeldeki kemik adı}"""
    o = {}; omur = []
    for ham in adlar:
        bp = re.match(r'^bip\d* ([lr]) finger(\d)(\d?)$', ham.lower())   # 3ds Max Biped: Finger0 başparmak, Finger1 işaret; ikinci hane boğum
        if bp: o.setdefault(f"{('thumb', 'index', 'middle', 'ring', 'pinky')[int(bp[2])]}_0{int(bp[3] or 0) + 1}_{bp[1]}", ham); continue
        n = re.sub(r'^(def|org|mixamorig\d*|bip\d*|b|valvebiped|armature)[\-_: .]+', '', ham.lower()); n, s = _yan(n); k = re.sub(r'[^a-z0-9]', '', n); r = re.search(r'0*(\d+)$', k); i = int(r[1]) if r else 0; b = re.sub(r'\d+$', '', k); ad = None
        if 'twist' in k or 'leaf' in k or 'end' == k[-3:] or 'ik' == k[:2] or 'metacarpal' in k or 'palm' in k: continue
        if s:
            for p in PARMAK:
                if p in b or (p == 'pinky' and 'little' in b):
                    bol = {'proximal': 1, 'intermediate': 2, 'distal': 3, 'metacarpal': 0}; j = next((v for q, v in bol.items() if q in b), i); ad = f'{p}_0{j}_{s}' if 1 <= j <= 3 else None; break
            else:
                for q, v in (('clavicle', 'clavicle'), ('shoulder', 'clavicle'), ('forearm', 'lowerarm'), ('lowerarm', 'lowerarm'), ('upperarm', 'upperarm'), ('uparm', 'upperarm'), ('hand', 'hand'), ('wrist', 'hand'), ('thigh', 'thigh'), ('upleg', 'thigh'), ('upperleg', 'thigh'), ('shin', 'calf'), ('calf', 'calf'), ('lowerleg', 'calf'), ('foot', 'foot'), ('ankle', 'foot'), ('toe', 'ball'), ('ball', 'ball'), ('arm', 'upperarm'), ('leg', 'calf')):
                    if q in b: ad = f'{v}_{s}'; break
        elif b in ('pelvis', 'hips', 'hip'): ad = 'pelvis'
        elif 'neck' in b: ad = 'neck'
        elif b == 'head': ad = 'head'
        elif 'spine' in b or 'chest' in b: omur.append((i + (10 if 'chest' in b else 0) + (5 if 'upper' in b else 0), ham))
        if ad and ad not in o: o[ad] = ham
    omur = [h for _, h in sorted(omur)]
    if omur:   # omur sayısı farklıysa alt, orta ve üst seçilir
        sec = omur if len(omur) <= 3 else [omur[0], omur[len(omur) // 2], omur[-1]]
        for k, h in zip(('spine_01', 'spine_02', 'spine_03') if len(sec) == 3 else ('spine_01', 'spine_03') if len(sec) == 2 else ('spine_02',), sec): o[k] = h
    return o
# ---- duruş hizalama (oyun ekseni, dörtlük xyzw)
import numpy as np
def qm(a, b): return np.array([a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]])
def qr(q, v): t = 2 * np.cross(q[:3], v); return v + q[3] * t + np.cross(q[:3], t)
def _en_kisa(a, b):
    c = np.cross(a, b); w = 1 + float(a @ b); q = np.array([1., 0, 0, 0]) if w < 1e-6 else np.array([*c, w]); return q / np.linalg.norm(q)
def _cerceve(a, y):   # a: ana yön, y: yan yön -> dönme matrisi
    a = a / np.linalg.norm(a); n = np.cross(a, y); n /= np.linalg.norm(n); return np.stack([a, n, np.cross(a, n)], 1)
def _mq(R):
    w = np.sqrt(max(0., 1 + np.trace(R))) / 2
    if w > 1e-4: return np.array([(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w])
    i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(max(1e-9, 1 + R[i, i] - R[j, j] - R[k, k])) * 2; q = np.zeros(4); q[i] = s / 4; q[j] = (R[j, i] + R[i, j]) / s; q[k] = (R[k, i] + R[i, k]) / s; q[3] = (R[k, j] - R[j, k]) / s; return q
def yonler(yer):
    """{ortak ad: konum} -> duruş yönleri"""
    o = {}
    for a, b in YON.items():
        if a in yer and b in yer: v = yer[b] - yer[a]; o[a] = (v / np.linalg.norm(v)).tolist()
    for s in 'lr':
        k = [f'hand_{s}', f'middle_01_{s}', f'index_01_{s}', f'pinky_01_{s}']
        if all(q in yer for q in k): o[k[0]] = [(yer[k[1]] - yer[k[0]]).tolist(), (yer[k[2]] - yer[k[3]]).tolist()]
    return o
def hizala(kendi, hedef):
    """kendi duruşunu hedef duruşa götüren kemik dönmeleri"""
    A = {}
    for ad, ust in AGAC:
        q = A[ust] if ust and (ad in YON or ad.startswith(('hand', *PARMAK, ))) else np.array([0., 0, 0, 1])
        if ad in kendi and ad in hedef:
            if ad.startswith('hand'): F = lambda d: _cerceve(np.array(d[0]), np.array(d[1])); q = _mq(F(hedef[ad]) @ F(kendi[ad]).T)
            elif not (ad.split('_')[0] in ('upperarm', 'thigh')): q = qm(_en_kisa(qr(q, np.array(kendi[ad])), np.array(hedef[ad])), q)
            else: q = _en_kisa(np.array(kendi[ad]), np.array(hedef[ad]))
        A[ad] = q
    return A
