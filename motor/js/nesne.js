// Bileşen, bağlandığı sürece geçerli bir davranış kurar ve isteğe bağlı temizleme döndürür.
export class Nesne {
  #temizlik = new Map();
  #eylemler = new Map();
  constructor(id, veri, durum) {
    this.id = id;
    this.veri = veri;
    this.durum = durum;
  }
  tak(ad, kur) {
    if (this.#temizlik.has(ad)) throw new Error('Yinelenen bileşen: ' + ad);
    const temizle = kur(this);
    this.#temizlik.set(ad, temizle);
    return this;
  }
  cikar(ad) {
    this.#temizlik.get(ad)?.();
    this.#temizlik.delete(ad);
  }
  eylem(ad, fn) {
    if (this.#eylemler.has(ad)) throw new Error('Yinelenen eylem: ' + ad);
    this.#eylemler.set(ad, fn);
    return () => this.#eylemler.delete(ad);
  }
  var(ad) {
    return this.#eylemler.has(ad);
  }
  uygula(ad, ...args) {
    const fn = this.#eylemler.get(ad);
    if (!fn) throw new Error('Eksik eylem: ' + this.id + '.' + ad);
    return fn(...args);
  }
  bildir(ad) {
    this.durum.bildir(this.id + '.' + ad, this.veri);
  }
}

// Kurallar yalnızca açıkça kaydedilmiş eylemleri çağırır. Kod çalıştıran metin yok.
export function kurallariBagla(durum, nesneler, kurallar) {
  function bul(yol) {
    const [id, ad, ...fazla] = yol.split('.');
    const nesne = nesneler.get(id);
    if (!nesne || !ad || fazla.length) throw new Error('Geçersiz nesne yolu: ' + yol);
    return [nesne, ad];
  }
  const plan = kurallar.map(({ olay, hepsi = [], yap }) => {
    bul(olay);
    const kosullar = hepsi.map(bul);
    const eylemler = yap.map(([yol, ...args]) => {
      const [n, k] = bul(yol);
      if (!n.var(k)) throw new Error('Eksik eylem: ' + yol);
      return [n, k, args];
    });
    return [
      olay,
      () => {
        if (kosullar.every(([n, k]) => Object.hasOwn(n.veri, k) && n.veri[k]))
          for (const [n, k, args] of eylemler) n.uygula(k, ...args);
      },
    ];
  });
  const iptal = plan.map(([ad, fn]) => durum.dinle(ad, fn));
  return () => iptal.forEach((fn) => fn());
}
