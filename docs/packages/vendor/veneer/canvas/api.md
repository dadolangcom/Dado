<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/canvas/api

package canvas2d — the `<canvas>` 2D context as a script calls it: flat
functions over handles (`i64`: a context, a gradient, a pattern, a
Path2D, an ImageData), numbers, strings and dom.Node, so that a
DadoScript page script calls them directly (SCRIPTING.md, "Canvas") and
the JavaScript runtime builds CanvasRenderingContext2D on them
(script/js/canvas.dado). The drawing itself is package canvas's.

A handle of 0 is "none"; a call with a handle that names nothing does
nothing (and a getter answers its type's zero). Arguments that are not
finite are ignored where HTML says so. Every call keeps its own
allocations on the heap (script calls run inside a page's generation
arenas).

## Declarations

122 declarations, 118 public.

* `i64 get_context(dom.Node n)` — getContext('2d'): the element's context (the same one every time; made…
* `i64 get_context_opts(dom.Node n, bool opaque)` — getContext('2d', {alpha: false}) (an opaque bitmap; only the first call's…
* `i64 context_of(dom.Node n)` — The context of canvas `n` if it has one, else 0.
* `i64 canvas_width(dom.Node n)` — canvas.width / canvas.height (the attribute, or 300 / 150).
* `i64 canvas_height(dom.Node n)`
* `void set_canvas_width(dom.Node n, i64 v)` — Setting canvas.width / canvas.height: the attribute, and the bitmap is…
* `void set_canvas_height(dom.Node n, i64 v)`
* `ref []char8 to_data_url(dom.Node n, []const char8 mime, f64 quality)` — canvas.toDataURL(type, quality) (`type` "" is PNG; a canvas never drawn…
* `f64 device_pixel_ratio()` — window.devicePixelRatio.
* `void save(i64 h)`
* `void restore(i64 h)`
* `void reset(i64 h)` — reset(): the bitmap cleared, the state and path back to their initial values.
* `void translate(i64 h, f64 x, f64 y)`
* `void scale(i64 h, f64 x, f64 y)`
* `void rotate(i64 h, f64 angle)`
* `void transform(i64 h, f64 a, f64 b, f64 c, f64 d, f64 e, f64 f)`
* `void set_transform(i64 h, f64 a, f64 b, f64 c, f64 d, f64 e, f64 f)`
* `void reset_transform(i64 h)`
* `f64 transform_at(i64 h, i64 i)` — getTransform(): component `i` of matrix(a, b, c, d, e, f) (0..5).
* `bool set_fill_style(i64 h, []const char8 v)` — fillStyle = colour string: whether it was a colour (else unchanged).
* `bool set_stroke_style(i64 h, []const char8 v)`
* `void set_fill_object(i64 h, i64 obj)` — fillStyle = gradient or pattern `obj`.
* `void set_stroke_object(i64 h, i64 obj)`
* `ref []char8 fill_style(i64 h)` — The fillStyle colour, serialized ("" when it is a gradient or pattern).
* `ref []char8 stroke_style(i64 h)`
* `ref []char8 normalize_color([]const char8 v)` — The serialization of colour `v` ("" when it is not one): what fillStyle…
* `void set_line_width(i64 h, f64 v)`
* `f64 line_width(i64 h)`
* `bool set_line_cap(i64 h, []const char8 v)`
* `bool set_line_join(i64 h, []const char8 v)`
* `void set_miter_limit(i64 h, f64 v)`
* `void clear_line_dash(i64 h)` — setLineDash, a segment at a time for DadoScript: `clear_line_dash` then…
* `void add_line_dash(i64 h, f64 v)`
* `void set_line_dash(i64 h, []f64 segs)` — setLineDash(segments) from a host that has the list.
* `i64 line_dash_count(i64 h)`
* `f64 line_dash_at(i64 h, i64 i)`
* `void set_line_dash_offset(i64 h, f64 v)`
* `void set_global_alpha(i64 h, f64 v)`
* `f64 global_alpha(i64 h)`
* `bool set_composite(i64 h, []const char8 v)`
* `void set_shadow_blur(i64 h, f64 v)`
* `void set_shadow_offset_x(i64 h, f64 v)`
* `void set_shadow_offset_y(i64 h, f64 v)`
* `bool set_shadow_color(i64 h, []const char8 v)`
* `void set_image_smoothing(i64 h, bool on)`
* `bool set_image_smoothing_quality(i64 h, []const char8 v)`
* `bool set_font(i64 h, []const char8 v)` — font = CSS font shorthand: whether it parsed (else unchanged).
* `ref []char8 font(i64 h)`
* `bool set_text_align(i64 h, []const char8 v)`
* `bool set_text_baseline(i64 h, []const char8 v)`
* `bool set_direction(i64 h, []const char8 v)`
* `void begin_path(i64 h)`
* `void close_path(i64 h)`
* `void move_to(i64 h, f64 x, f64 y)`
* `void line_to(i64 h, f64 x, f64 y)`
* `void quadratic_curve_to(i64 h, f64 cx1, f64 cy1, f64 x, f64 y)`
* `void bezier_curve_to(i64 h, f64 c1x, f64 c1y, f64 c2x, f64 c2y, f64 x, f64 y)`
* `void arc(i64 h, f64 x, f64 y, f64 r, f64 a0, f64 a1, bool ccw)`
* `void arc_to(i64 h, f64 x1, f64 y1, f64 x2, f64 y2, f64 r)`
* `void ellipse(i64 h, f64 x, f64 y, f64 rx, f64 ry, f64 rot, f64 a0, f64 a1, bool ccw)`
* `void rect(i64 h, f64 x, f64 y, f64 w, f64 hh)`
* `void round_rect(i64 h, f64 x, f64 y, f64 w, f64 hh, f64 r)` — roundRect(x, y, w, h, r): one radius for every corner.
* `void round_rect_corners(i64 h, f64 x, f64 y, f64 w, f64 hh, f64 tl, f64 tr, f64 br, f64 bl)` — roundRect with circular radii per corner: top-left, top-right,…
* `void round_rect_radii(i64 h, f64 x, f64 y, f64 w, f64 hh, [8]f64 r)` — roundRect with elliptical radii (rx, ry per corner, TL TR BR BL).
* `void fill(i64 h, []const char8 rule)` — fill(rule) ("nonzero" or "evenodd"; anything else is nonzero).
* `void stroke(i64 h)`
* `void clip(i64 h, []const char8 rule)`
* `void fill_path(i64 h, i64 p, []const char8 rule)` — fill(path, rule) / stroke(path) / clip(path, rule) with Path2D `p`.
* `void stroke_path(i64 h, i64 p)`
* `void clip_path(i64 h, i64 p, []const char8 rule)`
* `bool is_point_in_path(i64 h, i64 p, f64 x, f64 y, []const char8 rule)` — isPointInPath(x, y, rule) (`p` 0) or isPointInPath(path, x, y, rule).
* `bool is_point_in_stroke(i64 h, i64 p, f64 x, f64 y)`
* `void fill_rect(i64 h, f64 x, f64 y, f64 w, f64 hh)`
* `void stroke_rect(i64 h, f64 x, f64 y, f64 w, f64 hh)`
* `void clear_rect(i64 h, f64 x, f64 y, f64 w, f64 hh)`
* `void fill_text(i64 h, []const char8 s, f64 x, f64 y)`
* `void fill_text_max(i64 h, []const char8 s, f64 x, f64 y, f64 max_width)` — fillText with maxWidth (`max_width` < 0: none).
* `void stroke_text(i64 h, []const char8 s, f64 x, f64 y)`
* `void stroke_text_max(i64 h, []const char8 s, f64 x, f64 y, f64 max_width)`
* `f64 measure_text(i64 h, []const char8 s)` — measureText(s).width.
* `f64 text_metric(i64 h, []const char8 s, []const char8 name)` — One TextMetrics member of measureText(s): "width",…
* `void draw_image(i64 h, dom.Node img, f64 dx, f64 dy)` — drawImage(image, dx, dy): `img` an `<img>` or a `<canvas>`.
* `void draw_image_sized(i64 h, dom.Node img, f64 dx, f64 dy, f64 dw, f64 dh)` — drawImage(image, dx, dy, dw, dh).
* `void draw_image_part(i64 h, dom.Node img, f64 sx, f64 sy, f64 sw, f64 sh, f64 dx, f64 dy, f64 dw, f64 dh)` — drawImage(image, sx, sy, sw, sh, dx, dy, dw, dh).
* `f64 image_natural(dom.Node img, i64 i)` — The natural size of image source `img` ([0] width, [1] height; 0 when it…
* `i64 linear_gradient(i64 h, f64 x0, f64 y0, f64 x1, f64 y1)`
* `i64 radial_gradient(i64 h, f64 x0, f64 y0, f64 r0, f64 x1, f64 y1, f64 r1)` — createRadialGradient: 0 for a negative radius (IndexSizeError) or a…
* `i64 conic_gradient(i64 h, f64 start, f64 x, f64 y)`
* `i64 add_color_stop(i64 g, f64 offset, []const char8 color)` — addColorStop: 0 done, 1 offset outside [0, 1] (IndexSizeError), 2 not a…
* `i64 pattern(i64 h, dom.Node img, []const char8 repetition)` — createPattern(image, repetition): 0 when the image has no pixels (null)
* `void pattern_set_transform(i64 p, f64 a, f64 b, f64 c, f64 d, f64 e, f64 f)`
* `void free_object(i64 obj)` — Releases a gradient, pattern, Path2D or ImageData.
* `i64 path_new()`
* `i64 path_copy(i64 other)`
* `i64 path_from_svg([]const char8 d)`
* `void path_add(i64 dst, i64 src)`
* `void path_add_transformed(i64 dst, i64 src, f64 a, f64 b, f64 c, f64 d, f64 e, f64 f)`
* `void path_move_to(i64 p, f64 x, f64 y)`
* `void path_line_to(i64 p, f64 x, f64 y)`
* `void path_quadratic_curve_to(i64 p, f64 cx1, f64 cy1, f64 x, f64 y)`
* `void path_bezier_curve_to(i64 p, f64 c1x, f64 c1y, f64 c2x, f64 c2y, f64 x, f64 y)`
* `void path_arc(i64 p, f64 x, f64 y, f64 r, f64 a0, f64 a1, bool ccw)`
* `void path_ellipse(i64 p, f64 x, f64 y, f64 rx, f64 ry, f64 rot, f64 a0, f64 a1, bool ccw)`
* `void path_arc_to(i64 p, f64 x1, f64 y1, f64 x2, f64 y2, f64 r)`
* `void path_rect(i64 p, f64 x, f64 y, f64 w, f64 h)`
* `void path_round_rect(i64 p, f64 x, f64 y, f64 w, f64 h, f64 r)`
* `void path_round_rect_radii(i64 p, f64 x, f64 y, f64 w, f64 h, [8]f64 r)`
* `void path_close(i64 p)`
* `i64 create_image_data(i64 w, i64 h)` — createImageData(w, h): transparent black; 0 for a size that is not positive.
* `i64 get_image_data(i64 h, f64 sx, f64 sy, f64 sw, f64 sh)` — getImageData(sx, sy, sw, sh) as an ImageData handle (0 for a zero size).
* `(i32 x, i32 y, i32 w, i32 h, bool ok) normalize_rect(f64 sx, f64 sy, f64 sw, f64 sh)` — getImageData's rect, whole pixels, negative sizes flipped.
* `i64 image_data_width(i64 d)`
* `i64 image_data_height(i64 d)`
* `i64 image_data_get(i64 d, i64 i)` — data[i] (0..255; 0 past the end).
* `void image_data_set(i64 d, i64 i, i64 v)` — data[i] = v (clamped to 0..255, as Uint8ClampedArray does).
* `void put_image_data(i64 h, i64 d, f64 dx, f64 dy)` — putImageData(data, dx, dy).
* `void put_image_data_dirty(i64 h, i64 d, f64 dx, f64 dy, f64 x, f64 y, f64 w, f64 hh)` — putImageData(data, dx, dy, dirtyX, dirtyY, dirtyWidth, dirtyHeight).
* `void put_pixels(^canvas.Ctx2D c, []u8 px, i32 w, i32 h, f64 dx, f64 dy, f64 x_in, f64 y_in, f64 w_in, f64 h_in)` — putImageData over straight RGBA `px` (`w` × `h`) from a host that keeps…
