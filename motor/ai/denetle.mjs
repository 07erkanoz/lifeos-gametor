// Proje denetimi: pişirmeden önce yakalanabilen hatalar. {hatalar, uyarilar, bilgi}
import fs from 'fs'; import path from 'path'; import { spawnSync } from 'child_process';
const PY = `
import sys,types,json,math
sys.path.insert(0,sys.argv[1]); S=types.SimpleNamespace
sys.modules['bpy']=S(types=S(NodeSocket=int)); sys.modules['bmesh']=S(); sys.modules['mathutils']=S(Vector=0,Matrix=0,Euler=0,Quaternion=0)
import yol,os
o={'varlik':{},'harita':{},'hata':[]}
try:
    import assets
    for k,v in yol.varliklar(assets).items(): f=yol.bul('assets/'+k+'.npz'); o['varlik'][k]={'doku':v[0],'ucgen':v[2],'pismis':os.path.exists(f),'aciklama':(v[1].__doc__ or '').strip()}
except Exception as e: o['hata'].append('blender/assets.py: %s: %s'%(type(e).__name__,e))
try:
    import maps
    for k,m in maps.MAPS.items():
        o['harita'][k]={'size':m.get('size',96),'yol':len(m.get('roads',[])),'dere':len(m.get('stream',[])),'durak':[d['id'] for d in list(m.get('places',[]))+list(m.get('duraklar',[]))],'durak_yer':[[d['id'],*d['at']] for d in list(m.get('places',[]))+list(m.get('duraklar',[]))],'props':[[q[0],q[1],q[2]] for q in m.get('props',[])],'egri':[list(p) for r in m.get('roads',[]) for p in r['pts']]}
except Exception as e: o['hata'].append('blender/maps.py: %s: %s'%(type(e).__name__,e))
print(json.dumps(o))`;
export async function denetle(P, { MOTOR, derle }) {
  const H = [], U = [], bilgi = {}, oku = (f) => JSON.parse(fs.readFileSync(path.join(P, f))), var_ = (f) => fs.existsSync(path.join(P, f)); let o;
  try { o = oku('oyun.json'); } catch (e) { return { hatalar: ['oyun.json okunamadı: ' + e.message], uyarilar: U, bilgi }; }
  if (!o.ad) H.push('oyun.json: "ad" boş'); if (!/^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*){1,}$/.test(o.kimlik || '')) H.push(`oyun.json: "kimlik" com.firma.oyun biçiminde olmalı, şu an "${o.kimlik}"`); if (!/^[a-z0-9.-]+$/.test(o.adres || '')) H.push('oyun.json: "adres" küçük harfli alan adı olmalı (kayıtlar buna bağlıdır, sonradan değiştirme)'); if ((!Array.isArray(o.haritalar) || !o.haritalar.length) && !fs.readdirSync(path.join(P, 'src')).some((f) => /\.js$/.test(f) && /platformOyunu|new Bolum|sehirKur|SehirCizici/.test(fs.readFileSync(path.join(P, 'src', f), 'utf8')))) H.push('oyun.json: "haritalar" en az bir ad içermeli');
  for (const d of o.paylasilan || []) if (!fs.existsSync(path.resolve(P, d))) U.push(`oyun.json: paylasilan klasörü yok: ${d}` + ' (varlıklar bu projede pişirilir)');
  const r = spawnSync('python3', ['-c', PY, MOTOR + '/blender'], { encoding: 'utf8', cwd: P, env: { ...process.env, GAMETOR_PROJE: P } }); let B = { varlik: {}, harita: {}, hata: [] }; try { B = JSON.parse(r.stdout.trim().split('\n').at(-1)); } catch { H.push('blender/ dosyaları okunamadı: ' + (r.stderr || '').trim().split('\n').at(-1)); } H.push(...B.hata);
  for (const h of o.haritalar || []) { const m = B.harita[h]; if (!m) { if (!B.hata.length) H.push(`"${h}" haritası blender/maps.py içindeki MAPS'te yok`); continue; } const L = m.size / 2; if (!m.durak.length) U.push(`${h}: durak yok; oyuncu başlangıcı için "duraklar" ekle`); for (const [id, x, y] of m.props) { if (!B.varlik[id]) H.push(`${h}: props içindeki "${id}" varlığı assets.ASSETS'te yok`); if (Math.max(Math.abs(x), Math.abs(y)) > L - 1) H.push(`${h}: "${id}" (${x}, ${y}) haritanın dışında (±${L})`); } for (const [id, x, y] of m.durak_yer) if (Math.max(Math.abs(x), Math.abs(y)) > L - 2) H.push(`${h}: durak "${id}" haritanın dışında`); for (const [x, y] of m.egri) if (Math.max(Math.abs(x), Math.abs(y)) > L) { H.push(`${h}: yol noktası (${x}, ${y}) haritanın dışında (±${L})`); break; } if (new Set(m.durak).size !== m.durak.length) H.push(`${h}: aynı kimlikte iki durak`); const pm = `public/assets/${h}/map.json`; if (!var_(pm)) U.push(`${h}: henüz pişmemiş (gametor_uret adim=harita)`); else if (fs.statSync(path.join(P, 'blender/maps.py')).mtimeMs > fs.statSync(path.join(P, pm)).mtimeMs) U.push(`${h}: maps.py pişmiş haritadan yeni; yerleşim değiştiyse yeniden pişir`); }
  const eksik = Object.entries(B.varlik).filter(([, v]) => !v.pismis).map(([k]) => k); if (eksik.length) U.push('Pişmemiş varlıklar: ' + eksik.join(', '));
  if (var_('src/main.js')) { const D = fs.mkdtempSync('/tmp/gametor-'); const eski = process.cwd(); try { const { build } = await import('esbuild'); const q = await build({ entryPoints: [path.join(P, 'src/main.js')], bundle: true, write: false, logLevel: 'silent', format: 'esm', loader: { '.glsl': 'text', '.vert': 'text', '.frag': 'text', '.css': 'text' }, alias: { 'gametor': MOTOR + '/js/index.js', 'gametor/hava': MOTOR + '/js/weather.js' } }); for (const w of q.warnings) U.push(`${w.location?.file}:${w.location?.line} ${w.text}`); } catch (e) { for (const m of e.errors || [{ text: e.message }]) H.push(`${m.location ? `${path.relative(P, path.resolve(m.location.file))}:${m.location.line} ` : ''}${m.text}`); } finally { process.chdir(eski); fs.rmSync(D, { recursive: true }); }
    const S = fs.readdirSync(path.join(P, 'src')).filter((f) => f.endsWith('.js')).map((f) => fs.readFileSync(path.join(P, 'src', f), 'utf8')).join('\n'); for (const m of new Set([...S.matchAll(/id: '([\w-]+)', mat:/g)].map((q) => q[1]))) if (Object.keys(B.varlik).length && !B.varlik[m]) H.push(`src: çizilen "${m}" modeli assets.ASSETS'te yok`); for (const m of S.matchAll(/map: '([\w-]+)'/g)) if (!(o.haritalar || []).includes(m[1])) H.push(`src: map "${m[1]}" oyun.json haritalar listesinde yok`); } else H.push('src/main.js yok');
  bilgi.haritalar = Object.fromEntries(Object.entries(B.harita).map(([k, m]) => [k, { size: m.size, duraklar: m.durak, nesne: m.props.length }])); bilgi.varliklar = B.varlik; return { hatalar: H, uyarilar: U, bilgi };
}
