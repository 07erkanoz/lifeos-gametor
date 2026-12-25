// Oynanışın tek kaynağı. Tarayıcı, WebGL, ses, duvar saati ve çizim karesi gerektirmez.
import { ilerleme, devam, uygun } from './platformKayit.js';
import { Bolum } from './bolum.js';
import { Platformcu, Sandik, Bekci } from './platformcu.js';
import { lerp } from './math.js';
import { OyunDurumu } from './oyunDurumu.js';
import { Cevre } from './cevre.js';
import { Nesne, kurallariBagla } from './nesne.js';
export { OyunDurumu, Cevre, Nesne, kurallariBagla };
export { konide, duyulur } from './algilama.js';
const ye = (dt, k) => 1 - Math.exp(-dt * k);
const ayak = (q) => ({ x: q.x, y: q.y - 0.5 });

export function platformDenetle(T) {
  const hatalar = [],
    uyarilar = [];
  const rows = T.harita;
  if (!Array.isArray(rows) || !rows.length || rows.some((r) => typeof r !== 'string' || !r.length))
    return { hatalar: ['Harita boş veya geçersiz'], uyarilar };
  if (T.kayit && !T.kontrolKaydi) hatalar.push('Kalıcı kayıt için kontrolKaydi gerekli');
  const grid = rows.join('');
  if (grid.split('P').length !== 2) hatalar.push('Haritada tam bir P başlangıcı gerekli');
  if (grid.split('E').length > 2) hatalar.push('En fazla bir E çıkışı kullanılabilir');
  if (rows.some((r) => r.length !== rows[0].length)) uyarilar.push('Harita satır uzunlukları farklı');
  const bilinen = new Set(' .#=w|IPEKCLHGF123456789MpD' + (T.ekIsaretler ?? ''));
  for (const k of new Set(grid)) if (!bilinen.has(k)) uyarilar.push('Tanımsız harita işareti: ' + k);
  if (grid.includes('G') && !T.bekci) uyarilar.push('G için bekçi tarifi yok');
  const adres = (a, k) =>
    Array.isArray(a) &&
    a.length === 2 &&
    a.every((v) => Number.isInteger(v) && v >= 0) &&
    rows[a[1]]?.[a[0]] === k;
  const bagli = new Set();
  for (const bag of T.baglar ?? []) {
    if (!adres(bag?.kol, 'L') || !adres(bag?.kapi, 'H') || bagli.has(String(bag.kol)))
      hatalar.push('Geçersiz veya yinelenen kol bağlantısı: ' + JSON.stringify(bag));
    else bagli.add(String(bag.kol));
  }
  const { ilk = 0, sinir = Infinity, kontrolAlt = 0 } = T.stok ?? {};
  if (
    ![ilk, kontrolAlt].every((n) => Number.isSafeInteger(n) && n >= 0) ||
    !(sinir === Infinity || Number.isSafeInteger(sinir)) ||
    Math.max(ilk, kontrolAlt) > sinir
  )
    hatalar.push('Geçersiz stok aralığı');
  return { hatalar, uyarilar };
}

export class PlatformSim {
  constructor(T) {
    const rapor = platformDenetle(T);
    if (rapor.hatalar.length) throw new Error(rapor.hatalar.join(', '));
    this.uyarilar = rapor.uyarilar;
    this.T = T;
    this.B = new Bolum(T.harita, { tema: T.tema || 'sarnic', su: T.su ?? null, ...T.bolum });
    const B = this.B,
      g = T.bekci;
    this.durum = new OyunDurumu();
    this.cevre = new Cevre(T.cevre);
    this.nesneler = new Map();
    this.me = new Platformcu(B, T.oyuncu?.ayar);
    this.me.olay = (a, v) => this.olay(a, v);
    this.sandik = this.X('C').map((q) => new Sandik(B, q.x, q.y - 0.5));
    // Bir sütunda aralarında boşluk bulunan kapılar ayrı engellerdir.
    this.kapilar = [];
    const hucreler = new Map();
    for (const { c, r, x } of this.X('H')) {
      const ust = hucreler.get(c + ',' + (r - 1));
      const y = B.h - r - 1;
      const k = ust ?? { x, x0: x - 0.12, x1: x + 0.12, y1: y + 1, saydam: true };
      if (!ust) {
        this.kapilar.push(k);
        B.engel.push(k);
      }
      k.alt = y;
      k.yuk = k.y1 - y;
      hucreler.set(c + ',' + r, k);
    }
    const hedefler = new Map((T.baglar ?? []).map(({ kol, kapi }) => [String(kol), hucreler.get(String(kapi))]));
    this.kollar = this.X('L').map((q) => ({
      ...ayak(q),
      kapi:
        hedefler.get(q.c + ',' + q.r) ??
        [...this.kapilar].sort((a, b) => Math.abs(a.x - q.x) - Math.abs(b.x - q.x))[0],
    }));
    this.bekci = g
      ? this.X('G').map((q) => {
          const isik = g.takilar?.find((o) => o.tur === 'asa' && o.asili)?.isik;
          const b = new Bekci(B, q.x, q.y - 0.5, {
            ...(isik?.r ? { gorus: isik.r } : {}),
            ...(isik?.koni ? { koni: isik.koni } : {}),
            ...g.ayar,
          });
          b.olay = (a) => this.bekciOlay(b, a);
          return b;
        })
      : [];
    this.atesler = this.X('F').map((q) => ({ x: q.x, y: q.y + 0.3 }));
    if (T.kontrolKaydi) {
      for (const c of this.sandik)
        this.durum.bagla(
          'C:' + c.x + ',' + c.y,
          () => ({ x: c.x, y: c.y, vy: c.vy }),
          (v) => {
            Object.assign(c, { x: v.x, y: v.y, vy: v.vy, dustu: 0, surt: 0 });
            c.kay();
          },
          (v) =>
            v && [v.x, v.y, v.vy].every(Number.isFinite) && v.x >= 0 && v.x <= B.w && v.y >= -10 && v.y <= B.h,
        );
      for (const k of this.kapilar)
        this.durum.bagla(
          'H:' + k.x + ',' + k.alt,
          () => ({ ac: k.ac, hedef: k.hedef }),
          (v) => {
            k.ac = v.ac;
            k.hedef = v.hedef;
            k.y0 = k.alt + k.ac * k.yuk * 0.72;
          },
          (v) => v && [0, 1].includes(v.hedef) && Number.isFinite(v.ac) && v.ac >= 0 && v.ac <= 1,
        );
      for (const k of this.kollar)
        this.durum.bagla(
          'L:' + k.x + ',' + k.y,
          () => ({ a: k.a, hedef: k.hedef }),
          (v) => {
            k.a = v.a;
            k.hedef = v.hedef;
          },
          (v) => v && [0, 1].includes(v.hedef) && Number.isFinite(v.a) && v.a >= 0 && v.a <= 1,
        );
      // Toplanan nesneler ikinci kez verilmez. Harcanan stok kayıt düzeyine döner.
      this.durum.bagla(
        'stok',
        () => this.alinan.f,
        (f) => {
          this.alinan.f = Math.max(f, this.alinan.f);
        },
        (v) =>
          Number.isSafeInteger(v) &&
          v >= 0 &&
          v <= (T.stok?.sinir ?? this.atesler.length + (T.stok?.ilk ?? 0) + (T.stok?.kontrolAlt ?? 0)),
      );
    }
    for (const [id, [c, r]] of Object.entries(T.nesneler ?? {})) {
      const tip = B.al(c, r);
      const k =
        tip === 'H'
          ? hucreler.get(c + ',' + r)
          : { L: this.kollar, C: this.sandik }[tip]?.find((o) => o.x === c + 0.5 && o.y === B.h - r - 1);
      if (!k || k.nesne) throw new Error('Geçersiz veya yinelenen nesne: ' + id);
      const n = new Nesne(id, k, this.durum);
      this.nesneler.set(id, n);
      Object.defineProperty(k, 'nesne', { value: n });
      if (tip === 'H')
        n.tak('acilir', (o) => {
          const ac = o.eylem('ac', () => (k.hedef = 1)),
            kapat = o.eylem('kapat', () => (k.hedef = 0));
          return () => {
            ac();
            kapat();
          };
        });
      if (tip === 'C') n.tak('itilebilir', (o) => o.eylem('it', (d) => k.it(d)));
    }
    T.bilesenler?.(this);
    kurallariBagla(this.durum, this.nesneler, T.kurallar ?? []);
    this.bastan();
  }
  kayitUygun(v) {
    return uygun(this, v);
  }
  devam(v) {
    return devam(this, v);
  }
  X(k) {
    return this.B.bul(k);
  }
  bildir(ad, veri) {
    this.durum.bildir(ad, veri);
    this.T.olay?.(ad, veri, this);
  }
  bastan() {
    this.bitti = false;
    this.sonKayit = null;
    this.kontrol = ayak(this.X('P')[0]);
    this.gecilen = new Set();
    this.alinan = { f: this.T.stok?.ilk ?? 0, m: 0, y: 0, olum: 0 };
    this.fisil = new Set();
    this.gorulen = new Set();
    this.atesler.forEach((a) => (a.al = false));
    this.sandik.forEach((c) => {
      c.bas();
      c.dustu = c.surt = 0;
    });
    for (const k of this.kapilar) {
      k.hedef = k.ac = 0;
      k.y0 = k.alt;
    }
    for (const k of this.kollar) k.a = k.hedef = 0;
    this.zaman = 0;
    this.yerlestir();
    this.durum.bildir('basla');
    if (this.T.kontrolKaydi) this.durum.sakla();
  }
  yerlestir() {
    this.B.zt = 0;
    for (const z of this.B.zincirler) Object.assign(z, { a: 0, w: 0, a2: 0, w2: 0, tut: null });
    this.me.koy(this.kontrol.x, this.kontrol.y);
    this.bekci.forEach((b) => b.bas());
    this.yem = [];
    this.olum = this.suda = 0;
    this.kulO = this.atO = false;
    this.temas = this.X('K').find((q) => q.x === this.kontrol.x && q.y - 0.5 === this.kontrol.y);
  }
  don() {
    if (this.T.kontrolKaydi) this.durum.geriAl();
    this.yerlestir();
    this.bildir('don', this.kontrol);
  }
  kontrolEt() {
    const q = this.X('K').find((q) => this.yakin(ayak(q), 0.8));
    if (q === this.temas) return;
    this.temas = q;
    if (!q || (!this.T.kontrolKaydi && this.gecilen.has(q))) return;
    this.gecilen.add(q);
    this.kontrol = ayak(q);
    this.alinan.f = Math.max(this.alinan.f, this.T.stok?.kontrolAlt ?? 0);
    if (this.T.kontrolKaydi) this.durum.sakla();
    if (this.T.kayit) this.sonKayit = ilerleme(this);
    this.bildir('kontrol', this.kontrol);
  }
  ol(n) {
    if (this.olum || this.bitti) return;
    this.olum = 1.7;
    this.alinan.olum += n !== 'geri';
    this.bildir('olum', n);
  }
  olay(o, g) {
    const { me, B } = this;
    this.bildir(o, g);
    const ses = o === 'adim' && g > 0.6 ? (B.tahta(me.x, me.y - 0.3) ? 6.2 : 4.4) : o === 'in' && g > 0.55 ? 7 : 0;
    if (ses) for (const b of this.bekci) b.duy(me.x, me.y, ses);
  }
  bekciOlay(b, o) {
    this.bildir('bekci:' + o, b);
    if (o === 'yakala') this.ol('bekci');
  }
  soz(k, icerik) {
    if (this.fisil.has(k)) return;
    this.fisil.add(k);
    this.durum.bildir('soz', icerik);
  }
  bitir() {
    if (this.bitti || this.olum) return;
    this.bitti = true;
    this.bildir('bitir', this.alinan);
  }
  yakin(q, dx, dy = 1.2) {
    return Math.abs(q.x - this.me.x) < dx && Math.abs(q.y - this.me.y) < dy;
  }
  adim(dt, i = {}) {
    if (this.bitti) return;
    const { me, B, T, alinan: A } = this;
    this.zaman += dt;
    if (this.olum) {
      this.olum -= dt;
      if (this.olum <= 0) this.don();
      else if (this.olum > 0.9) me.adim({ x: 0, y: 0 }, dt);
      return;
    }
    if (T.basSoz && this.zaman >= 0.9) this.soz('bas', T.basSoz);
    me.adim({ x: i.x, y: i.y, zip: i.zip, sessiz: i.sessiz, yuvar: i.yuvar }, dt);
    for (const c of this.sandik) {
      c.adim(dt);
      if (c.dustu) {
        this.durum.bildir('dustu', c);
        c.dustu = 0;
      }
    }
    // Öndeki 3B sütunun tabanı, oyun hattındaki siperin genişliğini belirler.
    // Duruşta frenin kalan birkaç adımı boyunca açıkta sayma.
    const saklan =
      me.on && me.hal === 'yer' && me.yz <= 0 && (me.sessiz || me.comel || Math.abs(i.x ?? 0) <= 0.15);
    me.siper = saklan
      ? B.siperler.find(
          (q) => Math.abs(q.taban - me.y) < 0.25 && Math.abs(q.x - me.x) <= Math.min(q.r * 1.55, q.r + me.s.en),
        )
      : null;
    me.gizli = !!me.siper;
    // Yön tuşu bırakılınca duruşu sütun eksenine yaklaştır. Kutuya, kapıya
    // veya boşluğa sürükleme. Yön girdisi geldiğinde kontrol hemen oyuncuda.
    if (me.siper && T.sipereYaslan && Math.abs(i.x ?? 0) <= 0.15) {
      const x = lerp(me.x, me.siper.x, ye(dt, 13));
      me.vx = 0;
      if (!me.dolu(x, me.y) && Math.abs(B.zemin(x, me.y) - me.y) < 0.05) me.x = x;
    }
    me.kisik = me.comel || me.sessiz;
    for (const b of this.bekci) b.adim(me, this.yem, dt);
    if (this.olum) return;
    if (B.suVar && me.y < B.su + 0.12) {
      this.suda = 1;
      this.ol('su');
      return;
    }
    if (me.y < -3) {
      this.ol('dus');
      return;
    }
    this.duzenek(dt, i);
    this.yemAdim(dt, i);
    this.kontrolEt();
    for (const k of '123456789')
      for (const q of this.X(k)) if (T.sozler?.[k] && this.yakin(ayak(q), 0.9, 1.6)) this.soz(k, T.sozler[k]);
    this.X('M').forEach((q, n) => {
      const h = T.hatiralar?.[n];
      if (h && !this.fisil.has('M' + n) && Math.hypot(q.x - me.x, q.y - me.y - 0.5) < 1) {
        A.m++;
        this.bildir('hatira', n);
        this.soz('M' + n, h);
      }
    });
    this.X('p').forEach((q, n) => {
      if (n && T.yerler?.[n] && !this.gorulen.has(n) && Math.abs(q.x - me.x) < 1.2) {
        this.gorulen.add(n);
        this.durum.bildir('yer', T.yerler[n]);
      }
    });
    T.adim?.(this, dt, i);
    const e = this.X('E')[0];
    if (e && me.x > e.x - 0.4 && Math.abs(me.y - e.y + 0.5) < 1) this.bitir();
  }
  duzenek(dt, i) {
    const T = this.T;
    const kul = i.kul > 0.5 && !this.kulO;
    this.kulO = i.kul > 0.5;
    if (kul) {
      const kol = this.kollar.find((k) => this.yakin(k, 1.2, 1));
      if (kol) {
        kol.hedef = 1 - kol.hedef;
        if (kol.kapi) {
          if (!kol.nesne || !T.kurallar?.some((r) => r.olay.startsWith(kol.nesne.id + '.')))
            kol.kapi.hedef = kol.hedef;
          if (kol.hedef && T.sozler?.kapi) this.soz('kapi', T.sozler.kapi);
        }
        kol.nesne?.bildir(kol.hedef ? 'acildi' : 'kapandi');
        this.bildir('kol', kol);
      }
    }
    for (const k of this.kollar) k.a = lerp(k.a, k.hedef, ye(dt, 7));
    for (const k of this.kapilar) {
      k.ac = k.hedef ? Math.min(1, k.ac + dt * 0.55) : Math.max(0, k.ac - dt * 0.9);
      k.y0 = k.alt + k.ac * k.yuk * 0.72;
    }
  }
  yemAdim(dt, i) {
    const { me, B, alinan: A } = this;
    const at = i.at > 0.5 && !this.atO;
    this.atO = i.at > 0.5;
    if (at && A.f > 0 && !this.yem.length) {
      A.f--;
      this.yem.push({ x: me.x + me.yon * 0.4, y: me.y + 1, vx: me.yon * 7.5 + me.vx * 0.4, vy: 5, t: 0 });
      this.bildir('at', this.yem[0]);
    }
    for (const y of this.yem) {
      y.t += dt;
      if (y.t < 1.6) {
        y.vy -= 11 * dt;
        const nx = y.x + y.vx * dt,
          ny = y.y + y.vy * dt;
        if (B.kati(nx, y.y)) y.vx *= -0.3;
        else y.x = nx;
        if (ny < B.zemin(y.x, y.y) + 0.9 && y.vy < 0) y.vy *= -0.2;
        else y.y = ny;
        y.vx *= 1 - dt * 1.6;
      } else y.y += Math.sin(y.t * 2) * dt * 0.12;
    }
    this.yem = this.yem.filter((y) => y.t < 7.5);
    for (const a of this.atesler) {
      if (A.f >= (this.T.stok?.sinir ?? Infinity)) break;
      if (!a.al && Math.hypot(a.x - me.x, a.y - me.y - 0.5) < 0.9) {
        a.al = true;
        A.f++;
        A.y++;
        this.bildir('al', a);
      }
    }
  }
}
