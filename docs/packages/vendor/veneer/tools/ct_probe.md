<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/ct_probe

ct_probe: what textsys/coretext does on this Mac, next to what CoreText
itself reports, for the dashboard's text (examples/dashboard/app.css:
`font-family: Inter, "Liberation Sans", Arial, sans-serif`).

    dado run tools/ct_probe            (macOS only)

Prints, for a few strings and sizes: the face the family list resolved to,
our shaped glyphs (id, advance, x/y offset, cluster, pen, face), and the
same string as a CTLine (each CTRun's font, positions, advances, the plain
unkerned advance), then CoreGraphics' smoothing behaviour, the mask gamma
the backends will use, and one glyph rasterised three ways (ASCII art and
the number of distinct coverage levels), written as ct_probe_*.pgm in the
current directory.

## Declarations

9 declarations, 8 public.

* `text.FontRequest request(f32 size, f32 weight)`
* `void describe(^ctx.CoreText t, i32 h)`
* `void compare(^ctx.CoreText t, []const []const char8 families, []const char8 s, f32 size, f32 weight)`
* `i32 levels(text.GlyphImage img)` — Distinct coverage values in an alpha image (2 means aliased: 0 and 255).
* `void art(text.GlyphImage img)`
* `void write_pgm([]const char8 path, text.GlyphImage img)`
* `void raster(^ctx.CoreText t, []const []const char8 families, []const char8 s, f32 size, f32 weight, []const char8 tag)`
* `i32 main()`
