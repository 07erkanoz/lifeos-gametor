import test from 'node:test'; import assert from 'node:assert/strict'; import { MaceraSim } from '../../../motor/js/maceraSim.js'; import { dunya, L } from './dunya.mjs'; import { ara, cek, koy } from './arama.mjs';
const yeni = () => new MaceraSim(dunya(), { bolum: L, kot: 0 });
test('Bölüm baştan sona ölmeden bitirilebilir', () => { const s = yeni(), y = ara(s); assert.ok(y, 'en ileri x=' + ara.en); console.log('  yol', (y.length * 16 / 120).toFixed(1), 'sn'); });
test('Üç ışık tohumuna da ulaşılabilir', () => { for (const [i, [x]] of L.tohumlar.entries()) { const s = yeni(); s.kontrol = L.fenerler.filter((f) => f < x).at(-1) ?? L.x0; s.dogur(); const y = ara(s, { hedef: (s) => s.tohum[i].al, puan: (s) => -Math.hypot(s.me.p[0] - x, (s.me.p[1] - s.tohum[i].y) * .6), demet: 300, enfazla: 130 }); assert.ok(y, 'tohum ' + i); } });
test('Kutu, mantar, ezme, küçülme ve kontrol noktası', () => {
  const s = yeni(), O = []; s.dinle((a) => O.push(a)); const git = (x) => { s.me.reset([x, .01, 0]); for (let i = 0; i < 12; i++) s.adim(1 / 120, {}); }; s.dusman = [];
  git(-47.5); for (let i = 0; i < 60; i++) s.adim(1 / 120, { zipla: 1 }); assert.ok(O.includes('mantarCikti')); s.boyut(true); assert.ok(s.me.s.h > s.h0); s.vurul('kirpi'); assert.equal(s.buyuk, false); assert.equal(s.olum, 0); s.vurul('kirpi'); assert.equal(s.olum, 0, 'dokunulmazlık'); s.dokunulmaz = 0;
  git(L.fenerler[0]); assert.ok(O.includes('fener')); const c = s.can; s.vurul('kirpi'); assert.equal(s.can, c - 1); for (let i = 0; i < 260; i++) s.adim(1 / 120, {}); assert.ok(Math.abs(s.me.p[0] - L.fenerler[0]) < .1); assert.equal(s.dusman.length, L.dusmanlar.length);
});
