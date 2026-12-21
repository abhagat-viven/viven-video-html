// How the music sits under the voices, measured: renders the film's music and voices as separate offline stems
// (the same scheduleMusic envelope the film plays) and reports, per beat, the music level in gaps and under voice,
// how far the voices clear the music, and the biggest 0.25 s jumps in the music.
// usage: node stems.cjs <film-folder> [port=3457]
// Read it like this: "voice − music" median 13–17 dB keeps words clear on a noisy floor; "gap − voice" over ~3 dB
// is heard as the music pumping up and down between lines (round-6 note on the bhakti film).
// Levels are mono 8 kHz RMS, so they read lower than LUFS; compare them with each other, not with a meter.
const path = require('path'), os = require('os');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || path.join(os.homedir(), 'digitaltwin/node_modules/playwright-core'));
const [film, port = '3457'] = process.argv.slice(2);
if (!film) { console.error('usage: node stems.cjs <film-folder> [port]'); process.exit(1); }
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  p.on('pageerror', e => console.error('page error', e.message));
  await p.goto(`http://localhost:${port}/${film}/index.html?flash=0&fs=0&loop=0`, { waitUntil: 'networkidle' });
  await p.waitForFunction(() => typeof S !== 'undefined' && S.ready, null, { timeout: 30000 });
  const r = await p.evaluate(async () => {
    const sr = 8000, N = Math.ceil(TL.end * sr);
    const mus = new OfflineAudioContext(1, N, sr);
    S.ctx = mus; S.base = 0; S.musicOut = mus.createGain(); S.musicOut.connect(mus.destination); scheduleMusic(0);
    const m = (await mus.startRendering()).getChannelData(0);
    const voc = new OfflineAudioContext(1, N, sr);
    for (const v of S.voice){ if (!S.buffers[v.id]) continue; const s = voc.createBufferSource(); s.buffer = S.buffers[v.id]; s.connect(voc.destination); s.start(v.t); }
    const vv = (await voc.startRendering()).getChannelData(0);
    const hop = sr / 4, out = [];
    for (let i = 0; i + hop <= N; i += hop){ let a = 0, c = 0; for (let j = i; j < i + hop; j++){ a += m[j]*m[j]; c += vv[j]*vv[j]; }
      out.push([i/sr, 10*Math.log10(a/hop + 1e-12), 10*Math.log10(c/hop + 1e-12)]); }
    return { out, beats: TL.beats.map(b => [b.id, b.start]), end: TL.end };
  });
  await b.close();
  const med = a => { if (!a.length) return NaN; const s = [...a].sort((x, y) => x - y); return s[Math.floor(s.length/2)]; };
  const pct = (a, q) => { const s = [...a].sort((x, y) => x - y); return s[Math.floor(s.length*q)]; };
  const f = x => isNaN(x) ? '    -' : x.toFixed(1).padStart(5);
  const beats = r.beats.concat([['end', r.end]]);
  console.log('beat | music in gaps | under voice | gap − voice | voice − music (5th pct / median)');
  for (let i = 0; i < beats.length - 1; i++){
    const [id, s] = beats[i], e = beats[i + 1][1];
    const rows = r.out.filter(([t]) => t >= s && t < e && t > 1.2 && t < r.end - 3);
    const vo = rows.filter(x => x[2] > -30), gp = rows.filter(x => x[2] <= -60), d = vo.map(x => x[2] - x[1]);
    console.log(`${String(id).padStart(4)} |         ${f(med(gp.map(x => x[1])))} |       ${f(med(vo.map(x => x[1])))} |       ${f(med(gp.map(x => x[1])) - med(vo.map(x => x[1])))} | ${d.length ? f(pct(d, .05)) + ' / ' + f(med(d)) : '    -'}`);
  }
  const jumps = r.out.slice(1).map((x, i) => [x[0], Math.abs(x[1] - r.out[i][1])]).filter(([t]) => t > 1.2 && t < r.end - 3).sort((a, b) => b[1] - a[1]).slice(0, 6);
  console.log('biggest 0.25 s music jumps:', jumps.map(([t, d]) => `${t.toFixed(2)} s ${d.toFixed(1)} dB`).join(' · '));
})();
