// The ground: a zoomable Earth that takes over from the globe, in the same view.
// Online it streams satellite, streets, buildings and terrain with no key. Where the page may not
// reach other sites (claude.ai), it runs on the imagery, borders, roads and cities bundled in earth/.
import { blob, single } from './files.js';
const $ = id => document.getElementById(id);
const R_KM = 6378.137, MPP0 = 78271.517, tan = fov => Math.tan(fov * Math.PI / 360), cos = lat => Math.cos(lat * Math.PI / 180);
const PRELOAD = 3.3, ENTER = 1.9, REARM = 2.05, LEAVE = 2.35, NEAR = 3.4;      // camera distance from Earth's centre, in Earth radii
// Same ground span on the globe and on the map, so the change of hands does not jump
const zoomFor = (dist, lat, h, fov) => Math.log2(MPP0 * cos(lat) * h / ((dist - 1) * R_KM * 2000 * tan(fov)));
const distFor = (zoom, lat, h, fov) => 1 + MPP0 * cos(lat) / 2 ** zoom * h / (R_KM * 2000 * tan(fov));

const SAT = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}?blankTile=false';
const DEM = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png';
const STREETS = 'https://tiles.openfreemap.org/styles/liberty';

export const ground = { open: false };
let gl, map = null, ready = false, online = false, armed = true, view = null, leave = null, places = [], base = 'sat', three = false, pin = null, flying = false;      // a long flight may pull back past the exit height

/* ---------- Styles ---------- */
const TEXT = { 'text-color': '#fff', 'text-halo-color': '#000c', 'text-halo-width': 1.4 };
async function onlineStyle() {
  const s = await (await fetch(STREETS)).json();
  s.sources.sat = { type: 'raster', tiles: [SAT], tileSize: 256, maxzoom: 19, attribution: 'Imagery: Esri, Vantor, Earthstar Geographics, GIS User Community' };
  s.sources.dem = { type: 'raster-dem', tiles: [DEM], tileSize: 256, maxzoom: 14, encoding: 'terrarium', attribution: 'Terrain: Mapzen, AWS' };
  const at = s.layers.findIndex(l => l.type !== 'background');
  s.layers.splice(at, 0, { id: 'sat', type: 'raster', source: 'sat', paint: { 'raster-fade-duration': 200 } });
  return s;
}
async function bundledStyle(d) {
  const lines = JSON.parse(await (await blob('earth/lines.json')).text());
  const pt = (n, x, y, p) => ({ type: 'Feature', properties: { n, ...p }, geometry: { type: 'Point', coordinates: [x, y] } });
  const packs = {};                                      // tiles travel 16 to a file: one for the whole globe, one per patch of it
  gl.addProtocol('bundled', async ({ url: u }) => {
    const id = u.slice(10), [z, x, y] = id.split('/').map(Number), k = z < 4 ? 'low' : `${x >> 2}-${y >> 2}`;
    const pack = await (packs[k] ||= blob(`earth/imagery/${k}.json`).then(b => b.text()).then(JSON.parse)), s = atob(pack[id]), a = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return { data: a.buffer };
  });
  const w = (...z) => ['interpolate', ['linear'], ['zoom'], ...z];
  return { version: 8, sources: {
      sat: { type: 'raster', tiles: ['bundled://{z}/{x}/{y}'], tileSize: 1024, maxzoom: 4, attribution: 'NASA Blue Marble, Natural Earth' },
      lines: { type: 'geojson', data: lines, tolerance: .2 },
      names: { type: 'geojson', data: { type: 'FeatureCollection', features: [...d.countries.map(c => pt(c[0], c[1], c[2], { t: 'c', r: c[3] })), ...d.places.map(p => pt(p[0], p[3], p[4], { t: 'p', r: p[6], cap: p[7] }))] } }
    }, layers: [
      { id: 'bg', type: 'background', paint: { 'background-color': '#050e20' } },
      { id: 'sat', type: 'raster', source: 'sat' },
      { id: 'road', type: 'line', source: 'lines', minzoom: 4.5, filter: ['==', 'k', 'r'], paint: { 'line-color': '#ffd98a', 'line-opacity': w(4.5, 0, 6, .55, 9, .85), 'line-width': w(5, .5, 10, 2.6) } },
      { id: 'state', type: 'line', source: 'lines', minzoom: 3, filter: ['==', 'k', 's'], paint: { 'line-color': '#fff', 'line-opacity': .4, 'line-width': .8, 'line-dasharray': [3, 2] } },
      { id: 'border', type: 'line', source: 'lines', filter: ['==', 'k', 'c'], paint: { 'line-color': '#fff', 'line-opacity': .75, 'line-width': w(2, .7, 8, 2) } },
      { id: 'dot', type: 'circle', source: 'names', minzoom: 3, filter: ['all', ['==', ['get', 't'], 'p'], ['<=', ['get', 'r'], ['*', 1.35, ['-', ['zoom'], 1.6]]]], paint: { 'circle-radius': w(3, 2, 9, 4), 'circle-color': '#fff', 'circle-stroke-color': '#000a', 'circle-stroke-width': 1 } },
      { id: 'city', type: 'symbol', source: 'names', minzoom: 3, filter: ['all', ['==', ['get', 't'], 'p'], ['<=', ['get', 'r'], ['*', 1.35, ['-', ['zoom'], 1.6]]]], layout: { 'text-field': ['get', 'n'], 'text-font': ['sans-serif'], 'text-size': ['interpolate', ['linear'], ['zoom'], 3, 12, 9, 17], 'text-offset': [0, .5], 'text-anchor': 'top', 'symbol-sort-key': ['get', 'r'] }, paint: TEXT },
      { id: 'country', type: 'symbol', source: 'names', maxzoom: 6.5, filter: ['all', ['==', ['get', 't'], 'c'], ['<=', ['get', 'r'], ['*', 1.5, ['zoom']]]], layout: { 'text-field': ['get', 'n'], 'text-font': ['sans-serif'], 'text-size': w(2, 13, 6, 20), 'symbol-sort-key': ['get', 'r'] }, paint: { ...TEXT, 'text-halo-width': 1.8 } }
    ] };
}

/* Satellite shows photo, roads as light lines and white names; Map shows the drawn style; 3D adds buildings and relief */
const was = {};
function look() {
  if (!online) return;
  const photo = base === 'sat';
  for (const l of map.getStyle().layers) {
    const road = l.type === 'line' && l['source-layer'] === 'transportation', border = l['source-layer'] === 'boundary', text = l.type === 'symbol';
    let on = photo ? l.id === 'sat' || l.type === 'background' || border || text || (road && !/casing|rail|path|service|tunnel/.test(l.id)) : l.id !== 'sat';
    if (l.type === 'fill-extrusion') on = three;
    if (photo && /one_way|poi_r20/.test(l.id)) on = false;
    map.setLayoutProperty(l.id, 'visibility', on ? 'visible' : 'none');
    const set = (k, v) => { const id = l.id + k; if (!(id in was)) was[id] = map.getPaintProperty(l.id, k); map.setPaintProperty(l.id, k, photo ? v : was[id]); };
    if (text && l.layout?.['text-field'] && !/shield/.test(l.id)) { set('text-color', '#fff'); set('text-halo-color', '#000c'); set('text-halo-width', 1.4); }
    if (road && on) set('line-opacity', .38);
    if (border && l.type === 'line') { set('line-color', '#fff'); set('line-opacity', .7); }
    if (l.type === 'fill-extrusion') { set('fill-extrusion-color', '#d9d2c6'); set('fill-extrusion-opacity', .82); }
  }
  map.setTerrain(three ? { source: 'dem', exaggeration: 1.15 } : null);
}

/* ---------- Setting up, while the globe is still approaching ---------- */
async function create() {
  if (map) return; map = 'loading';
  try {
    gl = await import('./lib/maplibre-gl.mjs');
    gl.setWorkerUrl(URL.createObjectURL(new Blob([await (await blob('lib/maplibre-gl-worker.mjs')).text()], { type: 'text/javascript' })));
    const d = JSON.parse(await (await blob('earth/places.json')).text()); places = d.places.map(p => ({ n: p[0], where: [p[1], p[2]].filter(Boolean).join(', '), c: [p[3], p[4]], pop: p[5], z: p[5] > 3e6 ? 10.5 : p[5] > 3e5 ? 11.5 : 12.5, key: plain(p[0]) }));
    let style; try { style = await onlineStyle(); online = true; } catch (e) { if (single) throw e; style = await bundledStyle(d); }
    document.body.classList.toggle('streets', online);
    const m = new gl.Map({ container: 'gmap', style, center: [view.lng, view.lat], zoom: view.zoom, minZoom: 0, maxZoom: online ? 20 : 8, maxPitch: 80, attributionControl: false, canvasContextAttributes: { antialias: true } });
    m.addControl(new gl.AttributionControl({ compact: false })); m.addControl(new gl.NavigationControl({ visualizePitch: true }), 'bottom-right'); m.addControl(new gl.ScaleControl(), 'bottom-left');
    m.on('style.load', () => {
      map = m; m.setProjection({ type: 'globe' }); m.setVerticalFieldOfView(view.fov);
      m.setSky({ 'sky-color': '#5d9be8', 'horizon-color': '#dbe9f7', 'fog-color': '#dbe9f7', 'fog-ground-blend': .85, 'atmosphere-blend': ['interpolate', ['linear'], ['zoom'], 0, .9, 5, .7, 8, 0] });
      look(); m.jumpTo({ center: [view.lng, view.lat], zoom: view.zoom }); ready = true;
    });
    m.on('zoom', () => { if (ground.open && !flying && distFor(m.getZoom(), m.getCenter().lat, view.h, view.fov) > LEAVE) ground.close(); });
    m.on('moveend', () => { flying = false; note(); }); m.on('error', e => console.warn(e.error?.message || e));
  } catch (e) { console.error(e); map = 'failed'; $('geonote').textContent = 'The map needs an internet connection.'; }
}
function note() {
  $('limit').hidden = online || map.getZoom() < 6;
  if (!$('limit').hidden) { const c = map.getCenter(); $('limit').href = `https://www.google.com/maps/@?api=1&map_action=map&center=${c.lat.toFixed(5)}%2C${c.lng.toFixed(5)}&zoom=17&basemap=satellite`; }
}

/* ---------- Changing hands ---------- */
function enter() {
  ground.open = true; armed = false; map.resize(); map.jumpTo({ center: [view.lng, view.lat], zoom: view.zoom, pitch: three ? 50 : 0, bearing: 0 });
  document.body.classList.remove('open'); $('adjust').textContent = 'Adjust'; $('adjust').setAttribute('aria-expanded', false); document.body.classList.add('map');
}
ground.close = () => {
  if (!ground.open) return; ground.open = false; document.body.classList.remove('map'); $('results').replaceChildren();
  const c = map.getCenter(); leave(c.lat, c.lng, Math.min(5, Math.max(LEAVE, distFor(map.getZoom(), c.lat, view.h, view.fov)))); map.stop();
};
const deg = (v, a, b) => Math.abs(v).toFixed(1) + '° ' + (v < 0 ? b : a);
// Called every frame with the camera's distance (Earth radii) and the point below it
export function approach(near, v, onLeave) {
  const on = near && v.dist < NEAR; document.body.classList.toggle('overearth', on);
  if (!on) { armed = true; return; }
  view = { ...v, zoom: zoomFor(Math.max(v.dist, 1.01), v.lat, v.h, v.fov) }; leave = onLeave;
  $('spot').textContent = `Over ${deg(v.lat, 'N', 'S')}, ${deg(v.lng, 'E', 'W')}`;
  if (v.dist < PRELOAD) create();
  if (v.dist > REARM) armed = true;
  if (armed && ready && v.dist < ENTER) enter();
}
ground.resize = () => { if (ready) map.resize(); };

/* ---------- Search: bundled cities at once, then streets and addresses when online ---------- */
const plain = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
let timer, asked = 0, found = [];
function local(q) {
  const a = [], b = []; for (const p of places) { if (p.key.startsWith(q)) a.push(p); else if (p.key.includes(q)) b.push(p); if (a.length > 5) break; }
  return [...a, ...b].slice(0, 6);
}
function list(items, msg = '') {
  found = items; $('results').replaceChildren(...items.map(p => { const b = document.createElement('button'), s = document.createElement('small'); b.type = 'button'; b.append(p.n); s.textContent = p.where; b.append(s); b.onclick = () => go(p); return b; }));
  if (msg) { const s = document.createElement('small'); s.textContent = msg; $('results').append(s); }
}
function go(p) {
  clearTimeout(timer); asked++; $('results').replaceChildren(); $('q').value = p.n; $('q').blur(); pin?.remove(); pin = new gl.Marker({ color: '#ffb45e' }).setLngLat(p.c).addTo(map); map.stop(); flying = true;
  if (p.box) map.fitBounds(p.box, { padding: 60, maxZoom: 17, duration: 5000, pitch: three ? 50 : 0 }); else map.flyTo({ center: p.c, zoom: Math.min(p.z, online ? 20 : 6.6), pitch: three ? 50 : 0, duration: 5000 });
}
async function remote(text, own) {
  const id = ++asked;
  try {
    const r = await fetch('https://photon.komoot.io/api/?limit=5&q=' + encodeURIComponent(text), { signal: AbortSignal.timeout(6000) }); if (!r.ok) throw 0; const j = await r.json(); if (id !== asked) return;
    const more = j.features.map(f => { const p = f.properties, e = p.extent; return { n: p.name || [p.housenumber, p.street].filter(Boolean).join(' '), where: [p.street !== p.name && p.name && p.street, p.city !== p.name && p.city, p.state, p.country].filter(Boolean).join(', '), c: f.geometry.coordinates, z: 17, box: e && [[e[0], e[3]], [e[2], e[1]]] }; }).filter(p => p.n && !own.some(o => plain(o.n) === plain(p.n) && Math.hypot(o.c[0] - p.c[0], o.c[1] - p.c[1]) < .5));
    list([...own.slice(0, 3), ...more], own.length + more.length ? '' : 'Nothing found.');
  } catch { if (id === asked) list(own, 'Address search is not answering. City names still work.'); }
}
$('q').oninput = e => {
  const text = e.target.value.trim(), q = plain(text); clearTimeout(timer); asked++; if (q.length < 2) return list([]);
  const own = local(q); list(own, own.length || online ? '' : 'No city by that name in the bundled list.'); if (online && q.length > 2) timer = setTimeout(remote, 500, text, own);
};
$('search').onsubmit = e => { e.preventDefault(); if (found[0]) go(found[0]); };
$('leave').onclick = () => ground.close();
for (const b of document.querySelectorAll('[data-base]')) b.onclick = () => { base = b.dataset.base; for (const c of document.querySelectorAll('[data-base]')) c.setAttribute('aria-pressed', c === b); look(); };
$('three').onclick = () => { three = !three; $('three').setAttribute('aria-pressed', three); look(); map.easeTo({ pitch: three ? 60 : 0, bearing: three ? -20 : 0, duration: 1200 }); };
