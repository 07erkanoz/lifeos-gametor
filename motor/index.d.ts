// LifeOS GameTor API tipleri. import { ... } from 'gametor'
// Birimler: metre, kilogram, saniye, radyan. +Y yukarı, ileri = -Z (yaw 0). Dörtlü: [x, y, z, w].
export type Vec3 = [number, number, number];
export type Quat = [number, number, number, number];
export type Mat4 = Float32Array;

/** Hazır oyun kabuğu: menü, ayarlar, mola, sonuç, dokunmatik düzen, hava, ses. Yeni oyunun giriş noktası. */
export interface ShellOptions {
  title: string; intro?: string;
  /** oyun.json haritalar listesindeki ad */
  map: string;
  weather?: 'gunes' | 'bulut' | 'yagmur' | 'sis' | 'aksam' | 'gece';
  /** ekrandaki düğmeler; step'e gelen girdide aynı adla 0..1 değer olur */
  buttons?: Record<string, { label: string; keys?: string[]; mouse?: boolean; look?: boolean; big?: boolean }>;
  /** sürükleme/fare ile bakış (piksel) */
  look?(dx: number, dy: number): void;
  cross?: boolean; menuYaw?: number; menuDist?: number; /** false: oyun S.far alanını kendi verir */ blur?: boolean;
  renderer?: { box?: [number, number] }; world?: { pad?: { r: number; h: number } | null; solid?: Record<string, number> }; audio?: typeof Audio;
  /** harita yüklenince bir kez (sh.world hazır) */ setup(sh: Shell): void | Promise<void>;
  /** her yeni oyunda: durumu sıfırla */ start(sh: Shell): void;
  /** 120 Hz oyun kuralı. i.x sağ +, i.y aşağı + (ileri = -1) */ step(dt: number, i: { x: number; y: number; [button: string]: number }): void;
  /** her karede çizilecek sahne; menüde de çağrılır */ scene(dt: number): Scene;
  hud?(dt: number): void;
}
export interface Scene {
  /** Otomatik yerel kontrast ve parlaklık dengesi. 1 açık, 0 eski görünüm. */
  tonDenge?: number;
  eye: Vec3; target: Vec3; fov: number; focus: number; /** ışık/gölge merkezi, genelde oyuncu */ heroP: Vec3; heroInv?: Mat4; dyn: Draw[]; marks?: { p: Vec3; r: number; c: [number, number, number, number] }[]; trail?: any[]; far?: [number, number]; dofK?: number; hl?: number; hlP?: Vec3; hlD?: Vec3; /** güneş gölgesi alanının merkezi ve yarıçapı (varsayılan heroP, 7 m) */ shadowP?: Vec3; shadowR?: number; /** temas karartması küreleri [x, y, z, r]; verilmezse dyn'den üretilir, [] kapatır */ blobs?: number[][]; }
/** Hareketli model çizimi. id: assets.ASSETS anahtarı. Model kökü Blender'daki (0,0,0). Blender +Y yönü oyunda ileri (-Z) olur. */
export interface Draw { id: string; mat: Mat4; lod?: number; glow?: number; own?: number; tint?: any; noShadow?: boolean; }
export class Shell {
  constructor(o: ShellOptions); boot(): Promise<this>;
  state: 'load' | 'menu' | 'play' | 'panel' | 'res'; app: App; world: World; map: any; snd: Audio; parts: Particles; weather: Weather;
  /** kalıcı kayıt nesnesi; değiştirince store() */ save: any; store(): void;
  toast(text: string, seconds?: number): void; card(title: string, sub: string): void; bar(k: number): void; center(text: string): void; hurt(): void;
  end(o: { title: string; stars?: 0 | 1 | 2 | 3; rows?: [string, string | number][] }): void; play(now?: boolean): void;
  /** kumandayı koda verir (sınama, demo): (dt) => girdi; null oyuncuya döner */ auto: null | ((dt: number) => any);
  /** window.__g üstünden sınama ve ajanlara canlı alan açar: sh.boot().then(() => sh.expose({ get me() { return me; } })) */ expose(o: object): this;
}

/** Çatı: döngü, harita yükleme, kalite yönetimi. Shell kullanan oyun buna yalnız sh.app ile erişir. */
export class App { time: number; alpha: number; map: any; loadMap(id: string): Promise<World>; setTier(t: 'auto' | 'low' | 'mid' | 'high'): void; pose(prev: { p: Vec3; q: Quat }, p: Vec3, q: Quat): { p: Vec3; q: Quat }; report(): any; }

/** Pişmiş haritanın fizik yüzü: arazi, su, köprü, katılar, yol ağı. */
export class World { S: number; map: any; /** hareketli katılar */ dyn: any[]; height(x: number, z: number): number; /** köprü dahil yürünebilir kot */ top(x: number, z: number): number; /** su yüzeyi kotu; height'tan büyükse orada su var */ water(x: number, z: number): number; type(x: number, z: number): number; near(x: number, z: number, r: number): Iterable<any>; ground(x: number, z: number, yref: number, out: any): { y: number; t: number }; route(x0: number, z0: number, x1: number, z1: number): { pts: Vec3[]; len: number }; along(stops: Vec3[], o?: { every?: number; min?: number; max?: number; side?: number }): Vec3[]; }

/** Genel katı cisim fiziği. Çizimden ve haritadan bağımsızdır, Node'da da çalışır. */
export interface ShapeDef { shape?: 'box' | 'sphere' | 'capsule' | 'cylinder' | 'hull'; /** box: tam ölçü */ size?: Vec3; /** sphere, capsule, cylinder */ r?: number; /** capsule (uçlar dahil), cylinder: boy (Y ekseni) */ h?: number; sides?: number; /** hull: dışbükey */ verts?: Vec3[]; faces?: number[][]; offset?: Vec3; rot?: Quat; }
export interface BodyDef extends ShapeDef {
  /** Hava direnci katsayısı × kesit, m² */ ruzgarAlan?: number;
  id?: string; type?: 'dynamic' | 'static' | 'kinematic'; /** kütle merkezi */ p?: Vec3; q?: Quat; yaw?: number; v?: Vec3; w?: Vec3;
  /** birden çok şekil = bileşik cisim */ shapes?: ShapeDef[]; mass?: number; /** kg/m³, varsayılan 500 (yüzer) */ density?: number; friction?: number; bounce?: number; roll?: number; drag?: number; spin?: number; gravity?: number;
  layer?: number; mask?: number; /** çarpmaz, onEnter/onExit üretir */ sensor?: boolean; /** Character/Vehicle bunu görmesin */ ghost?: boolean; lock?: 'rotation' | 'plane'; data?: any;
  onHit?(other: Body, e: { speed: number; impulse: number; p: Vec3; n: Vec3 }): void; onEnter?(b: Body): void; onExit?(b: Body): void;
}
export class Body { id: string; p: Vec3; q: Quat; v: Vec3; w: Vec3; mass: number; speed: number; sleep: boolean; lo: Vec3; hi: Vec3; /** 0..1 suya batma */ wet: number; data: any; impulse(j: Vec3, at?: Vec3): this; force(f: Vec3, at?: Vec3): this; torque(t: Vec3): this; set(p: Vec3, q?: Quat): this; /** kinematik hedef */ moveTo(p: Vec3, q?: Quat): this; velAt(p: Vec3): Vec3; wake(): this; /** çizim matrisi; off: model kökünün kütle merkezine göre yeri */ mat(app?: App, off?: Vec3, scale?: number): Mat4; }
export interface JointDef { type?: 'ball' | 'hinge' | 'fixed' | 'spring' | 'rope'; a: Body | string; /** verilmezse dünyaya bağlanır */ b?: Body | string; /** dünya noktası */ at?: Vec3; atA?: Vec3; atB?: Vec3; axis?: Vec3; motor?: { speed: number; torque?: number }; limit?: [number, number]; length?: number; k?: number; damp?: number; /** bu kuvvette (N) kopar */ break?: number; onBreak?(): void; collide?: boolean; }
export class Physics {
  /** world: harita; floor: düz zemin kotu; every: 2 → 120 Hz döngüde 60 Hz çözüm (yarı maliyet) */
  constructor(o?: { world?: World; cevre?: Cevre; floor?: number; gravity?: Vec3; iterations?: number; maxBodies?: number; every?: number });
  /** Character ve Vehicle cisimlere çarpsın ve onları itsin */ bind(world?: World): this;
  bodies: Body[]; joints: any[]; /** son adımın olayları */ events: { type: 'hit' | 'enter' | 'exit' | 'break'; [k: string]: any }[]; stats: any;
  add(b: BodyDef): Body; get(id: string): Body | undefined; remove(b: Body | string): void; clear(): void; joint(j: JointDef): any; unjoint(j: any): void; angle(j: any): number;
  /** her oyun adımında bir kez */ step(dt: number): any[]; load(s: { bodies?: BodyDef[]; joints?: JointDef[] }): this; snapshot(): { id: string; p: Vec3; q: Quat; speed: number; sleep: boolean }[];
  raycast(p: Vec3, d: Vec3, max?: number, o?: { mask?: number; skip?: Body }): { t: number; p: Vec3; n: Vec3; body: Body } | null; overlap(p: Vec3, r: number, mask?: number): Body[]; /** power: kg·m/s */ explode(p: Vec3, r: number, power: number, mask?: number): Body[];
}
export function makeShape(o: ShapeDef): any;

/** Yürüyen/zıplayan silindir karakter (oyuncu ve düşman). p = ayak noktası. */
export class Character { constructor(world: World, spec?: Partial<{ r: number; h: number; mass: number; speed: number; run: number; accel: number; air: number; gravity: number; jump: number; jumps: number; step: number; slope: number; /** 2.5B: karakter hep bu z hattında kalır */ lane: number }>); p: Vec3; v: Vec3; yaw: number; q: Quat; prev: any; /** yerde mi */ on: boolean; /** bu adımda zıpladı */ jumped: boolean; /** iniş hızı */ landed: number; /** su derinliği */ wade: number; base: any; reset(p: Vec3, yaw?: number): void; impulse(v: Vec3): void; speed(): number; fwd(): Vec3; /** x, z: dünya yönü (0..1) */ step(i: { x?: number; z?: number; run?: boolean; jump?: boolean; face?: number }, dt: number): void; }
/** Belirli yolda giden, üstündekini taşıyan tabla. path(t) üst yüz merkezini verir; her adımda step(t, dt). */
export class Mover { constructor(world: World, o: { hx?: number; hz?: number; r?: number; h?: number; yaw?: number; path(t: number): Vec3 }); p: Vec3; vel: Vec3; step(t: number, dt: number): void; }
/** Dört tekerlekli araç; TRUCK tablosu gibi spec ile kamyon, araba, kart olur. */
export class Vehicle { constructor(world: World, spec?: any); p: Vec3; q: Quat; v: Vec3; wheels: any[]; prev: any; imp: number; reset(p: Vec3, yaw: number): void; step(i: { steer: number; gas: number; brake: number }): void; speed(): number; fwd(): Vec3; }
export const TRUCK: any;
/** Küçük varlık listesi: düşman, mermi, toplanabilir. {p, kind?, r?, h?, step?, draw?, dead?} */
export class Entities { add<T>(e: T): T; clear(): void; of(kind: string): any[]; near(p: Vec3, r: number, kind?: string): any[]; step(dt: number): void; dyn(): Draw[]; }
/** Işın: harita + katılar + hedefler ({p, r, h}). h.solid.body bağlı fizik cismidir. */
export function raycast(world: World, p: Vec3, dir: Vec3, max?: number, targets?: any[]): { t: number; p: Vec3; n: Vec3; target?: any; solid?: any } | null;
export function visible(world: World, a: Vec3, b: Vec3): boolean;

/** Araç takip kamerası */ export class ChaseCamera { constructor(o?: any); snap: boolean; update(dt: number, h: { p: Vec3; fwd: Vec3; speed: number; bump?: number }, world: World, o: { time: number; asp: number; orbit?: boolean; wide?: boolean }): void; shake(v: number): void; scene(): any; }
/** Üçüncü şahıs kamera; dir(x, y) topuz yönünü dünyaya çevirir */ export class OrbitCamera { constructor(o?: { dist?: number; pitch?: number; aim?: number; fov?: number }); yaw: number; pitch: number; snap: boolean; look(dx: number, dy: number): void; dir(x: number, y: number): { x: number; z: number }; update(dt: number, h: { p: Vec3; yaw: number; speed: number }, world: World): void; scene(): any; }
/** 2.5B yandan bakış. update'e {p, vx, on} ver; min/max kameranın x sınırı */ export class SideCamera { constructor(o?: { dist?: number; up?: number; aim?: number; fov?: number; lead?: number; min?: number; max?: number; tilt?: number }); snap: boolean; dir(x: number, y?: number): { x: number; z: number }; update(dt: number, h: { p: Vec3; vx?: number; on?: boolean }, world?: World): void; scene(): any; }
/** Ayak yerleştirme: basan ayak yerinde kalır, zemine ve eğime oturur. update çizimde çağrılır; {foot, q, leg} döner (leg: kökten aşağı boy 1 bacak modeli) */ export class Feet { constructor(world: World, o?: { hips?: Vec3[]; len?: number; stride?: number; lift?: number }); bob: number; onStep?: (p: Vec3, speed: number) => void; reset(): void; update(dt: number, c: Character, pose: { p: Vec3; q: Quat }): { hip: Vec3; foot: Vec3; n: Vec3; leg: Mat4; q: Quat }[]; }
/** Birinci şahıs kamera; hold() elde tutulan nesnenin matrisi */ export class FirstPerson { constructor(o?: { eye?: number; fov?: number; sens?: number }); p: Vec3; yaw: number; pitch: number; kick: number; look(dx: number, dy: number): void; dir(): Vec3; update(dt: number, p: Vec3, speed: number, on: boolean): void; hold(offset: Vec3, scale?: number): Mat4; scene(): any; }
export const BLUR: any;
/** Hava geçişi */ export class Weather { constructor(id?: string, table?: any); w: any; set(id: string, now?: boolean): void; }
/** CPU parçacıkları (en çok 390). Renk [r, g, b, a]. */ export class Particles { emit(p: Vec3, v: Vec3, size: number, color: number[], life: number, gravity?: number): void; burst(p: Vec3, n: number, speed: number, size: number, color: number[], life?: number, gravity?: number): void; }
/** Sentez ses */ export class Audio { tone(freq: number, dur?: number, vol?: number, type?: OscillatorType, delay?: number, freqEnd?: number): void; thud(v: number): void; coin(): void; pickup(): void; deliver(n: number): void; click(): void; }
/** Matematik: M.add, sub, mul, mad(a, b, s) = a + b*s, dot, cross, norm, len, lerp, clamp, qaxis(eksen, açı), qyaw, qmul(a, b), qrot(q, v), trs(p, q, ölçek), inv */
export const M: any;
export const $: (css: string) => any; export function time(sec: number): string; export function minimap(cv: HTMLCanvasElement, map: any, o: any): void;

/** Yazılı haritadan kapalı mekân: ağ, çarpışma, ışık gölgesi açılışta kurulur (AGENTS.md: Kapalı mekân) */ export class Bolum { constructor(satirlar: string[], o?: { tema?: any; su?: number; isiklar?: any[]; sis?: any; ortam?: any; orta?: number; kalin?: number }); w: number; h: number; isiklar: any[]; bul(isaret: string): { x: number; y: number }[]; kati(x: number, y: number): boolean; }
/** Bolum için canlı ışıklı çizici; Shell({ cizici: SahneCizici }) */ export class SahneCizici { constructor(...a: any[]); }
export class Platformcu { constructor(b: Bolum, o?: any); x: number; y: number; gizli: boolean; on: boolean; hal: 'yer' | 'zincir' | 'gec' | 'asili' | 'cik'; koy(x: number, y: number): void; adim(giris: any, dt: number): void; }
export class Bekci { constructor(b: Bolum, x: number, y: number, o?: any); hal: string; fener(): GorusAlani; bas(): void; } export class Sandik { constructor(b: Bolum, x: number, y: number, o?: { en?: number; boy?: number }); bas(): void; }
/** Kumaş şerit: atkı, flama */ export class Serit { constructor(o?: { n?: number; boy?: number; en?: number; renk?: number[]; agir?: number; direnc?: number }); adim(dt: number, bag: Vec3, o?: any): this; }
/** public/ses dosyalarıyla ses sınıfı */ export function sesPaketi(o: { yol?: string; ad?: string[]; ortam?: string; ortamV?: number; yanki?: number; menzil?: number }): any;
/** Yandan bakış kamerası: boy = kadraj yüksekliği (m), en = en az genişlik, yakin = çarpan */ export class SahneKamera { constructor(o?: { gecitler?: Gecit[]; boy?: number; en?: number; fov?: number; alt?: number; on?: number; yakin?: number; x0?: number; x1?: number; y0?: number }); x: number; y: number; d: number; yakin: number; sarsinti(v: number): void; kare(dt: number, h: { x: number; y: number; vx?: number; vy?: number; yon?: number; on?: boolean; asp?: number; tehlike?: { x: number; y: number; hal?: string }[]; gecis?: boolean; don?: boolean; boy?: number }): { eye: Vec3; target: Vec3; fov: number; d: number }; }
/** Tarifle kurulan platform oyunu. Söz: [ses dosyası | null, metin]. Harita harfleri ve ayrıntı: AGENTS.md "Hazır platform oyunu" */
export interface CevreTarif {
  ruzgar?: Vec3; hamle?: number;
  su?: { kot: number; yogunluk?: number; akinti?: Vec3; dalgalar?: { yon: [number,number]; boy: number; genlik: number; faz?: number }[] };
  kar?: { tabaka?: number; yagis?: number; erime?: number; surtunme?: number };
}
export class Cevre {
  constructor(t?: CevreTarif);
  esinti(p: Vec3, t: number): Vec3;
  su(p: Vec3, t: number): { kot: number; hiz: Vec3; normal: Vec3; yogunluk: number } | null;
  karKalinligi(t: number): number;
  zeminSurtunme(mu: number, t: number): number;
}
export interface GorusAlani { p: Vec3; yon: Vec3; r: number; koni?: number }
export function konide(alan: GorusAlani, hedef: Vec3, acik?: (p: Vec3, hedef: Vec3) => boolean): boolean;
export function duyulur(p: Vec3, kaynak: Vec3, menzil: number, dikey?: number): boolean;
export class Nesne {
  constructor(id: string, veri: object, durum: OyunDurumu);
  id: string; veri: any; durum: OyunDurumu;
  tak(ad: string, kur: (o: Nesne) => void | (() => void)): this;
  cikar(ad: string): void;
  eylem(ad: string, fn: (...args: any[]) => unknown): () => boolean;
  var(ad: string): boolean;
  uygula(ad: string, ...args: unknown[]): unknown;
  bildir(ad: string): void;
}
export interface Kural { olay: string; hepsi?: string[]; yap: [string, ...unknown[]][] }
export function kurallariBagla(durum: OyunDurumu, nesneler: Map<string,Nesne>, kurallar: Kural[]): () => void;
export class OyunDurumu {
  dinle(ad: string, fn: (veri: any) => void): () => boolean;
  bildir(ad: string, veri?: unknown): void;
  bagla<T>(id: string, oku: () => T, uygula: (deger: T) => void, dogrula?: (deger: unknown) => boolean): void;
  disari(): object | undefined; uygun(v: unknown): boolean; iceAl(v: object): void;
  sakla(): void;
  geriAl(): boolean;
}
export interface PlatformTarif {
  kayit?: string; cevre?: CevreTarif; vurgu?: { renk?: Vec3; guc?: number };
  nesneler?: Record<string, [number, number]>; kurallar?: Kural[];
  sipereYaslan?: boolean; kontrolKaydi?: boolean; stok?: { ilk?: number; sinir?: number; kontrolAlt?: number };
  ekIsaretler?: string; baglar?: { kol: [number,number]; kapi: [number,number] }[];
  bilesenler?(o: PlatformSim): void;
  ad: string; harita: string[]; giris?: string; tema?: string | ((A: any, b: any, R: () => number) => void); su?: number; yazi?: string; css?: string;
  bolum?: {
    /** Sızıntı kaynağı aralığı (karo). 0 yalnız D işaretlerini kullanır. */
    damlaAralik?: number;
    cepheler?: { x0: number; x1: number; alt: number; ust: number; z?: number; goz?: number; kandiller?: number[]; izgara?: number[] }[];
    /** Su kotuna yakın duvarlarda nem ve hareketli yansıma şiddeti (0–1). */
    suYansisi?: number;
    kemer?: number; aralik?: number; kuyu?: number | number[]; esya?: string[]; kandil?: string; isikRenk?: number[]; onde?: number; sis?: object; ortam?: object; [k: string]: any };
  oyuncu: { kisi: string; stil?: string; tohum?: number; boy?: number; siluet?: number; parla?: number; takilar?: Taki[]; ayar?: object };
  bekci?: { kisi: string; stil?: string; siluet?: number; takilar?: Taki[]; ayar?: object; renkler?: { sakin?: number[]; suphe?: number[]; dal?: number[] } };
  sozler?: Record<string, [string | null, string]>; basSoz?: [string | null, string]; hatiralar?: [string | null, string][]; yerler?: string[]; yakalandi?: string;
  sesler?: { ad: string[]; ortam?: string; ortamV?: number; yanki?: number; yol?: string }; sesAdi?: Record<string, string>; adlar?: object; ipuclari?: false | Record<string, [string, string?]>; modeller?: { sandik?: string; kapi?: string; kaide?: string; kol?: string };
  kamera?: { gecitler?: Gecit[]; [k:string]: unknown }; ayarlar?: object[]; gorunum?: object; menu?: [number, number]; karakterler?: string[]; kullan?: boolean;
  kur?(o: PlatformOyunu): void; adim?(o: PlatformOyunu, dt: number, giris: any): void; sahne?(S: any, dt: number, o: PlatformOyunu): void; olay?(ad: string, veri: any, o: PlatformOyunu): void;
}
export type PlatformGiris = Partial<Record<'x'|'y'|'zip'|'at'|'kul'|'yuvar'|'sessiz', number>>;
export function platformDenetle(t: PlatformTarif): { hatalar: string[]; uyarilar: string[] };
export class PlatformSim {
  constructor(t: PlatformTarif); T: PlatformTarif; B: Bolum; me: Platformcu; durum: OyunDurumu;
  nesneler: Map<string,Nesne>; cevre: Cevre; sonKayit: object | null;
  kayitUygun(v: unknown): boolean; devam(v: unknown): boolean;
  uyarilar: string[]; bitti: boolean; zaman: number; olum: number; kontrol: {x:number;y:number};
  bekci: Bekci[]; sandik: Sandik[]; kapilar: any[]; kollar: any[]; yem: any[];
  alinan: { f: number; m: number; y: number; olum: number };
  bastan(): void; adim(dt: number, giris?: PlatformGiris): void; ol(neden: string): void; bitir(): void;
  soz(anahtar: string, s: [string | null, string]): void;
}
export class PlatformOyunu extends PlatformSim {
  ac(): Promise<this>; kisi: any; sh: any; cam: any; ses(ad: string, o?: object): void;
  de(metin: string, sn?: number): void; toz(x: number, y: number, n: number): void;
}
export function platformOyunu(t: PlatformTarif): Promise<PlatformOyunu>;
/** Kişinin üstünde kendi fiziğiyle yaşayan parça: örgü, atkı, elde fener, ucunda fener sallanan asa */
export interface Taki { tur: 'orgu' | 'serit' | 'fener' | 'asa'; id?: string; yer?: number[]; kemik?: string; don?: string; boy?: number; en?: number; n?: number; renk?: number[]; savrul?: number; parca?: string; uc?: any; asili?: string; isik?: { renk: number[]; guc: number; r: number; [k: string]: any }; [k: string]: any }
export class Takilar { constructor(kisi: any, liste?: Taki[], o?: { siluet?: number; parla?: number }); bas(): void; ciz(S: any, dt: number, durum: { p: number[]; q: number[]; v?: number[]; yon?: number; guc?: number; renk?: number[]; [k: string]: any }): any }

/** Koridor sınırları ve zemin kotu metre, yatay açı radyan. */
export interface Gecit { x0: number; x1: number; y: number; aci?: number; mesafe?: number }

/** Hazır macera oyunu (Mario tarzı). Bkz. AGENTS.md "Hazır macera oyunu" */
export interface MaceraBolum { x0: number; x1?: number; son: number; sonZ?: number; tablalar?: number[][]; kutukler?: number[][]; kutular?: [number, number, 'k' | '?' | 'm' | 't'][] | any[]; zipzip?: number[][]; tablaOynar?: { a: number[]; b: number[]; sure: number }[]; curuk?: number[][]; dusmanlar?: { tur: string; x: number; gez: number; y?: number }[]; palamutlar?: number[][]; tohumlar?: number[][]; fenerler?: number[] }
export interface MaceraSahne { x: number; y?: number; z?: number; uzak?: number; metin: string; sure?: number; kes?: boolean }
export interface MaceraTarif { ad: string; giris?: string; harita: string; bolum: MaceraBolum; oyuncu: { kisi: string; stil?: any; govde?: any; olcek?: number }; hava?: string; hikaye?: { giris?: MaceraSahne[]; yol?: [number, string][] | any[]; tohum?: string[]; son?: string[]; sonEksik?: string[] }; ipuclari?: { buyu?: string; fener?: string }; kural?: { can?: number; buyuk?: number; canPalamut?: number; ziplat?: number }; kamera?: any; modeller?: Record<string, string>; adlar?: Record<string, string>; ayarlar?: any[]; gorunum?: any; kelebek?: number; audio?: any; css?: string; kur?(o: MaceraOyunu): void; adim?(o: MaceraOyunu, dt: number, giris: any): void; sahne?(S: any, dt: number, o: MaceraOyunu): void; olay?(ad: string, veri: any, o: MaceraOyunu): void }
export class MaceraSim { constructor(world: any, tarif: Partial<MaceraTarif> & { bolum: MaceraBolum; kot?: number }); me: any; can: number; palamut: number; buyuk: boolean; bitti: number; olum: number; adim(dt: number, giris?: { x?: number; zipla?: number }): void; dinle(f: (ad: string, veri?: any) => void): () => void; bastan(): void }
export class MaceraOyunu { constructor(tarif: MaceraTarif); sim: MaceraSim; ac(): Promise<this>; anlat(metin: string, sure?: number, yol?: boolean): void }
export function maceraOyunu(tarif: MaceraTarif): Promise<MaceraOyunu>;
export const MACERACI: Record<string, any>; export const DUSMAN: Record<string, any>; export const MACERA_MODEL: Record<string, string>;
/** Sentezlenmiş orman sesi ve ezgi */ export class DogaSes extends Audio { dere: number; muzikV: number }

/** Canlı deniz: haritasız, tarifle kurulan kesit deniz. Bkz. AGENTS.md "Canlı deniz ve su altı". Uzunluk metre, yüzey y = 0 */
export interface DenizSerpme { id: string; adet: number; x?: [number, number]; z?: [number, number]; y?: [number, number]; boy?: [number, number]; obek?: number; one?: number; egim?: number; gom?: number; sal?: number; yat?: number; yuz?: number; sabit?: boolean; renk?: number }
export interface DenizEsya { id: string; x: number; y?: number; z?: number; yon?: number; boy?: number; gom?: number; sal?: number; parla?: number; tint?: number[] }
export interface DenizAyar { x0?: number; x1?: number; taban: [number, number][]; on?: number; geri?: number; tohum?: number; dalga?: number; serpme?: DenizSerpme[]; esya?: DenizEsya[]; modeller?: Record<string, any>; kaya?: any[]; renk?: { sig?: number[]; derin?: number[]; kara?: number; isik?: number[]; gorus?: number[] }; gunes?: number[]; sirt?: number }
export class Deniz { constructor(o: DenizAyar); taban(x: number): number; yuk(x: number, z: number): number; su(x: number, t: number, z?: number): number; [k: string]: any }
export class Toplu { constructor(n?: number); ekle(id: string, p: number[], q: number[], boy: number, faz?: number, genlik?: number, cene?: number, egil?: number, r?: number, g?: number, b?: number, parla?: number): void; [k: string]: any }
export class DenizCizici { constructor(tier: any, o?: object); [k: string]: any }
export const DENIZ_KADEME: Record<string, any>; export const KIVRIM: Record<'yok' | 'balik' | 'uzun' | 'yunus' | 'kanat' | 'kus' | 'can' | 'bitki' | 'kol', number[]>; export const SU_RENGI: object;
export class Yuzucu { constructor(dunya: any, ayar?: object); [k: string]: any } export const YUZUCU: Record<string, number>;
export class Suru { constructor(dunya: any, ayar?: object); [k: string]: any } export const SURU: Record<string, any>;
export interface OburKural { baslangic: [number, number]; canlilar: { tur: string; adet: number; grup?: number; x?: [number, number]; y?: [number, number] }[]; insanlar?: { x: number; yiyecek?: string }[]; coplar?: any[]; altinlar?: any[]; sandiklar?: number[][]; inciler?: number[][]; bolgeler?: [number, number, number, number, string][]; gorevler?: { metin: string; tur: string; hedef?: string | number; adet: number; odul: number }[] }
/** Hazır "obur balık" oyunu */
export interface OburTarif { ad: string; giris?: string; kisiler?: string[]; deniz: DenizAyar; kural: OburKural; fon?: any[]; kiyidakiler?: any[]; menu?: { x: number; y: number; uzak: number }; sahilX?: number; kur?(o: OburOyunu): void; adim?(o: OburOyunu, dt: number, giris: any): void; sahne?(S: any, dt: number, o: OburOyunu): void; olay?(ad: string, veri: any, o: OburOyunu): void }
export class OburSim { constructor(dunya: any, tarif?: Partial<OburKural>, o?: { tohum?: number; zorluk?: string; enIyi?: number }); canli: any[]; suru: Suru[]; [k: string]: any }
export class OburOyunu { constructor(tarif: OburTarif); sim: OburSim; ac(): Promise<this>; [k: string]: any }
export function oburOyunu(tarif: OburTarif): Promise<OburOyunu>; export function oburOtomatik(sim: OburSim): any;
export const CANLI_TUR: Record<string, any>; export const DENIZ_MODEL: Record<string, any>;
