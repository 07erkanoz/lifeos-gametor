// Kalıcı ilerleme en son kontrol noktasına aittir. Harita veya şema
// değişirse yeni sürüme ait olmayan bir bulmacayı yükleme.
export function ilerleme(s) {
  const ks = s.X('K');
  return {
    surum: 1,
    kimlik: s.T.kayit,
    harita: s.T.harita.join('\n'),
    nokta: ks.indexOf(s.temas),
    gecilen: [...s.gecilen].map((q) => ks.indexOf(q)),
    zaman: s.zaman,
    olum: s.alinan.olum,
    alinan: s.atesler.map((a) => a.al),
    fisil: [...s.fisil],
    gorulen: [...s.gorulen],
    parcalar: s.durum.disari(),
  };
}

export function uygun(s, v) {
  const ks = s.X('K');
  return !!(
    v &&
    s.T.kayit &&
    v.surum === 1 &&
    v.kimlik === s.T.kayit &&
    v.harita === s.T.harita.join('\n') &&
    Number.isInteger(v.nokta) &&
    ks[v.nokta] &&
    Array.isArray(v.gecilen) &&
    v.gecilen.includes(v.nokta) &&
    v.gecilen.every((i) => Number.isInteger(i) && ks[i]) &&
    Number.isFinite(v.zaman) &&
    v.zaman >= 0 &&
    Number.isSafeInteger(v.olum) &&
    v.olum >= 0 &&
    Array.isArray(v.alinan) &&
    v.alinan.length === s.atesler.length &&
    v.alinan.every((x) => typeof x === 'boolean') &&
    [v.fisil, v.gorulen].every(
      (a) => Array.isArray(a) && a.every((x) => typeof x === 'string' || Number.isInteger(x)),
    ) &&
    s.durum.uygun(v.parcalar)
  );
}

export function devam(s, v) {
  if (!uygun(s, v)) return false;
  const ks = s.X('K'),
    q = ks[v.nokta];
  s.bastan();
  s.kontrol = { x: q.x, y: q.y - 0.5 };
  s.gecilen = new Set(v.gecilen.map((i) => ks[i]));
  s.zaman = v.zaman;
  s.fisil = new Set(v.fisil);
  s.gorulen = new Set(v.gorulen);
  s.atesler.forEach((a, i) => (a.al = v.alinan[i]));
  s.alinan = {
    olum: v.olum,
    f: 0,
    y: v.alinan.filter(Boolean).length,
    m: s.X('M').filter((_, i) => s.fisil.has('M' + i)).length,
  };
  s.durum.iceAl(v.parcalar);
  s.sonKayit = structuredClone(v);
  s.don();
  return true;
}
