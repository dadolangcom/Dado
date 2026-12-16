<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/view

view: an interactive viewer. Opens a resizable raylib window on an HTML
file and keeps it current:

    view page.html [width height] [--frames N] [--png out.png] [--lodpi] [--no-scripts] [-v]

The page is a live page (package live): its scripts run (when the viewer
is built with script runtimes; `--no-scripts` leaves them out), mouse and
keyboard input reach it as DOM events (hover, :active, focus, clicks, Tab
focus navigation), and every frame calls `live.frame` (timers, animation
frames, at most one restyle + relayout), repainting only when it changed.
Script diagnostics are printed as they arrive.

- The viewport is the window (CSS px). A resize restyles and relays out
  (`live.resize`: media queries and viewport units depend on it).
- The file's mtime is polled every 250 ms; a change reopens the page
  (scripts run again), keeping the scroll position. Every load prints the
  diagnostics to stdout.
- The page scrolls itself (live/scroll.dado): the wheel scrolls the
  innermost scroll container under the pointer (chaining to the
  viewport), arrow keys/PageUp/PageDown/Space/Home/End the focused one;
  painted with `veneer.paint_view`.
- F1 toggles a diagnostics overlay (unless a field has the keyboard:
  `live.wants_keyboard`). Escape goes to the page, not to raylib's exit.
- Form controls (forms_host.dado): Ctrl/Cmd letter shortcuts reach the
  page as named keys (raylib_backend.poll_input), the clipboard is
  raylib's, the window's focus and the page's cursor are passed on, and
  submissions and validation reports are printed with `-v`. The wheel
  always goes to the page (live routes it to a control or a scroller).
- The page is painted only when something changed; the last frame is
  presented every frame.
- `--frames N` exits after N frames (writing the last one to `--png` if
  given), for headless smoke tests with raylib's memory platform.
- The window asks raylib for a HiDPI framebuffer (FLAG_WINDOW_HIGHDPI), so
  on a Retina display text is rasterised at the screen's resolution;
  `--lodpi` asks for a 1x one (`--hidpi`, the old opt-in, is accepted).

Text goes through the platform's text system, chosen as tools/snap does.

## Declarations

29 declarations, 8 public.

* `class ViewHost`
* `int ViewHost.ready()`
* `^live.ClipboardRef forms_host_clipboard()` — The clipboard to pass to `live.frame`.
* `type FormsHost` — What the host remembers between frames.
* `void forms_host_init(^FormsHost h)` — Makes the clipboard reference (once, after the window is open).
* `void forms_host_focus(^FormsHost h, ^live.Page p, bool focused)` — The window's focus changed: the caret stops blinking, `change` fires on…
* `void forms_host_after(^FormsHost h, ^live.Page p, ^raylib_backend.InputState input, bool verbose)` — After `live.frame`: the cursor for the hovered element, and the page's…
* `i32 main(i32 argc, ^rawptr argv)`
