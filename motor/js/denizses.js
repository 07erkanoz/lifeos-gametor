// Deniz oyununun sesi: dosyasız, tamamı sentez. Shell({ audio: DenizSes }). Oyun her karede yazar: derin (0 yüzey üstü, 1 dip), hiz, sahil, gerilim, muzikV, obur (açık/kapalı).
// Kanallar: etki + ortam + müzik ayrı kazançlarda toplanır, hepsi tek su süzgecinden geçer: suya girince bütün dünya 0,15 saniyede boğuklaşır. Arayüz sesleri (click) süzgeçten geçmez.
import { Audio } from './audio.js';
const { min, max, random: R, floor } = Math, hz = (n) => 220 * 2 ** (n / 12), si = (x) => max(0, min(1, x || 0));
// müzik: La majör ailesi. Bölüm: 8 ölçü; akor [kök, üçlü, beşli, yedili] yarım ses, ezgi ölçü başına 8 sekizlik (akor sesi numarası; '.' sus; büyük harf bir oktav üst)
const AK = { I: [0, 4, 7, 11], IV: [5, 9, 12, 16], V: [7, 11, 14, 17], vi: [-3, 0, 4, 7], ii: [2, 5, 9, 12], iii: [4, 7, 11, 14] };
const BOLUM = [
  { ak: ['I', 'vi', 'IV', 'V', 'I', 'vi', 'ii', 'V'], ez: ['a.bc.b.a', '..cb.a..', 'a.bc.C.c', 'b...a...', 'a.bc.b.a', '..cb.c..', 'C.cb.a.b', 'a.......'], bas: 'x..x..x.', vur: 1 },
  { ak: ['IV', 'V', 'iii', 'vi', 'IV', 'V', 'I', 'I'], ez: ['c..b..a.', 'c..b..c.', 'C..c..b.', 'c...a...', 'c..b..a.', 'c.d.C.d.', 'C...c...', '....a.b.'], bas: 'x.x.x.x.', vur: 2 },
  { ak: ['vi', 'IV', 'I', 'V', 'vi', 'IV', 'V', 'V'], ez: ['a...c...', '..b...a.', 'c.......', '..b.a...', 'a...c...', '..C...c.', 'b.......', '........'], bas: 'x.....x.', vur: 0 },
  { ak: ['I', 'V', 'vi', 'IV', 'I', 'V', 'IV', 'I'], ez: ['CcbaCcba', 'c.b.c.d.', 'C.c.C.c.', 'b.c.a...', 'CcbaCcba', 'c.b.C.d.', 'D.C.d.c.', 'C.......'], bas: 'x..xx.x.', vur: 3 },
];
export class DenizSes extends Audio {
  constructor() { super(); this.derin = 0; this.hiz = 0; this.sahil = 0; this.gerilim = 0; this.muzikV = 1; this.obur = false; this.enCok = 26; this.biten = []; this.vurus = 0; this.sira = 0; this.sonraki = 0; this.dalga = 1; this.seri = 0; this.son = {}; this.martiT = 4; this.neseT = 2; }
  build(c, g, noise) {
    const kaz = (v, h) => { const a = c.createGain(); a.gain.value = v; a.connect(h); return a; }, suz = (tip, f, q, h) => { const b = c.createBiquadFilter(); b.type = tip; b.frequency.value = f; b.Q.value = q; b.connect(h); return b; };
    // sıkıştırıcı: üst üste binen ısırıklar telefonda çatlamaz
    let cik = g; if (c.createDynamicsCompressor) { const k = c.createDynamicsCompressor(); k.threshold.value = -16; k.ratio.value = 5; k.attack.value = .004; k.release.value = .16; k.connect(g); cik = k; }
    this.su = suz('lowpass', 18000, .5, cik); this.eg = kaz(.9, this.su); this.mg = kaz(.5, this.su); this.og = kaz(1, this.su);
    const yk = this.yk = kaz(0, this.su), d = c.createDelay(1), ge = c.createGain(); d.delayTime.value = .19; ge.gain.value = .38; yk.gain.value = .3; d.connect(ge); ge.connect(d); d.connect(yk); this.yan = kaz(.35, d); // kısa yankı: su altı hacmi
    const ort = (tip, f, q) => { const n = noise(tip, f, q); try { n.a.disconnect(); } catch {} n.a.connect(this.og); return n; }; this.akis = ort('bandpass', 420, .6); this.kiyi = ort('lowpass', 900, .3); this.kopuk = ort('highpass', 2600, .3); this.dip = ort('lowpass', 150, .8);
    // uzaktan kalabalık: iki ünlü bölgesinde ağır ağır kabaran uğultu
    this.kal = [ort('bandpass', 520, 3.2), ort('bandpass', 1150, 4)];
    const o = c.createOscillator(), o2 = c.createOscillator(), a = this.ger = kaz(0, this.og); o.type = o2.type = 'sine'; o.frequency.value = 55; o2.frequency.value = 58.2; o.connect(a); o2.connect(a); o.start(); o2.start();
  }
  get hazir() { return !!this.c && !!this.eg && this.c.state !== 'suspended' && this.c.state !== 'closed'; }
  // sesi ada göre seyreltir: aynı ses en çok `ara` saniyede bir
  bos(ad, ara) { if (!this.hazir) return false; const t = this.c.currentTime; if (t - (this.son[ad] ?? -9) < ara) return false; this.son[ad] = t; return true; }
  // o an yaşayan ses sayısı; bitiş zamanları tutulur, olay kaybolsa da sayaç kilitlenmez
  get canli() { const t = this.c?.currentTime ?? 0, L = this.biten; let n = 0; for (let i = 0; i < L.length; i++) if (L[i] > t) L[n++] = L[i]; L.length = n; return n; }
  _al(son, onemli) { if (this.canli >= this.enCok + (onemli ? 12 : 0)) return false; this.biten.push(son); return true; }
  // perdeli ses. f: Hz ya da [[sn, Hz]...]; v: güç; tip; sus: tepeye varış; k: hedef kanal; onemli: sınır dolsa da çal
  ses(f, d, v, { tip = 'sine', at = 0, bas = .006, k = this.eg, titre = 0, titreHz = 6, onemli, suz, q = 1 } = {}) {
    if (!this.hazir || v <= 0) return; const c = this.c, t = c.currentTime + at, o = c.createOscillator(); if (!this._al(t + d, onemli)) return; const a = c.createGain(), F = Array.isArray(f) ? f : [[0, f]]; o.type = tip; F.forEach(([s, h], i) => (i ? o.frequency.exponentialRampToValueAtTime(max(h, 20), t + max(s, .001)) : o.frequency.setValueAtTime(max(h, 20), t)));
    a.gain.setValueAtTime(.0001, t); a.gain.linearRampToValueAtTime(v, t + bas); a.gain.exponentialRampToValueAtTime(.0005, t + max(d, bas + .01)); let u = o; if (titre) { const l = c.createOscillator(), g = c.createGain(); l.frequency.value = titreHz; g.gain.value = titre * F[0][1]; l.connect(g); g.connect(o.frequency); l.start(t); l.stop(t + d + .03); }
    if (suz) { const L = (Array.isArray(suz[0]) ? suz : [suz]); for (const [h0, h1] of L) { const b = c.createBiquadFilter(); b.type = 'bandpass'; b.Q.value = q; b.frequency.setValueAtTime(h0, t); if (h1) b.frequency.exponentialRampToValueAtTime(h1, t + d); u.connect(b); b.connect(a); } } else u.connect(a); a.connect(k); o.start(t); o.stop(t + d + .03);
  }
  // gürültü vuruşu: süzgeç f0'dan f1'e kayar
  gur(tip, f0, f1, d, v, { at = 0, bas = .003, q = .8, k = this.eg, onemli } = {}) { if (!this.hazir || v <= 0) return; const c = this.c, t = c.currentTime + at, s = c.createBufferSource(); if (!this._al(t + d, onemli)) return; const b = c.createBiquadFilter(), a = c.createGain(); s.buffer = this.nb; b.type = tip; b.Q.value = q; b.frequency.setValueAtTime(f0, t); b.frequency.exponentialRampToValueAtTime(max(f1, 20), t + d); a.gain.setValueAtTime(.0001, t); a.gain.linearRampToValueAtTime(v, t + bas); a.gain.exponentialRampToValueAtTime(.0005, t + d); s.connect(b); b.connect(a); a.connect(k); s.start(t, R() * 1.4, d + .05); }
  // ağızdan çıkan ses: testere dişi + iki ünlü tınısı (f: perde eğrisi, u0 -> u1: [F1, F2])
  agiz(f, d, v, u0, u1 = u0, o = {}) { this.ses(f, d, v, { tip: 'sawtooth', suz: [[u0[0], u1[0]], [u0[1], u1[1]]], q: 5, bas: .02, ...o }); }
  _mar(n, v, at = 0, uz = 1) { const f = hz(n); this.ses(f, .42 * uz, v, { at, bas: .003, k: this.mg }); this.ses(f * 3.93, .09, v * .32, { at, bas: .002, k: this.mg }); }
  // taban sesler: ton süzgeçsiz çıkar (arayüz), ötekiler etki kanalından
  coin() { this.altin(); } deliver(n = 3) { this._ezgi([0, 4, 7, 12, 16].slice(0, 2 + n), .1, .16); } pickup() { this.inci(); }
  _ezgi(L, ara, v, o = {}) { L.forEach((n, i) => { const f = hz(n + 12); this.ses(f, .34, v, { at: i * ara, tip: 'triangle', onemli: true, k: this.eg, ...o }); this.ses(f * 2, .18, v * .25, { at: i * ara, ...o }); }); }
  // --- oyun olayları ---
  // boy 0..1 (ya da metre): büyük lokma kalın ses; carpan: seri çarpanı, tiz ve parlak
  hap(boy = .3, carpan = 1) {
    if (!this.bos('hap', .045)) return; const b = si(boy), t = this.c.currentTime; this.seri = t - (this.sonHap ?? -9) < 1.4 ? min(this.seri + 1, 14) : 0; this.sonHap = t; const p = 2 ** ((min(carpan - 1, 6) * 1.5 + this.seri * .7) / 12), k = 1 - b * .5, u = [.96, 1.04][R() < .5 ? 0 : 1];
    this.agiz([[0, 150 * k * p * u], [.045, 330 * k * p * u], [.1, 170 * k * p * u]], .12, .55, [420 * p, 900 * p], [980 * p, 1500 * p], { bas: .008, onemli: true }); // 'ha'
    this.gur('bandpass', 2400 * k, 900 * k, .035, .5, { at: .085, q: 1.2, onemli: true }); this.ses([[0, 260 * k * p], [.07, 85 * k]], .11, .55, { at: .085, bas: .002, onemli: true }); // 'p': dudak kapanır
    if (carpan > 1 || this.seri > 2) this.ses(hz(12 + [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31, 33][this.seri]), .16, .07 + .02 * min(carpan, 4), { at: .1, tip: 'triangle' }); if (b > .45) { this.gur('lowpass', 700, 120, .22, .4 * b, { at: .1 }); this.yut(.16); }
  }
  yut(at = 0) { if (!this.hazir) return; this.ses([[0, 190], [.05, 120], [.13, 260]], .15, .3, { at, bas: .012 }); this.ses([[0, 420], [.06, 760]], .07, .1, { at: at + .1 }); }
  gegir() { if (!this.bos('gegir', .8)) return; const p = .9 + R() * .25; this.agiz([[0, 105 * p], [.12, 88 * p], [.3, 120 * p], [.46, 70 * p]], .5, .8, [480, 950], [330, 700], { titre: .16, titreHz: 31, bas: .03, onemli: true }); this.gur('bandpass', 500, 260, .42, .12, { q: 2, at: .03 }); this.kabarcik(3, .4); }
  kabarcik(n = 4, at = 0) { if (!this.hazir) return; n = min(Math.round(n), 9); for (let i = 0; i < n; i++) { const f = 380 + R() * 900, a = at + i * (.035 + R() * .05); this.ses([[0, f], [.05 + R() * .03, f * (1.5 + R() * .5)]], .07 + R() * .04, (.09 + R() * .07), { at: a, bas: .008 }); } }
  sicra(guc = .5) { if (!this.bos('sicra', .1)) return; const g = min(1.3, max(.1, guc)); this.gur('lowpass', 2600, 240, .3 + .5 * g, .5 * g + .1, { bas: .008, q: .4, onemli: true }); this.gur('highpass', 1800, 3600, .22 + .3 * g, .16 * g, { at: .05, bas: .03 }); this.ses([[0, 130], [.22, 46]], .3, .6 * g, { bas: .004, onemli: true }); this.kabarcik(2 + 5 * g, .14); if (g > .5) for (let i = 0; i < 4; i++) this.gur('bandpass', 1500 + R() * 2500, 1200, .05, .06, { at: .3 + i * .07 + R() * .05, q: 3 }); }
  cik() { if (!this.bos('cik', .2)) return; this.gur('bandpass', 500, 3200, .32, .34, { bas: .09, q: .6 }); for (let i = 0; i < 5; i++) { const f = 1300 + R() * 1700; this.ses([[0, f], [.03, f * 1.25]], .045, .035, { at: .22 + i * .06 + R() * .04, bas: .003 }); } }
  marti(v = 1) { if (!this.bos('marti', .25)) return; const p = .92 + R() * .2; for (let i = 0; i < 3; i++) { const s = (1 - i * .16) * p, at = i * .24; this.ses([[0, 900 * s], [.05, 1500 * s], [.18, 1080 * s]], .21, .36 * v, { tip: 'sawtooth', at, bas: .02, suz: [[1700, 1500], [2900, 2500]], q: 3, titre: .02, titreHz: 38 }); } }
  altin() { if (!this.bos('altin', .04)) return; const t = this.c.currentTime; this.altS = t - (this.altT ?? -9) < .9 ? min(this.altS + 1, 8) : 0; this.altT = t; const f = hz(24 + [0, 2, 4, 7, 9, 12, 14, 16, 19][this.altS]); this.ses(f, .10, .22, { tip: 'triangle', bas: .002 }); this.ses(f * 1.5, .32, .22, { tip: 'triangle', at: .055, bas: .002 }); this.ses(f * 4.2, .06, .03, { at: .055 }); }
  inci() { if (!this.bos('inci', .1)) return; [0, 7, 12, 16, 19, 24].forEach((n, i) => { this.ses(hz(24 + n), .7, .14, { at: i * .075, k: this.eg, onemli: true }); this.ses(hz(24 + n), .5, .05, { at: i * .075, k: this.yan }); }); }
  sandik() { if (!this.bos('sandik', .3)) return; this.ses([[0, 120], [.18, 190], [.4, 150]], .42, .30, { tip: 'sawtooth', suz: [900, 1500], q: 6, titre: .09, titreHz: 21, onemli: true }); this.gur('lowpass', 600, 120, .14, .5, { at: .4 }); for (let i = 0; i < 9; i++) this.ses(hz(24 + [0, 4, 7, 11, 12, 16, 19, 23, 24][i]), .3, .14, { at: .46 + i * .05 + R() * .02, tip: 'triangle' }); }
  buyu() { if (!this.bos('buyu', .5)) return; this.ses([[0, 110], [.75, 440]], .85, .14, { tip: 'triangle', bas: .1, titre: .03, titreHz: 9, onemli: true }); this._ezgi([0, 4, 7, 12, 16, 19, 24], .085, .17); [12, 16, 19, 24].forEach((n) => this.ses(hz(n + 12), .9, .08, { at: .64, tip: 'triangle', bas: .01, onemli: true })); this.gur('highpass', 3000, 8000, .6, .05, { at: .6, bas: .05 }); }
  aci() { if (!this.bos('aci', .25)) return; this.agiz([[0, 420], [.07, 560], [.26, 260]], .28, .85, [700, 1250], [420, 900], { onemli: true }); this.gur('lowpass', 900, 160, .14, .5, { onemli: true }); }
  cop() { if (!this.bos('cop', .4)) return; this.gur('highpass', 2500, 1400, .09, .22); this.agiz([[0, 210], [.12, 240], [.42, 120]], .46, .9, [300, 2000], [620, 1000], { at: .08, titre: .07, titreHz: 17, onemli: true }); [0, -1, -6].forEach((n, i) => this.ses(hz(n), .2, .13, { at: .5 + i * .13, tip: 'triangle' })); }
  oburBasla() { if (!this.bos('obur', .5)) return; this.agiz([[0, 90], [.35, 190], [.55, 130]], .6, .7, [350, 800], [800, 1300], { titre: .10, titreHz: 26, onemli: true }); this._ezgi([0, 0, 7, 12, 19], .075, .17, { at: undefined }); this.gur('bandpass', 300, 4000, .5, .22, { bas: .4, q: .7 }); }
  gorev() { if (!this.bos('gorev', .3)) return; [[7, 0], [12, .11], [16, .22], [19, .33], [16, .44], [24, .55]].forEach(([n, at]) => { this.ses(hz(n + 12), .36, .21, { at, tip: 'triangle', onemli: true }); this.ses(hz(n), .3, .07, { at }); }); }
  // simit: 'pat' ve hava kaçıran 'pırrt'
  simit() { if (!this.bos('simit', .2)) return; this.gur('highpass', 900, 2600, .05, .7, { onemli: true }); this.ses([[0, 240], [.06, 70]], .09, .5, { onemli: true }); const p = .9 + R() * .3; this.ses([[0, 190 * p], [.18, 250 * p], [.42, 130 * p], [.62, 62 * p]], .66, .34, { at: .05, tip: 'sawtooth', suz: [[620, 300], [1500, 800]], q: 2.5, titre: .24, titreHz: 27, bas: .02, onemli: true }); this.gur('bandpass', 2600, 900, .6, .12, { at: .05, q: 1.5 }); }
  // sözsüz insan nidası: 'aa-aah!' erkek ya da kadın perdesinde
  ciyak() { if (!this.bos('ciyak', .5)) return; const p = [1, 1.55, 1.25][floor(R() * 3)] * (.94 + R() * .12); this.agiz([[0, 230 * p], [.09, 420 * p], [.16, 380 * p]], .2, .80, [560 * p, 1400], [820 * p ** .3, 1350], { onemli: true }); this.agiz([[0, 340 * p], [.12, 520 * p], [.42, 300 * p]], .46, .95, [860 * p ** .3, 1450], [640, 1150], { at: .2, titre: .035, titreHz: 7, onemli: true }); }
  dost() { if (!this.bos('dost', .4)) return; [[0, 900, 1700], [.16, 1200, 2300], [.32, 1500, 2100]].forEach(([at, a, b]) => { this.ses([[0, a], [.09, b], [.15, a * 1.1]], .17, .20, { at, bas: .02 }); this.ses([[0, a], [.09, b], [.15, a * 1.1]], .17, .05, { at: at + .03, k: this.yan }); }); [12, 16, 19].forEach((n, i) => this.ses(hz(n + 12), .5, .07, { at: .5 + i * .07, tip: 'triangle' })); }
  karin() { if (!this.bos('karin', 1)) return; const p = .9 + R() * .25; this.ses([[0, 62 * p], [.2, 96 * p], [.42, 58 * p], [.7, 120 * p], [1, 52 * p]], 1.1, .62, { tip: 'sawtooth', suz: [[260, 420], [520, 340]], q: 3, titre: .22, titreHz: 13, bas: .08, onemli: true }); this.kabarcik(4, .5); }
  // --- sürekli sesler ve müzik ---
  update(dt) {
    if (!this.hazir || this.c.state !== 'running') return; const c = this.c, t = c.currentTime, d = si(this.derin), h = si(this.hiz), s = si(this.sahil), g = si(this.gerilim), su = d > .01 ? 1 : 0, ay = (p, v, k) => p.setTargetAtTime(v, t, k);
    ay(this.su.frequency, su ? 1500 - 750 * d : 18000, .05); /* üç zaman sabiti = 0,15 sn */ ay(this.su.Q, su ? .9 : .4, .05); ay(this.yan.gain, su ? .55 : .18, .1);
    ay(this.akis.a.gain, h * h * (su ? .22 : .14), .09); ay(this.akis.b.frequency, 260 + 700 * h, .1); this.dalga += dt; const k = .5 + .5 * Math.sin(this.dalga * .72) * Math.cos(this.dalga * .19 + 1), kb = k * k; ay(this.kiyi.a.gain, (.012 + s * (.03 + .13 * kb)) * (su ? .45 : 1), .25); ay(this.kiyi.b.frequency, 480 + 1100 * kb, .3); ay(this.kopuk.a.gain, s * .045 * kb * k * (su ? .1 : 1), .35);
    this.kal.forEach((n, i) => { ay(n.a.gain, s * s * (.05 - .018 * i) * (.7 + .3 * Math.sin(this.dalga * (1.7 + i * .9) + i)) * (su ? .5 : 1), .3); ay(n.b.frequency, [520, 1150][i] * (1 + .12 * Math.sin(this.dalga * (2.3 + i * 1.1))), .2); }); ay(this.dip.a.gain, su * (.05 + .10 * d) + g * .08, .4); ay(this.ger.gain, g * g * .07, .8);
    // kıyıda çocuksu neşe: uzaktan kısa gülüş; açıkta martı; dipte seyrek kabarcık
    if ((this.neseT -= dt) < 0) { this.neseT = 2.5 + R() * 5; if (s > .35) { const p = 300 + R() * 260, n = 3 + floor(R() * 3); for (let i = 0; i < n; i++) this.agiz([[0, p * (1.1 - i * .04)], [.07, p * .86]], .09, .028 * s, [800, 1500], [700, 1300], { at: i * .12, k: this.og }); } else if (d > .3) this.kabarcik(3); }
    if ((this.martiT -= dt) < 0) { this.martiT = 6 + R() * 11; if (!su || d < .15) this.marti(.18 + .12 * R()); }
    this._muzik(t, g, su);
  }
  _muzik(t, g, su) {
    const mv = this.muzikV ?? 1, ob = this.obur ? 1 : 0; this.mg.gain.setTargetAtTime(.5 * mv * (su ? .8 : 1) * (1 - g * .45), t, .15); this.tempo = (this.tempo ?? 104) + ((ob ? 148 : 104 - g * 14) - (this.tempo ?? 104)) * .04; if (mv <= .001) { this.sonraki = 0; return; } if (this.sonraki < t - .3 || this.sonraki > t + 2) this.sonraki = t + .08; const s8 = 30 / this.tempo;
    while (this.sonraki < t + .12) { const v = this.sira++, b8 = v % 8, olcu = floor(v / 8), bol = floor(olcu / 8), B = BOLUM[[0, 0, 1, 2, 0, 1, 3, 3, 2][bol % 9]], tur = floor(bol / 9), m = olcu % 8, A = AK[B.ak[m]], at = this.sonraki - t + (b8 % 2 ? s8 * .16 : 0), nt = (i) => A[i % 4] + 12 * floor(i / 4);
      const e = B.ez[m][b8]; if (e !== '.') { const a = e.charCodeAt(0), i = a > 96 ? a - 97 : a - 65, o = a > 96 ? 12 : 24; if (R() > .06) this._mar(A[i] + o, .19 + (b8 === 0 ? .05 : 0) + R() * .02, at, 1.1); if (ob && b8 % 2 === 0) this._mar(A[i] + o + 12, .07, at + s8 / 2); }
      else if (B.vur && (v * 7 + tur * 3 + m) % 5 === 0) this._mar(nt((v * 3 + tur) % 5) + 12, .06, at, .7); // süsler: her turda başka yere düşer
      if (b8 % 4 === 3 && B.vur !== 0) for (const i of [1, 2]) this._mar(A[i], .05, at, .5); if (B.bas[b8] === 'x') { const n = b8 >= 6 ? A[2] - 24 : A[0] - 12, f = hz(n > -10 ? n - 12 : n); this.ses(f, s8 * 1.7, .30, { at, tip: 'triangle', bas: .01, k: this.mg }); this.ses(f * 2, s8, .05, { at, bas: .008, k: this.mg }); }
      if (B.vur || ob) { if (b8 % 2 || B.vur > 1) this.gur('highpass', 6500, 8000, .035, (b8 % 2 ? .055 : .03) + ob * .02, { at, k: this.mg }); if (b8 === 2 || b8 === 6) this.gur('bandpass', 1900, 1300, .05, .07, { at, q: 2, k: this.mg }); if (B.vur > 1 && (b8 === 3 || b8 === 7) || ob && b8 % 4 === 0) this.ses([[0, 330], [.05, 190]], .1, .10, { at, k: this.mg }); if (b8 === 0 || (ob && b8 === 4)) this.ses([[0, 120], [.09, 48]], .14, .22, { at, bas: .003, k: this.mg }); }
      this.sonraki += s8; }
  }
}
DenizSes.prototype['geğir'] = DenizSes.prototype.gegir;
