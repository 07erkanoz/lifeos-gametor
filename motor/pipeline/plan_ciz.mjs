// Şehir ağının kuş bakışı çizimi (SVG): üç boyutlu üretimden önce planı gözle denetlemek için
export function planSvg(ag, { arac = [], yayalar = [], px = 1400 } = {}) {
  const N = ag.kavsak.flatMap((k) => k.disKose.flat()), xs = N.map((p) => p[0]), zs = N.map((p) => p[1]), m = 14, x0 = Math.min(...xs) - m, z0 = Math.min(...zs) - m, w = Math.max(...xs) + m - x0, h = Math.max(...zs) + m - z0;
  const yol = (P, kapa) => 'M' + P.map((p) => `${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join('L') + (kapa ? 'Z' : ''), o = [], c = (d, s) => o.push(`<path d="${d}" ${s}/>`);
  o.push(`<rect x="${x0}" y="${z0}" width="${w}" height="${h}" fill="#6f7f58"/>`);
  for (const a of ag.ada) c(yol(a.P, 1), 'fill="#8d9a72"'); for (const y of ag.yol) c(yol(y.P), `fill="none" stroke="#c9c5bb" stroke-width="${2 * (y.w + y.k)}"`); for (const k of ag.kavsak) c(yol(k.disKose.flat(), 1), 'fill="#c9c5bb"');
  for (const y of ag.yol) c(yol(y.P), `fill="none" stroke="#3c3e42" stroke-width="${2 * y.w}"`); for (const k of ag.kavsak) c(yol(k.cokgen, 1), 'fill="#44464b"');
  for (const a of ag.arsa || []) c(yol(a.K, 1), `fill="hsl(${a.tohum % 40 + 10} 30% ${55 + a.tohum % 15}%)" stroke="#333" stroke-width=".25"`);
  for (const s of ag.serit) c(yol(s.P), `fill="none" stroke="${s.tur === 'yol' ? '#f4e9b0' : { sol: '#ff9d5c', sag: '#7fd0ff', duz: '#9be27f', geri: '#e07fe0' }[s.donus]}" stroke-width=".22" opacity=".8"`);
  for (const e of ag.yaya) c(yol(e.P), `fill="none" stroke="${e.tur === 'gecit' ? '#fff' : '#4a7bd0'}" stroke-width="${e.tur === 'gecit' ? 1.6 : .3}" ${e.tur === 'gecit' ? 'stroke-dasharray=".5 .5"' : ''}`);
  for (const p of ag.park) o.push(`<rect x="${p.p[0] - 1}" y="${p.p[2] - 2.4}" width="2" height="4.8" transform="rotate(${-p.yaw * 57.3} ${p.p[0]} ${p.p[2]})" fill="none" stroke="#fff" stroke-width=".15"/>`);
  for (const a of arac) o.push(`<rect x="${a.x - .95}" y="${a.z - 2.2}" width="1.9" height="4.4" rx=".5" transform="rotate(${-a.yaw * 57.3} ${a.x} ${a.z})" fill="${a.renk || '#d33'}"/>`); for (const p of yayalar) o.push(`<circle cx="${p.x}" cy="${p.z}" r=".45" fill="${p.renk || '#224'}"/>`);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${px}" height="${Math.round(px * h / w)}" viewBox="${x0} ${z0} ${w} ${h}">${o.join('')}</svg>`;
}
