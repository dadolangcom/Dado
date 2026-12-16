// A page's frames at fixed virtual times in headless Chrome, on the virtual
// clock the native tools/anim_snap runs (vclock.mjs): frames every 16 ms from
// 0; at each requested time (rounded up to a frame) a screenshot.
//
// usage: node tools/oracle/anim_frames.mjs page.html out_dir t1 [t2 …] [--size WxH]
//
// Writes out_dir/<page>-<t>.png (deviceScaleFactor 1) and out_dir/<page>-<t>.json
// (every element's border box, as getBoundingClientRect gives it: transformed).
import puppeteer from 'puppeteer-core';
import path from 'path';
import fs from 'fs';
import { CLOCK, freezeTimeline } from './vclock.mjs';

const argv = process.argv.slice(2);
let width = 800, height = 600;
const pos = [];
for (let i = 0; i < argv.length; i++) {
  if (argv[i] === '--size') { const [w, h] = argv[++i].split('x').map(Number); width = w; height = h; }
  else pos.push(argv[i]);
}
const [pagePath, outDir, ...times] = pos;
if (!pagePath || !outDir || times.length === 0) {
  console.error('usage: node anim_frames.mjs page.html out_dir t1 [t2 …] [--size WxH]');
  process.exit(2);
}
fs.mkdirSync(outDir, { recursive: true });
const stem = path.basename(pagePath, '.html');
const FRAME_MS = 16;

const browser = await puppeteer.launch({
  executablePath: process.env.CHROME || '/usr/bin/google-chrome',
  headless: true,
  args: ['--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--font-render-hinting=none',
         '--force-color-profile=srgb', '--disable-lcd-text'],
});
const page = await browser.newPage();
page.on('console', (m) => console.log(`console.${m.type()}: ${m.text()}`));
page.on('pageerror', (e) => console.log(`pageerror: ${e.message}`));
await page.setViewport({ width, height, deviceScaleFactor: 1 });
await page.evaluateOnNewDocument(CLOCK);
await freezeTimeline(page);
await page.goto('file://' + path.resolve(pagePath), { waitUntil: 'load' });

for (const ts of times) {
  const t = Number(ts);
  let now = await page.evaluate(() => window.__now());
  while (now < t) now = await page.evaluate((m) => window.__frame(m), FRAME_MS);
  const file = path.join(outDir, `${stem}-${t}`);
  await page.screenshot({ path: file + '.png' });
  const boxes = await page.evaluate(() => {
    const out = [];
    for (const el of document.querySelectorAll('body *')) {
      const r = el.getBoundingClientRect();
      out.push({ tag: el.tagName.toLowerCase(), id: el.id || undefined, rect: [r.x, r.y, r.width, r.height].map((v) => Math.round(v * 100) / 100) });
    }
    return out;
  });
  fs.writeFileSync(file + '.json', JSON.stringify(boxes, null, 1));
  console.log(`wrote ${file}.png (t = ${now})`);
}
await browser.close();
