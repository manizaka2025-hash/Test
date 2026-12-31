// node render.cjs <reel> <outdir> <width> <times csv | all> [worker] [workers] [fps] [three dir]
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [reel, out, w, times, wi = 0, wn = 1, fps = 30, three] = process.argv.slice(2), root = path.join(__dirname, '..');
(async () => {
  fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 400, height: 700 } });
  p.on('pageerror', e => console.log('ERR', e.stack)); p.on('console', m => m.type() === 'error' && console.log(m.text().slice(0, 1500)));
  await p.route('**/*', r => { const u = new URL(r.request().url()), f = u.host === 'app.local' ? root + u.pathname : three && u.host.includes('jsdelivr') ? three + u.pathname.replace('/npm/three@0.170.0', '') : null; if (!f) return r.continue(); if (!fs.existsSync(f)) return r.fulfill({ status: 404 }); r.fulfill({ body: fs.readFileSync(f), contentType: { '.html': 'text/html', '.js': 'text/javascript' }[path.extname(f)] }); });
  await p.goto(`http://app.local/reels/index.html?reel=${reel}&w=${w}`); await p.waitForFunction(() => window.reel, null, { timeout: 120000 });
  const list = times === 'all' ? [...Array(10 * fps)].map((_, i) => [i, i / fps]) : times.split(',').map((t, i) => [i, +t]); let t0 = Date.now(), n = 0;
  for (const [i, t] of list) { if (i % wn != wi) continue; const f = path.join(out, String(i).padStart(4, '0') + '.jpg'); if (times === 'all' && fs.existsSync(f)) continue; const d = await p.evaluate(t => { reel.frame(t); return reel.renderer.domElement.toDataURL('image/jpeg', .96); }, t); fs.writeFileSync(f + '.tmp', Buffer.from(d.split(',')[1], 'base64')); fs.renameSync(f + '.tmp', f); n++; }
  console.log(reel, 'worker', wi, n, 'frames', ((Date.now() - t0) / n / 1000).toFixed(2), 's/frame'); await b.close();
})();
