import test from 'node:test';
import assert from 'node:assert/strict';
import { isikAlani, GolgeSecimi, ortamHacmi } from '../js/sahneIsik.js';
import { sizintilar, damlaAdim } from '../js/sizinti.js';
import { Bolum } from '../js/bolum.js';
import { SahneKamera } from '../js/platformcu.js';

test('Gölge el değiştirirken sabit lambalar ışık vermeye devam eder', () => {
  const a = { p: [0, 4, 0], r: 8, guc: 2, golge: true },
    b = { ...a, p: [6, 4, 0] };
  const g = new GolgeSecimi();
  assert.equal(g.sec(isikAlani([a, b], 1, 18), 1, 0).get(a), 1);
  for (let i = 1; i <= 30; i++) {
    const p = isikAlani([a, b], 5, 18),
      s = g.sec(p, 1, i / 60);
    assert.equal(s.size, 1);
    assert.equal(p.get(a), 1);
    assert.equal(p.get(b), 1);
    if (i === 1) assert.ok(s.get(a) > 0.8 && s.get(a) < 1);
    if (i === 30) assert.equal(s.get(b), 1);
  }
});

test('Durağan dolgu ışığı kaynağın rengini taşır, kaynak yoksa karanlık kalır', () => {
  const b = new Bolum(['.......', '.......', '.......'], { tema() {}, kuyu: 0 });
  assert.ok(ortamHacmi(b).veri.every((v) => v === 0));
  b.isiklar.push({ p: [3, 2, 0], guc: 3, renk: [1, 0, 0] });
  const { veri } = ortamHacmi(b);
  assert.ok(veri.some((v) => v > 0));
  assert.ok(veri.every((v, i) => i % 4 === 0 || v === 0));
});

test('İskele yağmuru keser, altından çıkan damla suya düşer. Sandık ilk teması değiştirir', () => {
  const b = new Bolum(['#####', '..D..', '.....', '.....', '=====', '..D..', '.....', 'wwwww'], {
    su: 1,
    damlaAralik: 0,
  });
  const [ust, alt] = sizintilar(b).sort((a, b) => b.ust - a.ust);
  assert.equal(ust.alt, 4);
  assert.equal(alt.alt, 1);
  assert.equal(alt.su, true);
  for (const hz of [30, 60, 120]) {
    const d = { ...ust, t: 0 };
    const carp = [];
    for (let i = 0; i < hz; i++) damlaAdim(d, 1 / hz, [{ x0: 2, x1: 3, y1: 5 }], (...a) => carp.push(a));
    assert.deepEqual(carp, [[5, false]]);
  }
});

test('Geçit kamerası isteğe bağlıdır, havada ve tehlikede geri çekilir', () => {
  const c = new SahneKamera({ gecitler: [{ x0: 48, x1: 62, y: 6 }] });
  const bak = (o) => c.kare(1 / 60, { x: 55, y: 6, don: true, ...o });
  const uzak = bak({}).d;
  assert.ok(bak({ gecis: true }).d < uzak * 0.5);
  assert.equal(bak({ gecis: true, on: false }).d, uzak);
  assert.ok(bak({ gecis: true, tehlike: [{ x: 51, y: 6 }] }).d >= uzak);
  assert.equal(bak({ gecis: true, x: 66 }).d, uzak);
});

test('Aynı puanla bütçeyi aşan kaynaklar sahneyi karartmaz', () => {
  const isiklar = Array.from({ length: 42 }, () => ({ p: [0, 6, 0], r: 5, guc: 1 }));
  const pay = isikAlani(isiklar, 0, 18);
  assert.equal(pay.size, 40);
  assert.ok([...pay.values()].every((w) => w > 0.99));
});
