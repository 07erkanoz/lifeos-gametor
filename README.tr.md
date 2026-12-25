# Yosun Postası

Fotoğraf gerçekliğinde maket dokulu, küçük bir kamyonla yük taşınan 3D mobil oyun. Kendi motorumuz LifeOS GameTor (`motor/`) ile çalışır: varlıklar Blender Python ile üretilir, ışık Cycles'ta pişirilir, oyun kendi WebGL2 işleyicisiyle gerçek zamanlı çizilir. Android paketi hafif bir WebView kabuğudur.

- 2 harita (Yosun Vadisi, Bakır Güz Geçidi), 14 teslimat görevi, çok duraklı turlar, 5 hava durumu, toplanabilir palamutlar, yıldız ve kayıt
- Kumanda: sol topuz direksiyon, sağda Gaz ve Fren (dururken basılı tutunca geri). Klavye: ok/WASD, R yola döndürür, P mola. Oyun kolu da çalışır.

```
npm install
npm run derle && npm run sun       # tarayıcıda oyna
npm test                           # fizik + görev + yol + dokunmatik testleri (~1 dk)
npm run apk                        # build/ altında imzalı APK
```

Ayrıntılar: [Mimari](docs/mimari.md) · [Varlık üretimi](docs/varlik-uretimi.md) · [Test ve performans](docs/test-ve-performans.md)

## LifeOS GameTor
Aynı motorla yapılmış örnekler: `ornekler/cinar` (ormanda hikâyeli macera), `ornekler/zemberek` (3B platform), `ornekler/fener-yolu` (2.5B platform), `ornekler/bocek-avi` (birinci şahıs), `ornekler/gulle` (fizik, açık çöl). Yeni oyun: `npx gametor yeni <klasör> "<ad>"`. Rehber ve yapay zekâ araçları: [motor/AGENTS.md](motor/AGENTS.md), MCP sunucusu `.mcp.json`.

Lisans: [MIT](LICENSE) · [English](README.md)

[Motor altyapısı, fizik ve doğrulama kaydı](motor/ALTYAPI.md)
