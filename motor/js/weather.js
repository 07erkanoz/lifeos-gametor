// Hava durumu: adlı ayar kümeleri arasında yumuşak geçiş ve çizicinin beklediği sahne alanları
import * as M from './math.js';
const V = (o) => ({ name: '', sun: 1, amb: 1, cloud: 0, rain: 0, wet: 0, fog: .001, fogC: [1.5, 1.35, 1.05], wind: .5, motes: 1, exp: .36, warm: .5, sunC: [1, 1, 1], ambC: [1, 1, 1], glow: 1.6, hl: 0, ...o });
export const WEATHER = {
  gunes: V({ name: 'Güneşli', wind: .55 }),
  orman: V({ name: 'Orman', wind: .45, fog: .016, fogC: [.62, .80, .40], amb: 1.15, exp: .38 }),   // yaprak altı: uzak gövdeler açık yeşil pusta erir; yandan bakışta sahne sisBas ile pusu oyun hattının arkasından başlatır
  bulut: V({ name: 'Bulutlu', sun: .10, cloud: .8, wet: .12, fog: .0035, fogC: [.72, .78, .82], wind: 1.0, motes: .1, exp: .60, warm: .1, sunC: [.9, .97, 1.1], ambC: [.92, 1, 1.1], glow: 1.8 }),
  yagmur: V({ name: 'Yağmurlu', sun: .04, amb: .72, cloud: 1, rain: 1, wet: 1, fog: .0075, fogC: [.42, .49, .53], wind: 1.5, motes: 0, exp: .78, warm: -.2, sunC: [.8, .95, 1.1], ambC: [.86, 1, 1.12], glow: 2.6, hl: .8 }),
  sis: V({ name: 'Sisli sabah', sun: .22, amb: .85, cloud: .5, wet: .45, fog: .015, fogC: [.72, .76, .74], wind: .25, motes: .3, exp: .60, warm: .15, sunC: [1.1, 1, .85], ambC: [.97, 1, 1.05], glow: 2.6, hl: .7 }),
  aksam: V({ name: 'Akşam ışığı', sun: .42, amb: .30, cloud: .1, wet: .05, fog: .005, fogC: [.6, .36, .22], wind: .4, motes: .8, exp: .74, warm: 1.3, sunC: [1.25, .72, .36], ambC: [.86, .86, 1.2], glow: 3.4, hl: 1 }),
  gece: V({ name: 'Gece', sun: .035, amb: .10, wet: .2, fog: .006, fogC: [.03, .05, .08], wind: .3, motes: 0, exp: .95, warm: -.3, sunC: [.55, .75, 1.3], ambC: [.6, .8, 1.4], glow: 5, hl: 1 }),
};
export class Weather {
  constructor(id = 'gunes', table = WEATHER) { this.table = table; this.set(id, true); }
  set(id, now) { this.id = id; this.to = this.table[id]; if (now) this.w = structuredClone(this.to); }
  step(dt) { const W = this.w, T = this.to, k = 1 - Math.exp(-dt * .8); for (const n in T) { if (Array.isArray(T[n])) W[n] = W[n].map((v, i) => M.lerp(v, T[n][i], k)); else if (typeof T[n] === 'number') W[n] = M.lerp(W[n], T[n], k); } return W; }
  // çizicinin S nesnesinin havaya bağlı alanları
  scene(map) { const W = this.w; return { sunCol: map.sunColor.map((c, i) => c * W.sun * W.sunC[i]), wet: W.wet, amb: W.ambC.map((c) => c * W.amb), cloud: W.cloud, rain: W.rain, wind: W.wind, motes: W.motes, fogCol: W.fogC, fogD: W.fog, exposure: W.exp, warm: W.warm, glow: W.glow, mossy: map.tone === 'autumn' ? -.12 : 0, hl: W.hl * 5 }; }
  get light() { return .5 + this.w.amb * .55 + this.w.sun * .5; } // parçacıklar için kaba aydınlık
}
