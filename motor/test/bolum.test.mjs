import test from 'node:test';
import assert from 'node:assert/strict';
import { Bolum, YUZEY } from '../js/bolum.js';

const H = ['##########', '#...|....#', '#...|....#', '#...|....#', '#........#', '#..I.....#', '##########'];

test('Takımın ek yüzeyi adıyla bulunur, takımsız oyunda yedeğe düşer', () => {
  const b = new Bolum(H, {});
  assert.equal(b.yuzey('ip', YUZEY.tahta), YUZEY.tahta);
  b.ekYuzey({ sira: [...Object.keys(YUZEY), 'ip'], hava: {} });
  assert.equal(b.yuzey('ip', YUZEY.tahta), 8);
  assert.equal(b.yuzey('tugla'), 0);
});

test('Hava takımdan gelir, oyunun yazdığı seçenek önceliklidir', () => {
  const b = new Bolum(H, { karanlik: 0.1 });
  b.ekYuzey({ sira: [], hava: { karanlik: 0.9, tirman: 'halat' } });
  assert.equal(b.o.karanlik, 0.1);
  assert.equal(b.o.tirman, 'halat');
  b.ekYuzey(null);
  assert.equal(b.o.tirman, undefined);
});

for (const tur of ['zincir', 'halat', 'sarmasik'])
  test(`Tırmanma biçimi ${tur}: ağ sağlam ve zincirin boyuna uyar`, () => {
    const b = new Bolum(H, { tirman: tur, sarmasik: 0.8 });
    const P = b.agKur();
    const z = P.find((p) => p.zincir);
    assert.ok(z, 'sallanan parça yok');
    assert.ok(z.lo[1] > z.zincir.alt - 0.6 && z.hi[1] < z.zincir.ust + 0.4, `${z.lo} ${z.hi}`);
    for (const p of P) {
      const n = p.v.length / 28;
      assert.ok(p.ix.every((i) => i < n));
      assert.ok([...p.lo, ...p.hi].every(Number.isFinite));
    }
  });
