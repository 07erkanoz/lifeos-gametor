import test from 'node:test';
import assert from 'node:assert/strict';
import { Physics } from '../js/physics.js';
import { Cevre, konide, duyulur, Nesne, OyunDurumu, kurallariBagla } from '../js/platformSim.js';

const ilerle = (f, n) => {
  for (let i = 0; i < n; i++) f.step(1 / 120);
};
test('Rüzgâr ile salınan yük ip uzunluğunu aşmaz', () => {
  const cevre = new Cevre({ ruzgar: [5, 0, 0], hamle: 0.2 });
  const f = new Physics({ cevre });
  const b = f.add({ shape: 'sphere', r: 0.1, mass: 1, p: [0, 1, 0], ruzgarAlan: 0.3 });
  f.joint({ type: 'rope', a: b, at: [0, 3, 0], length: 2 });
  let max = 0;
  for (let i = 0; i < 480; i++) {
    f.step(1 / 120);
    max = Math.max(max, b.p[0]);
    assert.ok(Math.hypot(b.p[0], b.p[1] - 3, b.p[2]) < 2.02);
  }
  assert.ok(max > 0.3);
});
test('Yarım yoğunlukta cisim yarıya kadar batar, akıntı yönünde taşınır', () => {
  const f = new Physics({ cevre: new Cevre({ su: { kot: 0, akinti: [1, 0, 0] } }) });
  const b = f.add({ size: [1, 1, 1], p: [0, 1, 0], density: 500 });
  ilerle(f, 900);
  assert.ok(Math.abs(b.wet - 0.5) < 0.03);
  assert.ok(b.p[0] > 4);
});
test('Deniz yüksekliği, normal ve dalga hızı tutarlı', () => {
  const c = new Cevre({ su: { kot: 2, dalgalar: [{ yon: [1, 0], boy: 8, genlik: 0.4 }] } });
  assert.equal(c.su([0, 2, 0], 0).kot, 2.4);
  const dalga = c.su([2, 2, 0], 0);
  assert.ok(dalga.normal[0] > 0 && Math.abs(Math.hypot(...dalga.normal) - 1) < 1e-8);
  assert.ok(dalga.hiz[1] > c.su([2, -4, 0], 0).hiz[1]);
  assert.throws(() => new Cevre({ su: { kot: 0, dalgalar: [{ yon: [0, 0], boy: 0, genlik: 1 }] } }));
});
test('Birikme ve erime ile sürtünme değişir, kayan kutunun durma mesafesi uzar', () => {
  const c = new Cevre({ kar: { tabaka: 0.1, erime: 0.001, surtunme: 0.05 } });
  assert.equal(c.karKalinligi(110), 0);
  assert.equal(c.zeminSurtunme(0.6, 110), 0.6);
  const mesafe = (cevre) => {
    const f = new Physics({ floor: 0, cevre });
    const b = f.add({ size: [1, 0.3, 1], p: [0, 0.15, 0], v: [4, 0, 0] });
    ilerle(f, 300);
    return b.p[0];
  };
  assert.ok(mesafe(c) > mesafe(null) * 1.5);
});
test('Görüş konisi, engel, menzil ve ses alanı', () => {
  const l = { p: [0, 1, 0], yon: [1, 0, 0], koni: 0.4, r: 6 };
  assert.ok(konide(l, [3, 1, 0]));
  assert.ok(!konide(l, [3, 1, 2]));
  assert.ok(!konide(l, [7, 1, 0]));
  assert.ok(!konide(l, [3, 1, 0], () => false));
  assert.ok(duyulur([0, 1, 0], [2, 1, 0], 2));
  assert.ok(!duyulur([0, 1, 0], [0, 3, 0], 2, 1.6));
});
test('İki plaka birlikte basıldığında tetiklenen kapı ve sökülebilen bileşen', () => {
  const d = new OyunDurumu(),
    n = new Map(['a', 'b', 'kapi'].map((id) => [id, new Nesne(id, {}, d)]));
  const kap = n.get('kapi');
  kap.tak('kilit', (o) => o.eylem('ac', () => (o.veri.acik = true)));
  const dur = kurallariBagla(d, n, [{ olay: 'b.bas', hepsi: ['a.basili', 'b.basili'], yap: [['kapi.ac']] }]);
  n.get('b').veri.basili = true;
  n.get('b').bildir('bas');
  assert.ok(!kap.veri.acik);
  n.get('a').veri.basili = true;
  n.get('b').bildir('bas');
  assert.ok(kap.veri.acik);
  dur();
  kap.cikar('kilit');
  assert.throws(() => kap.uygula('ac'));
});
