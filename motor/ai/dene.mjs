// Ekransız oynatıcı: gerçek oyunu tarayıcıda açar, senaryoyu uygular, ölçüm ve kare döndürür.
// senaryo: {w, h, dokunmatik, kalite, hiz, adimlar: [...]}; adımlar AGENTS.md "Deneme" bölümünde
import fs from 'fs'; import path from 'path';
export const KANCA = `(() => { const G = window.__g, sh = G?.sh; return { durum: G?.state, menu: sh ? undefined : 'Shell yok' }; })()`;
export async function dene(P, { w = 960, h = 540, dokunmatik = false, kalite = 'mid', hiz = 1, adimlar = [], azami = 90 } = {}) {
  const eski = process.cwd(); process.chdir(P); if (!fs.existsSync('public/assets/formats.json')) { process.chdir(eski); return { hatalar: ['public/assets yok: önce gametor uret'], adimlar: [], kareler: [] }; } const { open } = await import('../test/lib.mjs'), R = { adimlar: [], kareler: [], hatalar: [] }, t0 = Date.now(); let g; fs.mkdirSync('work/dene', { recursive: true });
  try {
    g = await open('nogov&q=' + kalite, { w, h, mobile: dokunmatik }); const p = g.page; await p.waitForTimeout(400); await p.evaluate((k) => { window.__speed = k; }, hiz); let n = 0; const kare = async (ad) => { const f = path.resolve(`work/dene/${ad}.png`); await p.screenshot({ path: f }); R.kareler.push(f); return f; };
    for (const a of adimlar) {
      if (Date.now() - t0 > azami * 1000) { R.hatalar.push(`süre doldu (${azami} sn); kalan adımlar koşulmadı`); break; } const o = { adim: n++ };
      if (a.oyna) await p.evaluate(() => (window.__g.sh ? window.__g.sh.play(true) : document.querySelector('#go')?.click())); if (a.dokun) { const b = await g.box(a.dokun); dokunmatik ? await p.touchscreen.tap(b.x, b.y) : await p.mouse.click(b.x, b.y); }
      if (a.girdi || a.bak) await p.evaluate(({ i, b }) => { const s = window.__g.sh; if (!s) throw new Error('girdi yalnız Shell oyunlarında; tus kullan'); s.auto = i ? () => ({ x: 0, y: 0, a: 0, b: 0, ...i }) : s.auto; if (b) s.o.look?.(...b); }, { i: a.girdi, b: a.bak }); for (const k of a.tus || []) await p.keyboard.down(k);
      if (a.kur) o.kur = await p.evaluate(a.kur); // sahneyi hazırlayan JS ifadesi
      if (a.bekle || a.sure) await p.waitForTimeout((a.bekle || a.sure) * 1000); if (a.olunca) { const L = Date.now() + (a.enfazla || 20) * 1000; let v = false; while (Date.now() < L && !(v = await p.evaluate(a.olunca))) await p.waitForTimeout(60); o.oldu = !!v; if (!v) R.hatalar.push(`adım ${o.adim}: "${a.olunca}" ${a.enfazla || 20} sn içinde gerçekleşmedi`); }
      for (const k of a.tus || []) await p.keyboard.up(k); if (a.birak) await p.evaluate(() => { if (window.__g.sh) window.__g.sh.auto = null; }); if (a.vitrin !== undefined) { const v = typeof a.vitrin === 'string' ? { id: a.vitrin } : a.vitrin, var_ = await p.evaluate((v) => { const s = window.__g.sh; document.querySelector('#menu').style.visibility = 'hidden'; s.vitrin = v; return !v || !!window.__g.rd.models.meshes[v.id]; }, v); if (!var_) R.hatalar.push(`vitrin: "${v.id}" modeli yok`); await p.waitForTimeout(250); }
      if (a.olc) { try { o.deger = await p.evaluate(a.olc); } catch (e) { R.hatalar.push(`adım ${o.adim}: olc hatası: ${String(e.message).split('\n')[0]}`); } } if (a.bekle_deger !== undefined && JSON.stringify(o.deger) !== JSON.stringify(a.bekle_deger)) R.hatalar.push(`adım ${o.adim}: beklenen ${JSON.stringify(a.bekle_deger)}, gelen ${JSON.stringify(o.deger)}`); if (a.kare) o.kare = await kare(a.kare); o.durum = await p.evaluate('window.__g?.state'); R.adimlar.push(o);
    }
    R.rapor = await p.evaluate(() => window.__g?.report?.()); R.hatalar.push(...g.errs.filter((x) => !/404/.test(x)));
  } catch (e) { R.hatalar.push(String(e.message).slice(0, 500)); if (g) R.hatalar.push(...g.errs); } finally { await g?.close(); process.chdir(eski); } R.sure = +((Date.now() - t0) / 1000).toFixed(1); return R;
}
