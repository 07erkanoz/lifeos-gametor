// Linux / Windows / macOS kabuğu: oyunu paket içinden, ağ erişimi olmadan açar
const { app, BrowserWindow, protocol, net, session } = require('electron'), path = require('path'), url = require('url'), fs = require('fs'); const O = JSON.parse(fs.readFileSync(path.join(__dirname, 'oyun.json'))), K = path.join(__dirname, 'www');
app.setName(O.ad); app.setPath('userData', path.join(app.getPath('appData'), O.kimlik)); app.commandLine.appendSwitch('ignore-gpu-blocklist'); app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
protocol.registerSchemesAsPrivileged([{ scheme: 'oyun', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }]);
if (!app.requestSingleInstanceLock()) app.quit();
app.whenReady().then(() => {
  protocol.handle('oyun', (r) => { const y = decodeURIComponent(new URL(r.url).pathname).slice(1) || 'index.html', f = path.join(K, y); return f.startsWith(K + path.sep) && fs.existsSync(f) ? net.fetch(url.pathToFileURL(f).toString()) : new Response('', { status: 404 }); });
  session.defaultSession.webRequest.onBeforeRequest((d, cb) => cb({ cancel: !/^(oyun|file|devtools|data|blob):/.test(d.url) }));
  const w = new BrowserWindow({ width: 1280, height: 760, title: O.ad, backgroundColor: '#1d1812', autoHideMenuBar: true, icon: path.join(__dirname, 'ikon.png'), webPreferences: { contextIsolation: true, sandbox: true, backgroundThrottling: false } }); w.setMenu(null); if (process.argv.includes('--tam')) w.setFullScreen(true);
  w.webContents.on('before-input-event', (e, i) => { if (i.type === 'keyDown' && i.key === 'F11') w.setFullScreen(!w.isFullScreen()); }); w.webContents.on('will-navigate', (e) => e.preventDefault()); w.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  const q = process.argv.find((a) => a.startsWith('--q=')), kare = process.argv.find((a) => a.startsWith('--kare=')); w.loadURL('oyun://' + O.adres + '/index.html' + (q ? '?' + q.slice(4) : ''));
  if (kare) setTimeout(async () => { fs.writeFileSync(kare.slice(7), (await w.webContents.capturePage()).toPNG()); app.quit(); }, 9000); // derleme sınaması: ekran karesi al ve çık
});
app.on('window-all-closed', () => app.quit());
