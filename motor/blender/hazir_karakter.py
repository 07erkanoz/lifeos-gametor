"""Motorla gelen hazır karakterler. oyun.json "karakterler" içine adını yazmak yeter; değiştirmek için projede blender/karakterler.py:
  from hazir_karakter import *; KARAKTERLER = {'muhafiz': er(ten='old_asian_male', ekle=techizat('#333333'))}"""
from lib import *; from malzeme import *; from eldiven import eldiven, kol_kivrim, el_techizat
def techizat(yelek='#4a4b35', cep='#3b3c2b'):
    def ekle(k, y, g):
        F, C, T = kordura(yelek), kordura(cep), rubber(); kol = y['upperarm_l'].z; bel = y['pelvis'].z + .075; alt, ust = y['spine_02'].z - .03, kol - .085; on = kol + .012
        g.kabuk(k, alt, ust, F, pay=.017, kalin=.022, nu=24, nv=7)   # yelek gövdesi
        for a in (0, math.pi): g.kabuk(k, ust - .02, on if a else on - .01, F, a - .82, a + .82, pay=.02, kalin=.022, nu=10, nv=5, dar=.26)   # göğüs ve sırt plakası
        for s in (-1, 1): g.aski(k, s * .1, on - .03, on - .03, F, en=.052, pay=.02)
        g.kabuk(k, bel, bel + .045, C, pay=.012, kalin=.01, nu=24, nv=2)   # kemer
        for a in (-.52, -.175, .175, .52): g.cep(k, a, alt + .075, (.066, .036, .135), C, kapak=F)   # şarjörlükler
        g.cep(k, -.45, ust + .015, (.062, .034, .1), T, bevel=.012); g.cep(k, 1.45, alt + .09, (.09, .05, .13), C, kapak=F); g.cep(k, -1.45, alt + .09, (.09, .05, .13), C, kapak=F)
        q = g.nokta(-.45, ust + .1, .045); k.cyl(.006, .13, q, mat=T, seg=6)
        g.cep(k, math.pi, ust - .05, (.25, .1, .3), F, bevel=.03); g.cep(k, math.pi, ust - .1, (.2, .14, .14), C, kapak=F, bevel=.02)
        for s in (-1, 1): g.cep(k, s * 1.75, bel - .03, (.1, .05, .12), C, kapak=F)
    return ekle
def er(**q): return {**dict(ten='young_caucasian_male', giy=['male_casualsuit01', 'toigo_ankle_boots_male', 'toigo_gloves_short', 'mrgreaterthan_m1_helmet'], boya={'male_casualsuit01': '#6b6a4a', 'toigo_ankle_boots_male': '#33291f', 'toigo_gloves_short': '#2c2c28'}, ekle=techizat(), kes={'toigo_ankle_boots_male': .115}, ucgen=9000, doku=1024), **q}
KARAKTERLER = {
    'asker': er(insan=dict(cins=1., kas=.75, kilo=.55, boy=.55)),
    'nisanci': er(ten='middleage_african_male', insan=dict(cins=1., kas=.7, kilo=.45, boy=.62), giy=['male_casualsuit01', 'toigo_ankle_boots_male', 'toigo_gloves_short'], sac='short04', boya={'male_casualsuit01': '#4c5258', 'toigo_ankle_boots_male': '#22201e', 'toigo_gloves_short': '#1f1f1f'}, ekle=techizat('#2f3336', '#25282a')),
    'kollar': dict(yalniz='kol', insan=dict(cins=1., kas=.75, kilo=.5, boy=.6), kas=None, giy=['male_casualsuit01', 'toigo_gloves_short'], yumusat={'male_casualsuit01': 3, 'toigo_gloves_short': 2}, islet={'male_casualsuit01': kol_kivrim(), 'toigo_gloves_short': eldiven(avuc='#5d4d3a')}, ekle=el_techizat(), ucgen=13000, doku=2048, yuz=1, pay=.006),   # oyuncunun gördüğü eller
    'teknisyen': dict(ten='middleage_caucasian_male', insan=dict(cins=1., kas=.5, kilo=.65, boy=.5), giy=['male_worksuit01', 'shoes03'], sac='short02', ucgen=8000, doku=1024),
}
def sivil(ten, giy, cins=1., sac='short01', yas=.5, kilo=.5, boy=.5, kas=.5, boya={}, **q): return {**dict(ten=ten, insan=dict(cins=cins, yas=yas, kas=kas, kilo=kilo, boy=boy), giy=giy, sac=sac, boya=boya, kes={a: .105 for a in giy if a.startswith('shoes')}, yumusat={a: 1 for a in giy if 'suit' in a}, ucgen=14000, doku=2048, yuz=2.3), **q}   # ayakkabının paçadan taşan çorabı kesilir
AT, KT = (1., .88, .78), (1., .80, .66)   # ten çarpanı: açık, buğday
SIVILLER = {   # kentte yürüyen insanlar: oyun.json "karakterler": ["sivil1", ...]. Yalnız CC0 parçalar.
    'sivil1': sivil('young_caucasian_male', ['male_casualsuit02', 'shoes01'], sac='short03', boy=.6, boya={'male_casualsuit02': dict(ust='#7d2f2b', alt='#3a4456')}, sac_renk='#3a2f27', ten_ton=AT),
    'sivil2': sivil('middleage_african_male', ['male_casualsuit04', 'shoes02'], sac='short04', kilo=.6, boya={'male_casualsuit04': dict(ust='#c9b98f', alt='#4b4a45')}),
    'sivil3': sivil('old_caucasian_male', ['male_elegantsuit01', 'shoes03'], sac='short04', yas=.8, kilo=.65, ten_ton=AT),
    'sivil4': sivil('young_asian_male', ['male_casualsuit06', 'shoes04'], sac='short02', boy=.45, boya={'male_casualsuit06': dict(ust='#e2e0d8', cizgi='#2c3f5e', alt='#6b6250')}, ten_ton=AT),
    'sivil5': sivil('young_caucasian_female', ['female_casualsuit01', 'shoes05'], cins=0., sac='long01', boya={'female_casualsuit01': dict(ust='#e6dccb')}, sac_renk='#4a3526', ten_ton=AT),
    'sivil6': sivil('young_african_female', ['female_casualsuit01', 'shoes06'], cins=0., sac='afro01', boy=.55, boya={'female_casualsuit01': dict(ust='#d39a2c', alt='#2e3440')}),
    'sivil7': sivil('middleage_asian_female', ['female_elegantsuit01', 'toigo_flats'], cins=0., sac='bob01', yas=.6, ten_ton=AT),
    'sivil8': sivil('middleage_caucasian_female', ['female_casualsuit01', 'shoes01'], cins=0., sac='ponytail01', kilo=.45, boya={'female_casualsuit01': dict(ust='#3f6b5c', cizgi='#dcd8cc', alt='#23262c')}, sac_renk='#5b4431', ten_ton=KT),
    'sivil9': sivil('middleage_caucasian_male', ['male_casualsuit02', 'shoes04'], sac='short02', kilo=.7, boy=.5, boya={'male_casualsuit02': dict(ust='#35506b', kareli='#a83a32', alt='#5b5648')}, ten_ton=KT),
    'oyuncu': sivil('young_caucasian_male2', ['male_casualsuit05', 'toigo_ankle_boots_male'], sac='short02', boy=.6, kas=.65, kes={'toigo_ankle_boots_male': .115}, ten_ton=(1., .84, .72), ucgen=14000),
}
KARAKTERLER.update(SIVILLER)
