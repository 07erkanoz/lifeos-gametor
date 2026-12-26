"""Telefona hızlı kurulum: kurulu APK ile yenisi arasında yalnız değişen baytlar gönderilir, gerisi telefonda kurulu APK'dan kopyalanır.
Kullanım: telefon_kur.py <yeni.apk> <kurulu.apk'nın yerel kopyası> <paket adı>   (ADB_SERVER_SOCKET ortamdan okunur)
Kopya kurulu olanla aynı değilse (md5) kurmaz, hata verir."""
import sys, subprocess, zipfile, struct, hashlib, tempfile, os, time
yeni, eski, paket = sys.argv[1:4]; T = '/data/local/tmp/gtk'; PARCA = 6 << 20
def sh(k, s=30): return subprocess.run(['adb', 'shell', k], capture_output=True, text=True, timeout=s).stdout.strip()
A, B = open(eski, 'rb').read(), open(yeni, 'rb').read(); m = lambda b: hashlib.md5(b).hexdigest()
yol = sh(f'pm path {paket}').split('package:')[-1].strip(); assert yol, 'uygulama kurulu değil: önce tam kurulum gerek'
assert sh(f'md5sum {yol}').split()[0] == m(A), 'yerel kopya kurulu APK ile aynı değil'
def girdi(f, b):
    r = {}
    for i in zipfile.ZipFile(f).infolist(): o = i.header_offset; n, e = struct.unpack('<HH', b[o + 26:o + 30]); r[i.filename] = (o + 30 + n + e, i.compress_size, i.CRC, i.compress_type)
    return r
a, b = girdi(eski, A), girdi(yeni, B); ops, k = [], 0   # ops: ('k', eski konum, uzunluk) | ('g', yeni konum, uzunluk)
for ad, (o, n, crc, ct) in sorted(b.items(), key=lambda q: q[1][0]):
    e = a.get(ad)
    if n < 65536 or not e or e[1:] != (n, crc, ct) or A[e[0]:e[0] + n] != B[o:o + n]: continue
    if o > k: ops.append(('g', k, o - k))
    if ops and ops[-1][0] == 'k' and ops[-1][1] + ops[-1][2] == e[0]: ops[-1] = ('k', ops[-1][1], ops[-1][2] + n)
    else: ops.append(('k', e[0], n))
    k = o + n
if k < len(B): ops.append(('g', k, len(B) - k))
g = b''.join(B[o:o + n] for t, o, n in ops if t == 'g'); print(f'gönderilecek {len(g) / 1e6:.1f} MB / {len(B) / 1e6:.0f} MB, {len(ops)} parça', flush=True)
with tempfile.TemporaryDirectory() as D:
    sh(f'rm -rf {T}; mkdir -p {T}'); L = []
    for i in range(0, len(g), PARCA):
        f = f'{D}/g{i // PARCA:03d}'; open(f, 'wb').write(g[i:i + PARCA])
        for _ in range(20):
            try:
                subprocess.run(['adb', 'push', f, T + '/'], capture_output=True, timeout=30)
                if sh(f'md5sum {T}/{os.path.basename(f)}').split()[0] == m(g[i:i + PARCA]): break
            except (subprocess.TimeoutExpired, IndexError): pass
            time.sleep(2)
        else: sys.exit('aktarılamadı')
    s, p = [f'cat {T}/g* > {T}/hepsi'], 0
    for t, o, n in ops: s.append(f'tail -c +{(o if t == "k" else p) + 1} {yol if t == "k" else T + "/hepsi"} | head -c {n} >> {T}/a.apk'); p += n if t == 'g' else 0
    open(f'{D}/k.sh', 'w').write('\n'.join(s)); subprocess.run(['adb', 'push', f'{D}/k.sh', T + '/'], capture_output=True, timeout=30); sh(f'sh {T}/k.sh', 100)
    if sh(f'md5sum {T}/a.apk').split()[0] != m(B): sh(f'rm -rf {T}'); sys.exit('birleştirme tutmadı')
    r = subprocess.run(['adb', 'shell', f'pm install -r {T}/a.apk; k=$?; rm -rf {T}; exit $k'], capture_output=True, text=True, timeout=120); c = (r.stdout + r.stderr).strip()
    if r.returncode or 'Success' not in c: sys.exit('kurulamadı: ' + (c or f'çıkış kodu {r.returncode}'))
    print(c)
