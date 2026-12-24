// Soundtrack is synthesised, never sampled: one stereo buffer per film, baked offline,
// so it stays in step with the picture wherever you scrub.
const Sound = {
  cache: {},
  async bake(f, rate = 44100) {
    const c = new OfflineAudioContext(2, Math.ceil(f.dur * rate), rate), out = c.createDynamicsCompressor(), D = f.dur;
    out.threshold.value = -14; out.ratio.value = 4;
    const master = c.createGain(); master.gain.setValueAtTime(0, 0); master.gain.linearRampToValueAtTime(2.1, 1.2); master.gain.setValueAtTime(2.1, D - 2); master.gain.linearRampToValueAtTime(0, D);
    out.connect(master).connect(c.destination);
    // Hall: decaying seeded noise
    const ir = c.createBuffer(2, rate * 3, rate); for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); let s = 7 + ch; for (let i = 0; i < d.length; i++) { s = (s * 16807) % 2147483647; d[i] = (s / 1073741823 - 1) * Math.pow(1 - i / d.length, 3); } }
    const hall = c.createConvolver(); hall.buffer = ir; const wet = c.createGain(); wet.gain.value = .5; hall.connect(wet).connect(out);
    // Fluid bed: low filtered noise that swells
    const nb = c.createBuffer(1, rate * 4, rate), nd = nb.getChannelData(0); let s = 3; for (let i = 0; i < nd.length; i++) { s = (s * 16807) % 2147483647; nd[i] = s / 1073741823 - 1; }
    const noise = (g0, freq, q) => { const n = c.createBufferSource(); n.buffer = nb; n.loop = true; const bp = c.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = freq; bp.Q.value = q; const g = c.createGain(); g.gain.value = g0; n.connect(bp).connect(g).connect(out); n.start(); return { bp, g }; };
    noise(.16, 130, .7);
    // Pad
    [0, 7, 12, 16].forEach((st, i) => [-5, 5].forEach(det => { const o = c.createOscillator(), g = c.createGain(), p = c.createStereoPanner(), lp = c.createBiquadFilter(); o.type = i ? 'triangle' : 'sine'; o.frequency.value = f.root / (i ? 1 : 1) * Math.pow(2, st / 12) / (i === 0 ? 2 : 1); o.detune.value = det; lp.frequency.value = 700; p.pan.value = det / 8; g.gain.value = (f.tone ? .018 : .035) * (i ? 1 : 2); for (let t = 0; t < D; t += 4) g.gain.linearRampToValueAtTime(g.gain.value * (.7 + .5 * rnd(t + i)), t + 4); o.connect(lp).connect(g).connect(p); p.connect(out); p.connect(hall); o.start(); }));
    // Whoosh into each caption
    const wh = noise(0, 400, 1.2); for (const [t] of f.beats) if (t > 1) { const g = wh.g.gain, q = wh.bp.frequency; g.setValueAtTime(0, t - .8); g.linearRampToValueAtTime(.13, t); g.linearRampToValueAtTime(0, t + 1.4); q.setValueAtTime(250, t - .8); q.exponentialRampToValueAtTime(1300, t + .1); q.exponentialRampToValueAtTime(300, t + 1.4); }
    // Bead hits
    f.hits().forEach(([t, st, v], i) => { const o = c.createOscillator(), m = c.createOscillator(), mg = c.createGain(), g = c.createGain(), p = c.createStereoPanner(), fr = f.root * 2 * Math.pow(2, st / 12); o.frequency.value = fr; m.frequency.value = fr * 2.76; mg.gain.setValueAtTime(fr * .9, t); mg.gain.exponentialRampToValueAtTime(1, t + .12); m.connect(mg).connect(o.frequency); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v * .16, t + .004); g.gain.exponentialRampToValueAtTime(.0001, t + .7); p.pan.value = rnd(i) * 1.4 - .7; o.connect(g).connect(p); p.connect(out); p.connect(hall); for (const q of [o, m]) { q.start(t); q.stop(t + .75); } });
    // Fourier: you hear the wheels. Each harmonic fades in as its wheel does.
    if (f.tone) for (let k = 0; k < 15; k++) { const o = c.createOscillator(), g = c.createGain(); o.frequency.value = f.root * (2 * k + 1); for (let t = 0; t <= D; t += .1) g.gain.linearRampToValueAtTime(.085 / (2 * k + 1) * clamp(f.par.at(t) - k), t || .001); o.connect(g).connect(out); o.start(); }
    return c.startRendering();
  },
  async on() {
    this.ctx ??= new (window.AudioContext || window.webkitAudioContext)();
    if (this.ctx.state === 'suspended') await this.ctx.resume();
  },
  stop() { try { this.src?.stop(); } catch { } this.src = null; this.osc?.stop(); this.osc = null; },
  // While the viewer holds the wheel count, swap the baked track for a live tone with that many harmonics
  async play(f, t, own) {
    this.stop(); const id = this.tick = (this.tick || 0) + 1;
    if (f.tone && own != null) {
      const n = 2 * Math.round(own), im = new Float32Array(n + 1); for (let k = 1; k < n; k += 2) im[k] = 1 / k;
      const o = this.osc = this.ctx.createOscillator(), g = this.ctx.createGain(); o.setPeriodicWave(this.ctx.createPeriodicWave(new Float32Array(n + 1), im, { disableNormalization: true })); o.frequency.value = f.root; g.gain.value = .1; o.connect(g).connect(this.ctx.destination); o.start(); return;
    }
    const buf = await (this.cache[f.id] ??= this.bake(f)); if (id !== this.tick) return;
    const now = App.t; const s = this.src = this.ctx.createBufferSource(); s.buffer = buf; s.connect(this.ctx.destination); s.start(0, Math.min(now, f.dur - .01));
  }
};
