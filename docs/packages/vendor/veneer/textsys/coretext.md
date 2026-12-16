<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/textsys/coretext

package textsys_coretext — Veneer's `text.TextSystem` on macOS, through
CoreText.

    import ct "textsys/coretext"
    ct.CoreText ts = ct.create()
    i32 f = ts.font(families, req)
    …
    ct.destroy(&ts)

Fonts are CoreText's: a CSS family list is resolved against the installed
families (CSS Fonts 4 §5.2 matching within a family, over the faces
`CTFontDescriptorCreateMatchingFontDescriptors` lists), generic families map
to Chrome-on-Mac's defaults, shaping is `CTLine` (so fallback for missing
characters is CoreText's own cascade, read back from each `CTRun`'s font),
and glyphs are rasterised with `CTFontDrawGlyphs` into a `CGBitmapContext`.

Everything is under `when #OS == #DARWIN`: on any other system the package
is empty.

## Declarations

206 declarations, 46 public.

* `type @incomplete @c("struct __CFAllocator") CFAllocator`
* `type @incomplete @c("struct __CFString") CFString`
* `type @incomplete @c("struct __CFArray") CFArray`
* `type @incomplete @c("struct __CFDictionary") CFDictionary`
* `type @incomplete @c("struct __CFNumber") CFNumber`
* `type @incomplete @c("struct __CFData") CFData`
* `type @incomplete @c("struct __CFSet") CFSet`
* `type @incomplete @c("struct __CFAttributedString") CFAttributedString`
* `type @incomplete @c("struct __CTFont") CTFont`
* `type @incomplete @c("struct __CTFontDescriptor") CTFontDescriptor`
* `type @incomplete @c("struct __CTLine") CTLine`
* `type @incomplete @c("struct __CTRun") CTRun`
* `type @incomplete @c("struct CGContext") CGContext`
* `type @incomplete @c("struct CGColorSpace") CGColorSpace`
* `type @c("CFRange") CFRange` — `CFRange` (CFBase.h).
* `type @c("CGPoint") CGPoint` — `CGPoint`, `CGSize`, `CGRect` (CGGeometry.h), `CGAffineTransform`
* `type @c("CGSize") CGSize`
* `type @c("CGRect") CGRect`
* `type @c("CGAffineTransform") CGAffineTransform`
* `enum @c("CFNumberType") CFNumberType` — `CFNumberType` (CFNumber.h), CF_ENUM(CFIndex).
* `enum @c("CTFontOrientation") CTFontOrientation` — `CTFontOrientation` (CTFont.h), CF_ENUM(uint32_t).
* `enum @c("CTFontUIFontType") CTFontUIFontType` — `CTFontUIFontType` (CTFont.h), CF_ENUM(uint32_t).
* `enum @c("CTFontSymbolicTraits") CTFontSymbolicTraits` — `CTFontSymbolicTraits` (CTFontTraits.h), CF_OPTIONS(uint32_t).
* `enum @c("CTFontTableOptions") CTFontTableOptions` — `CTFontTableOptions` (CTFont.h), CF_OPTIONS(uint32_t).
* `enum @c("CGTextDrawingMode") CGTextDrawingMode` — `CGTextDrawingMode` (CGContext.h), CF_ENUM(int32_t).
* `type CoreText using text.TextSystem` — The CoreText text system. Make one with `create`, free it with `destroy`.
* `i32 CoreText.font(^self, []const []const char8 families, text.FontRequest req)`
* `text.FontMetrics CoreText.metrics(^self, i32 font)`
* `bool CoreText.has_small_caps(^self, i32 font)`
* `void CoreText.shape(^self, i32 font, []const char8 s, text.ShapeOptions o, ^text.GlyphRun out)`
* `!i32 CoreText.add_font_data(^self, []u8 data, text.FontFaceDesc desc)`
* `bool CoreText.has_glyph(^self, i32 font, u32 cp)`
* `text.GlyphImage CoreText.rasterize(^self, i32 font, u32 glyph, f32 scale, f32 subpixel_x)`
* `text.MaskGamma CoreText.mask_gamma(^self)` — Chrome on Mac's treatment of CoreGraphics coverage (raster.dado):
* `CoreText create()` — A text system with no fonts loaded yet. Nothing is asked of CoreText…
* `void destroy(^CoreText ts)` — Releases every CoreText object the system holds and frees its memory.
* `[]const char8 family_name(^CoreText ts, i32 font)` — The family name of a handle's face (as CoreText names it), for…
* `[]const char8 postscript_name(^CoreText ts, i32 font)` — The PostScript name of a handle's face.
* `bool is_synthetic_bold(^CoreText ts, i32 font)` — Whether a handle's face is drawn with synthetic bold, and whether it…
* `bool is_synthetic_oblique(^CoreText ts, i32 font)`
* `ref []char8 line_report(^CoreText ts, i32 font, []const char8 s)` — A report of `s` laid out as a CTLine in a handle's face (font…
* `[]const char8 generic_target([]const char8 name)` — What a generic family stands for, as Chrome on macOS has it (its…
* `enum i32 SmoothBehavior: (UNKNOWN, NONE, SOME, SUBPIXEL)` — How CoreGraphics treats `CGContextSetShouldSmoothFonts(true)` on this…
* `enum i32 RasterMode: (DEFAULT, NO_SMOOTHING, ALPHA_ONLY)` — What `rasterize_with` draws: DEFAULT is what `rasterize` does (Chrome…
* `SmoothBehavior smooth_behavior(^CoreText ts)` — The smoothing behaviour, probed once: the system font's "H" drawn at a…
* `text.GlyphImage rasterize_with(^CoreText ts, i32 font, u32 glyph, f32 scale, f32 subpixel_x, RasterMode mode)` — `rasterize` with a choice of RasterMode (tools/ct_probe compares them).
