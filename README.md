# LifeOS GameTor

[Türkçe](README.tr.md)

**A small 3D game engine that bakes photo-real miniature worlds in Blender and plays them on phones, in the browser and on the desktop. Built so an AI agent can make games with it.**

![Yosun Postası, a truck delivery game made with GameTor](docs/img/yosun.jpg)

GameTor is not a wrapper around Unity, Unreal or Godot. The renderer, physics, input, audio and asset pipeline are its own code: Blender Python builds the models and maps, Cycles bakes the light, and a WebGL2 runtime draws it in real time.

## Games made with it

| | |
|---|---|
| ![Nitro](docs/img/nitro.jpg) **Nitro**: arcade street racing. Drift, nitro, ramps, three rivals, civilian traffic, cars that dent and scratch. | ![Nitro jump](docs/img/nitro-ucus.jpg) Ramps throw the car 40 to 70 m. Press drift in the air for a full spin. |
| ![Çınar](docs/img/cinar.jpg) **Çınar**: side-scrolling forest adventure told with story cards. Question crates, seven kinds of enemies, checkpoints. One recipe file and one level file. | ![Lokma](docs/img/lokma.jpg) **Lokma**: a hungry shark that never gets full. Living sea with reefs, a wreck, fish schools, swimmers and a beach. One recipe file. |
| ![Zemberek](docs/img/zemberek.jpg) **Zemberek**: 3D platformer. Moving platforms, double jump, springs. | ![Fener Yolu](docs/img/fener-yolu.jpg) **Fener Yolu**: 2.5D side-scroller. Plays on one line, drawn in full 3D. |
| ![Böcek Avı](docs/img/bocek-avi.jpg) **Böcek Avı**: first-person shooter. Waves of wind-up bugs, crates you can knock over. | ![Gülle](docs/img/gulle.jpg) **Gülle**: physics demolition in an open desert. Hinges, ropes, stacks. |
| ![Şehir](docs/img/sehir.jpg) **Şehir**: open-world city built from a plan at start-up. Traffic, pedestrians, weather, day and night. | ![Karakol](docs/img/karakol.jpg) **Karakol**: first-person shooter with skinned soldiers and scanned weapons. |

The picture at the top is **Yosun Postası**, a truck delivery game with suspension, shifting cargo, 14 missions and changing weather. It lives in the root of this repo. All pictures are screenshots of the running games.

## What is in the engine

- **Rendering:** baked lightmaps and light probes with one dynamic sun and headlight, contact shadows, planar water reflections, instanced foliage with LOD, depth of field, bloom, ACES. ASTC on phones, BC7 on desktop, WebP as fallback.
- **Physics:** rigid bodies (box, sphere, capsule, cylinder, convex hull, compound), ball / hinge / fixed / spring / rope joints with motors and breaking, triggers, buoyancy, explosions, raycasts. Fixed 120 Hz step, repeatable results.
- **Characters and vehicles:** walking character, moving platforms, planted feet that do not slide, four-wheel vehicle with suspension.
- **Indoor levels from text:** a level drawn as ASCII rows becomes geometry, collision and light in about a quarter of a second, with no baking. Up to 16 live lights with soft shadows, visible light beams and water reflections (`Bolum`, `SahneCizici`).
- **2.5D platforming kit:** running, ledge grabbing, chains, rolling, crates, patrolling guards, cloth strips and a framing side camera (`Platformcu`, `Bekci`, `SahneKamera`).
- **Living sea:** a cut-away ocean seen above and below the surface at once. Light that fades with depth, caustics, sun shafts, foam, shore waves, swaying kelp, bubbles and splashes (`Deniz`, `DenizCizici`). Swimming, buoyancy, breaching and fish schools have their own physics (`Yuzucu`, `Suru`), and swimmers float, paddle and flee (`Yuzen`). Comes with build scripts for 72 sea models, from clownfish to a sunken ship.
- **Arcade racing kit:** drift and nitro car with driving assist, jumps and air spins, rivals that catch up or wait, laps, countdown and standings, civilian traffic that gets knocked out of its lane, near-miss rewards, spectators and lit barriers (`YarisAraci`, `Yaris`, `seyirci`, `pistBariyeri`, `rampaCiz`).
- **Car damage without extra modelling:** panels bend where they were hit, paint scrapes off, glass cracks and lamps go out, on any car (`AracHasari`).
- **Wet streets and paint:** real-time planar mirror on wet roads, a live reflection cube for car paint, rain, spray, tyre marks, speed blur and colour grading.
- **Ready-made games from one recipe:** describe the level, creatures and goals; the engine runs the rest: `platformOyunu` (2.5D stealth platformer), `maceraOyunu` (story adventure), `oburOyunu` (hungry shark).
- **Cameras:** chase, orbit, first person, side view (2.5D).
- **World building:** terrain, dunes, rivers, ponds, roads, scattered plants and props, tabletop diorama or open sky.
- **Bring your own models:** `gametor al` imports glb, obj, fbx, stl, ply and blend, scales them, reduces the triangles and re-bakes the textures.
- **Game shell:** menu, settings, touch controls, keyboard, mouse, gamepad, saves and sound, ready to use. Touch can be a fixed stick with buttons, or steer with one thumb and use the other half of the screen as a single button.

## Install

You need Linux, Node.js 20+, Python 3 with `numpy` and `Pillow`, `curl`, `git` and `cmake`. No GPU is needed for baking.

```bash
git clone https://github.com/07erkanoz/lifeos-gametor.git
cd lifeos-gametor
npm install
bash motor/bin/araclar.sh blender astc etcpak   # Blender 4.5 LTS and texture compressors, into motor/tools
```

Baked assets are not stored in git. Bake one of the examples and play it:

```bash
cd ornekler/gulle
npx gametor uret      # models, map, light, textures
npx gametor sun       # opens a local server, prints the address
```

The first bake is the slow part, because all shared plants, rocks and ground textures are made from scratch. On our 8-thread test machine a new project took about 11 minutes in draft quality (`--taslak`); later bakes only redo what changed.

## Make your own game

```bash
npx gametor yeni my-game "My Game"
cd my-game && npm install
npx gametor uret && npx gametor sun
```

You edit three files: `src/main.js` (rules), `blender/assets.py` (models), `blender/maps.py` (world). A whole game loop looks like this:

```js
import { Shell, Character, SideCamera, M } from 'gametor';
const cam = new SideCamera(); let me;
const sh = new Shell({
  title: 'My Game', map: 'ilk', buttons: { jump: { label: 'Jump', keys: ['Space'], big: true } },
  setup(s) { me = new Character(s.world, { lane: 0, jumps: 2 }); this.start(); },
  start() { me.reset([0, sh.world.top(0, 0), 0]); cam.snap = true; },
  step(dt, i) { me.step({ x: i.x, z: 0, jump: i.jump > .5 }, dt); },
  scene(dt) { const { p, q } = sh.app.pose(me.prev, me.p, me.q); cam.update(dt || 1e-4, { p, vx: me.v[0], on: me.on }, sh.world); return { ...cam.scene(), heroP: p, dyn: [{ id: 'oyuncu', mat: M.trs(p, q) }] }; },
});
sh.boot();
```

### A sea game

![Lokma at the surface](docs/img/lokma-yuzey.jpg)
![Lokma in the reef](docs/img/lokma-resif.jpg)

`oburOyunu` runs a whole hungry-shark game from one recipe: sea floor, plants, creatures, missions. No map to bake; you only bake the sea models (`gametor varlik`). [`ornekler/lokma/src/main.js`](ornekler/lokma/src/main.js) is the full example.

```js
import { oburOyunu } from 'gametor';
oburOyunu({
  ad: 'Reef', giris: 'Swim, eat, grow.',
  deniz: { x0: -120, x1: 120, tohum: 4, taban: [[-140, 5], [-110, 0], [-80, -8], [0, -18], [120, -14]],
    serpme: [{ id: 'mercan_dal', adet: 200, x: [-90, 60], z: [-34, -1.2], boy: [.7, 1.6] }], esya: [] },
  kural: { baslangic: [-70, -4], canlilar: [{ tur: 'hamsi', adet: 300, grup: 60, x: [-90, 100], y: [-10, -2] }] },
});
```

### A racing game

![Nitro at night in the rain](docs/img/nitro-gece.jpg)

Draw a closed line, and the engine turns it into a city street with barriers, corner arrows, ramps, rivals and traffic. The parts, shown without drawing and input:

```js
const Y = track();                                    // [[x, z], ...] closed centre line
const race = new Yaris(world, Y, { tur: 3, rakip: [{ ad: 'Kaya', guc: .03, boya: [.6, .05, .03] }], trafik: 8 });
const car = new YarisAraci(world), damage = new AracHasari({ ...YARIS });
race.basla(car);                                      // grid and countdown
race.adim(dt, { x, gaz: 1, fren, drift, nitro });     // 120 Hz: player, rivals, traffic, laps
race.sira();                                          // your position
for (const e of car.olay.splice(0)) if (e.tur === 'carp') damage.vur(car, e);   // dent where it hit
```

[`ornekler/nitro`](ornekler/nitro) is the full example: `src/pist.js` is the track, `src/main.js` the game. Add `?gece` to the address for the rainy night version above.

| Command | What it does |
|---|---|
| `gametor yeni` | new game from the template |
| `gametor denetle` | check config, maps, models and code before baking |
| `gametor al` | import a ready-made model |
| `gametor uret` | bake everything (`varlik` models, `harita` maps, `paketle` textures and meshes) |
| `gametor derle` / `sun` | bundle the code / serve it locally |
| `gametor dene` | play a scripted scenario, measure, take screenshots |
| `gametor apk` | signed Android package (needs JDK 21 and the Android SDK) |
| `gametor masaustu` | Linux or Windows package (Electron) |

Commands and code comments are in Turkish.

## For AI agents

The repo ships an MCP server (`.mcp.json`), so Claude Code and other MCP clients can use the engine directly. An agent can create a project, read the API, check it, bake, import models, simulate physics without drawing, play the game with scripted input and look at the resulting frames. Start with [`motor/AGENTS.md`](motor/AGENTS.md); types are in [`motor/index.d.ts`](motor/index.d.ts).

## Which kinds of games

| Works today | Needs more engine work |
|---|---|
| Platform (3D and 2.5D), first person, driving and racing, physics puzzles, collecting and casual games. Night, fog and a flashlight are there for horror | Seamless large open worlds (no streaming yet, a map is about 100 to 150 m) |
| Open-air maps: forest, desert, snow, paved ground; sea and underwater worlds | Walk-through 3D interiors with several floors (indoor levels are side-view for now) |
| Skinned characters on a shared 52-bone skeleton: walk, run and idle generated from human gait data for each body, a clip library, foot IK, ragdoll | Online multiplayer and player-built worlds |

## Status

Version 0.2, early. Measured at 60 FPS on one high-end phone (Adreno 840); mid-range and low-end phones have not been measured. That figure is from before Nitro got rivals, traffic and spectators; the current version has not been measured on a phone, and its trees show without leaves on that phone. The Windows package has only been opened under Wine, where the 3D view stayed black, and the iOS shell has not been built on a device.

## Credits

Third-party material in this repo is CC0 1.0, except where a license is named below:

- The race car in `ornekler/nitro` is a modified version of "[Car Concept](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept)" © 2024 Darmstadt Graphics Group GmbH, Eric Chadwick, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Logos, plate and textures were removed; proportions, rear, intakes and materials were rebuilt. Keep this credit if you use the car.
- The human animation clips in `motor/hareket/insan.*` are converted from the [Microsoft Rocketbox Avatar Library](https://github.com/microsoft/Microsoft-Rocketbox), MIT, © 2020 Microsoft; the notice is in [`motor/hareket/ROCKETBOX-LICENSE.txt`](motor/hareket/ROCKETBOX-LICENSE.txt). The avatars themselves are downloaded when you bake. Games that use the clips or avatars must ship that notice.
- `ornekler/side/harita/side.json` is a database derived from [OpenStreetMap](https://www.openstreetmap.org/copyright) (© OpenStreetMap contributors) and Microsoft building footprints, and is licensed under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), not MIT. Tree positions come from the Meta and WRI canopy height map, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- The vehicle pack (`motor/pipeline/araclar.json`) is not in git. It downloads models by DanielZhabotinsky, own.guest and comrade1280 from Sketchfab, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and modifies them. Credit the authors of the vehicles you use.
- The first-person weapon set (`motor/pipeline/elseti.json`) is not in git; it is downloaded under MIT, © 2026 Valle Morta contributors.
- Building facades are fetched from [ambientCG](https://ambientcg.com) when you package.
- Other models in `ornekler/*/blender/modeller`: [Poly Haven](https://polyhaven.com), and the street lantern from the [Khronos glTF sample assets](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Lantern). Each `modeller.json` lists the source of every model.
- Other animation clips in `motor/hareket`: Universal Animation Library by [Quaternius](https://quaternius.com).
- Characters are built with the CC0 bodies, clothes and hair of [MakeHuman](http://www.makehumancommunity.org), downloaded separately.

Two scanned weapons used by Karakol are not in git; they are fetched from Poly Haven when you bake. The rock, wreck and chest scans used by Lokma are not in git either; the commands to fetch them are in `ornekler/lokma/blender/assets.py`. Everything else is generated by the scripts in this repo.

## License

[MIT](LICENSE), apart from the material credited above under other licenses. Use it in free or commercial games. Blender and the texture tools are downloaded separately and keep their own licenses.
