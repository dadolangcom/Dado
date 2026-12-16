# Status (2026-12-10)

Everything below is built. Its tests run under ASan + UBSan with `dado test`;
`tools/test_all.sh` runs every suite, the todo and dashboard sessions and the
Chrome comparison. The raylib and sokol backends need raylib and OpenGL, and
the text systems their platform's font stack (FreeType, HarfBuzz and
fontconfig; CoreText; DirectWrite).

## Pipeline

| Stage | Package | State |
|---|---|---|
| HTML parsing, DOM, mutation, chunked parsing, source positions | vendor:lexbor | done |
| CSS Syntax 3 tokenizer/parser with diagnostics | css/syntax | done |
| Property registry (generated from mdn-data) | css/props | done (155 longhands, 45 shorthands) |
| Value grammars, calc(), the subset gate | css/values | done (every in-subset property) |
| Color 4 incl. gamut mapping | css/color | done |
| Selectors 4 parser/matcher (input pseudo-classes from live form state, `::placeholder`) | css/selectors | done |
| Counter Styles 3, counters | css/counters | done |
| Cascade 5, @media/@supports/@layer, var(), computed values, generated content; `appearance`, Chrome 158 UA forms sheet | style | done |
| Style session (sheets parsed once), invalidation from the DOM mutation log, incremental restyle with change levels | style, dom | done (ARCHITECTURE.md) |
| Box tree, block, inline, intrinsic sizes, flex, positioned | layout | done |
| Scroll containers: scroll metrics, per-document scroll state, sticky/fixed, overlay scrollbars, wheel/key scrolling with chaining, CSSOM scroll APIs | layout, veneer, paint, live | done |
| Layout reuse: `update_layout` (paint-only restyle in place, relayout boundaries, box-tree changes), O(trial) flex trials | layout, veneer | done |
| Shaped-run cache across relayouts | textcache | done |
| Stacking, painting order, borders, decorations, clipping, opacity | paint | done |
| `border-radius`, `box-shadow` (outer and inset, blurred) | paint | done (pages 079–083) |
| Anti-aliased coverage masks (rounded rects, rings, blurred shadows, nine-patch, cache) through `Backend.fill_mask` | masks, backends | done |
| Paint culling (ink bounds), damage, partial repaint, frame skipping | paint, veneer, backends | done |
| Form controls (FORMS.md): state store, validation with Chrome's messages, submission, editing with undo; layout, native painting with a Chrome 158 theme, focus ring, rendered legend, select popup / list box; interaction in live | forms, style, layout, paint, dom, live | done (pages `forms-*`) |
| Unicode: UAX #14, UAX #29, case mapping | unicode | done (official conformance tests pass) |
| Text: fontconfig + FreeType + HarfBuzz | textsys/linux | done, verified |
| Text: CoreText | textsys/coretext | written; **not yet built on macOS** |
| Text: DirectWrite | textsys/directwrite | cross-compiles for Windows; **not yet run on Windows** |
| raylib backend (glyph cache, Skia mask gamma, mask atlases, dirty-row atlas uploads, `begin_frame_keep`) | backends/raylib | done |
| raylib window input → live (`poll_input`, `raylib_live.feed`/`repaint`/`idle`, clipboard) | backends/raylib, backends/raylib/live_input | done |
| sokol backend (sokol_gp; offscreen frames, layers, glyph and mask atlases, PNG on GL) | backends/sokol | done on Linux (GL); checks for macOS (Metal) and Windows (D3D11), **not yet run there** |
| sokol_app input → live (`sokol_live.feed`/`repaint`/`pace`, clipboard, cursor, HiDPI) | backends/sokol, backends/sokol/live_input | done |
| Images through the host's loader: `resources/` (Loader, FileLoader, data: URLs), `images/` (decode via stb_image, per-document store), `Backend.draw_image` in both backends with a texture cache keyed by (id, generation) | resources, images, backends | done |
| Web fonts: `@font-face` (TTF/OTF/WOFF1), CSS Fonts 4 matching, unicode-range, per-glyph fallback; `TextSystem.add_font_data` | css/fontface, fonts, text, textsys/*, style, veneer | done on Linux; CoreText/DirectWrite written, not built |
| `<img>`, `background-image` (url + gradients, layers), `aspect-ratio`, `object-fit/position`; late loads relayout/repaint only their box | images, layout, paint, style, veneer, live | done (pages 094–097) |
| Software rasterizer: paths, exact-area AA coverage (nonzero/evenodd), strokes (own Skia-style stroker; Clipper2 vendored, unused), dashes, clip masks, Porter-Duff + blend compositing | raster | done |
| Inline `<svg>` icons (shapes, use/symbol, transforms, strokes, currentColor), cached per (node, size, scale, colour) | svg, paint | done (pages 091–093) |
| CSS transforms (2D, flattened 3D), transitions, @keyframes animations, requestAnimationFrame (JS + DadoScript), AnimationEvent/TransitionEvent, prefers-reduced-motion. Transform/opacity/paint-only animations write values in place (no restyle/relayout) and damage only the element's old ∪ new bounds; animated transforms are composited from kept layer textures; offscreen animations make no frames; hosts idle until `live.next_wakeup` | anim, style, layout, paint, backends, veneer, live | done (pages 098–100; tools/anim_snap) |
| `<canvas>` 2D context (canvas/ on raster/; PNG/JPEG via stb_image_write), `devicePixelRatio`; drawing damages only the canvas box | canvas, veneer, live, script | done (pages 101–102; tools/bench_canvas: 800×300 chart redrawn per frame: 1.4 ms direct, 1.7 ms through a live page (median, -O2)) |
| Table layout (auto/fixed, spans, collapsed borders, captions, anonymous objects; the table is a relayout boundary) | layout, paint, style | done (pages 104–112) |
| Grid layout (placement, track sizing, alignment, abspos children; the grid is a relayout boundary) | layout | done (pages 120–129) |
| Dashboard loading states: CSS spinners, an indeterminate progress bar, skeleton shimmer and toast transitions, with `prefers-reduced-motion`. While only they animate: 0 restyles, 0 layouts, damage inside the animating boxes (session steps 37, 42); an idle page asks for no frame (step 44) | examples/dashboard, anim, veneer | done |
| Public API | veneer | done |

## Scripting (SCRIPTING.md)

| | State |
|---|---|
| Shared DOM layer (handles, mutation, queries, events, readyState, layout queries) | done |
| JavaScript runtime (quickjs-ng, DOM subset v1 + most of v2 + v3, limits, modules, timers) | done |
| DadoScript runtime (registry + generator, watchdog budget) | done |
| Live page host (processing model incl. parser-blocking scripts, hit-testing, input, :hover/:active/:focus) | done |
| Form APIs in JS and DadoScript: `HTMLInputElement`, `HTMLTextAreaElement`, `HTMLSelectElement`, `HTMLButtonElement`, `HTMLFormElement` and friends, `ValidityState`, `FormData`, focus; `input`/`change`/`submit`/`reset`/`invalid` events | done |
| Event payloads in dom/ (`KeyboardEvent`, `InputEvent`, `SubmitEvent`) | done |
| CSSOM scroll APIs (`scrollTop`/`Left`, `scrollTo`, `scrollBy`, `scrollIntoView`, `scroll` events) | done |
| `pattern` matching through quickjs-ng's RegExp | done |
| MouseEvent/PointerEvent/WheelEvent payloads, pointer capture, innerHTML/outerHTML/insertAdjacentHTML, HTMLImageElement | done |
| Not yet | `document.write` (out) |

## Verified against Chrome 158

`tools/oracle/run_all.sh`: 122 of 130 pages match Chrome's element boxes within 1px; the 7
documented differences (009, 012, 031, 072, 075, 086 within 1.2px, 095 broken images) are in
tests/EXPECTED_DIFFERENCES.md, and 100-animation-frames is checked by `tools/anim_snap` against four
Chrome frames (mean diff ≤ 0.05). Canvas pages 101–102 match Chrome's pixels (tools/oracle/canvas_compare.py).
The dashboard session replayed in Chrome (tools/oracle/dash_session.mjs with the virtual clock that also
steps CSS animations, dash_compare.py) passes all checks on both sides over 44 steps, and its frames differ
from Chrome's by a mean of 0.33 grey levels. Text: dark-on-light glyph coverage within ~1 grey
level of Chrome; light-on-dark ~6 levels lighter (ROADMAP.md).

## Known gaps

- A select popup is placed wrongly inside a scrolled container.
- Selection in text controls does not extend by word/line while dragging
  after a double/triple click.
- Lines with `sub`/`sup` are shorter than Chrome's (012, 072): we follow the
  HTML Standard's `sub, sup { line-height: normal }` (documented).
- `tools/snap_sokol_egl` finds no EGL config for desktop OpenGL on Mesa
  surfaceless here ("EGL error 12288", also with `EGL_PLATFORM=surfaceless`);
  snap_sokol under Xvfb works.
- The sokol backend's PNG read-back is GL-only: on Metal (macOS) and D3D11
  (Windows) snap_sokol refuses PNG output (`--window` works).
- The CoreText path has never been built on a real Mac (checked with
  `DADO_TARGET` and tools/mocksdk only).
- Hosts under Xvfb + llvmpipe spend ~50% CPU while driving the sokol
  dashboard (every vsync presents the kept frame through software GL).
- A ligature never spans two elements, and lines are not re-shaped at breaks.
- Hover is not recomputed after a scroll while the pointer stands still.
- Script-inserted inline scripts run at the end of the inserting task, not
  synchronously inside `appendChild`.
- lexbor's selector engine is not used (its survey is in
  selectors.dado in `vendor:lexbor`).

