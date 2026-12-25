"""Çınar: sırt çantalı orman çocuğu. Yalnız CC0 parçalar."""
from hazir_karakter import *
def canta(k, y, g):
    """dedesinin eski sırt çantası, uyku tulumu ve sarı atkı"""
    n = y['neck']; ust = y['upperarm_l'].z; bel = y['pelvis'].z; D = fabric('#7a5230', '#8a6038'); K = plain('#3a2616', .6); S = fabric('#e2a52c', '#efc25a'); P = metal('#c9a45a', .35); h = ust - bel; z = bel + h * .60; q = g.nokta(math.pi, z, 0.); by = q[1] - .042; bh = h * .74
    k.box((.215, .125, bh), (n.x, by, z), mat=D, bevel=.035); k.box((.225, .135, bh * .34), (n.x, by - .004, z + bh * .36), mat=K, bevel=.03)
    k.box((.15, .055, bh * .38), (n.x, by - .075, z - bh * .20), mat=D, bevel=.02); k.box((.155, .060, bh * .12), (n.x, by - .076, z - bh * .05), mat=K, bevel=.012); k.box((.022, .012, .026), (n.x, by - .108, z - bh * .09), mat=P, bevel=.004)
    for s in (-1, 1): k.box((.022, .012, .03), (n.x + s * .06, by - .070, z + bh * .24), mat=P, bevel=.004); g.aski(k, s * .068, z - bh * .15, z + bh * .30, K, en=.030, pay=.012)
    k.cyl(.044, .25, (n.x, by - .004, z + bh * .5 + .040), (0, math.pi / 2, 0), fabric('#4f7a4a', '#6d9460'), 12)
    for s in (-1, 1): k.cyl(.0475, .018, (n.x + s * .075, by - .004, z + bh * .5 + .040), (0, math.pi / 2, 0), K, 12)
    for j, (z, r, kal) in enumerate(((.0, .060, .021), (.022, .054, .019), (-.020, .069, .018))): k.tube([(n.x + r * math.cos(i * math.pi / 7), n.y + .004 + r * .95 * math.sin(i * math.pi / 7), n.z + z + .006 * math.sin(i * math.pi / 7 + j * 2)) for i in range(14)], kal, S, closed=True)
def cocuk(**q): return {**dict(ten='young_caucasian_male', insan=dict(cins=.8, yas=.125, kas=.45, kilo=.52, boy=.5, oran=.6), giy=['male_casualsuit02', 'toigo_ankle_boots_male'], sac='short01', sac_renk='#5a3820',
    boya={'male_casualsuit02': dict(ust='#c23a22', alt='#46586b'), 'toigo_ankle_boots_male': '#5b3b20'}, yumusat={'male_casualsuit02': 1}, kes={'toigo_ankle_boots_male': .105}, ten_ton=(1., .88, .79), kafa=1.45, boy=1.15, ekle=canta, ucgen=14000, doku=2048, yuz=2.4), **q}
KARAKTERLER = {'cinar': cocuk(sac='short02', kas='eyebrow006')}
