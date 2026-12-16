// The dashboard's scripted session (examples/dashboard/main.dado `--session`),
// replayed in headless Chrome so its frames can be compared with the native ones.
//
// usage: node tools/oracle/dash_session.mjs <out_dir> [page.html] [--native <dir>]
//
// Writes <out_dir>/step-NN-*.png (1440x900, deviceScaleFactor 1) and
// <out_dir>/step-NN-*.json (every element's border box and text line boxes, as
// oracle.mjs writes them, plus the active element and the pointer), then the
// final checks main.dado makes. With --native it runs dash_compare.py over the
// two directories (mean abs diff, % pixels > 40, a diff mask per step, box shifts).
//
// Semantics follow main.dado exactly:
//  - time is simulated: a virtual clock replaces setTimeout/setInterval/
//    requestAnimationFrame/performance.now/Date.now, starts at 0 when the page
//    opens and advances one 16 ms "frame" at a time, running due timers in order;
//    CSS animations and transitions are seeked to it every frame (vclock.mjs);
//  - a click aims at the centre of the first match's border box (taken from
//    Chrome's own layout): move, frame, press, frame, release, frame;
//  - a hover is a move with no frame of its own;
//  - a context click is a click with the right button (contextmenu);
//  - typing clicks the field first, then one character per frame (key down/up);
//  - a key press is down + up, then one frame; Ctrl+Enter holds Control;
//  - every step then advances `after` ms (100 unless the step says), at least a frame.
import puppeteer from 'puppeteer-core';
import path from 'path';
import fs from 'fs';
import { spawnSync } from 'child_process';
import { fileURLToPath } from 'url';
import { CLOCK, freezeTimeline } from './vclock.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
let native = null;
const pos = [];
for (let i = 0; i < argv.length; i++) {
  if (argv[i] === '--native') native = argv[++i];
  else pos.push(argv[i]);
}
const [outDir, pagePath = path.join(here, '../../examples/dashboard/index.html')] = pos;
if (!outDir) {
  console.error('usage: node dash_session.mjs <out_dir> [page.html] [--native <dir>]');
  process.exit(2);
}
fs.mkdirSync(outDir, { recursive: true });

const WIDTH = 1440, HEIGHT = 900, FRAME_MS = 16;

// ── the steps (main.dado session_steps) ─────────────────────────────────────
const look = (png, ms, what) => ({ png, act: 'look', after: ms, what });
const click = (png, sel, what) => ({ png, act: 'click', sel, after: 100, what });
const hover = (png, sel, what) => ({ png, act: 'hover', sel, after: 100, what });
const typed = (png, sel, keys, what) => ({ png, act: 'type', sel, keys, after: 100, what });
const key = (png, k, ctrl, what) => ({ png, act: 'key', keys: k, ctrl, after: 100, what });
const context = (png, sel, what) => ({ png, act: 'context', sel, after: 100, what });
// A drag across `sel`'s border box through waypoints given as fractions of it
// ("fx,fy fx,fy …"): move to the first, press, then each later waypoint in 4
// moves (one frame each, points rounded to whole px), release.
const drag = (png, sel, path, what) => ({ png, act: 'drag', sel, path, after: 100, what });
// A step that waits `ms` after its input instead of 100.
const wait = (st, ms) => ({ ...st, after: ms });
// main.dado's perf step (`n` frames measured natively: no restyle, no layout,
// damage inside `sel`'s boxes) and idle step (then nothing asks for a frame):
// here only the same time passes.
const perf = (png, sel, n, what) => ({ png, act: 'look', after: n * FRAME_MS, what });
const idle = (png, ms, what) => ({ png, act: 'look', after: ms, what });
// The views load in 640 ms (app.js LOAD_MS): steps that open one for the
// first time wait 760 ms; steps that show a toast wait until it has slid in.
const LOADED = 760, TOAST_IN = 304;
const STEPS = [
  look('step-01-overview', LOADED, 'the page as opened: Overview (its figures loaded)'),
  hover('step-02-chart-hover', '.bars .bar-col:nth-child(2)', "hover Friday's bar"),
  typed('', '#task-input', 'Call Ridgeway about pallets', 'type a task'),
  key('step-03-task-added', 'Enter', false, 'Enter submits the task form'),
  click('step-04-task-done', '#tasks .task:first-child .task-check', 'tick the new task'),
  wait(click('step-05-mail', '.nav [data-view=mail]', 'open Mail (the Inbox loads)'), LOADED),
  click('step-06-open-message', '#msg-list .msg:nth-child(2)', 'open the second message'),
  key('step-07-j-next', 'j', false, 'j: next message'),
  key('step-08-s-star', 's', false, 's: star it'),
  click('', '#msg-list .msg:nth-child(3) .msg-check', 'select row 3'),
  click('step-09-two-selected', '#msg-list .msg:nth-child(4) .msg-check', 'select row 4'),
  wait(click('step-10-archived', '[data-bulk=archive]', 'archive both'), TOAST_IN),
  typed('step-11-search', '#search', 'invoice', 'search for invoice'),
  key('step-12-search-cleared', 'Escape', false, 'Escape clears the search'),
  click('step-13-move-menu', '#move-btn', 'open the Move to menu'),
  key('step-14-menu-closed', 'Escape', false, 'Escape closes it'),
  click('step-15-compose', '#new-message', 'New message'),
  wait(click('step-16-compose-errors', '#c-send', 'Send with nothing filled in'), TOAST_IN),
  typed('', '#c-to', 'maya.okafor@fernhill.example', 'type the recipient'),
  typed('', '#c-subject', 'Second shift at East Yard', 'type the subject'),
  typed('', '#c-body', 'Can we staff a second shift next week? ', 'type the body (a contenteditable editor)'),
  key('', 'a', true, 'Ctrl+A selects the body'),
  click('step-17-compose-filled', '[data-fmt=bold]', 'Bold: execCommand bolds it, the B tool shows on'),
  wait(key('step-18-sent', 'Enter', true, 'Ctrl+Enter sends'), TOAST_IN),
  wait(click('', '.nav [data-view=contacts]', 'open Contacts (the directory loads)'), LOADED),
  click('step-19-contact', '#contact-list .contact:nth-child(3)', 'pick the third contact'),
  click('step-20-settings', '.nav [data-view=settings]', 'open Settings'),
  click('', '[data-tab=preferences]', 'Preferences tab'),
  click('step-21-prefs-compact', 'input[name=density][value=compact]', 'choose Compact density'),
  wait(click('step-22-saved', '#s-save', 'Save changes'), TOAST_IN),
  click('step-23-inbox-compact', '#folders [data-folder=inbox]', 'Inbox in compact density'),
  click('', '#new-message', 'New message'),
  typed('', '#c-subject', 'Never mind', 'type a subject'),
  click('step-24-discard-dialog', '#c-discard', 'Discard'),
  wait(click('step-25-discarded', '#confirm-ok', 'confirm'), TOAST_IN),
  look('step-26-toast-gone', 4500, 'wait for the toast to time out'),
  // Pointer input: a row's context menu.
  context('step-27-row-menu', '#msg-list .msg:nth-child(6)', 'right-click row 6: its menu (innerHTML) at the pointer'),
  click('step-28-row-starred', '#row-menu [data-row-act=star]', 'Add star from the menu: row 6 starred, menu closed'),
  // <canvas>: the Insights view (a chart with a reveal and a tooltip, a sketch pad).
  // The series loads (624 ms), then the reveal: 112 ms of it.
  wait(click('step-29-insights-reveal', '.nav [data-view=insights]', 'open Insights: the chart mid-reveal (requestAnimationFrame)'), 736),
  look('step-30-insights', 800, 'the reveal has finished'),
  hover('step-31-trend-hover', '#trend-canvas', 'hover the chart: the nearest point grows, its tooltip shows'),
  drag('step-32-sketch-stroke', '#sketch', '0.1,0.7 0.25,0.25 0.4,0.6 0.55,0.3', 'draw a stroke on the sketch pad'),
  click('', '#sketch-colors [data-brush-color="#e11d48"]', 'red brush'),
  click('', '#sketch-sizes [data-brush-size="12"]', 'bold brush'),
  drag('step-33-brush-changed', '#sketch', '0.2,0.85 0.5,0.8 0.8,0.2', 'a second stroke, red and bold'),
  click('step-34-undo', '#sketch-undo', 'Undo: the second stroke is gone'),
  click('step-35-export', '#sketch-export', 'Export PNG: the drawing shows in the <img> beside'),
  // Loading states (the figures refresh, a folder and the chart load).
  click('', '.nav [data-view=overview]', 'back to Overview (its figures are loaded)'),
  wait(click('step-36-refreshing', '#refresh', 'Refresh: icon spinner, progress bar, skeleton KPIs and bars mid-shimmer'), 320),
  perf('step-37-refreshing-later', '#refresh .ico, #loadbar, #kpis .sk, #chart .sk', 12, 'still refreshing: only the spinner, bar and shimmer move (measured)'),
  look('step-38-toast-sliding', 160, 'loaded: the figures back, the toast 48 ms into its slide'),
  look('step-39-refreshed', 304, 'the toast fully in'),
  wait(click('step-40-archive-loading', '#folders [data-folder=archive]', 'Archive, first time: skeleton rows mid-shimmer, progress bar'), 320),
  look('step-41-archive-loaded', 400, 'the Archive list loaded'),
  wait(click('', '.nav [data-view=insights]', 'Insights again: the reveal runs and ends'), 912),
  wait(click('', '#trend-refresh', 'Refresh the chart: its spinner'), 160),
  perf('step-42-chart-spinner', '#trend-spinner', 16, 'the chart spinner alone animates (measured)'),
  look('step-43-chart-reloaded', 1008, 'the series loaded and revealed again'),
  click('', '#folders [data-folder=inbox]', 'back to the Inbox (the final checks are about it)'),
  idle('step-44-idle', 1600, 'the toast has slid out: nothing animates, nothing is scheduled'),
];

// ── the virtual clock, installed before any page script runs (vclock.mjs;
// CSS animations and transitions follow it too) ─────────────────────────────
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME || '/usr/bin/google-chrome',
  headless: true,
  args: ['--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--font-render-hinting=none',
         '--force-color-profile=srgb', '--disable-lcd-text'],
});
const page = await browser.newPage();
const log = [];
page.on('console', (m) => log.push(`console.${m.type()}: ${m.text()}`));
page.on('pageerror', (e) => log.push(`pageerror: ${e.message}`));
await page.setViewport({ width: WIDTH, height: HEIGHT, deviceScaleFactor: 1 });
await page.evaluateOnNewDocument(CLOCK);
await freezeTimeline(page);
await page.goto('file://' + path.resolve(pagePath), { waitUntil: 'load' });
// Web fonts (@font-face) finish loading before anything is measured.
await page.evaluate(() => document.fonts.ready);

const frame = (ms = FRAME_MS) => page.evaluate((m) => window.__frame(m), ms);
// main.dado advance(): at least one frame, then frames until `ms` has passed.
const advance = async (ms) => {
  const end = (await page.evaluate(() => window.__now())) + ms;
  let t = await frame();
  while (t < end) t = await frame();
};
let pointer = null;
const centre = (sel) => page.evaluate((s) => {
  const n = document.querySelector(s);
  if (!n) return null;
  const r = n.getBoundingClientRect();
  if (r.width === 0 && r.height === 0) return null;
  return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
}, sel);
const aim = async (sel) => {
  const at = await centre(sel);
  if (!at) { console.log(`no box for \`${sel}\``); return null; }
  console.log(`pointer at (${Math.trunc(at.x)}, ${Math.trunc(at.y)}) on \`${sel}\``);
  return at;
};
const clickAt = async (at, button = 'left') => {
  pointer = at;
  await page.mouse.move(at.x, at.y); await advance(FRAME_MS);
  await page.mouse.down({ button }); await advance(FRAME_MS);
  await page.mouse.up({ button }); await advance(FRAME_MS);
};
const box = (sel) => page.evaluate((s) => {
  const n = document.querySelector(s);
  if (!n) return null;
  const r = n.getBoundingClientRect();
  return { x: r.x, y: r.y, w: r.width, h: r.height };
}, sel);
const dragPath = async (sel, path) => {
  const b = await box(sel);
  if (!b) { console.log(`no box for \`${sel}\``); return; }
  const pts = path.split(' ').map((p) => p.split(',').map(Number)).map(([fx, fy]) => [Math.round(b.x + b.w * fx), Math.round(b.y + b.h * fy)]);
  console.log(`drag on \`${sel}\` from (${pts[0][0]}, ${pts[0][1]})`);
  pointer = { x: pts[0][0], y: pts[0][1] };
  await page.mouse.move(pts[0][0], pts[0][1]); await advance(FRAME_MS);
  await page.mouse.down(); await advance(FRAME_MS);
  for (let i = 1; i < pts.length; i++) {
    for (let k = 1; k <= 4; k++) {
      const x = Math.round(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k / 4);
      const y = Math.round(pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k / 4);
      pointer = { x, y };
      await page.mouse.move(x, y); await advance(FRAME_MS);
    }
  }
  await page.mouse.up(); await advance(FRAME_MS);
};
const press = async (k, ctrl) => {
  if (ctrl) await page.keyboard.down('Control');
  await page.keyboard.down(k);
  await page.keyboard.up(k);
  if (ctrl) await page.keyboard.up('Control');
  await advance(FRAME_MS);
};
const typeText = async (s) => {
  for (const c of s) {
    await page.keyboard.down(c);
    await page.keyboard.up(c);
    await advance(FRAME_MS);
  }
};

const boxesOf = () => page.evaluate(() => {
  const r = (b) => [b.x, b.y, b.width, b.height].map((v) => Math.round(v * 100) / 100);
  const out = [];
  let id = 0;
  const walk = (el, depth) => {
    const cs = getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    const entry = { id: id++, depth, tag: el.tagName.toLowerCase(), cls: (typeof el.className === 'string' && el.className) || undefined,
                    elid: el.id || undefined, display: cs.display, visibility: cs.visibility, rect: r(rect), text: [] };
    for (const n of el.childNodes) {
      if (n.nodeType === 3 && n.data.trim() !== '') {
        const range = document.createRange();
        range.selectNodeContents(n);
        entry.text.push({ data: n.data.slice(0, 40), lines: [...range.getClientRects()].map(r) });
      }
    }
    if (entry.text.length === 0) delete entry.text;
    out.push(entry);
    for (const c of el.children) walk(c, depth + 1);
  };
  walk(document.documentElement, 0);
  const a = document.activeElement;
  const sel = window.getSelection();
  let active = null;
  if (a && a !== document.body) {
    active = { tag: a.tagName.toLowerCase(), id: a.id || undefined, cls: a.className || undefined };
    if ('selectionStart' in a && a.selectionStart != null) Object.assign(active, { value: a.value, selectionStart: a.selectionStart, selectionEnd: a.selectionEnd });
  }
  const scrolls = [...document.querySelectorAll('.scroll')].filter((e) => e.scrollTop).map((e) => ({ id: e.id || e.className, scrollTop: e.scrollTop }));
  return { boxes: out, active, selection: String(sel), scrolls };
});

let n = 0;
for (const st of STEPS) {
  const t0 = await page.evaluate(() => window.__now());
  console.log(`── ${st.png || '(no png)'}: ${st.what} (t = ${Math.trunc(t0)} ms) ──`);
  if (st.act === 'click' || st.act === 'hover' || st.act === 'context') {
    const at = await aim(st.sel);
    if (at && st.act === 'click') await clickAt(at);
    else if (at && st.act === 'context') await clickAt(at, 'right');
    else if (at) { pointer = at; await page.mouse.move(at.x, at.y); }
  } else if (st.act === 'type') {
    if (st.sel) { const at = await aim(st.sel); if (at) await clickAt(at); }
    await typeText(st.keys);
  } else if (st.act === 'key') {
    await press(st.keys, st.ctrl);
  } else if (st.act === 'drag') {
    await dragPath(st.sel, st.path);
  }
  await advance(st.after);
  if (!st.png) continue;
  n++;
  const file = path.join(outDir, st.png);
  await page.screenshot({ path: file + '.png' });
  const info = await boxesOf();
  info.pointer = pointer;
  info.t = await page.evaluate(() => window.__now());
  fs.writeFileSync(file + '.json', JSON.stringify(info, null, 1));
  console.log(`wrote ${file}.png (active ${info.active ? info.active.tag + (info.active.id ? '#' + info.active.id : '') : 'body'})`);
}

// ── the final checks (main.dado check_final) ────────────────────────────────
const checks = await page.evaluate(() => {
  const q = (s) => document.querySelector(s);
  const txt = (s) => (q(s) ? q(s).textContent : '');
  const hid = (id) => document.getElementById(id).hasAttribute('hidden');
  return [
    ['#task-count', txt('#task-count'), '3 of 7 done'],
    ['first task', txt('#tasks .task:first-child .task-text'), 'Call Ridgeway about pallets'],
    ['#nav-unread', txt('#nav-unread'), '28'],
    ['drafts', txt('[data-count=drafts]'), '5'],
    ['#folder-title', txt('#folder-title'), 'Inbox'],
    ['#pager-text', txt('#pager-text'), '1–50 of 138'],
    ['compact', String(document.getElementById('app').classList.contains('density-compact')), 'true'],
    ['mail visible', String(!hid('view-mail') && hid('view-compose')), 'true'],
    ['dialog closed', String(hid('confirm')), 'true'],
    ['toast gone', String(hid('toast')), 'true'],
    ['unread rows', String(document.querySelectorAll('#msg-list .msg.is-unread').length > 0), 'true'],
    ['activity', String(document.querySelectorAll('#activity .act').length), '5'],
    ['row 6 starred', String(document.querySelectorAll('#msg-list .msg:nth-child(6) .star.is-on').length), '1'],
    ['row menu closed', String(hid('row-menu')), 'true'],
    ['sketch strokes', txt('#sketch-count'), '1 stroke'],
    ['sketch exported', String(document.getElementById('sketch-img').src.startsWith('data:image/png;base64,')), 'true'],
    ['trend total', txt('#trend-meta'), 'Total 1,034 · peak 17:00'],
    ['toast left by transitionend', document.getElementById('toast').getAttribute('data-left') || '', 'transitionend'],
    ['skeletons gone', String(document.querySelectorAll('.sk').length === document.querySelectorAll('[hidden] .sk').length), 'true'],
    ['loading done', String(hid('loadbar') && hid('trend-loading') && hid('msg-skel') && hid('contact-skel') && !document.getElementById('refresh').classList.contains('is-loading')), 'true'],
  ];
});
let fails = 0;
for (const [what, got, want] of checks) {
  const ok = got === want;
  if (!ok) fails++;
  console.log(`check ${what} "${got}": ${ok ? 'ok' : `FAIL (want "${want}")`}`);
}
for (const l of log) console.log(l);
await browser.close();
console.log(`dash_session: ${n} frames, ${fails} failed check(s)`);

if (native) {
  const r = spawnSync('python3', ['-I', path.join(here, 'dash_compare.py'), outDir, native], { stdio: 'inherit' });
  process.exit(r.status || fails ? 1 : 0);
}
process.exit(fails ? 1 : 0);
