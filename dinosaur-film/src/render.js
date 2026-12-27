// node src/render.js stills 1,5,9   |   node src/render.js frames <dir> [workers] [first] [last]
const { chromium } = require(process.env.PW || 'playwright'), http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..'), [mode, arg, n, first, last] = process.argv.slice(2), FPS = 30, DUR = 500;
(async () => {
  const s = http.createServer((q, r) => { if (q.url === '/') { r.setHeader('content-type', 'text/html'); return r.end('<canvas id="c" width="1920" height="1080"></canvas><script type="module" src="/src/film.js"></script>'); } const f = path.join(root, path.normalize(q.url)); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', /js$/.test(f) ? 'text/javascript' : 'application/octet-stream'); r.end(fs.readFileSync(f)); }).listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const open = async () => { const p = await b.newPage(); p.on('pageerror', (e) => { console.error(e.message); process.exit(1); }); p.on('console', (m) => m.type() === 'error' && console.error(m.text())); await p.goto(`http://localhost:${s.address().port}/`); await p.waitForFunction('window.ready', null, { timeout: 90000 }); return p; };
  const grab = async (p, t, f) => fs.writeFileSync(f, Buffer.from(await p.evaluate((t) => { renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', .96).split(',')[1]; }, t), 'base64'));
  if (mode === 'stills') { const ts = arg.split(',').map(Number), ps = await Promise.all([0, 1, 2].map(open)); fs.mkdirSync(n, { recursive: true }); await Promise.all(ps.map(async (p, k) => { for (let i = k; i < ts.length; i += 3) await grab(p, ts[i], `${n}/s${String(i).padStart(2, '0')}.jpg`); })); }
  else { fs.mkdirSync(arg, { recursive: true }); let next = +(first || 0); const N = Math.min(FPS * DUR, +(last || 1e9) + 1), t0 = Date.now(); await Promise.all(Array.from({ length: +(n || 4) }, async () => { const p = await open(); while (next < N) { const i = next++; const f = `${arg}/f${String(i).padStart(5, '0')}.jpg`; await grab(p, i / FPS, f); if (i % 300 === 0) console.log(i, Math.round((Date.now() - t0) / 1000) + 's'); } })); }
  await b.close(); s.close();
})();
