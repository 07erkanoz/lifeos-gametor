"""Sokak çöpü dokusu: work/cop_a.png (2048, renk + saydamlık) ve cop.json (yerler). Yaprak, karton ve kâğıt taraması ambientCG (CC0); yazılar uydurmadır, marka yoktur.
kullanım: python3 cop.py <çıktı klasörü>"""
import sys, os, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.expanduser(os.environ.get('GAMETOR_KAYNAK', '~/.cache/gametor-kaynak')) + '/ambientcg/'; O = sys.argv[1]; R = random.Random(5); N = 2048; H = N // 8
al = lambda ad, k='Color', b=None: (lambda i: i.resize((b, b), Image.LANCZOS) if b else i)(Image.open(f'{D}{ad}_1K/{k}.jpg').convert('RGB' if k == 'Color' else 'L'))
A = Image.new('RGBA', (N, N), (120, 110, 95, 0)); YER = {}
FN = lambda s, k=0: ImageFont.truetype(next(f for f in (['/usr/share/fonts/liberation/LiberationSerif-Bold.ttf', '/usr/share/fonts/liberation/LiberationSerif-Regular.ttf', '/usr/share/fonts/liberation/LiberationSans-Bold.ttf'][k], *FALL) if os.path.exists(f)), s)
FALL = [os.path.join(a, f) for a, _, L in os.walk('/usr/share/fonts') for f in sorted(L) if f.endswith('.ttf') and ('Bold' in f or 'Regular' in f)][:40]
burus = np.asarray(al('Paper003', 'Displacement', 1024), np.float32); burus = (burus - burus.min()) / (np.ptp(burus) + 1e-6)
KELIME = 'şehir belediye yol yeni sabah meydan pazar deniz hava yağmur açıldı başladı bugün yarın köprü okul park tren kitap sergi müze liman trafik mahalle rüzgâr güneş halk karar proje yıl gün saat bin ve ile için olan daha büyük küçük eski'.split()
def koy(ad, im, x, y, w=1, h=1, **o):
    """im hücreye sığar (en boy korunur); dolu yer [u0, v0, u1, v1] ile saklanır"""
    W, Y = int(w * H) - 8, int(h * H) - 8; f = min(W / im.width, Y / im.height); im = im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS); px, py = int(x * H) + 4, int(y * H) + 4; A.paste(im, (px, py)); YER.setdefault(ad, []).append(dict(r=[px / N, py / N, (px + im.width) / N, (py + im.height) / N], or_=round(im.width / im.height, 3), **o))
def eskit(im, sari=.12, kirli=.25, yirt=.0, kay=0):
    """kâğıdı buruştur, sarart, lekele, kenarından yırt"""
    a = np.asarray(im.convert('RGB'), np.float32) / 255; h, w = a.shape[:2]; b = np.asarray(Image.fromarray(np.roll(burus, kay * 97, 0)).resize((w, h)), np.float32); gy, gx = np.gradient(b * 60); g = np.clip(1 + (gx + gy) * .22, .72, 1.25); r = np.random.default_rng(kay); n = np.asarray(Image.fromarray(r.random((9, 9), np.float32)).resize((w, h), Image.BICUBIC)); a *= g[..., None]; a *= 1 - sari * np.array([.1, .35, 1.]); a *= 1 - kirli * np.clip(n * 1.7 - .6, 0, 1)[..., None] * np.array([.7, .85, 1.]); al_ = np.ones((h, w), np.float32)
    if yirt:
        k = np.asarray(Image.fromarray(r.random((14, 14), np.float32)).resize((w, h), Image.BICUBIC)) * .7 + np.asarray(Image.fromarray(r.random((70, 70), np.float32)).resize((w, h), Image.BICUBIC)) * .3; yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h); al_ = (e > yirt * k * .5).astype(np.float32)
    return Image.fromarray((np.clip(np.dstack([a, al_]), 0, 1) * 255).astype(np.uint8), 'RGBA')
def satir(d, x, y, w, h, s=9, f=None, c=(40, 40, 42)):
    f = f or FN(s, 1)
    while y + s < h:
        t = ''
        while d.textlength(t, font=f) < w - 12: t += R.choice(KELIME) + ' '
        while d.textlength(t, font=f) > w: t = t[:-1]
        d.text((x, y), t, font=f, fill=c); y += int(s * 1.22)
def resim(w, h, t):   # tramlı siyah beyaz haber fotoğrafı: ufuk, bina silueti, ağaç
    r = random.Random(t); im = Image.new('L', (w, h), 190); d = ImageDraw.Draw(im); y = int(h * .62)
    for i in range(y): d.line([(0, i), (w, i)], fill=int(225 - 60 * i / y))
    x = 0
    while x < w: b = r.randint(w // 14, w // 6); q = r.randint(h // 6, int(h * .5)); c = r.randint(60, 130); d.rectangle([x, y - q, x + b, y], fill=c); [d.rectangle([a, e, a + 3, e + 4], fill=c + 45) for a in range(x + 4, x + b - 4, 9) for e in range(y - q + 5, y - 5, 11)]; x += b
    d.rectangle([0, y, w, h], fill=95); [d.ellipse([a, h * .5, a + w * .06, h * .95], fill=r.randint(25, 60)) for a in (r.randint(0, w) for _ in range(5))]; im = im.filter(ImageFilter.GaussianBlur(1.1)); a = np.asarray(im, np.float32) + np.random.default_rng(t).normal(0, 12, (h, w)); return Image.fromarray(np.clip(a, 20, 235).astype(np.uint8)).convert('RGB')
def gazete(t, w=760, h=1000):
    im = Image.new('RGB', (w, h), (214, 209, 196)); d = ImageDraw.Draw(im); bas = ['ŞEHİR POSTASI', 'SABAH YELİ', 'MEYDAN'][t % 3]; f = FN(92 if len(bas) < 12 else 76); d.text(((w - d.textlength(bas, font=f)) / 2, 18), bas, font=f, fill=(30, 28, 30)); d.line([(24, 128), (w - 24, 128)], fill=(40, 40, 40), width=4); d.text((28, 134), 'Günlük bağımsız gazete', font=FN(17, 1), fill=(50, 50, 50)); d.line([(24, 160), (w - 24, 160)], fill=(40, 40, 40), width=2)
    M = [['Köprü yeniden açıldı', 'Yağmur geri dönüyor'], ['Liman büyüyor', 'Pazar yeri taşındı'], ['Eski tren yola çıktı', 'Okullar yarın açık']][t % 3]; d.text((28, 172), M[0], font=FN(62), fill=(24, 24, 26)); im.paste(resim(460, 300, t), (28, 256)); satir(d, 28, 566, 220, h - 20); satir(d, 262, 566, 226, h - 20); satir(d, 506, 256, 226, 560); d.text((506, 572), M[1][:16], font=FN(30), fill=(24, 24, 26)); satir(d, 506, 612, 226, 800); im.paste(resim(226, 150, t + 9), (506, 812)); return im
def el(t, w=420, h=600):
    im = Image.new('RGB', (w, h), [(196, 58, 40), (34, 92, 140), (226, 178, 52), (60, 120, 74)][t % 4]); d = ImageDraw.Draw(im); a, b = [('BÜYÜK', 'İNDİRİM'), ('KONSER', 'MEYDANDA'), ('TAZE', 'EKMEK'), ('KİRALIK', 'DAİRE')][t % 4]; c = (250, 246, 232) if t % 4 != 2 else (60, 30, 20)
    for i, s in enumerate((a, b)): f = FN(82 if len(s) < 7 else 62, 2); d.text(((w - d.textlength(s, font=f)) / 2, 50 + i * 100), s, font=f, fill=c)
    d.rectangle([36, 280, w - 36, 440], fill=c); satir(d, 48, 292, w - 96, 436, 20, c=(50, 50, 50)); satir(d, 40, 470, w - 80, h - 20, 17, c=c); return im
def sarma(t, w=512, h=512):   # silindire sarılan etiket: kutu, bardak, şişe
    c0, c1, y = [((176, 30, 28), (240, 236, 226), 'KOLA'), ((28, 104, 66), (236, 226, 190), 'SODA'), ((236, 232, 222), (112, 66, 38), 'KAHVE'), ((214, 206, 190), (30, 60, 110), 'ÇAY')][t]; im = Image.new('RGB', (w, h), c0); d = ImageDraw.Draw(im)
    if t < 2: d.polygon([(0, h * .62), (w, h * .40), (w, h * .58), (0, h * .80)], fill=c1); d.rectangle([0, 0, w, 24], fill=(172, 174, 176)); d.rectangle([0, h - 24, w, h], fill=(172, 174, 176))
    else: d.rectangle([0, h * .34, w, h * .72], fill=c1)
    for x in (.04, .54): f = FN(66, 2); d.text((w * x, h * (.16 if t < 2 else .42)), y, font=f, fill=c1 if t < 2 else c0)
    return im
def parca(ad, esik=100, enaz=2500):   # taranmış setten tek tek parçalar
    from collections import deque
    c = np.asarray(al(ad)); a = np.asarray(al(ad, 'Opacity')); k = np.asarray(Image.fromarray(a).resize((a.shape[1] // 8, a.shape[0] // 8))) > esik; g = np.zeros(k.shape, bool); L = []
    for y, x in zip(*np.nonzero(k)):
        if g[y, x]: continue
        q = deque([(y, x)]); g[y, x] = 1; b = [y, x, y, x]; n = 0
        while q:
            i, j = q.popleft(); n += 1; b = [min(b[0], i), min(b[1], j), max(b[2], i), max(b[3], j)]
            for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= u < k.shape[0] and 0 <= v < k.shape[1] and k[u, v] and not g[u, v]: g[u, v] = 1; q.append((u, v))
        if n * 64 < enaz: continue
        y0, x0, y1, x1 = max(0, b[0] * 8 - 8), max(0, b[1] * 8 - 8), (b[2] + 1) * 8 + 8, (b[3] + 1) * 8 + 8; L.append(Image.fromarray(np.dstack([c[y0:y1, x0:x1], np.where(a[y0:y1, x0:x1] > esik, 255, 0)]).astype(np.uint8), 'RGBA'))
    return L
def kurut(im, t):   # yeşil yaprak -> kuru kahverengi, sarı
    a = np.asarray(im, np.float32).copy(); l = a[..., 1:2] / 255; h = [(124, 98, 72), (146, 124, 84), (92, 74, 58), (126, 90, 68), (116, 108, 78)][t % 5]; a[..., :3] = np.clip(np.array(h) * (l * 1.15 + .10), 0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA')
for t in range(3): koy('gazete', eskit(gazete(t), .08, .3, .05 if t else .02, t), t * 2, 0, 2, 2)
koy('gazete', eskit(gazete(4).crop((0, 380, 760, 1000)), .14, .4, .22, 7), 6, 0, 2, 2)
for t in range(4): koy('brosur', eskit(el(t), .06, .3, .03, 11 + t), t, 2, 1, 1)
for t in range(2): f = Image.new('RGB', (300, 620), (228, 226, 220)); satir(ImageDraw.Draw(f), 22, 24, 250, 600, 22, c=(90, 90, 100)); koy('fis', eskit(f, .05, .25, .02, 21 + t), 4 + t * .5, 2, .5, 1)
f = Image.new('RGB', (500, 500), (226, 224, 218)); koy('mendil', eskit(f, .04, .25, .25, 31), 5, 2); f = Image.new('RGB', (500, 500), (208, 210, 206)); koy('poset', eskit(f, 0, .12, .28, 35), 6, 2); koy('poset', eskit(Image.new('RGB', (500, 500), (62, 96, 132)), 0, .1, .3, 36), 7, 2)
for t in range(4): koy('kutu' if t < 2 else 'bardak', eskit(sarma(t), .02, .3, 0, 41 + t), t, 3)
f = Image.new('RGB', (512, 512), (120, 150, 120)); d = ImageDraw.Draw(f); d.rectangle([0, 170, 512, 350], fill=(222, 226, 222)); d.text((40, 215), 'MADEN SUYU', font=FN(66, 2), fill=(30, 90, 70)); d.rectangle([0, 0, 512, 60], fill=(40, 110, 70)); koy('sise', eskit(f, 0, .2, 0, 51), 4, 3)
f = Image.new('RGB', (256, 256), (222, 216, 204)); d = ImageDraw.Draw(f); d.rectangle([0, 168, 256, 256], fill=(196, 132, 66)); d.rectangle([0, 0, 256, 26], fill=(52, 48, 46)); koy('izmarit', eskit(f, .1, .5, 0, 61), 5, 3, .5, .5)
for i, p in enumerate(sorted(parca('CardboardSet001', enaz=6000), key=lambda p: -p.width * p.height)[:10]): koy('karton', p, i % 8, 4 + i // 8)
Y = [p for ad in ('LeafSet016', 'LeafSet024', 'LeafSet029') for p in parca(ad)[:7]]
for i, p in enumerate(Y[:22]): koy('yaprak', kurut(p, i), 2 + (i % 12) * .5 if i < 12 else ((i - 12) % 16) * .5, 5 + (i // 12) * .5 if i < 12 else 6, .5, .5)
# saydam yerin rengi komşudan: küçük boylarda kenar kararmasın
a = np.asarray(A, np.float32); c, w = a[..., :3].copy(), (a[..., 3:] > 0).astype(np.float32); s, t = c * w, w
for k in (2, 6, 18): b = lambda x: np.stack([np.asarray(Image.fromarray(np.clip(x[..., i], 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(k)), np.float32) for i in range(x.shape[2])], -1); q, z = b(c * w), b(w * 255) / 255; m = (w == 0) & (z > .01); c = np.where(m, q / np.maximum(z, .01), c); w = np.maximum(w, m.astype(np.float32))
Image.fromarray(np.dstack([np.clip(c, 0, 255), a[..., 3:]]).astype(np.uint8), 'RGBA').save(O + '/cop_a.png'); json.dump(YER, open(O + '/cop.json', 'w')); print({k: len(v) for k, v in YER.items()})
