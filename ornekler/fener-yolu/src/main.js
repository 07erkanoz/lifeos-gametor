// Fener Yolu: 2.5B platform. Oyun tek hatta (z = 0) geçer, dünya 3B ışıkla çizilir. Hat kilidi: Character lane + Body lock 'plane' + SideCamera.
import { Shell, Character, Mover, SideCamera, Feet, Physics, M, time } from 'gametor';
const cam = new SideCamera({ dist: 15, up: 2.2, aim: 1.5, fov: .5, min: -25, max: 25 }), X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], YON = Math.PI / 2;
let world, bot, feet, fiz, mover, gears, foes, safe, falls, t, clock = 0, done, walk = 0, key = 0, spring, flag, yaw = -YON;
const yer = (x) => world.top(x, 0), sh = new Shell({
  title: 'Fener Yolu', intro: 'Sağa git: sandıkları it, tablalardan geç, böceklerin üstüne zıpla. Klavyede yön tuşları ve boşluk.', map: 'yol', menuYaw: .3, menuDist: 7, renderer: { box: [0, 0] }, buttons: { jump: { label: 'Zıpla', keys: ['Space', 'ArrowUp', 'KeyW'], big: true } },
  setup(s) {
    world = s.world; const P = s.app.map.props; flag = P.find((p) => p.id === 'bayrak').p; spring = P.find((p) => p.id === 'yay').p; bot = new Character(world, { r: .36, h: 1.5, speed: 5.4, jumps: 2, lane: 0 }); feet = new Feet(world); feet.onStep = (p, v) => v > 1 && sh.snd.thud(.05 + v * .008);
    fiz = new Physics({ world, every: 2 }).bind(); const tab = P.filter((p) => p.id === 'tabla').map((p) => p.p), y0 = tab[1][1]; mover = new Mover(world, { r: 1.3, h: .25, path: (T) => [Math.sin(T * .9) * 1.9, y0 + .1, 0] });
    gears = [...tab, ...[-25, -16.5, 14.5, 27].map((x) => [x, yer(x), 0])].map((p) => ({ p: [p[0], p[1] + .15, 0] })).concat([{ p: [0, y0 + 1.7, 0] }]); this.start();
  },
  start() {
    safe = [-30, yer(-30) + .05, 0]; bot.reset(safe, -YON); yaw = -YON; feet.reset(); cam.snap = true; fiz.clear(); let n = 0; for (const [x, k] of [[-23.4, 0], [-13.6, 0], [-13.6, 1]]) fiz.add({ id: 'kasa' + n++, size: [1, .74, 1], p: [x, yer(x) + .38 + k * .75, 0], mass: 16, friction: .5, lock: 'plane' });
    foes = [[-17.2, 1.5], [23.4, 1.7], [28, 1.4]].map(([x, a]) => ({ x0: x, a, x, y: yer(x), d: 1, ph: 0 })); for (const g of gears) g.got = false; t = falls = done = 0; sh.toast('Sağa ilerle. Havada bir kez daha zıplayabilirsin.', 3.5);
  },
  step(dt, i) {
    clock += dt; mover.step(clock, dt); fiz.step(dt); if (done) { done += dt; bot.step({}, dt); if (done > 1.3) bitir(); return; } t += dt; bot.step({ x: i.x, z: 0, jump: i.jump > .5 }, dt); if (Math.abs(i.x) > .1) yaw = -Math.sign(i.x) * YON;
    if (bot.jumped) sh.snd.tone(320, .14, .12, 'triangle', 0, 620); if (bot.landed > 4) sh.snd.thud(bot.landed * .03); const [x, y] = bot.p; if (bot.on && !bot.base?.vel && !bot.base?.body && bot.wade < .05) safe = bot.base ? [bot.base.x, bot.base.y1 + .05, 0] : [x, y + .05, 0];
    if (Math.abs(x - spring[0]) < .85 && y < spring[1] + .85 && y > spring[1] - .1 && bot.v[1] < 1) { bot.v[1] = 0; bot.impulse([0, 14.5, 0]); bot.nj = 1; sh.snd.tone(180, .35, .2, 'triangle', 0, 900); }
    for (const g of gears) if (!g.got && Math.abs(g.p[0] - x) < .8 && Math.abs(g.p[1] - y - .3) < 1.1) { g.got = true; sh.snd.coin(); sh.parts.burst([g.p[0], g.p[1] + .5, 0], 10, 3, .05, [1.3, .9, .3, .9]); }
    for (const f of foes) { if (f.dead) { f.dead += dt; continue; } f.x += f.d * 1.2 * dt; if (Math.abs(f.x - f.x0) > f.a) f.d = -Math.sign(f.x - f.x0); f.y = world.height(f.x, 0); f.ph += dt * 9; if (Math.abs(f.x - x) < .75 && y - f.y < .75 && y > f.y - .3) { if (bot.v[1] < -1) { f.dead = .01; bot.v[1] = 8.5; bot.nj = 1; sh.snd.thud(.7); sh.parts.burst([f.x, f.y + .4, 0], 18, 4, .06, [.5, .9, .3, .9]); } else dus('Böceğin üstüne zıpla.'); } }
    if (bot.wade > .35) { sh.parts.burst([x, y + .3, 0], 16, 4, .08, [.8, .9, .9, .6], .7, 9); dus('Suya düştün.'); } if (Math.abs(x - flag[0]) < 1.2) { done = .01; sh.snd.deliver(3); sh.parts.burst([flag[0], flag[1] + 2.5, flag[2]], 40, 5, .07, [1.3, .7, .3, 1], 1.2, 5); }
  },
  scene(dt) {
    const { p, q: q0 } = sh.app.pose(bot.prev, bot.p, bot.q), v = bot.speed(), q = q0; cam.update(dt || 1e-4, { p, vx: bot.v[0], on: bot.on }, world); walk += dt * v * 2.3; key += dt * (1.5 + v); const k = Math.min(v / 5, 1), sw = Math.sin(walk) * .85 * k, up = bot.on ? 0 : 1, F = feet.update(dt, bot, { p, q }), at = (l) => M.add(p, M.qrot(q, [l[0], l[1] + feet.bob, l[2]]));
    const L = [{ id: 'govde', mat: M.trs(at([0, 0, 0]), M.qmul(q, M.qaxis(X, -.12 * k))), lod: 0 }, { id: 'anahtar', blob: false, mat: M.trs(at([0, .76, .25]), M.qmul(q, M.qaxis(Z, key))) }, { id: 'asansor', mat: M.trs(mover.p, [0, 0, 0, 1]), blob: false }];
    for (const s of [-1, 1]) L.push({ id: 'uzuv', mat: M.trs(at([s * .4, .92, 0]), M.qmul(q, M.qmul(M.qaxis(Z, s * (.18 + up * 1.5)), M.qaxis(X, -s * sw)))) }); for (const f of F) L.push({ id: 'bacak', mat: f.leg, blob: false }, { id: 'ayak', mat: M.trs(f.foot, f.q) });
    for (const b of fiz.bodies) L.push({ id: 'kasa', mat: b.mat(sh.app, [0, -.37, 0], .62) }); for (const f of foes) { if (f.dead > .5) continue; const e = f.dead ? 1 - f.dead * 1.8 : 1, Q = M.qyaw(-f.d * YON); L.push({ id: 'bocek', mat: M.trs([f.x, f.y, 0], Q, e) }, { id: 'bacaklar', mat: M.trs([f.x, f.y, 0], M.qmul(Q, M.qaxis(Y, Math.sin(f.ph) * .18)), e), blob: false }); }
    for (const g of gears) if (!g.got) L.push({ id: 'disli', mat: M.trs([g.p[0], g.p[1] + .1 + Math.sin(sh.app.time * 2.5 + g.p[0]) * .08, 0], M.qaxis(Y, sh.app.time * 2 + g.p[0]), 1.1), blob: false, glow: .7 }); return { ...cam.scene(), heroP: p, shadowR: 11, dyn: L };
  },
  hud() { const n = gears.filter((g) => g.got).length; sh.card(`Çark ${n} / ${gears.length}`, falls ? `${falls} düşüş` : 'Hiç düşmedin'); sh.bar(n / gears.length); sh.center(time(t)); },
});
function dus(m) { falls++; sh.snd.thud(.6); bot.reset(safe, yaw); feet.reset(); cam.snap = true; sh.toast(m, 1.6); }
function bitir() { const n = gears.filter((g) => g.got).length; sh.save.best = Math.min(sh.save.best || 1e9, t); sh.store(); sh.end({ title: 'Yolun sonu', stars: 1 + (n === gears.length ? 1 : 0) + (t < 45 ? 1 : 0), rows: [['Süre (45 sn altı yıldız)', time(t)], ['En iyi süre', time(sh.save.best)], ['Toplanan çark', `${n} / ${gears.length}`], ['Düşüş', falls]] }); }
sh.boot().then(() => sh.expose({ get bot() { return bot; }, get mover() { return mover; }, get fiz() { return fiz; }, get foes() { return foes; }, cam }));
