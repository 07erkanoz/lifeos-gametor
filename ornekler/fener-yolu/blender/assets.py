"""Fener Yolu: 2.5B yandan bakış örneği. Robotu Zemberek'ten, böceği Böcek Avı'ndan alır; fener blender/modeller.json ile dışarıdan gelir."""
import os, importlib.util as U
from doga import *
def _al(oyun):
    s = U.spec_from_file_location('v_' + oyun.replace('-', '_'), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', oyun, 'blender', 'assets.py')); m = U.module_from_spec(s); s.loader.exec_module(m); return m.ASSETS
_z, _b = _al('zemberek'), _al('bocek-avi')
ASSETS = {**{k: _z[k] for k in ('govde', 'uzuv', 'bacak', 'ayak', 'anahtar', 'tabla', 'asansor', 'yay', 'disli', 'bayrak')}, **{k: _b[k] for k in ('bocek', 'bacaklar', 'kasa')}, **{k: v for k, v in DOGA.items() if k != 'bridge'}}
