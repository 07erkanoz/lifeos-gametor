// Kayak: eğri kar yamacı, yamaçta kayan oyuncu ve arkadan gelen çığ. Tarayıcı gerektirmez.
//   const b = new YamacBolum({ boy: 600, egim: .24, ucurum: 5, kutuk: 3, kaya: 6, tohum: 4, doku: 'palandoken' }); const me = new Kayakci(b); me.koy(12); adımda: me.adim({ zip, y }, dt)
//   Kendi yamacın: new YamacBolum({ yukseklik: [40, 39.7, ...] }) metre başına bir kot; null uçurumdur
import * as M from './math.js'; import { Bolum } from './bolum.js'; const { clamp, lerp, mulberry } = M;

export class YamacBolum extends Bolum {
  constructor({ yukseklik, boy = 600, egim = .24, dalga = 1, ucurum = 0, kutuk = 0, kaya = 0, kapi = 0, kutukler, kayalar, kapilar, tohum = 7, bosluk = 26, taban = 16, tema = 'yamac', ...o } = {}) {
    const u = yukseklik ? { Y: [...yukseklik] } : uret({ boy, egim, dalga, ucurum, kutuk, kaya, kapi, tohum }), dolu = u.Y.filter((y) => y !== null), dip = Math.min(...dolu) - taban, Y = u.Y.map((y) => (y === null ? null : y - dip)), h = Math.ceil(Math.max(...Y.filter((y) => y !== null)) + bosluk);
    const satir = Array.from({ length: h }, (_, r) => { let s = ''; for (let c = 0; c < Y.length; c++) s += Y[c] !== null && h - 1 - r < Math.floor(Y[c] - .5) ? '#' : '.'; return s; }); // kaba doluluk: ışığın ve ortamın ızgarası; basılan yer eğridir
    super(satir, { tema, tohum, ...o }); this.Y = Y; this.parcalar = []; for (let c = 0; c < Y.length; ) { if (Y[c] === null) { c++; continue; } let e = c; while (e < Y.length && Y[e] !== null) e++; this.parcalar.push([c ? c + .5 : 0, e < Y.length ? e - .5 : e]); c = e; }
    const kay = (L) => (L || []).map((q) => ({ ...q, ...(q.y !== undefined ? { y: q.y - (yukseklik ? dip : dip) } : {}) })); this.kutukler = kay(kutukler || u.kutukler); this.kayalar = kay(kayalar || u.kayalar); this.kapilar_ = kay(kapilar || u.kapilar); this.yer.P = [{ x: 12, y: (this.at(12) ?? h / 2) + .5, c: 12, r: 0 }];
    this.D = Y.map((_, c) => { let s = 0, w = 0; for (let i = -24; i <= 24; i += 2) { const y = Y[clamp(c + i, 0, Y.length - 1)]; if (y === null) continue; const g = Math.exp(-((i / 14) ** 2)); s += y * g; w += g; } return w ? s / w : 0; });
  }
  // zemin kotu; uçurumda null. Sütun ortalarından geçen yumuşak eğri
  at(x) { const Y = this.Y, f = x - .5, i = Math.floor(f), n = Y.length; if (x < 0 || x > n) return null; if (i < 0) return Y[0]; if (i + 1 >= n) return Y[n - 1]; const a = Y[i], b = Y[i + 1]; if (a === null || b === null) return null; const t = f - i, p = Y[i - 1] ?? 2 * a - b, q = Y[i + 2] ?? 2 * b - a; return .5 * (2 * a + (b - p) * t + (2 * p - 5 * a + 4 * b - q) * t * t + (3 * a - p - 3 * b + q) * t * t * t); }
  // eğim açısı: yokuş aşağı eksi
  egim(x) { const e = .2, a = this.at(x - e), b = this.at(x + e), y = this.at(x); if (a !== null && b !== null) return Math.atan2(b - a, 2 * e); if (y === null) return 0; return a !== null ? Math.atan2(y - a, e) : b !== null ? Math.atan2(b - y, e) : 0; }
  // fonun izlediği yumuşak çizgi, uçurumun üstünde de sürer
  duz(x) { const D = this.D, f = x - .5, i = clamp(Math.floor(f), 0, D.length - 1), j = Math.min(i + 1, D.length - 1), e = (D.at(-1) - D[0]) / D.length; return x < 0 ? D[0] + x * e : x > D.length ? D.at(-1) + (x - D.length) * e : lerp(D[i], D[j], clamp(f - i, 0, 1)); }
  zemin(x) { return this.at(x) ?? -99; } zeminKati(x) { return this.at(x) ?? -99; }
  gorur(x0, y0, x1, y1) { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / .5); for (let i = 1; i < n; i++) if (lerp(y0, y1, i / n) < (this.at(lerp(x0, x1, i / n)) ?? -99)) return false; return true; }
  sdf(q = 4) { while (q > 1 && Math.max(this.w, this.h) * q > 4096) q--; const w = this.w * q, h = this.h * q, o = new Float32Array(w * h); for (let i = 0; i < w; i++) { const x = (i + .5) / q, y = this.at(x) ?? -99, k = Math.cos(this.egim(x)); for (let j = 0; j < h; j++) o[j * w + i] = clamp(((j + .5) / q - y) * k, -2, 8); } return { w, h, o }; }
}
// yamaç üreteci: dalgalar, uçurumdan önce kalkış rampası, ardında alçak iniş; engeller uçurumdan ve birbirinden uzak durur
function uret({ boy, egim, dalga, ucurum, kutuk, kaya, kapi, tohum }) {
  const R = mulberry(tohum), Y = [], D = []; for (let x = 0; x < boy; ) { const l = 24 + R() * 34, a = (.9 + R() * 1.7) * dalga * l / 40; D.push({ x, l, a }); x += l; }
  let y = 0; const kot = []; for (let c = 0; c < boy; c++) { const d = D.findLast((q) => q.x <= c), giris = clamp((c - 6) / 24, 0, 1), cikis = clamp((boy - c) / 26, 0, 1); y -= egim * lerp(.35, 1, giris) * cikis; kot.push(y + Math.sin((c - d.x) / d.l * Math.PI * 2) * d.a * giris * cikis); }
  const U = [], dolu = [], bosMu = (a, b) => dolu.every(([p, q]) => b < p || a > q); for (let i = 0; i < ucurum; i++) { const x = Math.round(90 + (i + .2 + R() * .55) * (boy - 170) / ucurum), w = 6 + (R() * 3.9 | 0); U.push([x, w]); dolu.push([x - 26, x + w + 30]); }
  for (const [x, w] of U) { const y0 = kot[x - 15], e = -egim * .8; for (let c = x - 15; c < x; c++) { const t = (c - x + 15) / 15; kot[c] = lerp(kot[c], y0 + (c - x + 15) * e * (1 - t) + t * t * t * 1.5 - 1.2 * t, clamp(t * 3, 0, 1)); } const in0 = kot[x - 1] - 1.6 - w * .16; for (let c = x + w; c < Math.min(boy, x + w + 26); c++) { const t = (c - x - w) / 26; kot[c] = lerp(in0 + (c - x - w) * -egim * 1.15, kot[c], t * t * (3 - 2 * t)); } for (let c = x; c < x + w; c++) kot[c] = null; }
  for (const k of kot) Y.push(k); const yer = (n, ilk, w, pay) => { const L = []; for (let i = 0; i < n; i++) for (let d = 0; d < 40; d++) { const x = Math.round(ilk + R() * (boy - ilk - 50)); if (!bosMu(x - pay, x + w + pay)) continue; dolu.push([x - pay, x + w + pay]); L.push(x); break; } return L; };
  const kutukler = yer(kutuk, 70, 13, 12).map((x) => ({ x0: x, x1: x + 9 + (R() * 5 | 0), y: 0 })); for (const k of kutukler) k.y = Math.max(...Array.from({ length: k.x1 - k.x0 + 1 }, (_, i) => Y[k.x0 + i])) + .75;
  return { Y, kutukler, kayalar: yer(kaya, 80, 1, 13).map((x) => ({ x: x + .5, r: .55 + R() * .3 })), kapilar: yer(kapi, 40, 4, 5).map((x) => ({ x })) };
}

export const KAYAK = { cekim: 47, akis: .55, surtun: .12, hava: .0112, ilk: 11.9, enCok: 20, kutHiz: 25, zipla: 17.5, donus: 7.6, inis: 1.35, kutSure: 3, ittir: 8.8, boy: 1.05 };
const sar = (a) => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
// giriş: zip (basınca zıplar, havada basılı tutunca geriye takla), y > 0 çömelme (hızlanır), x < 0 fren
// olay(ad, değer): 'zipla' | 'in' (hız) | 'takla' (sayı) | 'kutuk' | 'dustu' ('ters' | 'kaya' | 'ucurum' | 'duvar')
export class Kayakci {
  constructor(b, s = {}) { this.b = b; this.s = { ...KAYAK, ...s }; this.olay = () => {}; this.koy(b.bul('P')[0]?.x ?? 12); }
  koy(x) { Object.assign(this, { x, y: this.b.at(x) ?? this.b.duz(x), hiz: this.s.ilk, vx: 0, vy: 0, aci: this.b.egim(x), hal: 'kar', yon: 1, donus: 0, havaT: 0, tampon: 0, zO: false, zipladi: false, kut: 0, comel: false, takla: 0, kutukte: null, t: 0, dustu: null }); this.prev = this.poz(); return this; }
  get p() { return [this.x, this.y, 0]; } get v() { return [this.vx, this.vy, 0]; } get on() { return this.hal !== 'hava'; } get q() { return M.qmul(M.qaxis([0, 0, 1], this.aci), M.qyaw(-Math.PI / 2)); }
  poz() { return { p: this.p, q: this.q }; }
  dus(n) { if (this.dustu) return; this.dustu = n; this.olay('dustu', n); }
  zipla(a) { const s = this.s, vy = this.hiz * Math.sin(a); this.vx = this.hiz * Math.cos(a); this.vy = (vy > 0 ? vy : vy * .35) + s.zipla * (this.comel ? .8 : 1); this.hal = 'hava'; this.zipladi = true; this.donus = this.havaT = this.tampon = 0; this.kutukte = null; this.olay('zipla', 1); }
  adim(i, dt) {
    const s = this.s, b = this.b; this.prev = this.poz(); if (this.dustu) return; this.t += dt; const bas = i.zip > .5; this.tampon = bas && !this.zO ? .22 : Math.max(0, this.tampon - dt); this.zO = bas; this.kut = Math.max(0, this.kut - dt); this.comel = (i.y || 0) > .4 && this.hal !== 'hava';
    if (this.hal === 'kutuk') { const k = this.kutukte; this.x += this.hiz * dt; this.y = k.y; this.vx = this.hiz; this.vy = 0; this.aci += -this.aci * Math.min(1, dt * 12); if (this.tampon > 0) { this.olay('kutuk', 1); this.zipla(0); } else if (this.x > k.x1) { this.hal = 'hava'; this.zipladi = false; this.havaT = this.donus = 0; this.olay('kutuk', 1); } return; }
    if (this.hal === 'kar') {
      const a = b.egim(this.x), kut = this.kut > 0; let g = -s.cekim * s.akis * Math.sin(a) - this.hiz * (this.comel ? .05 : s.surtun) - (kut ? 0 : (this.comel ? .54 : 1) * s.hava * this.hiz * Math.abs(this.hiz)); if (this.hiz < 9.4 && !(i.x < -.3)) g += this.hiz < 4.4 ? 23.7 : s.ittir; if (i.x < -.3) g -= 14; if (kut) g += 8; this.hiz = clamp(this.hiz + g * dt, i.x < -.3 ? 2 : -2, kut ? s.kutHiz : this.comel ? s.enCok * 1.14 : s.enCok);
      const vx = this.hiz * Math.cos(a), vy = this.hiz * Math.sin(a), nx = this.x + vx * dt, y0 = b.at(this.x), ny = b.at(nx); this.vx = vx; this.vy = vy;
      for (const k of b.kayalar) if (Math.abs(nx - k.x) < k.r * .8 + .15) { this.dus('kaya'); return; }
      for (const k of b.kutukler) if (nx > k.x0 && nx < k.x1 && Math.abs((ny ?? -99) - k.y) < .3) return this.bin(k, nx);
      // sırtta havalanma: karın eğriliği serbest düşüşten keskinse. Kare hızından bağımsız olsun diye sabit pencereyle bakılır
      const L = 1 / 60, il = b.at(this.x + vx * L * 2), or = b.at(this.x + vx * L), ucar = ny === null || (il !== null && or !== null && y0 !== null && vx > 4 && (il - 2 * or + y0) / (L * L) < -s.cekim * 1.45);
      if (ucar) { this.hal = 'hava'; this.zipladi = false; this.donus = this.havaT = 0; this.x = nx; this.y += vy * dt; } else { this.x = nx; this.y = ny; this.aci += sar(a - this.aci) * Math.min(1, dt * 18); if (this.tampon > 0) this.zipla(a); }
      return;
    }
    // hava
    if (this.tampon > 0 && !this.zipladi && this.havaT < .2) { const alt = b.at(this.x); if (alt === null ? this.havaT < .12 : this.y - alt < .5) { this.hiz = Math.hypot(this.vx, this.vy); this.zipla(b.egim(this.x)); return; } }
    this.havaT += dt; const vy0 = this.vy; this.vy = Math.max(-28, this.vy - s.cekim * dt); const ox = this.x, oy = this.y; this.x += this.vx * dt; this.y += (this.vy + vy0) / 2 * dt;
    const tur = (this.donus / (2 * Math.PI)) % 1, biter = !bas && this.donus > 0 && tur > .62; if ((bas && (this.havaT > .16 || !this.zipladi)) || biter) { const d = biter ? Math.min(s.donus * dt, (1 - tur) * 2 * Math.PI + 1e-4) : s.donus * dt; this.aci += d; this.donus += d; } else { const X = this.x + this.vx * .15; this.aci = sar(this.aci); this.aci += sar((b.at(X) === null ? Math.atan2(this.vy, this.vx) * .5 : b.egim(X)) - this.aci) * Math.min(1, dt * 5); }
    for (const k of b.kutukler) if (this.vy < 0 && this.x > k.x0 && this.x < k.x1 && this.y <= k.y && oy >= k.y - .06) { if (Math.abs(sar(this.aci)) > s.inis) return this.dus('ters'); this.sayTakla(); return this.bin(k, this.x); }
    for (const k of b.kayalar) if (Math.hypot(this.x - k.x, this.y + .2 - (b.at(k.x) ?? -99)) < k.r + .1) return this.dus('kaya');
    const yer = b.at(this.x); if (yer !== null && this.y < yer - .45 && b.at(ox) === null) { this.x = ox; this.vx *= -.15; return; } if (yer === null) { if (this.y < b.duz(this.x) - 11) this.dus('ucurum'); return; } if (this.y > yer) return;
    const a = b.egim(this.x); if (Math.abs(sar(this.aci - a)) > s.inis) { this.y = yer; return this.dus('ters'); } const carp = -(this.vy * Math.cos(a) - this.vx * Math.sin(a)); this.hiz = Math.max(this.vx * Math.cos(a) + this.vy * Math.sin(a), this.vx * .9); this.sayTakla(); this.hiz = Math.min(this.hiz, s.kutHiz); this.y = yer; this.hal = 'kar'; this.olay('in', clamp(carp / 22, 0, 1));
  }
  sayTakla() { const n = Math.floor(this.donus / (2 * Math.PI) + .15); if (n > 0) { this.takla += n; this.hiz += 1.9 * n; this.kut = this.s.kutSure; this.olay('takla', n); } this.donus = 0; this.aci = sar(this.aci); }
  bin(k, x) { this.hal = 'kutuk'; this.kutukte = k; this.x = x; this.y = k.y; this.hiz = Math.max(this.hiz, this.vx, 5); this.olay('in', .3); }
}
// Arkadan gelen kar duvarı. Kadrajın dışında kalmaz, yavaşlayana yetişir; bitis geçilince dağılır
export class Cig {
  constructor(b, { bas = 60, bitis = b.w - 40, uzak = 22, enUzak = 24, hiz = 7.2, enCok = 13.8, ivme = .44 } = {}) { Object.assign(this, { b, bas, bitis, uzak, enUzak, hiz0: hiz, enCok, ivme }); this.sifir(); }
  sifir() { Object.assign(this, { x: -99, hal: 'uyku', hiz: this.hiz0, guc: 0, t: 0 }); }
  adim(me, dt) { this.t += dt; if (this.hal === 'uyku') { if (me.x > this.bas) { this.hal = 'geliyor'; this.x = me.x - this.uzak; this.hiz = this.hiz0; } return false; } if (this.hal === 'bitti') { this.guc = Math.max(0, this.guc - dt * .7); return false; } this.guc = Math.min(1, this.guc + dt); if (me.x > this.bitis) { this.hal = 'bitti'; return false; } this.hiz = Math.min(this.enCok, this.hiz + this.ivme * dt); this.x = Math.max(this.x + this.hiz * dt, Math.min(me.x - this.enUzak, me.x - 5.5)); return !me.dustu && me.x - this.x < 1; }
  // oyuncuya yakınlık 0-1: sarsıntı, ses
  yakin(me) { return this.hal === 'geliyor' ? clamp((20 - (me.x - this.x)) / 18, 0, 1) : 0; }
}
// sınama ve gösteri için kendi kayan oyuncu: uçurumdan ve kayadan önce zıplar, uzun uçuşta takla atar
export function kayakOtomatik(b, me, { takla = true } = {}) {
  const v = Math.max(8, me.hiz), g = me.s.cekim; if (me.hal === 'hava') { if (!takla) return {}; let t = 0, y = me.y, vy = me.vy, x = me.x; while (t < 2.5) { t += .03; vy -= g * .03; y += vy * .03; x += me.vx * .03; const z = b.at(x); if (z !== null && y < z) break; } const kalan = 2 * Math.PI - (me.donus % (2 * Math.PI)); return { zip: me.zipladi && kalan / me.s.donus < t - .10 && (me.donus > 0 || t > .95) ? 1 : 0 }; }
  const on = me.x + v * .10; for (const k of b.kayalar) if (k.x > me.x && k.x - on < v * .16 + .8) return { zip: 1 }; for (let x = me.x; x < on + .6; x += .2) if (b.at(x) === null) return { zip: 1 }; return {};
}
