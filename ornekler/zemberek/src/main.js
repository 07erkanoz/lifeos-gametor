// Zemberek: platform oyunu. Tablalardan zıpla, çarkları topla, bayrağa ulaş.
import { Shell, Character, Mover, OrbitCamera, Feet, M, time } from 'gametor';
const cam = new OrbitCamera({ dist: 7.5, pitch: .46 }), X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1];
let world, bot, feet, movers, gears, safe, falls, t, flag, spring, walk = 0, key = 0, squash = 0, done, clock = 0, air = 0;
const sh = new Shell({
  title: 'Zemberek', intro: 'Kurmalı robotla gölün üstündeki tablalardan zıpla, çarkları topla, bayrağa ulaş. Klavyede: yön tuşları ve boşluk, fareyle bakış.', map: 'golet', menuYaw: 2.95, menuDist: 6, renderer: { box: [0, 0] },
  buttons: { jump: { label: 'Zıpla', keys: ['Space'], big: true } }, look: (x, y) => cam.look(x, y),
  setup(s) {
    world = s.world; const T = s.app.map.props, tab = T.filter((p) => p.id === 'tabla').map((p) => p.p); flag = T.find((p) => p.id === 'bayrak').p; spring = T.find((p) => p.id === 'yay'); bot = new Character(world, { r: .36, h: 1.5, speed: 5.6, jumps: 2 }); feet = new Feet(world); feet.onStep = (p, v) => v > 1 && sh.snd.thud(.05 + v * .008);
    // iki boşluğu gidip gelen kapaklar kapatır
    const git = (a, b, T0) => (t) => { const k = .5 - .5 * Math.cos(t * 6.283 / T0), q = .29 + .42 * k; return [M.lerp(a[0], b[0], q), M.lerp(a[1], b[1], q), M.lerp(a[2], b[2], q)]; };
    movers = [[tab[5], tab[6], 5], [tab[8], tab[9], 4.4]].map(([a, b, T0]) => new Mover(world, { r: 1.3, h: .25, path: git(a, b, T0) }));
    gears = [...tab.map((p) => [p[0], p[1] + .1, p[2]]), ...movers.map((m) => [m.p[0], m.p[1] + 1.3, m.p[2]]), ...[[1.9, -10.8], [3.4, 22.4], [-.6, 28.2]].map(([x, y]) => [x, Math.max(world.height(x, -y), x === 1.9 ? tab[1][1] + .9 : -99) + .1, -y])].map((p) => ({ p })); this.start();
  },
  start() { const p = sh.app.map.pads.find((q) => q.id === 'bas').p; safe = [p[0], world.height(p[0], p[2]) + .1, p[2]]; bot.reset(safe, Math.PI * 0); feet.reset(); bot.yaw = Math.atan2(-(0 - p[0]), -(12 - p[2])); cam.yaw = bot.yaw; cam.snap = true; for (const g of gears) g.got = false; t = 0; falls = 0; done = 0; sh.toast('Yolu izle, tablalara zıpla. Havada bir kez daha zıplayabilirsin.', 4); },
  step(dt, i) {
    clock += dt; for (const m of movers) m.step(clock, dt); if (done) { done += dt; bot.step({}, dt); if (done > 1.4) finish(); return; } t += dt;
    const d = cam.dir(i.x, i.y); bot.step({ x: d.x, z: d.z, jump: i.jump > .5 }, dt); if (bot.jumped) { sh.snd.tone(320, .14, .12, 'triangle', 0, 620); squash = -.18; } if (bot.landed > 4) { squash = Math.min(.3, bot.landed * .02); sh.snd.thud(bot.landed * .03); } air = bot.on ? 0 : air + dt;
    const [x, y, z] = bot.p; if (bot.on && !bot.base?.vel && bot.wade < .05) { if (bot.base || world.water(x, z) < y - .3) safe = bot.base ? [bot.base.x, bot.base.y1 + .05, bot.base.z] : [x, y + .05, z]; }
    if (Math.hypot(x - spring.p[0], z - spring.p[2]) < 1.08 && y > spring.p[1] - .1 && y < spring.p[1] + .8 && bot.v[1] < 1) { bot.v[1] = 0; bot.impulse([0, 16.5, 0]); bot.nj = 1; sh.snd.tone(180, .35, .2, 'triangle', 0, 900); }
    if (bot.wade > .35) { falls++; sh.parts.burst([x, y + .3, z], 16, 4, .08, [.8, .9, .9, .6], .7, 9); sh.snd.thud(.6); bot.reset(safe, bot.yaw); feet.reset(); cam.snap = true; sh.toast('Suya düştün. Son tabladan devam.', 1.6); }
    for (const g of gears) if (!g.got && Math.hypot(g.p[0] - x, g.p[2] - z) < .85 && Math.abs(g.p[1] + .4 - y - .7) < 1.1) { g.got = true; sh.snd.coin(); sh.parts.burst([g.p[0], g.p[1] + .5, g.p[2]], 10, 3, .05, [1.3, .9, .3, .9]); }
    if (Math.hypot(x - flag[0], z - flag[2]) < 1.5) { done = .01; sh.snd.deliver(3); sh.parts.burst([flag[0], flag[1] + 2.5, flag[2]], 40, 5, .07, [1.3, .7, .3, 1], 1.2, 5); }
  },
  scene(dt) {
    const { p, q } = sh.app.pose(bot.prev, bot.p, bot.q), v = bot.speed(); cam.update(dt || 1e-4, { p, yaw: bot.yaw, speed: v }, world); walk += dt * v * 2.3; key += dt * (1.5 + v); squash *= Math.exp(-dt * 9);
    const k = Math.min(v / 5, 1), sw = Math.sin(walk) * .85 * k, up = bot.on ? 0 : 1, F = feet.update(dt, bot, { p, q }), bob = feet.bob, at = (l) => M.add(p, M.qrot(q, [l[0], l[1] * (1 - squash) + bob, l[2]])), L = [{ id: 'govde', mat: M.trs(at([0, 0, 0]), M.qmul(q, M.qaxis(X, -.12 * k))) , lod: 0 }];
    for (const s of [-1, 1]) L.push({ id: 'uzuv', mat: M.trs(at([s * .4, .92, 0]), M.qmul(q, M.qmul(M.qaxis(Z, s * (.18 + up * 1.5)), M.qaxis(X, -s * sw)))) });
    for (const f of F) L.push({ id: 'bacak', mat: f.leg, blob: false }, { id: 'ayak', mat: M.trs(f.foot, f.q) });
    L.push({ id: 'anahtar', blob: false, mat: M.trs(at([0, .76, .25]), M.qmul(q, M.qaxis(Z, key))) }); for (const m of movers) L.push({ id: 'asansor', mat: M.trs(m.p, [0, 0, 0, 1]), blob: false }); for (const g of gears) if (!g.got) L.push({ id: 'disli', mat: M.trs([g.p[0], g.p[1] + .1 + Math.sin(sh.app.time * 2.5 + g.p[0]) * .08, g.p[2]], M.qaxis(Y, sh.app.time * 2 + g.p[2]), 1.1), blob: false, glow: .7 });
    return { ...cam.scene(), heroP: p, dyn: L, marks: [{ p: [flag[0], world.top(flag[0], flag[2]) + .15, flag[2]], r: 1.3, c: [.5, 1.25, .2, .9] }] };
  },
  hud() { const n = gears.filter((g) => g.got).length; sh.card(`Çark ${n} / ${gears.length}`, falls ? `${falls} düşüş` : 'Hiç düşmedin'); sh.bar(n / gears.length); sh.center(time(t)); },
});
function finish() { const n = gears.filter((g) => g.got).length, s = 1 + (n === gears.length ? 1 : 0) + (t < 75 ? 1 : 0); sh.save.best = Math.min(sh.save.best || 1e9, t); sh.store(); sh.end({ title: 'Bayrağa ulaştın', stars: s, rows: [['Süre (75 sn altı yıldız)', time(t)], ['En iyi süre', time(sh.save.best)], ['Toplanan çark', `${n} / ${gears.length}`], ['Düşüş', falls]] }); }
sh.boot().then(() => sh.expose({ get bot() { return bot; }, get movers() { return movers; }, cam, get gears() { return gears; }, get flag() { return flag; } }));
