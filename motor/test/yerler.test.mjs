import test from 'node:test';
import assert from 'node:assert/strict';
import { Bolum } from '../js/bolum.js';
import '../js/yerler.js';
import { YamacBolum } from '../js/yamac.js';

const H = ['........................', '........................', '...........|............', '...........|............', '....====...|....####....', '...........|....####....', '..I........|............', '########......##########', '########......##########'];
const denetle = (b) => {
  const P = b.agKur();
  assert.ok(P.length);
  let uc = 0;
  for (const p of P) {
    const n = p.v.length / 28, f = new Float32Array(p.v.buffer.slice(p.v.byteOffset, p.v.byteOffset + p.v.length));
    for (const i of p.ix) assert.ok(i < n);
    for (let i = 0; i < n; i++) for (const a of [0, 1, 2, 4, 5]) assert.ok(Number.isFinite(f[i * 7 + a]), `köşe ${i}`);
    uc += p.ix.length / 3;
  }
  for (const l of b.isiklar) assert.ok(l.p.every(Number.isFinite) && l.guc >= 0);
  return uc;
};
for (const tema of ['peri', 'dag', 'ada', 'gemi'])
  test(`Tema ${tema}: ağ sağlam, her kurulumda aynı`, () => {
    const a = denetle(new Bolum(H, { tema })), b = denetle(new Bolum(H, { tema }));
    assert.equal(a, b);
    assert.ok(a > 5000 && a < 900000, String(a));
  });
test('Tema yamac: uçurumlu yamaç kurulur', () => {
  const b = new YamacBolum({ boy: 240, ucurum: 1, kutuk: 1, kaya: 2, kapi: 1 });
  assert.ok(denetle(b) > 5000);
  assert.ok(b.parcalar.length === 2);
});
test('Takımın havası temayı seçer, oyunun yazdığı tema değişmez', () => {
  const b = new Bolum(H, {});
  b.ekYuzey({ sira: [], hava: { tema: 'dag' } });
  assert.equal(b.tema, 'dag');
  assert.ok(b.o.gok);
  const c = new Bolum(H, { tema: 'gemi' });
  c.ekYuzey({ sira: [], hava: { tema: 'dag' } });
  assert.equal(c.tema, 'gemi');
});
