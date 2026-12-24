// Otomatik sürücü tüm bölümü gerçek girdi yolu üzerinden oynar.  node tests/playthrough.mjs [harita] [hız] [görevler] [kare?]
import { open } from 'gametor/sina'; import fs from 'fs'; const [m = 'vadi', sp = '4', ms = '0,1,2,3,4,5,6,7', shot] = process.argv.slice(2);
const g = await open(`q=low&map=${m}&auto=1&nogov&m=${ms.split(',')[0]}`, { w: 640, h: 360 }); const R = []; fs.mkdirSync('work/shots', { recursive: true });
for (const i of ms.split(',').map(Number)) {
  await g.page.evaluate(([i, s]) => { window.__speed = s; window.__log = []; __g.startMission(i); }, [i, +sp]); let ok = false, t0 = Date.now(), tr = []; while (Date.now() - t0 < 75000) { await g.page.waitForTimeout(400); const s = await g.page.evaluate(() => ({ st: __g.state, l: window.__log[0], p: __g.truck.p.map((v) => +v.toFixed(1)), v: +__g.truck.speed().toFixed(1), h: __g.mis && [__g.mis.phase, +__g.mis.hp.toFixed(2), +(__g.mis.dist || 0).toFixed(1), +__g.mis.t.toFixed(1)], up: +__g.truck.up()[1].toFixed(2) })); tr.push(JSON.stringify([s.p, s.v, s.up, s.h])); if (s.l) { ok = s.l; break; } }
  R.push(ok); console.log(m, i, ok ? JSON.stringify(ok) : 'BAŞARISIZ\n' + tr.slice(-3).join('\n')); }
console.log('hatalar:', g.errs.filter((e) => !/404/.test(e)).slice(0, 3)); await g.close(); process.exit(R.every(Boolean) ? 0 : 1);
