<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/textsys/directwrite

package textsys_directwrite — text.TextSystem on DirectWrite (Windows).

Fonts come from the system font collection, matched by DirectWrite's own
family/weight/stretch/style rules; shaping is IDWriteTextAnalyzer
(GetGlyphs + GetGlyphPlacements) with IDWriteFontFallback for characters
the font lacks; glyphs are rasterised by IDWriteGlyphRunAnalysis as
grayscale coverage. All COM lives in dwshim.c; this file keeps the handle
table and converts units. On other systems it compiles, and every font is
the "no face" font with synthetic metrics and empty runs.

## Declarations

59 declarations, 16 public.

* `type DirectWrite using text.TextSystem` — The DirectWrite text system. Make one with `create`, free it with `destroy`.
* `i32 DirectWrite.font(^self, []const []const char8 families, text.FontRequest req)`
* `text.FontMetrics DirectWrite.metrics(^self, i32 font)`
* `bool DirectWrite.has_small_caps(^self, i32 font)`
* `void DirectWrite.shape(^self, i32 font, []const char8 s, text.ShapeOptions o, ^text.GlyphRun out)`
* `!i32 DirectWrite.add_font_data(^self, []u8 data, text.FontFaceDesc desc)`
* `bool DirectWrite.has_glyph(^self, i32 font, u32 cp)`
* `text.GlyphImage DirectWrite.rasterize(^self, i32 font, u32 glyph, f32 scale, f32 subpixel_x)`
* `text.MaskGamma DirectWrite.mask_gamma(^self)` — Chrome on Windows reads contrast and gamma from the system's…
* `DirectWrite create()` — A DirectWrite text system. `available` says whether DirectWrite loaded.
* `bool available(^DirectWrite d)` — Whether DirectWrite loaded (false on systems other than Windows).
* `i32 capabilities(^DirectWrite d)` — What DirectWrite offered: bit 0 IDWriteFactory2 (grayscale rasterising),…
* `void destroy(^DirectWrite d)` — Release DirectWrite and every table.
* `[]const char8 family_name(^DirectWrite d, i32 font)` — The family name of a handle's face (as DirectWrite names it, en-us), or ""…
* `i32 simulations(^DirectWrite d, i32 font)` — Whether the handle's face is drawn with simulated bold (bit 0) and/or…
* `type @incomplete @c("DwShim") DwShim` — The shim's state (factory, collection, analyzer, fallback, face table).
