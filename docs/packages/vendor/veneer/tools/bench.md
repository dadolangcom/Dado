<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/bench

bench: times Veneer's live pipeline on one page, scenario by scenario.

    bench page.html [--iters N] [--width W --height H] [--only name] [--diag]

The page is opened as a live page (package live) with the JavaScript
runtime, so its scripts run, and painted with the raylib backend headless
(no window is presented), as tools/snap and examples/todo do. Each
scenario runs one untimed warm-up round, then N timed rounds; a round is
one sample, except for the per-frame interaction scenarios (hover, keys,
wheel), whose rounds give one sample per frame. Times are wall-clock
(core:time), printed in microseconds: median, 95th percentile and minimum
of the samples' totals, then the median of each phase as live's phase
timers (live/stats.dado) and the bench's own paint timer measured it.

Scenarios (--only takes a name or a prefix of one):

  load            open_file (parse, scripts, style, layout) + close
  idle-frame      live.frame with nothing to do
  restyle         frame after marking the user-action state dirty: a full
                  restyle + relayout of an unchanged document
  class-leaf      frame after toggling a colour-only class on one leaf
                  element (`#m5 .date`, class `c-danger`)
  text-change     frame after changing one text node (`#sync`)
  resize          live.resize between W×H and (W-160)×H
  paint-raylib    one full frame painted into the raylib backend
  paint-count     one full frame painted into a counting no-op Backend
                  (paint's own walk; primitive counts printed below)
  hover           pointer_move across 10 inbox rows + frame + paint (per move)
  click-row       pointer_down/up on a row + frame + paint (the page's
                  JavaScript click listener runs)
  keys            20 keystrokes (key_down/key_up + frame + paint, per
                  keystroke) into the focused `#composer`
  wheel           wheel + frame + host scroll + paint (per notch)

Columns: total = what the host spent for the sample (input queueing,
live.frame, and paint when the scenario paints); style/layout = live's
cascade and layout passes; paint = the bench's paint call (raylib unless
the scenario says otherwise); script = input delivery + runtimes' turn in
live.frame (event dispatch, listeners, timers); styles/layouts = how many
passes ran in all samples together.

## Declarations

56 declarations, 15 public.

* `type Counter using backend.Backend` — A Backend that draws nothing and counts what it is asked to draw: painting…
* `void Counter.fill_rect(^self, base.Rect r, base.Color c)`
* `void Counter.fill_quad(^self, base.Point a, base.Point b, base.Point c, base.Point d, base.Color col)`
* `void Counter.fill_ellipse(^self, base.Rect bounds, base.Color c)`
* `void Counter.fill_mask(^self, base.Rect dst, masks.Mask m, base.Color c)`
* `void Counter.draw_glyphs(^self, []text.PlacedGlyph glyphs, base.Point origin, base.Color c)`
* `void Counter.draw_image(^self, base.Rect dst, images.Image img, base.Rect src, f32 opacity)`
* `void Counter.push_clip(^self, base.Rect r)`
* `void Counter.pop_clip(^self)`
* `void Counter.push_layer(^self, f32 opacity)`
* `void Counter.pop_layer(^self)`
* `bool Counter.push_transform(^self, base.Affine m, base.Rect bounds, u64 key, i64 serial)`
* `void Counter.pop_transform(^self)`
* `void counter_reset(^Counter c)` — Sets every count back to zero.
* `i32 main(i32 argc, ^rawptr argv)`
