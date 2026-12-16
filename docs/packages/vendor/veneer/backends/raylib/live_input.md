<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/backends/raylib/live_input

package raylib_live — hands one frame of raylib input
(`raylib_backend.poll_input`) to a live page, and repaints only what changed
(`repaint`, `idle`). Kept out of package
raylib_backend so the backend does not depend on live (and through it on
dom and the script runtimes).

## Declarations

8 declarations, 8 public.

* `void feed(^live.Page p, ^raylib_backend.InputFrame f)` — Queue every event of `f` on page `p` (delivered by the next `live.frame`),…
* `bool repaint(^live.Page p, ^raylib_backend.RaylibBackend b, base.Color bg, ^arena.Arena mem)` — One frame's paint of page `p` into `b`, only as much as changed: nothing…
* `void idle()` — A frame with nothing to paint or present: poll input and wait a 60 Hz…
* `void idle_page(^live.Page p, f64 now_ms)` — `idle` that waits as long as page `p` allows (`live.next_wakeup`; host…
* `const f64 IDLE_MAX_S = 1.0 / 30.0` — The longest `idle_page` sleeps (input latency while idle).
* `type RaylibClipboard using live.Clipboard` — The system clipboard through raylib, for `live.frame` (Ctrl/Cmd+C, X, V in…
* `ref []char8 RaylibClipboard.read_text(^self)`
* `void RaylibClipboard.write_text(^self, []const char8 text)`
