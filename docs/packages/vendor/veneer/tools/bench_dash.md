<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/bench_dash

bench_dash: times examples/dashboard natively, per frame, scenario by
scenario, the way its host (examples/dashboard/main.dado) runs it: app.css
as an author sheet and the JavaScript runtime through package
dashboard_shared, `live.frame` once per simulated 16 ms frame, and the
host's partial repaint (`veneer.paint_dirty` of the damage only).

    bench_dash [page.html] [--rounds N] [--only name] [--raster] [--why-full] [--verify]

`--verify` checks every incremental layout against a full one
(veneer.UpdateInfo.verify) and prints each mismatch (slow: timings of
such a run mean nothing).

`--why-full` prints, for the first frame of each scenario whose layout
fell back to a full one, every box each relayout climb considered and why
it was not a relayout boundary (layout/explain.dado); the climb then goes
on to the root, which costs time: do not read the timings of such a run.

Paint goes to a counting no-op Backend by default: `walk_us` is paint's
own walk (culling, stacking, glyph placement) over the damage rect, with
no rasterisation. `--raster` paints into the raylib backend headless
instead (raylib_live.repaint; software rasteriser here: fill-rate bound).

Each scenario runs N rounds (default 3); round 0 is a warm-up and is not
recorded. One sample is one host frame: the input queued for it, live.frame
(input delivery, scripts, style, layout) and the paint. `--only` takes a
scenario name or a prefix of one; the navigation a scenario needs (views,
focus) runs anyway, untimed.

Scenarios:
  idle          a frame with nothing to do (Overview)
  task-check    click the first task's checkbox (Overview)
  view-switch   sidebar/New message clicks: mail → compose → contacts →
                settings → overview
  hover-rows    pointer over 20 inbox rows (visible ones, cycled)
  jk-nav        j ×10 then k ×10 in Mail (cursor moves, reading pane)
  open-msg      click an inbox row (opens it: read state, counts, reader)
  search-type   30 characters typed into #search (filters the list live)
  wheel-list    wheel notches over #msg-list (10 down, 10 up)
  to-type       30 characters typed into the composer's To field
  body-type     30 characters typed into the composer's body (word count)
  caret-blink   frames 500 ms apart with the caret in the body
  switch-toggle click a settings switch (Notifications tab)

Columns (medians unless named): total (what the host spent on the frame),
style, layout (live's phase timers), walk (paint, counting backend; with
--raster the raylib paint), script (input delivery + runtimes), recomp
(elements matched and computed again), dmg_kpx (damage rect area painted,
thousands of CSS px²; the viewport is 1296), prims (primitives drawn),
isl (form-control islands relaid out without a layout, total), then the
totals of restyle kinds none/incremental/full and of layout modes
unchanged/paint-only/incremental/full over the recorded frames.

## Declarations

53 declarations, 15 public.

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
