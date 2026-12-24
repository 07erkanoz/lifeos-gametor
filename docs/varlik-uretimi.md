# Varlık üretimi

Araçlar: Blender 4.5 LTS (`motor/tools/blender`), astcenc ve etcpak (`motor/tools/`), Python 3 (numpy, Pillow), Node. Cycles yalnız CPU ile çalıştırıldı. Hiçbir hazır model ya da doku kullanılmadı.

1. `npx gametor varlik` – 33 varlık: yüksek poligon model → otomatik azaltma, UV, normal/albedo/ORM pişirme. Çıktı ve `.blend` dosyaları: `work/assets/`
2. `npx gametor zemin` – döşenebilir zemin ve yaprak dokuları
3. `npx gametor harita` – harita aşamaları: `terrain` (ışık haritası), `props` (nesne ışığı), `probes` (11 küp prob), `refs` (Cycles referans kareleri), `export`
4. `npx gametor paketle` – ASTC/ETC2/BC7/WebP dokular, meshoptimizer ile LOD + nicemleme + sıkıştırma. Çıktı: `public/assets/`

Haritanın Blender projesi: `build_map.py -- vadi refs --cam posta --save` → `work/maps/vadi/vadi.blend`.
Harita biçimi `blender/maps.py` içinde (yollar, duraklar, dere, köprü). Değişince 3 ve 4 yinelenir; `python3 motor/blender/world.py vadi` pişirmeden önce eğim ve köprü kotunu denetler.

Referans karşılaştırması: `node tests/compare.mjs` → `python3 motor/pipeline/compare.py vadi` → `work/cmp/`.

`motor/tools/`, `work/`, `public/` `.gitignore` içindedir; betiklerle yeniden üretilir. `.blend` dosyalarını saklamak istersen `work/` klasörünü yedekle.
