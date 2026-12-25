// Çınar: Yeşil Vadi. Mario tarzı platform oyunu. Bu dosya yalnız hikâye ve tariftir; oyunu motor yürütür (gametor › maceraOyunu). Bölüm düzeni: bolum.json
import { maceraOyunu } from 'gametor';
import bolum from './bolum.json';

maceraOyunu({
  ad: 'Çınar',
  giris: 'Yeşil Vadi’nin ışığı söndü. Üç ışık tohumunu bul, Ulu Meşe’yi yeniden uyandır.',
  harita: 'vadi',
  bolum,
  oyuncu: { kisi: 'cinar', stil: 'erkek' },
  hikaye: {
    giris: [
      { x: 56, y: 5.2, uzak: 20, metin: 'Yeşil Vadi’yi her gece Ulu Meşe’nin ışığı aydınlatırdı.' },
      { x: 16, y: 2.6, uzak: 17, metin: 'Dün geceki fırtına o ışığı söndürdü. Üç ışık tohumu vadiye savruldu.' },
      { x: -13, y: 4.4, uzak: 13, metin: 'Tohumlar geri dönmezse orman da yavaş yavaş uykuya dalacaktı.' },
      { x: -60.5, y: 1.5, uzak: 7.5, metin: 'Çınar, dedesinin eski çantasını sırtladı. “Ben bulurum,” dedi. “Yolu biliyorum.”' },
    ],
    yol: [
      [-53.5, 'Yerde gezenlerin sırtına zıpla, dikenli kirpi hariç. Parlayan kutulara alttan vur.'],
      [-34.8, 'Dedesi derdi ki: “Dere, acele edeni ıslatır.”'],
      [-24, 'İri mantarlar Çınar’ı ağaçların arasına fırlatabilirdi.'],
      [-15.8, 'Kirpinin dikenlerine basılmaz. Üstünden atla.'],
      [3, 'Göletin eski iskelesi çürümüştü. Tahtalar uzun süre dayanmazdı.'],
      [49.6, 'Ulu Meşe göründü. Çınar’ın kalbi hızlandı.'],
    ],
    tohum: ['İlk tohum avucunda ısındı. Uzakta bir kuş ötmeye başladı.', 'İkinci tohum da parladı. Suyun rengi açıldı.', 'Üçüncü tohum! Artık Ulu Meşe’ye gitme zamanı.'],
    son: ['Üç tohum birden havalandı, eski gövdeye doğru süzüldü.', 'Ulu Meşe derin bir nefes aldı. Işık dallara, oradan bütün vadiye yayıldı.', 'O gece orman hiç uyumadı. Çınar da öyle.'],
    sonEksik: ['Çınar bulduğu ışığı Ulu Meşe’ye bıraktı. Kovuk hafifçe aydınlandı.', 'Ama kayıp tohumlar hâlâ vadide bir yerde parlıyordu.'],
  },
  ipuclari: { buyu: 'Çınar büyüdü! Artık tahta kasaları kırabilir, bir darbeye dayanır.', fener: 'Fener yandı. Düşersen buradan devam edersin.' },
});
