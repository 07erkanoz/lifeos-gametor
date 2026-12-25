// Kasabanın planı. Yalnız burası değiştirilerek bambaşka bir şehir kurulur.
import { SehirPlani } from 'gametor';
export function plan() {
  const p = new SehirPlani({ tohum: 7 });
  p.kesit('ana', { serit: 2, en: 3.25, kaldirim: 3.4, hiz: 14, isik: true, kose: 7 }).kesit('ara', { serit: 1, en: 3.1, park: 2.2, kaldirim: 2.6, hiz: 9 });
  p.izgara({ xs: [-160, -80, 0, 85, 165], zs: [-130, -50, 35, 115], ana: { x: [2], z: [1] }, boz: 6 });
  p.yol('ara', [[165, 115], [230, 120], [262, 60], [245, 25], [205, 33], [165, 35]]).yol('ara', [[-160, 35], [-200, 33], [-240, 42]]).yol('ana', [[165, -50], [230, -70], [290, -50]]);
  return p.kur();
}
