# Veneer

An HTML/CSS renderer written in [Dado](https://github.com/dadolangcom/Dado). It
renders a precisely defined subset of CSS through a pluggable backend, and
reports everything it does not accept as a diagnostic: where, what, why, and
what to write instead. Pages can be scripted in JavaScript and DadoScript.

Veneer started as Sam's html_css repository, at commit 06d546505.

```
$ snap page.html out.png 800 600
warning[CSS0401]: `display: grid`: grid layout is out
  --> page.html:9:17 (in <style>)
   9 | .bad { display: grid; colr: red; }
                       ^^^^
  why: layout is cut by layout mode (SUBSET.md rule 3), and grid is out for now
  help: use `display: flex; flex-wrap: wrap` on the container, `gap` for the gutters, …
error[CSS0101]: unknown property `colr`
  --> page.html:9:23 (in <style>)
  help: did you mean `color`?
```

## What is in it

- **The subset** (SUBSET.md): properties in or out *whole*; flow, flex and
  positioned layout; every Color 4 syntax; calc() and every Values 4 math
  function; custom properties; `@media`, `@supports`, `@layer`,
  `@counter-style`; Selectors 4 (our own engine); every CSS value or rule
  outside the subset is dropped like invalid CSS, so CSS's own fallback
  patterns are the workarounds.
- **Diagnostics**: ~120 codes, each with a page in `docs/codes/`, rendered in
  the style of Dado's own compiler.
- **Text through the platform**: shaping, fallback and rasterisation via the
  system's font stack (fontconfig + FreeType + HarfBuzz, CoreText,
  DirectWrite) behind `text.TextSystem`; no font stack is vendored.
- **Form controls** (FORMS.md): text fields, number, range, checkboxes,
  radios, buttons, select (drop-down and list box), textarea, progress,
  meter, fieldset/legend — laid out and painted like Chrome 158, editable
  (caret, selection, clipboard, undo), validated with Chrome's messages, and
  submitted to the host; `appearance`, `::placeholder`, the form DOM APIs.
- **Painting through a backend**: `backend.Backend` (rects, quads, ellipses,
  glyph runs, anti-aliased coverage masks for rounded corners and blurred
  shadows, clips, layers); `backends/raylib` is the default one,
  `backends/sokol` (sokol_gfx + sokol_gp: GL on Linux, Metal on macOS, D3D11
  on Windows) the second. Both take window input into a live page and repaint
  only what changed.
- **Incremental**: a style session, a DOM mutation log, incremental restyle
  and layout reuse, shaped-text caching, paint culling, partial repaint and
  frame skipping (ARCHITECTURE.md).
- **The dashboard** (examples/dashboard): an operations dashboard written as
  an ordinary web page (mail, composer, contacts, settings, every basic
  control, scrolling panes, a dialog, toasts, keyboard shortcuts) running
  natively on raylib or sokol, with a scripted session replayed in Chrome for
  comparison (docs/dashboard-parity.md).
- **Scripting** (SCRIPTING.md): JavaScript in quickjs-ng with a defined DOM
  subset, and DadoScript classes compiled with the host application, on one
  shared DOM; the HTML script processing model incl. parser-blocking scripts,
  modules, timers, events, hit-testing and layout queries.
- **Checked against Chrome**: `tools/oracle` renders every test page in
  headless Chrome and compares element boxes numerically: 89 of 95 pages
  match within 1px and one more within 1.2px; the other five are documented,
  deliberate differences (tests/EXPECTED_DIFFERENCES.md).

## Tools

| | |
|---|---|
| `tools/snap` | `snap page.html out.png [w h] [boxes.jsonl]` — render to PNG, print diagnostics |
| `tools/view` | `view page.html` — a window: live reload, resize, scroll, scripts, F1 diagnostics, HiDPI (`--lodpi` for 1x) |
| `examples/todo` | an interactive page mixing JavaScript and DadoScript; `-v` prints console output and notes; `--session dir` replays a scripted session to PNGs |
| `tools/snap_sokol` | `snap_sokol page.html out.png [w h] [--scale S]` or `--window` — tools/snap on the sokol backend (PNG on OpenGL only; needs a display, Xvfb will do) |
| `tools/snap_sokol_egl` | snap_sokol with no window, on Mesa's surfaceless EGL (Linux) |
| `tools/bench` | `bench page.html [--iters N] [--only name]` — times the live pipeline per scenario (load, idle frame, restyle, hover, keys, wheel, …) and per phase |
| `examples/dashboard` | the dashboard in a raylib window; `--session dir` replays a 26-step session to PNGs and checks the final state |
| `examples/dashboard_sokol` | the same dashboard in a sokol_app window |
| `tools/oracle` | the Chrome comparison (`run_all.sh`); `dash_session.mjs` replays the dashboard session in Chrome and `dash_compare.py` compares its frames with the native ones |
| `tools/test_all.sh` | every test suite, the demo session and the Chrome comparison |

## Documents

- SUBSET.md — the CSS/HTML contract
- SCRIPTING.md — the scripting contract
- FORMS.md — the form controls contract
- ARCHITECTURE.md — packages, stage contracts, conventions, the incremental pipeline
- docs/dashboard-parity.md — the dashboard against Chrome
- ROADMAP.md — what's next
- STATUS.md — what is built and verified

## Building

A program imports the API as `import "vendor:veneer"` (`veneer.load`,
`veneer.layout`, `veneer.paint`) and any other package by its path under
Veneer: `import "vendor:veneer/backends/raylib"`,
`import "vendor:veneer/textsys/linux"`. HTML parsing is `vendor:lexbor`, and
the sokol backend uses `vendor:sokol`.

System libraries: raylib 6.0 for the raylib backend and the programs on it;
for text, fontconfig, FreeType and HarfBuzz on Linux, CoreText on macOS,
DirectWrite on Windows.

The tools, examples and tests are packages of Veneer, each named by its
address from any directory:

```
dado build vendor:veneer/tools/snap -o snap
dado build vendor:veneer/tools/view -o view
dado build vendor:veneer/tools/snap_sokol -o snap_sokol
dado run vendor:veneer/tools/snap -- page.html out.png
dado test vendor:veneer/layout          # any package
```

Without `-o` a program goes into the project's `build/` (`./build` outside
a project), at `build/collections/vendor/veneer/tools/snap`; nothing is
written inside the collections. `tools/test_all.sh`, which runs everything,
is run from Veneer's own directory: `vendor/veneer` under the `collections`
directory that `dado where` prints.

**macOS:** `brew install raylib` for the raylib programs (tools/snap,
tools/view, examples/todo, examples/dashboard). The sokol programs need only
the Xcode command line tools; sokol draws with Metal there, so snap_sokol's
PNG output (read back from GL) is not available — use `--window`, or
tools/snap for a PNG.
