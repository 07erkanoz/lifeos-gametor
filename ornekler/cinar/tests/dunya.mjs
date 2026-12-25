// Haritasız deneme dünyası: düz zemin, dere ve gölet yerine boşluk. Pişmiş harita gerekmez.
import fs from 'node:fs';
export const L = JSON.parse(fs.readFileSync(new URL('../src/bolum.json', import.meta.url)));
export const suda = (x) => (x > -34 && x < -26) || (x > 4.2 && x < 26.4) || (x > 41 && x < 49);
export function dunya() {
  const sabit = [...L.tablalar.map(([x, y]) => ({ x, z: 0, hx: 1.25, hz: 1.25, y0: y - .34, y1: y })), ...L.kutukler.map(([x, k]) => ({ x, z: 0, hx: .72, hz: .72, y0: -1, y1: k }))];
  return { S: 144, dyn: [], height: (x) => (suda(x) ? -2 : 0), water: (x) => (suda(x) ? -1 : -9), top(x) { return this.height(x); }, ground(x, z, y, o) { o.y = this.height(x); o.t = 1; return o; }, *near() { yield* sabit; yield* this.dyn; } };
}
