// Sentezlenmiş orman sesi (dosya yok): yaprak hışırtısı, dere, kuşlar ve yumuşak bir kalimba ezgisi. Shell({ audio: DogaSes }); snd.dere = 0..1, snd.muzikV = 0 ezgiyi kapatır
import { Audio } from './audio.js';
const NOTA = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21], EZGI = [[4, 0, 5, 2, 7, 0, 5, 4], [2, 0, 4, 5, 4, 0, 2, 0], [4, 0, 5, 7, 8, 7, 5, 4], [5, 4, 2, 0, 1, 0, 0, 0]], BAS = [0, -3, 5, 7];
export class DogaSes extends Audio {
  constructor() { super(); this.dere = 0; this.muzikV = 1; this.vur = 0; this.bekle = .6; this.kus = 1; this.kis = 1; }
  build(c, g, noise) { this.yel = noise('bandpass', 620, .5); this.su = noise('bandpass', 1500, .45); this.mg = c.createGain(); this.mg.gain.value = .5; const d = c.createDelay(1), f = c.createGain(); d.delayTime.value = .33; f.gain.value = .32; this.mg.connect(g); this.mg.connect(d); d.connect(f).connect(d); f.connect(g); }
  kalimba(n, v = .12, at = 0) { const c = this.c, t = c.currentTime + at, f = 261.63 * 2 ** (n / 12); for (const [k, a, d] of [[1, 1, 1.1], [2.01, .32, .5], [5.4, .10, .12]]) { const o = c.createOscillator(), e = c.createGain(); o.frequency.value = f * k; e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(v * a, t + .006); e.gain.exponentialRampToValueAtTime(.0006, t + d); o.connect(e).connect(this.mg); o.start(t); o.stop(t + d + .05); } }
  update(dt) {
    if (!this.c || this.c.state !== 'running') return; const t = this.c.currentTime, s = Math.sin(t * .23) * .5 + Math.sin(t * .61 + 1) * .3; this.yel.a.gain.setTargetAtTime(.022 + .014 * s, t, .5); this.su.a.gain.setTargetAtTime(.05 * this.dere, t, .4); this.mg.gain.setTargetAtTime(.5 * this.muzikV * this.kis, t, .3);
    this.kus -= dt; if (this.kus < 0) { this.kus = 1.6 + Math.random() * 4.5; const f = 2300 + Math.random() * 1900, n = 2 + (Math.random() * 4 | 0), y = Math.random() < .5 ? 1.3 : .8; for (let i = 0; i < n; i++) this.tone(f * (1 + Math.random() * .12), .06 + Math.random() * .05, .014, 'sine', i * .11, f * y); }
    this.bekle -= dt; if (this.bekle < 0) { this.bekle += 60 / 104 / 2; if (this.bekle < -1) this.bekle = 0; const v = this.vur++, o = (v >> 3) % 16, m = EZGI[o % 4], n = m[v % 8], tur = o >> 2; if (v % 8 === 0) this.kalimba(BAS[o % 4] - 12, .15); if (v % 8 === 4) this.kalimba(BAS[o % 4] - 5, .08); if (n && tur !== 3) this.kalimba(NOTA[n] + (tur === 2 ? 12 : 0), .085 + (v % 4 ? 0 : .03)); }
  }
}
