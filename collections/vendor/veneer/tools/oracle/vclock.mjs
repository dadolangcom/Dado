// The virtual clock the oracle's sessions share with the native ones
// (examples/dashboard --session, tools/anim_snap): time starts at 0 when the
// page opens and moves only when the harness says, one 16 ms frame at a time.
//
// `CLOCK` is injected before any page script (page.evaluateOnNewDocument):
// it replaces setTimeout/setInterval/requestAnimationFrame/performance.now/
// Date.now and defines `window.__frame(ms)` (time moves on, due timers run
// in order, then the animation-frame callbacks, then CSS animations and
// transitions are put at the new time) and `window.__now()`.
//
// CSS animations and transitions follow the same clock: `freezeTimeline(page)`
// stops Chrome's own document timeline (CDP Animation.setPlaybackRate 0), and
// each frame, after the callbacks, every `document.getAnimations()` entry is
// seeked to (virtual now − its virtual start), its start being the virtual
// time of the first frame that saw it — the frame whose style change made
// it, as in the native engine, where an effect starts at the time of the
// frame whose restyle created it. A paused animation (animation-play-state)
// holds its time and resumes from it.
export const CLOCK = () => {
  let now = 0, seq = 1;
  const timers = new Map(); // id -> {at, fn, args, every, seq}
  const rafs = new Map();
  const realDate = Date;
  const NOW0 = realDate.now();
  const add = (fn, ms, args, every) => {
    const id = seq++;
    ms = Math.max(0, Number(ms) || 0);
    timers.set(id, { at: now + ms, fn, args, every: every ? Math.max(1, ms) : 0, seq: id });
    return id;
  };
  window.setTimeout = (fn, ms, ...args) => add(fn, ms, args, false);
  window.setInterval = (fn, ms, ...args) => add(fn, ms, args, true);
  window.clearTimeout = window.clearInterval = (id) => { timers.delete(id); };
  window.requestAnimationFrame = (fn) => { const id = seq++; rafs.set(id, fn); return id; };
  window.cancelAnimationFrame = (id) => { rafs.delete(id); };
  performance.now = () => now;
  Date.now = () => NOW0 + now;
  const runDue = () => {
    for (;;) {
      let best = null, bestId = 0;
      for (const [id, t] of timers) {
        if (t.at <= now && (!best || t.at < best.at || (t.at === best.at && t.seq < best.seq))) { best = t; bestId = id; }
      }
      if (!best) return;
      if (best.every) { best.at += best.every; best.seq = seq++; } else timers.delete(bestId);
      try { typeof best.fn === 'function' ? best.fn(...best.args) : (0, eval)(String(best.fn)); }
      catch (e) { console.error('timer: ' + e); }
    }
  };
  // CSS animations and transitions on the virtual clock (see the header).
  const anims = new Map(); // Animation -> {start, paused, hold}
  const syncAnimations = () => {
    let list = [];
    try { list = document.getAnimations(); } catch (e) { return; }
    for (const a of list) {
      let s = anims.get(a);
      if (!s) { s = { start: now, paused: false, hold: 0 }; anims.set(a, s); }
      const paused = a.playState === 'paused';
      if (paused && !s.paused) { s.paused = true; s.hold = now - s.start; }
      else if (!paused && s.paused) { s.paused = false; s.start = now - s.hold; }
      try { a.currentTime = s.paused ? s.hold : now - s.start; } catch (e) { /* idle */ }
    }
  };
  // One frame: time moves on, due timers run, then animation callbacks, then animations.
  window.__frame = (ms) => {
    now += ms;
    runDue();
    const cbs = [...rafs.values()];
    rafs.clear();
    for (const f of cbs) { try { f(now); } catch (e) { console.error('raf: ' + e); } }
    syncAnimations();
    return now;
  };
  window.__now = () => now;
};

// Stops Chrome's document timeline: CSS animations move only when __frame seeks them.
export async function freezeTimeline(page) {
  const cdp = await page.target().createCDPSession();
  await cdp.send('Animation.enable');
  await cdp.send('Animation.setPlaybackRate', { playbackRate: 0 });
  return cdp;
}
