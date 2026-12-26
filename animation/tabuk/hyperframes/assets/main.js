import { Ink } from "./engine.js";
import { SCENES } from "./scenes.js";
const LEN = 4, vars = window.__hyperframes?.getVariables?.() ?? {}, q = new URLSearchParams(location.search), ss = Number(q.get("ss") ?? vars.quality ?? 2);
const ink = new Ink(document.getElementById("stage"), ss), built = [];
const get = (i) => (built[i] ??= SCENES[i]()); // each set is seeded, so build order does not matter
let shown = null;
function draw(t) { if (t === shown) return; const i = Math.min(SCENES.length - 1, Math.max(0, Math.floor(t / LEN + 1e-6))); ink.draw(get(i), t - i * LEN); shown = t; }
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["tabuk-ink"] = Promise.resolve().then(() => { draw(q.has("t") ? Number(q.get("t")) : 0); if (q.has("t")) document.title = "ok"; });
window.addEventListener("hf-seek", (e) => { const t = e.detail.time; e.detail.waitUntil(window.__hf.buildReady["tabuk-ink"].then(() => draw(t))); });
