"""Proje yolları: motor hangi oyun için çalışıyorsa GAMETOR_PROJE onu gösterir (yoksa bulunulan klasör). bpy gerektirmez."""
import os, sys, json
MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PROJE = os.path.abspath(os.environ.get('GAMETOR_PROJE') or os.getcwd()); WORK = os.path.join(PROJE, 'work'); OUT = os.path.join(PROJE, 'public', 'assets'); ARAC = os.environ.get('GAMETOR_ARACLAR') or os.path.join(MOTOR, 'tools')
try: OYUN = json.load(open(os.path.join(PROJE, 'oyun.json')))
except FileNotFoundError: sys.exit(f'oyun.json yok: {PROJE} bir GameTor projesi değil')
HARITALAR = OYUN['haritalar']
for p in (os.path.join(PROJE, 'blender'), os.path.join(MOTOR, 'blender')):
    if p not in sys.path: sys.path.insert(0, p)
def bul(yol):
    """work/ içindeki pişmiş dosya; bu projede yoksa oyun.json 'paylasilan' klasörlerine bakar (ör. motorun ortak doğa varlıkları)"""
    for k in [WORK] + [os.path.join(PROJE, p) for p in OYUN.get('paylasilan', [])]:
        f = os.path.join(k, yol)
        if os.path.exists(f): return f
    return os.path.join(WORK, yol)
def varliklar(A):
    """assets.ASSETS'e blender/modeller.json içindeki alınmış modelleri (gametor al) ekler; "hammadde": true olan yalnız başka modelin parçasıdır, tek başına pişmez"""
    f = os.path.join(PROJE, 'blender', 'modeller.json')
    if os.path.exists(f):
        for ad, q in json.load(open(f)).items():
            if not q.get('hammadde'): A.ASSETS.setdefault(ad, (q.get('doku', 512), _alinan(q), q.get('ucgen', 1200), q.get('pay', .02)))
    return A.ASSETS
def _alinan(q):
    def kur(k): return k.model(os.path.join(PROJE, 'blender', q['dosya']), q.get('boy', 1.), q.get('yon', 0.), kati=q.get('kati'))
    kur.__doc__ = f"{q['dosya']} ({q.get('lisans', 'lisansı yazılmamış')})"; return kur
