// Grava um plano: abre o cenário three.js, aplica a câmera de cada quadro (shot.json), salva 0000.jpg... e cam.json (matriz da câmera)
// uso: node rec_shot.js cenario.html shot.json pasta_saida
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path'); const http = require('http');
const [, , page, shotFile, dir] = process.argv;
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
(async () => {
  fs.mkdirSync(dir, { recursive: true });
  const S = JSON.parse(fs.readFileSync(shotFile));
  const raiz = __dirname;
  const srv = http.createServer((q, r) => {
    const f = path.join(raiz, decodeURIComponent(q.url.split('?')[0]));
    if (!f.startsWith(raiz) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': TIPOS[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
  });
  await new Promise(ok => srv.listen(0, '127.0.0.1', ok));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('ERRO NA PÁGINA:', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/${page}`);
  await p.waitForFunction(() => window.ready === true, null, { timeout: 180000 });
  await p.evaluate(s => { window.__shot = s }, S);
  const cdp = await p.context().newCDPSession(p);
  const cams = [];
  for (let i = 0; i < S.cams.length; i++) {
    cams.push(await p.evaluate(async t => { await window.renderAt(t); return window.__cam }, i / 24));
    const r = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92, optimizeForSpeed: true });
    fs.writeFileSync(path.join(dir, String(i).padStart(4, '0') + '.jpg'), Buffer.from(r.data, 'base64'));
  }
  fs.writeFileSync(path.join(dir, 'cam.json'), JSON.stringify(cams));
  await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1) });
