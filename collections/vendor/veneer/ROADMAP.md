# Veneer roadmap

What is planned beyond the current subset, in order. Each phase gets a
contract document (in the style of SUBSET.md) reviewed before any code.

Done and moved to STATUS.md: images and gradients, inline SVG and the
raster/ rasterizer, `@font-face`, MouseEvent/pointer capture/innerHTML, `<canvas>`
2D, transforms/transitions/animations, tables and grid (2026-12-10); the system text stack, the scripting phases (a
live document, DadoScript bindings, JavaScript with a DOM subset, layout
queries), border-radius and box-shadow, scroll containers, form controls
(FORMS.md), the incremental pipeline (ARCHITECTURE.md), the sokol
backend and the dashboard.

## Now

1. **Golden parity.** Keep tests/pages matching Chrome within 1px, except the
   documented tests/EXPECTED_DIFFERENCES.md, and the dashboard session close
   to Chrome frame by frame (docs/dashboard-parity.md).
2. **Canvas part (b).** The native surface API:
   hosts draw on a `<canvas>` with raylib/Sokol directly, composited like any replaced element.
3. **Select popup in scrolled containers.** Place the drop-down popup from
   the select's scrolled position, not its layout position.
4. **A real Mac.** Build textsys/coretext and the sokol backend (Metal) on
   macOS, and measure the GPU side there (frame time, atlas uploads, mask
   cache), not only under Xvfb + llvmpipe.

## Next

- **contenteditable** (FORMS.md): plain-text editing
  over DOM text nodes, `execCommand` for bold/italic/underline/lists, caret
  and selection over inline content; needs a DOM-range selection model and
  paragraph relayout. Until then HTM0114.
- **`text-shadow`**, with the masks/ blur that box-shadow uses.
- **Subgrid**; grid baseline alignment beyond one row.
- **Opacity-only animations from a kept layer** (today they re-render their subtree into
  the opacity layer each frame; transforms are already cached).

## Rendering quality

- Light text on dark backgrounds renders ~6 grey levels lighter than Chrome
  on Linux (dark-on-light matches within ~1 level with Skia's SkMaskGamma
  defaults, now on). Chrome's light-text treatment needs a closer look than a
  single contrast/gamma pair gives (measured with tools/oracle).

## Candidates (out for now in SUBSET.md, unscheduled)

Roughly by demand: floats; bidi and `direction: rtl`;
`::first-line`/`::first-letter`; CSS Nesting;
multi-column; variable fonts (fvar); WOFF2; date/time/colour/file
inputs and `<datalist>`; page text selection.
