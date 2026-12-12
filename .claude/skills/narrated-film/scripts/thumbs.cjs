// Export YouTube thumbnails (1280×720 PNG) from a thumbnails/<name>_thumb.html page that shows one concept per ?v=.
// usage: node thumbs.cjs <page under the repo root> <out prefix> [concepts=a,b,c] [port=3457]
// e.g.   node thumbs.cjs thumbnails/interview_prep_thumb.html thumbnails/interview_prep_thumb
//        -> thumbnails/interview_prep_thumb_a.png, _b.png, _c.png
const path = require('path'), os = require('os');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || path.join(os.homedir(), 'digitaltwin/node_modules/playwright-core'));
const [page, prefix, list = 'a,b,c', port = '3457'] = process.argv.slice(2);
if (!page || !prefix) { console.log('usage: node thumbs.cjs <page> <out prefix> [a,b,c] [port]'); process.exit(1); }
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 } }), errs = [];
  p.on('pageerror', e => errs.push(e.message));
  for (const v of list.split(',')) {
    await p.goto(`http://localhost:${port}/${page}?v=${v}`, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: `${prefix}_${v}.png`, clip: { x: 0, y: 0, width: 1280, height: 720 } });
    console.log('saved', `${prefix}_${v}.png`);
  }
  console.log('page errors', JSON.stringify(errs));
  await b.close();
})();
