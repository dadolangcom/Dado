# textsys/directwrite — `text.TextSystem` on DirectWrite

Package `textsys_directwrite`. Windows' own text stack behind Veneer's
`text.TextSystem` trait (text/text.dado): system fonts, DirectWrite matching,
DirectWrite shaping with system font fallback, DirectWrite rasterising.

```
dw.DirectWrite d = dw.create()      // dw.available(&d) is false off Windows
i32 f = d.font(families, req)       // never fails
text.FontMetrics m = d.metrics(f)
d.shape(f, "text", opts, &run)      // glyphs may name fallback handles
text.GlyphImage g = d.rasterize(f, run.glyphs[0].id, scale, subpixel_x)
dw.family_name(&d, f)               // e.g. "Times New Roman" (diagnostics, tests)
dw.simulations(&d, f)               // bit 0 bold, bit 1 oblique: DirectWrite synthesised them
dw.capabilities(&d)                 // bit 0 IDWriteFactory2, 1 IDWriteFontFallback, 2 IDWriteTextAnalyzer2
dw.destroy(&d)
```

Files: `dwshim.h` (flat C API, plain C, no Windows types), `dwshim.c` (the
sidecar unit: all COM), `foreign.dado` (binding), `directwrite.dado` (the
trait: handles, units, generic families), `directwrite_test.dado`,
`example/main.dado`.

## Approach: a C sidecar with hand-declared COM vtables

DirectWrite is COM. The Windows SDK's `dwrite*.h` declare it only as C++
classes, so C cannot call it through them. The options were:

* **(a) C sidecar, hand-declared vtables — chosen.** `dwshim.c` declares each
  interface it uses as a C struct of function pointers, slot for slot
  (IUnknown's three first, then each base interface's, then its own; slots it
  never calls are `void *` placeholders). It implements the two callback
  objects DirectWrite needs from us — `IDWriteTextAnalysisSource` (text,
  locale, LTR) and `IDWriteTextAnalysisSink` (collects script runs) — as
  structs whose first member points at a static vtable of our C functions,
  and exposes a dozen flat functions (`dw_create`, `dw_match`,
  `dw_face_metrics`, `dw_shape`, `dw_rasterize`, …) that Dado binds.
  **Slot-order risk is removed at build time:** MinGW-w64's `dwrite*.h`
  (which zig ships, and MSYS2 has) are widl-generated and *do* carry C
  vtables. Under `__MINGW32__`, `dwshim.c` includes `<dwrite_2.h>` too and
  `_Static_assert`s the offset of every slot it calls, the size of every
  vtable, and the size/offsets of every struct it passes, against MinGW's.
  A wrong slot is therefore a compile error, never a crash. (The slot lists
  were extracted from those headers mechanically, not from memory.) With
  MSVC/clang-cl there is no such check; define `DWSHIM_NO_LAYOUT_CHECK` to
  skip it on MinGW if its headers ever misbehave.
* (b) A C++ sidecar: not possible — the dado driver compiles a package
  directory's `.c` files as sidecars, and has no C++ path (no `.cpp`).
* (c) Uniscribe + GDI (C headers): workable, but older (no system font
  fallback API — you hand-roll font linking — GDI-hinted metrics that differ
  from Chrome's, HDC plumbing for every call, GDI's `GetGlyphOutline` for
  bitmaps). Chrome itself measures with DirectWrite (via Skia) on Windows.

Two more choices worth knowing:

* `dwrite.dll` is loaded with `LoadLibraryW` + `GetProcAddress`, so nothing is
  linked (no `link` clause, no `when #OS == #WINDOWS:` arm to rot), and a
  system without DirectWrite gets `available() == false`, not a load failure.
* The Dado code is platform-neutral; `dwshim.c` compiles to stubs off Windows
  (`dw_create` → NULL). So the package checks, builds and runs everywhere;
  only on Windows does it find fonts.

## What it does

**font()** — families in order; CSS generics as Chrome's Windows defaults:
serif → Times New Roman, sans-serif → Arial, monospace → Consolas (then
Courier New), cursive → Comic Sans MS, fantasy → Impact, system-ui → Segoe
UI, emoji → Segoe UI Emoji, math → Cambria Math; `ui-*` and `fangsong` match
nothing (as in Chrome). Each name: `IDWriteFontCollection::FindFamilyName`
(case-insensitive) → `GetFirstMatchingFont(weight 1..999, stretch, style)`.
CSS stretch % → nearest DWRITE_FONT_STRETCH (50, 62.5, 75, 87.5, 100, 112.5,
125, 150, 200 → 1..9). Italic → ITALIC, oblique → OBLIQUE (DirectWrite falls
back to italic, as CSS does). Nothing found → Times New Roman (Chrome's
standard font), Segoe UI, Arial, then the collection's first family.
Synthesis: the `IDWriteFont` DirectWrite matches carries its own
`DWRITE_FONT_SIMULATIONS` (bold when the family lacks the weight, oblique
when it lacks a slanted face), and `CreateFontFace` bakes them in, so metrics
and rasterising both see them. The oblique angle is DirectWrite's fixed
skew, not `oblique_angle`. Handles are `(face, size, request)` triples in a
flat table; faces are deduplicated by (family, weight, stretch, style,
simulations).

**metrics()** — `IDWriteFontFace::GetMetrics` (DWRITE_FONT_METRICS, design
units) × size/unitsPerEm. **ascent and descent are rounded to whole px**, as
Blink does on Windows (SimpleFontData::PlatformInit /
FontMetrics::AscentDescentWithHacks round Skia's ascent/descent; Skia's
DirectWrite scaler reads DWRITE_FONT_METRICS unhinted in natural mode).
line_gap is left fractional (Blink's `line-height: normal` is
round(ascent)+round(descent)+round(line_gap): Arial 16px → 14+3+1 = 18).
x_height/cap_height: DirectWrite's (0.5em / ascent when 0). `ch`, `ic`
and space advances: `GetGlyphIndices` + `GetDesignGlyphMetrics`. Underline
offset = −underlinePosition (DirectWrite gives the top of the underline,
negative below the baseline); strikeout offset = strikethroughPosition.

**shape()** — UTF-8 → UTF-16 in C, keeping each unit's UTF-8 byte offset.
`AnalyzeScript` (our source + sink) gives script runs. Font runs come from
`IDWriteFontFallback::MapCharacters` (Windows 8.1+), asked with the base
face's family and the request's weight/style/stretch; each fallback font is
registered as a face and gets its own handle at the run's size. Each
(font run ∩ script run) piece is `GetGlyphs` + `GetGlyphPlacements`
(natural measuring mode: unhinted, fractional advances — what Chrome's
HarfBuzz-on-DirectWrite advances are). Clusters: the cluster map is turned
into each glyph's first character, then its UTF-8 offset. Features:
DirectWrite's defaults (liga, clig, calt, kern, …) plus `liga=0 clig=0` for
`no_ligatures` and `smcp=1` for `small_caps`. Locale = `ShapeOptions.language`
or en-us. Without IDWriteFontFallback (Windows 7) the run's own face is used
for everything (.notdef where it has no glyph).

**has_small_caps()** — `IDWriteTextAnalyzer2::GetTypographicFeatures` for
the Latin script analysis; without TextAnalyzer2, the GSUB FeatureList is read
directly (`TryGetFontTable`).

**rasterize()** — one-glyph `DWRITE_GLYPH_RUN` at size × scale, pen at
(subpixel_x, 0). With IDWriteFactory2: `CreateGlyphRunAnalysis(…,
NATURAL_SYMMETRIC, MEASURING_MODE_NATURAL, GRID_FIT_MODE_DEFAULT,
TEXT_ANTIALIAS_MODE_GRAYSCALE)` and `ALIASED_1x1` texture = 8-bit coverage
(Skia does the same). Otherwise, or if the 1x1 bounds come back empty: the
`CLEARTYPE_3x1` texture averaged to one byte. `left`/`top`/`width`/`height`
are device px (`top` = baseline to first row). Colour emoji
(`TranslateColorGlyphRun`, COLR/CPAL, sbix/CBDT) is **not done**: emoji
rasterise as their monochrome outlines (`GlyphFormat.Color` is never used).

## Building

From Linux/macOS (cross, as Dado's own Windows builds are):

```
DADO_TARGET=x86_64-pc-windows-gnu dado build textsys/directwrite/example
wine textsys/directwrite/example/<the .exe>
```

zig cc uses its bundled MinGW-w64 headers, so the layout `_Static_assert`s
run. Wine's DirectWrite is a reimplementation; its fallback, feature list and
metrics can differ from Windows'.

On Windows: `dado build textsys/directwrite/example` (zig cc for
`*-windows-gnu`, or MSYS2's gcc/clang). No extra libraries: `dwrite.dll` is
loaded at run time, `LoadLibraryW`/`GetProcAddress` are kernel32.

The sidecar is compiled with the program's `-Wall -Wextra -pedantic -Werror`;
it is written to be clean under them, but a toolchain
warning there fails the build. `__stdcall` is written only on 32-bit x86.

`dado test textsys/directwrite` runs the platform-neutral checks everywhere
and the shaping checks on Windows.

## If it crashes or misbehaves — what to check

With MinGW the vtable layout is verified at compile time; what remains is
behaviour I could not run:

1. **Rasterising returns nothing / garbage.** Whether IDWriteFactory2's
   GRAYSCALE analysis really answers bounds for `DWRITE_TEXTURE_ALIASED_1x1`
   (believed so; Skia relies on it). The code falls back to `CLEARTYPE_3x1`
   when 1x1 fails or is empty; if 1x1 answers but is blank, force `type =
   DWS_TEXTURE_CLEARTYPE_3x1` in `dw_rasterize`.
2. **Bold/italic not synthesised.** That `GetFirstMatchingFont` returns
   fonts with `GetSimulations()` set when the family lacks the face
   (believed: DirectWrite's matching synthesises bold/oblique variants). `dw.simulations()` shows
   what DirectWrite chose. If CSS's rule must win (synthesise bold only when
   requested ≥ 600 and the face is < 600), the face would have to be made via
   `IDWriteFontFace3`/`CreateFontFace` with explicit simulations (not done).
3. **Fallback.** `MapCharacters` param order is (…, weight, **style**,
   **stretch**, …) — note style before stretch, unlike `GetFirstMatchingFont`
   (weight, stretch, style). The returned `scale` is ignored (system fallback
   answers 1.0). `mappedFont == NULL` (nothing can draw it) keeps the base
   face → glyph 0.
4. **Calling convention on 32-bit x86** (`DWS_CALL` = `__stdcall` only there;
   our source/sink callbacks must be `__stdcall` or the stack is corrupted).
   x64/arm64 have one convention.
5. **MSVC / clang-cl builds** have no layout check: compare the
   `Dws*Vtbl` structs with the slot comments (numbers are from MinGW's
   widl output of Microsoft's IDL).
6. **GUIDs** used: IUnknown {00000000-0000-0000-C000-000000000046},
   IDWriteFactory {b859ee5a-d838-4b5b-a2e8-1adc7d93db48}, IDWriteFactory2
   {0439fc60-ca44-4994-8dee-3a9af7b732ec}, IDWriteTextAnalyzer2
   {553a9ff3-5693-4df7-b52b-74806f7f2eb9}, IDWriteTextAnalysisSource
   {688e1a58-5094-47c8-adc8-fbcea60ae92b}, IDWriteTextAnalysisSink
   {5810cd44-0ca0-4701-b3fa-bec5182ae4f6} (copied from MinGW's
   DEFINE_GUIDs). A wrong factory GUID shows as `available() == false`; a
   wrong analyzer2 GUID as capability bit 2 missing.
7. **Chrome parity**: generic-family defaults (Consolas for monospace is
   Chrome's current default fixed font; older Chrome used Courier New);
   rounding (ascent/descent only); kerning on by default.
