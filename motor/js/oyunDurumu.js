// Bir oturuma ait olaylar ve geri alınabilen bileşenler. DOM, saat ve depolama bağımsız.
export class OyunDurumu {
  #dinleyen = new Map();
  #parcalar = new Map();
  #kayit;

  dinle(ad, fn) {
    if (!this.#dinleyen.has(ad)) this.#dinleyen.set(ad, new Set());
    const grup = this.#dinleyen.get(ad);
    grup.add(fn);
    return () => grup.delete(fn);
  }

  bildir(ad, veri) {
    const grup = this.#dinleyen.get(ad);
    if (grup) for (const fn of [...grup]) fn(veri);
  }

  // Tüm bileşenler ilk kontrol noktasından önce bağlanır.
  bagla(id, oku, uygula, dogrula) {
    if (!id || this.#parcalar.has(id)) throw new Error('Geçersiz veya yinelenen bileşen: ' + id);
    if (this.#kayit) throw new Error('Kayıttan sonra bileşen eklenemez: ' + id);
    this.#parcalar.set(id, { oku, uygula, dogrula });
  }

  sakla() {
    const yeni = new Map();
    for (const [id, p] of this.#parcalar) yeni.set(id, p.oku());
    this.#kayit = structuredClone(yeni);
  }

  disari() {
    return this.#kayit && structuredClone(Object.fromEntries(this.#kayit));
  }

  uygun(v) {
    if (!v || typeof v !== 'object' || Array.isArray(v) || Object.keys(v).length !== this.#parcalar.size)
      return false;
    for (const [id, p] of this.#parcalar) if (!Object.hasOwn(v, id) || !p.dogrula?.(v[id])) return false;
    return true;
  }

  iceAl(v) {
    if (!this.uygun(v)) throw new Error('Geçersiz bileşen kaydı');
    this.#kayit = new Map([...this.#parcalar.keys()].map((id) => [id, structuredClone(v[id])]));
  }

  geriAl() {
    if (!this.#kayit) return false;
    for (const [id, veri] of structuredClone(this.#kayit)) this.#parcalar.get(id).uygula(veri);
    return true;
  }
}
