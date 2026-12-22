// Google Maps on approach to Earth. Where the page may load Google's scripts and has a key, the globe
// hands over to a live map; anywhere else, a link opens Google Maps at the spot below the camera.
const $ = id => document.getElementById(id);
const R_KM = 6378.137, KEY = 'helix-google-key', TAN = fov => Math.tan(fov * Math.PI / 360);
const ENTER = 1.55, REARM = 1.7, NEAR = 3.4;            // camera distance from Earth's centre, in Earth radii
const store = { get: () => { try { return localStorage.getItem(KEY) || ''; } catch { return ''; } }, set: v => { try { v ? localStorage.setItem(KEY, v) : localStorage.removeItem(KEY); } catch { } } };

// A ground span that looks the same on the globe and on the map
export const zoomFor = (dist, lat, h, fov) => Math.log2(156543.03 * Math.cos(lat * Math.PI / 180) * h / ((dist - 1) * R_KM * 2000 * TAN(fov)));
export const distFor = (zoom, lat, h, fov) => 1 + 156543.03 * Math.cos(lat * Math.PI / 180) / 2 ** zoom * h / (R_KM * 2000 * TAN(fov));

export const maps = { open: false };
let key = store.get(), reachable = null, map = null, loading = null, failed = '', armed = true, leave = null, view = null, shown = '';

async function probe() {                                  // the claude.ai page blocks other sites; find out once, quietly
  reachable = false;
  try { await fetch('https://maps.googleapis.com/generate_204', { mode: 'no-cors' }); reachable = true; } catch { }
  card();
}

function load() {
  return loading ||= new Promise((ok, no) => {
    window.gm_authFailure = () => { failed = 'Google refused this key. Check that the Maps JavaScript API is on and this address is allowed.'; maps.close(); map = null; card(); };
    window.helixMapReady = ok;
    const s = document.createElement('script'); s.async = true; s.onerror = () => no(new Error('blocked'));
    s.src = 'https://maps.googleapis.com/maps/api/js?v=weekly&loading=async&callback=helixMapReady' + (key ? '&key=' + encodeURIComponent(key) : '');
    document.head.append(s);
  });
}

async function create() {
  if (map || failed) return; map = 'loading';
  try {
    await load();
    const { Map: GMap, TrafficLayer } = await google.maps.importLibrary('maps');
    if (failed) return;
    map = new GMap($('gmap'), { center: { lat: view.lat, lng: view.lng }, zoom: 6, minZoom: 3, mapTypeId: 'hybrid', isFractionalZoomEnabled: true, gestureHandling: 'greedy',
      mapTypeControl: true, streetViewControl: true, zoomControl: true, scaleControl: true, rotateControl: true, fullscreenControl: false, cameraControl: false });
    map.addListener('zoom_changed', () => { if (maps.open && map.getZoom() < 3.5) maps.close(); });
    const traffic = new TrafficLayer();
    $('traffic').onclick = () => { const on = !traffic.getMap(); traffic.setMap(on ? map : null); $('traffic').setAttribute('aria-pressed', on); };
    search();
  } catch (e) { console.error(e); map = null; failed = 'Google Maps could not load.'; card(); }
}

async function search() {                                 // needs Places API (New) on the key; the map works without it
  try {
    const { PlaceAutocompleteElement } = await google.maps.importLibrary('places');
    const box = new PlaceAutocompleteElement({}); $('find').replaceChildren(box);
    box.addEventListener('gmp-error', () => $('find').replaceChildren());
    box.addEventListener('gmp-select', async ({ placePrediction }) => {
      const place = placePrediction.toPlace(); await place.fetchFields({ fields: ['location', 'viewport'] });
      if (place.viewport) map.fitBounds(place.viewport); else if (place.location) { map.setCenter(place.location); map.setZoom(16); }
    });
  } catch (e) { console.warn('Place search is off for this key', e); }
}

function enter() {
  maps.open = true; armed = false;
  map.moveCamera({ center: { lat: view.lat, lng: view.lng }, zoom: Math.max(4, view.zoom) });
  document.body.classList.remove('open'); $('adjust').textContent = 'Adjust'; $('adjust').setAttribute('aria-expanded', false);
  document.body.classList.add('map'); $('leave').focus({ preventScroll: true });
}
maps.close = () => {
  if (!maps.open) return; maps.open = false; document.body.classList.remove('map');
  const g = map?.getStreetView?.(); if (g?.getVisible()) g.setVisible(false);
  const c = map.getCenter(); leave(c.lat(), c.lng(), Math.min(5, Math.max(1.8, distFor(map.getZoom(), c.lat(), view.h, view.fov))));
};

const deg = (v, a, b) => Math.abs(v).toFixed(1) + '° ' + (v < 0 ? b : a);
function card() {
  if (!view) return;
  $('spot').textContent = `Over ${deg(view.lat, 'N', 'S')}, ${deg(view.lng, 'E', 'W')}`;
  $('glink').href = `https://www.google.com/maps/@?api=1&map_action=map&center=${view.lat.toFixed(5)}%2C${view.lng.toFixed(5)}&zoom=${Math.max(3, Math.min(21, Math.round(view.zoom)))}&basemap=satellite`;
  $('keyform').hidden = !reachable || (!!key && !failed);
  $('unkey').hidden = !key || !reachable;
  $('geonote').textContent = failed || (key && reachable ? 'Keep zooming in to land on the map.' : reachable ? 'Add a Google Maps key and you can keep zooming, right here, down to street level.' : 'Time holds still while you are this close.');
}

// Called every frame with the camera's distance (Earth radii) and the point below it
export function approach(near, v, onLeave) {
  const on = near && v.dist < NEAR; document.body.classList.toggle('overearth', on);
  if (!on) { armed = true; return; }
  view = v; leave = onLeave;
  if (reachable === null) probe();
  const sig = v.lat.toFixed(1) + v.lng.toFixed(1) + Math.round(v.zoom); if (sig !== shown) { shown = sig; card(); }
  if (key && reachable && v.dist < 2.3) create();
  if (v.dist > REARM) armed = true;
  if (armed && v.dist < ENTER && map && map !== 'loading') enter();
}

$('leave').onclick = () => maps.close();
$('keyform').onsubmit = e => {
  e.preventDefault(); const k = $('gkey').value.trim(); if (!k) return; store.set(k);
  if (loading) return location.reload();                  // Google's script accepts one key per page load
  key = k; failed = ''; card();
};
$('unkey').onclick = () => { store.set(''); location.reload(); };
