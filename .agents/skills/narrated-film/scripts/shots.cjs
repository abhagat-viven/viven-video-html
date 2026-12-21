// Stills of a film at chosen times (no playback): node shots.cjs <film> <out dir> <t1> <t2> ...
// Loads index.html?t=<t>, waits for S.ready, hides the gate and hints, saves t<time>.jpg, prints page errors.
// Use it for a quick look at many moments; use play.cjs for real-time frames through a transition.
const path = require('path'), os = require('os'), fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || path.join(os.homedir(), 'digitaltwin/node_modules/playwright-core'));
const [film, out, ...ts] = process.argv.slice(2);
if (!film || !out || !ts.length) { console.log('usage: node shots.cjs <film> <out dir> <t1> [t2 ...]'); process.exit(1); }
fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } }), errs = [];
  p.on('pageerror', e => errs.push(e.message));
  for (const t of ts) {
    await p.goto(`http://localhost:3457/${film}/index.html?fs=0&t=${t}`, { waitUntil: 'networkidle' });
    await p.waitForFunction(() => typeof S !== 'undefined' && S.ready, null, { timeout: 30000 });
    await p.evaluate(() => { for (const id of ['gate', 'hints']) document.getElementById(id)?.classList.add('hidden'); });
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(out, `t${String(t).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 75 });
  }
  console.log('page errors', JSON.stringify(errs));
  await b.close();
})();
