#!/usr/bin/env python3
"""Oyun karesi ile Cycles referansını yan yana koyar, ton/renk/yapı farkını ölçer. compare.py <harita>"""
import sys, os, json; import numpy as np; from PIL import Image, ImageFilter
m = sys.argv[1] if len(sys.argv) > 1 else 'vadi'; R = os.environ.get('GAMETOR_PROJE') or os.getcwd(); D = f'{R}/work/maps/{m}'; EXP = .36
def tm(c):   # final.frag ile aynı eğri
    c = np.maximum(c.astype(np.float32), 0) * EXP * np.array([1.03, 1, .95], np.float32); c = np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1); l = (c @ np.array([.3, .59, .11]))[..., None]; c = np.clip(l + (c - l) * 1.04, 0, 1) ** (1 / 2.2); return c * .88 + c * c * (3 - 2 * c) * .12
rows = []
for c in json.load(open(D + '/cams.json')):
    g = f'{R}/work/cmp/{m}_{c["tag"]}.png'; f = f'{D}/ref_{c["tag"]}.npy'
    if not os.path.exists(g) or not os.path.exists(f): continue
    a = tm(np.load(f))[::-1]; b = np.asarray(Image.open(g).convert('RGB').resize((a.shape[1], a.shape[0])), np.float32) / 255; bl = lambda x: np.asarray(Image.fromarray((x * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24)), np.float32) / 255
    la, lb = a.mean(-1), b.mean(-1); hf = lambda l: float(np.abs(np.diff(l, axis=1)).mean() * 255); print(f"{c['tag']:8s} ort ref {np.round(a.mean((0, 1)) * 255)} oyun {np.round(b.mean((0, 1)) * 255)} | bulanık fark {np.abs(bl(a) - bl(b)).mean() * 255:.1f} | kontrast {la.std() * 255:.0f}/{lb.std() * 255:.0f} | ayrıntı {hf(la):.2f}/{hf(lb):.2f}")
    rows.append(np.concatenate([a, b], 1))
if rows: Image.fromarray((np.concatenate(rows) * 255).clip(0, 255).astype(np.uint8)).save(f'{R}/work/cmp/{m}.jpg', quality=90)
