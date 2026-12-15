// Export the banner SVGs to PNG with headless Chromium (exact font rendering).
// Usage: node render.cjs [chromium-executable]   (needs playwright or playwright-core)
// Writes png/<name>-1500x500.png and png/<name>-3000x1000.png, and prints the
// bounding box of every text element so overlaps can be checked.
const path = require('path');
const fs = require('fs');
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('playwright-core')); }

const ROOT = __dirname;
const names = ['satwork-banner-a', 'satwork-banner-b'];

(async () => {
  const launch = { args: ['--headless=new', '--disable-gpu'] };
  if (process.argv[2]) launch.executablePath = process.argv[2];
  const browser = await chromium.launch(launch);
  fs.mkdirSync(path.join(ROOT, 'png'), { recursive: true });
  for (const name of names) {
    const svg = fs.readFileSync(path.join(ROOT, 'source', `${name}.svg`), 'utf8');
    const html = `<!doctype html><html><head><style>html,body{margin:0;background:#080808}svg{display:block}</style></head><body>${svg}</body></html>`;
    for (const scale of [1, 2]) {
      const page = await browser.newPage({ viewport: { width: 1500, height: 500 }, deviceScaleFactor: scale });
      await page.setContent(html, { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(300);
      const out = path.join(ROOT, 'png', `${name}-${1500 * scale}x${500 * scale}.png`);
      await page.screenshot({ path: out, clip: { x: 0, y: 0, width: 1500, height: 500 } });
      if (scale === 1) {
        const boxes = await page.evaluate(() => [...document.querySelectorAll('text')].map(t => {
          const b = t.getBBox();
          return { text: t.textContent.slice(0, 40), x0: Math.round(b.x), y0: Math.round(b.y), x1: Math.round(b.x + b.width), y1: Math.round(b.y + b.height) };
        }));
        const fontsOk = await page.evaluate(() => [...document.fonts].map(f => `${f.family}:${f.status}`));
        console.log(name, JSON.stringify(fontsOk));
        for (const b of boxes) console.log('  ', JSON.stringify(b));
      }
      console.log('wrote', path.relative(ROOT, out));
      await page.close();
    }
  }
  await browser.close();
})();
