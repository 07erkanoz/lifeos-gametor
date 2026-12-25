// Yüzen: iskeletli kişi suda ve kıyıda. Simitte oturur, yatakta uzanır, kulaç atar, telaşla kaçar, kıyıda durur ve el sallar.
// Bütün hareket kemiklerdedir: gövde su uzayında yerleşir, el ve ayak iki kemikli IK ile sürekli yörüngeleri izler; hal değişince eski duruştan yenisine erir.
import * as M from './math.js'; import { Iskelet, qarc } from './iskelet.js'; import { durus } from './yuruyus.js';
const { clamp, lerp } = M, NB = 52, X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], T2 = Math.PI * 2, { sin, cos, exp, abs, min, max, PI } = Math, yum = (t) => t * t * (3 - 2 * t), don2 = (a, b) => Math.atan2(sin(b - a), cos(b - a));
// simidin ve yatağın ölçüleri (metre; deniz_esya.py modelleri merkezleri su yüzünden .05 yukarıda çizilir): R halka yarıçapı, r boru yarıçapı, y borunun orta yüksekliği; yatak: üst yüzey, yarı en
export const SIMIT = { R: .4675, r: .1575, y: .05 }, YATAK = { ust: .12, en: .38 };
// kulaç: elin omuza göre yolu [yan, yukarı, ileri(-)] ve zamanı. Uzan, yakala, çek, it, dirsek önde çık, öne taşı
const KULAC = [[0, .10, -.06, -.52], [.16, .09, -.16, -.53], [.32, .13, -.42, -.30], [.44, .10, -.44, .04], [.55, .14, -.24, .36], [.63, .24, .02, .42], [.76, .34, .19, .10], [.89, .22, .15, -.32]];
function yol(K, u) { u -= Math.floor(u); const n = K.length; let i = n - 1; while (i > 0 && K[i][0] > u) i--; const a = K[(i + n - 1) % n], b = K[i], c = K[(i + 1) % n], d = K[(i + 2) % n], w = (x, y) => ((y[0] - x[0]) % 1 + 1) % 1 || 1, h = w(b, c), t = (u - b[0]) / h, t2 = t * t, t3 = t2 * t, m0 = h / (w(a, b) + h), m1 = h / (h + w(c, d)), o = [0, 0, 0]; for (let k = 0; k < 3; k++) { const B = b[k + 1], C = c[k + 1]; o[k] = (2 * t3 - 3 * t2 + 1) * B + (t3 - 2 * t2 + t) * (C - a[k + 1]) * m0 + (-2 * t3 + 3 * t2) * C + (t3 - t2) * (d[k + 1] - B) * m1; } return o; }
const KARA = { dur: 1, salla: 1, 'el salla': 1, elsalla: 1 };
function slerp(E, i, D, w) { let s = 0; for (let c = 0; c < 4; c++) s += E[i + c] * D[i + c]; const k = s < 0 ? -1 : 1, a = Math.acos(min(1, abs(s))), n = sin(a), p = n < .02 ? 1 - w : sin((1 - w) * a) / n, r = n < .02 ? w : sin(w * a) / n, o = [0, 0, 0, 0]; for (let c = 0; c < 4; c++) o[c] = E[i + c] * k * p + D[i + c] * r; return M.qnorm(o); }
export class Yuzen {
  // rd: Renderer (kisiler + hareket). boy: ölçek; elde: 'r' | 'l' | null simitte ve yatakta yiyecek tutan el; simit, yatak: gerçek modelin ölçüleri
  constructor(rd, karakter, { tohum = 0, boy = 1, tint, elde = 'r', simit, yatak, stil } = {}) {
    const m = rd.kisiler?.meshes[karakter]; if (!m) throw new Error(`Karakter yok: ${karakter}. oyun.json "karakterler" ve Shell({karakterler}) içinde olmalı`);
    const H = rd.hareket, n = H.no, f = (k) => { const q = sin(tohum * 127.1 + k * 311.7) * 43758.5453; return q - Math.floor(q); }; Object.assign(this, { rd, H, m, ad: karakter, boy, tint, elde, simit: { ...SIMIT, ...simit }, yatak: { ...YATAK, ...yatak } }); this.i = new Iskelet(m, H); this.o = [f(1), f(2), f(3), f(4)]; this.t = f(5) * 40; this.faz = f(6); this.hal = null; this.korku = 0; this.irk = this.irkA = 0; this.eg = [0, 0]; this.egv = [0, 0]; this.bir = 0; this.uz = 0; this.no = Math.floor(f(7) * 8); this.kare = 0; this.gec = 1; this.salW = 0; this.p = [0, 0, 0]; this.yaw = 0; this.Q = [0, 0, 0, 1]; this.C = [0, 0, 0]; this.vurus = [];
    this.klipDur = durus(H, m, { stil: stil || m.stil || 'erkek', tohum: Math.floor(tohum) % 4 }); this.L0 = new Float32Array(NB * 4 + 3); this.PM = H.ad.map((k) => (/^(index|middle|ring|pinky|thumb)/.test(k) ? (k.endsWith('_l') ? 1 : 2) : 0)); this.tut = H.k.silahBekle ? H.ornek(H.k.silahBekle, 0, new Float32Array(NB * 4 + 3)) : null;
    const R = m.kemik, d = (a, b) => M.len(M.sub(R[n[a]], R[n[b]])); this.bacak = d('thigh_l', 'calf_l') + d('calf_l', 'foot_l'); this.kol = d('upperarm_l', 'lowerarm_l') + d('lowerarm_l', 'hand_l'); this.pel = R[n.pelvis]; this.omuz = R[n.upperarm_l][1] - this.pel[1]; this.eD = new Float32Array(NB * 4); this.eC = [0, 0, 0]; this.eQ = [0, 0, 0, 1]; this.elM = [new Float32Array(16), new Float32Array(16)]; this.guncelle(0, {}); this.hal = null; this.gec = 1;
  }
  // p: su yüzündeki yer (kıyıda ayağın bastığı yer); yaw: bakış; korku 0..1; dalga: {y, egimX: dy/dx, egimZ: dy/dz}
  // tehlike: korkulan şeyin dünya konumu (yoksa çevresine bakınır); salla 0..1: hangi halde olursa olsun bir kolunu sallar; hiz: kulaç hızı çarpanı
  guncelle(dt, { p = this.p, yaw = this.yaw, hal = this.hal || 'simit', korku = 0, dalga, tehlike, salla, hiz = 1 } = {}) {
    this.p = p; this.yaw = yaw; const kara = KARA[hal] || this.H.k[hal] && !this['_' + hal]; this.kara = !!kara; if (dalga && !kara) { this.p = [p[0], dalga.y ?? p[1], p[2]]; this.dal = dalga; } else if (kara) this.dal = null;
    this.bir += dt; const ara = this.uz > 62 ? 4 : this.uz > 38 ? 2 : 1; if (this.hal === hal && dt > 0 && (++this.kare + this.no) % ara) return this; dt = Math.min(this.bir, .12); this.bir = 0;
    const e = (k) => 1 - exp(-dt * k), hedef = clamp(korku, 0, 1); if (hedef > this.korku + .12 && this.irkA < .25) this.irkA = 1; this.irkA *= exp(-dt * 2.1); this.irk = lerp(this.irk, this.irkA, e(15)); // irkilme: ~0,1 sn'de sıçrar, yavaşça gevşer
    this.korku = lerp(this.korku, hedef, e(hedef > this.korku ? 9 : 1.6)); this.t += dt; this.hizK = hiz; this.vurus.length = 0;
    if (this.hal !== hal) { if (this.hal !== null) { this.eD.set(this.i.D); this.eC = [...this.C]; this.eQ = [...this.Q]; this.gec = 0; this.gecS = 0; } this.hal = hal; } if (this.gec < 1 && this.gecS) this.gec = Math.min(1, this.gec + dt / this.gecS);
    // suyun eğimi gövdeye gecikerek ve hafif taşarak geçer
    const h = Math.min(dt, .05); for (let i = 0; i < 2; i++) { const v = this.dal ? clamp((i ? this.dal.egimZ : this.dal.egimX) || 0, -.7, .7) : 0; this.egv[i] += ((v - this.eg[i]) * 34 - this.egv[i] * 7) * h; this.eg[i] += this.egv[i] * h; }
    const bk = tehlike ? don2(yaw, Math.atan2(-(tehlike[0] - p[0]), -(tehlike[2] - p[2]))) : sin(this.t * 1.35 + this.o[0] * 9) * .8 + sin(this.t * 2.3 + this.o[1] * 9) * .35; this.bak = lerp(this.bak ?? 0, clamp(bk, -1.15, 1.15), e(7)); this.tehlikeli = !!tehlike;
    this.salW = lerp(this.salW, salla ?? (hal === 'salla' || hal === 'el salla' || hal === 'elsalla' ? 1 : 0), e(5));
    if (kara) this._kara(KARA[hal] ? this.klipDur : hal); else (this['_' + hal] || this._simit).call(this, dt); this._salla(); if (this.gec < 1) { this.gecS ||= .5 + .7 * Math.acos(min(1, abs(this.Q.reduce((a, v, i) => a + v * this.eQ[i], 0)))) / 1.57; this._erit(yum(this.gec)); } this._eller(); this.i.matris(); return this;
  }
  // duruş temeli: hazır bekleyiş klibinin omurga ve parmak ayrıntısı; q: gövdenin su uzayındaki dönmesi, c: kalçanın su yüzüne göre yeri
  _temel(q, c, { klip = this.klipDur, parmak = .55, tutan = null, pel = false } = {}) {
    const { i: I, H, L0 } = this, k = H.k[klip], L = I.L; H.ornek(k, this.t, L0); L.set(L0); if (!pel) { L[0] = L[1] = L[2] = 0; L[3] = 1; L[NB * 4] = L[NB * 4 + 1] = L[NB * 4 + 2] = 0; }
    for (let b = 0; b < NB; b++) { const s = this.PM[b]; if (!s) continue; const j = b * 4; if (tutan && this.tut && s === (tutan === 'l' ? 1 : 2)) { for (let x = 0; x < 4; x++) L[j + x] = this.tut[(tutan === 'l' ? b + 23 : b) * 4 + x]; if (tutan === 'l') { L[j + 1] *= -1; L[j + 2] *= -1; } continue; } const w = L[j + 3] < 0 ? -1 : 1, a = 1 - parmak; let l = 0; for (let x = 0; x < 3; x++) { L[j + x] *= a * w; l += L[j + x] ** 2; } L[j + 3] = L[j + 3] * w * a + parmak; l = 1 / Math.sqrt(l + L[j + 3] ** 2); for (let x = 0; x < 4; x++) L[j + x] *= l; }
    I.kur(); this.Q = q; this.C = c; this.iQ = [-q[0], -q[1], -q[2], q[3]];
  }
  // su uzayı <-> karakter uzayı
  _ic(p) { return M.add(M.mul(M.qrot(this.iQ, M.sub(p, this.C)), 1 / this.boy), this.pel); } _dis(k) { return M.add(this.C, M.mul(M.qrot(this.Q, M.sub(typeof k === 'string' ? this.i.p(k) : k, this.pel)), this.boy)); }
  // el: su uzayında bilek hedefi; kutup: dirsek yönü; f, s: parmak ve başparmak yönü
  _el(y, p, kutup, f, s, w = 1) { this.i.ik('kol', y, this._ic(p), M.qrot(this.iQ, kutup), f ? this.i.elDon(y, M.norm(M.qrot(this.iQ, f)), M.norm(M.qrot(this.iQ, s))) : null, w); }
  // ayak: bilek hedefi, diz yönü; uc: ayağın baldırla aynı doğrultuya uzanması (radyan)
  _ayak(y, p, kutup, uc) { const I = this.i, n = this.H.no, f = n['foot_' + y]; I.ik('bacak', y, this._ic(p), M.qrot(this.iQ, kutup)); I.koy(f, M.qmul(I.d('calf_' + y), M.qaxis(X, -uc))); I.kemik(n['ball_' + y], f); }
  // su içinde ayak: eklemden bacak boyunun l katı uzakta, a öne açı, b yana açı
  _tekme(y, a, b, l, uc) { const k = y === 'l' ? -1 : 1, o = this._dis('thigh_' + y), d = [sin(b) * k, -cos(a) * cos(b), -sin(a)]; this._ayak(y, M.mad(o, d, this.bacak * l * this.boy), [k * .25, .3, -1], uc); }
  _simit(dt) {
    const S = this.simit, t = this.t, o = this.o, k = this.korku, irk = yum(clamp(this.irk, 0, 1)), g = this.boy, nef = sin(t * 1.55 + o[0] * 6), sal = sin(t * .62 + o[1] * 6) * .035, geri = .10 + .10 * irk + .05 * k, bak = this.tehlikeli ? this.bak : 0, cy = S.y + S.r + .055 - this.omuz * g + .012 * nef + sin(t * .9 + o[2] * 6) * .012 + .03 * irk, ye = this.elde, ys = ye === 'l' ? -1 : 1;
    this._temel(M.qmul(M.qaxis(Z, sal - clamp(bak, -1, 1) * .05 * k), M.qaxis(X, geri)), [sal * .3, cy, .05 + .03 * irk], { tutan: ye }); const I = this.i, sak = (1 - k); I.bak(sin(t * .4 + o[0] * 6) * .10 * sak + this.bak * (.12 + .5 * k), -geri * .55 - .05 * irk + sin(t * .31 + o[3] * 6) * .05 * sak, [.12, .16, .22, .5]);
    if (k > .02 || irk > .02) for (const [y, q] of [['l', -1], ['r', 1]]) I.don('clavicle_' + y, M.qaxis(Z, q * (.16 * irk + .07 * k))); // omuzlar kulağa çekilir
    // bacaklar oturur gibi önde, sırayla ağır ağır çırpar; korkunca hızlanır ve toplanır
    this.bf = (this.bf ?? o[2]) + dt * (.42 + .95 * k); for (const [y, f] of [['l', 0], ['r', .5]]) { const u = (this.bf + f) * T2, a = .52 + .26 * sin(u) + .16 * irk + .1 * k, l = .86 - .10 * cos(u) - .10 * irk - .03 * k; this._tekme(y, a, .13 + .03 * sin(u * .5), l, .85 + .3 * cos(u - .6)); }
    for (const [y, q] of [['l', -1], ['r', 1]]) { const tasir = y === ye, R = S.R, ust = S.y + S.r, u = t * .5 + o[1] * 6 + q; let p, f, s, kt = [q * 1, .10, .75];
      // boş kol halkanın üstünde yatar, bilek dış yana sarkar; korkunca öndeki kısmını kavrar
      const D = [q * (R + .045), ust + .035 + .006 * sin(u), -.13 + .012 * cos(u)], K = [q * (R - .13), ust + .04, -(R - .12)]; p = M.lerp3(D, K, yum(k)); f = M.lerp3([q * .55, -.18, -.95], [q * .25, -.55, -1], k); s = [-q, 0, -.35];
      if (tasir) { const yem = yum(clamp(sin(t * .37 + o[2] * 6) * 5 - 4, 0, 1)) * (1 - clamp(k * 3, 0, 1)), a = [q * .26, ust + .16, -.34 + .03 * k], kf = this._dis('head'), ag = [kf[0] + q * .06, max(ust + .06, kf[1] - .20), kf[2] - .21]; p = M.lerp3(a, ag, yem); p = M.add(p, [0, .008 * nef, .06 * irk]); f = [-q * .55, .22, -.8]; s = [-q * .1, 1, .12]; kt = [q * .75, -1, .25]; }
      if (irk > .02) { const c = [q * .20, ust + .27, -.27]; p = M.lerp3(p, tasir ? M.add(p, [q * .05, .05, .07]) : c, irk); if (!tasir) { f = M.lerp3(f, [q * .15, .95, -.3], irk); s = M.lerp3(s, [-q, .1, 0], irk); kt = M.lerp3(kt, [q, -.5, .3], irk); } }
      this._el(y, M.mul(p, 1), kt, f, s); }
  }
  _yatak(dt) {
    const A = this.yatak, t = this.t, o = this.o, k = this.korku, irk = yum(clamp(this.irk, 0, 1)), nef = sin(t * 1.35 + o[0] * 6), kal = k * .55 + irk * .25, ye = this.elde; // korkunca dirsekleri üstünde doğrulur
    this._temel(M.qaxis(X, 1.50 - kal * .32), [0, A.ust + .105 + kal * .02, -.02], { tutan: ye }); const I = this.i; I.bak(sin(t * .33 + o[1] * 6) * .16 * (1 - k) + this.bak * .55 * k, -.20 - kal * .85 + .012 * nef, [.26, .30, .22, .3]);
    for (const [y, q] of [['l', -1], ['r', 1]]) { const kiv = y === 'l' ? .5 + .5 * sin(t * .23 + o[2] * 6) : 0, h = this._dis('thigh_' + y), b = this.bacak * this.boy, z = lerp(.965, .70, kiv * .75 + k * .4); this._ayak(y, [q * (.115 + .02 * k), A.ust + .075, h[2] - b * z], [q * .12, 1, -.15], lerp(.75, .12, kiv + k * .5) + .06 * sin(t * .8 + q));
      const om = this._dis('upperarm_' + y); let p, f, s, kt = [q, .1, .6]; if (y === ye) { p = [q * .20, A.ust + .42 + .008 * nef - .04 * k, om[2] - .24]; f = [-q * .45, .35, -.85]; s = [0, 1, .15]; kt = [q, -.6, .2]; } else { const su = yum(clamp(sin(t * .19 + o[3] * 6) * 3 + .3, 0, 1)) * (1 - k); p = M.lerp3([q * .10, A.ust + .245 + .008 * nef, om[2] - .36], [q * (A.en + .17), A.ust - .10, om[2] - .24 + .05 * sin(t * .7)], su); f = M.lerp3([-q * .8, -.05, -.55], [q * .2, -.75, -.7], su); s = M.lerp3([-q * .3, -.1, -1], [-q * .5, 0, -.9], su); p = M.lerp3(p, [q * (A.en - .04), A.ust + .05, om[2] - .20], k); f = M.lerp3(f, [q * .3, -.2, -1], k); s = M.lerp3(s, [-q, 0, -.2], k); }
      this._el(y, p, kt, f, s); }
  }
  // serbest stil: gövde kendi ekseninde yuvarlanır, kollar yarım döngü arayla, bacak bir kulaçta altı vuruş
  _yuz(dt) { this._kulac(dt, { tempo: .62, yatik: 1.47, yuk: -.10, yuvar: .52, basY: .30, vur: .14, tel: 0 }); }
  _cirpin(dt) { this._kulac(dt, { tempo: 1.12, yatik: 1.27, yuk: -.13, yuvar: .30, basY: .78, vur: .17, tel: 1 }); }
  _kulac(dt, { tempo, yatik, yuk, yuvar, basY, vur, tel }) {
    const eski = this.faz; this.faz += dt * tempo * this.hizK; const u = this.faz, r = sin((u + .02) * T2) * yuvar, g = this.boy, I = this.i, sag = Math.floor(u) % 2, solu = tel ? 0 : yum(clamp(sin((u - .60) * T2) * 1.6, 0, 1)) * sag;
    this._temel(M.qmul(M.qaxis(Y, -.03 * sin(u * T2)), M.qmul(M.qaxis(X, -yatik), M.qaxis(Y, r))), [0, yuk + .015 * sin(u * 2 * T2), .12], { parmak: .82 });
    I.bak(-r * .55 - solu * .95 + (tel ? this.bak * .25 : 0), basY, [.10, .16, .22, .52]);
    for (const [y, q, f] of [['l', -1, 0], ['r', 1, .5]]) { const v = u + f, w = yol(KULAC, v), a = v - Math.floor(v), hava = yum(clamp((a - .57) / .1, 0, 1)) * yum(clamp((1.02 - a) / .1, 0, 1)), om = this._dis('upperarm_' + y); // köprücük kemiği ileri uzanırken açılır
      const ile = clamp(-w[2] * 1.4, -.4, 1); I.don('clavicle_' + y, M.qaxis(Z, q * .28 * ile)); const O = lerp(om[1], yuk + .06, .55), p = [q * w[0] * (tel ? 1.15 : 1) + om[0] * .8, O + w[1] * (hava > .5 && tel ? 1.25 : 1), om[2] + w[2] * this.kol / .53]; const cek = 1 - hava, i0 = w[2] < 0 ? 1 : .4;
      this._el(y, p, M.lerp3([q * 1, .55, -.1], [q * .7, 1, .1], hava), M.lerp3([-q * .05, -(1 - i0 * .55) - .1, -i0], [q * .05, -.55, -.75], hava), [-q, -.05 * cek, -.12]);
      const once = eski + f; if (dt > 0 && Math.floor(v - .985) > Math.floor(once - .985)) this.vurus.push({ p: this.dunya(p), guc: tel ? 1 : .45 }); // el suya girdi: oyun sıçrama çizebilir
      const b = (u * 3 + (q > 0 ? .5 : 0)) * T2, s1 = sin(b), h = this._dis('thigh_' + y), l = .955 - .05 * (.5 + .5 * cos(b)) - .05 * tel, ac = s1 * vur - (tel ? .17 : .09); this._ayak(y, [h[0] + q * .015, h[1] + sin(ac) * this.bacak * l * g, h[2] + cos(ac) * this.bacak * l * g], [q * .12, -1, -.1], 1.15 + .25 * cos(b)); }
  }
  // dik durup su çiğneme (hal: 'bekler'): kollar yanda yatay sekiz çizer
  _bekler(dt) {
    const t = this.t, o = this.o, k = this.korku, irk = yum(clamp(this.irk, 0, 1)), g = this.boy; this.bf = (this.bf ?? o[2]) + dt * (.75 + .6 * k); const u = this.bf * T2; this._temel(M.qaxis(X, .02 + .12 * irk - .10 * (1 - k)), [0, -.10 - this.omuz * g + .02 * sin(u * 2), .04], { parmak: .8 }); this.i.bak(this.bak * (.2 + .5 * k), .06, [.1, .15, .25, .5]);
    for (const [y, q] of [['l', -1], ['r', 1]]) { const v = u + (q > 0 ? PI : 0); this._tekme(y, .45 + .28 * sin(v), .22 + .1 * cos(v), .84 - .09 * cos(v), .5 + .4 * cos(v)); const w = u * .9 + (q > 0 ? .5 : 0); this._el(y, [q * (.44 + .13 * sin(w)), -.20 + .03 * sin(2 * w), -.26 + .05 * cos(w)], [q, -.1, .8], [q * .35, -.1, -1], [-q, .35 * cos(w), -.2]); }
  }
  _kara(klip) { this._temel([0, 0, 0, 1], [0, 0, 0], { klip, parmak: 0, pel: true }); this.C = [0, this.pel[1] * this.boy, 0]; if (this.korku > .02) this.i.bak(this.bak * .6 * this.korku, .10 * this.irk, [.12, .18, .25, .45]); }
  // el sallama: kol yandan yukarı kalkar, ön kol dirsekten gider gelir, gövde karşı yana hafif yaslanır
  _salla() {
    const w = yum(this.salW); if (w < .01) return; const y = !this.kara && this.elde === 'l' || this.kara ? 'r' : 'l', q = y === 'l' ? -1 : 1, om = this._dis('upperarm_' + y), s = sin(this.t * 7.6), k = this.kol * this.boy, up = [0, 1, 0]; this.i.don('clavicle_' + y, M.qaxis(Z, q * .30 * w)); this._el(y, M.add(om, [q * (.17 + .11 * s) * k / .53, .80 * k - .05 * k * s * s, -.16 * k]), [q, -.35, -.05], M.add(M.mul(up, 1), [q * .38 * s, 0, -.12]), [-q, .1, .15], w);
  }
  // hal geçişi: donmuş eski duruş yenisine erir
  _erit(w) { const I = this.i, { D } = I, E = this.eD, U = this.H.ust; for (let b = 0; b < NB; b++) { I.koy(b, slerp(E, b * 4, D, w)); if (U[b] >= 0) I.yer(b, U[b]); } this.Q = slerp(this.eQ, 0, this.Q, w); this.C = M.lerp3(this.eC, this.C, w); }
  get _kok() { const e = this.eg, n = M.norm([-e[0], 1, -e[1]]), q = this.dal ? qarc(Y, n) : null, y = M.qyaw(this.yaw); return q ? M.qmul(q, y) : y; }
  dunya(k) { const v = typeof k === 'string' ? this._dis(k) : k; return M.add(this.p, M.qrot(this._kok, v)); }
  // elde tutulan şeyin çerçevesi (su uzayı): +Y başparmak yönü, -Z parmaklar, köken avuç içi
  _eller() { const I = this.i; this.elS = ['l', 'r'].map((y, i) => { const d = I.d('hand_' + y), [F, S] = this.H.elf[i], f = M.norm(M.qrot(d, F)), s0 = M.qrot(d, S), s = M.norm(M.mad(s0, f, -M.dot(f, s0))), n = M.mul(M.cross(f, s), i ? -1 : 1); return { p: this._dis(M.add(I.p('hand_' + y), M.add(M.mul(f, .085), M.mul(n, .035)))), f: M.qrot(this.Q, f), s: M.qrot(this.Q, s) }; }); }
  // dönen: {kisi: S.kisiler girdisi, el: [sol, sağ dünya matrisi]}. uz: kameraya uzaklık (uzaktaki seyrek güncellenir)
  ciz(uz = 0) {
    this.uz = uz; const K = this._kok, q = M.qmul(K, this.Q), mat = M.trs(M.add(this.p, M.add(M.qrot(K, this.C), M.mul(M.qrot(q, this.pel), -this.boy))), q, this.boy);
    this.elS.forEach((e, i) => { const p = M.add(this.p, M.qrot(K, e.p)), z = M.mul(M.qrot(K, e.f), -1), y = M.qrot(K, e.s), x = M.cross(y, z); this.elM[i].set([...x, 0, ...y, 0, ...z, 0, ...p, 1]); });
    return { kisi: { m: this.ad, kemik: this.i.out, mat, tint: this.tint, uz }, el: this.elM };
  }
}
