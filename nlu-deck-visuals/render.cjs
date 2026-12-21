// Render a slide visual to PNG: node render.cjs <page.html> [scale=3]
// Screenshots #shot with a transparent background, so the rounded window corners stay clean on the slide.
const path = require('path'), os = require('os'), fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || path.join(os.homedir(), 'digitaltwin/node_modules/playwright-core'));
const [page, scale = '3'] = process.argv.slice(2);
if (!page) { console.log('usage: node render.cjs <page.html> [scale]'); process.exit(1); }
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1000 }, deviceScaleFactor: +scale });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('failed: ' + r.url()));
  await p.goto('file://' + path.resolve(page), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const out = path.join(path.dirname(path.resolve(page)), 'out', path.basename(page, '.html') + '.png');
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const el = p.locator('#shot');
  // Report anything that spills out of the frame (text cut off at the bottom).
  const over = await p.evaluate(() => { const f = document.querySelector('#shot').getBoundingClientRect(); return [...document.querySelectorAll('#shot *')].filter(e => e.getBoundingClientRect().bottom > f.bottom + 1 && e.offsetParent).map(e => e.className || e.tagName).slice(0, 8); });
  await el.screenshot({ path: out, omitBackground: true });
  console.log(out, over.length ? 'overflow: ' + over.join(', ') : 'fits', errs.length ? JSON.stringify(errs) : '');
  await b.close();
})();
