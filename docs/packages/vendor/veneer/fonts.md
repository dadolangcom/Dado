<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/fonts

package fonts — font file formats for web fonts: what a file is (by its
first bytes, as browsers sniff it), and WOFF 1.0 unpacked to the sfnt
(TrueType/OpenType) file a TextSystem opens (`text.TextSystem.add_font_data`).
WOFF2 needs Brotli and a table transform, and is not unpacked here: callers
report it (CSS0624/CSS0625) and try the next source.

## Declarations

26 declarations, 7 public.

* `enum i32 Kind` — What a font file's first bytes say it is.
* `Kind sniff([]u8 data)` — What `data` is.
* `const i64 MAX_SFNT = 134217728` — The largest sfnt `woff_to_sfnt` builds (a guard against a header that…
* `!ref []u8 woff_to_sfnt([]u8 data)` — Unpacks a WOFF 1.0 file into the sfnt it wraps (W3C WOFF 1.0 §3–5): each…
* `!ref []u8 inflate_raw([]u8 data, i64 size_hint = 0)` — Inflates raw DEFLATE data. `size_hint` reserves the output (and, when not…
* `!ref []u8 inflate_zlib([]u8 data, i64 size_hint = 0)` — Inflates zlib-wrapped data (a 2-byte header, DEFLATE, an Adler-32 that is…
* `u32 adler32([]u8 b)` — The Adler-32 checksum of `b`.
