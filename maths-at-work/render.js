// Exports the films as video: node render.js <film id> [--size 1920x1080] [--fps 30] [--out dir] [--from s --to s] [--gpu] [--page exam.html]
// Writes <id>.mp4 (clean picture + soundtrack), <id>.wav, <id>.srt and <id>.ass (title, live readout, captions).
// --gpu uses the graphics card; without it, frames are drawn in software (slow but works anywhere).
// Needs playwright and ffmpeg. Set THREE_JS to a local three.min.js (0.159.0) to work offline.
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const id = process.argv[2], [W, H] = arg('size', '1920x1080').split('x').map(Number), FPS = +arg('fps', 30), out = path.resolve(arg('out', 'renders'));
const stamp = (t, sep, d) => { const p = (n, l = 2) => String(n).padStart(l, '0'), u = Math.round(t * 10 ** d); const f = u % 10 ** d, s = Math.floor(u / 10 ** d); return `${p(s / 3600 | 0)}:${p((s / 60 | 0) % 60)}:${p(s % 60)}${sep}${p(f, d)}`; };
(async () => {
  fs.mkdirSync(out, { recursive: true }); const file = e => path.join(out, `${id}.${e}`);
  const b = await chromium.launch({ args: process.argv.includes('--gpu') ? ['--enable-gpu', '--ignore-gpu-blocklist'] : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 640, height: 360 } });
  p.on('pageerror', e => { console.error(e); process.exit(1); });
  if (process.env.THREE_JS) await p.route('**/three.min.js', r => r.fulfill({ path: process.env.THREE_JS, contentType: 'text/javascript' }));
  await p.goto('file://' + path.join(__dirname, arg('page', 'index.html')) + '#' + id); await p.waitForFunction('App.ready');
  const f = await p.evaluate(([W, H]) => { document.body.classList.add('export'); App.size(W, H, 1); Stage.foot = .14; return { id: App.f.id, name: App.f.name, ask: App.f.ask, dur: App.f.dur, beats: App.f.beats }; }, [W, H]);
  if (f.id !== id) throw Error('No film called ' + id);
  // Sound first
  const pcm = Buffer.from(await p.evaluate(async () => {
    const a = await Sound.bake(App.f, 48000), L = a.getChannelData(0), R = a.getChannelData(1), o = new Int16Array(L.length * 2);
    for (let i = 0; i < L.length; i++) { o[2 * i] = clamp(L[i], -1, 1) * 32767; o[2 * i + 1] = clamp(R[i], -1, 1) * 32767; }
    const u = new Uint8Array(o.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s);
  }), 'base64');
  const h = Buffer.alloc(44); h.write('RIFF', 0); h.writeUInt32LE(36 + pcm.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(2, 22); h.writeUInt32LE(48000, 24); h.writeUInt32LE(192000, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(pcm.length, 40);
  fs.writeFileSync(file('wav'), Buffer.concat([h, pcm]));
  // Picture
  const from = +arg('from', 0), to = +arg('to', f.dur), n0 = Math.round(from * FPS), n1 = Math.round(to * FPS), reads = [];
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', FPS, '-i', '-', '-ss', from, '-i', file('wav'), '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-crf', '17', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', file('mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((r, j) => ff.on('close', c => c ? j(Error('ffmpeg ' + c)) : r()));
  for (let n = n0; n < n1; n++) {
    const [img, read] = await p.evaluate(t => { App.t = t; App.render(); return [Stage.canvas.toDataURL('image/jpeg', .96).slice(23), App.read]; }, n / FPS);
    if (!ff.stdin.write(Buffer.from(img, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (reads.at(-1)?.s !== read) reads.push({ s: read, a: n / FPS }); reads.at(-1).b = (n + 1) / FPS;
    if ((n - n0) % 300 === 0) console.log(id, n - n0, '/', n1 - n0);
  }
  ff.stdin.end(); await done; await b.close();
  const ends = f.beats.map((x, i) => f.beats[i + 1]?.[0] ?? f.dur);
  fs.writeFileSync(file('srt'), f.beats.map(([t, s], i) => `${i + 1}\n${stamp(t, ',', 3)} --> ${stamp(ends[i], ',', 3)}\n${s}\n`).join('\n'));
  const L = (a, z, st, s) => `Dialogue: 0,${stamp(a, '.', 2).slice(1)},${stamp(z, '.', 2).slice(1)},${st},,0,0,0,,${s}`, k = Math.min(W, H) / 1080;
  const sty = (n, size, bold, al, v) => `Style: ${n},Familjen Grotesk,${Math.round(size * k)},&H00DDEEFB,&H00DDEEFB,&H00130A26,&H80130A26,${bold},0,0,0,100,100,0,0,1,${2 * k},${2 * k},${al},${Math.round(64 * k)},${Math.round(64 * k)},${Math.round(v * k)},1`;
  fs.writeFileSync(file('ass'), `[Script Info]\nScriptType: v4.00+\nPlayResX: ${W}\nPlayResY: ${H}\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n${sty('Title', f.ask ? 62 : 78, -1, 7, f.ask ? 60 : 48)}\n${sty('Read', 40, 0, 7, 134)}\n${sty('Ask', 40, 0, 7, 150).replace(/,(\d+),(\d+),(\d+),1$/, `,$1,${Math.round(W * (W > H ? .69 : .06))},$3,1`)}\n${sty('Cap', 50, 0, 2, 56).replace('&H00130A26', '&H401D103A').replace(/,0,0,1,[^,]+,[^,]+,2,/, `,0,0,3,${14 * k},0,2,`)}\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n` +
    [L(0, f.dur, 'Title', f.name), ...reads.map(r => L(r.a, r.b, f.ask ? 'Ask' : 'Read', f.ask ? `${f.ask}\\N\\N{\\b1}${r.s}` : r.s)), ...f.beats.map(([t, s], i) => L(t, ends[i], 'Cap', s))].join('\n') + '\n');
  console.log(id, 'done');
})().catch(e => { console.error(e); process.exit(1); });
