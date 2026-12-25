"""Lokma: bütün modeller motorun deniz kitaplığından gelir.

Ham taramalar depoda yok (CC0, Poly Haven). Yeniden pişirmek için oyun klasöründe:
  for m in boulder_01 namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_04 namaqualand_boulder_05 namaqualand_boulder_06 rock_07 rock_09 namaqualand_cliff_01 namaqualand_cliff_02 treasure_chest cannon_01 wooden_barrels_01 ship_pinnace lambis_shell antique_ceramic_vase_01 life_jacket; do node ../../motor/bin/gametor.mjs kaynak al $m --coz 2k; done"""
from deniz_canli import CANLI
from deniz_canli2 import CANLI2
from deniz_esya import DENIZ_ESYA
ASSETS = {**CANLI, **CANLI2, **DENIZ_ESYA}
