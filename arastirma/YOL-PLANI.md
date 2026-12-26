# GameTor yol planı (2026-12-25)
Dört araştırma raporunun ortak sonucu. Sıra: kullanıcıya en çok kazandıran önce.

## Çalışıyor
- Kural tabanlı şehir: yol, kavşak, ışık, kaldırım, arsa, bina, dükkân, park, lamba (`sehirag.js`, `sehir3b.js`)
- Hareketli güneş, gece, bulut, yağmur, fırtına, sis; ıslak yol yansıması, farlar (`gok.js`, `sehirciz.js`)
- Trafik ve yayalar; araca binme, sürme, çarpma, kaçışma (`trafik.js`, `sokak.js`)
- 9 sivil, 5 araç modeli; sentez şehir sesi (`hazir_karakter.py`, `hazir_arac.py`, `sehirses.js`)

## Sırada
1. **Telefonda ölçüm.** Hedef orta telefonda 30 fps. Ölçmeden yeni görsel yük eklenmez.
2. **Yerleşim denetimi ve fiilleri.** Havada duran, gömülü, iç içe, ulaşılamayan nesneleri bulan denetim; `yere_oturt`, `yasla`, `ustune_koy`.
3. **Çok açılı kare yaprağı ve görsel gerileme sınaması.** Yapay zekâ yaptığını görsün, bozulan kare yakalansın.
4. **Şehir aracı ve şablon.** `gametor yeni --tur sehir`, `gametor_sehir` MCP aracı.
5. **Su:** deniz, göl, nehir; ardından yağmurun çatı altına girmemesi.
6. **Canlılar:** kuş, böcek, kedi, köpek.
7. **Oynanış:** şehirde silah, polis, görev; girilebilen mekân.
8. **Kalabalık:** uzak yayalar için kemik dokusu, daha çok sivil.
9. **Konuşma sesi:** `gametor ses`. Paket kurulumu ve ses seçimi kullanıcı onayı bekliyor.
10. **Stüdyo:** telefonda parmakla oyun içi düzenleme.

## Yapılmayacak
WebGPU'ya geçiş, telefonda ölçmeden fizik çözücüsünü değiştirmek, GPL/AGPL ya da lisansı belirsiz varlık.
