<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/bench_canvas

bench_canvas: times the `<canvas>` 2D context (canvas/) on a chart-sized
canvas, and renders pages that draw on canvases.

    bench_canvas [--frames N] [--width W] [--height H]
    bench_canvas --snap page.html out.png [width height] [--ms T] [--scale S]

Bench mode runs two scenarios, N frames each (default 300; the first 30
are a warm-up and are not recorded), and prints the median, 90th
percentile and worst frame:

  direct  the chart drawn through package canvas2d from Dado (what the
          rasterizer costs): clearRect, a background, 6 grid lines, an
          area under a 60-point line filled with a vertical gradient,
          the line stroked 2 px with round joins, 60 dots, 8 labels with
          fillText, a dashed marker line;
  page    the same chart drawn by JavaScript in a requestAnimationFrame
          callback on a live page, one live.frame per simulated 16 ms
          (what a page pays: the JS → Dado calls, the bitmap copied into
          the document's image, the canvas box damaged), plus how many
          frames copied the bitmap (uploads) and whether any frame laid
          out or restyled (it should not: drawing only damages the box).

The budget: an 800×300 chart redrawn
per frame well under 2 ms in an -O2 build, no allocation per frame in a
steady state, and a texture upload only for a frame that drew.

Snap mode opens `page.html` as a live page with JavaScript (scripts run,
then `--ms` of simulated time passes, default 500, one frame per 16 ms),
paints it with the raylib backend and writes `out.png` — the native half
of a canvas test page's comparison (tools/oracle/canvas_compare.py).
`--scale 2` renders at device scale 2 (window.devicePixelRatio is 2).

## Declarations

26 declarations, 1 public.

* `i32 main(i32 argc, ^rawptr argv)`
