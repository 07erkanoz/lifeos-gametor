// Yükler, hava durumları ve görevler
export const CARGO = {
  c_letters: { name: 'Mektup destesi', kg: 60, n: 1, frag: .5 }, c_basket: { name: 'Palamut sepeti', kg: 420, n: 2, frag: .8 }, c_honey: { name: 'Bal kavanozu', kg: 300, n: 2, frag: 1.3 },
  c_spool: { name: 'İplik makarası', kg: 160, n: 3, frag: .5 }, c_cup: { name: 'Porselen fincan', kg: 90, n: 1, frag: 2.6 }, rock3: { name: 'Dere taşı', kg: 780, n: 1, frag: .2, s: .36 },
};
export { WEATHER } from 'gametor/hava'; // motorun hazır havaları yeterli
const m = (from, to, cargo, w, t, text, via) => ({ from, to, cargo, w, t, text, via }); // via: ara duraklar
// t: üç yıldız için saniye
export const MAPS = {
  vadi: { title: 'Yosun Vadisi', sub: '1. Bölüm', missions: [
    m('post', 'boot', 'c_letters', 'gunes', 25, 'İlk iş günü! Tamirci Usta’nın mektuplarını çizmeye götür.'),
    m('boot', 'teapot', 'c_spool', 'gunes', 65, 'Üç makara iplik: önce değirmene, sonra sığ geçitten Çaydanlık Ev’e.', ['mill']),
    m('teapot', 'bakery', 'c_basket', 'bulut', 110, 'Palamut sepetleri üç adrese gidecek. Sepetler ağır, virajlarda yana yatarsın.', ['post', 'boot']),
    m('bakery', 'mill', 'c_honey', 'aksam', 25, 'Ballı ekmeğin balı değirmende karılacak. Kavanozlara dikkat.'),
    m('mill', 'lantern', 'rock3', 'gunes', 100, 'Fenerin temeli çatlamış. Bu taş neredeyse kamyon kadar ağır; tepe yolunda gazı kesme.'),
    m('lantern', 'bakery', 'c_cup', 'sis', 70, 'Tek bir fincan. Siste inerken yumuşak sür, çarparsan çatlar.'),
    m('bakery', 'post', 'c_letters', 'yagmur', 65, 'Yağmurda posta turu. Yosun kaygandır; yoldan ayrılma, frene erken bas.', ['teapot', 'boot']),
    m('post', 'mill', 'c_basket', 'aksam', 205, 'Günün son turu, üç durak. Farlar açık, değirmenci seni bekliyor.', ['bakery', 'lantern'])] },
  gecit: { title: 'Bakır Güz Geçidi', sub: '2. Bölüm', missions: [
    m('post', 'teapot', 'c_letters', 'gunes', 80, 'Yeni vadi, yeni adresler. Üç duraklı ilk posta turu.', ['mill', 'boot']),
    m('teapot', 'boot', 'c_cup', 'bulut', 35, 'Fincan takımının eksik parçası. Yapraklar kaygan, sakin ol.'),
    m('boot', 'bakery', 'c_honey', 'gunes', 90, 'Kavanozların biri değirmene, kalanı kuzey yokuşundan Mantar Fırın’a.', ['mill']),
    m('bakery', 'lantern', 'rock3', 'sis', 90, 'Dağ fenerine temel taşı. Sarmal yol dar, uçurum yakın.'),
    m('lantern', 'mill', 'c_spool', 'yagmur', 85, 'Fırtına geliyor; iplikler ıslanmadan üç adrese dağıt.', ['boot', 'teapot']),
    m('mill', 'post', 'c_basket', 'aksam', 215, 'Güzün son teslimat turu, dört durak. Yavaş git, manzara güzel.', ['bakery', 'lantern', 'teapot'])] },
};
