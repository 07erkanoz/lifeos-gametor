// Oyun mantığı ve çizici aynı koni tanımını kullanır. Engel testi dünyadan gelir.
export function konide({ p, yon, r, koni }, hedef, acik) {
  const x = hedef[0] - p[0],
    y = hedef[1] - p[1],
    z = hedef[2] - p[2];
  const d = Math.hypot(x, y, z);
  if (d > r) return false;
  if (koni != null && d > 0) {
    const l = Math.hypot(...yon);
    if (!l || x * yon[0] + y * yon[1] + z * yon[2] < Math.cos(koni) * d * l) return false;
  }
  return !acik || acik(p, hedef);
}
export function duyulur(p, kaynak, menzil, dikey = 1) {
  return Math.hypot(kaynak[0] - p[0], (kaynak[1] - p[1]) * dikey, kaynak[2] - p[2]) <= menzil;
}
