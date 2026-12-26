// gerçek harita semti ve hava döngüsü
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { Gok, HAVA, HAVA_AKIS } from '../js/gok.js';
const ana = Object.keys(HAVA.acik).sort().join();
test('her hava aynı alanları taşır, akış yalnız var olan havalara gider', () => { for (const [n, h] of Object.entries(HAVA)) { assert.equal(Object.keys(h).sort().join(), ana, n); assert.ok(HAVA_AKIS[n]?.length, n); for (const k of HAVA_AKIS[n]) assert.ok(HAVA[k], k); } });
test('değişken hava kendiliğinden geçer ve sayılar bozulmaz', () => { const g = new Gok({ saat: 6, hava: 'acik', gunDakika: 5, degisken: .5 }), gor = new Set(); for (let i = 0; i < 9000; i++) { g.adim(.1); gor.add(g.ad); for (const v of [...g.gunesRenk, ...g.bulutGunes, ...g.yukari, ...g.ufuk, ...g.yer, ...Object.values(g.h)]) assert.ok(Number.isFinite(v) && v >= 0, `${g.ad} ${g.saat} ${v}`); } assert.ok(gor.size >= 4, [...gor].join()); });
test('gün batımında güneş kırmızılaşır, öğlen ak kalır', () => { const o = new Gok({ saat: 13 }).gunesRenk, b = new Gok({ saat: 18.8 }).gunesRenk; assert.ok(o[2] / o[0] > .7); assert.ok(b[2] / b[0] < .35); });
test('Side haritası: yol, bina, kıyı dolu ve sayılar geçerli', () => { const H = JSON.parse(readFileSync(new URL('../../ornekler/side/harita/side.json', import.meta.url))); assert.ok(H.yol.length > 100 && H.bina.length > 100 && H.kiyi.length > 0); for (const P of H.kiyi) for (const p of P) assert.ok(Number.isFinite(p[0]) && Number.isFinite(p[1])); });
