// Full-size stills of storyboard frames (or any page with ?n=<frame>#frame-<n>).
// usage: node stills.cjs <page-path> <n1,n2,...> <out-dir> [port]
// e.g.   node stills.cjs aaft-placements/storyboard.html 3,4,5 /tmp/stills
// The &n= query forces a real reload per frame (a hash-only change does not reload).
const path = require('path');
const os = require('os');
const fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || path.join(os.homedir(), 'digitaltwin/node_modules/playwright-core'));

const [page, list, out, port = '3457'] = process.argv.slice(2);
if (!page || !list || !out) { console.error('usage: node stills.cjs <page-path> <n1,n2,...> <out-dir> [port]'); process.exit(1); }

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const n of list.split(',')) {
    await p.goto(`http://localhost:${port}/${page}?still&n=${n}#frame-${n}`, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(400);
    const f = path.join(out, `frame-${n}.png`);
    await p.screenshot({ path: f });
    console.log('shot', f);
  }
  await b.close();
})();
