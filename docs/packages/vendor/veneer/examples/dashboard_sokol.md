<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/examples/dashboard_sokol

dashboard on sokol: the dashboard app (examples/dashboard) in a sokol_app
window, painted with the sokol backend (backends/sokol) instead of raylib.
Same page, same command line, same behaviour as the raylib host; the
scripted `--session` stays with the raylib host.

    dashboard_sokol [page.html] [-v] [--lodpi]     interactive window (1440×900)

What both hosts share — the command line, app.css as an author sheet,
opening the page, printing diagnostics, window focus and form reports — is
package dashboard_shared (examples/dashboard/shared). This file is the
sokol side: sokol_app's callbacks, its events into live's input
(backends/sokol/input.dado through sokol_live.feed), the clipboard
(sokol_live.SokolClipboard over sapp_get/set_clipboard_string), the cursor
the page asks for (sapp_set_mouse_cursor), and partial repaint.

The viewport follows the window: it opens at 1440×900 CSS px, and a
resize lays the page out again (`live.resize`). HiDPI: the frame is drawn
at the framebuffer's size (`sapp_dpi_scale()` device px per CSS px);
`--lodpi` draws it at 1x and stretches it into the window.

Painting: only what changed, over the last frame (`begin_frame_keep` and
the document's damage, sokol_live.repaint); a frame with nothing new
paints nothing and only presents the kept frame image (one textured quad:
sokol_app swaps after every frame callback, and a back buffer that was not
drawn holds nothing defined), then sleeps out the rest of a 60 Hz frame.

## Declarations

27 declarations, 1 public.

* `i32 main(i32 argc, ^rawptr argv)`
