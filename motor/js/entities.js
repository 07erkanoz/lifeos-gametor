// Küçük varlık sistemi: düşman, mermi, toplanabilir... Varlık: {p, r?, h?, step(dt, e), draw(e) -> dyn listesi, dead}
export class Entities {
  constructor() { this.l = []; } add(e) { this.l.push(e); return e; } clear() { this.l.length = 0; } of(kind) { return this.l.filter((e) => e.kind === kind && !e.dead); }
  step(dt) { for (const e of [...this.l]) if (!e.dead) e.step?.(dt, e); this.l = this.l.filter((e) => !e.dead); }
  near(p, r, kind) { return this.l.filter((e) => !e.dead && (!kind || e.kind === kind) && Math.hypot(e.p[0] - p[0], e.p[2] - p[2]) < r + (e.r || 0) && Math.abs(e.p[1] - p[1]) < r + (e.h || 1)); }
  dyn() { return this.l.flatMap((e) => (e.draw ? e.draw(e) : [])); }
}
