import test from 'node:test';
import assert from 'node:assert/strict';
import { YamacBolum, Kayakci, Cig, kayakOtomatik } from '../js/yamac.js';

const kay = (b, me, { hz = 120, sure = 90, giris = () => kayakOtomatik(b, me), her } = {}) => {
  for (let t = 0; t < sure * hz && !me.dustu && me.x < b.w - 30; t++) { me.adim(giris(), 1 / hz); her?.(1 / hz); }
  return me;
};

test('Üretilen yamaç baştan sona kayılabilir: on ayrı tohum, uçurum, kaya ve kütük', () => {
  for (let tohum = 1; tohum <= 10; tohum++) {
    const b = new YamacBolum({ boy: 600, ucurum: 5, kutuk: 3, kaya: 6, tohum });
    const me = kay(b, new Kayakci(b));
    assert.equal(me.dustu, null, `tohum ${tohum}: ${me.dustu} x=${me.x.toFixed(1)}`);
    assert.ok(me.x >= b.w - 30, `tohum ${tohum}: ${me.x} metrede kaldı`);
  }
});

test('Kare hızı sonucu değiştirmez', () => {
  const b = new YamacBolum({ boy: 300, tohum: 3 });
  const [a, c] = [60, 144].map((hz) => { const me = new Kayakci(b); kay(b, me, { hz, giris: () => ({}) }); return me; });
  assert.equal(a.dustu, null);
  assert.ok(Math.abs(a.t - c.t) < 0.25, `${a.t} ${c.t}`);
});

test('Hiç zıplamayan ya kayaya çarpar ya uçuruma düşer', () => {
  const b = new YamacBolum({ boy: 400, ucurum: 2, kaya: 6, tohum: 5 });
  assert.ok(kay(b, new Kayakci(b), { giris: () => ({}) }).dustu);
});

test('Takla sayılır ve hız verir; yarım takla düşürür', () => {
  const b = new YamacBolum({ yukseklik: Array.from({ length: 200 }, (_, x) => (x < 60 ? 80 - x * 0.3 : 50 - (x - 60) * 0.3)) });
  const dene = (sure, bekle = 0) => {
    const me = new Kayakci(b);
    me.koy(40);
    let hava = 0, ucan = false;
    for (let t = 0; t < 600 && !me.dustu && !(ucan && me.on); t++) {
      const zip = me.x > 56 && (hava < 0.05 || (hava > bekle && hava < sure));
      if (!me.on) { ucan = true; hava += 1 / 120; }
      me.adim({ zip: zip ? 1 : 0 }, 1 / 120);
    }
    return me;
  };
  const tam = dene(0.16 + (2 * Math.PI * 0.9) / 7.6);
  assert.equal(tam.dustu, null);
  assert.equal(tam.takla, 1);
  assert.ok(tam.kut > 0);
  const yarim = dene(9, tam.havaT - Math.PI / 7.6); // geç başlayan takla ters iner
  assert.equal(yarim.dustu, 'ters');
});

test('Çığ hızlı kayana yetişmez, durana yetişir', () => {
  const b = new YamacBolum({ boy: 600, tohum: 2 });
  const me = new Kayakci(b), c = new Cig(b);
  let yakaladi = false;
  kay(b, me, { her: (dt) => { yakaladi ||= c.adim(me, dt); } });
  assert.equal(yakaladi, false);
  assert.equal(c.hal, 'bitti');
  me.koy(80); c.sifir();
  for (let t = 0; t < 1200 && !yakaladi; t++) yakaladi = c.adim(me, 1 / 60);
  assert.ok(yakaladi);
});
