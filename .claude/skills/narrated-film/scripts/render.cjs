// Render a narrated film to MP4 without screen recording: frames on a stepped clock (every WAAPI animation and any
// <video> held at the frame's time), plus the film's own audio (voices, music bed with its envelope, sound effects)
// mixed offline in the page. Deterministic: no dropped frames, no cursor or browser chrome.
// usage: node render.cjs <film-folder> <out.mp4> [fps=30] [from=0] [to=end] [port=3457]
// e.g.   node .claude/skills/narrated-film/scripts/render.cjs bhakti-donate bhakti-donate/deliverables/film.mp4
// Needs the repo served on the port (launch config `twincafe`) and ffmpeg on PATH. ~2-8 min for 90 s at 30 fps.
// Works with the shared engine (S, seek, runCues, runTickers, scheduleMusic, sfx, TL, world).
const path = require('path'), os = require('os'), fs = require('fs'), { spawn } = require('child_process');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || path.join(os.homedir(), 'digitaltwin/node_modules/playwright-core'));
const [film, out, fpsA = '30', fromA = '0', toA = '', port = '3457'] = process.argv.slice(2);
if (!film || !out){ console.error('usage: node render.cjs <film-folder> <out.mp4> [fps] [from] [to] [port]'); process.exit(1); }
const fps = +fpsA, URL = `http://localhost:${port}/${film}/index.html?flash=0&fs=0&loop=0`;

async function open(b){
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('page error:', e.message));
  await p.goto(URL, { waitUntil: 'networkidle' });
  await p.waitForFunction(() => typeof S !== 'undefined' && S.ready, null, { timeout: 30000 });
  return p;
}

(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--hide-scrollbars'] });

  // 1 · audio: rebuild the scenes with sfx() recording its calls, then mix everything in an OfflineAudioContext
  const pa = await open(b);
  const wavB64 = await pa.evaluate(async () => {
    const calls = []; window.sfx = (name, t, o = {}) => calls.push([name, t, o.gain ?? .35, o.dur ?? null]);
    seek(0);
    const sr = 48000, off = new OfflineAudioContext(2, Math.ceil(TL.end * sr), sr);
    S.ctx = off; S.base = 0; S.musicOut = off.createGain(); S.musicOut.connect(off.destination); S.sources = [];
    scheduleMusic(0);
    for (const v of S.voice){ const buf = S.buffers[v.id]; if (!buf) continue;
      const s = off.createBufferSource(); s.buffer = buf; s.connect(off.destination); s.start(v.t); }
    for (const [name, t, gain, dur] of calls){ const buf = S.sfx[name]; if (!buf) continue;
      const s = off.createBufferSource(), g = off.createGain(); s.buffer = buf; s.connect(g).connect(off.destination);
      g.gain.setValueAtTime(gain, t); s.start(t);
      if (dur){ g.gain.setValueAtTime(gain, t + Math.max(0, dur - .08)); g.gain.linearRampToValueAtTime(.0001, t + dur); s.stop(t + dur + .02); } }
    const r = await off.startRendering(), n = r.length, L = r.getChannelData(0), R = r.getChannelData(1);
    const buf = new ArrayBuffer(44 + n * 4), d = new DataView(buf), w = (o, s) => [...s].forEach((c, i) => d.setUint8(o + i, c.charCodeAt(0)));
    w(0, 'RIFF'); d.setUint32(4, 36 + n * 4, true); w(8, 'WAVEfmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 2, true);
    d.setUint32(24, sr, true); d.setUint32(28, sr * 4, true); d.setUint16(32, 4, true); d.setUint16(34, 16, true); w(36, 'data'); d.setUint32(40, n * 4, true);
    let peak = 0; for (let i = 0; i < n; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
    const k = peak > .98 ? .98 / peak : 1;   // never clip
    for (let i = 0; i < n; i++){ d.setInt16(44 + i * 4, Math.max(-1, Math.min(1, L[i] * k)) * 32767, true); d.setInt16(46 + i * 4, Math.max(-1, Math.min(1, R[i] * k)) * 32767, true); }
    const u8 = new Uint8Array(buf); let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    console.log('sfx calls', calls.length, 'peak', peak.toFixed(3));
    return btoa(s);
  });
  const wav = out.replace(/\.mp4$/, '.wav'); fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(wav, Buffer.from(wavB64, 'base64')); await pa.close();
  console.log('audio', wav);

  // 2 · frames: a stepped clock; new animations are paused and placed by hand each frame
  const p = await open(b);
  const end = await p.evaluate(async () => {
    ['gate', 'hints', 'dbg'].forEach(id => { const e = document.getElementById(id); if (e) e.style.display = 'none'; });
    await Promise.all((typeof IMG === 'object' ? Object.values(IMG) : []).map(u => { const i = new Image(); i.src = u; return i.decode().catch(() => {}); }));
    // videos load whole, as blobs: a server without byte ranges (python http.server) leaves them unseekable, stuck on frame 0
    const blobs = {};
    const asBlob = async v => { const s = v.querySelector('source'); if (!s) return; const u = s.getAttribute('src');
      blobs[u] = blobs[u] || URL.createObjectURL(await (await fetch(u)).blob());
      v.querySelectorAll('source').forEach(x => x.remove()); v.src = blobs[u]; v.load(); };
    window.__vids = [];
    new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType !== 1) return;
      (n.matches('video') ? [n] : [...n.querySelectorAll('video')]).forEach(v => __vids.push(asBlob(v))); }))).observe(world, { childList: true, subtree: true });
    window.__born = new Map(); window.__done = new WeakSet();
    window.__step = async t => {
      S.seekT = t; runCues(t, false);
      if (__vids.length){ await Promise.all(__vids.splice(0)); await Promise.all([...document.querySelectorAll('video')].map(v => v.readyState >= 2 ? null :
        new Promise(r => { v.addEventListener('loadeddata', r, { once: true }); setTimeout(r, 5000); }))); }
      runTickers(t, false);
      for (const a of document.getAnimations()){
        if (__done.has(a)) continue;
        if (!__born.has(a)) __born.set(a, t);
        a.pause(); const ct = (t - __born.get(a)) * 1000, endT = a.effect.getComputedTiming().endTime;
        if (ct >= endT){ a.finish(); __done.add(a); __born.delete(a); } else a.currentTime = ct;
      }
      // the twin's video: wait until it shows the frame vidSync asked for
      await Promise.all([...document.querySelectorAll('video')].map(v => v.seeking ? new Promise(r => v.addEventListener('seeked', r, { once: true })) :
        (v.readyState >= 2 ? null : new Promise(r => { v.addEventListener('loadeddata', r, { once: true }); setTimeout(r, 3000); }))));
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    };
    return TL.end;
  });
  const t0 = +fromA, t1 = toA ? +toA : end, N = Math.round((t1 - t0) * fps);
  if (t0 > 0) await p.evaluate(t => seek(t), t0);   // partial renders: land on t0 the way a jump does
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-f', 'image2pipe', '-c:v', 'mjpeg', '-i', '-',
    '-ss', String(t0), '-t', String(t1 - t0), '-i', wav,
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(fps),
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const started = Date.now();
  for (let i = 0; i < N; i++){
    const t = t0 + i / fps;
    await p.evaluate(t => __step(t), t);
    const jpg = await p.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % (fps * 5) === 0) console.log(`frame ${i}/${N} · t ${t.toFixed(1)} · ${((Date.now() - started) / 1000).toFixed(0)} s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('done', out);
})();
