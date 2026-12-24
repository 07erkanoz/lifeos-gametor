// @AD@: buradan başla. Kabuk menüyü, ayarları, dokunmatik düzeni, havayı ve sesi kurar.
import { Shell, Character, OrbitCamera, M, time } from 'gametor';
const cam = new OrbitCamera(); let world, me, t, items;
const sh = new Shell({
  title: '@AD@', intro: 'Palamutları topla.', map: 'ilk', buttons: { jump: { label: 'Zıpla', keys: ['Space'], big: true } }, look: (x, y) => cam.look(x, y),
  setup(s) { world = s.world; me = new Character(world); this.start(); },
  start() { const p = sh.app.map.pads[0].p; me.reset([p[0], world.top(p[0], p[2]) + .1, p[2]]); cam.snap = true; t = 0; items = world.along([p, [0, 0, -4], p], { every: 6, max: 12 }).map((q) => ({ p: q })); },
  step(dt, i) { t += dt; const d = cam.dir(i.x, i.y); me.step({ ...d, jump: i.jump > .5 }, dt); for (const a of items) if (!a.got && M.len(M.sub(a.p, me.p)) < 1.3) { a.got = true; sh.snd.coin(); if (items.every((q) => q.got)) sh.end({ title: 'Hepsi toplandı', stars: 3, rows: [['Süre', time(t)]] }); } },
  scene(dt) { const { p, q } = sh.app.pose(me.prev, me.p, me.q); cam.update(dt || 1e-4, { p, yaw: me.yaw, speed: me.speed() }, world); return { ...cam.scene(), heroP: p, heroInv: M.inv(M.trs(p, q)), dyn: [{ id: 'oyuncu', mat: M.trs(p, q), lod: 0 }, ...items.filter((a) => !a.got).map((a) => ({ id: 'acorn', mat: M.trs([a.p[0], a.p[1] + .4, a.p[2]], M.qaxis([0, 1, 0], sh.app.time * 2)), glow: .6 }))] }; },
  hud() { const n = items.filter((a) => a.got).length; sh.card(`Palamut ${n} / ${items.length}`, ''); sh.bar(n / items.length); sh.center(time(t)); },
});
sh.boot();
