<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/text

package text — what Veneer needs from the platform's text stack.

Veneer does not ship a font stack. A `TextSystem` wraps the system's own:
CoreText on macOS, DirectWrite on Windows, fontconfig + FreeType + HarfBuzz on
Linux (textsys/*). Layout uses only this trait: it asks for fonts, metrics and
shaped glyph runs, and measures text by shaping it. Painters (backend.Backend)
draw the glyph runs layout produced, asking the same TextSystem for glyph
images when they rasterise themselves.

Units are CSS px. Glyph positions are relative to the run's origin, which is
the left end of the baseline; y grows downwards.

## Declarations

46 declarations, 42 public.

* `enum i32 FontStyle: (Normal, Italic, Oblique)`
* `type FontRequest` — What layout asks for. Matching is the system's (CSS Fonts 4 §5 as closely as…
* `type FontMetrics` — A face's metrics at its size, in px. `ascent` and `descent` are positive…
* `type ShapeOptions` — How to shape one run.
* `type Glyph` — One shaped glyph. `font` is the handle of the face that has it: the run's…
* `type GlyphRun` — A shaped run: glyphs, and their total advance.
* `type PlacedGlyph` — A glyph placed for drawing: `x`, `y` relative to the run origin (after…
* `enum i32 GlyphFormat`
* `type GlyphImage` — A rasterised glyph, in DEVICE pixels (CSS px × the `scale` asked for).
* `type MaskGamma` — How a painter should treat the coverage of this system's `Alpha` glyph…
* `MaskGamma linux_mask_gamma()` — Chrome on Linux's mask gamma (SK_GAMMA_CONTRAST 0.2, SK_GAMMA_EXPONENT 1.2).
* `trait TextSystem`
* `f32 measure(^TextSystem ts, i32 font, []const char8 text, ShapeOptions o)` — The width of `text` shaped in `font` — what layout calls "measure".
* `base.Rect image_rect(GlyphImage g, base.Point pen)` — Where a glyph image goes, in device pixels, for a pen at `pen` (device px):
* `const i32 WEB_HANDLE = 0x40000000` — Composite font handles have this bit set (system handles never do).
* `type FontFaceDesc` — What an `@font-face` rule says about its face, as `add_font_data` takes it.
* `FontFaceDesc default_desc([]const char8 family)` — The descriptors of `@font-face`'s initial values for `family`.
* `type WebFace` — One registered face.
* `type WebMember` — One member of a composite font.
* `type WebAnswer` — A cached `font()` answer.
* `type WebComposite` — A composite font: members in order (the system member last).
* `type WebFonts` — The web fonts of a TextSystem (zero value: none).
* `type WebPlan` — What `web_plan` found for a family list.
* `bool is_web_handle(i32 h)` — Whether `h` is a composite (web) font handle.
* `void web_free(^WebFonts w)` — Frees everything `w` holds.
* `[]const char8 unquote_family([]const char8 name)` — `name` without surrounding white space and quotes.
* `i32 web_register(^WebFonts w, i32 face, FontFaceDesc d)` — Registers the TextSystem's face `face` as a web face with descriptors…
* `bool web_covers(^WebFonts w, i32 face, u32 cp)` — Whether web face `face`'s unicode-range covers `cp`.
* `bool web_has_family(^WebFonts w, []const char8 name)` — Whether any registered face belongs to family `name` (ASCII case-insensitive).
* `i32 web_lookup(^WebFonts w, []const []const char8 families, FontRequest req)` — The handle `font()` answered for this request since the last…
* `f32 stretch_key(f32 lo, f32 hi, f32 want)` — Smaller is better. A value inside the face's range is 0; otherwise the…
* `f32 style_key(FontStyle have, f32 alo, f32 ahi, FontStyle want, f32 angle)` — Italic asks italic, then oblique, then normal; oblique asks oblique…
* `f32 weight_key(f32 lo, f32 hi, f32 want)` — The weight order of §5.2 step 4c.
* `void web_match_family(^WebFonts w, []const char8 name, FontRequest req, ^ref []i32 out)` — The faces of family `name` that §5.2 matches for `req`, appended to…
* `bool web_plan(^WebFonts w, []const []const char8 families, FontRequest req, ^WebPlan p)` — Plans a `font()` answer: false when no listed family names a web face…
* `void web_plan_free(^WebPlan p)` — Frees a plan.
* `i32 web_store(^WebFonts w, []const []const char8 families, FontRequest req, ^WebPlan p, []i32 fonts, i32 system)` — Stores the composite font of a plan: `fonts[i]` is the TextSystem's…
* `void web_store_plain(^WebFonts w, []const []const char8 families, FontRequest req, i32 handle)` — Caches a `font()` answer that involves no web face.
* `i32 web_primary(^WebFonts w, i32 h)` — The member whose metrics a composite handle has (see `WebComposite`);…
* `(u32 cp, i64 n) utf8_decode([]const char8 s, i64 i)` — The code point at byte `i` of `s` and its length (U+FFFD, 1 for a…
* `bool cluster_extender(u32 cp)` — Characters that stay in the font of the character before them: combining…
* `void web_shape(^TextSystem ts, ^WebFonts w, i32 h, []const char8 txt, ShapeOptions o, ^GlyphRun out)` — Shapes `txt` in composite handle `h` of `ts` (whose WebFonts is `w`):
