"""Gerçek semtin OpenStreetMap'te eksik kalan yanları açık veriden: bina izleri ve ağaçlar.
  python3 -I acik.py <enlem> <boylam> <en> <boy>   ->  stdout: {"bina": [[[boylam,enlem],...]], "agac": [[boylam,enlem,boy,taç]], "yesil": {...}}
Bina: Microsoft Global ML Building Footprints (ODbL). Ağaç: Meta/WRI 1 m taç yüksekliği (CC BY 4.0). İkisi de oyunun künyesinde anılmalı."""
import sys, os, gzip, json, math, struct, zlib, urllib.request
import numpy as np
la, lo, en, boy = map(float, sys.argv[1:5]); D = os.path.expanduser('~/.cache/gametor-kaynak/acik/'); os.makedirs(D, exist_ok=True)
K = 111320; C = K * math.cos(math.radians(la)); N9 = 2 ** 9
def merc(la, lo): s = math.sin(math.radians(la)); return (lo + 180) / 360, .5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)
def geri(u, v): return u * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * v))))
def al(url, f=None, a=None):
    r = urllib.request.Request(url, headers={'User-Agent': 'gametor-harita/1.0', **({'Range': 'bytes=%d-%d' % (a[0], a[0] + a[1] - 1)} if a else {})}); b = urllib.request.urlopen(r, timeout=90).read()
    if f: open(f + '.t', 'wb').write(b); os.rename(f + '.t', f)
    return b
u0, v0 = merc(la + boy / 2 / K, lo - en / 2 / C); u1, v1 = merc(la - boy / 2 / K, lo + en / 2 / C); o = {'bina': [], 'agac': [], 'cali': [], 'uyari': []}
def anahtar(x, y): return ''.join(str(((x >> i) & 1) + 2 * ((y >> i) & 1)) for i in range(8, -1, -1))
karo = {(x, y) for x in (int(u0 * N9), int(u1 * N9)) for y in (int(v0 * N9), int(v1 * N9))}
try:
    if not os.path.exists(D + 'links.csv'): al('https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv', D + 'links.csv')
    satir = [l.split(',') for l in open(D + 'links.csv')]
    for x, y in karo:
        q = anahtar(x, y)
        for i, l in enumerate(s for s in satir if s[1] == q):
            f = D + 'bina_%s_%s.gz' % (q, l[0]);
            if not os.path.exists(f): al(l[2], f)
            for s in gzip.open(f, 'rt'):
                i = s.find('[[['); a = s[i + 3:i + 70].split(']')[0].split(',')
                try: X = (float(a[0]) - lo) * C; Z = (la - float(a[1])) * K
                except ValueError: continue
                if abs(X) < en / 2 and abs(Z) < boy / 2: o['bina'].append(json.loads(s)['geometry']['coordinates'][0][:-1])
except Exception as e: o['uyari'].append('bina izleri alınamadı: %s' % e)
def coz(b, sik, w, h, bps, tahmin):
    if sik in (8, 32946): b = zlib.decompress(b)
    elif sik == 5:
        out = bytearray(); T = [bytes([i]) for i in range(256)] + [b'', b'']; n = 9; acc = 0; nb = 0; on = None; t = list(T)
        for c in b:
            acc = (acc << 8 | c) & 0xffffffff; nb += 8
            if nb < n: continue
            nb -= n; k = acc >> nb & (1 << n) - 1
            if k == 257: break
            if k == 256: t = list(T); n = 9; on = None; continue
            if on is None: s = t[k]
            else: s = t[k] if k < len(t) else on + on[:1]; t.append(on + s[:1])
            out += s; on = s
            if len(t) >= (1 << n) - 1 and n < 12: n += 1
        b = bytes(out)
    elif sik != 1: raise ValueError('sıkıştırma %d' % sik)
    a = np.frombuffer(b[:w * h * bps], np.uint8 if bps == 1 else '<f4').reshape(h, w)
    return np.cumsum(a, 1, dtype=np.uint8) if tahmin == 2 and bps == 1 else a
try:
    for x, y in karo:
        q = anahtar(x, y); U = 'https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/%s.tif' % q;
        b = al(U, a=(0, 16384)); big = b[2] == 43; F = lambda s, p: struct.unpack_from('<' + s, b, p); at = F('Q', 8)[0] if big else F('I', 4)[0]
        if at > 12000: b = b'\0' * at + al(U, a=(at, 16384))
        n = F('Q', at)[0] if big else F('H', at)[0]; T = {}
        for i in range(n):
            p = at + (8 + i * 20 if big else 2 + i * 12); t, ty = F('HH', p); c = F('Q', p + 4)[0] if big else F('I', p + 4)[0]; sz = {1: 1, 2: 1, 3: 2, 4: 4, 11: 4, 12: 8, 16: 8}.get(ty, 1); yer = p + (12 if big else 8); T[t] = (ty, c, F('Q', yer)[0] if big and c * sz > 8 else F('I', yer)[0] if not big and c * sz > 4 else yer)
        S = {3: 'H', 4: 'I', 16: 'Q', 1: 'B', 12: 'd'}; oku = lambda t, d=None: F(S[T[t][0]], T[t][2])[0] if t in T else d
        W, H, sik, bit, tw, th, pr = oku(256), oku(257), oku(259, 1), oku(258, 8), oku(322), oku(323), oku(317, 1)
        serit = not tw
        if serit: tw, th = W, oku(278, H)   # karo yerine satır şeritleri
        tek = lambda t: ({273: 273, 279: 279} if serit else {273: 324, 279: 325})[t]
        def dizi(t, i, n=1): ty, c, p = T[tek(t)]; z = {3: 2, 4: 4, 16: 8}[ty]; return struct.unpack('<%d%s' % (n, S[ty]), al(U, a=(p + i * z, z * n)))
        px = lambda u, v: ((u * N9 - x) * W, (v * N9 - y) * H); a0, b0 = px(u0, v0); a1, b1 = px(u1, v1); a0, b0, a1, b1 = max(0, int(a0)), max(0, int(b0)), min(W, int(a1) + 1), min(H, int(b1) + 1); G = np.zeros((b1 - b0, a1 - a0), np.float32); m = -(-W // tw)
        i0, i1, j0, j1 = a0 // tw, (a1 - 1) // tw, b0 // th, (b1 - 1) // th; ilk, n = j0 * m + i0, (j1 - j0) * m + i1 - i0 + 1; yer, uz = dizi(273, ilk, n), dizi(279, ilk, n); toplu = al(U, a=(yer[0], yer[-1] + uz[-1] - yer[0])) if serit and yer[-1] - yer[0] < 8e7 else None
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                k = j * m + i - ilk; p, z = yer[k], uz[k]
                if not z: continue
                h = min(th, H - j * th) if serit else th; A = coz(toplu[p - yer[0]:p - yer[0] + z] if toplu else al(U, a=(p, z)), sik, tw, h, bit // 8, pr); r0, r1, c0, c1 = max(b0, j * th), min(b1, j * th + h), max(a0, i * tw), min(a1, i * tw + tw); G[r0 - b0:r1 - b0, c0 - a0:c1 - a0] = A[r0 - j * th:r1 - j * th, c0 - i * tw:c1 - i * tw]
        # ağaç: taç yüksekliğinin tepe noktaları; aralık boyla büyür
        mp = 40075016 * math.cos(math.radians(la)) / N9 / W; L = np.argwhere(G >= 2.5); L = L[np.argsort(-G[L[:, 0], L[:, 1]], kind='stable')]; dolu = np.zeros(G.shape, bool)
        for r, c in L:
            if dolu[r, c]: continue
            h = float(G[r, c]); g = max(2, int(round((1.1 + h * .22) / mp))); dolu[max(0, r - g):r + g + 1, max(0, c - g):c + g + 1] = True; X, Y = geri((x + (c + a0 + .5) / W) / N9, (y + (r + b0 + .5) / H) / N9); o['agac'].append([round(X, 7), round(Y, 7), round(h, 1)])
        # çalı ve alçak yeşil: 4 m'lik gözde bir nokta
        g = max(1, int(round(4 / mp))); A = ((G >= .6) & (G < 2.5)); 
        for r in range(0, G.shape[0] - g, g):
            for c in range(0, G.shape[1] - g, g):
                q_ = A[r:r + g, c:c + g]
                if q_.mean() < .3 or dolu[r:r + g, c:c + g].any(): continue
                w_ = np.argwhere(q_); e, i_ = w_[(r * 7 + c * 13) % len(w_)]; X, Y = geri((x + (c + i_ + a0 + .5) / W) / N9, (y + (r + e + b0 + .5) / H) / N9); o['cali'].append([round(X, 7), round(Y, 7), round(float(G[r + e, c + i_]), 1)])
        o['bilgi'] = '%s %dx%d karo %d sıkıştırma %d bit %d, %.2f m; en yüksek %.1f, ortü %%%.1f' % (q, W, H, th, sik, bit, mp, G.max(), (G >= 2).mean() * 100)
except Exception as e: o['uyari'].append('ağaç haritası alınamadı: %r' % e)
json.dump(o, sys.stdout)
