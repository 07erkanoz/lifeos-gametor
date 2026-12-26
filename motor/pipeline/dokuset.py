#!/usr/bin/env python3
"""Doku takımı: oyunun dokular.json dosyasındaki her takım (bölüm) bir yüzey dizisi olur. Pişirme yok, taranmış yüzeyler doğrudan paketlenir.
dokuset.py paket <ad,ad|hepsi> --fmt .. -j N   |   dokuset.py pano <ad,ad|hepsi> <çıktı klasörü> [resim klasörü]
Dokular önbellekten okunur; indirmeyi gametor dokuseti yapar (stdin: {ad: {renk, normal, arm, boy}})."""
import sys, json, os, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
ROL = ['tugla', 'blok', 'tas', 'tahta', 'demir', 'doseme', 'kirik', 'yosun']   # js/bolum.js YUZEY ile aynı sıra
s2l = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); l2s = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
hx = lambda h: s2l(np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255)

def katman(q): return dict(doku=q) if isinstance(q, str) else q
def sira(T):
    """takımın katman adları: önce sekiz görev, sonra bölüme özel ekler"""
    Y = T['yuzey']
    if T.get('ornek'): return list(Y)   # yalnız örnek levhası: paketlenmez, sıra aranmaz
    e = [r for r in ROL if r not in Y]
    if e: raise SystemExit(f"{T.get('baslik')}: eksik yüzey: {', '.join(e)}")
    L = ROL + [k for k in Y if k not in ROL]
    if len(L) > 16: raise SystemExit(f"{T.get('baslik')}: en çok 16 yüzey olur ({len(L)})")
    return L
def oku(D, n):
    a = lambda k, v: np.asarray(Image.open(D[k]).convert('RGB').resize((n, n), Image.LANCZOS), np.float32) / 255 if D.get(k) else np.broadcast_to(np.float32(v), (n, n, 3))
    return a('renk', (.5, .5, .5)), a('normal', (.5, .5, 1)), a('arm', (1, .8, 0))
def carpan(c, q):
    """'renk' verilmişse yüzeyin ortalaması o renge gider (ayrıntı kalır); aşırı parlatma olmaz"""
    return np.clip(hx(q['renk']) / np.maximum(s2l(c).mean((0, 1)), .004), .05, 5.) if q.get('renk') else np.ones(3)
def hava(h):
    """okunur renkler -> Bolum seçenekleri: sis [alt, üst, yoğunluk], ortam [üst, arka], isik kandil rengi, su [renk, ışıma]; kalanı olduğu gibi geçer"""
    L = lambda c: [round(float(x), 4) for x in hx(c)]; R = lambda v: L(v) if isinstance(v, str) and v.startswith('#') else {k: R(x) for k, x in v.items()} if isinstance(v, dict) else [round(x * v[1], 4) for x in L(v[0])] if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0].startswith('#') else v; o = {k: R(v) for k, v in h.items() if k not in ('sis', 'ortam', 'isik', 'su')}   # gok, yagis: içlerindeki '#renk' ya da ['#renk', güç] doğrusal renge çevrilir
    if 'sis' in h: a, b, *y = h['sis']; o['sis'] = dict(alt=L(a), ust=L(b), **(dict(yogun=y[0]) if y else {}))
    if 'ortam' in h: o['ortam'] = dict(ust=L(h['ortam'][0]), arka=L(h['ortam'][1]))
    if 'isik' in h: o['isikRenk'] = L(h['isik'])
    if 'su' in h: o['suRenk'] = L(h['su'][0]); o['suIsi'] = h['su'][1] if len(h['su']) > 1 else 0
    return o
def paket(ad, T, K):
    import textures as X
    n = 1024; a, b, H = [], [], []
    for r in sira(T):
        q = katman(T['yuzey'][r]); D = K[q['doku']]; c, m, o = oku(D, n); L = s2l(c).mean(-1); p = np.percentile(L, (2, 98)); h = np.clip((L - p[0]) / (p[1] - p[0] + 1e-6) * .5 + o[..., 0] * .5, 0, 1)
        a.append(np.dstack([c, h])[::-1].astype(np.float32)); b.append(np.dstack([m[..., 0], m[..., 1], o[..., 1], o[..., 0]])[::-1].astype(np.float32))
        H.append(dict(ad=r, carp=[round(float(x), 3) for x in carpan(c, q)], metal=q.get('metal', round(float(o[..., 2].mean()), 2) if r == 'demir' or o[..., 2].mean() > .5 else 0), isi=q.get('isi', 0), boy=q.get('boy', round(float(np.clip(D.get('boy') or 3, 2, 6)), 2))))
    X.encode(f'set_{ad}_a', a, True, '6x6'); X.encode(f'set_{ad}_n', b, False, '6x6')
    return dict(baslik=T.get('baslik', ad), ortu=T.get('ortu', 0), hava=dict(gunRenk=[round(float(x), 3) for x in hx(T['isik'][0])] if 'isik' in T else None, **hava(T.get('hava', {}))), katman=H)

F = lambda s, k='': ImageFont.truetype(next(p for p in (f'/usr/share/fonts/{d}/DejaVuSans{k}.ttf' for d in ('TTF', 'truetype/dejavu', 'dejavu')) if os.path.exists(p)), s)
def ornek(D, q, w, h, isik):
    """yüzeyin ışık altındaki görünüşü: normal, örtülme, pürüz ve ışıma hesaba katılır"""
    c, m, o = oku(D, w); c, m, o = (np.tile(x, (2, 1, 1))[:h] for x in (c, m, o)); N = np.dstack([m[..., :2] * 2 - 1, np.maximum(m[..., 2:] * 2 - 1, .05)]); N /= np.linalg.norm(N, axis=2, keepdims=True); L = np.array([-.55, .50, .67]); alb = s2l(c) * carpan(c, q)
    y, x = np.mgrid[0:h, 0:w]; u = 1.35 - .75 * np.hypot(x / w - .32, (y / h - .28) * .8); d = np.clip(N @ L, 0, 1)[..., None] * u[..., None]; H = np.array([-.3, .28, .91]); H /= np.linalg.norm(H); g = np.clip(o[..., 1:2], .12, 1); mt = q.get('metal', 1 if o[..., 2].mean() > .5 else 0); s = np.clip(N @ H, 0, 1)[..., None] ** (2 / g ** 3) * (1 - g) * u[..., None]
    a, b = (hx(i) for i in isik); r = alb * (1 - .6 * mt) * (d * a * 2.1 + b * .55 * o[..., :1]) + s * ((1 - mt) * .10 + alb * mt * 1.6) * a * 2.2; lum = alb.mean(-1, keepdims=True); r += alb * lum * q.get('isi', 0) * 6
    return Image.fromarray((np.clip(l2s(r / (1 + r * .35)), 0, 1) * 255).astype(np.uint8))
def pano(i):
    ad, T, K, cikti, res = i; L = sira(T); W, B = 1200, 24; n = 4; w = (W - B * 2 - 12 * (n - 1)) // n; h = 200; sat = -(-len(L) // n); isik = T.get('isik', ['#ffe2c0', '#8fa6c8'])
    g = Image.open(res).convert('RGB') if res and os.path.exists(res) else None; ust = 100; gh = int((W - B * 2) * g.height / g.width * .62) if g else 0
    im = Image.new('RGB', (W, ust + (gh + 16 if g else 0) + sat * (h + 74) + 14), (22, 21, 24)); d = ImageDraw.Draw(im); d.text((B, 20), T.get('baslik', ad), font=F(32, '-Bold'), fill=(245, 236, 220)); d.text((B, 64), T.get('ozet', ''), font=F(17), fill=(178, 170, 160)); y0 = ust
    if g: g = g.resize((W - B * 2, int((W - B * 2) * g.height / g.width))); t = (g.height - gh) // 2 if not T.get('kirp') else int(g.height * T['kirp']); im.paste(g.crop((0, t, g.width, t + gh)), (B, y0)); y0 += gh + 16
    for i, r in enumerate(L):
        q = katman(T['yuzey'][r]); x, y = B + i % n * (w + 12), y0 + i // n * (h + 74); im.paste(ornek(K[q['doku']], q, w, h, isik), (x, y)); s = q.get('icin', r)
        while d.textlength(s, F(16, '-Bold')) > w and ' ' in s: s = s.rsplit(' ', 1)[0]
        d.text((x, y + h + 6), s, font=F(16, '-Bold'), fill=(236, 228, 214)); d.text((x, y + h + 28), f"{r} · {q['doku']}"[:38], font=F(12), fill=(140, 134, 128))
    os.makedirs(cikti, exist_ok=True); im.save(f'{cikti}/{ad}.jpg', quality=88); print('PANO', ad, flush=True)

if __name__ == '__main__':
    is_, kim = sys.argv[1:3]; T = {k: v for k, v in json.load(open('dokular.json')).items() if not k.startswith('_')}; K = json.load(sys.stdin); A = list(T) if kim == 'hepsi' else kim.split(',')
    if is_ == 'pano':
        c = sys.argv[3]; R = sys.argv[4] if len(sys.argv) > 4 else ''
        with ProcessPoolExecutor(6) as E: list(E.map(pano, [(a, T[a], K, c, R and f'{R}/{a}.png') for a in A]))
    else:
        fm = sys.argv[sys.argv.index('--fmt') + 1]; j = int(sys.argv[sys.argv.index('-j') + 1]); sys.argv = ['textures.py', 'bos', '--fmt', fm, '-j', str(j)]
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); f = 'public/assets/dokuset.json'; O = json.load(open(f)) if os.path.exists(f) else {}
        for a in A: O[a] = paket(a, T[a], K)
        json.dump({k: O[k] for k in T if k in O}, open(f, 'w'), ensure_ascii=False)
