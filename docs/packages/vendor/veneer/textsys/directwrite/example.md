<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/textsys/directwrite/example

A tour of the DirectWrite text system: matching, metrics, shaping (with
fallback), measuring and rasterising. Windows only; elsewhere it says so.

## Declarations

5 declarations, 5 public.

* `text.FontRequest request(f32 size, f32 weight, text.FontStyle style)`
* `void show_match(^dw.DirectWrite d, []const char8 label, []const []const char8 families, text.FontRequest req)`
* `void show_run(^dw.DirectWrite d, i32 font, []const char8 s)`
* `void show_glyph(^dw.DirectWrite d, i32 font, []const char8 s)`
* `i32 main()`
