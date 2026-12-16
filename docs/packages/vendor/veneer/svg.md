<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/svg

package svg — inline `<svg>` rendered as a replaced element: the icon
subset of SVG 1.1/2 (shapes, paths, groups, use/symbol, transforms,
presentation attributes and `style=""` for fill and stroke, currentColor)
rasterized with raster/ into an images.Store image at device scale and
cached per element by (size, scale, colour).

This file: the micro-syntaxes — numbers, lengths, number lists, colours,
paints, transform lists and path data.

## Declarations

68 declarations, 39 public.

* `type Host` — A document's rasterized inline SVGs: images in `store`, keyed by element,…
* `Host new_host(f32 scale)`
* `void free_host(^Host h)`
* `u64 content_hash(lexbor.Node el)` — A hash of the markup that decides `el`'s pixels: element names and…
* `i32 image_for(^Host h, ^images.Store store, lexbor.Node el, f32 w, f32 hgt, Rgba current)` — The image (an index into `store`, the document's images) of outer <svg> `el` drawn in a…
* `type Scan` — A cursor over attribute text.
* `void skip_ws(^Scan sc)` — Skips whitespace.
* `void skip_sep(^Scan sc)` — Skips whitespace and at most one comma (with whitespace after it).
* `bool at_end(^Scan sc)`
* `bool number(^Scan sc, ^f64 out)` — Reads a number (SVG's `number`: sign, digits, fraction, exponent) after…
* `bool flag(^Scan sc, ^bool out)` — A flag of an arc command: one '0' or '1' (no separator needed after it).
* `enum u8 Axis: (X, Y, Diag, None)` — What a length's percentage is relative to.
* `type Length` — A length: a number and its unit (unitless is px).
* `const u8 U_PX = 0`
* `const u8 U_PCT = 1`
* `const u8 U_EM = 2`
* `const u8 U_EX = 3`
* `Length parse_length([]const char8 text)` — Parses a whole attribute value as a length (`10`, `10px`, `2.5mm`, `50%`,…
* `bool length_at(^Scan sc, ^Length out)` — Reads a length at the cursor.
* `f32 resolve(Length l, Axis axis, f32 vw, f32 vh)` — A length in user units: percentages of the viewport (`vw`, `vh`) along…
* `int numbers([]const char8 text, []f32 out)` — Reads up to `#len(out)` numbers separated by whitespace and/or commas;…
* `type Rgba` — A straight-alpha colour, 0..1 per channel.
* `enum u8 PaintKind: (None, Color, Current)` — How a fill or stroke paints.
* `type Paint`
* `(Rgba c, bool current, bool ok) parse_color([]const char8 text)` — Parses a CSS colour as SVG presentation attributes take it: hex forms,…
* `(Paint p, bool ok) parse_paint([]const char8 text)` — Parses a paint: `none`, a colour, `currentColor`, or `url(#id)` with an…
* `(raster.Transform m, bool ok) parse_transform([]const char8 text)` — Parses an SVG transform list (`matrix`, `translate`, `scale`, `rotate`
* `void parse_path_data([]const char8 d, ^raster.Path p)` — Appends the path data `d` (SVG 2 §9.3: every command, absolute and…
* `(f32 x, f32 y, f32 w, f32 h, bool ok) parse_view_box([]const char8 text)` — Parses `viewBox`: four numbers, a positive width and height.
* `type Aspect` — `preserveAspectRatio`: x and y alignment (0 min, 1 mid, 2 max; `none`
* `Aspect parse_aspect([]const char8 text)`
* `raster.Transform view_box_transform(f32 vx, f32 vy, f32 vw, f32 vh, f32 x, f32 y, f32 w, f32 h, Aspect a)` — The transform mapping viewBox (vx, vy, vw, vh) into the viewport rect…
* `type Style` — The painting properties of an element, inherited ones from its parent…
* `Style initial_style(Rgba current)` — The initial style of an outer <svg>: black fill, no stroke, `color`
* `type Renderer` — Scratch kept across renders (heap): the rasterizer, compositor, a mask and…
* `void init_renderer(^Renderer rd)`
* `void free_renderer(^Renderer rd)`
* `raster.Surface render(^Renderer rd, lexbor.Node el, f32 css_w, f32 css_h, f32 scale, Rgba current)` — Renders the outer `<svg>` element `el` into a new heap surface of…
* `[]const char8 attr(lexbor.Node el, []const char8 name)` — The value of attribute `name` ("" when absent).
