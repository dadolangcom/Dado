<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/backends/sokol/live_input

package sokol_live — hands the sokol_app input gathered by
`sokol_backend.input_event` to a live page (`feed`), repaints only what
changed (`repaint`), keeps a frame budget (`pace`), and is the page's
clipboard (`SokolClipboard`). The counterpart of backends/raylib/live_input
(package raylib_live), kept out of package sokol_backend so the backend
does not depend on live (and through it on dom and the script runtimes).

A sokol_app frame callback with it:

    sokol_live.feed(&page, &input.frame)
    sokol_backend.input_clear(&input)
    _ = live.frame(&page, ts, now, &clipboard_ref)
    sokol_live.repaint(&page, &b, base.WHITE, &mem)   // nothing when idle
    b.present(sokol_glue.sglue_swapchain())           // the kept frame
    sokol_live.pace(&pacer)

sokol_app presents (swaps) after every frame callback whatever it drew, and
what a swapped-out back buffer holds is undefined, so an idle frame still
presents: `present` is one textured quad of the kept frame image, nothing
of the page is painted again.

## Declarations

10 declarations, 10 public.

* `void feed(^live.Page p, ^sokol_backend.InputFrame f)` — Queue every event of `f` on page `p` (delivered by the next `live.frame`),…
* `bool repaint(^live.Page p, ^sokol_backend.SokolBackend b, base.Color bg, ^arena.Arena mem)` — One frame's paint of page `p` into `b`, only as much as changed (as…
* `type Pacer` — When the last frame began. Make it with `pacer()`.
* `Pacer pacer()`
* `void pace(^Pacer p)` — Sleeps what is left of a 60 Hz frame since the last call. With a display…
* `void pace_page(^Pacer pc, ^live.Page p, f64 now_ms)` — `pace`, and while page `p` has nothing due in the next frame…
* `const i64 PACE_IDLE_NS = 33333333` — The longest frame `pace_page` makes while the page is idle.
* `type SokolClipboard using live.Clipboard` — The system clipboard through sokol_app, for `live.frame` (Ctrl/Cmd+C, X, V…
* `ref []char8 SokolClipboard.read_text(^self)`
* `void SokolClipboard.write_text(^self, []const char8 text)`
