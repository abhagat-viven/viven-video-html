// Real-time playback check for a film: presses Space, grabs frames named with film time, prints page errors.
// usage: node play.cjs <film-folder> <start-t> <frames> <ms-apart> [out-dir] [port]
// e.g.   node play.cjs aaft-placements 96 24 400
const path = require('path');
const os = require('os');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || path.join(os.homedir(), 'digitaltwin/node_modules/playwright-core'));

const [film, t = '0', n = '20', gap = '400', out = path.join(os.tmpdir(), 'film-frames'), port = '3457'] = process.argv.slice(2);
if (!film) { console.error('usage: node play.cjs <film-folder> <start-t> <frames> <ms-apart> [out-dir] [port]'); process.exit(1); }

(async () => {
  require('fs').mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto(`http://localhost:${port}/${film}/index.html?t=${t}&flash=0&fs=0`, { waitUntil: 'networkidle' });
  await p.waitForFunction(() => typeof S !== 'undefined' && S.ready, null, { timeout: 20000 });
  await p.keyboard.press('Space');
  for (let i = 0; i < +n; i++) {
    await p.waitForTimeout(+gap);
    const ft = await p.evaluate(() => (typeof T === 'function' ? T() : 0).toFixed(2));
    await p.screenshot({ path: path.join(out, `f${String(i).padStart(2, '0')}_${ft}.jpg`), type: 'jpeg', quality: 60 });
  }
  console.log('frames in', out);
  console.log('page errors', JSON.stringify(errs));
  await b.close();
})();
