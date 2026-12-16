# Veneer architecture

Veneer parses HTML and CSS and renders a defined subset of CSS (SUBSET.md)
through a pluggable backend, reporting everything it does not accept as
diagnostics. It is written in Dado and calls lexbor (C) for HTML parsing.
(lexbor's selector engine was surveyed and rejected: it refuses every
pseudo-element and many Level 4 pseudo-classes; see selectors.dado in `vendor:lexbor`.)

## Text: the platform's font stack, not ours

Veneer does not vendor a font stack. Text goes through the system's own APIs
behind the `text.TextSystem` trait (text/text.dado): font matching and
fallback, metrics, **shaping** into glyph runs (so ligatures, kerning and complex
scripts come from the platform shaper) and glyph rasterisation.

| Platform | Package | APIs |
|---|---|---|
| Linux | `textsys/linux` | fontconfig + FreeType + HarfBuzz (system libraries) |
| macOS | `textsys/coretext` | CoreText / CoreGraphics |
| Windows | `textsys/directwrite` | DirectWrite |

Layout depends only on `TextSystem` (it measures by shaping). The painter
`backend.Backend` draws the glyph runs layout produced (`draw_glyphs`) and asks
the same `TextSystem` for glyph images when it rasterises itself (the raylib
backend is created with it and caches the images in texture atlases). The
host creates the platform's text system once and passes it to `veneer.load`,
`veneer.layout` and the backend's constructor (tools/snap picks it with
`when #OS`).

## Pipeline

```
 HTML text ──lexbor──▶ DOM ─┬─▶ sources: <style> texts, style="" texts, host sheets, UA sheet
                            │        │
                            │   css/syntax (CSS Syntax 3) ──▶ rule trees + syntax diagnostics
                            │        │
                            │   css/props + css/values ──▶ typed declarations + subset diagnostics
                            │        │
                            └─▶ style: @media/@supports/@layer, selector matching (lexbor),
                                cascade, var(), inheritance, computed values, counters, content
                                     │
                                layout: box tree ─▶ block/inline/flex/positioned ─▶ fragments + glyphs
                                     │                     ▲ fonts, metrics, shaping (TextSystem)
                                paint: stacking contexts, Appendix E order ─▶ Backend calls
                                                           (glyph images: the same TextSystem)
```

Every stage appends to one `diag.List`. Every piece of input carries a
`base.Span` into `diag.Sources`, so any diagnostic, at any stage, can show
file:line:col and the text it is about.

## Packages

| Dir | `package` | Role | Depends on |
|---|---|---|---|
| `base/` | base | Point, Size, Rect, Edges, Color, Span | — |
| `diag/` | diag | Diagnostic, List, Sources; text rendering of diagnostics; code catalogue | base |
| `text/` | text | the `TextSystem` trait: FontRequest, FontMetrics, ShapeOptions, Glyph, GlyphRun, PlacedGlyph, GlyphImage | base |
| `textsys/linux/` | textsys_linux | TextSystem on fontconfig + FreeType + HarfBuzz | text (C) |
| `textsys/coretext/` | textsys_coretext | TextSystem on CoreText (macOS) | text (C) |
| `textsys/directwrite/` | textsys_directwrite | TextSystem on DirectWrite (Windows) | text (C) |
| `resources/` | resources | the host's `Loader` trait (`LoaderRef` in `veneer.Options.loader`), `FileLoader` (relative and file:// URLs against `base_dir`), data: URL decoding | — |
| `source/` | source | source positions in the HTML that lexbor's DOM does not keep: a minimal scan of the raw HTML (`scan_html`) for `<style>` texts, `style=""` values and `<script>` tags and texts, correlated with the DOM in document order and checked by content (`locate_styles`, `locate_scripts`); `line_col` | lexbor |
| `images/` | images | the per-document image `Store` (premultiplied RGBA8, generation-counted), decoding through a stb_image sidecar, the gradient rasteriser shared with canvas, the URL/raster cache (`Library`) | resources (C) |
| `raster/` | raster | the software rasterizer (svg and canvas): paths and transforms, flattening, exact-area coverage (nonzero/evenodd), strokes and dashes, clip masks, a premultiplied RGBA8 surface with Porter-Duff and blend modes | core:math |
| `svg/` | svg | inline `<svg>`: parsing, rendering through raster/, the per-(node, size, scale, colour) image cache | raster, images, lexbor |
| `anim/` | anim | the animation engine: timing functions, transform matrices (`base.Affine`), interpolation, CSS animations and transitions, events, next wake-up | base, css/props, css/computed |
| `canvas/` | canvas | the 2D context on raster/: state, paths, styles, text through the TextSystem, image data, PNG/JPEG encoding | raster, images, text, css/color |
| `canvas/api/` | canvas2d | the script-facing canvas API (handles) for JS and DadoScript | canvas, dom |
| `fonts/` | fonts | font sniffing, a zlib inflate, WOFF 1.0 → sfnt | — |
| `css/fontface/` | fontface | `@font-face` descriptors (src, ranges, unicode-range) | syntax, diag |
| `backend/` | backend | the `Backend` trait (painting primitives, `fill_mask`, `draw_glyphs`, `draw_image`, `push_transform`/`pop_transform` with kept layers) | base, masks, text |
| `masks/` | masks | coverage masks: rounded rects, rings, Gaussian-blurred shadows (exact coverage, separable blur), nine-patch planning at device scale, shared-corner keys and a key cache; `Backend.fill_mask` draws one (backends cache the images in mask atlases) | base |
| `unicode/` | unicode | UTF-8 decode, UAX #14 line breaking, UAX #29 grapheme clusters, case mapping | — |
| `css/syntax/` | syntax | CSS Syntax 3: tokenizer, rule and declaration parsing, error recovery | base, diag |
| `css/selectors/` | selectors | Selectors 4 parser, specificity, matcher over the lexbor DOM, rule-index keys, selector diagnostics (CSS05xx) | base, diag, syntax, lexbor |
| `css/color/` | color | Color 4: every syntax, conversion and gamut mapping to sRGB | base, diag, syntax |
| `css/props/` | props | the property registry: every known property name; for the subset's, id, inheritance, initial value, shorthand expansion, logical→physical mapping | — |
| `css/values/` | values | value grammars → typed specified values; calc(); Color 4; the subset gate (rules 1–5) | base, diag, syntax, props |
| `css/computed/` | computed | the computed style, the contract between style and layout/paint: one `ComputedStyle` per element and per ::before/::after/::marker, every in-subset physical longhand as its computed value, variable-size data in the per-document `StyleStore` | base, css/props |
| `css/counters/` | counters | CSS Counter Styles 3 (counter styles, their generation algorithms, `@counter-style`, `symbols()`) and the counter scoping of CSS Lists 3 §4 that the cascade drives | base, diag, syntax, unicode |
| `style/` | style | collect sheets, conditional rules, cascade, var(), computed style, counters, generated content | all of the above, lexbor |
| `styletree/` | styletree | the styled tree: what the cascade produces and layout consumes, flat and index-linked (elements, text, ::before/::after…), and the form controls' static facts (`Control`) | lexbor |
| `layout/` | layout | box tree, formatting contexts (block, inline, flex, table: table_boxgen/table_grid/table.dado, Blink's column algorithms), fragments, shaped glyphs | base, text, style, unicode |
| `paint/` | paint | stacking contexts and painting order → Backend (rounded backgrounds, solid/double rounded borders, outlines and box-shadows are one `fill_mask` each) | base, backend, masks, text, style, layout |
| `forms/` | forms | form control state (FORMS.md): the per-document `Store` (values, checkedness, selectedness, dirty tracking), associations index, constraint validation with Chrome 158's messages, numbers and stepping, submission and reset, the editing engine with undo | lexbor, unicode |
| `dom/` | dom | the live document shared by the two script runtimes: the DOM layer script/js builds its DOM subset on and the API a DadoScript page calls directly (`Node` handles, events, mutation, queries) | lexbor, forms, selectors, syntax, diag |
| `editing/` | editing | contenteditable (FORMS.md): the DOM selection, editing commands over the DOM through dom/'s mutation API (typing, Enter, delete, formatting, lists), undo, execCommand/queryCommandState, the script-side Selection/Range answers, innerText | dom, unicode, lexbor |
| `textcache/` | textcache | shaped runs remembered across relayouts (`Cache`, one per Document, in front of `TextSystem.shape`; heap, two generations) | text |
| (the root) | veneer | the public API (incl. `update_layout`, damage, scrolling, static form state) | everything |
| `script/` | script | the seam between the page host (live/) and the script runtimes (script/js, script/dados): SCRIPTING.md is the contract | base, diag |
| `live/` | live | the live page host: a `Page` owns one document while it is shown (DOM, script runtimes, hover/active/focus, input queue, hit-testing), runs the event loop turn (`frame`) and restyles and relays out in two generation arenas | veneer, base, diag, text, dom, script, selectors, computed, style, styletree, layout, paint, anim, canvas, editing, forms, source, lexbor |
| `backends/raylib/` | raylib_backend | the default Backend (raylib 6.0): glyph cache over `TextSystem.rasterize`, mask atlases, `begin_frame_keep`, PNG output; window input (`poll_input`) | base, backend, masks, text, vendor:raylib |
| `backends/raylib/live_input/` | raylib_live | one frame of raylib input to a live page (`feed`), partial repaint (`repaint`, `idle`), `RaylibClipboard` | raylib_backend, live, veneer |
| `backends/sokol/` | sokol_backend | the second Backend: sokol_gfx + sokol_gp, offscreen frames, layers, glyph and mask atlases, `begin_frame_keep`, PNG (GL read-back only); sokol_app event translation (`input_event`) | base, backend, masks, text, vendor:sokol |
| `backends/sokol/live_input/` | sokol_live | sokol_app input to a live page (`feed`), partial repaint (`repaint`), frame pacing (`pace`), `SokolClipboard` | sokol_backend, live, veneer |
| `tools/snap/` | main | `snap page.html out.png [width]`: headless render | veneer, raylib_backend, textsys/* |
| `tools/view/` | main | a window that renders a file and re-renders on change | veneer, raylib_backend |
| `tools/snap_sokol/`, `tools/snap_sokol_egl/` | main | snap on the sokol backend (a window / Mesa surfaceless EGL) | veneer, sokol_backend, textsys/* |
| `tools/bench/` | main | times the live pipeline per scenario and phase | live, veneer, raylib_backend |
| `examples/dashboard/`, `examples/dashboard_sokol/` | main | the dashboard on raylib / sokol; `examples/dashboard/shared/` (dashboard_shared) is what both hosts share | live, raylib_live / sokol_live |
| `tests/` | — | pages, expected PNGs, expected diagnostics | — |

Imports name the collection: `import "vendor:veneer/base"`, and `import lexbor "vendor:lexbor"` for the HTML parser and DOM.

## Conventions (every package)

- **Indices, not pointers.** Trees and graphs are flat `ref []T` arrays linked by
  `i32` indices (`-1` = none). Nothing stores a `^T` or a view (`[]const char8`, `[]T`)
  into another structure's storage, because `#append` moves storage and Dado
  rightly refuses or warns about the stale view. Text is referred to by `Span`
  (into a source) or by `(begin, len)` into an owned string pool.
- **One arena per document.** `veneer` creates an arena per document and runs every
  stage under `using arena.allocator(&doc.arena):`. Stages may allocate freely
  and need no `#delete` discipline for document data. Long-lived things that
  outlive a document (the backend's glyph cache, the text system's caches) use `#heap`.
- **Never print.** Report through `diag.List` (`diag.report(...)`).
- **Spans everywhere.** Anything that can be wrong carries the span to blame.
- **The subset is data.** What is in or out lives in one place (`css/props` for
  properties, `css/values` for value types and layout modes (css/values imports css/color; css/color takes
  calc through a `MathParser` hook and never imports css/values), `style` for
  selectors and at-rules), keyed to SUBSET.md's rules. Code never hardcodes
  "unsupported" in scattered places.
- **Not implemented ≠ out.** A feature that is in the subset but not built yet
  reports `IMP0001` (note) and behaves as if the declaration was dropped.
- **f32 CSS px** for geometry; **f64** inside calc() and colour maths.
- Doc comments (`//`) on every public declaration: one sentence saying what it
  is for.

## Stage contracts

### css/syntax

`parse_stylesheet(^diag.Sources, i32 source, ^diag.List) -> Stylesheet` and
`parse_declarations(…)` for `style=""`, plus `parse_component_values` (used for
var() substitution and `@supports` conditions). It follows CSS Syntax 3 to the
letter, including its error recovery, and reports every "parse error" the spec
names (`CSS00xx`), with the span and the cause ("unclosed `(` opened here",
"`;` missing before `color`" when a value runs into the next declaration, etc.).

The output is flat:

- `tokens: ref []Token`. A Token has a kind (CSS Syntax 3's token types), a span,
  numeric value and type flag, unit/name text as `(begin, len)` into the
  sheet's `pool`, and for `(`, `[`, `{` and function tokens the index of the
  matching close (or -1 when unclosed). Component values are therefore token
  ranges.
- `rules: ref []Rule`: style or at-rule, prelude token range and span, at-rule
  name, block kind, child rule range, declaration range.
- `decls: ref []Decl`: name (pool text and span), value token range and span
  (trimmed, without `!important`), `important`, and the whole declaration's span.

### css/props

Generated from `third_party/data/properties.json` (mdn-data) plus SUBSET.md by a
generator script checked into `css/props/gen/`. It provides:

- `lookup(name) -> (Kind, PropId)`, where Kind is `Longhand`, `Shorthand`,
  `Custom` (`--*`), `Out` (a real property that is not in the subset), or `Unknown`.
- For each in-subset longhand: inherited?, initial value as CSS text,
  applies-to, and how percentages resolve.
- For each shorthand: its longhands. For each logical property: its physical
  one in `horizontal-tb`/`ltr`.

### css/values

`parse_declaration(Decl, ^Stylesheet, ^Values, ^diag.List) -> bool` turns one
declaration into `(longhand, specified value)` pairs (several for a shorthand),
or reports why not. This is where rules 1–5 are enforced: Unknown → CSS01xx,
Out → CSS02xx, out value type → CSS03xx, out layout mode → CSS04xx,
grammar mismatch → CSS01xx. Each says why and suggests a workaround from the
catalogue.

Specified values live in a per-document `Values` store (flat, indexed): keyword,
number, integer, percentage, dimension (value + unit), colour (resolved to
`base.Color`, or `currentcolor`/system colour), string, custom-ident, calc tree,
lists. Values containing `var()` are kept as token ranges until computed-value
time. Color 4 conversion (every space, gamut mapping) lives here too.

### style

1. Collect sources in cascade order: the UA sheet (`style/ua.css`, HTML §15
   restricted to the subset), host user sheets, then author `<style>` elements
   and host author sheets in document order, then `style=""`.
2. Evaluate `@media` (against a host `Environment`: viewport, colour scheme, …),
   `@supports` (against the subset), and `@layer` ordering.
3. Parse each style rule's prelude as a selector list with css/selectors. Out
   families → CSS05xx, and the rule is dropped.
4. For each element, plus its `::before`, `::after` and `::marker`, match rules and
   order declarations by origin, layer, importance, specificity and order. Then
   apply var(), `all`, the CSS-wide keywords, inheritance, and computed values
   (em/rem/ex/ch/…/vw → px, keywords → numbers, currentcolor kept as a keyword).
5. Counters (`counter-*`, list items, `@counter-style`) and `content` produce the
   generated text.

Output: a styled tree (element/pseudo/text nodes, index-linked) and one
`ComputedStyle` per element/pseudo. `ComputedStyle` has one typed field per
in-subset longhand, ready for layout. Percentages and `auto` are left for
layout to resolve.

### layout

Box tree generation (CSS Display 3: anonymous block/inline boxes, `contents`,
`none`, list markers, generated content, white-space processing), then
formatting contexts:

- **block**: width calculation (CSS 2.1 §10.3), margin collapsing (§8.3.1), BFC
  roots, `overflow` clipping, `min/max`, `box-sizing`, intrinsic sizes
  (min-content/max-content/fit-content), and Box Alignment in block layout.
- **inline**: line boxes, UAX #14 break opportunities as modified by
  `white-space`, `word-break`, `line-break`, `overflow-wrap`, `hyphens`;
  `vertical-align`, `line-height`, `text-align*`, `text-indent`, `letter-spacing`,
  `word-spacing`, `text-transform`, `text-overflow`, small caps (the face's
  own `smcp` for `small-caps` when `TextSystem.has_small_caps`, else
  synthesis), inline-block atoms.
- **flex**: Flexbox 1 §9 in full, with Box Alignment.
- **positioned**: relative, sticky (laid out at scroll 0; paint shifts it for the current offsets, layout/scroll.dado), absolute and fixed
  containing blocks, static position, inset resolution.

Fonts, metrics and widths come from the `text.TextSystem` (a parameter: layout
is generic over it); layout never sees the Backend. Each Text item (a run of
one font and style in a paragraph) is shaped once, whole; the width of any
sub-range is the sum of the advances of the glyphs whose cluster starts in it,
so a glyph cluster (a ligature) is unbreakable: break opportunities inside one
are removed. letter-spacing ≠ 0 shapes without optional ligatures. Kerning
across an inline-box boundary that changes nothing is measured by shaping the
pair (CSS Text 3 "shaping across element boundaries"). Output: fragments, a
flat array of boxes, line boxes, text runs (each with its shaped glyphs in
`Layout.glyphs`, clusters as offsets into `Layout.text`) and markers, each with
an absolute border-box rect, its style, and paint info.

### paint

Stacking contexts and the CSS 2.1 Appendix E painting order. Backgrounds
(`background-clip`), borders (every style, mitred corners as quads), outlines,
text (one `draw_glyphs` per text fragment: its glyphs at their advances, with
letter-spacing after each grapheme cluster and word-spacing/justification
after each word separator), decorations, markers. `opacity` becomes `push_layer`, and `overflow`
clipping becomes `push_clip`. Rounded backgrounds and borders, outlines that
follow a radius, box-shadows and the focus ring are coverage masks
(`masks.Mask`) drawn with `Backend.fill_mask`; the backend plans them into
nine-patch cells and caches the cell images. Paint culls against ink bounds
and an area (the viewport or the damage).

### Form controls

FORMS.md is the contract.
Form state is not DOM: values, checkedness, selection and open state live in
`forms.Store` (one per document), which marks a control dirty with a change
kind instead of bumping `dom.generation()`. Each stage owns its part: style
gives `appearance`, the author-styled bit (`ComputedStyle.ui.author_frame`)
and Chrome 158's UA box model; styletree marks controls (`BOX_CONTROL`) and
gives each an *island*, its inside laid out apart on `#heap`; layout sizes
controls (layout/controls.dado) and re-lays out one island in an unchanged
border box (`relayout_control`, else the caller lays out the document);
paint draws the native parts from the measured theme (paint/theme.dado,
paint/controls.dado); dom adds the form API, click activation and event
payloads; live edits, handles keys, pointer, clipboard, the select popup and
validation reports. A control state change restyles only when the page's
selectors depend on it (`form_deps`); otherwise it is a control relayout or
a paint.

### Incremental pipeline

A change costs what it touches:

- **Style session** (style/session.dado): the sheets are parsed once and
  kept with the rule index across restyles; a changed `style=""` is parsed
  again alone.
- **Mutation log** (dom/state.dado): every DOM mutation is recorded for the
  host to drain; invalidation (style/invalidation.dado) turns records and
  user-action state changes into dirty elements, through selector feature
  sets, so a change no rule can see restyles nothing.
- **Change levels** (style/incremental.dado): the incremental walk reuses
  clean elements' styles at the same indices and classifies each changed
  element `None`, `Paint`, `Layout` or `BoxTree`.
- **`veneer.update_layout`**: lays out again from those levels, reusing the
  previous layout (layout/reuse.dado): paint-only changes in place, relayout
  under relayout boundaries, box-tree changes spliced; it falls back to a
  full `layout` and says why. Shaping goes through `textcache`.
- **Damage** (damage.dado): `needs_paint`, `dirty_rect`,
  `invalidate_rect/node/all`; `paint_dirty` repaints only the damage, culled
  by ink bounds (layout/ink.dado), over a frame begun with
  `begin_frame_keep`. A host that gets `needs_paint` false neither paints nor
  presents.

### veneer (public API)

```
textsys_linux.LinuxText ts = textsys_linux.create()          // the platform's TextSystem
raylib_backend.RaylibBackend b = raylib_backend.create(o, &ts)
Document doc = veneer.load(html_text, &options, &ts)          // parse + style (ex/ch/cap/ic from ts)
veneer.layout(&doc, &ts, viewport)                            // fonts, shaping, measurement
veneer.paint(&doc, &b)                                        // draws (glyph images from ts)
ref []char8 report = veneer.diagnostics_text(&doc, false)
```

Scripting hosts (SCRIPTING.md) mutate `doc.styled.doc` (the lexbor document) and call
`veneer.restyle(&doc, &opts, &ts)`, which re-runs the cascade on the live DOM
(`style.style_dom`), recomputing style diagnostics; script diagnostics are kept in
`script_sources`/`script_diags`. `load_dom` styles a document the host parsed itself.

`Options`: extra author/user stylesheets, the `Environment` (viewport, media
features, `:hover`/`:focus` state, `:target` fragment, system colours and fonts).

## Toolchain notes

- `dado check <pkg>` type-checks. `DADO_TARGET=aarch64-apple-darwin` (or a
  Windows triple) checks another platform's `when #OS` code from Linux.
- C: HTML parsing is `vendor:lexbor`; Veneer reaches it through that
  package's Dado API only.
- raylib: `vendor:raylib` binds raylib 6.0.
