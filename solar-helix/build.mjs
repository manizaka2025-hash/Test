// Packs the page into one HTML file that opens with a double-click.
import { build } from 'esbuild';
import { readFileSync as rd, writeFileSync, readdirSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path'; import { fileURLToPath } from 'node:url';
process.chdir(dirname(fileURLToPath(import.meta.url)));
const type = { jpg: 'image/jpeg', webp: 'image/webp', json: 'application/json', mjs: 'text/javascript' };
const names = [...readdirSync('tex').map(f => 'tex/' + f), 'earth/places.json', 'lib/maplibre-gl-worker.mjs'];
const files = Object.fromEntries(names.map(n => [n, [type[n.split('.').pop()], rd(n).toString('base64')]]));
const out = await build({ entryPoints: ['app.js'], bundle: true, minify: true, format: 'esm', write: false, alias: { three: './lib/three.module.js' }, legalComments: 'eof', logLevel: 'error' });
const safe = s => s.replace(/<\/(script)/gi, '<\\/$1'), put = (h, a, b) => { if (!h.includes(a)) throw new Error('missing ' + a); return h.replace(a, () => b); };
let h = rd('index.html', 'utf8');
h = put(h, '<link rel="stylesheet" href="./lib/maplibre-gl.css">', `<style>${rd('lib/maplibre-gl.css', 'utf8')}</style>`);
h = put(h, '<script type="importmap">{"imports":{"three":"./lib/three.module.js"}}</script>', '');
h = put(h, '<script type="module" src="./app.js"></script>', `<script>globalThis.HELIX_FILES=${JSON.stringify(files)}</script>\n<script type="module">${safe(out.outputFiles[0].text)}</script>`);
mkdirSync('dist', { recursive: true }); writeFileSync('dist/solar-system-helix.html', h); console.log((h.length / 1e6).toFixed(1) + ' MB');
