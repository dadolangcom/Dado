<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/snap_sokol_egl

snap_sokol_egl: tools/snap_sokol's snapshot with no window and no display.

    snap_sokol_egl page.html out.png [width] [height] [--scale S]

The GL context is Mesa's surfaceless EGL platform: an OpenGL 4.1 core
context made current with no surface. sokol_gfx then draws into the sokol
backend's offscreen images as it does under sokol_app; nothing is presented.
Needs EGL/egl.h and libEGL (Mesa) to build. (A separate program rather
than a `-D` switch of snap_sokol: any `-D` on a program importing
vendor:sokol/sokol_app currently fails its `when sokol_gfx.BACKEND` chain.)

Linux only (Mesa's EGL): elsewhere it says so and exits 1 — use
tools/snap_sokol --window, or tools/snap (raylib) for a PNG.

Prints the diagnostics and exits 0 when a PNG was written.

## Declarations

25 declarations, 10 public.

* `rawptr eglGetPlatformDisplay(u32 platform, rawptr native_display, ^const #c.intptr_t attribs)`
* `u32 eglInitialize(rawptr dpy, ^i32 major, ^i32 minor)`
* `u32 eglBindAPI(u32 api)`
* `u32 eglChooseConfig(rawptr dpy, ^const i32 attribs, ^rawptr configs, i32 size, ^i32 count)`
* `rawptr eglCreateContext(rawptr dpy, rawptr config, rawptr share, ^const i32 attribs)`
* `u32 eglMakeCurrent(rawptr dpy, rawptr draw, rawptr read, rawptr ctx)`
* `u32 eglDestroyContext(rawptr dpy, rawptr ctx)`
* `u32 eglTerminate(rawptr dpy)`
* `i32 eglGetError()`
* `i32 main(i32 argc, ^rawptr argv)`
