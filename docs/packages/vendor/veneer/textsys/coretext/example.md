<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/textsys/coretext/example

A tour of the CoreText text system: matching, metrics, shaping (with
fallback), measuring and rasterising. macOS only; elsewhere it says so.

    dado run textsys/coretext/example

## Declarations

6 declarations, 5 public.

* `text.FontRequest request(f32 size, f32 weight, text.FontStyle style)`
* `void show_match(^ctx.CoreText t, []const char8 label, []const []const char8 families, text.FontRequest req)`
* `void show_run(^ctx.CoreText t, i32 font, []const char8 s)`
* `void show_glyph(^ctx.CoreText t, i32 font, []const char8 s)`
* `i32 main()`
