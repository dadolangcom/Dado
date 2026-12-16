# The Veneer subset

This is the contract: what Veneer renders, what it refuses, and how it says so.
It is cut so that every answer to "is X supported?" is **yes** or **no**, and never
"partly".

## The rules

1. **A property is in or out, whole.** If a property is in, every value its
   specification's grammar allows is supported. The one exception is rule 2.
2. **A few value types are out everywhere.** They are listed under
   [Value types that are out](#value-types-that-are-out). A declaration that
   uses one of them is out, whatever the property, and the same goes for every
   property.
3. **Layout is cut by layout mode.** `display` chooses a layout mode, and a mode is
   in or out whole. A `display` value is in exactly when its mode is in.
4. **A shorthand is in exactly when all of its longhands are in.** A shorthand
   that only *resets* a longhand that is out (e.g. `font` resetting
   `font-variant-ligatures`) is still in, because the reset value is the initial
   one, which is all an out property ever has.
5. **Out behaves like invalid.** A declaration that is out of the subset is
   dropped exactly as a browser drops a declaration it can't parse. The cascade
   falls back to whatever else applies, and the [diagnostics](#diagnostics)
   report it. Two consequences follow. CSS's own fallback patterns work as
   workarounds here: declare a property twice with the safe value first, or
   wrap the optional styles in `@supports`. And `@supports` answers truthfully:
   `@supports (display: subgrid)`-style tests for out features are false here.
6. **Selectors are cut by family** (see [Selectors](#selectors)). A selector
   list that contains an out selector is invalid as a whole, as CSS says, and
   its rule is dropped.
7. **Each feature follows a named specification level.** "In whole" means whole
   at that level. Where the level matters, it is given next to the feature.

Two more groups exist. **Out by design** is out for good: it makes no sense for a
static renderer, e.g. animations or `@import`. **Out for now** is a candidate for
a later version.

---

## Layout modes

| Mode | `display` values | Spec | |
|---|---|---|---|
| Flow (block and inline formatting contexts) | `block`, `inline`, `inline-block`, `flow-root`, `run-in`¹, `contents`, `none`, `list-item`, and every two-value form of these (`block flow`, `inline flow-root`, `block flow list-item`, …) | CSS 2.1 §9–10, Display 3 | **in** |
| Flex | `flex`, `inline-flex`, `block flex`, `inline flex` | Flexbox 1 | **in** |
| Positioned | (chosen by `position`, not `display`) `static`, `relative`, `absolute`, `fixed`, `sticky` | Position 3 | **in** |
| Table | `table`, `inline-table`, `table-*` | CSS 2.1 §17 as Chrome lays it out: auto and fixed layout, colspan/rowspan, captions, anonymous objects, `border-collapse` with Chrome's conflict resolution, `border-spacing`, `empty-cells`, `vertical-align` in cells | **in** |
| Grid | `grid`, `inline-grid` (and `block grid`, `inline grid`) | Grid 1 + Grid 2 without subgrid: explicit/implicit tracks (fr, minmax, fit-content, repeat incl. auto-fill/auto-fit, named lines), areas, auto-placement incl. dense, the full track sizing algorithm, alignment, gaps, abspos children with grid-area containing blocks. `subgrid` is out (CSS0401) | **in** |
| Floats | (chosen by `float`) | CSS 2.1 §9.5 | out for now |
| Multi-column | (chosen by `columns`/`column-count`) | Multicol 1 | out for now |
| Ruby | `ruby`, `ruby-*` | Ruby 1 | out for now |

¹ Display 3 lets a UA treat `run-in` as `block`, and that is what we do. That is
whole support, not a partial one.

**Writing mode:** horizontal, left to right. `writing-mode`, `direction`,
`unicode-bidi` and `text-orientation` are out for now, because they need the
Unicode bidirectional algorithm and vertical layout. Every logical property and
value that is in (e.g. `margin-inline-start`, `text-align: start`) maps through
`horizontal-tb` / `ltr`, which is exact for that writing mode.

**Scrolling:** a scroll container (`overflow: scroll | auto | hidden`) and the
viewport scroll (CSS Overflow 3, CSSOM View): the wheel scrolls the innermost
container under the pointer that can still scroll that way (chaining to its
ancestors, then the viewport); arrow keys, PageUp/PageDown/Space and Home/End
scroll the focused element's nearest container when focus is not in an
editable control; `hidden` scrolls only from script. Scrollable overflow
includes the in-flow children's margins and the container's end padding, as
Chrome's does. `position: fixed` stays put and `position: sticky` sticks
against its nearest scroll container at every offset. Scrollbars are
*overlay* scrollbars: a thumb drawn over the container while it is hovered
or for a second after it scrolled, then faded; they take no layout space,
as on macOS and mobile (the spec leaves scrollbar appearance to the UA, so
this is whole support), and a thumb can be dragged. Scrolling is instant:
`scroll-behavior: smooth` and `behavior: 'smooth'` scroll at once, since
Veneer does not animate (out by design, like animations). A static render
(`veneer.paint`, snap) is at scroll position 0. Scrolling inside form
controls (text field, textarea, list box, select popup) is in (FORMS.md).

## Properties

Every property below is in **whole**, under rules 1 and 2.

### Box model and sizing: Box Model 3, Sizing 3

- `margin`, `margin-top/right/bottom/left`, `margin-block(-start/-end)`, `margin-inline(-start/-end)`
- `padding` and the same longhands
- `width`, `height`, `min-width`, `min-height`, `max-width`, `max-height`, including
  `auto`, `min-content`, `max-content`, `fit-content`, `fit-content(<length-percentage>)`
- `block-size`, `inline-size`, `min-/max-block-size`, `min-/max-inline-size`
- `box-sizing`

### Borders and backgrounds: Backgrounds and Borders 3

- `border`, `border-top/right/bottom/left`, `border-width`, `border-style`,
  `border-color`, `border-{top,right,bottom,left}-{width,style,color}`, the
  logical `border-block*` / `border-inline*` forms. All styles are included:
  `none hidden dotted dashed solid double groove ridge inset outset`.
- `background-color`, `background-clip`, `background-origin`, `background-image`,
  `background-position(-x/-y)`, `background-size`, `background-repeat`,
  `background-attachment`, and the `background` shorthand. `background-image`
  takes `url()` (through the host's loader) and the six gradient functions
  (linear/radial/conic and their `repeating-` forms, interpolated in sRGB, no
  dithering), in multiple layers with size/position/repeat (incl. `space`,
  `round`)/origin/clip. `background-attachment: fixed | local` draws as `scroll`.
- `border-radius`, `border-top-left-radius`, `border-top-right-radius`,
  `border-bottom-right-radius`, `border-bottom-left-radius`, and the logical
  `border-start-start-radius`, `border-start-end-radius`, `border-end-start-radius`,
  `border-end-end-radius`: elliptical radii (`a / b`), percentages of the border
  box, and §5.5's overlap scaling. Backgrounds, borders, outlines (which follow
  the radius, as Chrome draws them) and `overflow` clipping use the rounded
  shapes.
- `box-shadow`: outer and `inset`, offsets, blur, spread, any number of
  shadows, painted in Backgrounds 3's order (outer shadows below the
  background, inset ones between the background and the border).
- `outline`, `outline-width`, `outline-style`, `outline-color`, `outline-offset` (UI 4)

**Out for now:** `border-image` and its longhands, `corner-shape` (Backgrounds 4).

### Colour and visibility: Color 4, Display 3

- `color`, `opacity`
- `visibility`
- Every `<color>` in Color 4: hex, named colours, `rgb()/rgba()`, `hsl()/hsla()`,
  `hwb()`, `lab()`, `lch()`, `oklab()`, `oklch()`, `color()` with every predefined
  colour space, `currentcolor`, `transparent`, and system colours (their values
  come from the host), including Color 4's deprecated system colours
  (`ThreeDFace`, …), which map to the current ones as the spec says. Wide-gamut colours are gamut-mapped to sRGB with Color
  4's CSS gamut-mapping algorithm.

### Text and fonts: Fonts 4, Text 3, Text Decoration 3 (+ two from level 4)

- `font-family`, `font-size`, `font-weight`, `font-style`, `font-stretch` (`font-width`),
  `font-variant-caps`, `font` (the shorthand, including the system-font keywords,
  whose values come from the host). The backend chooses actual faces. Missing
  bold, italic or small caps are synthesised, as Fonts 4 permits.
- `line-height`, `vertical-align` (CSS 2.1 §10.8)
- `text-align`, `text-align-last`, `text-align-all`, `text-justify`, `text-indent`,
  `text-transform`, `white-space`, `tab-size`, `word-break`, `line-break`,
  `overflow-wrap` (`word-wrap`), `hyphens`, `letter-spacing`, `word-spacing`,
  `hanging-punctuation`. Line breaking follows UAX #14. With `hyphens: auto`,
  no language has a hyphenation dictionary, which Text 3 allows.
- `text-overflow` (Overflow 4: `clip`, `ellipsis`, `<string>`)
- `text-decoration`, `text-decoration-line`, `-style`, `-color`,
  `text-underline-position`, and from level 4 `text-decoration-thickness` and
  `text-underline-offset`

**Out for now:** `text-shadow`, `text-emphasis*`, `font-variant` (the shorthand),
`font-variant-ligatures/-numeric/-east-asian/-position/-alternates`,
`font-feature-settings`, `font-variation-settings`, `font-kerning`,
`font-size-adjust`, `font-synthesis*`, `font-optical-sizing`, `font-palette`,
`font-language-override`, `font-variant-emoji`, `text-decoration-skip*`.

`text-align` is the Text 3 shorthand of `text-align-all` + `text-align-last`;
`text-decoration` takes level 4's `thickness` in its grammar, as browsers do.
`white-space` is Text 3's longhand (its Text 4 sub-properties are out for now).

`aspect-ratio`, `object-fit` and `object-position` are **in** (replaced and
non-replaced boxes, block and flex).

**Also out for now** (named here so nothing is ambiguous):
`color-scheme`, `scrollbar-color`, `scrollbar-width`, and every property of a
module this file does not mention (Effects, Masking, SVG, …).

### Flex and alignment: Flexbox 1, Box Alignment 3

- `flex`, `flex-grow`, `flex-shrink`, `flex-basis`, `flex-direction`, `flex-wrap`,
  `flex-flow`, `order`
- `justify-content`, `align-content`, `align-items`, `align-self`, `justify-items`,
  `justify-self`, `place-content`, `place-items`, `place-self`: every Box
  Alignment 3 value, as it applies to flex and to block layout
- `gap`, `row-gap`, `column-gap`

### Positioning: Position 3

- `position`, `top`, `right`, `bottom`, `left`, `inset`, `inset-block(-start/-end)`,
  `inset-inline(-start/-end)`, `z-index`. Painting order and stacking contexts
  follow CSS 2.1 Appendix E.

### Overflow: Overflow 3

- `overflow`, `overflow-x`, `overflow-y`, `overflow-block`, `overflow-inline`,
  `overflow-clip-margin`, `scrollbar-gutter` (no visible effect with overlay scrollbars)

### Lists, counters, generated content: Lists 3, Counter Styles 3, CSS 2.1 §12

- `list-style`, `list-style-type`, `list-style-position`, `list-style-image`
  (always `none`: rule 2)
- `counter-reset`, `counter-increment`, `counter-set`
- `content` (on `::before`, `::after`, `::marker`): strings, `counter()`, `counters()`,
  `attr(<name>)` (the CSS 2.1 string form), `open-quote`, `close-quote`,
  `no-open-quote`, `no-close-quote`, `normal`, `none`, and Generated Content 3's
  alt text (`content: "★" / "star"`), which is accepted: it is only spoken, so
  the render is the same as a browser's
- `quotes`
- Every predefined counter style in Counter Styles 3, and `@counter-style`

### Interaction: UI 4 and friends

- `appearance` (UI 4 §8.2), whole: `none` drops a control's native frame and
  parts, `auto` draws them unless the control is author-styled, as Chrome
  does (FORMS.md, *The look*)
- `accent-color`: colours checkbox, radio, range and progress
- `caret-color`: the caret's colour in text controls (`auto` = `currentcolor`)
- `resize`: textarea (and any scroll container with `resize` ≠ `none`) shows
  a grip; dragging it sets the element's inline `width`/`height`
- `cursor`: not drawn; the host may read it (`live.cursor_at`) and set the
  system cursor. `url()` in `cursor` is out by rule 2
- `user-select`: text controls always select; page text selection is out for
  now, so elsewhere it has no effect
- `pointer-events`, `touch-action`, `scroll-behavior` (scrolling is instant,
  see "Scrolling"): parsed (whole grammar), no visible effect, so that
  ordinary stylesheets produce no noise

### Cascade and variables: Cascade 5, Variables 1

- `all`
- Custom properties (`--*`) and `var()`
- The CSS-wide keywords `initial`, `inherit`, `unset`, `revert`, `revert-layer`

### Transforms: Transforms 1 and 2 (flattened)
- `transform`, `transform-origin`, `transform-box`, `translate`, `rotate`,
  `scale`. Every element is flattened into its parent's plane (no
  `perspective`, no `preserve-3d`), so 3D functions act through their 2D
  affine part; `perspective()` and projective `matrix3d()` are drawn with
  their affine part.

### Animation: Transitions 1, Animations 1, Easing 2
- `transition*`, `animation*`, `@keyframes`, every timing function, the
  transition and animation events; `prefers-reduced-motion`.
- **Out for now:** `perspective*`, `transform-style`, `backface-visibility`,
  the Web Animations API, scroll/view timelines, `animation-composition`,
  `@starting-style`.

## Value types

Values and Units 4, **in whole**:

- every `<length>` unit. Absolute: `px cm mm Q in pt pc`. Font-relative: `em rem ex rex cap rcap ch rch ic ric lh rlh`. Viewport: `vw vh vi vb vmin vmax` and the `s`/`l`/`d` variants. Container: `cq*`, which with no query container resolve to the small-viewport units, as the spec says
- `<percentage>`, `<number>`, `<integer>`, `<angle>`, `<ratio>`
- every math function: `calc() min() max() clamp() round() mod() rem() sin() cos() tan() asin() acos() atan() atan2() pow() sqrt() hypot() log() exp() abs() sign()` and the constants `e pi infinity -infinity NaN`
- `<string>`, `<custom-ident>`, `<color>` (above)

### Value types that are out

| Value type | Covers | Why |
|---|---|---|
| `<image>` | `image()`, `image-set()`, `cross-fade()`, `element()`; gradients' `in <colorspace>` | Out for now. `url()` (through `veneer.Options.loader`) and every gradient function are in. |
| `<url>` | anywhere it appears | Out by design: no resource loading |
| Color 5 functions | `color-mix()`, relative colour syntax (`rgb(from …)`), `light-dark()`, `contrast-color()` | Out for now: Color 4 is the level |
| `attr()` with a type | `attr(x type(<length>))` (Values 5) | Out for now: the CSS 2.1 string `attr()` in `content` is in |
| Values 5 functions | `env()`, `if()`, `inherit()`, `random()`, `sibling-index()`, … | Out for now: Values 4 is the level |
| `<time>`, `<frequency>`, `<resolution>` as property values | | No property in the subset takes them |

## At-rules

| At-rule | Spec | |
|---|---|---|
| `@media` | Media Queries 4: every media type and feature, answered by the host's environment (viewport, `prefers-color-scheme`, `hover`, `pointer`, …) | **in** |
| `@supports` | Conditional 3: answered against *this* subset | **in** |
| `@layer` | Cascade 5 | **in** |
| `@counter-style` | Counter Styles 3 | **in** |
| `@namespace` | Namespaces 3 | **in** |
| nested style rules and `&` | CSS Nesting 1 | out for now |
| `@import` | | out by design: no resource loading (the host passes extra stylesheets to the API instead) |
| `@font-face` | CSS Fonts 4 | **in**: `font-family`, `src` (url/format/tech; TTF, OTF, WOFF 1.0; WOFF2 and `local()` skipped with CSS0624), `font-weight`/`font-style`/`font-stretch` ranges, `unicode-range`, `font-display` (accepted). Faces are matched per CSS Fonts 4 §5.2 and take part in per-character fallback. Fonts load synchronously through `veneer.Options.loader`; a face that fails is CSS0625 |
| `@keyframes`, `@property`, `@page`, `@container`, `@scope`, `@starting-style`, `@font-feature-values`, `@font-palette-values`, `@view-transition` | | out (by design for animation and paging; for now otherwise) |

## Selectors

Selectors 4, in whole except for the families marked out:

| Family | |
|---|---|
| type, universal, `#id`, `.class`, namespaces | **in** |
| attribute: `[a] [a=v] [a~=v] [a\|=v] [a^=v] [a$=v] [a*=v]`, `i`/`s` flags | **in** |
| combinators: descendant, `>`, `+`, `~` | **in** |
| logical: `:is() :where() :not() :has()` | **in** |
| tree-structural: `:root :empty`¹ `:first-child :last-child :only-child :nth-child(An+B [of S]) :nth-last-child() :first-of-type :last-of-type :only-of-type :nth-of-type() :nth-last-of-type()` | **in** |
| linguistic: `:lang()`, `:dir()` | **in** (`:dir(ltr)` matches everything, because the writing mode is LTR) |
| location: `:link :any-link :visited :target :scope :local-link` | **in**. `:visited` never matches (there is no history). `:target` matches the host-supplied fragment, if any |
| user action: `:hover :active :focus :focus-visible :focus-within` | **in**, matching the host-supplied state, by default none (note CSS0510; not reported when the host supplies it, as a live page does) |
| input: `:enabled :disabled :checked :indeterminate :default :placeholder-shown :required :optional :read-only :read-write :valid :invalid :user-valid :user-invalid :in-range :out-of-range :open` … | **in** (matched from the live control state, FORMS.md) |
| time-dimensional: `:current :past :future`; resource-state `:playing :paused` …; `:modal`, `:popover-open`, `:fullscreen`, `:picture-in-picture` | **in**, never matching (nothing plays; no dialog is modal; no popover is shown) |
| pseudo-elements `::before`, `::after`, `::marker`, `::placeholder` | **in** |
| all other pseudo-elements (`::first-line`, `::first-letter`, `::selection`, `::backdrop`, `::file-selector-button`, …) | out for now |
| column combinator `\|\|`, `:nth-col()`, `:nth-last-col()` | out for now |

¹ `:empty` follows Selectors 4: an element containing only white space and
comments is empty. Browsers (Chrome 153) still treat white space as content.

## HTML

Parsing is full HTML5 (lexbor). Rendering follows the HTML Standard's
*Rendering* section (§15), expressed as Veneer's user-agent stylesheet, with
these element-level decisions:

| Elements | Here |
|---|---|
| `<style>`, `style=""` | read |
| `<link rel=stylesheet>` | not loaded (no resource loading); the host may pass stylesheets to the API |
| `<script>`, `<noscript>` | By default `script` is not run and `noscript` content renders, as with scripting off. With `Options.scripting` (a host that runs scripts, SCRIPTING.md) `noscript` is hidden (`@media (scripting)`, HTML §15.3.1) and HTM0109 is not reported. Scripting is **out for now and on the roadmap** (ROADMAP.md: a live document, then DadoScript bindings, then JavaScript against a DOM subset specified in SCRIPTING.md) |
| `<img>` | a replaced element loaded through the host's loader (`src`, `srcset` with x/w descriptors, basic `sizes`, `width`/`height` → `aspect-ratio`, `object-fit`/`object-position`, `load`/`error` events). A broken image shows Chrome's 16×16 icon followed by its `alt` text |
| `<canvas>` | a replaced element; natural size = the bitmap's `width`/`height` (300×150), CSS sets the box (object-fit applies). `getContext('2d')`: the 2D context on `raster/` (canvas/); `webgl`/`webgpu`/`bitmaprenderer` answer null. Drawing damages only the canvas box; the bitmap is uploaded at most once per frame, only when drawn to |
| `<svg>` (inline) | the icon subset: path (full grammar), rect/circle/ellipse/line/polyline/polygon, g, use/symbol/defs, transform, fill/stroke with caps/joins/dashes, opacity, `currentColor`; rasterized by `raster/` into `images` and cached. Out: gradients/patterns, `<text>`, clip-path, mask, markers |
| `<table>` and its parts | table layout; `colspan`, `rowspan`, `span`, `cellspacing`, `cellpadding`, `border`, `bgcolor`, `width`/`height`, `align`/`valign` as Chrome maps them. Out: `rules`/`frame` |
| `<form>`, `<label>`, `<input>`, `<button>`, `<select>`, `<option>`, `<optgroup>`, `<textarea>`, `<meter>`, `<progress>`, `<fieldset>`, `<legend>` | form controls: **in** per FORMS.md (rendered like Chrome 158, interactive, validated, submitted to the host). Out for now: `<input type=date month week time datetime-local color file>` (Text state, HTM0111), `<datalist>` (HTM0112), `contenteditable` (HTM0114) |
| `<video>`, `<audio>`, `<iframe>`, `<embed>`, `<frameset>`/`<frame>`, `<math>` | replaced elements: out for now. They render as empty inline boxes, with a diagnostic |
| `<canvas>`, `<object>` | render their fallback content (their children), which is what the HTML Standard says when scripting is off / nothing is loaded |
| `<output>`, `<marquee>` | `output` is an ordinary inline plus `value`/`defaultValue`/reset (FORMS.md); `marquee` is a block whose content does not move (no animation, by design) |
| `hidden`, `<template>`, `<head>` and its children | `display: none`, per the UA stylesheet |
| `dir` attribute | out (bidi is out); diagnostic |

## Diagnostics

Every problem with an input is reported as a diagnostic, and nothing is
silently ignored. Each diagnostic has:

- a **code** (`CSS0101`, `HTM0201`, …) whose longer explanation is in `docs/codes/`
- a **severity**:
  - **error**: invalid CSS or HTML, which every browser would drop too
  - **warning**: valid CSS that is outside this subset, dropped here though a browser would apply it
  - **note**: everything else worth knowing (e.g. a rule inside a false `@supports` is *not* reported, but a `@supports` condition naming an out feature gets a note that it will always be false here)
- **where**: the file (or `<style>` block or `style=""` attribute), line, column, and the source span
- **what** was not accepted, quoted from the source
- **why**: the rule above that applied (syntax error, property out, value type out, selector family out, layout mode out, …), or the parse error's cause
- **workarounds**: concrete CSS to write instead, when there is one. The catalogue starts from these:

| Out | Workaround |
|---|---|
| `float: left/right` | a flex row: `display: flex` on the parent, `margin-left: auto` to push items right |
| `background: url(…) red` | split it: `background-color: red`. The image is dropped either way |
| gradients | `background-color` with the gradient's dominant stop |
| `text-shadow` | a contrasting `color`, or nothing |
| `color-mix()`, relative colours | precompute the colour to a literal |
| `direction: rtl` | none in this version |
| `::first-letter` / `::first-line` | wrap the text in a `<span>` and style that |
| `@import` | pass the stylesheet to the API |
| a syntax error (unclosed `(`, missing `;`, unknown unit, …) | the corrected text, when the fix is unambiguous |

## Not yet implemented ≠ out

While Veneer is being built, something can be **in** the subset and not yet
implemented. That gets its own diagnostic (`note`, "in the subset, not
implemented yet") and is never reported as out. This file defines the subset.
`STATUS.md` tracks the implementation.
