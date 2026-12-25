"""Motorla gelen silahlar (Poly Haven, CC0). assets.py: from hazir_silah import SILAHLAR; ASSETS = {..., **SILAHLAR}
Kabza üstü orijinde, namlu +Y: js tarafında TUTUS.surgulu ve TUTUS.tabanca bunlara göre ayarlıdır."""
import math
def tufek(k): k.tarama('bolt_action_rifle_7_62.glb', ('bullet',), (-.33, 0, .012), math.pi / 2)
def tabanca(k): k.tarama('service_pistol.glb', ('_b', 'magazine', 'bullet'), (-.005, 0, .035), math.pi / 2)
SILAHLAR = {'tufek': (2048, tufek, 12000, .004, 'uv'), 'tabanca': (1024, tabanca, 6000, .003, 'uv')}
