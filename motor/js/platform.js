// Hazır platform oyunu: oyun bir TARİF verir (harita, karakter, sözler, sesler); hareketi, kamerayı, ışığı, gölgeyi, gizlenmeyi, nöbetçiyi, düzeneği, sözleri, ipuçlarını ve menüyü motor yürütür.
//   platformOyunu({ ad: 'Yerebatan', harita: SATIRLAR, tema: 'sarnic', su: 4, oyuncu: { kisi: 'saye', takilar: [...] }, bekci: { kisi: 'kandilci', takilar: [...] }, sozler: { 1: ['ses.mp3', 'metin'] } })
// Haritadaki harfler: P başlangıç, E çıkış, K kontrol noktası, C sandık, L kol, H kapı (kol kendine en yakın kapıyı açar), G nöbetçi, F yem ışığı (ateşböceği), 1-9 söz, M hatıra, p yer adı, D damla, I arkasına saklanılan sütun, | zincir, = tahta, # taş
// Fazlası için kancalar: kur(oyun), adim(oyun, dt, giris), sahne(S, dt, oyun), olay(ad, veri, oyun)
import { sizintilar, damlaAdim } from './sizinti.js';
import * as M from './math.js'; import { Shell } from './shell.js'; import { SahneCizici } from './sahneciz.js'; import { PlatformSim } from './platformSim.js'; import { SahneKamera } from './platformcu.js'; import { Kisi } from './kisi.js'; import { Takilar } from './takilar.js'; import { sesPaketi } from './sesler.js'; import { time } from './ui.js';
const { clamp, lerp } = M, R = Math.random, ye = (dt, k) => 1 - Math.exp(-dt * k), $ = (s) => document.querySelector(s);
const MODEL = { sandik: 'sandik', kapi: 'kapi', kaide: 'kaide', kol: 'kolu' }, AD = { sure: 'Süre', yem: 'Işık', hatira: 'Hatıra', yakalanma: 'Yakalanma', son: 'Bölüm bitti' }, ISIK = { sakin: [.22, .95, .86], suphe: [1, .30, .12], dal: [1, .47, .13] };
// ses adları: dosyalar sesPaketi'nin adlarıyla (step_1.wav → 'step'); oyun başka ad kullanıyorsa sesAdi ile eşler
const SES = { adim: 'step', tahta: 'step_wood', zincir: 'chain', gicir: 'creak', kol: 'lever', kapi: 'gate', damla: 'drip', zipla: 'jump', in: 'land', yem: 'firefly', gordu: 'alert', suphe: 'suspect', al: 'pickup', at: 'throw', kontrol: 'solve', su: 'splash', it: 'grind', hatira: 'memory', olum: 'death' };
const IPUCU = { yuru: ['<b>A D</b> yürü · <b>Boşluk</b> zıpla', 'Sol topuzla yürü, <b>Zıpla</b> ile atla'], zincir: ['Zincire zıpla: <b>W</b> yukarı, <b>S</b> aşağı, <b>A D</b> salla', 'Zincire zıpla; topuzla tırman, yana itip salla'], sandik: ['Sandığı duvarın dibine it, üstünden sıçra'], kol: ['<b>E</b> ile kolu çevir', '<b>Kullan</b> ile kolu çevir'], bekci: ['Nöbetçi ışığıyla arar. <b>Shift</b> sessiz yürütür; sütunun arkasında dur', 'Nöbetçi ışığıyla arar. Yavaş yürü, sütunun arkasında dur'], yem: ['<b>F</b> ışığı salar: nöbetçi ona dalar', '<b>Işık</b> yemi salar: nöbetçi ona dalar'], yuvar: ['Koşarken <b>C</b> ile yuvarlan', 'Koşarken <b>Yuvarlan</b>'] };
const css = (T) => `${T.yazi ? `@font-face{font-family:Oyun;src:url(${T.yazi})}` : ''}:root{--f:${T.yazi ? 'Oyun,' : ''}Georgia,serif;--k:#ecd9ae;--ink:#231510}#menu h1,#load h1{font-size:clamp(54px,11vw,128px);font-weight:400;color:#f3dca6;text-shadow:0 4px 30px #000c;letter-spacing:.01em}#menu{background:linear-gradient(90deg,#0d0709d9,#0d070900 62%)}#menu .mw{margin-left:max(5vw,12px);width:min(520px,100%)}#menu p{color:#e8c890;font:400 clamp(17px,2.2vw,25px)/1.35 var(--f)}#load{background:#120a0c}#metin{position:absolute;left:50%;top:9%;transform:translateX(-50%);width:min(860px,86vw);text-align:center;color:#ffdf9c;font:400 clamp(20px,2.9vw,38px)/1.25 var(--f);text-shadow:0 2px 14px #000,0 0 40px #000a;opacity:0;transition:opacity .9s}#metin.on,#ipucu.on{opacity:1}#ipucu{position:absolute;left:50%;bottom:7%;transform:translateX(-50%);width:min(760px,64vw);color:#f0dcb4;font:500 clamp(14px,1.5vw,19px)/1.5 system-ui;text-align:center;opacity:0;transition:opacity .5s;text-shadow:0 1px 8px #000}#ipucu b{display:inline-block;padding:1px 9px;margin:0 2px;border:1px solid #f0dcb488;border-radius:5px;font-weight:600}#say{position:absolute;left:calc(20px + var(--sl));top:calc(18px + var(--st));color:#ffd98e;font:400 24px/1 var(--f);text-shadow:0 1px 8px #000}#card,#clock{display:none}${T.css || ''}`;
export class PlatformOyunu extends PlatformSim {
  constructor(T) {
    super(T);
    for (const u of this.uyarilar) console.warn(u);
    this.mdl = { ...MODEL, ...T.modeller };
    this.ad = { ...AD, ...T.adlar };
    this.cam = new SahneKamera({ x0: 0, x1: this.B.w, y0: (T.su ?? 0) - 2.8, y1: this.B.h + 0.8, ...T.kamera });
    this.sure = 0;
    this.menuIlk = 1;
    this.zn = 0;
    this.halka = [];
    this.yazi = this.not = 0;
    this.kiz = 0;
    const o = T.oyuncu,
      dug = { zip: { label: 'Zıpla', keys: ['Space'], big: true } },
      X = (k) => this.B.bul(k);
    if (X('F').length || T.stok?.ilk || T.stok?.kontrolAlt) dug.at = { label: 'Işık', keys: ['KeyF'] };
    if (X('L').length || T.kullan) dug.kul = { label: 'Kullan', keys: ['KeyE', 'Enter'] };
    dug.yuvar = { label: 'Yuvarlan', keys: ['KeyC', 'ControlLeft'] };
    dug.sessiz = { label: 'Sessiz', keys: ['ShiftLeft'] };
    this.sh = new Shell({
      title: T.ad,
      intro: T.giris,
      map: this.B,
      cizici: SahneCizici,
      karakterler: [...new Set([o.kisi, T.bekci?.kisi, ...(T.karakterler || [])].filter(Boolean))],
      sade: true,
      blur: false,
      menuKendi: true,
      audio: T.sesler ? sesPaketi(T.sesler) : undefined,
      css: css(T),
      buttons: dug,
      ayarlar: [
        {
          ad: 'Kamera',
          anahtar: 'kadraj',
          secenek: [
            [0.72, 'Yakın'],
            [1, 'Normal'],
            [1.25, 'Geniş'],
          ],
          varsayilan: 1,
        },
        ...(T.kamera?.gecitler?.length ? [{
          ad: 'Geçit kamerası', anahtar: 'gecitKamera',
          secenek: [[0, 'Kapalı'], [1, 'Açık']], varsayilan: 0,
        }] : []),
        ...(T.ayarlar || []),
      ],
      setup: (s) => this.kur(s),
      start: () => {
        if (!this.devamIstegi || !this.devam(this.devamIstegi)) {
          this.bastan();
          this.gorunumuSifir();
        }
        this.devamIstegi = null;
      },
      step: (dt, i) => this.adim(dt, i),
      hud: (dt) => this.hud(dt),
      scene: (dt) => this.sahne(dt),
    });
  }
  async ac() {
    const T = this;
    await this.sh.boot();
    if (this.T.kayit && this.sh.app && this.kisi) this.kayitMenu(this.sh);
    this.sh.expose({
      oyun: this,
      B: this.B,
      cam: this.cam,
      saye: () => T.kisi,
      ol: (n) => T.ol(n),
      get me() {
        return T.me;
      },
      get bekci() {
        return T.bekci;
      },
      get kapi() {
        return T.kapilar[0];
      },
      get kol() {
        return T.kollar[0];
      },
      get sandik() {
        return T.sandik;
      },
      get alinan() {
        return T.alinan;
      },
      get kontrol() {
        return T.kontrol;
      },
      get yem() {
        return T.yem;
      },
    });
    return this;
  }
  ses(k, o) {
    this.sh.snd.cal?.(this.T.sesAdi?.[k] ?? SES[k] ?? k, o);
  }
  de(t, s = 5) {
    const e = $('#metin');
    e.textContent = t;
    e.classList.add('on');
    this.yazi = s;
  }
  ipucu(k, s = 6.5) {
    if (this.gorulen.has(k) || this.T.ipuclari === false) return;
    this.gorulen.add(k);
    const L = [].concat(this.T.ipuclari?.[k] ?? IPUCU[k]),
      e = $('#ipucu');
    e.innerHTML = document.body.classList.contains('kb') ? L[0] : (L[1] ?? L[0]);
    e.classList.add('on');
    this.not = s;
  }
  toz(x, y, n) {
    for (let i = 0; i < n; i++)
      this.sh.parts.emit(
        [x + (R() - 0.5) * 0.3, y + 0.04, (R() - 0.5) * 0.4],
        [(R() - 0.5) * 1.4, 0.3 + R() * 0.5, (R() - 0.5) * 0.6],
        0.035,
        [0.3, 0.2, 0.13, 0.3],
        0.6,
        -0.2,
      );
  }
  kur(s) {
    const { T, B } = this,
      rd = s.app.rd,
      o = T.oyuncu,
      g = T.bekci;
    $('.hud').insertAdjacentHTML('beforeend', '<div id="metin"></div><div id="ipucu"></div><div id="say"></div>');
    this.kisi = new Kisi(rd, o.kisi, { world: B, stil: o.stil, tohum: o.tohum ?? 1, boy: o.boy || 1 });
    this.taki = new Takilar(this.kisi, o.takilar, o);
    for (const b of this.bekci) {
      b.kisi = new Kisi(rd, g.kisi, { world: B, stil: g.stil, tohum: g.tohum ?? 3, boy: g.boy || 1 });
      b.taki = new Takilar(b.kisi, g.takilar, g);
    }
    this.isikR = { ...ISIK, ...g?.renkler };
    this.damla = sizintilar(B);
    this.cam.x = this.kontrol.x;
    const dinle = (ad, fn) => this.durum.dinle(ad, fn);
    dinle('don', () => this.gorunumuSifir());
    dinle('olum', (n) => {
      this.ses('olum', { v: 0.8 });
      s.hurt();
      s.fade(() => {});
      if (n === 'bekci' && T.yakalandi) this.de(T.yakalandi, 2.4);
      if (n === 'su') this.sicrat();
    });
    dinle('bitir', () => this.sonuc());
    dinle('soz', ([ses, metin]) => {
      this.de(metin, 6.5);
      if (ses) s.snd.konus?.(ses);
    });
    dinle('yer', (metin) => this.de(metin, 3));
    dinle('hatira', () => this.ses('hatira'));
    dinle('kontrol', () => this.ses('kontrol', { v: 0.4 }));
    dinle('dustu', (c) => {
      this.ses('in', { x: c.x, v: 0.8 });
      this.toz(c.x, c.y, 8);
    });
    dinle('kol', (kol) => {
      this.kisi.yap('etkiles', { hiz: 1.9 });
      this.ses('kol', { x: kol.x });
      if (kol.kapi) this.kapiSes = { x: kol.kapi.x, an: this.zaman + 0.35 };
    });
    dinle('at', () => {
      this.kisi.yap('firlat', { hiz: 2.4 });
      this.ses('at', { x: this.me.x });
      this.ses('yem', { x: this.me.x });
    });
    dinle('al', (a) => {
      this.ses('al', { v: 0.7 });
      for (let k = 0; k < 10; k++)
        s.parts.emit([a.x, a.y, 0.2], [(R() - 0.5) * 2, R() * 2, R() - 0.5], 0.025, [3, 2.2, 0.7, 0.9], 0.8, 0);
    });
    this.gorunumuSifir();
    addEventListener('keydown', (e) => {
      if (!e.repeat && e.code === 'KeyR' && s.state === 'play') this.ol('geri');
    });
    T.kur?.(this);
  }
  kayitMenu(s) {
    const anahtar = 'gametor:platform:' + this.T.kayit;
    const dugme = document.createElement('button');
    dugme.className = 'btn';
    dugme.textContent = 'Devam et';
    dugme.style.display = 'none';
    $('#mb').prepend(dugme);
    const goster = (v) => {
      dugme.style.display = this.kayitUygun(v) ? '' : 'none';
      dugme.onclick = () => {
        this.devamIstegi = v;
        s.snd.start();
        s.play();
      };
    };
    try {
      goster(JSON.parse(localStorage.getItem(anahtar)));
    } catch {
      console.warn('İlerleme okunamadı');
    }
    this.durum.dinle('kontrol', () => {
      if (!this.kayitUygun(this.sonKayit)) {
        s.toast('İlerleme kaydı geçersiz');
        return;
      }
      goster(this.sonKayit);
      try {
        localStorage.setItem(anahtar, JSON.stringify(this.sonKayit));
      } catch {
        s.toast('İlerleme bu cihazda saklanamadı');
      }
    });
  }
  gorunumuSifir() {
    this.camDon = 1;
    this.taki.bas();
    for (const b of this.bekci) b.taki.bas();
    this.kapiSes = null;
    this.zn = 0;
    this.halka = [];
    this.yazi = this.not = 0;
    $('#metin').classList.remove('on');
    $('#ipucu').classList.remove('on');
  }
  sicrat() {
    const { sh, me, B } = this;
    this.ses('su', { v: 1 });
    this.halka.push([me.x, 0.1, sh.app.time, 1.6], [me.x + 0.3, -0.3, sh.app.time + 0.15, 1]);
    for (let k = 0; k < 26; k++)
      sh.parts.emit(
        [me.x, B.su + 0.05, 0.1],
        [(R() - 0.5) * 3, 2 + R() * 4.5, (R() - 0.5) * 2.4],
        0.035,
        [0.5, 0.42, 0.34, 0.55],
        0.9,
        11,
      );
  }
  olay(o, g) {
    super.olay(o, g);
    const { me, B } = this,
      th = B.tahta(me.x, me.y - 0.3);
    if (o === 'adim') {
      this.ses(th ? 'tahta' : 'adim', { v: 0.55 * g, ara: 0.09 });
    } else if (o === 'zipla') {
      this.ses('zipla', { v: g });
      this.toz(me.x, me.y, 3);
    } else if (o === 'in') {
      this.ses('in', { v: 0.3 + g * 0.7 });
      this.toz(me.x, me.y, (3 + g * 7) | 0);
      if (th && g > 0.4) this.ses('gicir', { v: 0.4, ara: 1.5 });
    } else if (o === 'zincir' || o === 'tutun') this.ses('zincir', { v: 0.4, ara: 0.25 });
    else if (o === 'it') this.ses('it', { v: 0.5, ara: 0.42 });
    else if (o === 'yuvar') {
      this.ses('zipla', { v: 0.35 });
      this.toz(me.x, me.y, 5);
    }
  }
  bekciOlay(b, o) {
    super.bekciOlay(b, o);
    if (o === 'adim') this.ses('adim', { x: b.x, v: 0.8, hiz: 0.8 });
    else if (o === 'suphe') this.ses('suphe', { x: b.x, ara: 1.5 });
    else if (o === 'gordu') {
      this.ses('gordu', { ara: 1 });
      this.cam.sarsinti(1);
    } else if (o === 'dal') this.ses('yem', { x: b.x });
  }
  adim(dt, i) {
    super.adim(dt, i);
    if (this.olum || this.bitti) return;
    if (this.kapiSes && this.zaman >= this.kapiSes.an) {
      this.ses('kapi', { x: this.kapiSes.x, v: 1 });
      this.kapiSes = null;
    }
    const { me, B, alinan: A } = this;
    if (this.zaman > 1.5 && this.not < -1) {
      const b = this.bekci.some((b) => Math.abs(b.x - me.x) < 13);
      if (!this.gorulen.has('yuru')) this.ipucu('yuru');
      else if (B.zincirler.some((z) => Math.abs(z.x - me.x) < 2.6 && me.y > z.alt - 3 && me.y < z.ust))
        this.ipucu('zincir');
      else if (this.sandik.some((c) => this.yakin(c, 3))) this.ipucu('sandik');
      else if (this.kollar.some((k) => this.yakin(k, 2))) this.ipucu('kol');
      else if (b) this.ipucu(!this.gorulen.has('bekci') ? 'bekci' : A.f ? 'yem' : 'bekci');
      else if (this.gecilen.size > 1 && Math.abs(me.vx) > 3) this.ipucu('yuvar');
    }
  }
  sonuc() {
    const { ad, alinan: A } = this,
      r = [[ad.sure, time(this.zaman)]];
    if (this.atesler.length) r.push([ad.yem, `${A.y} / ${this.atesler.length}`]);
    if (this.T.hatiralar) r.push([ad.hatira, `${A.m} / ${this.X('M').length}`]);
    r.push([ad.yakalanma, A.olum]);
    this.sh.end({ title: ad.son, stars: A.olum === 0 ? 3 : A.olum < 4 ? 2 : 1, rows: r });
  }
  hud(dt) {
    this.yazi -= dt;
    if (this.yazi < 0) $('#metin').classList.remove('on');
    this.not -= dt;
    if (this.not < 0) $('#ipucu').classList.remove('on');
    const s = '✦ '.repeat(this.alinan.f);
    if ($('#say').textContent !== s) $('#say').textContent = s;
    $('#b_at')?.classList.toggle('gizli', !this.alinan.f);
    $('#b_kul')?.classList.toggle('gizli', !this.T.kullan && !this.kollar.some((k) => this.yakin(k, 1.4, 1)));
  }
  sahne(dt) {
    const { sh, me, B, T, cam, mdl } = this; this.sure += dt; const kh = Math.min(1.5, dt * 60) /* sürekli yenilenen parçacıklar her kare hızında aynı parlaklıkta */, t = this.sure, an = sh.app.time, menu = sh.state === 'menu' || sh.state === 'load', S = { dyn: [], isiklar: [], kisiler: [], seritler: [] };
    if (menu && this.menuIlk) { const m = T.menu || [this.kontrol.x + 5, this.kontrol.y]; me.koy(...m); } const P = sh.app.pose(me.prev, me.p, me.q), p = [P.p[0], P.p[1], (this.zn = lerp(this.zn, me.hal === 'zincir' ? .2 : 0, ye(dt, 12)))];
    cam.yakin = menu ? 1 : sh.save.kadraj ?? 1; const asp = innerWidth / innerHeight, kd = menu ? cam.kare(dt, { x: me.x - .4 + Math.sin(t * .11) * 1.6, y: me.y, asp, don: this.menuIlk, boy: cam.boy * .88 }) : cam.kare(dt, { x: p[0], y: p[1], vx: me.vx, vy: me.hal === 'yer' ? me.vy : 0, yon: me.yon, on: me.on || me.hal !== 'yer', asp, gecis: !!sh.save.gecitKamera && me.hal === 'yer' && !me.yz && !this.olum, tehlike: this.bekci.filter((b) => b.hal !== 'dal'), don: this.camDon > 0 }); this.camDon = 0; this.menuIlk = 0; const cx = kd.target[0];
    // oyuncu: hareketi, takıları ve taşıdığı ışık
    this.kisi.platform(dt, me, p); if (!this.suda || p[1] > B.su - 1.4) { const L = S.seritler.length; this.taki.ciz(S, dt, { ruzgar: this.cevre.esinti(p,this.zaman), p, q: P.q, v: me.v, yon: me.yon, yol: me.yol, mesgul: this.kisi.tam || this.kisi.i.kat[1].length || this.olum, guc: (this.olum ? clamp(this.olum - .5, 0, 1) : 1) * (me.gizli ? .10 : 1) * (me.comel ? .75 : 1) }); if (this.suda) S.seritler.length = L; }
    for (const b of this.bekci) { if (Math.abs(b.x - cx) > 34) continue; const q = sh.app.pose(b.prev, b.p, M.qyaw(b.yawS)), kv = b.hal === 'kovala', dal = b.hal === 'dal', r = this.isikR; b.kisi.guncelle(dt, { p: q.p, v: b.v, yaw: b.yawS, nisan: false }); b.taki.ciz(S, dt, { p: q.p, q: q.q, v: b.v, yon: b.yon, yol: b.yol, egim: b.egim, uzat: kv ? 1 : 0, sahip: b, guc: dal ? .35 : 1, sol: kv ? [-.12, 1.22, -.55] : dal ? [-.10, 1.30, -.42] : null, renk: dal || b.ayilT > 0 ? r.dal : b.suphe > .25 || kv ? r.suphe : r.sakin }); }
    for (const c of this.sandik) S.dyn.push({ id: mdl.sandik, mat: M.trs([c.x, c.y, -.05], M.qyaw(c.yaw)), golge: 'perde' }); for (const k of this.kapilar) S.dyn.push({ id: mdl.kapi, mat: M.trs([k.x, k.y0, -.15], [0, 0, 0, 1]) }); for (const k of this.kollar) S.dyn.push({ id: mdl.kaide, mat: M.trs([k.x, k.y, -.55], [0, 0, 0, 1]) }, { id: mdl.kol, mat: M.trs([k.x, k.y + .34, -.36], M.qaxis([0, 0, 1], lerp(.75, -.75, k.a))) });
    // Uzak kadrajda kullanılabilir nesneleri çevreden ayır. Hareketli ışık bütçesini koru.
    if(T.vurgu) {
      const {renk=[1,.66,.32],guc=1}=T.vurgu;
      for(const c of [...this.sandik,...this.kollar]) {
        if(Math.abs(c.x-cx)>38) continue;
        S.isiklar.push({p:[c.x-.38,c.y+1.85,.65], renk, guc, r:3, boy:.42, hava:0, oncelik:.6});
      }
      if(dt&&me.gizli){
        // Sütun arkasındaki kavanozun konumunu önde tek bir sıcak parıltıyla göster.
        sh.parts.emit([me.siper.x,p[1]+.64,1.8],[0,0,0],.17,[.94,.44,.12,.55*kh],.042,0);
        sh.parts.emit([me.siper.x,p[1]+.64,1.81],[0,0,0],.036,[4,2.6,1,.95*kh],.042,0);
      }
    }
    // yem ışıkları
    const bocek = (x, y, u, g) => { for (let k = 0; k < 5; k++) { const a = u * (1.3 + k * .27) + k * 2.1; sh.parts.emit([x + Math.cos(a) * .24, y + Math.sin(a * 1.31) * .20, Math.sin(a) * .22], [0, 0, 0], .028 + .010 * Math.sin(u * 6 + k), [5 * g, 3.4 * g, 1 * g, kh], .034, 0); } }; this.atesler.forEach((a, n) => { if (a.al || Math.abs(a.x - cx) > 38) return; if (dt) bocek(a.x, a.y, t + n, 1); S.isiklar.push({ p: [a.x, a.y, .3], renk: [1, .72, .25], guc: 1.4, r: 4.5, boy: .1, titre: .3 }); }); for (const y of this.yem) { if (dt) bocek(y.x, y.y, t * 1.6, 1.4); S.isiklar.push({ p: [y.x, y.y, .3], renk: [1, .72, .25], guc: 5 * Math.min(1, 7.5 - y.t), r: 8, boy: .08, titre: .2, golge: true, oncelik: 3, ad: 'yem', anahtar: y }); }
    // damlalar, sudaki halkalar, havada toz
    for (const d of this.damla) {
      const gorunur = Math.abs(d.x - cx) < 26;
      damlaAdim(d, dt, B.engel, (y, su) => {
        if (!gorunur) return;
        if (su) this.halka.push([d.x, d.z, an, .76]);
        const uzak = Math.hypot(d.x - me.x, y - me.y);
        if (!menu && uzak < 9) this.ses('damla', { x: d.x, v: (su ? .58 : .28)*(1-uzak/9), ara: .14 });
        sh.parts.burst([d.x, y + .025, d.z], su ? 6 : 3, su ? 1.05 : .7, .032,
          [.49,.63,.68,.89], su ? .22 : .14, 9.81);
      });
      if (!gorunur || d.t < -.42) continue;
      const v = Math.max(0,d.t)*9.81, boy = .032 + v*.008;
      const y = d.y ?? d.ust - .035;
      sh.parts.iz([d.x, y+v*.008, d.z], .034, boy, [.61,.74,.78,.76*clamp(1+d.t/.42,0,1)]);
    }
    this.halka = this.halka.filter(h => an - h[2] < 3.5);
    // Sâye gibi siluet kahramanın arkasındaki sıcak hale ve kameraya yakın iri, bulanık toz
    if (dt && (T.oyuncu.hale ?? T.oyuncu.siluet) && !this.suda) sh.parts.emit([p[0] + me.yon * .12, p[1] + .75, -.45], [0, 0, 0], .92, [.34, .145, .038, .55 * kh * (me.gizli ? .4 : 1)], .034, 0); if (dt && R() < dt * 2.2) sh.parts.emit([cx + (R() - .5) * 26, cam.y + (R() - .5) * 13, 6 + R() * 5], [(R() - .5) * .3, .06, 0], .05 + R() * .07, [.42, .20, .09, .14], 6, 0);
    if (dt && R() < dt * 16) sh.parts.emit([cx + (R() - .5) * 28, cam.y + (R() - .5) * 15, 1.5 - R() * 4], [(R() - .5) * .16, .05, 0], .010, [.8, .5, .28, .5], 5, 0); sh.snd.kulak = [cx, cam.y, 0]; const bl = S.kisiler.flatMap((k) => k.gol || []); for (const c of this.sandik) if (Math.abs(c.x - cx) < 16) bl.push([c.x, c.y + .3, 0, .5]);
    Object.assign(S, { ...kd, ...window.__kam, heroP: p, heroBox: [0, 0], sisRuzgar: this.cevre.ruzgar[0], halkalar: this.halka, blobs: bl, exposure: 1, warm: .5, sat: 1.42, huzme: .045, focus: cam.d, sis: { bas: cam.d + 1.4 }, dofK: 0, far: [999, 0], motes: 0, rain: 0, wind: 0, poz: null, ...T.gorunum }); T.sahne?.(S, dt, this); return S;
  }
}
export const platformOyunu = (tarif) => new PlatformOyunu(tarif).ac();
