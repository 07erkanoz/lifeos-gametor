"""Harita üretimi: yükseklik, yol/dere oyma, zemin ağırlıkları, yerleşim ve bitki serpme. Yalnız numpy; Blender dışında da çalışır."""
import numpy as np, math, json, os
import yol
from yol import bul
import maps as _maps
MAPS = _maps.MAPS
# Oyuna özgü ayarlar maps.py içindeki AYAR sözlüğünden gelir; burada motorun varsayılanları
_A = getattr(_maps, 'AYAR', {})
TABAN = _A.get('taban', {})            # bina adı -> düz zemin yarıçapı (varsayılan 3.0)
YOLPAYI = {**dict(stump=2.0, log=2.6, tree=1.0, pinecone=1.0, pencil=2.2, bottlecap=1.2, fence=.75, sign=.5), **_A.get('yolpayi', {})}   # nesne -> yola en az uzaklık
DURAK = _A.get('durak', 'button'); LAMBA = _A.get('lamba', None if _A.get('dunya') == 'acik' else 'lamp')   # durak ve yol lambası varlıkları (None: yok)

ACIK = _A.get('dunya', 'maket') == 'acik'   # 'maket': masa üstünde çerçeveli tepsi; 'acik': gökyüzü altında ufka uzanan arazi
ZEMIN = list(_A.get('zeminler', ['moss', 'dirt', 'pebbles', 'litter']))   # dört yuva: ana, yol, kıyı/çakıl, çeşitleme
VARS = dict(tone='moss', density=.36, engebe=5.5, hills=[], roads=[], stream=[], stream_w=2.4, level=(0., -.4), props=[])

def _h(ix, iy, seed):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 1442695040888963) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
def vnoise(x, y, seed=0):
    ix, iy = np.floor(x), np.floor(y); fx, fy = x - ix, y - iy; u, v = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)
    return (_h(ix, iy, seed) * (1 - u) + _h(ix + 1, iy, seed) * u) * (1 - v) + (_h(ix, iy + 1, seed) * (1 - u) + _h(ix + 1, iy + 1, seed) * u) * v
def fbm(x, y, oct=4, seed=0):
    s = 0; a = 1; t = 0
    for i in range(oct): s = s + a * vnoise(x * 2 ** i + 17.3 * i, y * 2 ** i - 9.1 * i, seed + i); t += a; a *= .5
    return s / t
def cells(x, y, seed=0, jit=.85):
    ix, iy = np.floor(x), np.floor(y); d1 = np.full(x.shape, 9.); d2 = d1.copy(); r = np.zeros(x.shape)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy; d = np.hypot(x - cx - .5 - (_h(cx, cy, seed) - .5) * jit, y - cy - .5 - (_h(cx, cy, seed + 7) - .5) * jit); m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d)); r = np.where(m, _h(cx, cy, seed + 13), r); d1 = np.where(m, d, d1)
    return d1, d2, r
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def spline(P, closed=False, step=.5):
    P = np.array(P, float); n = len(P); out = []
    for i in range(n if closed else n - 1):
        g = (lambda j: P[j % n]) if closed else (lambda j: P[max(0, min(n - 1, j))]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); m = max(2, int(np.hypot(*(c - b)) / step))
        for k in range(m): t = k / m; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    if not closed: out.append(P[-1])
    return np.array(out)
def nearest(X, Y, L):
    """en yakın örnek noktası: (mesafe, indeks)"""
    f = X.ravel(); g = Y.ravel(); D = np.empty(len(f)); I = np.empty(len(f), int)
    for s in range(0, len(f), 20000):
        d = (f[s:s + 20000, None] - L[None, :, 0]) ** 2 + (g[s:s + 20000, None] - L[None, :, 1]) ** 2; i = d.argmin(1); I[s:s + 20000] = i; D[s:s + 20000] = np.sqrt(d[np.arange(len(i)), i])
    return D.reshape(X.shape), I.reshape(X.shape)

class World:
    N = 481
    def __init__(s, name):
        c = s.c = {**VARS, **MAPS[name]}; s.name = name; S = c['size']; s.kuru = not c['stream']
        if s.kuru: c.update(stream=[(-S, 6 * S), (0, 6 * S), (S, 6 * S)], level=(-60., -60.), pond=(0, 6 * S, 1))   # susuz harita: dere arazinin çok dışında ve altında
        elif not c.get('pond'): c['pond'] = (*c['stream'][len(c['stream']) // 2], .1)
        S = c['size']; s.S = S; sd = c['seed']; s.ax = np.linspace(-S / 2, S / 2, s.N); s.X, s.Y = X, Y = np.meshgrid(s.ax, s.ax); s.R = np.random.RandomState(sd)
        # ham arazi
        H = (fbm(X / 22, Y / 22, 4, sd) - .5) * c.get('engebe', 5.5)
        for hx, hy, hh, hr in c['hills']: H += hh * np.exp(-((X - hx) ** 2 + (Y - hy) ** 2) / (2 * (hr * .55) ** 2))
        if c.get('kumul'): a_, l_ = c['kumul']; u_ = (X * .8 + Y * .6) / l_ + 1.6 * fbm(X / 26, Y / 26, 3, sd + 5); f_ = u_ - np.floor(u_); H += a_ * (np.where(f_ < .72, ss(0, .72, f_), ss(1, .72, f_)) - .4) * (.4 + 1.1 * fbm(X / 30, Y / 30, 2, sd + 6))   # kumul: (yükseklik, dalga boyu)
        kn = np.maximum(abs(X), abs(Y)); H = H * ss(S / 2, S / 2 - c.get('kenar', 12), kn) if ACIK else H + 1.6 * ss(S / 2 - 16, S / 2, kn)
        # dere
        st = s.stream = spline(c['stream'], step=.6); t = np.linspace(0, 1, len(st)); s.slevel = c['level'][0] + (c['level'][1] - c['level'][0]) * ss(0, 1, t)
        ds, i = nearest(X, Y, st); lvl = s.slevel[i]; wob = (fbm(X / 5, Y / 5, 3, sd + 50) - .5) * 1.6; px, py, pr = c['pond']; dp = np.hypot(X - px, Y - py); w = c['stream_w']
        # gölet düz seviyede
        kp = int(np.hypot(st[:, 0] - px, st[:, 1] - py).argmin()); pl = s.slevel[kp]; near = np.hypot(st[:, 0] - px, st[:, 1] - py) < pr + 1.; s.slevel[near] = pl; f_, l_ = np.where(near)[0][[0, -1]]; s.slevel[:f_] = np.maximum(s.slevel[:f_], pl + .0); s.slevel[l_ + 1:] = np.minimum(s.slevel[l_ + 1:], pl); 
        k_ = np.ones(9) / 9; s.slevel = np.convolve(np.pad(s.slevel, 4, 'edge'), k_, 'valid'); lvl = s.slevel[i]
        e = np.minimum(ds - w, dp - pr) + wob; s.wedge = e; lvl = np.where(dp < pr + 1, pl, lvl); s.level = lvl
        bank = lvl + .45 + .16 * np.clip(e, 0, 9) ** 1.25; bed = lvl - .25 - .75 * ss(0, -2.0, e) - .45 * ss(-3, -7, e)
        k = ss(9, 1.2, e); H = H * (1 - k) + np.where(H < bank, H * .25 + bank * .75, np.minimum(H, bank + (H - bank) * .35)) * k; low = ss(1.1, -.3, e); H = H * (1 - low) + bed * low
        s.Hb = H.copy()
        s.pads = []
        # yollar
        s.roads = []; s.bridges = []; W = np.zeros_like(X); D_ = np.full(X.shape, 99.); fords = [(f['road'], *f['at']) for f in c.get('fords', [])]
        s.H = H
        for ri, r in enumerate(c['roads']):
            P = spline(r['pts'], r['closed'], .5); z = s.h(P[:, 0], P[:, 1]); wat = s.samp(s.level, P[:, 0], P[:, 1]); ed = s.samp(s.wedge, P[:, 0], P[:, 1]); z = np.where(ed < 3, np.maximum(z, wat + .95), z)
            isf = np.zeros(len(P)); s.pads = []
            for fr, fx, fy in fords:
                if fr == ri: isf = np.maximum(isf, ss(7.5, 4.0, np.hypot(P[:, 0] - fx, P[:, 1] - fy)))
            z = z * (1 - isf) + (wat - .16) * isf
            z = z[:]; m = 15; kern = np.hanning(m + 2)[1:-1]; kern /= kern.sum()
            for _ in range(3): z = np.convolve(np.r_[z[-7:], z, z[:7]] if r['closed'] else np.pad(z, 7, 'edge'), kern, 'valid')
            brs = [b for b in c.get('bridges', []) if b['road'] == ri]; ii = np.arange(len(z))
            def lip(z, sl):   # eğim sınırı: alt ve üst Lipschitz zarflarının ortalaması
                D = np.abs(ii[:, None] - ii[None]); D = np.minimum(D, len(z) - D) if r['closed'] else D; return ((z[None] + D * sl * .5).min(1) + (z[None] - D * sl * .5).max(1)) / 2
            z = lip(z, .20)
            for b in brs:   # köprü: derenin tam üstünde, yola paralel
                j = np.where(np.hypot(P[:, 0] - b['at'][0], P[:, 1] - b['at'][1]) < 7)[0]; j = j[ed[j].argmin()]
                a0, a1 = P[(j - 5) % len(P)], P[(j + 5) % len(P)]; d = (a1 - a0) / np.hypot(*(a1 - a0)); zb = float(wat[j]) + 1.0; rel = (P - P[j]) @ d; perp = np.abs((P - P[j]) @ np.array([-d[1], d[0]])); q = (np.abs(rel) < 12) & (perp < 5); q = (np.abs(rel) < 22) & (perp < 9); kk = ss(20, 5.6, np.abs(rel)) * q; z = z * (1 - kk) + zb * kk
                s.bridges.append(dict(x=float(P[j, 0]), y=float(P[j, 1]), z=zb, yaw=math.atan2(-d[0], d[1])))
            if ri: # ana yola bağlanan uçlarda kotu eşitle
                for end in (0, -1):
                    for q in s.roads:
                        dd = np.hypot(q['P'][:, 0] - P[end, 0], q['P'][:, 1] - P[end, 1]); jj = dd.argmin()
                        if dd[jj] < 1.5: a = np.hypot(P[:, 0] - P[end, 0], P[:, 1] - P[end, 1]); kk = ss(16, 1.5, a); z = z * (1 - kk) + q['z'][jj] * kk
            s.roads.append(dict(P=P, z=z, F=np.arange(0, len(P) - (0 if r['closed'] else 1), .2), w=r['w'], closed=r['closed']))
        # teslim alanları: yol profili düğme çevresinde düzleştirilir
        dl = list(c.get('duraklar', []))   # binası olmayan duraklar: verildiği yerde durur; yol yakınsa onun kotuna oturur
        for p in list(c.get('places', [])) + dl:
            x, y = p['at']; fx, fy = p.get('face', p['at'])
            if not s.roads: s.pads.append(dict(id=p['id'], x=float(x), y=float(y), z=float(s.h(x, y)))); continue
            if p in dl: fx, fy = x, y
            rr = min((np.hypot(r['P'][:, 0] - fx, r['P'][:, 1] - fy).min(), i) for i, r in enumerate(s.roads))[1]; r = s.roads[rr]; j = np.hypot(r['P'][:, 0] - fx, r['P'][:, 1] - fy).argmin(); q = r['P'][j]; n = np.array([x, y]) - q; u = np.hypot(*n); yak = u < r['w'] / 2 + 1.5; px_, py_ = (x, y) if p in dl else q + n / u * .9; zp = float(r['z'][j]) if yak or p not in dl else float(s.h(x, y)); s.pads.append(dict(id=p['id'], x=float(px_), y=float(py_), z=zp))
            if p in dl and not yak: continue
            for r2 in s.roads: a = np.hypot(r2['P'][:, 0] - px_, r2['P'][:, 1] - py_); kk = ss(13, 3.2, a) * np.min([np.ones(len(a))] + [ss(5.8, 9., np.hypot(r2['P'][:, 0] - b['x'], r2['P'][:, 1] - b['y'])) for b in s.bridges], 0); r2['z'] = r2['z'] * (1 - kk) + zp * kk
        for ri, r in enumerate(s.roads):   # son eğim gevşetmesi: sabit noktalar (köprü, teslim alanı, sığ geçit) korunur
            P, z = r['P'], r['z']; pin = np.zeros(len(P), bool)
            for b in s.bridges: pin |= np.hypot(P[:, 0] - b['x'], P[:, 1] - b['y']) < 5.8
            for q in s.pads: pin |= np.hypot(P[:, 0] - q['x'], P[:, 1] - q['y']) < 3.0
            for fr, fx, fy in fords: pin |= np.hypot(P[:, 0] - fx, P[:, 1] - fy) < 4.5
            for _ in range(700):
                n1 = np.roll(z, -1); p1 = np.roll(z, 1)
                if not r['closed']: n1[-1] = z[-1]; p1[0] = z[0]
                st_ = np.maximum(abs(n1 - z), abs(z - p1)) > .15
                if not (st_ & ~pin).any(): break
                for _k in range(8): st_ |= np.roll(st_, 1) | np.roll(st_, -1)
                z = np.where(st_ & ~pin, .5 * z + .25 * (n1 + p1), z)
            r['z'] = z
        for ri in range(len(s.roads) - 1, -1, -1):
            r = s.roads[ri]; n_ = len(r['P']); f = r['F']; i0 = f.astype(int); t_ = f - i0; i1 = (i0 + 1) % n_; Pf = r['P'][i0] * (1 - t_)[:, None] + r['P'][i1] * t_[:, None]; zf = r['z'][i0] * (1 - t_) + r['z'][i1] * t_; d, i = nearest(X, Y, Pf); r['d'] = d; zr = zf[i]; wn = (fbm(X / 3, Y / 3, 3, sd + 9) - .5) * .9; w_ = r['w']; k = ss(w_ + 3.6, w_ + .1, d)
            isbr = np.zeros(X.shape, bool)
            for b, cb in zip(s.bridges, c.get('bridges', [])):
                rel = (X - b['x']) * -math.sin(b['yaw']) + (Y - b['y']) * math.cos(b['yaw']); per = (X - b['x']) * math.cos(b['yaw']) + (Y - b['y']) * math.sin(b['yaw']); isbr |= (abs(rel) < 5.0) & (abs(per) < 6)
            k = np.where(isbr, 0, k); rut = -.07 * np.exp(-((d - .62) / .22) ** 2) + .03 * np.exp(-(d / .3) ** 2); H = H * (1 - k) + (zr + rut + (fbm(X * 1.3, Y * 1.3, 3, sd + 70) - .5) * .10) * k
            W = np.maximum(W, np.where(isbr, 0, ss(w_ + .55, w_ - .35, d + wn))); D_ = np.minimum(D_, d - w_)
        s.roadD = D_
        # binaların tabanı
        s.places = []; flat = np.zeros_like(X)
        info = lambda n: json.load(open(bul(f'assets/{n}.json')))
        for p in c.get('places', []):
            x, y = p['at']; fx, fy = p['face']; inf = info(p['id']); s.H = H; yaw = math.atan2(fy - y, fx - x) + math.pi / 2 - inf.get('front', 0)
            zr = float(s.h(np.array([x]), np.array([y]))[0]); 
            if p.get('wheel'):
                # değirmen: çark (-x yönü) dereye baksın
                d = np.hypot(st[:, 0] - x, st[:, 1] - y); j = d.argmin(); yaw = math.atan2(st[j, 1] - y, st[j, 0] - x) + math.pi; zr = float(s.slevel[j]) + .75
            fl = TABAN.get(p['id'], 3.0); d = np.hypot(X - x, Y - y); k = ss(fl + 2.6, fl, d) * (1 - low if p.get('wheel') else 1); H = H * (1 - k) + zr * k; flat = np.maximum(flat, ss(fl + 1.2, fl - .4, d))
            s.places.append(dict(id=p['id'], name=p['name'], x=x, y=y, z=zr, yaw=yaw, s=1.0))
        for q in s.pads: d = np.hypot(X - q['x'], Y - q['y']); k = ss(5.5, 2.6, d); H = H * (1 - k) + q['z'] * k; W = np.maximum(W, ss(3.0, 2.2, d) * .9)
        s.H = H
        for p in s.places: p['z'] = float(s.h(np.array([p['x']]), np.array([p['y']]))[0]) - .02
        for b in s.pads: b['z'] = float(s.h(np.array([b['x']]), np.array([b['y']]))[0]) + .0
        # yosun yastıkları (yol, su ve bina dışında)
        free = ss(.3, 2.2, D_) * ss(.2, 2.5, e) * (1 - flat)
        for b in s.bridges:
            rel = (X - b['x']) * -math.sin(b['yaw']) + (Y - b['y']) * math.cos(b['yaw']); per = (X - b['x']) * math.cos(b['yaw']) + (Y - b['y']) * math.sin(b['yaw']); free *= 1 - ss(8.5, 6.5, abs(rel)) * ss(3.4, 2.6, abs(per))
        for q in s.pads: free *= ss(2.6, 4.2, np.hypot(X - q['x'], Y - q['y']))
        d1, _, r1 = cells(X / 2.3 + fbm(X / 3, Y / 3, 2, 5) * .5, Y / 2.3, sd + 20); d3, _, r3 = cells(X / .95, Y / .95 + fbm(X / 2, Y / 2, 2, 8) * .4, sd + 21); dome = lambda d, r: np.sqrt(np.clip(1 - (d / .72) ** 2, 0, 1)) * r
        lit = ss(.50, .64, fbm(X / 9, Y / 9, 4, sd + 33) + (.09 if c['tone'] == 'autumn' else 0)); lit = np.maximum(lit, ss(3.5, 0., np.hypot(X - 999, Y))); s.cush = free * (1 - .75 * lit); H = H + c.get('yastik', 0 if ACIK else 1) * s.cush * (dome(d1, .25 + .75 * r1) * .72 + dome(d3, r3) * .24 - .1); s.H = H; s.free = free
        H = s.H = s.oturt(H, X, Y, sd)
        # zemin ağırlıkları: R yosun, G toprak yol, B çakıl, A yaprak döküntüsü
        peb = np.maximum(ss(1.15, .1, e + (fbm(X, Y, 2, 77) - .5) * .8), 0); peb = np.maximum(peb, .55 * W * ss(.52, .66, fbm(X / 6, Y / 6, 3, sd + 90))); lit = np.maximum(lit * free, ss(2.6, .8, D_) * ss(.45, .62, fbm(X / 4, Y / 4, 3, sd + 91)) * .9)
        gy, gx = np.gradient(H, s.ax[1] - s.ax[0]); s.nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); s.nx, s.ny = -gx * s.nz, -gy * s.nz; lit = np.maximum(lit, .8 * flat)
        lit = np.maximum(lit, ss(.25, .7, s.yigin) * .85)
        w3 = peb; w2 = W * (1 - w3); w4 = lit * (1 - w3 - w2).clip(0); w1 = (1 - w2 - w3 - w4).clip(0); s.splat = np.stack([w1, w2, w3, w4], -1).astype(np.float32); s.scatter()
    def oturt(s, H, X, Y, sd):
        """yapılar zemine oturur: altı düzlenir, dibinde rüzgârın yığdığı birikinti olur. AYAR['birikinti'] = (yükseklik, genişlik) ya da None"""
        bi = _A.get('birikinti', (.13, .75) if ACIK else None); z0 = s.pads[0]['z'] if s.pads else 0.; A = [q for q in s.c['props'] if len(q) > 5]; s.yigin = np.zeros_like(H)
        if not A: return H
        bil = {}; dz = np.full(H.shape, 9.); yi = np.zeros_like(H); ort = np.zeros_like(H); ru = _A.get('ruzgar', (.8, .6))
        for n, x, y, a, k, z in A:
            if n not in bil: f = bul(f'assets/{n}.json'); bil[n] = json.load(open(f)) if os.path.exists(f) else {}
            B = [b for b in bil[n].get('boxes', [])] + [(c[0], c[1], c[2], c[2]) for c in bil[n].get('cyl', [])]; ca, sa = math.cos(a), math.sin(a); u, v = ((X - x) * ca + (Y - y) * sa) / k, (-(X - x) * sa + (Y - y) * ca) / k
            for b in B:
                if len(b) > 5 and b[5] * k + z < .2: dz = np.minimum(dz, np.maximum(np.abs(u - b[0]) - b[2], np.abs(v - b[1]) - b[3]) * k); continue   # döşeme: birikinti yapmaz
                if len(b) > 5 and b[4] * k + z > .4 and z < 1: continue   # kapı üstü gibi yerden kesik parça
                qx, qy = np.abs(u - b[0]) - b[2], np.abs(v - b[1]) - b[3]; d = (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)) * k
                if z > 1: ort = np.maximum(ort, ss(.3, -.3, d)); continue
                dz = np.minimum(dz, d)
                if bi and max(b[2], b[3]) * k > .25: yon = ((X - x) * ru[0] + (Y - y) * ru[1]) / (np.hypot(X - x, Y - y) + .5); w_ = bi[1] * (.55 + .9 * vnoise(X * .9, Y * .9, sd + 61)); yi = np.maximum(yi, np.exp(-(np.maximum(d, 0) / w_) ** 2) * (.55 - .45 * yon))
        k = ss(6., 1.2, dz); H = H * (1 - k) + z0 * k
        if bi: s.yigin = yi * (.35 + .9 * fbm(X * .8, Y * .8, 2, sd + 60)) * (1 - .8 * ort); H = H + bi[0] * s.yigin - .02 * ss(2., 0, dz) * (1 - s.yigin)
        return H
    def samp(s, F, x, y):
        g = (s.N - 1) / s.S; u = np.clip((np.asarray(x) + s.S / 2) * g, 0, s.N - 1.001); v = np.clip((np.asarray(y) + s.S / 2) * g, 0, s.N - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
        return (F[j, i] * (1 - a) + F[j, i + 1] * a) * (1 - b) + (F[j + 1, i] * (1 - a) + F[j + 1, i + 1] * a) * b
    def h(s, x, y): return s.samp(s.H, x, y)
    def scatter(s):
        # elle yerleştirilen objeler yola taşıyorsa yoldan uzağa itilir
        EX = YOLPAYI; gy, gx = np.gradient(s.roadD, s.ax[1] - s.ax[0]); out = []
        # props: (ad, x, y, açı, ölçek[, kot]); kot verilirse nesne yoldan itilmez, ilk durağın kotuna göre o yüksekliğe konur (platformlar)
        z0 = s.pads[0]['z'] if s.pads else 0.; s.kotlu = [(q[0], q[1], q[2], q[3], q[4], z0 + q[5]) for q in s.c['props'] if len(q) > 5]
        for n, x, y, a, k in [q for q in s.c['props'] if len(q) == 5]:
            for _ in range(60):
                d = float(s.samp(s.roadD, x, y)); need = EX.get(n, 1.) * k + .75
                if d >= need: break
                g = np.array([float(s.samp(gx, x, y)), float(s.samp(gy, x, y))]); g /= np.hypot(*g) + 1e-6; x, y = np.clip(np.array([x, y]) + g * .2, 3 - s.S / 2, s.S / 2 - 3)
            out.append((n, float(x), float(y), a, k))
        s.cprops = out
        R = s.R; S = s.S; dens = s.c['density']; aut = s.c['tone'] == 'autumn'; I = s.inst = {}; w = lambda k, x, y: s.samp(s.splat[..., k], x, y)
        clear = [(p['x'], p['y'], 3.9) for p in s.places] + [(p['x'], p['y'], 3.0) for p in s.pads] + [(x, y, {'stump': 1.6, 'tree': .8, 'log': 1.4}.get(n, 1.) * k) for n, x, y, a, k in s.cprops]
        for b in s.bridges: clear += [(b['x'] - math.sin(b['yaw']) * t, b['y'] + math.cos(b['yaw']) * t, 2.7) for t in (-5, -2.5, 0, 2.5, 5)]
        cl = np.array(clear or [(1e6, 1e6, 0.)]); bitki = s.c.get('bitki', {})   # bitki: tür -> yoğunluk çarpanı
        se = s.c.get('serit')   # serit=(y0, y1): yandan bakışlı oyunda bitki yalnız görünen kuşağa serpilir, aynı sayı daha sık durur
        def pts(n, margin=1.2): p = (R.rand(int(n), 2) - .5) * (S - margin * 2); return p[:, 0], (se[0] + (p[:, 1] / (S - margin * 2) + .5) * (se[1] - se[0])) if se else p[:, 1]
        def ok(x, y, pad=0): return (np.hypot(x[:, None] - cl[None, :, 0], y[:, None] - cl[None, :, 1]) > cl[None, :, 2] + pad).all(1)
        def put(name, x, y, sc, tilt=.5, sink=0., yaw=None, jt=.1):
            n = len(x); z = s.h(x, y) - sink * sc; nx, ny = s.samp(s.nx, x, y) * tilt + R.normal(size=n) * jt, s.samp(s.ny, x, y) * tilt + R.normal(size=n) * jt; a = np.stack([x, y, z, R.rand(n) * 2 * math.pi if yaw is None else yaw, nx, ny, sc], 1).astype(np.float32); I[name] = np.concatenate([I[name], a]) if name in I else a
        # kayalar: dere kıyısı + serpme (küçük/orta/büyük)
        placed = []
        for cnt, lo, hi, pad in ((70, 1.5, 3.0, 2.2), (260, .7, 1.4, 1.1), (900, .22, .6, .25)):
            x, y = pts(cnt * 9); e = s.samp(s.wedge, x, y); d = s.samp(s.roadD, x, y); pr = np.where(np.abs(e - .3) < 1.6, 1., .10 if lo < 1 else .16); k = ok(x, y, pad) & (d > pad) & (R.rand(len(x)) < pr); x, y = x[k][:cnt * 3], y[k][:cnt * 3]; keep = []
            for i in range(len(x)):
                if len(keep) >= cnt * dens * (1.25 if aut else 1) * s.c.get('kaya', 1): break
                sc = R.uniform(lo, hi)
                if all((x[i] - a) ** 2 + (y[i] - b) ** 2 > ((sc + c_) * .85) ** 2 for a, b, c_ in placed): placed.append((x[i], y[i], sc)); keep.append((x[i], y[i], sc))
                if len(keep) >= cnt * dens * (1.25 if aut else 1) * s.c.get('kaya', 1): break
            K = np.array(keep)
            for t in range(6) if len(keep) else []:
                q = K[t::6]
                if len(q): put(f'rock{t}', q[:, 0], q[:, 1], q[:, 2], .35, .22)
        rk = np.array([p for p in placed if p[2] > .6]).reshape(-1, 3); s.rocks = rk
        def norock(x, y, f=.8): return (np.hypot(x[:, None] - rk[None, :, 0], y[:, None] - rk[None, :, 1]) > rk[None, :, 2] * f).all(1)
        clump = lambda x, y, sc, sd, a, b: ss(a, b, fbm(x / sc, y / sc, 3, s.c['seed'] + sd))
        def veg(name, n, prob, lo, hi, road=.5, wet=.7, tilt=.4, pad=0, jt=.12, sink=.02, rocks=True):
            x, y = pts(n * dens * bitki.get(name, bitki.get('*', 1))); k = (s.samp(s.roadD, x, y) > road) & (s.samp(s.wedge, x, y) > wet) & (R.rand(len(x)) < prob(x, y)); x, y = x[k], y[k]; k = ok(x, y, pad)
            if rocks: k &= norock(x, y)
            x, y = x[k], y[k]
            if len(x): put(name, x, y, R.uniform(lo, hi, len(x)) ** 1., tilt, sink, None, jt)
        veg('fernA', 1500, lambda x, y: clump(x, y, 11, 100, .5, .62) * .55, .75, 1.7, 1.7, 1.0, .3, .3); veg('fernB', 1100, lambda x, y: clump(x, y, 9, 101, .5, .64) * .55, .6, 1.35, 1.4, .8, .3, .3)
        veg('clover', 5200 if not aut else 2600, lambda x, y: clump(x, y, 6, 102, .5, .64) * .8, .6, 1.25, .5, .5); veg('grass', 7500, lambda x, y: np.maximum(clump(x, y, 7, 103, .5, .66) * .7, .55 * ss(2.4, .8, s.samp(s.wedge, x, y))), .6, 1.55, .45, .25)
        veg('flower', 1500, lambda x, y: clump(x, y, 8, 104, .54, .66) * .7, .7, 1.2, .8, .8); veg('spore', 3600, lambda x, y: w(0, x, y) * clump(x, y, 4, 105, .52, .62) * .8, .6, 1.2, .4, .6)
        veg('mushA', 260, lambda x, y: .16 + 0 * x, .8, 1.7, 1.2, .8, .3); veg('mushB', 420, lambda x, y: .22 + 0 * x, .6, 1.5, .9, .8, .3)
        veg('acorn', 260, lambda x, y: .22 + 0 * x, .8, 1.3, .8, .8, .3, sink=.12, jt=.5); veg('leafA', 1700 if not aut else 4200, lambda x, y: .25 + .5 * w(3, x, y), .8, 1.7, -.9, .5, .9, jt=.14, sink=-.03, rocks=False); veg('leafB', 1300 if not aut else 3800, lambda x, y: .25 + .5 * w(3, x, y), .7, 1.5, -.9, .5, .9, jt=.14, sink=-.03, rocks=False)
        veg('twig', 700, lambda x, y: .4 + 0 * x, .8, 1.6, .3, .5, .9, sink=-.02, jt=.05)
        # yosun saçağı: yoğun, kamera çevresinde çizilir
        veg('mossA', 230000, lambda x, y: w(0, x, y) * (.25 + .75 * clump(x, y, 3, 106, .4, .62)), .7, 1.35, .12, .35, .9, pad=-.45, jt=.16); veg('mossB', 150000, lambda x, y: np.maximum(w(0, x, y), .25 * w(3, x, y)) * clump(x, y, 4, 107, .42, .6), .7, 1.3, .12, .35, .9, pad=-.45, jt=.16)
        # oyuna özgü serpme: (varlık, adet, en küçük, en büyük ölçek[, {yol, su, egim, kume, bosluk, gomme}])
        for q in s.c.get('serp', []):
            n_, ad_, lo, hi = q[:4]; o = q[4] if len(q) > 4 else {}; ku = o.get('kume'); x, y = pts(ad_ * 6); k = (s.samp(s.roadD, x, y) > o.get('yol', .8)) & (s.samp(s.wedge, x, y) > o.get('su', .8)) & ok(x, y, o.get('bosluk', .4)) & norock(x, y); k &= R.rand(len(x)) < (clump(x, y, ku, 140, .5, .64) if ku else 1.); x, y = x[k][:ad_], y[k][:ad_]
            if len(x): put(n_, x, y, R.uniform(lo, hi, len(x)), o.get('egim', .3), o.get('gomme', .02))
        # öntanımlı objeler + yerleşik yapılar
        s.props = [dict(id=p['id'], x=p['x'], y=p['y'], z=p['z'], yaw=p['yaw'], s=p['s']) for p in s.places] + [dict(id='bridge', x=b['x'], y=b['y'], z=b['z'], yaw=b['yaw'], s=1.) for b in s.bridges]
        for n, x, y, a, k in s.cprops: s.props.append(dict(id=n, x=x, y=y, z=float(s.h(np.array([x]), np.array([y]))[0]) - (.12 if n in ('pinecone', 'pencil', 'bottlecap') else .05) * k, yaw=a, s=k))
        for n, x, y, a, k, z in s.kotlu: s.props.append(dict(id=n, x=float(x), y=float(y), z=float(z), yaw=float(a), s=float(k)))
        for q in s.pads if DURAK else []: s.props.append(dict(id=DURAK, x=q['x'], y=q['y'], z=q['z'] - .14, yaw=.3, s=1.15))
        # yol boyu kibrit lambaları
        if not s.roads: P = np.zeros((0, 2)); T = P
        else: r = s.roads[0]; P = r['P']; T = np.roll(P, -1, 0) - P; T /= np.hypot(T[:, 0], T[:, 1])[:, None]
        for i in range(10, len(P), 46) if LAMBA else []:
            sd = 1 if (i // 46) % 2 else -1; x, y = P[i] + np.array([-T[i, 1], T[i, 0]]) * sd * (r['w'] + .75)
            if s.samp(s.wedge, x, y) > 1.2 and all(np.hypot(x - a, y - b) > c_ for a, b, c_ in clear): s.props.append(dict(id=LAMBA, x=float(x), y=float(y), z=float(s.h(np.array([x]), np.array([y]))[0]) - .1, yaw=float(R.rand() * 6), s=1.05))
        for p in s.props: p['yer'] = round(float(s.h(p['x'], p['y'])), 3)
        import assets as _as, plants, yol; var = set(yol.varliklar(_as)) | set(plants.all_plants()); s.inst = {k: v for k, v in s.inst.items() if k in var}   # oyunun varlık listesinde olmayan türler atlanır
        if s.c.get('gorus'):   # yandan bakış: kamera tarafındaki bitki ve kaya, oyun hattına (y = 0) giden bakışı kapatmayacak boyda kalır (eğim = kamera yüksekliği / uzaklığı)
            BOY = dict(fernA=1.55, fernB=1.35, mushA=1.65, mushB=1.65, acorn=1.45, clover=.8, grass=1.3, flower=1.15); s.inst = {k: (v[~((v[:, 1] < 0) & (v[:, 6] * (BOY.get(k) or (1. if k.startswith('rock') else 0.)) > s.c['gorus'] * -v[:, 1] + .12))]) for k, v in s.inst.items()}
if __name__ == '__main__':
    import types; sys_ = __import__('sys'); sys_.modules['bpy'] = types.SimpleNamespace(types=types.SimpleNamespace(NodeSocket=int)); sys_.modules['bmesh'] = types.SimpleNamespace(); sys_.modules['mathutils'] = types.SimpleNamespace(Vector=0, Matrix=0, Euler=0, Quaternion=0)
    import sys, time; t = time.time(); w = World(sys.argv[1] if len(sys.argv) > 1 else yol.HARITALAR[0]); print(round(time.time() - t, 1), 's', {k: len(v) for k, v in w.inst.items()}, len(w.props), w.H.min(), w.H.max(), w.bridges)
    from PIL import Image; c = np.array([[90, 120, 30], [150, 110, 70], [130, 130, 135], [90, 60, 35]]); L = (w.nz * .3 - w.nx * .5 + w.ny * .5 + .6).clip(.2, 1.4)[..., None]; im = (w.splat @ c) * L; im = np.where((w.H < w.level - .0)[..., None] & (w.wedge < 1)[..., None], im * .4 + np.array([30, 80, 110]) * .7, im)
    im = np.repeat(np.repeat(im.clip(0, 255).astype(np.uint8)[::-1], 2, 0), 2, 1); from PIL import ImageDraw; I = Image.fromarray(im); d = ImageDraw.Draw(I); f = lambda x, y: ((x + w.S / 2) * 960 / w.S, (w.S / 2 - y) * 960 / w.S)
    for n, col, r in [('rock0', 'white', 1), ('fernA', 'lime', 1), ('grass', 'yellow', .3), ('clover', 'cyan', .3)]:
        for p in w.inst.get(n, []): q = f(p[0], p[1]); e = r * p[6] * 4; d.ellipse([q[0] - e, q[1] - e, q[0] + e, q[1] + e], outline=col)
    for p in w.props: q = f(p['x'], p['y']); d.text(q, p['id'], fill='red'); d.line([q, (q[0] + math.sin(p['yaw']) * 24, q[1] + math.cos(p['yaw']) * 24)], fill='red')
    for i, r in enumerate(w.roads):
        P = r['P']; dz = w.h(P[:, 0], P[:, 1]) - r['z']; br = np.min([np.full(len(P), 99.)] + [np.hypot(P[:, 0] - b['x'], P[:, 1] - b['y']) for b in w.bridges], 0) < 5.6; bad = (abs(dz) > .3) & ~br; [print('  köprü ucu', i, [round(float(w.h(b['x'] - math.sin(b['yaw']) * t, b['y'] + math.cos(b['yaw']) * t) - b['z']), 2) for t in (-6.2, -5.4, 5.4, 6.2)]) for b in w.bridges]; print('yol', i, 'kot sapması maks', round(float(abs(dz[~br]).max()), 2), 'sorunlu', [(round(float(P[j, 0])), round(float(P[j, 1]))) for j in np.where(bad)[0][::4]], 'binaya min', round(float(min([99.] + [np.hypot(P[:, 0] - p['x'], P[:, 1] - p['y']).min() for p in w.places])), 1))
    for r in w.roads: print('egim maks', round(np.abs(np.diff(r['z']) / .5).max(), 2), 'uzunluk', len(r['P']) / 2)
    I.save(f'{yol.WORK}/map_{w.name}.png')
