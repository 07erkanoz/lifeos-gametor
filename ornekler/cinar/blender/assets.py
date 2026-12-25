"""Çınar: varlıkların tümü motorun hazır doğa ve macera kitaplığından gelir."""
from doga import *
from macera_esya import MACERA
ASSETS = {**{k: v for k, v in DOGA.items() if k not in ('bridge', 'button', 'lamp', 'bottlecap', 'pencil')}, **MACERA}
