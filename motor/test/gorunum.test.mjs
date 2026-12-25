import test from 'node:test';
import assert from 'node:assert/strict';
import { kosuRitmi } from '../js/yuruyus.js';
import { Bolum } from '../js/bolum.js';

test('Koşuda kısa bacak daha sık basar, temas mesafesi erişimi aşmaz', () => {
  for (const hiz of [2.6, 3.6, 5, 6.5]) {
    assert.ok(kosuRitmi(hiz, .43).sure < kosuRitmi(hiz, .86).sure);
    for (const bacak of [.43, .72, .86, 1.04]) {
      const { sure, temas } = kosuRitmi(hiz, bacak);
      assert.ok(temas > 0 && temas < .5);
      assert.ok(hiz * sure * temas <= .91 * bacak + 1e-8);
    }
  }
});

test('Kemer, demir ve kandil yeniden kurulabilir, çarpışma alanı değişmez', () => {
  const cephe = { x0: 1, x1: 13, alt: 0, ust: 6, goz: 3, kandiller: [1, 2], izgara: [1] };
  const b = new Bolum(['..............', '##############'], { tema() {}, cepheler: [cephe] });
  const once = b.sdf(), ilk = b.agKur();
  assert.ok(ilk.length > 0);
  assert.deepEqual(ilk, b.agKur());
  assert.deepEqual(once, b.sdf());
  assert.equal(b.isiklar.length, 2);
  for (const { v, ix } of ilk) {
    assert.ok(ix.every(i => i < v.length / 28));
    const f = new Float32Array(v.buffer, 0, v.length / 4);
    for (let i = 0; i < f.length; i += 7)
      assert.ok([0, 1, 2, 4, 5].every(j => Number.isFinite(f[i + j])));
  }
});
