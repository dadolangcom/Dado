<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/textsys/linux

The C side: fontconfig (matching, fallback), FreeType (faces, metrics,
rasterising) and HarfBuzz (shaping), restated from their headers.

Conventions of this file:

- Every handle type is bodiless. Where C defines the struct (FT_FaceRec,
  FT_GlyphSlotRec, TT_OS2, hb_glyph_info_t, FcFontSet) its fields are read by
  small `static inline` C accessors in the `@c_body` below (the precedent is
  `core:os/fs`'s `dadofs_*`), declared in the foreign blocks like any C
  function, instead of restating the struct: those structs are long, hold
  unions and function pointers, and grow between releases, while a field
  access is stable API. (`define` cannot carry a function-like macro:
  ERR1010.) Several fields come back at once through an `int64_t` array.
- Typedefs are spelled as their C types: FT_Long/FT_Pos/FT_Fixed/FT_F26Dot6
  are `long` (#c.long), FT_Int/FT_Error/FT_Int32/FcBool/hb_bool_t are `int`
  (#c.int), FT_UInt is `unsigned int` (#c.uint), FT_ULong is `unsigned long`,
  FcChar8 is `unsigned char` (u8), FcChar32/hb_codepoint_t/hb_tag_t are
  `unsigned int`/`uint32_t` (u32), hb_position_t is `int32_t` (i32).

FreeType's headers live in <prefix>/include/freetype2; `flags` adds the
usual Linux location. HarfBuzz's are named as `harfbuzz/…`, found under
/usr/include on a normal system (elsewhere, add `-I` through DADO_CFLAGS).

## Declarations

158 declarations, 27 public.

* `u32 tag([]const char8 t)` — OpenType tags as HarfBuzz spells them (HB_TAG: big-endian ASCII).
* `type Options` — The knobs a host may turn.
* `Options default_options()` — The defaults: Chrome-on-Linux metrics.
* `type Face` — One face file (path + index) opened in FreeType and HarfBuzz, with what…
* `type Inst` — A font handle: a face at a size, with synthesis, its HarfBuzz font and its…
* `type LinuxText using text.TextSystem` — The Linux text system. Make one with `create`, free it with `destroy`.
* `i32 LinuxText.font(^self, []const []const char8 families, text.FontRequest req)`
* `text.FontMetrics LinuxText.metrics(^self, i32 font0)`
* `bool LinuxText.has_small_caps(^self, i32 font)`
* `void LinuxText.shape(^self, i32 font, []const char8 txt, text.ShapeOptions o, ^text.GlyphRun out)`
* `!i32 LinuxText.add_font_data(^self, []u8 data, text.FontFaceDesc desc)`
* `bool LinuxText.has_glyph(^self, i32 font, u32 cp)`
* `text.GlyphImage LinuxText.rasterize(^self, i32 font, u32 glyph, f32 scale, f32 subpixel_x)`
* `text.MaskGamma LinuxText.mask_gamma(^self)`
* `LinuxText create()` — A text system with the default options.
* `LinuxText create_with(Options o)` — A text system with options `o`: loads the fontconfig configuration and…
* `void destroy(^LinuxText t)` — Give back every face, font, buffer and cache. Handles are invalid after.
* `[]const char8 face_file(^LinuxText t, i32 font0)` — The file and collection index of the face behind `font` ("" when none).
* `[]const char8 face_family(^LinuxText t, i32 font0)` — The family name of the face behind `font` ("" when none).
* `(bool bold, f32 shear) synthesis(^LinuxText t, i32 font0)` — Whether `font` synthesises bold, and its synthetic slant (0 for none).
* `[]const char8 clean_family([]const char8 name)` — `name` without surrounding white space and quotes.
* `!i32 lt_add_font_data(^LinuxText t, []u8 data, text.FontFaceDesc desc)` — Opens `data` (an sfnt file; the face at index 0 of a collection) as a…
* `i32 lt_font(^LinuxText t, []const []const char8 families, text.FontRequest req0)` — A handle to the best face for `families` / `req` (CSS Fonts 4 §5 as…
* `bool lt_has_small_caps(^LinuxText t, i32 font)` — Whether `font`'s face has OpenType small capitals (`smcp` in GSUB).
* `text.GlyphImage lt_rasterize(^LinuxText t, i32 font, u32 glyph, f32 scale, f32 subpixel_x)` — Glyph `glyph` of `font`'s face at the face's size × `scale` (device px per…
* `(u32 cp, i64 n) utf8_next([]const char8 s, i64 i)` — The code point starting at byte `i` of `s` and its length in bytes. A…
* `void lt_shape(^LinuxText t, i32 font, []const char8 txt, text.ShapeOptions o, ^text.GlyphRun out)` — Shape `txt` in `font` into `out`, with fallback (see the trait).
