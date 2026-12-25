// Oyunun tamamı bu tariftir; hareketi, ışığı, gölgeyi, kamerayı ve menüyü motor yürütür (motor/AGENTS.md › Hazır platform oyunu).
import { platformOyunu } from 'gametor'; import { HARITA } from './harita.js';
platformOyunu({
  ad: '@AD@', giris: 'Karanlıkta yolunu bul.', harita: HARITA, tema: 'magara', su: 3, // tema: 'magara' | 'sarnic' | kendi işlevin
  oyuncu: { kisi: 'kahraman', siluet: 1, takilar: [{ tur: 'serit', kemik: 'neck', don: 'spine_03', yer: [.03, -.01, .09], boy: .6, en: .1, renk: [.02, .10, .16] }, { tur: 'fener', id: 'kavanoz', isik: { renk: [1, .47, .13], guc: 4, r: 10 } }] },
  bekci: { kisi: 'bekci', siluet: .94, takilar: [{ tur: 'asa', id: 'asa', uc: [0, .825, -.27], asili: 'fener', isik: { renk: [1, .75, .35], guc: 30, r: 12.5 } }], renkler: { sakin: [1, .75, .35] } },
  sozler: { 1: [null, 'Işık seni bulursa saklanacak yer kalmaz.'] }, hatiralar: [[null, 'Birisi buradan daha önce geçmiş.']],
});
