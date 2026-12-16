# textsys/coretext: Veneer's `text.TextSystem` on macOS

`package textsys_coretext` implements `text.TextSystem` (text/text.dado) on top of
CoreText, CoreGraphics and CoreFoundation. Veneer doesn't ship a font stack, so
fonts, fallback, shaping and glyph images all come from the system.

All of the code sits under `when #OS == #DARWIN:`. On any other OS the package is
empty, and the example prints a one-line note and exits 1.

**None of this has been compiled yet.** It was written and type-checked on Linux,
where there are no macOS SDK headers. Expect the first build on a Mac to turn up
C type mismatches. The list at the end says where to look.

## Build and run (on a Mac)

```
dado build textsys/coretext/example
dado run textsys/coretext/example
```

You need the Xcode command-line tools (`xcode-select --install`), because the
build reads `<CoreText/CoreText.h>` from the SDK. The `link` clause adds
`-framework CoreText -framework CoreGraphics -framework CoreFoundation`. If the
pinned `zig cc` can't find the SDK or the frameworks, try `--cc clang` (Apple's
clang). If that works and zig doesn't, it's a toolchain issue, not a binding issue.

To type-check from Linux:
`DADO_TARGET=aarch64-apple-darwin dado check textsys/coretext`. This folds `#OS` to
Darwin and checks the Dado code. It does not check the C. A plain
`dado check textsys/coretext` on Linux checks an empty package and always passes.

## API

```
import ctx "vendor:veneer/textsys/coretext"
ctx.CoreText t = ctx.create()
i32 h = t.font(families, req)            // never fails; falls back to Times, then the UI font
text.FontMetrics m = t.metrics(h)
bool sc = t.has_small_caps(h)
t.shape(h, "text", opts, &run)           // run.glyphs[i].font may be a fallback handle
text.GlyphImage img = t.rasterize(h, glyph, scale, subpixel_x)
ctx.family_name(&t, h), ctx.postscript_name(&t, h)
ctx.is_synthetic_bold(&t, h), ctx.is_synthetic_oblique(&t, h)
ctx.generic_target("serif")              // "Times"
ctx.destroy(&t)
```

## What it does

- **Generic families** use Chrome-on-Mac's default font settings:
  - serif → Times
  - sans-serif → Helvetica
  - monospace → Courier
  - cursive → Apple Chancery
  - fantasy → Papyrus
  - emoji → Apple Color Emoji
  - math → STIX Two Math, then STIXGeneral
  - fangsong → STFangsong
  - system-ui, ui-sans-serif, -apple-system and BlinkMacSystemFont →
    `CTFontCreateUIFontForLanguage(kCTFontUIFontSystem)`, with the weight, width
    and italic traits applied to its descriptor.
  - ui-serif → "New York", then Times
  - ui-monospace → "SF Mono", then Menlo
  - ui-rounded → "SF Pro Rounded", then the UI font

  The system font's design variants have no public C API (WebKit uses CoreText
  SPI, `kCTFontUIFontDesignTrait`; AppKit has `NSFontDescriptor.withDesign`), so
  they are looked up by family name. When nothing in the list matches, the
  request falls back to Times (Chrome's standard font).
- **Matching within a family.** `CTFontDescriptorCreateMatchingFontDescriptors`
  over `{kCTFontFamilyNameAttribute: name}` lists every face of the family. Each
  face's weight, width, slant and symbolic traits are read and mapped to CSS
  values, then CSS Fonts 4 §5.2 step 4 picks one: stretch first, then style
  (italic and oblique count as one class), then weight. CoreText substitutes
  silently, so a face is accepted only if its `CTFontCopyFamilyName` equals the
  requested name, compared case-insensitively. If the family is missing, the
  name is tried as a PostScript name (Chrome does too).
- **Weight mapping.** CoreText weights are mapped to and from CSS weights
  piecewise-linearly through NSFontWeight's points: 100 → -0.8, 200 → -0.6,
  300 → -0.4, 400 → 0, 500 → 0.23, 600 → 0.3, 700 → 0.4, 800 → 0.56, 900 → 0.62.
  For width, `css = ct < 0.5 ? ct*50 + 100 : ct*150 + 50`, which is WebKit's
  mapping as I recall it.
- **Synthesis.**
  - *Bold*: when weight ≥ 600 is asked of a face below 600 (the same as Chrome's
    AppKit-weight test). At rasterise time it is drawn with fill + stroke
    (`kCGTextFillStroke`), using the stroke width of Skia's fake bold, which
    Chrome on Mac uses: size × lerp(1/24 at 9px, 1/32 at 36px). Advances are not
    changed.
  - *Oblique*: when italic or oblique is asked of an upright face. The font is
    recreated with a skew matrix `c = 0.25` (Skia's synthetic italic), or
    `tan(angle)` for an explicit oblique angle other than 14°. Because the skew is
    in the CTFont, shaping and drawing both pick it up.
  - *Fallback faces* get synthetic bold when the base request was bold and the
    fallback face isn't.
- **Metrics** (cached per handle):
  - Ascent and descent are rounded with `floor(x + .5)`, as Blink does through
    Skia.
  - For the families Times, Helvetica and Courier, the ascent gains
    `floor((ascent+descent)*0.15 + .5)`. This is Blink's Mac-only "Safari ascent
    hack".
  - Line gap is `CTFontGetLeading`, rounded.
  - x-height and cap height come from CoreText. If they are 0, x-height falls
    back to 0.5em and cap height to the ascent.
  - `ch`, `ic` and the space width are the advances of `0`, `水` and U+0020.
  - Underline offset is `-CTFontGetUnderlinePosition` (as Skia), with
    `CTFontGetUnderlineThickness`.
  - Strikeout comes from OS/2 `yStrikeoutPosition`/`yStrikeoutSize`, read with
    `CTFontCopyTable`. Without an OS/2 table it falls back to x-height/2, or 0.3em,
    with the underline thickness.
- **Shaping.**
  1. The UTF-8 text is converted to UTF-16, keeping a table from each UTF-16
     unit to the byte offset of its code point.
  2. A `CFMutableAttributedString` is built with these attributes:
     - `kCTFontAttributeName`: the face, or its small-caps twin;
     - `kCTLigatureAttributeName = 0` for `no_ligatures` (required ligatures
       only);
     - `kCTLanguageAttributeName`.
  3. `CTLineCreateWithAttributedString` lays out the line, then each `CTRun` is
     walked:
     - the run's own font (`kCTFontAttributeName` in `CTRunGetAttributes`) is the
       face CoreText chose, and fallback faces become new handles, deduplicated by
       object address or by PostScript name, size, matrix, weight and synthesis;
     - glyphs, positions, advances and string indices are read; the indices are
       UTF-16 and are mapped back to UTF-8 byte offsets;
     - `x_offset = position.x - pen`, `y_offset = -position.y`;
     - glyph 0xFFFF (deleted by CoreText) is dropped.

     `width` is the sum of the advances.
- **Small caps.** `has_small_caps` is true for an OpenType `smcp` entry in the
  GSUB FeatureList, or for the AAT Lower Case/Small Caps (37/1) or Letter
  Case/Small Caps (3/3) selectors in `CTFontCopyFeatures`. The small-caps twin is
  `CTFontCreateCopyWithAttributes` with `kCTFontFeatureSettingsAttribute =
  [{smcp: 1}, {37: 1}]`.
- **Rasterising.**
  - Coverage glyphs are drawn as Skia's Mac scaler context draws them (Chrome
    on Mac): black on opaque white in a 32-bit DeviceRGB `CGBitmapContext`
    (`kCGImageAlphaNoneSkipFirst | kCGBitmapByteOrder32Little`), and the
    coverage is 255 less Skia's luminance of the pixel. The first version
    drew into an alpha-only context (`kCGImageAlphaOnly`), which on the Mac
    gave 1-bit, aliased coverage: thin, pixelated text, irregular spacing
    (whole-pixel stems at quarter-pixel pens) and thin strokes, such as the
    shaft of ↑, that vanished.
  - Faces with `kCTFontTraitColorGlyphs` are DeviceRGB premultiplied BGRA
    (`kCGImageAlphaPremultipliedFirst | kCGBitmapByteOrder32Little`) on
    transparent.
  - The bounds come from `CTFontGetBoundingRectsForGlyphs`, scaled, padded by 2px
    plus half the stroke, and widened for a skew.
  - Antialiasing and subpixel positioning are on, subpixel quantisation off.
    CoreGraphics' font smoothing (outline dilation) is on, as Chrome has it
    by default; it does nothing when the user turned smoothing off.
  - `smooth_behavior` probes, once, what smoothing does on this Mac (Skia's
    `SkCTFontGetSmoothBehavior`): none, some (dilation) or subpixel (LCD).
  - `mask_gamma` (text.TextSystem) answers Chrome on Mac's preblend for the
    backends: contrast 0, the sRGB curve (Chromium defines no `SK_GAMMA_*` on
    Mac), the text colour's luminance halved (smoothing "some") or × 3/4
    ("subpixel"); no preblend at all when smoothing is off (Skia skips it for
    unhinted A8 masks).
  - `left` and `top` are whole device px from the **whole-pixel** pen position, as
    FreeType's `bitmap_left`/`bitmap_top` are in textsys/linux. For a pen at
    device x = p, call `rasterize(..., subpixel_x: p - floor(p))` and place the
    bitmap at `floor(p) + left`.
  - Rows are **not** flipped. A CGBitmapContext stores its top row first even
    though its user space is y-up.
- **Diagnostics.** `line_report` (debug.dado) and `rasterize_with` (a
  `RasterMode`) serve `tools/ct_probe`: `dado run tools/ct_probe` on a Mac.

## What to check on the Mac

1. `dado run textsys/coretext/example` builds. If the C compiler rejects a
   restated signature, the message names the declaration in `bindings.dado`.
2. Matching:
   - serif → Times, sans-serif → Helvetica, monospace → Courier.
   - "Helvetica" 700 is Helvetica-Bold with no synthesis.
   - "Times" italic is Times-Italic.
   - "NoSuchFont, monospace" → Courier.
   - Apple Chancery 900 is synthetic bold.
   - Papyrus italic is synthetic oblique.
   - system-ui → `.AppleSystemUIFont`, and 700 shows a bold PostScript name.
3. Helvetica 16px metrics: ascent and descent are whole numbers, and the ascent
   includes the 15% hack. Compare with Chrome: a `<span style="font:16px
   Helvetica">` whose height is `ascent + descent`.
4. "office ffi AVATAR Wave": Helvetica has no ffi ligature, so expect one glyph
   per character. Kerning should show in AV/AT/Wa (advances differ from the
   plain widths).
5. "日本語 and 👍": the CJK glyphs come from a fallback handle (Hiragino Sans or
   PingFang), the emoji from Apple Color Emoji, and clusters are UTF-8 byte
   offsets 0, 3, 6, 9, … 16 for the emoji.
6. "office" in Hoefler Text: narrower with ligatures than without. Small caps:
   Hoefler Text true, Helvetica false.
7. The 'g' rasters look like a g, upright (not flipped), and the bold one is
   visibly heavier. The 👍 raster prints its alpha.

## Uncertain spots (look here if the build or the output is wrong)

Signatures I'm confident of but that are checked only by the C compiler: the
emitted C asserts every restated function type with `_Generic`, so any mismatch
fails at build time, naming the declaration.

- **`CF_ENUM`/`CF_OPTIONS` types** (`CFNumberType`, `CTFontOrientation`,
  `CTFontUIFontType`, `CTFontSymbolicTraits`, `CTFontTableOptions`,
  `CGTextDrawingMode`) are written as `foreign enum`s named by their typedefs.
  That way the C is right whether the SDK's `CF_ENUM` expands to a plain integer
  typedef (C without fixed-enum support) or an `enum X : T`. If Dado's checks on
  foreign enum members complain, these are the place to look.
- `CGBitmapContextCreate(..., uint32_t bitmapInfo)`: I believe the last parameter
  is still `uint32_t` in current SDKs, not `CGBitmapInfo`. If not, make it a
  foreign enum `CGBitmapInfo`.
- `CTFontGetGlyphsForCharacters` and the `CGContextSet*` booleans use C `bool`
  (`#c.bool`), not `Boolean`. `CFNumberGetValue` returns `Boolean`
  (`unsigned char`, written as `u8`).
- `CTFontGetUnitsPerEm` returns `unsigned` (`#c.uint`). `CTFontCopyTable`'s tag
  is `CTFontTableTag` = `FourCharCode` = `UInt32` (`u32`).
- `CTFontGetAdvancesForGlyphs` returns `double`.
  `CTFontGetBoundingRectsForGlyphs` returns `CGRect` by value.
- `kCTLanguageAttributeName` needs macOS 10.9 or later, I believe.
  `kCTFontOpenTypeFeatureTag` and `kCTFontOpenTypeFeatureValue` need 10.13.
- `CGContextSetAllowsFontSubpixelQuantization`,
  `CGContextSetShouldSubpixelQuantizeFonts`: the names are from memory. Delete
  those two lines if they don't resolve.
- **`@c_body` helpers** (`veneer_ct_dict`, `veneer_ct_array` in
  bindings.dado) create CF dictionaries and arrays with
  `&kCFTypeDictionaryKeyCallBacks` and friends, which a `foreign` constant can't
  take the address of. They copy `core:os/fs`'s pattern: a `static inline` in a
  `private @c_body` variable, declared in a `foreign` block naming the real
  header. If the C compiler sees the `_Generic` assertion before the definition,
  that pattern is the cause.
- **Behaviour, not types:**
  - Whether `CTFontCreateWithFontDescriptor` with an explicit skew matrix also
    puts that matrix on CoreText's cascade fallback fonts. If not, fallback text
    in a synthetic-italic run is upright.
  - Whether `CTFontGetBoundingRectsForGlyphs` includes the font matrix's skew.
    It is padded either way.
  - Whether "New York", "SF Mono" and "SF Pro Rounded" can be found by family
    name. Each has a fallback.
  - Whether the CoreText underline position is the stroke's top (as Skia
    assumes) or its centre.
  - Chrome's `line-through` position: if I remember right, Blink paints it from
    the ascent, not OS/2. That is paint's choice, and the OS/2 values here are
    what the font says.
  - Blink might also round the line gap differently: `lroundf(leading)` inside
    the line spacing.
  - Synthetic bold doesn't widen advances. I believe Chrome on Mac (Skia
    embolden) doesn't either.
