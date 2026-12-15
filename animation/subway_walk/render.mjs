// Render the subway walk shot to a PNG sequence with headless Chromium.
// usage: node render.mjs --out DIR [--w 1920 --h 1080 --fps 30 --sub 4 --start 0 --end 600 --frames 0,90,180]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const here = path.dirname(fileURLToPath(import.meta.url));

const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]);
  return a;
}, []));
const W = +(args.w || 1920), H = +(args.h || 1080), FPS = +(args.fps || 30), SUB = +(args.sub || 4);
const OUT = args.out || path.join(here, 'frames');
const total = Math.round(20 * FPS);
const frames = args.frames ? args.frames.split(',').map(Number)
  : Array.from({ length: (+(args.end ?? total)) - (+(args.start ?? 0)) }, (_, k) => k + +(args.start ?? 0));
fs.mkdirSync(OUT, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript' };
const server = http.createServer((req, res) => {
  const p = path.join(here, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(here) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: W, height: H } });
page.on('console', (m) => { if (m.type() === 'error') console.error('[page]', m.text()); });
page.on('pageerror', (e) => console.error('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/index.html?w=${W}&h=${H}`);
await page.waitForFunction(() => window.sceneReady === true, null, { timeout: 120000 });
console.log('timeline', JSON.stringify(await page.evaluate(() => window.timelineInfo())));

const t0 = Date.now();
for (let n = 0; n < frames.length; n++) {
  const f = frames[n];
  const url = await page.evaluate(([f, fps, sub]) => window.renderFrame(f, fps, sub, 0.5, 'image/png'), [f, FPS, SUB]);
  fs.writeFileSync(path.join(OUT, `f_${String(f).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
  if (n % 10 === 0 || n === frames.length - 1) {
    const el = (Date.now() - t0) / 1000;
    console.log(`frame ${f} (${n + 1}/${frames.length}) ${el.toFixed(0)}s elapsed, ${(el / (n + 1)).toFixed(2)}s/frame`);
  }
}
await browser.close();
server.close();
