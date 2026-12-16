<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/snap_sokol

snap_sokol: render an HTML file to a PNG through the sokol backend
(backends/sokol), the counterpart of tools/snap (raylib). Text goes
through the platform's text system, as in tools/snap: textsys/linux
(fontconfig + FreeType + HarfBuzz), textsys/coretext on macOS,
textsys/directwrite on Windows.

    snap_sokol page.html out.png [width] [height] [--scale S]
    snap_sokol page.html --window [width] [height]

The page is painted into the backend's offscreen frame and read back with
glGetTexImage, so the window is only the GL context's carrier: sokol_app
opens one (an X11 window, so a display is needed — Xvfb will do), the first
frame renders and saves, and the program quits. `--scale 2` renders at 2x
device pixels (a HiDPI snapshot) whatever the display.

Read-back exists only for OpenGL (backends/sokol/gl.dado). sokol_gfx's
default renderer is Metal on macOS and D3D11 on Windows, where `out.png`
is refused with a message saying so (tools/snap, raylib, writes PNGs
there). `--window` works everywhere.

tools/snap_sokol_egl is the same snapshot with no window at all: its GL
context is a surfaceless EGL one (Mesa's EGL_PLATFORM_SURFACELESS_MESA), so
it needs no display (it needs EGL/egl.h and libEGL to build).

`--window` is a minimal viewer instead: the page at the window's size
(HiDPI: the framebuffer's), re-laid out on resize, scrolled with the mouse
wheel, Up/Down, PageUp/PageDown/Space, Home/End; Escape or Q quits.

Prints the diagnostics and exits 0 when a PNG was written.

## Declarations

31 declarations, 1 public.

* `i32 main(i32 argc, ^rawptr argv)`
