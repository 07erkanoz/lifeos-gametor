"""Şehrin pişen varlıkları: hazır araç paketi (CC BY 4.0, künyede yazar adı) ve sokak eşyası (oyun.json kaynaklar)."""
from lib import *
from malzeme import *
from arac_paketi import FILO
from hazir_silah import tufek, tabanca
def mermi(k): k.lathe([(0, 0), (.02, .02), (.02, .5), (0, .6)], 6, (0, -.3, 0), (-math.pi / 2, 0, 0), glow('#ffd27a', 6.))
# çetenin elindeki silahlar uzaktan görünür: atlasta az yer kaplar
ASSETS = {**FILO, 'tufek': (512, tufek, 5000, .006, 'uv'), 'tabanca': (256, tabanca, 2500, .006, 'uv'), 'mermi': (64, mermi, 40, .01)}
