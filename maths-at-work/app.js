const App = { t: 0, f: null, playing: false, own: null, sound: false };
{
  const $ = id => document.getElementById(id), stage = $('stage');
  let ok = true; try { Stage.init($('gl')); } catch (e) { ok = false; $('wait').textContent = 'This film needs WebGL, which this browser has turned off.'; }
  const groups = {};
  const value = () => App.own ?? App.f.par.at(App.t);
  App.render = () => {
    const f = App.f, v = value(); App.read = f.at(App.t, v, App.own != null);
    Stage.shoot(f.cam(App.t, v), App.t); Stage.draw();
  };
  const ui = () => {
    const f = App.f, v = value(), s = $('seek'), p = $('par'), put = (e, x) => { if (e.textContent !== x) e.textContent = x; };
    s.value = App.t / f.dur * 1000; s.style.setProperty('--p', App.t / f.dur * 100 + '%');
    const sec = x => Math.floor(x / 60) + ':' + String(Math.floor(x % 60)).padStart(2, '0');
    put($('time'), `${sec(App.t)} / ${sec(f.dur)}`); s.setAttribute('aria-valuetext', sec(App.t));
    put($('cap'), f.beats.filter(b => b[0] <= App.t + .01).pop()[1]); put($('read'), App.read);
    p.value = v; p.style.setProperty('--p', (v - p.min) / (p.max - p.min) * 100 + '%'); put($('pval'), f.par.fmt(v)); p.setAttribute('aria-valuetext', f.par.fmt(v));
    $('give').hidden = App.own == null; const w = Stage.view; $('home').hidden = !w.th && !w.ph && w.z === 1;
    put($('play'), App.playing ? 'Pause' : App.t >= f.dur ? 'Replay' : 'Play');
  };
  const paint = () => { if (!ok) return; App.render(); ui(); };
  let dirty = false; const ask = () => { if (!dirty) { dirty = true; requestAnimationFrame(() => { dirty = false; if (!App.playing) paint(); }); } };
  let last = 0;
  const frame = now => {
    if (!App.playing) return;
    App.t += Math.min(.1, (now - last) / 1000); last = now;
    if (App.t >= App.f.dur) { App.t = App.f.dur; play(false); return; }
    paint(); requestAnimationFrame(frame);
  };
  const sync = () => { if (App.sound && App.playing) Sound.play(App.f, App.t, App.own); else Sound.stop(); };
  const play = on => {
    if (on === App.playing) return; if (on && App.t >= App.f.dur) App.t = 0;
    App.playing = on; sync(); if (on) { last = performance.now(); requestAnimationFrame(frame); } else ask();
  };
  const seek = t => { App.t = clamp(t, 0, App.f.dur); clearTimeout(seek.d); if (App.playing) seek.d = setTimeout(sync, 120); ask(); };
  App.load = (id, t = 0) => {
    const f = App.f = FILMS.find(x => x.id === id) || FILMS[0]; App.t = t; App.own = null; Object.assign(Stage.view, { th: 0, ph: 0, z: 1 });
    if (!groups[f.id]) { const g = groups[f.id] = new THREE.Group(); f.build(g); Stage.scene.add(g); }
    for (const k in groups) groups[k].visible = k === f.id;
    $('ttl').textContent = f.name; if ($('ask')) $('ask').textContent = f.ask; Stage.pad = !!f.ask; $('plab').textContent = f.par.label; Object.assign($('par'), { min: f.par.min, max: f.par.max, step: f.par.step });
    $('ticks').innerHTML = f.beats.slice(1).map(b => `<i style="left:calc(10px + (100% - 20px)*${b[0] / f.dur})"></i>`).join('');
    for (const b of $('nav').children) { b.setAttribute('aria-current', b.dataset.id === f.id); if (b.dataset.id === f.id) $('nav').scrollLeft = b.offsetLeft - $('nav').offsetLeft - 40; }
    sync(); if (App.playing) last = performance.now(); ask();
  };
  App.size = (w, h, dpr) => { Stage.size(w, h, dpr); };

  if (ok) {
    $('nav').innerHTML = FILMS.map(f => `<button data-id="${f.id}">${f.name}</button>`).join('');
    $('nav').onclick = e => { const id = e.target.dataset.id; if (!id) return; try { history.replaceState(null, '', '#' + id); } catch { } App.load(id); play(true); };
    addEventListener('hashchange', () => App.load(location.hash.slice(1)));
    $('play').onclick = () => play(!App.playing);
    $('seek').oninput = e => seek(e.target.value / 1000 * App.f.dur);
    let hush; $('par').oninput = e => { App.own = +e.target.value; if (App.sound && App.playing) sync(); else if (App.sound && App.f.tone) { Sound.play(App.f, App.t, App.own); clearTimeout(hush); hush = setTimeout(() => App.playing || Sound.stop(), 700); } ask(); };
    $('give').onclick = () => { App.own = null; sync(); ask(); };
    $('home').onclick = () => { Object.assign(Stage.view, { th: 0, ph: 0, z: 1 }); ask(); };
    $('snd').onclick = async () => { App.sound = !App.sound; $('snd').textContent = App.sound ? 'Sound on' : 'Sound off'; $('snd').setAttribute('aria-pressed', App.sound); if (App.sound) try { await Sound.on(); } catch { } sync(); };
    if (!document.documentElement.requestFullscreen) $('full').hidden = true;
    $('full').onclick = () => { (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => { $('full').hidden = true; }); };
    document.addEventListener('fullscreenchange', () => { $('full').textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen'; });
    // Orbit, wheel and pinch
    const pts = new Map(), gl = $('gl'), v = Stage.view; let gap = 0;
    gl.onpointerdown = e => { pts.set(e.pointerId, e); gl.setPointerCapture(e.pointerId); gap = 0; };
    gl.onpointermove = e => {
      const p = pts.get(e.pointerId); if (!p) return;
      if (pts.size === 1) { v.th -= (e.clientX - p.clientX) * .35; v.ph += (e.clientY - p.clientY) * .3; v.ph = clamp(v.ph, -120, 120); }
      pts.set(e.pointerId, e);
      if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); if (gap) v.z = clamp(v.z * gap / d, .3, 2.5); gap = d; }
      ask();
    };
    gl.onpointerup = gl.onpointercancel = e => { pts.delete(e.pointerId); gap = 0; };
    gl.addEventListener('wheel', e => { e.preventDefault(); v.z = clamp(v.z * Math.exp(e.deltaY * .001), .3, 2.5); ask(); }, { passive: false });
    addEventListener('keydown', e => {
      if (e.metaKey || e.ctrlKey || e.altKey) return; const btn = e.target.tagName === 'BUTTON', rng = e.target.tagName === 'INPUT';
      if (e.key === ' ' && !btn) { e.preventDefault(); play(!App.playing); }
      else if (!rng && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) seek(App.t + (e.key === 'ArrowLeft' ? -2 : 2));
      else if (/^[0-9]$/.test(e.key)) $('nav').children[(+e.key + 9) % 10]?.click();
    });
    document.addEventListener('visibilitychange', () => { if (document.hidden) play(false); });
    const ro = new ResizeObserver(() => { if (document.body.classList.contains('export')) return; App.size(stage.clientWidth, stage.clientHeight, Math.min(devicePixelRatio, 2)); paint(); });
    const start = async d => {
      try { await Promise.race([document.fonts.load('600 72px "Familjen Grotesk"'), new Promise(r => setTimeout(r, 1500))]); } catch { }
      App.load(d?.id || location.hash.slice(1), d?.t || 0); if (d?.own != null) App.own = d.own;
      ro.observe(stage); $('wait').hidden = true; App.ready = true;
      if (!navigator.webdriver && !d?.id && !matchMedia('(prefers-reduced-motion:reduce)').matches) play(true);
    };
    const hot = window.claude?.hot; hot?.snapshot?.(() => ({ id: App.f?.id, t: App.t, own: App.own }));
    hot?.ready ? hot.ready(start) : start(hot?.data);
  }
}
