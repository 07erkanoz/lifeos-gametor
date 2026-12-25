"""Şehrin pişen varlıkları: hazır araçlar ve silahlar."""
from lib import *
from malzeme import *
from hazir_silah import SILAHLAR
from hazir_arac import ARACLAR
ASSETS = {**SILAHLAR, **ARACLAR}
