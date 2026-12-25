// Obur köpek balığı oyununun kuralları (yandan bakış, z = 0 düzlemi, su yüzeyi y = 0). Çizim, ses ve DOM bilmez; aynı tohum aynı oyunu verir.
//   const sim = new OburSim(dunya, tarif, { tohum: 1 }); sim.dinle((ad, veri) => ...); sim.adim(1 / 120, { x, y, hizlan })
// dunya: Yuzucu'nun dünyası { taban(x), su(x, t), x0, x1, engeller?, akinti? }
// tarif (hepsi isteğe bağlı, metre):
//   baslangic [x, y], zorluk 'kolay' | 'normal', canliTur { tur: { ...CANLI_TUR alanlarını ezer } }, kural { ...KURAL alanlarını ezer }
//   canlilar [{ tur, adet, x: [a, b], y: [a, b], grup? }]   grup: birlikte gezen sayısı (sürü türlerinde bir sürünün balık sayısı). Taban canlılarında ve martıda y gerekmez
//   insanlar [{ x, kiyi?, yiyecek? }]   coplar [{ tur?: sise | poset | kutu, adet, x: [a, b], y: [a, b] }]
//   altinlar [{ x, y, n, dx?, dy?, yay? }]   n altın, aralık (dx, dy), yay: ortadaki yükselme   sandiklar [[x, y?]]   inciler [[x, y?]]   (y yoksa tabana oturur)
//   bolgeler [[x0, x1, y0, y1, ad]]   gorevler [{ metin, tur: ye | sicra | sandik | bolge | inci | seri, hedef?, adet?, odul? }]
//     hedef: ye → tür adı (yoksa hepsi), sicra → en az yükseklik (m), bolge → bölge adı; seri → adet uzunluğunda seri. odul: altın. Sırayla üçü birden etkin
// Canlı: { i, tur, T (tür satırı), p, prev, v, yon, donuk, egim, faz, genlik, boy, hal, t, tint, ek, korku, sag }. sag = false olanı çizme.
//   ek: balon 0..1 şişme | fener 0..1 ışık | denizanasi 0..1 nabız | ahtapot 0..1 mürekkep sonrası solma | kilic 0..1 nişan | insan yiyecek adı | palyaco yuva sırası (sim.yuvalar)
import { Yuzucu } from './yuzucu.js'; import { Suru } from './suru.js'; import { clamp, lerp, mulberry } from './math.js';
// sv: yenebildiği seviye, tok: doyurma, buy: büyüme puanı, gor: köpeği görme uzaklığı, dav: davranış, aci: dokununca acıtır, dog: yeniden doğma süresi (sn)
const B = { sv: 0, boy: .6, hiz: 1.6, kacHiz: 6, gor: 4.5, puan: 10, tok: .04, buy: 1, dav: 'balik', dog: 14, z: [-1.6, .9] };
export const CANLI_TUR = {
  hamsi: { ...B, suru: true, boy: .36, hiz: 2.4, kacHiz: 6.4, puan: 5, tok: .016, buy: 1, z: [-2.5, 1.2] },
  palyaco: { ...B, boy: .5, dav: 'palyaco', kacHiz: 5, gor: 3.6, puan: 20, tok: .05, buy: 3 },
  cerrah: { ...B, boy: .62, puan: 15, tok: .045, buy: 2 }, kelebek: { ...B, boy: .55, hiz: 1.3, kacHiz: 5.4, puan: 15, tok: .045, buy: 2 }, papagan: { ...B, boy: .85, hiz: 1.8, puan: 20, tok: .06, buy: 3 },
  orkinos: { ...B, suru: true, sv: 2, boy: 1.35, hiz: 4.2, kacHiz: 8.4, gor: 7, puan: 60, tok: .09, buy: 8, ara: 1.5, z: [-2.2, 1] },
  kilic: { ...B, sv: 3, boy: 2.9, hiz: 3, kacHiz: 9, gor: 14, puan: 250, tok: .25, buy: 25, dav: 'kilic', dog: 30, z: [0, 0] },
  balon: { ...B, sv: 3, boy: .8, hiz: .9, kacHiz: 2.2, gor: 3.4, puan: 80, tok: .1, buy: 8, dav: 'balon', dog: 20, z: [-.4, .4] },
  fener: { ...B, sv: 3, boy: 1.5, hiz: 1, kacHiz: 5, gor: 9, puan: 180, tok: .18, buy: 18, dav: 'fener', dog: 30, z: [0, 0] },
  vatoz: { ...B, sv: 1, boy: 1.7, hiz: 1.5, kacHiz: 6.6, gor: 5, puan: 70, tok: .12, buy: 8, dav: 'vatoz', dog: 22, z: [-.6, .3] },
  ahtapot: { ...B, sv: 1, boy: 1.3, hiz: .6, kacHiz: 8.5, gor: 4.6, puan: 90, tok: .14, buy: 10, dav: 'ahtapot', dog: 25, z: [-.5, .3] },
  denizanasi: { ...B, sv: 3, boy: .9, hiz: .7, puan: 40, tok: .05, buy: 5, aci: true, dav: 'denizanasi', dog: 20, z: [-.3, .3] },
  yengec: { ...B, boy: .55, hiz: .9, kacHiz: 2.4, gor: 3.5, puan: 25, tok: .055, buy: 3, dav: 'yengec', z: [-.7, .5] },
  denizati: { ...B, boy: .42, hiz: .4, kacHiz: 1.6, gor: 2.5, puan: 30, tok: .04, buy: 3, z: [-.8, .4] },
  kaplumbaga: { ...B, dost: true, boy: 1.7, hiz: 1.1, puan: 50, tok: .07, dav: 'kaplumbaga', z: [-.8, .3] },
  yunus: { ...B, dost: true, boy: 2.5, hiz: 3.5, kacHiz: 12, gor: 15, puan: 200, tok: .08, dav: 'yunus', z: [-1.2, -.8] },
  marti: { ...B, boy: .9, hiz: 4, kacHiz: 5.5, gor: 3.6, puan: 120, tok: .12, buy: 10, dav: 'marti', dog: 18, z: [-.5, .5] },
  insan: { ...B, boy: 1.5, hiz: 1.3, kacHiz: 2.6, gor: 9, puan: 100, tok: .18, buy: 8, dav: 'insan', dog: 8, z: [0, 0] },
  sise: { ...B, cop: true, boy: .5, hiz: .25, puan: 0, tok: -.08, dav: 'cop', dog: 20, z: [0, 0] }, poset: { ...B, cop: true, boy: .7, hiz: .35, puan: 0, tok: -.1, dav: 'cop', dog: 20, z: [0, 0] }, kutu: { ...B, cop: true, boy: .4, hiz: .3, puan: 0, tok: -.08, dav: 'cop', dog: 20, z: [0, 0] },
};
export const SEVIYE = [{ ad: 'Yavru', esik: 0, boy: 3, hiz: 9, sicrama: 3.5 }, { ad: 'Genç', esik: 70, boy: 3.6, hiz: 9.8, sicrama: 3.6 }, { ad: 'Dişli', esik: 260, boy: 4.3, hiz: 10.6, sicrama: 3.7 }, { ad: 'Dev', esik: 850, boy: 5.1, hiz: 11.4, sicrama: 3.8 }, { ad: 'Efsane', esik: 2200, boy: 6, hiz: 12.2, sicrama: 3.9 }];
export const KURAL = { aclik: { kolay: 100, normal: 55 }, aclikArtis: .5, aci: { kolay: .08, normal: .14 }, dokunulmaz: 1.2, seriAra: 2.2, carpanAdim: 5, carpanSon: 5, oburSure: 8, oburYeme: 45, dogUzak: 34, yakin: 42, copAralik: 1.2 };
export const YIYECEK = ['karpuz', 'dondurma', 'misir', 'sandvic', 'kurabiye'];
const TABAN = { yengec: .16, vatoz: .45, ahtapot: .4 }, um = (dt, k) => 1 - Math.exp(-dt * k);
export class OburSim {
  constructor(dunya, tarif = {}, { tohum = 1, zorluk, enIyi = 0 } = {}) {
    this.w = dunya; this.T = tarif; this.tohum = tohum; this.zorluk = zorluk ?? tarif.zorluk ?? 'kolay'; this.B = { ...KURAL, ...tarif.kural }; this.enIyi = enIyi; this.L_ = [];
    this.tur = {}; for (const k of new Set([...Object.keys(CANLI_TUR), ...Object.keys(tarif.canliTur || {})])) this.tur[k] = { ...(CANLI_TUR[k] ?? B), ...tarif.canliTur?.[k], ad: k };
    this.kopek = new Yuzucu(dunya, SEVIYE[0]); this.kopek.dinle((ad, v) => this.govde(ad, v)); this.avci = [this.kopek]; this.agizda = []; this.kiyi = [];
    for (let x = dunya.x0 + 1, o = dunya.taban(x - 1) > -.9; x <= dunya.x1; x++) { const k = dunya.taban(x) > -.9; if (k !== o) this.kiyi.push(k ? x : x - 1); o = k; } this.bastan();
  }
  dinle(f) { this.L_.push(f); return () => this.L_.splice(this.L_.indexOf(f), 1); }
  ol(ad, v) { for (const f of this.L_) f(ad, v); }
  get buyumeOran() { const a = SEVIYE[this.seviye].esik, b = SEVIYE[this.seviye + 1]?.esik; return b ? clamp((this.buyume - a) / (b - a), 0, 1) : 1; }
  ar(a, b) { return a + (b - a) * this.r(); }
  bastan() {
    const { T, w } = this; this.r = mulberry(this.tohum * 1013 + 7); const [x, y] = T.baslangic ?? [(w.x0 + w.x1) / 2, -4]; Object.assign(this, { t: 0, adimN: 0, cene: 0, kapan: 0, tokluk: 1, seviye: 0, buyume: 0, puan: 0, altin: 0, seri: 0, seriT: 0, seriEn: 0, carpan: 1, oburDolu: 0, obur: 0, dokunulmaz: 0, copT: 0, uyari: 0, acikti: false, bitti: false, yenen: 0, yenenTur: {}, sicraEn: 0, inci: 0, bolge: null, gezilen: new Set(), oto: null });
    this.boyutla(); this.kopek.s.boy = SEVIYE[0].boy; this.kopek.kat = 1; this.kopek.yer(x, y); this.ag = [x, y]; this.agR = 1;
    this.canli = []; this.suru = []; this.gruplar = []; this.yuvalar = []; this.sacilan = []; let sn = 0;
    for (const o of T.canlilar || []) { const tt = this.tur[o.tur]; if (!tt) throw new Error('Bilinmeyen canlı türü: ' + o.tur); const X = o.x ?? [w.x0 + 5, w.x1 - 5], Y = o.y ?? [-14, -3], adet = o.adet ?? 1;
      if (tt.suru) { const g = Math.max(1, o.grup ?? 60); for (let k = 0; k < adet; k += g) { const n = Math.min(g, adet - k), ex = this.denizX(X), s = new Suru(w, { tur: o.tur, n, ev: [ex, this.ar(...Y)], gez: [Math.min(12, (X[1] - X[0]) / 2), Math.min(3, (Y[1] - Y[0]) / 2)], hiz: tt.hiz, kacHiz: tt.kacHiz, gor: tt.gor, boy: tt.boy, ara: tt.ara ?? .55, z: tt.z, dog: tt.dog, uzak: this.B.dogUzak, tohum: this.tohum * 31 + ++sn }); s.T = tt; this.suru.push(s); } continue; }
      const g = o.grup ?? 1; let G = null; for (let k = 0; k < adet; k++) { if (g > 1 && k % g === 0) this.gruplar.push(G = { X, Y, x: 0, y: 0, hx: 0, hy: 0, t: 0, n: 0 }), this.grupYer(G); this.canliEkle(o.tur, X, Y, G); } }
    for (const o of T.insanlar || []) { const c = this.canliEkle('insan', [o.x, o.x], [0, 0]); c.yiyecek = c.ek = o.yiyecek ?? YIYECEK[Math.floor(this.r() * YIYECEK.length)]; c.kiyi = o.kiyi ?? this.kiyi.reduce((a, b) => (a === null || Math.abs(b - o.x) < Math.abs(a - o.x) ? b : a), null) ?? o.x; }
    for (const o of T.coplar || []) for (let k = 0; k < (o.adet ?? 1); k++) this.canliEkle(o.tur ?? ['sise', 'poset', 'kutu'][Math.floor(this.r() * 3)], o.x ?? [w.x0 + 5, w.x1 - 5], o.y ?? [-14, -1]);
    this.altinlar = []; for (const o of T.altinlar || []) for (let k = 0; k < o.n; k++) { const q = k - (o.n - 1) / 2, h = o.n > 1 ? q / ((o.n - 1) / 2) : 0, X = o.x + q * (o.dx ?? 1), Y = o.y + q * (o.dy ?? 0) + (o.yay ?? 0) * (1 - h * h); this.altinlar.push({ x: X, y: Math.max(Y, w.taban(X) + .5), z: 0, al: false, bekle: 0 }); }
    this.sandiklar = (T.sandiklar || []).map(([x, y], i) => ({ i, x, y: y ?? w.taban(x), hal: 'kapali', acik: 0, t: 0 })); this.inciler = (T.inciler || []).map(([x, y], i) => ({ i, x, y: y ?? w.taban(x), al: false, acik: 0 }));
    this.bekleyen = (T.gorevler || []).map((g, i) => ({ adet: 1, odul: 10, ...g, i, n: 0, bitti: false })); this.gorev = []; this.gorevBiten = 0; this.gorevAl(); this.ol('bastan');
  }
  canliEkle(tur, X, Y, G = null) { const T = this.tur[tur], c = { i: this.canli.length, tur, T, p: [0, 0, 0], prev: [0, 0, 0], v: [0, 0, 0], yon: 1, donuk: 1, egim: 0, faz: this.r() * 6.28, genlik: .5, boy: T.boy * this.ar(.88, 1.14), hal: 'gezer', t: this.r() * 9, tint: this.r(), ek: 0, korku: 0, sag: true, X, Y, G, ev: [0, 0], hx: 0, hy: 0, zev: 0, sure: 0, bekle: 0, nefes: 1, yakin: false, alt: 0, ust: 0, kiyi: 0, yiyecek: null, ox: 0, oy: 0, hav: false, cift: false };
    if (T.dav === 'palyaco') { const x = this.denizX(X); c.ek = this.yuvalar.length; if (G) { G.yuva ??= this.yuvalar.push({ x, y: this.w.taban(x), r: .9 }) - 1; c.ek = G.yuva; } else this.yuvalar.push({ x, y: this.w.taban(x), r: .9 }); }
    this.canli.push(c); if (G) { G.n++; c.ox = this.ar(-1, 1) * (.6 + T.boy * 1.3); c.oy = this.ar(-1, 1) * (.4 + T.boy * .8); } this.yerles(c, true); return c; }
  // aralıkta suyun yeterince derin olduğu bir x
  denizX(X, d = 2) { let x = this.ar(X[0], X[1]); for (let k = 0; k < 12 && this.w.taban(x) > -d; k++) x = this.ar(X[0], X[1]); return x; }
  grupYer(G) { G.x = G.hx = this.denizX(G.X); G.y = G.hy = this.suY(G.x, this.ar(...G.Y)); G.t = this.ar(1, 5); }
  suY(x, y, p = .8) { const a = this.w.taban(x) + p, u = -p; return a < u ? clamp(y, a, u) : (a + u) / 2; }
  yerles(c, ilk) {
    const { T, p } = c, [kx, ky] = this.kopek.p; let x, y; const G = c.G; if (T.dav === 'palyaco') { const o = this.yuvalar[c.ek]; x = o.x + this.ar(-.8, .8); y = o.y + this.ar(.7, 1.5); }
    else if (T.dav === 'insan') { x = c.X[0]; y = 0; } else { if (G) { if (!ilk && Math.hypot(G.x - kx, G.y - ky) < this.B.dogUzak + 3) { if (G.n) return false; this.grupYer(G); } x = G.x + c.ox; y = G.y + c.oy; } else { x = this.denizX(c.X); y = this.ar(...c.Y); } x = clamp(x, this.w.x0 + 2, this.w.x1 - 2); y = T.dav === 'marti' ? this.ar(3.5, 8) : TABAN[c.tur] ? this.w.taban(x) + TABAN[c.tur] : this.suY(x, y); }
    if (!ilk && Math.hypot(x - kx, y - ky) < this.B.dogUzak) return false; if (!ilk && G) G.n++;
    c.zev = this.ar(...T.z); p[0] = c.ev[0] = c.hx = x; p[1] = c.ev[1] = c.hy = y; p[2] = c.zev; c.prev[0] = x; c.prev[1] = y; c.prev[2] = p[2]; c.v[0] = c.v[1] = c.v[2] = 0; c.sag = true; c.hal = T.dav === 'marti' ? 'ucar' : T.dav === 'insan' ? 'yuzer' : 'gezer'; c.nefes = 1; c.sure = this.ar(1, 5); c.korku = 0; c.hav = false; c.bekle = 0; c.yakin = false;
    if (typeof c.ek === 'number' && T.dav !== 'palyaco') c.ek = 0; this.olc(c); return true;
  }
  olc(c) { c.alt = this.w.taban(c.p[0]) + (TABAN[c.tur] ?? c.boy * .3); c.ust = this.w.su(c.p[0], this.t) - c.boy * .3; }
  sil(c) { c.sag = false; c.hal = 'yok'; c.bekle = c.T.dog * this.ar(.7, 1.3); if (c.G) c.G.n--; }
  boyutla() { const s = SEVIYE[this.seviye], k = this.kopek.s; k.hiz = s.hiz; k.sicrama = s.sicrama; k.atik = 1 - this.seviye * .05; }
  govde(ad, v) { this.ol(ad, v); if (ad === 'cikti') { for (const c of this.canli) if (c.tur === 'yunus' && c.sag && c.hal === 'yaris') { c.hal = 'sicrar'; c.cift = true; c.sure = 3; } } else if (ad === 'girdi' && v.yuk > .8) { this.sicraEn = Math.max(this.sicraEn, v.yuk); this.ol('sicradi', { yuk: v.yuk, x: v.x }); this.gorevSay('sicra', v.yuk); } }
  yenir(c) { const T = c.T; return !T.dost && !T.cop && (T.sv <= this.seviye || this.obur > 0) && c.hal !== 'saklandi' && c.hal !== 'kaciyor' && c.hal !== 'kiyida'; }
  doy(d) { this.tokluk = clamp(this.tokluk + d, 0, 1); }
  acit(neden, x, y, d = this.B.aci[this.zorluk]) {
    if (this.dokunulmaz > 0 || this.obur > 0 || this.bitti) return false; this.dokunulmaz = this.B.dokunulmaz; const k = this.kopek, dx = k.p[0] - x, dy = k.p[1] - y, h = Math.hypot(dx, dy) || 1; k.v[0] = dx / h * 7; if (k.suda) k.v[1] = dy / h * 5;
    this.tokluk = this.zorluk === 'kolay' ? Math.max(Math.min(this.tokluk, .06), this.tokluk - d) : Math.max(0, this.tokluk - d); this.seriBit(); this.ol('aci', { neden, x, y }); return true;   // kolayda acı tek başına oyunu bitirmez
  }
  seriBit() { this.seri = 0; this.carpan = 1; }
  ye(c, T = c.T) {
    const b = this.B; this.seri++; this.seriT = b.seriAra; this.seriEn = Math.max(this.seriEn, this.seri); this.carpan = Math.min(b.carpanSon, 1 + Math.floor(this.seri / b.carpanAdim)); const puan = Math.round(T.puan * this.carpan * (this.obur > 0 ? 2 : 1));
    this.kopek.enerji = Math.min(1, this.kopek.enerji + .07); this.puan += puan; this.yenen++; this.yenenTur[T.ad] = (this.yenenTur[T.ad] || 0) + 1; this.doy(T.tok / (1 + .22 * Math.max(0, this.seviye - T.sv))); this.buyume += T.buy; this.ol('yedi', { c, tur: T.ad, puan, carpan: this.carpan, seri: this.seri });
    if (T.dav === 'marti') this.ol('marti', { c }); if (this.obur <= 0 && (this.oburDolu += (1 + T.buy * .15) / b.oburYeme) >= 1) { this.obur = b.oburSure; this.oburDolu = 0; this.kopek.enerji = 1; this.ol('obur', { sure: b.oburSure }); }
    while (this.seviye < SEVIYE.length - 1 && this.buyume >= SEVIYE[this.seviye + 1].esik) { this.seviye++; this.boyutla(); this.doy(.3); this.ol('buyudu', { seviye: this.seviye, ad: SEVIYE[this.seviye].ad }); }
    this.gorevSay('ye', 1, T.ad); this.gorevSay('seri', this.seri);
  }
  gorevAl() { while (this.gorev.length < 3 && this.bekleyen.length) { const g = this.bekleyen.shift(); this.gorev.push(g); if (g.tur === 'bolge' && this.gezilen.has(g.hedef)) this.gorevBit(g); else if (g.tur === 'inci' && this.inci) { g.n = Math.min(g.adet, this.inci); if (g.n >= g.adet) this.gorevBit(g); } } }
  gorevBit(g) { g.bitti = true; g.n = g.adet; this.gorev.splice(this.gorev.indexOf(g), 1); this.gorevBiten++; this.altin += g.odul; this.puan += g.odul * 10; this.ol('gorev', { g }); }
  gorevSay(tur, n, ad) { let b = null; for (const g of this.gorev) { if (g.tur !== tur) continue; if (tur === 'ye' ? g.hedef && g.hedef !== ad : tur === 'sicra' ? n < (g.hedef ?? 1) : tur === 'bolge' ? g.hedef !== ad : false) continue; g.n = tur === 'seri' ? Math.max(g.n, n) : g.n + 1; if (g.n >= g.adet) (b ??= []).push(g); } if (b) { for (const g of b) this.gorevBit(g); this.gorevAl(); } }
  ozet() { return { sure: this.t, puan: Math.round(this.puan), enIyi: Math.max(this.enIyi, Math.round(this.puan)), seviye: this.seviye, seviyeAd: SEVIYE[this.seviye].ad, yenen: this.yenen, yenenTur: { ...this.yenenTur }, altin: this.altin, inci: this.inci, gorev: this.gorevBiten, seriEn: this.seriEn, sicraEn: this.sicraEn }; }
  adim(dt, g = {}) {
    dt = this.sonDt = Math.min(dt, 1 / 30); this.t += dt; this.adimN++; const b = this.B, k = this.kopek; k.kat = this.obur > 0 ? 1.25 : 1; k.s.boy += (SEVIYE[this.seviye].boy - k.s.boy) * um(dt, 1.6); k.adim(dt, this.bitti ? {} : g.dumen ? this.avYardimi(g) : g);
    const boy = k.s.boy, cx = Math.cos(k.egim) * k.yon, cy = Math.sin(k.egim); this.agR = (.3 + boy * .17) * (k.hizli ? 1.22 : 1); this.bx = cx; this.by = cy; this.ag[0] = k.p[0] + cx * boy * .4; this.ag[1] = k.p[1] + cy * boy * .4; this.agizda.length = 0; this.onunde = false;
    this.dokunulmaz = Math.max(0, this.dokunulmaz - dt); this.copT = Math.max(0, this.copT - dt); this.uyari = Math.max(0, this.uyari - dt);
    if (this.seri && (this.seriT -= dt) <= 0) this.seriBit(); if (this.obur > 0) { this.obur -= dt; if (this.obur <= 0) { this.obur = 0; this.ol('oburBitti'); } } else if (!this.seri) this.oburDolu = Math.max(0, this.oburDolu - dt * .012);
    for (const G of this.gruplar) { G.t -= dt; const dx = G.hx - G.x, dy = G.hy - G.y, d = Math.hypot(dx, dy); if (d > .1) { const h = Math.min(1.1, d) * dt / d; G.x += dx * h; G.y += dy * h; } if (G.t <= 0) { G.t = this.ar(4, 10); G.hx = clamp(G.x + this.ar(-9, 9), G.X[0], G.X[1]); G.hy = this.suY(G.hx, clamp(G.y + this.ar(-3, 3), G.Y[0], G.Y[1])); } }
    this.suruler(dt); const n = this.adimN, C = this.canli, kx = k.p[0], ky = k.p[1];
    for (let i = 0; i < C.length; i++) { const c = C[i]; if (!c.sag) { if ((n + i & 31) === 0 && (c.bekle -= dt * 32) <= 0) this.yerles(c, false); continue; } const dx = c.p[0] - kx, dy = c.p[1] - ky; if (dx > b.yakin || dx < -b.yakin || dy > b.yakin || dy < -b.yakin) { if ((n + i & 7) === 0) { this.canliAdim(c, dt * 8, dx, dy, 99); c.prev[0] = c.p[0]; c.prev[1] = c.p[1]; c.prev[2] = c.p[2]; } } else this.canliAdim(c, dt, dx, dy, Math.sqrt(dx * dx + dy * dy)); }
    if (!this.bitti) { this.agiz(dt); this.toplanan(dt); this.aclik(dt); } else this.cene = Math.max(0, this.cene - dt * 5);
  }
  // önündeki yenebilir ava doğru dümeni hafifçe kırar: oyuncu yönü verir, ısırık boşa gitmez
  avYardimi(g) {
    const k = this.kopek, m = Math.hypot(g.x, g.y), Y = (this.yrd ??= { x: 0, y: 0, hizlan: 0, dumen: 1 }); Y.x = g.x; Y.y = g.y; Y.hizlan = g.hizlan; if (m < .15 || !k.suda) return Y; const ux = g.x / m, uy = g.y / m, U = 3 + k.s.boy; let en = U, hx = 0, hy = 0;
    const bak = (x, y) => { const dx = x - k.p[0], dy = y - k.p[1], d = Math.hypot(dx, dy); if (d < en && d > .5 && (dx * ux + dy * uy) / d > .72) { en = d; hx = dx / d; hy = dy / d; } };
    for (const c of this.canli) if (c.sag && Math.abs(c.p[0] - k.p[0]) < U && this.yenir(c)) bak(c.p[0], c.p[1]);
    for (const s of this.suru) { const K = s.kutu; if ((s.T.sv > this.seviye && this.obur <= 0) || k.p[0] < K[0] - U || k.p[0] > K[1] + U || k.p[1] < K[2] - U || k.p[1] > K[3] + U) continue; for (let i = 0; i < s.n; i++) if (s.sag[i]) bak(s.x[i], s.y[i]); }
    if (en < U) { const w = .55 * (1 - en / U * .5); Y.x = (ux * (1 - w) + hx * w) * m; Y.y = (uy * (1 - w) + hy * w) * m; } return Y;
  }
  // ilk görevin en yakın hedefi [x, y, görev] ya da null: arayüz oku bununla yön gösterir
  gorevYeri() {
    const [kx, ky] = this.kopek.p; for (const g of this.gorev) { let en = 1e9, H = null; const b = (x, y) => { const d = Math.hypot(x - kx, y - ky); if (d < en) { en = d; H = [x, y, g, d]; } };
      if (g.tur === 'bolge') for (const q of this.T.bolgeler || []) { if (q[4] === g.hedef) { const x = clamp(kx, q[0] + 4, q[1] - 4); b(x, clamp(ky, Math.max(q[2], this.w.taban(x) + 2), Math.min(q[3], -2))); } } else if (g.tur === 'sandik') { for (const s of this.sandiklar) if (s.hal === 'kapali') b(s.x, s.y); } else if (g.tur === 'inci') { for (const o of this.inciler) if (!o.al) b(o.x, o.y); }
      else if (g.tur === 'ye') { for (const s of this.suru) if (s.tur === g.hedef && s.kalan) b(s.mx, s.my); for (const c of this.canli) if (c.sag && (c.tur === g.hedef) && (c.T.sv <= this.seviye)) b(c.p[0], c.p[1]); } if (H) return H; }
    return null;
  }
  aclik(dt) { if (this.obur <= 0) this.tokluk = Math.max(0, this.tokluk - dt / this.B.aclik[this.zorluk] * (1 + this.B.aclikArtis * (1 - Math.exp(-this.t / 240)))); if (this.tokluk < .25) { if (!this.acikti) { this.acikti = true; this.ol('acikti'); } } else if (this.tokluk > .4) this.acikti = false; if (this.tokluk <= 0) { this.bitti = true; this.enIyi = Math.max(this.enIyi, Math.round(this.puan)); this.ol('bitti', this.ozet()); } }
  suruler(dt) {
    const [mx, my] = this.ag, R = this.agR, G = R * 2.6, bo = this.kopek.s.boy * .4, Q = G + bo; for (const s of this.suru) {
      s.adim(dt, this.t, this.avci); const T = s.T, K = s.kutu; if (s.uzakta || this.bitti || (T.sv > this.seviye && this.obur <= 0) || mx < K[0] - Q || mx > K[1] + Q || my < K[2] - Q || my > K[3] + Q) continue;
      for (let i = 0; i < s.n; i++) { if (!s.sag[i]) continue; let dx = s.x[i] - mx, dy = s.y[i] - my; if (dx > Q || dx < -Q || dy > Q || dy < -Q || s.z[i] > 1.3 || s.z[i] < -1.3) continue; const o = clamp(dx * this.bx + dy * this.by, -bo, 0); dx -= this.bx * o; dy -= this.by * o; const d2 = dx * dx + dy * dy; if (d2 > G * G || (o === -bo && d2 > R * R)) continue; this.onunde = true; if (d2 < R * R) this.agizda.push(s, i); else if (this.cene > .3 && d2 < R * R * 3) { const h = 3 * dt / Math.sqrt(d2); s.x[i] -= dx * h; s.y[i] -= dy * h; } }
    }
  }
  // çene: önünde av varken açılır, av ağza (burundan gövde ortasına uzanan bölgeye) girince kapanıp yutar
  agiz(dt) {
    if (this.kapan > 0) { this.kapan -= dt; this.cene = Math.max(0, this.cene - dt * 12); return; } this.cene = this.onunde ? Math.min(1, this.cene + dt * 9) : Math.max(0, this.cene - dt * 5); const A = this.agizda; if (!A.length || this.cene < .55) return; this.kapan = .12;
    for (let k = 0; k < A.length; k += 2) { const o = A[k], i = A[k + 1]; if (i >= 0) { o.sil(i); this.ye({ tur: o.tur, T: o.T, suru: o, i, p: [o.x[i], o.y[i], o.z[i]], boy: o.boyu[i] }, o.T); } else if (o.sag) if (o.T.dav === 'insan') this.simit(o); else { this.sil(o); this.ye(o); } }
  }
  simit(c) { c.hal = 'kaciyor'; c.korku = 1; c.v[1] = 2; c.sure = 0; this.ye(c); this.ol('simit', { c, yiyecek: c.yiyecek }); }
  toplanan(dt) {
    const [mx, my] = this.ag, k = this.kopek, R = this.agR + .45, kx = k.p[0], ky = k.p[1], uz = this.B.dogUzak;
    for (const o of this.altinlar) { const dx = o.x - mx; if (o.al) { if ((o.bekle -= dt) <= 0 && Math.abs(dx) > uz) o.al = false; continue; } if (dx > R || dx < -R) { const q = o.x - kx; if (q > R || q < -R) continue; } if (Math.min(dx * dx + (o.y - my) ** 2, (o.x - kx) ** 2 + (o.y - ky) ** 2) < R * R) { o.al = true; o.bekle = 90; this.altinAl(o); } }
    for (let j = this.sacilan.length - 1; j >= 0; j--) { const o = this.sacilan[j]; o.prev[0] = o.x; o.prev[1] = o.y; o.t += dt; const su = o.y < 0; o.vy -= (su ? 3.5 : 12) * dt; const f = su ? Math.exp(-dt * 1.4) : 1; o.vx *= f; o.vy *= f; o.x += o.vx * dt; o.y += o.vy * dt; const a = this.w.taban(o.x) + .25; if (o.y < a) { o.y = a; o.vy = Math.abs(o.vy) * .4; o.vx *= .6; } const d = Math.hypot(o.x - mx, o.y - my); if (o.t > .5 && d < R * 2.6) { o.x += (mx - o.x) * um(dt, 7); o.y += (my - o.y) * um(dt, 7); } if (o.t > .4 && d < R) { this.altinAl(o); this.sacilan.splice(j, 1); } else if (o.t > 25) this.sacilan.splice(j, 1); }
    for (const s of this.sandiklar) { if (s.hal === 'kapali') { if (Math.hypot(s.x - mx, s.y + .4 - my) < this.agR + .8) { s.hal = 'acik'; s.t = 0; const n = 10; for (let j = 0; j < n; j++) this.sacilan.push({ x: s.x, y: s.y + .7, z: 0, prev: [s.x, s.y + .7], vx: this.ar(-3.5, 3.5), vy: this.ar(4, 7.5), t: 0 }); this.puan += 100; this.kapan = .2; this.ol('sandik', { s, altin: n }); this.gorevSay('sandik', 1); } } else { s.t += dt; if (s.t > 100 && Math.abs(s.x - kx) > uz) s.hal = 'kapali'; } s.acik += ((s.hal === 'acik' ? 1 : 0) - s.acik) * um(dt, 7); }
    for (const o of this.inciler) { const d = Math.hypot(o.x - mx, o.y + .3 - my); o.acik += ((d < 6 || o.al ? 1 : 0) - o.acik) * um(dt, 4); if (!o.al && d < this.agR + .6) { o.al = true; this.inci++; this.puan += 200; this.ol('inci', { n: this.inci, toplam: this.inciler.length, o }); this.gorevSay('inci', 1); if (this.inci === this.inciler.length) { this.altin += 100; this.puan += 1000; this.tokluk = 1; this.ol('inciler', { altin: 100, puan: 1000 }); } } }
    if (this.adimN % 12 === 0) for (const q of this.T.bolgeler || []) if (kx >= q[0] && kx <= q[1] && ky >= q[2] && ky <= q[3]) { if (this.bolge !== q[4]) { this.bolge = q[4]; if (!this.gezilen.has(q[4])) { this.gezilen.add(q[4]); this.ol('bolge', { ad: q[4] }); this.gorevSay('bolge', 1, q[4]); } } break; }
  }
  altinAl(o) { this.altin++; this.puan += 5; this.ol('altin', { x: o.x, y: o.y, n: this.altin }); }
  // hedefe yumuşak yönelme
  yuz(c, x, y, hiz, k, dt) { const dx = x - c.p[0], dy = y - c.p[1], d = Math.hypot(dx, dy) + 1e-4, h = Math.min(hiz, d * 2) / d, a = um(dt, k); c.v[0] += (dx * h - c.v[0]) * a; c.v[1] += (dy * h - c.v[1]) * a; }
  kac(c, dx, dy, d, dt, duz = false) { const T = c.T; if (c.hal !== 'kacar') { c.hal = 'kacar'; c.faz += 1; } if (d < this.agR + this.kopek.s.boy * .5 + .8) c.yakin = true; c.nefes = Math.max(0, c.nefes - dt / 1.8); const h = lerp(T.hiz * 1.5, T.kacHiz, c.nefes), yan = Math.sin(c.tint * 40 + c.t * 1.7) * .5, a = um(dt, 7), nx = dx / d - dy / d * yan, ny = duz ? 0 : dy / d + dx / d * yan; c.v[0] += (nx * h - c.v[0]) * a; c.v[1] += (ny * h - c.v[1]) * a; }
  sakin(c) { if (c.hal === 'kacar') { c.hal = 'gezer'; if (c.yakin) { c.yakin = false; this.ol('kacti', { c }); } c.ev[0] = clamp(c.p[0], c.X[0], c.X[1]); } }
  gez(c, dt, r = 6, ry = 2) { const T = c.T; c.nefes = Math.min(1, c.nefes + dt / 5); if (c.G) return this.yuz(c, c.G.x + c.ox + Math.sin(c.t * .7 + c.tint * 9) * .5, c.G.y + c.oy + Math.sin(c.t * .9 + c.tint * 20) * .3, T.hiz * 1.4, 1.6, dt); if ((c.sure -= dt) <= 0) { c.sure = this.ar(3, 7); c.hx = clamp(c.ev[0] + this.ar(-r, r), c.X[0], c.X[1]); c.hy = clamp(c.ev[1] + this.ar(-ry, ry), c.alt, Math.max(c.alt, c.ust)); } this.yuz(c, c.hx, c.hy, T.hiz, 1.4, dt); }
  canliAdim(c, dt, dx, dy, d) {
    const { p, v, prev, T } = c; prev[0] = p[0]; prev[1] = p[1]; prev[2] = p[2]; c.t += dt; if ((this.adimN + c.i & 7) === 0) { this.olc(c); if (d < 60) this.engel(c); }
    const yer = DAVRANIS[T.dav](this, c, dt, dx, dy, d); if (!c.sag) return; p[0] = clamp(p[0] + v[0] * dt, this.w.x0 + 1, this.w.x1 - 1); p[1] += v[1] * dt;
    if (yer !== SERBEST) { if (p[1] > c.ust) { p[1] = Math.max(c.ust, c.alt); if (v[1] > 0) v[1] = 0; } if (p[1] < c.alt) { p[1] = c.alt; if (v[1] < 0) v[1] = 0; } }
    // geride duran yem, köpek yaklaşınca oyun düzlemine gelir
    const zh = c.hal === 'saklandi' ? -1.2 : d < 7 && c.zev < -.9 && !T.dost ? -.5 : c.zev; v[2] = (zh - p[2]) * 2; p[2] += v[2] * Math.min(dt, .1);
    if (v[0] > .15) c.yon = 1; else if (v[0] < -.15) c.yon = -1; c.donuk += (c.yon - c.donuk) * um(dt, 6); const h = Math.hypot(v[0], v[1]); c.egim += ((h > .15 ? Math.atan2(v[1], Math.abs(v[0]) + .5) : 0) - c.egim) * um(dt, 5); c.faz += dt * (3 + 6 * h / (T.hiz + c.boy)); c.genlik += (clamp(.35 + .4 * h / T.hiz, .35, 1.3) - c.genlik) * um(dt, 4);
    if (d < 12 && !this.bitti) this.temas(c, T, d);
  }
  engel(c) { const E = this.w.engeller, p = c.p; if (!E) return; const r = c.boy * .3; for (const o of E) { const x = p[0] - o.x, R = o.r + r; if (x > R || x < -R) continue; const y = p[1] - o.y, q = x * x + y * y; if (q >= R * R || q < 1e-6) continue; const h = Math.sqrt(q); p[0] += x / h * (R - h); p[1] += y / h * (R - h); } }
  // köpeğin gövdesine (burundan kuyruğa doğru parçası) uzaklık
  govdeye(c) { const k = this.kopek, b = k.s.boy * .36, dx = c.p[0] - k.p[0], dy = c.p[1] - k.p[1], a = clamp(dx * this.bx + dy * this.by, -b, b); return Math.hypot(dx - this.bx * a, dy - this.by * a) - k.s.boy * .13; }
  temas(c, T, d) {
    if (c.p[2] > 1.3 || c.p[2] < -1.3) return; const R = this.agR, r = c.boy * .32, dx = c.p[0] - this.ag[0], dy = c.p[1] - this.ag[1], q = Math.hypot(dx, dy) - r;
    if (T.cop) { if (q < R * .75 && !this.copT && !this.obur) { this.copT = this.B.copAralik; this.sil(c); this.tokluk = this.zorluk === 'kolay' ? Math.max(Math.min(this.tokluk, .06), this.tokluk + T.tok) : Math.max(0, this.tokluk + T.tok); this.seriBit(); this.ol('cop', { c }); } return; }
    if (this.yenir(c)) { const bo = this.kopek.s.boy * .4, o = clamp(dx * this.bx + dy * this.by, -bo, 0), ex = dx - this.bx * o, ey = dy - this.by * o, e = Math.hypot(ex, ey), u = e - r; if (u < R * 2.6 && (o > -bo || u < R)) { this.onunde = true; if (u < R) this.agizda.push(c, -1); else if (this.cene > .3 && u < R * 1.8) { const h = 2.5 * this.sonDt / e; c.p[0] -= ex * h; c.p[1] -= ey * h; } } return; }
    if (T.dost || T.dav === 'insan') return; if (d > this.kopek.s.boy * .6 + c.boy + .5) return; const g = this.govdeye(c); if (T.aci || (c.tur === 'balon' && c.ek > .6)) { if (g < c.boy * (T.aci ? .4 : .3 + .3 * c.ek)) this.acit(c.tur, c.p[0], c.p[1]); } else if (q < R * .8 && !this.uyari) { this.uyari = 2.5; this.ol('yenmez', { c, sv: T.sv }); }
  }
}
const SERBEST = 1; // su sınırına uymayan davranışın dönüşü
// davranış: (sim, canlı, dt, köpekten dx, dy, uzaklık). Hızı ayarlar; konumu canliAdim ilerletir. Oyun kendi davranışını ekleyebilir
export const DAVRANIS = {
  balik(s, c, dt, dx, dy, d) { if (d < c.T.gor * (c.hal === 'kacar' ? 1.6 : 1) && s.yenir(c)) s.kac(c, dx, dy, d, dt); else { s.sakin(c); s.gez(c, dt); } },
  palyaco(s, c, dt, dx, dy, d) { // yaklaşınca anemona girer; bir süre sonra merakla başını çıkarır
    const o = s.yuvalar[c.ek], T = c.T; if (c.hal === 'saklandi') { s.yuz(c, o.x + c.ox * .3, o.y + .45, T.kacHiz, 6, dt); if ((c.sure -= dt) <= 0 && d > 2.2) { c.hal = 'gezer'; c.bekle = 2.5; } return; } c.bekle = Math.max(0, c.bekle - dt);
    if (d < T.gor && !c.bekle) c.hal = 'kacar'; if (c.hal === 'kacar') { s.yuz(c, o.x + c.ox * .3, o.y + .45, T.kacHiz, 6, dt); if (Math.hypot(c.p[0] - o.x - c.ox * .3, c.p[1] - o.y - .45) < .35) { c.hal = 'saklandi'; c.sure = s.ar(2, 3.5); } return; }
    s.yuz(c, o.x + Math.sin(c.t * .8 + c.tint * 7) * 1.5, o.y + 1.2 + Math.sin(c.t * 1.3 + c.tint * 17) * .6, T.hiz, 2, dt);
  },
  kilic(s, c, dt, dx, dy, d) { // altındaki seviyeye nişan alıp hamle yapar
    const T = c.T; if (s.yenir(c)) { c.ek = 0; if (c.hal !== 'kacar' && c.hal !== 'gezer') c.hal = 'gezer'; if (d < 7) s.kac(c, dx, dy, d, dt); else { s.sakin(c); s.gez(c, dt, 14, 4); } return; } if (c.hal === 'kacar') c.hal = 'gezer';
    if (c.hal === 'nisan') { c.ek = Math.min(1, c.ek + dt / .9); s.yuz(c, c.p[0] - Math.sign(dx) * .3, s.kopek.p[1], 2.4, 4, dt); if ((c.sure -= dt) <= 0) { c.hal = 'hamle'; c.sure = .75; const h = Math.hypot(dx, dy) || 1; c.v[0] = -dx / h * 15; c.v[1] = -dy / h * 15; } return; }
    if (c.hal === 'hamle') { const e = c.boy * .5, h = Math.hypot(c.v[0], c.v[1]) || 1, x = c.p[0] + c.v[0] / h * e - s.kopek.p[0], y = c.p[1] + c.v[1] / h * e - s.kopek.p[1]; if (Math.hypot(x, y) < s.kopek.s.boy * .35 + .3) { s.acit('kilic', c.p[0], c.p[1]); c.sure = 0; } if ((c.sure -= dt) <= 0) { c.hal = 'dinlen'; c.sure = s.ar(3.5, 5.5); } return; }
    c.ek = Math.max(0, c.ek - dt * 2); if (c.hal === 'dinlen') { s.yuz(c, c.ev[0], c.ev[1], T.hiz, 1.5, dt); if ((c.sure -= dt) <= 0) c.hal = 'gezer'; return; } if (d < 12 && d > 3 && s.kopek.suda && !s.dokunulmaz && !s.bitti && Math.abs(c.p[0] - c.ev[0]) < 25) { c.hal = 'nisan'; c.sure = .9; return; } s.gez(c, dt, 14, 4);
  },
  balon(s, c, dt, dx, dy, d) { const T = c.T, y = d < T.gor + s.kopek.s.boy * .3; if (y && c.hal !== 'sisti') { c.hal = 'sisti'; c.sure = 2.5; s.ol('balonSisti', { c }); } if (c.hal === 'sisti') { c.ek += (1 - c.ek) * um(dt, 9); const a = um(dt, 2), h = T.kacHiz * .35 / (d + .01); c.v[0] += (dx * h - c.v[0]) * a; c.v[1] += (dy * h - c.v[1]) * a; if (y) c.sure = 2.5; else if ((c.sure -= dt) <= 0) { c.hal = 'gezer'; c.sure = 0; } } else { c.ek *= 1 - um(dt, 2.5); s.gez(c, dt, 5, 2); } },
  fener(s, c, dt, dx, dy, d) { // ışığıyla çeker, yaklaşanı ısırır
    const T = c.T, k = s.kopek, yem = s.yenir(c); c.ek += ((d < T.gor * 1.8 ? 1 : .35) * (.85 + .15 * Math.sin(c.t * 5)) - c.ek) * um(dt, 3); if (yem) { if (c.hal === 'isirir') c.hal = 'gezer'; return DAVRANIS.balik(s, c, dt, dx, dy, d); } if (c.hal === 'kacar') c.hal = 'gezer';
    if (c.hal === 'isirir') { if (d < c.boy * .5 + k.s.boy * .35) { s.acit('fener', c.p[0], c.p[1]); c.sure = Math.min(c.sure, .1); } if ((c.sure -= dt) <= 0) { c.hal = 'dinlen'; c.sure = 3; } return; } if (c.hal === 'dinlen') { s.yuz(c, c.ev[0], c.ev[1], T.hiz * 2, 2, dt); if ((c.sure -= dt) <= 0) c.hal = 'gezer'; return; }
    if (d < T.gor && k.suda && !s.bitti) { c.hal = 'ceker'; const h = .9 * (1 - d / T.gor) * dt / d; k.p[0] += dx * h; k.p[1] += dy * h; const a = um(dt, 2); c.v[0] -= c.v[0] * a; c.v[1] -= c.v[1] * a; c.yon = dx > 0 ? -1 : 1; if (d < 3.6 && !s.dokunulmaz) { c.hal = 'isirir'; c.sure = .5; c.v[0] = -dx / d * 9; c.v[1] = -dy / d * 9; } return; } if (c.hal === 'ceker') c.hal = 'gezer'; s.gez(c, dt, 4, 1.5);
  },
  vatoz(s, c, dt, dx, dy, d) { if (d < c.T.gor && s.yenir(c)) s.kac(c, dx, dy, d, dt, true); else { s.sakin(c); s.gez(c, dt, 10, 0); } c.v[1] = clamp((c.alt + .25 + .2 * Math.sin(c.t * .9) - c.p[1]) * 5, -6, 6); },
  ahtapot(s, c, dt, dx, dy, d) { c.bekle = Math.max(0, c.bekle - dt); c.ek = Math.max(0, c.ek - dt / 2.5); if (c.hal === 'firlar') { const a = um(dt, 1.6); c.v[0] -= c.v[0] * a; c.v[1] -= c.v[1] * a; if ((c.sure -= dt) <= 0) { c.hal = 'gezer'; c.ev[0] = c.p[0]; c.hx = c.p[0]; } return; } if (d < c.T.gor && !c.bekle) { c.hal = 'firlar'; c.sure = .9; c.bekle = 7; c.ek = 1; const h = c.T.kacHiz / (d + .01); c.v[0] = dx * h; c.v[1] = Math.max(3, Math.abs(dy) * h * .7); s.ol('murekkep', { c, x: c.p[0], y: c.p[1] }); return; } s.gez(c, dt, 3, 0); c.v[1] += ((c.alt - c.p[1]) * 1.5 - c.v[1]) * um(dt, 3); },
  denizanasi(s, c, dt) { const n = Math.sin(c.t * 2.2 + c.tint * 6); c.ek = .5 + .5 * n; c.v[0] = Math.sin(c.t * .23 + c.tint * 9) * .3; c.v[1] = (c.ev[1] + Math.sin(c.t * .32 + c.tint * 12) * 2.4 - c.p[1]) * .5 + Math.max(0, n) * .35 - .11; },
  yengec(s, c, dt, dx, dy, d) { const T = c.T; if (d < T.gor) { c.hal = 'kacar'; c.v[0] += (Math.sign(dx || 1) * T.kacHiz - c.v[0]) * um(dt, 8); } else { if (c.hal === 'kacar') c.sure = 0; if ((c.sure -= dt) <= 0) { c.hal = c.hal === 'yurur' ? 'durur' : 'yurur'; c.sure = s.ar(1, 3.5); c.hx = s.r() < .5 ? -1 : 1; if (Math.abs(c.p[0] - c.ev[0]) > 5) c.hx = Math.sign(c.ev[0] - c.p[0]); } c.v[0] += ((c.hal === 'yurur' ? c.hx * T.hiz : 0) - c.v[0]) * um(dt, 8); } c.v[1] = clamp((c.alt - c.p[1]) * 12, -9, 9); },
  kaplumbaga(s, c, dt, dx, dy, d) { c.bekle = Math.max(0, c.bekle - dt); s.gez(c, dt, 12, 3); if (d < 6 && !c.bekle && !s.bitti && s.govdeye(c) < c.boy * .4) { c.bekle = 20; c.hal = 'sevinir'; s.doy(c.T.tok); s.puan += c.T.puan; s.ol('dost', { c, puan: c.T.puan, birlikte: false }); } else if (c.hal === 'sevinir' && c.bekle < 18) c.hal = 'gezer'; },
  yunus(s, c, dt, dx, dy, d) { // köpekle yarışır, o fırlayınca o da fırlar
    const T = c.T, k = s.kopek; c.bekle = Math.max(0, c.bekle - dt); const su = c.ust + c.boy * .3; if (c.hav) { c.v[1] -= 12 * dt; if (c.p[1] < su && c.v[1] < 0) { c.hav = false; c.hal = 'gezer'; c.v[1] *= .5; if (c.cift && !c.bekle && d < 16 && !s.bitti) { c.bekle = 12; s.doy(T.tok); s.puan += T.puan; s.ol('dost', { c, puan: T.puan, birlikte: true }); } c.cift = false; } return SERBEST; }
    if (c.hal === 'sicrar') { const a = um(dt, 9); c.v[1] += (11 - c.v[1]) * a; c.v[0] += ((k.v[0] || c.yon * 4) - c.v[0]) * a; if (c.p[1] > su) c.hav = true; else if ((c.sure -= dt) <= 0) { c.hal = 'gezer'; c.cift = false; } return SERBEST; }
    if (d < T.gor * (c.hal === 'yaris' ? 1.5 : 1) && k.hizi > 3 && !s.bitti) { c.hal = 'yaris'; s.yuz(c, k.p[0] + k.v[0] * .45 + (c.tint - .5) * 3, k.p[1] + 1.3 + Math.sin(c.t * 2) * .6, T.kacHiz, 3, dt); } else { if (c.hal === 'yaris') { c.hal = 'gezer'; c.ev[0] = c.p[0]; } s.gez(c, dt, 18, 3); if (c.sure < .02 && c.p[1] > -6 && s.r() < .25) { c.hal = 'sicrar'; c.sure = 3; } }
  },
  marti(s, c, dt, dx, dy, d) {
    const T = c.T, su = c.ust + c.boy * .3, k = s.kopek; if (c.hal === 'konar') { const a = su + .12; if (c.p[1] > a + .05 && !c.bekle) { s.yuz(c, c.hx, a, 3, 3, dt); if (c.p[1] < a + .3) c.bekle = 1; } else { c.bekle = 1; c.v[0] = .15 * c.yon; c.v[1] = clamp((a - c.p[1]) * 8, -3, 3); } if ((c.sure -= dt) <= 0 || (d < T.gor && !k.hizli)) { c.hal = 'ucar'; c.bekle = 0; c.sure = s.ar(3, 6); c.hy = s.ar(5, 9); c.hx = clamp(c.p[0] + s.ar(-10, 10), c.X[0], c.X[1]); } return SERBEST; }
    if (c.hal === 'dalar') { s.yuz(c, c.hx, su - 1.2, 8, 4, dt); if (c.p[1] < su - .5 || (c.sure -= dt) <= 0) { c.hal = 'ucar'; c.sure = s.ar(4, 8); c.hy = s.ar(4, 9); } return SERBEST; }
    c.hal = 'ucar'; if ((c.sure -= dt) <= 0) { const q = s.r(); c.sure = s.ar(3, 7); c.hx = clamp(c.p[0] + s.ar(-14, 14), c.X[0], c.X[1]); c.hy = s.ar(3.2, 9); if (s.w.taban(c.hx) < -2) if (q < .28) { c.hal = 'dalar'; c.hx = c.p[0] + c.yon * 4; } else if (q < .6) { c.hal = 'konar'; c.sure = s.ar(5, 10); c.hx = c.p[0] + c.yon * 5; c.bekle = 0; } }
    s.yuz(c, c.hx, c.hy + Math.sin(c.t * 1.6) * .4, d < T.gor && !k.suda ? T.kacHiz : T.hiz, 1.6, dt); if (c.p[1] < su + 2.5) c.v[1] += 7 * dt; const yer = c.alt + 1.5; if (c.p[1] < yer) c.p[1] = yer; return SERBEST;
  },
  insan(s, c, dt, dx, dy, d) { // simitle yüzer; simidi gidince kıyıya kaçar, yenisiyle döner
    const T = c.T, su = s.w.su(c.p[0], s.t), kiyiY = Math.max(su, s.w.taban(c.p[0]) + .05), git = (x, h) => { c.v[0] += (clamp((x - c.p[0]) * 2, -h, h) - c.v[0]) * um(dt, 4); }; c.v[1] = clamp((kiyiY + (c.hal === 'kaciyor' ? .1 * Math.sin(c.t * 14) : 0) - c.p[1]) * 9, -4, 4); c.egim = 0;
    if (c.hal === 'kaciyor') { c.korku = 1; git(c.kiyi, T.kacHiz); if (Math.abs(c.p[0] - c.kiyi) < .4 || d > 44) { c.p[0] = c.prev[0] = c.kiyi; c.hal = 'kiyida'; c.sure = T.dog; } return SERBEST; } c.korku += ((s.bitti ? 0 : clamp(1.15 - d / T.gor, 0, 1)) - c.korku) * um(dt, 4);
    if (c.hal === 'kiyida') { c.v[0] = 0; if ((c.sure -= dt) <= 0 && d > 6) { c.hal = 'doner'; c.yiyecek = c.ek = YIYECEK[Math.floor(s.r() * YIYECEK.length)]; } return SERBEST; } if (c.hal === 'doner') { git(c.ev[0], T.hiz * 1.4); if (d > 44) c.p[0] = c.ev[0]; if (Math.abs(c.p[0] - c.ev[0]) < 1) c.hal = 'yuzer'; return SERBEST; }
    c.hal = c.korku > .45 ? 'korkar' : 'yuzer'; git(c.ev[0] + Math.sin(c.t * .2 + c.tint * 6) * 3 + (c.korku > .45 ? Math.sign(dx || 1) * 2 : 0), T.hiz * .6); return SERBEST;
  },
  cop(s, c, dt) { c.hal = 'suzulur'; if ((c.sure -= dt) <= 0) { c.sure = s.ar(5, 10); c.hx = c.ev[0] + s.ar(-5, 5); } c.v[0] = clamp(c.hx - c.p[0], -1, 1) * c.T.hiz; c.v[1] = (c.ev[1] + Math.sin(c.t * .35 + c.tint * 8) * .9 - c.p[1]) * .4; },
};
// Basit otomatik oyuncu: en yakın yenebilire yüzer, tehlikeden ve çöpten uzak durur. sim.adim(dt, oburOtomatik(sim)). Dönen nesne yeniden kullanılır
export function oburOtomatik(sim) {
  const O = sim.oto ??= { g: { x: 1, y: 0, hizlan: 0 }, n: 0, yon: 1, takip: null, yenen: 0, sonT: 0, gez: 0 }, g = O.g; if (O.n++ % 6) return g; const k = sim.kopek, [x, y] = k.p; let en = 1e9, hx = x + O.yon * 20, hy = -5, sec = null;
  const bak = (o, px, py, kat) => { let d = Math.hypot(px - x, py - y) * kat; if (o === O.takip) d *= .7; if (d < en) { en = d; hx = px; hy = py; sec = o; } };
  for (const s of sim.suru) { if (s.T.sv > sim.seviye && !sim.obur || !s.kalan) continue; const d0 = Math.hypot(s.mx - x, s.my - y); if (d0 > 16) { bak(s, s.mx, s.my, .8); continue; } let e2 = 1e9, j = -1; for (let i = 0; i < s.n; i++) if (s.sag[i]) { const q = (s.x[i] - x) ** 2 + (s.y[i] - y) ** 2; if (q < e2) { e2 = q; j = i; } } if (j >= 0) bak(s, s.x[j], s.y[j], .8); }
  for (const c of sim.canli) if (c.sag && c.hal !== 'ucar' && c.T.dav !== 'palyaco' && sim.yenir(c)) bak(c, c.p[0], c.p[1], 1.1);
  O.takip = sec; if (sim.yenen !== O.yenen) { O.yenen = sim.yenen; O.sonT = sim.t; O.gez = 0; } else if (sec && sim.t - O.sonT > 9) { O.gez = sim.t + 5; O.sonT = sim.t + 5; }   // yetişemediğini bırak, başka yere git
  if (!sec || O.gez > sim.t) { if (x > sim.w.x1 - 60) O.yon = -1; else if (x < sim.w.x0 + 60) O.yon = 1; hx = x + O.yon * 20; hy = -6; }
  let dx = hx - k.p[0], dy = hy - y, h = Math.hypot(dx, dy) || 1; const uz = h; dx /= h; dy /= h; if (!sim.obur) for (const c of sim.canli) { if (!c.sag || !(c.T.cop || c.T.sv > sim.seviye)) continue; const R = c.tur === 'kilic' || c.tur === 'fener' ? 8 : 2.2 + k.s.boy * .5, ax = x - c.p[0], ay = y - c.p[1], d = Math.hypot(ax, ay); if (d < R) { const q = (1 - d / R) * 2.2 / (d + .01); dx += ax * q - ay * q * .5; dy += ay * q + ax * q * .5; } }
  for (const o of sim.w.engeller || []) { const ax = x - o.x, ay = y - o.y, d = Math.hypot(ax, ay), R = o.r + k.s.boy * .6; if (d < R && ax * dx + ay * dy < 0) { const q = 1.2 / (d + .01), yan = ax * dy - ay * dx > 0 ? 1 : -1; dx += -ay * q * yan; dy += ax * q * yan; } }
  h = Math.hypot(dx, dy) || 1; g.x = dx / h; g.y = dy / h; g.hizlan = k.enerji > (g.hizlan ? .1 : .6) && (uz > 9 || sim.tokluk < .4) ? 1 : 0; return g;
}
