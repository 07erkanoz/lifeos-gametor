import test from 'node:test';
import assert from 'node:assert/strict';
import { OyunDurumu, PlatformSim, platformDenetle } from '../js/platformSim.js';
import { HARITA } from '../sablonlar/platform/src/harita.js';

const oda = {
  harita: ['###############', '#.............#', '#.............#', '#P.LH.K.C.F.HE#', '###############'],
  baglar: [{ kol: [3, 3], kapi: [12, 3] }],
  kontrolKaydi: true,
  stok: { ilk: 2, sinir: 2, kontrolAlt: 1 },
};
const bekle = (s, n = 1, i = {}) => {
  for (let j = 0; j < n; j++) s.adim(1 / 120, i);
};

test('Kayıt kopyadır, dinleyiciler oturuma özeldir ve ayrılabilir', () => {
  const d = new OyunDurumu();
  let v = { liste: [1] };
  d.bagla(
    'v',
    () => v,
    (x) => {
      v = x;
    },
  );
  assert.throws(() =>
    d.bagla(
      'v',
      () => 0,
      () => {},
    ),
  );
  assert.equal(d.geriAl(), false);
  const iptal = d.dinle('x', (x) => v.liste.push(x));
  d.bildir('x', 2);
  iptal();
  d.bildir('x', 3);
  d.sakla();
  for (let n = 0; n < 2; n++) {
    v.liste.pop();
    d.geriAl();
    assert.deepEqual(v.liste, [1, 2]);
  }
});
test('Geçersiz tarifler ve henüz tanımsız işaretler teşhis edilir', () => {
  for (const t of [
    { harita: ['..'] },
    { harita: ['PP'] },
    { ...oda, stok: { ilk: 3, sinir: 2 } },
    { ...oda, baglar: [{ kol: [3, 3], kapi: [5, 3] }] },
  ]) {
    assert.ok(platformDenetle(t).hatalar.length);
    assert.throws(() => new PlatformSim(t));
  }
  assert.match(platformDenetle({ harita: ['P?E'] }).uyarilar[0], /\?/);
});
test('Kapı bağlantısı en yakın kapıyı geçersiz kılar. Ölümde çarpışma sınırları da geri gelir', () => {
  const s = new PlatformSim(oda);
  let kayit = 0;
  s.durum.dinle('kontrol', () => kayit++);
  s.me.koy(3.5, 1);
  bekle(s, 230, { kul: 1 });
  assert.deepEqual(
    s.kapilar.map((k) => k.ac),
    [0, 1],
  );
  s.me.koy(6.5, 1);
  bekle(s, 60);
  assert.equal(kayit, 1);
  const c = s.sandik[0],
    sinir = c.x0;
  assert.ok(c.it(0.3));
  s.me.koy(3.5, 1);
  bekle(s, 160, { kul: 1, at: 1 });
  assert.equal(s.kapilar[1].ac, 0);
  assert.equal(s.alinan.f, 1);
  s.ol('dus');
  bekle(s, 230);
  assert.equal(s.me.x, 6.5);
  assert.equal(kayit, 1);
  assert.equal(s.kapilar[1].ac, 1);
  assert.equal(s.kapilar[1].y0, 1.72);
  assert.equal(s.kollar[0].hedef, 1);
  assert.equal(s.alinan.f, 2);
  assert.equal(c.x0, sinir);
  assert.equal(s.yem.length, 0);
  s.bastan();
  assert.equal(s.kapilar[1].ac, 0);
  assert.equal(s.alinan.olum, 0);
});
test('Dolu stok nesneyi tüketmez, boş stok kontrol noktasına yeniden girince desteklenir', () => {
  const s = new PlatformSim(oda);
  s.me.koy(10.5, 1);
  bekle(s);
  assert.equal(s.alinan.y, 0);
  bekle(s, 1, { at: 1 });
  assert.equal(s.alinan.y, 1);
  s.me.koy(6.5, 1);
  bekle(s);
  s.alinan.f = 0;
  bekle(s);
  assert.equal(s.alinan.f, 0);
  s.me.koy(8, 1);
  bekle(s);
  s.me.koy(6.5, 1);
  bekle(s);
  assert.equal(s.alinan.f, 1);
});
test('Hazır şablon çizicisiz çalışır, ağ yenilemesi zincir fiziğini sıfırlamaz', () => {
  const s = new PlatformSim({ harita: HARITA, tema: 'magara', su: 3, bekci: {} });
  assert.equal(s.alinan.f, 0);
  assert.equal(s.B.zincirler.length, 2);
  const z = s.B.zincirler[0];
  z.w = 0.3;
  s.B.agKur();
  assert.equal(s.B.zincirler[0], z);
  assert.equal(z.w, 0.3);
  s.bastan();
  assert.equal(z.w, 0);
});
test('Aynı sütundaki iki ayrı kapı aradaki geçidi kapatmaz', () => {
  const s = new PlatformSim({ harita: ['#####', '#.H.#', '#...#', '#PH.#', '#####'] });
  assert.equal(s.kapilar.length, 2);
  assert.equal(s.me.dolu(2.5, 2, 0.9), null);
});
