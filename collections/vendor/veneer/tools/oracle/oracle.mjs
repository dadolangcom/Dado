// The layout oracle: renders an HTML file in headless Chrome and writes
//   <out>.png   — a screenshot at the given viewport
//   <out>.json  — every element's border box, plus each text node's line boxes
// so Veneer's layout can be compared with a real browser numerically.
//
// usage: node oracle.mjs <page.html> <out-prefix> [width=800] [height=600]
import puppeteer from 'puppeteer-core';
import path from 'path';
import fs from 'fs';

const [page_path, out, w = '800', h = '600'] = process.argv.slice(2);
if (!page_path || !out) {
  console.error('usage: node oracle.mjs <page.html> <out-prefix> [width] [height]');
  process.exit(2);
}
const width = parseInt(w, 10), height = parseInt(h, 10);
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME || '/usr/bin/google-chrome',
  headless: true,
  args: ['--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--font-render-hinting=none',
         '--force-color-profile=srgb', '--disable-lcd-text'],
});
const page = await browser.newPage();
await page.setViewport({ width, height, deviceScaleFactor: 1 });
await page.goto('file://' + path.resolve(page_path), { waitUntil: 'load' });
// Web fonts (@font-face) finish loading before anything is measured.
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: out + '.png' });
const boxes = await page.evaluate(() => {
  const r = (b) => [b.x, b.y, b.width, b.height].map((v) => Math.round(v * 100) / 100);
  const out = [];
  let id = 0;
  const walk = (el, depth) => {
    const cs = getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    const entry = { id: id++, depth, tag: el.tagName.toLowerCase(), cls: el.getAttribute('class') || undefined,
                    display: cs.display, rect: r(rect), text: [] };
    for (const n of el.childNodes) {
      if (n.nodeType === 3 && n.data.trim() !== '') {
        const range = document.createRange();
        range.selectNodeContents(n);
        entry.text.push({ data: n.data.slice(0, 40), lines: [...range.getClientRects()].map(r) });
      }
    }
    if (entry.text.length === 0) delete entry.text;
    out.push(entry);
    // An <svg> is a replaced element natively (svg/): its descendants have no boxes.
    if (el.namespaceURI === 'http://www.w3.org/2000/svg') return;
    for (const c of el.children) walk(c, depth + 1);
  };
  walk(document.documentElement, 0);
  return out;
});
fs.writeFileSync(out + '.json', JSON.stringify(boxes, null, 1));
await browser.close();
console.log(`wrote ${out}.png and ${out}.json (${boxes.length} elements)`);
