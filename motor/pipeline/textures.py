#!/usr/bin/env python3
"""Doku dönüştürme: atlas birleştirme, mip üretimi, ASTC / ETC2 / BC7 / WebP kodlama, prob ön süzme, geometri ham dökümü.
Kullanım: textures.py [shared] [harita...] [--fmt astc,etc2,bc7,webp] [-j N]"""
import sys, os, json, struct, subprocess, tempfile, shutil, math
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/blender')
import yol; from yol import WORK, OUT, ARAC, HARITALAR, bul
ASTC = ARAC + '/dl_astc/bin/astcenc-avx2'; ETC = ARAC + '/dl_etcpak/build/etcpak'
args = sys.argv[1:]; J = int(args[args.index('-j') + 1]) if '-j' in args else 4; FMT = (args[args.index('--fmt') + 1] if '--fmt' in args else 'astc,etc2,bc7,webp').split(','); what = [a for a in args if a in ['shared', 'zemin', 'karakter', 'agac', 'cephe'] + HARITALAR] or (['karakter'] if yol.OYUN.get('karakterler') else []) + (['agac'] if yol.OYUN.get('agaclar') else []) + (['cephe'] if yol.OYUN.get('cepheler') else []) + ['shared'] + HARITALAR
os.makedirs(OUT, exist_ok=True); os.makedirs(WORK + '/geo', exist_ok=True)
s2l = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); l2s = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-9), 1 / 2.4) - .055)
def doldur(z):
    """Taş, tabla gibi nesnelerin altında kalan arazi ışığı sıfırdır; çevresinde biten otlar oradan örneklenip simsiyah olmasın diye komşudan doldurulur."""
    a = z['amb'].astype(np.float32); m = (a.mean(-1) > .06).astype(np.float32)[..., None]; L = [(a * m, m)]
    while L[-1][0].shape[0] > 4: c, w = L[-1]; n = c.shape[0] // 2; L.append(tuple(q.reshape(n, 2, n, 2, -1).mean((1, 3)) for q in (c, w)))
    c, w = L[-1]; f = c / np.maximum(w, 1e-4)
    for c, w in L[-2::-1]: u = f.repeat(2, 0).repeat(2, 1); u = (u + np.roll(u, 1, 0) + np.roll(u, 1, 1) + np.roll(u, (1, 1), (0, 1))) / 4; f = np.where(w > .01, c / np.maximum(w, 1e-4), u)
    return dict(vis=z['vis'], amb=np.where(m > 0, a, f * .55))
def load(p, ch=4): return np.asarray(Image.open(p).convert('RGBA'), np.float32)[::-1, :, :ch] / 255   # satır 0 = v 0
def hdr_oku(f, alt=(-90, 90)):
    """Radiance .hdr -> (h, w, 3) doğrusal; satır 0 = aşağı. alt: yalnız bu yükseklik aralığı (derece) açılır, büyük resim belleği doldurmaz"""
    d = open(f, 'rb').read(); i = d.index(b'\n\n') + 2; j = d.index(b'\n', i); q = d[i:j].split(); H, W = int(q[1]), int(q[3]); i = j + 1; D = np.frombuffer(d, np.uint8); y0 = max(0, int((90 - alt[1]) / 180 * H)); y1 = min(H, int(round((90 - alt[0]) / 180 * H))); o = np.empty((y1 - y0, W, 4), np.uint8)
    for y in range(y1):
        i += 4; al = y >= y0
        for c in range(4):
            x = 0
            while x < W:
                n = d[i]; i += 1
                if n > 128:
                    n -= 128
                    if al: o[y - y0, x:x + n, c] = d[i]
                    i += 1
                else:
                    if al: o[y - y0, x:x + n, c] = D[i:i + n]
                    i += n
                x += n
    return (o[..., :3].astype(np.float32) * np.exp2(o[..., 3:].astype(np.float32) - 136))[::-1]
def hdr_gok(G):
    """Haritasız oyunun fotoğraf göğü: blender/gok/<resim>.hdr okunur, resimdeki güneş G['gunes'] (oyun uzayı x, y, z) yönüne döndürülür. boy: enine piksel"""
    f = hdr_oku(os.path.join(yol.PROJE, 'blender', 'gok', G['resim'] + '.hdr')); W = f.shape[1]; H = f.shape[0]; k = max(1, W // G.get('boy', 4096)); f = f[:H // k * k, :W // k * k].reshape(H // k, k, W // k, k, 3).mean((1, 3))
    h, w = f.shape[:2]; L = f.mean(-1).reshape(h // 8, 8, w // 8, 8).mean((1, 3)); a, b = np.unravel_index(L.argmax(), L.shape); g = G.get('gunes', (-.5, .7, .4)); hedef = (.5 + math.atan2(g[2], g[0]) / (2 * math.pi)) * w; b = w - (b * 8 + 4); G['_kay'] = (int(hedef - b)) / w; print('GOK', G['resim'], w, 'güneş yüksekliği', round((a * 8 / h - .5) * 180)); return np.minimum(np.roll(f[:, ::-1], int(hedef - b), 1) * G.get('guc', 1.), 12.)
def gok_dilim(G):
    """Kameranın baktığı gök parçası ayrı ve keskin: G['dilim'] = dict(resim, yon=-90, en=110, alt=(0, 60), olcek=1.5, boy=(4096, 2048), canli=1.2, karsit=1.1). olcek: dar açılı kameraya gökten daha geniş parça sığdırır (bulutlar uzaklaşır, keskinleşir). hdr_gok'tan sonra çağrılır, aynı dönüşle hizalıdır"""
    D = G['dilim']; a0, a1 = D.get('alt', (0, 60)); f = hdr_oku(os.path.join(yol.PROJE, 'blender', 'gok', D.get('resim', G['resim']) + '.hdr'), (a0, a1))[:, ::-1]; W = f.shape[1]; en = D.get('en', 110); c = (.5 + D.get('yon', -90) / 360 - G['_kay']) * W; n = int(round(en / 360 * W)); X = (np.arange(n) + int(round(c - n / 2))) % W; f = f[:, X] * G.get('guc', 1.)
    w, h = D.get('boy', (4096, 2048)); f = np.dstack([np.asarray(Image.fromarray(np.ascontiguousarray(f[..., i])).resize((w, h), Image.LANCZOS)) for i in range(3)]); f = np.maximum(f, 0); mor = np.clip((f[..., 2] - f[..., 0]) / np.maximum(f[..., 2], 1e-4), 0, 1)[..., None] * D.get('mor', .3); f = f * (1 + mor * np.array([-.7, .22, .05], np.float32))   # fotoğraf makinesinin mora kaçan mavisi gök mavisine
    y = (f @ np.array([.2126, .7152, .0722], np.float32))[..., None]; f = np.maximum(y + (f - y) * D.get('canli', 1.), 0) * (np.maximum(y, 1e-4) / .8) ** (D.get('karsit', 1.) - 1); o = D.get('olcek', 1.5); return f, dict(gok=[math.radians(D.get('yon', -90)), math.radians(en / o), math.radians(D.get('taban', 0)), math.radians((a1 - a0) / o)])
def mips(a, srgb, minsz=1, cov=None):
    """a: (h,w,4) 0..1; srgb ise rgb doğrusal uzayda ortalanır; cov: alfa kapsama koruması eşiği"""
    out = [a]; b = a.copy()
    if srgb: b[..., :3] = s2l(b[..., :3])
    c0 = (a[..., 3] > cov).mean() if cov else 0
    while min(b.shape[:2]) > minsz:
        b = (b[::2, ::2] + b[1::2, ::2] + b[::2, 1::2] + b[1::2, 1::2]) / 4; o = b.copy()
        if srgb: o[..., :3] = l2s(o[..., :3])
        if cov and min(b.shape[:2]) >= 8:
            lo, hi = .5, 4.
            for _ in range(12): m = (lo + hi) / 2; lo, hi = (m, hi) if (o[..., 3] * m > cov).mean() < c0 else (lo, m)
            o[..., 3] = np.minimum(o[..., 3] * lo, 1)
        out.append(o.astype(np.float32))
    return out
def enc_astc(png, block, srgb, tmp):
    o = tmp + '.astc'; subprocess.run([ASTC, '-cs' if srgb else '-cl', png, o, block, '-medium', '-silent', '-j', '2'], check=True); d = open(o, 'rb').read(); return d[16:]
def enc_pak(png, codec, tmp, srgb):
    o = tmp + '.' + codec; subprocess.run([ETC, '-c', codec, '--linear', png, o], check=True, stdout=subprocess.DEVNULL); return open(o, 'rb').read()[52:]
def zeminler(T):
    """zemin dizileri: masaüstü biçimi (bc7) tam boy, telefon biçimleri en çok 1024"""
    global FMT; F = FMT; A = {k: [load(bul(f'tiles/{t}_{e}.png')) for t in T] for k, e in (('a', 'albedo'), ('n', 'nra'))}; buyuk = A['a'][0].shape[0] > 1024
    for fm, kucuk in (([f for f in F if f == 'bc7'], False), ([f for f in F if f != 'bc7'], True)) if buyuk else ((F, False),):
        FMT = fm
        if fm:
            for k in 'an': encode('ground_' + k, [mips(a, k == 'a')[1] for a in A[k]] if kucuk else A[k], k == 'a', '6x6')
    FMT = F
def encode(name, layers, srgb, block, cov=None, minsz=1, rgb=False, ek={}):
    """layers: dizi katmanları listesi. .tex kabı: 'YTEX' + u32 başlık boyu + JSON + mip verileri"""
    M = [mips(a if a.shape[2] == 4 else np.dstack([a, np.ones(a.shape[:2], np.float32)]), srgb, minsz, cov) for a in layers]; n = len(M[0]); td = tempfile.mkdtemp(dir=WORK)
    def job(t):
        l, m = t; a = (np.clip(M[l][m], 0, 1) * 255 + .5).astype(np.uint8); h, w = a.shape[:2]; f = f'{td}/{l}_{m}'; Image.fromarray(a).save(f + '.png', compress_level=1); r = {}
        if 'astc' in FMT: r['astc'] = enc_astc(f + '.png', block, srgb, f)
        if 'etc2' in FMT or 'bc7' in FMT:
            if w < 4 or h < 4: a = np.pad(a, ((0, max(0, 4 - h)), (0, max(0, 4 - w)), (0, 0)), 'edge'); Image.fromarray(a).save(f + 'p.png'); p = f + 'p.png'
            else: p = f + '.png'
            if 'etc2' in FMT: r['etc2'] = enc_pak(p, 'etc2_rgba', f, srgb)
            if 'bc7' in FMT: r['bc7'] = enc_pak(p, 'bc7', f, srgb)
        if 'webp' in FMT and m == 0: Image.fromarray(a).save(f + '.webp', quality=96 if name in ('env', 'gokd') else 86, method=3, exact=True, alpha_quality=100); r['webp'] = open(f + '.webp', 'rb').read()   # alpha_quality < 100 büyük atlasta alfayı bozuyor
        return r
    ts = [(l, m) for m in range(n) for l in range(len(layers))]
    with ThreadPoolExecutor(J) as ex: res = list(ex.map(job, ts))
    h, w = layers[0].shape[:2]
    for fm in FMT:
        parts = [r[fm] for r in res if fm in r]; hd = json.dumps(dict(w=w, h=h, layers=len(layers), mips=n if fm != 'webp' else 1, fmt=fm, block=block, srgb=srgb, sizes=[len(p) for p in parts], **ek)).encode(); hd += b' ' * (-(len(hd) + 8) % 16)
        os.makedirs(f'{OUT}/{fm}', exist_ok=True); open(f'{OUT}/{fm}/{name}.tex', 'wb').write(b'YTEX' + struct.pack('<I', len(hd)) + hd + b''.join(parts))
    shutil.rmtree(td); print('TEX', name, w, h, {fm: os.path.getsize(f'{OUT}/{fm}/{name}.tex') // 1024 for fm in FMT}, 'KB', flush=True)

def rgb9e5(c):
    c = np.clip(c, 0, 65408).astype(np.float64); mx = np.maximum(c.max(-1), 1e-9); e = np.maximum(-16, np.floor(np.log2(mx))) + 16; d = 2. ** (e - 24); mm = np.floor(mx / d + .5); e = np.where(mm == 512, e + 1, e); d = 2. ** (e - 24); q = np.floor(c / d[..., None] + .5).astype(np.uint32); return (q[..., 0] | (q[..., 1] << 9) | (q[..., 2] << 18) | (e.astype(np.uint32) << 27)).astype(np.uint32)
def probe(eq, size=128, nm=6):
    """Blender eşdikdörtgen -> oyun eksenli, GGX ön süzülmüş küp harita"""
    pyr = [eq.astype(np.float32)]
    while pyr[-1].shape[0] > 4: b = pyr[-1]; pyr.append((b[::2, ::2] + b[1::2, ::2] + b[::2, 1::2] + b[1::2, 1::2]) / 4)
    def samp(d, lv):   # d oyun ekseni (x,y yukarı,z) -> blender (x,-z,y)
        x, y, z = d[..., 0], -d[..., 2], d[..., 1]; im = pyr[lv]; h, w = im.shape[:2]; u = (.5 - np.arctan2(y, x) / (2 * np.pi) + .25) % 1 if False else (.5 + np.arctan2(x, y) / (2 * np.pi)) % 1; v = .5 + np.arcsin(np.clip(z, -1, 1)) / np.pi; fx = u * w - .5; fy = np.clip(v * h - .5, 0, h - 1.001); x0 = np.floor(fx).astype(int); y0 = fy.astype(int); a = (fx - x0)[..., None]; b = (fy - y0)[..., None]; y1 = np.minimum(y0 + 1, h - 1); return (im[y0, x0 % w] * (1 - a) + im[y0, (x0 + 1) % w] * a) * (1 - b) + (im[y1, x0 % w] * (1 - a) + im[y1, (x0 + 1) % w] * a) * b
    out = []
    for m in range(nm):
        n = size >> m; g = (np.arange(n) + .5) / n * 2 - 1; U, V = np.meshgrid(g, g); o = np.ones_like(U); F = [(o, -V, -U), (-o, -V, U), (U, o, V), (U, -o, -V), (U, -V, o), (-U, -V, -o)]
        for f in F:
            d = np.stack(f, -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
            if m == 0: c = samp(d, 0)
            else:
                r = m / (nm - 1); a2 = max(r * r, .02) ** 2; K = 48; i = np.arange(K) + .5; ph = i * 2.399963; u = i / K; ct = np.sqrt((1 - u) / (1 + (a2 - 1) * u)); st = np.sqrt(1 - ct * ct); up = np.where(np.abs(d[..., 1:2]) < .9, np.array([0, 1, 0]), np.array([1, 0, 0])); t = np.cross(up, d); t /= np.linalg.norm(t, axis=-1, keepdims=True); b = np.cross(d, t); acc = 0; W = 0; lv = min(len(pyr) - 1, 1 + m // 2 + (m > 2))
                for k in range(K): h_ = t * st[k] * math.cos(ph[k]) + b * st[k] * math.sin(ph[k]) + d * ct[k]; l = 2 * (h_ * d).sum(-1, keepdims=True) * h_ - d; w_ = np.maximum((l * d).sum(-1, keepdims=True), 0); acc = acc + samp(l, lv) * w_; W = W + w_
                c = acc / np.maximum(W, 1e-4)
            out.append(rgb9e5(c).tobytes())
    return b''.join(out)

if 'shared' in what:
    import types; sys.modules['bpy'] = types.SimpleNamespace(types=types.SimpleNamespace(NodeSocket=int)); sys.modules['bmesh'] = types.SimpleNamespace(); sys.modules['mathutils.bvhtree'] = types.SimpleNamespace(BVHTree=0); mu = types.SimpleNamespace(Vector=0, Matrix=0, Euler=0, Quaternion=0); sys.modules['mathutils'] = mu
    import assets as A, doga
    R, S = doga.atlas_rects(yol.varliklar(A)); a = np.zeros((S, S, 4), np.float32); a[..., 3] = .5; b = np.zeros((S, S, 4), np.float32); b[...] = (.5, .5, .8, 1)
    def ada_doldur(*L):   # pişmemiş (tam siyah) boşluklar en yakın rengi alır: küçük mip'lerde ada kenarına karanlık sızmaz
        w = (L[0][..., :3].sum(-1) > 0).astype(np.float32)[..., None]; P = []
        if w.min() > 0 or w.max() == 0: return L
        A = np.concatenate(L, -1) * w; k = w
        while A.shape[0] > 1: P.append((A, k)); A = A.reshape(A.shape[0] // 2, 2, A.shape[1] // 2, 2, -1).sum((1, 3)); k = k.reshape(k.shape[0] // 2, 2, k.shape[1] // 2, 2, 1).sum((1, 3)); m = np.maximum(k, 1); A = A / m; k = k / m
        F = A / np.maximum(k, 1e-6)
        for a_, k_ in reversed(P): F = F.repeat(2, 0).repeat(2, 1); F = np.where(k_ > .001, a_ / np.maximum(k_, 1e-6), F)
        i = 0; out = []
        for l in L: out.append(np.where(w > 0, l, F[..., i:i + l.shape[-1]]).astype(l.dtype)); i += l.shape[-1]
        return out
    for n, (x, y, r) in R.items():
        px = int(r * S); x, y = int(x * S), int(y * S); al, nm, om = (load(bul(f'assets/{n}_{k}.png')) for k in ('albedo', 'normal', 'orm')); al, nm, om = ada_doldur(al, nm, om); a[y:y + px, x:x + px, :3] = al[..., :3]; a[y:y + px, x:x + px, 3] = np.clip(.5 + .5 * om[..., 2] - .5 * np.minimum(al[..., 3] * 1.7, 1), 0, 1); b[y:y + px, x:x + px] = np.dstack([nm[..., 0], nm[..., 1], om[..., 1], om[..., 0]])
    encode('atlas_a', [a], True, '6x6', minsz=32); encode('atlas_n', [b], False, '6x6', minsz=32)
    import maps; AY = getattr(maps, 'AYAR', {}); T = AY.get('zeminler', ['moss', 'dirt', 'pebbles', 'litter']); zeminler(T)
    f = load(bul('tiles/foliage_albedo.png'))
    if AY.get('yaprak'): g_ = f[..., :3] @ np.array([.3, .5, .2], np.float32); f[..., :3] = np.clip(g_[..., None] * np.array(AY['yaprak'], np.float32), 0, 1)   # bitki rengi: (r, g, b) çarpanı, ör. kuru ot (2.0, 1.6, .9)
    encode('foliage_a', [f], True, '5x5', cov=.45, minsz=8); fn = load(bul('tiles/foliage_nra.png')); encode('foliage_n', [fn], False, '6x6', minsz=8); encode('table', [load(bul(f"tiles/{T[0] if AY.get('dunya') == 'acik' else 'table'}_albedo.png"))[..., :3]], True, '8x8')
    gk = AY.get('gok', {}); e = hdr_gok(gk) if not HARITALAR and gk.get('resim') else np.full((256, 512, 3), .5, np.float32) if not HARITALAR and not os.path.exists(bul('env.npy')) else np.load(bul('env.npy')).astype(np.float32);   # haritasız dünya göğünü oyunda çizer
    encode('env', [np.sqrt(np.clip(e / 12, 0, 1))], False, '6x6', minsz=8)
    if gk.get('dilim') and gk.get('resim'): f, k = gok_dilim(gk); encode('gokd', [np.sqrt(np.clip(f / 4, 0, 1))], False, '5x5', minsz=8, ek=k)
    G = {n: [*R[n], dict(json.load(open(bul(f'assets/{n}.json'))))] for n in R}; geo = {}; blob = b''
    def add(k, a):
        global blob; geo[k] = [len(blob), a.dtype.str, list(a.shape)]; blob += a.tobytes(); blob += b'\0' * (-len(blob) % 4)
    for n in R:
        z = np.load(bul(f'assets/{n}.npz'))
        for k in ('pos', 'nrm', 'uv', 'idx'): add(f'a/{n}/{k}', z[k])
    z = np.load(bul('plants.npz')) if HARITALAR or os.path.exists(bul('plants.npz')) else types.SimpleNamespace(files=[])   # bitkiler harita adımında pişer; haritasız dünyada yok
    for k in z.files: n, q = k.split('__'); add(f'p/{n}/{q}', z[k])
    open(WORK + '/geo/shared.bin', 'wb').write(blob); json.dump(dict(geo=geo, rects=G), open(WORK + '/geo/shared.json', 'w'))
if 'zemin' in what and 'shared' not in what: import maps; zeminler(getattr(maps, 'AYAR', {}).get('zeminler', ['moss', 'dirt', 'pebbles', 'litter']))
if 'karakter' in what:
    geo = {}; blob = b''; info = {}
    for n in yol.OYUN.get('karakterler', []):
        f = bul(f'karakter/{n}.npz')
        if not os.path.exists(f): sys.exit(f'{n} pişmemiş: gametor karakter {n}')
        a, b, o = (load(bul(f'karakter/{n}_{k}.png')) for k in ('albedo', 'normal', 'orm')); encode(f'k_{n}_a', [np.dstack([a[..., :3], o[..., 3]])], True, '6x6', minsz=8); encode(f'k_{n}_n', [np.dstack([b[..., 0], b[..., 1], o[..., 1], o[..., 0]])], False, '6x6', minsz=8); z = np.load(f)
        for k in ('pos', 'nrm', 'uv', 'idx', 'joint', 'wt'): v = z[k].astype('<i4' if k in ('idx', 'joint') else '<f4'); geo[f'{n}/{k}'] = [len(blob), v.dtype.str, list(v.shape)]; blob += v.tobytes()
        info[n] = dict(kemik=np.round(z['kemik'], 5).tolist(), hiza=np.round(z['hiza'], 6).tolist()); jf = bul(f'karakter/{n}.json'); st = json.load(open(jf)).get('stil') if os.path.exists(jf) else None; info[n].update(dict(stil=st) if st else {})
    open(WORK + '/geo/karakter.bin', 'wb').write(blob); json.dump(dict(geo=geo, info=info), open(WORK + '/geo/karakter.json', 'w'))
    for k in ('bin', 'json'): shutil.copyfile(f'{yol.MOTOR}/hareket/hareket.{k}', f'{OUT}/hareket.{k}')
if 'cephe' in what and yol.OYUN.get('cepheler'):   # fotoğraf cepheler (gametor.mjs cepheler): renk, gece ışığı, normal + pürüz + metal. Tablo doku başlığında gider
    TB = json.load(open(yol.MOTOR + '/pipeline/cepheler.json')); L = list(TB) if yol.OYUN['cepheler'] is True else yol.OYUN['cepheler']; C = yol.PROJE + '/blender/dokular/cephe/'; oku = lambda n, k, b=0.: load(f'{C}{n}_{k}.jpg') if os.path.exists(f'{C}{n}_{k}.jpg') else np.full((1024, 1024, 3), b, np.float32); E = []; N = []
    for n in L:
        m = oku(n, 'metal')[..., 0]; nr = oku(n, 'normal', .5); N.append(np.dstack([nr[..., 0], nr[..., 1], oku(n, 'puruz', .6)[..., 0], m])); e = oku(n, 'isik')[..., :3]
        if not TB[n].get('isik'): t = (np.arange(1024) / 1024 * TB[n]['kat']) % 1; e = m[..., None] * (np.array([.86, .78, .62]) * (1 - .45 * t)[:, None])[:, None, :].astype(np.float32)   # ışık haritası yoksa cam alanı yanar
        E.append(e)
    encode('cephe_a', [oku(n, 'renk')[..., :3] for n in L], True, '6x6', ek=dict(tablo=[dict(ad=n, sutun=TB[n]['sutun'], kat=TB[n]['kat'], h=TB[n]['h'], kay=TB[n].get('kay', 0)) for n in L])); encode('cephe_e', E, True, '6x6'); encode('cephe_n', N, False, '6x6')
if 'agac' in what:   # taranmış ağaçlar (blender/taranmis.py): agac.bin kartlar ve gövde, agac_tam.bin tek tek yapraklar (yalnız ultra kademe indirir)
    L = yol.OYUN['agaclar']; img = lambda n, k, s=None: load(bul(f'agac/{n}_{k}.png'))[::-1] if s is None else np.asarray(Image.open(bul(f'agac/{n}_{k}.png')).convert('RGBA').resize((s, s), Image.LANCZOS)).astype(np.float32) / 255
    def kenar(a):   # saydam yerler komşu yaprağın rengini alır; uzakta kenar kararmaz
        w = (a[..., 3:] > .3).astype(np.float32); A_, k = a[..., :3] * w, w; P = []
        while A_.shape[0] > 1: P.append((A_, k)); A_ = A_.reshape(A_.shape[0] // 2, 2, -1, 2, 3).mean((1, 3)); k = k.reshape(k.shape[0] // 2, 2, -1, 2, 1).mean((1, 3))
        F = A_ / np.maximum(k, 1e-6)
        for a_, k_ in reversed(P): F = F.repeat(2, 0).repeat(2, 1); F = np.where(k_ > .001, a_ / np.maximum(k_, 1e-6), F)
        return np.dstack([np.where(w > 0, a[..., :3], F), a[..., 3]])
    encode('agac_a', [kenar(img(n, 'a')) for n in L], True, '5x5', minsz=8); encode('agac_k', [img(n, 'k', 1024)[..., :3] for n in L], True, '6x6'); encode('agac_y', [kenar(img(n, 'y', 1024)) for n in L], True, '6x6', cov=.4, minsz=8)
    if os.path.exists(bul('agac/ot_a.png')): encode('ot_a', [kenar(load(bul('agac/ot_a.png'))[::-1])], True, '5x5', minsz=8); shutil.copyfile(bul('agac/ot.json'), OUT + '/ot.json')
    ek = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1); mm = lambda p: np.round(ek(p) * 1000).clip(-32767, 32767).astype('<i2'); uv = lambda u: np.round(np.stack([u[..., 0], 1 - u[..., 1]], -1).clip(0, 1) * 65535).astype('<u2'); nn = lambda n: np.round(ek(n) * 127).astype('i1')
    for ad, T in (('agac', (('kart', 'kp', None, 'ku'), ('uzak', 'up', None, 'uu'), ('govde', 'gp', 'gn', 'gu'))), ('agac_tam', (('yaprak', 'lp', None, 'lu'), ('dal', 'dp', 'dn', 'du')))):
        blob = b''; tab = []
        for n in L:
            z = np.load(bul(f'agac/{n}.npz')); q = {}
            for k, p, m, u in T:
                P = z[p].reshape(-1, 3); r = [len(blob), len(P)]; N_ = z[m] if m else None
                if N_ is not None and len(N_) != len(P): N_ = N_.repeat(3, 0)
                for a in [mm(P)] + ([nn(N_)] if m else []) + [uv(z[u].reshape(-1, 2))]: blob += a.tobytes(); blob += b'\0' * (-len(blob) % 4)
                q[k] = r
            tab.append(q)
        open(f'{OUT}/{ad}.bin', 'wb').write(blob); json.dump(dict(ad=L, tablo=tab), open(f'{OUT}/{ad}.json', 'w')); print(ad, len(blob) // 1024, 'KB')
for m in what:
    if m in ('shared', 'zemin', 'karakter', 'agac', 'cephe'): continue
    D = f'{WORK}/maps/{m}'; O = f'{OUT}/{m}'; os.makedirs(O, exist_ok=True)
    def lm(z):
        v = z['vis'].astype(np.float32); a = z['amb'].astype(np.float32); f = v.shape[0] // a.shape[0]
        for ax in (0, 1):   # doğrusal büyütme
            if f == 1: break
            n = a.shape[ax]; p = np.clip((np.arange(n * f) + .5) / f - .5, 0, n - 1); i = np.minimum(p.astype(int), n - 2); t = (p - i).reshape((-1, 1, 1) if ax == 0 else (1, -1, 1)); a = np.take(a, i, ax) * (1 - t) + np.take(a, i + 1, ax) * t
        k = np.array([.06, .24, .4, .24, .06]); v = sum(np.roll(v, i - 2, 0) * k[i] for i in range(5)); v = sum(np.roll(v, i - 2, 1) * k[i] for i in range(5)); return np.dstack([np.sqrt(np.clip(a / 4, 0, 1)), v]).astype(np.float32)
    LT = lm(doldur(np.load(D + '/lm_terrain.npz'))); encode(m + '_lmt', [LT], False, '5x5', minsz=8); encode(m + '_lmp', [lm(np.load(D + '/lm_props.npz'))], False, '5x5', minsz=16)
    sp = np.load(D + '/splat.npy'); n = 512; g = (np.arange(n) + .5) / n * (sp.shape[0] - 1); i = np.minimum(g.astype(int), sp.shape[0] - 2); t = (g - i).astype(np.float32); sp = sp[i] * (1 - t)[:, None, None] + sp[i + 1] * t[:, None, None]; sp = sp[:, i] * (1 - t)[None, :, None] + sp[:, i + 1] * t[None, :, None]; encode(m + '_splat', [sp], False, '4x4', minsz=8)
    P = json.load(open(D + '/probes.json'))
    with ThreadPoolExecutor(J) as ex: pr = list(ex.map(lambda k: probe(np.load(f'{D}/probe{k}.npy').astype(np.float32)), range(len(P))))
    open(O + '/probes.bin', 'wb').write(b''.join(pr)); print('PROBES', len(P), len(pr[0]) // 1024, 'KB')
    # örnekler: i16 xyz(1/256), u16 yaw, i8 nx nz, u8 ölçek(/60) rnd, rgba8 ışık
    z = np.load(D + '/inst.npz'); lp = np.load(D + '/lm_props.npz'); L = json.load(open(D + '/lm_props.json')); per = {}; o = 0
    for k, c in zip(L['keys'], lp['pn']): per[k] = np.c_[np.sqrt(np.clip(lp['pamb'][o:o + c] / 4, 0, 1)), lp['pvis'][o:o + c]]; o += c
    plm = {j: [float(x) for x in np.r_[np.sqrt(np.clip(lp['pamb'][o + i] / 4, 0, 1)), lp['pvis'][o + i]]] for i, j in enumerate(L['pj'])}; r = np.random.RandomState(1); blob = b''; tab = {}; NC = 10; SZ = json.load(open(D + '/map.json'))['size']
    for k in z.files:
        I = z[k]; n = len(I)
        if k in per: li = per[k]
        else: u = np.clip(((I[:, 0] / SZ + .5) * LT.shape[0]).astype(int),  1, LT.shape[0] - 2); v = np.clip(((I[:, 1] / SZ + .5) * LT.shape[0]).astype(int),  1, LT.shape[0] - 2); li = sum(LT[v + a, u + b] for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
        cell = np.clip(((-I[:, 1] / SZ + .5) * NC).astype(int), 0, NC - 1) * NC + np.clip(((I[:, 0] / SZ + .5) * NC).astype(int), 0, NC - 1); od = np.lexsort((r.rand(n), cell)); I, li, cell = I[od], li[od], cell[od]
        rec = np.zeros(n, [('p', '<i2', 3), ('y', '<u2'), ('n', 'i1', 2), ('s', 'u1'), ('r', 'u1'), ('l', 'u1', 4)]); rec['p'] = np.round(np.stack([I[:, 0], I[:, 2], -I[:, 1]], 1) * 256); rec['y'] = np.round((I[:, 3] % (2 * math.pi)) / (2 * math.pi) * 65535); rec['n'] = np.round(np.clip(np.stack([I[:, 4], -I[:, 5]], 1), -1, 1) * 127); rec['s'] = np.clip(np.round(I[:, 6] * 60), 1, 255); rec['r'] = r.randint(0, 256, n); rec['l'] = np.round(np.clip(li, 0, 1) * 255)
        st = np.searchsorted(cell, np.arange(NC * NC + 1)); tab[k] = dict(off=len(blob), n=n, cells=st.tolist()); blob += rec.tobytes()
    open(O + '/inst.bin', 'wb').write(blob); M = json.load(open(D + '/map.json')); M['inst'] = tab; M['probes'] = [[p[0], p[2], -p[1]] for p in P]; b2g = lambda p: (p['x'], p['z'], -p['y'])
    for j, p in enumerate(M['props']): p['p'] = [round(v, 4) for v in b2g(p)]; p['lm'] = L['rects'].get(str(j)); p['li'] = plm.get(j); [p.pop(q) for q in 'xyz']
    for g_ in ('pads', 'places', 'bridges'):
        for p in M[g_]: p['p'] = [round(v, 4) for v in b2g(p)]; [p.pop(q) for q in 'xyz']
    for rd in M['roads']: rd['pts'] = [[a, c, -b] for a, b, c in rd['pts']]
    M['stream'] = [[a, c, -b] for a, b, c in M['stream']]; s_ = M['sun']; M['sun'] = [s_[0], s_[2], -s_[1]]; json.dump(M, open(O + '/map.json', 'w'), separators=(',', ':'))
    w = np.load(D + '/water.npz'); geo = {}; blob = b''
    for k in w.files: geo[k] = [len(blob), w[k].dtype.str, list(w[k].shape)]; blob += w[k].tobytes()
    open(f'{WORK}/geo/{m}_water.bin', 'wb').write(blob); json.dump(geo, open(f'{WORK}/geo/{m}_water.json', 'w'))
