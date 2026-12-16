<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/canvas

package canvas — the `<canvas>` element's 2D context
(CanvasRenderingContext2D, HTML §4.12.5), drawn in software on raster/.

Immediate mode over a retained bitmap, as on the web: every drawing call
rasterizes at once into the context's premultiplied RGBA8 `Surface` (the
layout of images.Image) and bumps the context's `generation`. The page
host copies a context whose generation moved into the document's
images.Store entry for the element once per frame (the root package's canvas.dado),
so the backend uploads the texture at most once a frame and only when the
canvas was drawn to; the element's box alone is damaged.

Contexts live in this package's table (package storage, like dom/'s
documents), addressed by a 1-based handle (0 = none) that both script
runtimes hold; each is bound to one canvas element (its lexbor node
address) of one dom/ document. `context_of` makes it on first use
(getContext('2d')), `find` answers it for the host. The table also holds
the objects scripts make apart from a context — gradients, patterns,
Path2D paths (paint.dado, path.dado) — by handle; the JavaScript runtime
frees them when their wrappers are collected.

Coordinates: paths are kept in bitmap pixels (each point transformed by
the current transform when it is added, as the spec says); Path2D objects
and gradients keep user space and are transformed when they are used.

Two things come from the host, registered while scripts run: the text
system (fillText, measureText; `set_text_system`, as live/queries.dado's
relay) and the pixels of `<img>` elements for drawImage/createPattern
(`set_host`, a `Host` implementer the page keeps where it is).

## Declarations

304 declarations, 196 public.

* `i64 parse_non_negative([]const char8 s)` — HTML's rules for parsing non-negative integers; -1 when `s` is not one.
* `bool is_canvas(lexbor.Node el)` — Whether `el` (a lexbor node address) is an HTML `<canvas>`.
* `(i32 w, i32 h) attr_size(lexbor.Node el)` — The bitmap size canvas element `el`'s attributes ask for.
* `bool sync_size(i64 h)` — Brings context `h`'s bitmap to the size its element's attributes ask for…
* `type ElementImage` — The pixels of an `<img>` (or another image source) the host answers for…
* `trait Host` — What the page host answers to the canvas package.
* `type NoHost using Host` — The host when none is registered: no image is available.
* `ElementImage NoHost.element_image(^self, lexbor.Node el)`
* `f64 NoHost.device_pixel_ratio(^self)`
* `void set_host(^Host h)` — Registers the page host's answers (an implementer that stays where it is…
* `void clear_host()` — Forgets the host.
* `f64 device_pixel_ratio()` — The host's device pixel ratio (1 without a host).
* `type NoText using text.TextSystem` — The text system when none is set: no faces (also the TextSystem…
* `i32 NoText.font(^self, []const []const char8 families, text.FontRequest req)`
* `text.FontMetrics NoText.metrics(^self, i32 font)`
* `bool NoText.has_small_caps(^self, i32 font)`
* `void NoText.shape(^self, i32 font, []const char8 s, text.ShapeOptions o, ^text.GlyphRun out)`
* `text.GlyphImage NoText.rasterize(^self, i32 font, u32 glyph, f32 scale, f32 subpixel_x)`
* `text.MaskGamma NoText.mask_gamma(^self)`
* `!i32 NoText.add_font_data(^self, []u8 data, text.FontFaceDesc desc)`
* `bool NoText.has_glyph(^self, i32 font, u32 cp)`
* `void set_text_system(^text.TextSystem ts)` — The text system fillText and measureText use, for the duration of a…
* `void clear_text_system()`
* `bool has_text_system()`
* `const i32 DEFAULT_WIDTH = 300` — The default bitmap size of a canvas (HTML: width 300, height 150).
* `const i32 DEFAULT_HEIGHT = 150`
* `const i32 MAX_SIDE = 16384` — The largest bitmap side and area a context allocates (Chrome's limits are…
* `const i64 MAX_AREA = 67108864`
* `type Ctx2D` — One 2D context: its element, its bitmap, its drawing state stack and the…
* `^Ctx2D get(i64 h)` — The context of handle `h`, or nil.
* `i64 find(lexbor.Node el)` — The handle of element `el`'s context, or 0 when it has none.
* `i64 context_of(i64 doc, lexbor.Node el, i32 w, i32 h, bool opaque = false)` — The context of canvas element `el` of document `doc`, made with a bitmap…
* `void set_size(i64 h, i32 w, i32 hh)` — Sets the bitmap size (the element's width or height attribute was set):
* `(i32 w, i32 h) size(i64 h)` — The bitmap's size (0 × 0 for a handle that names no context).
* `i64 generation(i64 h)` — The generation of the bitmap (moves with every change; 0: no context).
* `[]u8 pixels(i64 h)` — The bitmap's pixels (premultiplied RGBA8, a view valid until the next…
* `raster.IRect take_dirty(i64 h)` — The region drawn since the last call (empty when none), and forgets it:
* `lexbor.Node element_of(i64 h)` — The element context `h` belongs to.
* `void touch(^Ctx2D c)` — Marks the bitmap changed.
* `void free_context(i64 h)` — Frees context `h` (its element went away with its document).
* `void close_document(i64 doc)` — Frees every context of dom/ document `doc` (the page closed), and the…
* `i32 context_count()` — Number of live contexts (tests, stats).
* `type Rgba8` — A colour as the canvas keeps it: straight RGBA, 8 bits a channel (as…
* `(Rgba8 c, bool ok) parse_color([]const char8 text)` — Parses CSS colour `text`; ok false when it is not one (the style is then…
* `type NoMath using color.MathParser` — A MathParser that resolves nothing (canvas colours take no calc()).
* `color.MathValue NoMath.parse_math(^self, ^syntax.Stylesheet s, i32 at, color.MathRequest want, ^diag.List l)`
* `ref []char8 serialize_color(Rgba8 c)` — The serialization of `c` (HTML "serialization of a color", as Chrome…
* `void draw_mask(^Ctx2D c, ^raster.Mask m, raster.Paint p)` — Composites coverage `m` painted with `p` (and its shadow first).
* `void mark_dirty(^Ctx2D c, raster.IRect r_in)` — Grows the region drawn since the host last copied the bitmap.
* `void fill(^Ctx2D c, i64 p, raster.FillRule rule)` — fill(rule) (`p` 0) or fill(path, rule).
* `void stroke(^Ctx2D c, i64 p)` — stroke() / stroke(path).
* `void clip(^Ctx2D c, i64 p, raster.FillRule rule)` — clip(rule) / clip(path, rule): the clip becomes its intersection with…
* `void fill_rect(^Ctx2D c, f64 x, f64 y, f64 w, f64 h)` — fillRect(x, y, w, h).
* `void stroke_rect(^Ctx2D c, f64 x, f64 y, f64 w, f64 h)` — strokeRect(x, y, w, h).
* `void clear_rect(^Ctx2D c, f64 x, f64 y, f64 w, f64 h)` — clearRect(x, y, w, h): transparent black (opaque black on an opaque…
* `void draw_paint_in_mask(^Ctx2D c, ^raster.Mask m, raster.Paint p)` — Composites premultiplied coverage-free pixels: used by drawImage through a…
* `void fill_px([]u8 px, int o, int n, [4]u8 c)` — Fills `n` pixels of `px` from byte offset `o` with the premultiplied…
* `void fill_rect_px(^Ctx2D c, raster.IRect r, [4]u8 col)` — Fills rect `r` (inside the bitmap) of `c`'s bitmap with `col`: the first…
* `void correct_text_mask(^raster.Mask m, Rgba8 c)` — Corrects the coverage of text mask `m` for text colour `c` (nothing…
* `type Source` — A drawImage source: premultiplied pixels, their size, and the natural…
* `Source canvas_source(i64 h)` — The source for context `h` (another canvas).
* `Source element_source(lexbor.Node el)` — The source for an `<img>` (or anything the host decodes) `el`.
* `Source source_of(lexbor.Node el)` — The source of element `el` for drawImage/createPattern: its canvas's…
* `void draw_image(^Ctx2D c, Source src_in, f64 sx_in, f64 sy_in, f64 sw_in, f64 sh_in, f64 dx_in, f64 dy_in, f64 dw_in, f64 dh_in)` — drawImage(src, sx, sy, sw, sh, dx, dy, dw, dh) (the 3- and 5-argument…
* `void rect_coverage_pub(^Ctx2D c, f64 x, f64 y, f64 w, f64 h, ^raster.Mask out)` — The coverage of a user-space rect (for drawImage).
* `void get_image_data(^Ctx2D c, i32 sx, i32 sy, i32 sw, i32 sh, []u8 out)` — getImageData(sx, sy, sw, sh) into `out` (sw × sh × 4 bytes, straight…
* `void put_image_data(^Ctx2D c, []u8 data, i32 w, i32 h, i32 dx, i32 dy, i32 dirty_x, i32 dirty_y, i32 dirty_w, i32 dirty_h)` — putImageData(data (w × h straight RGBA), dx, dy, dirty rect): written…
* `ref []u8 copy_region(^Ctx2D c, i32 x, i32 y, i32 w, i32 h)` — A premultiplied copy of the bitmap region (x, y, w, h) (patterns made from…
* `const u8 OBJ_FREE = 0` — What an object is.
* `const u8 OBJ_GRADIENT = 1`
* `const u8 OBJ_PATTERN = 2`
* `const u8 OBJ_PATH = 3`
* `const u8 OBJ_IMAGEDATA = 4`
* `const u8 REPEAT = 0` — Pattern repetition.
* `const u8 REPEAT_X = 1`
* `const u8 REPEAT_Y = 2`
* `const u8 NO_REPEAT = 3`
* `type Obj` — One script object.
* `^Obj object(i64 h, u8 kind)` — The object `h`, or nil (freed, or another kind).
* `void free_object(i64 h)` — Releases object `h` (its storage is kept for the next one).
* `void free_objects_of(i64 doc)` — Releases every object of document `doc`.
* `i32 object_count()` — Live objects (tests, leak checks).
* `i64 image_data_new(i64 doc, i32 w, i32 h)` — An ImageData of `w` × `h` transparent pixels (straight RGBA), or 0 when…
* `i64 linear_gradient(i64 doc, f64 x0, f64 y0, f64 x1, f64 y1)` — createLinearGradient(x0, y0, x1, y1).
* `i64 radial_gradient(i64 doc, f64 x0, f64 y0, f64 r0, f64 x1, f64 y1, f64 r1)` — createRadialGradient(x0, y0, r0, x1, y1, r1) (radii ≥ 0, checked by the caller).
* `i64 conic_gradient(i64 doc, f64 start, f64 x, f64 y)` — createConicGradient(startAngle, x, y): the angle from the +x axis,…
* `i32 add_color_stop(i64 g, f64 offset, []const char8 colour)` — addColorStop(offset, colour): 1 when `offset` is outside [0, 1] or not…
* `i64 pattern(i64 doc, []u8 px, i32 w, i32 h, u8 repeat)` — createPattern(image, repetition) over premultiplied pixels `px` (`w` ×…
* `(u8 r, bool ok) repetition([]const char8 v)` — The repetition named `v` ("" is "repeat"); ok false for any other text…
* `void pattern_set_transform(i64 p, f64 a, f64 b, f64 c, f64 d, f64 e, f64 f)` — CanvasPattern.setTransform(matrix).
* `void set_fill_object(^Ctx2D c, i64 h)` — fillStyle/strokeStyle = gradient or pattern `h` (ignored when it is…
* `void set_stroke_object(^Ctx2D c, i64 h)`
* `type Shader` — What a span source reads (one per context: `Ctx2D.sh`; valid during…
* `raster.Paint paint_of(^Ctx2D c, Style s, raster.Transform m)` — The raster paint for style `s` under transform `m` (the current one at…
* `raster.Paint image_paint(^Ctx2D c, []u8 px, i32 w, i32 h, f32 sx, f32 sy, f32 sw, f32 sh, raster.Transform m, bool smooth)` — A paint drawing premultiplied image `px` (`w` × `h`), its source rect…
* `raster.Paint solid_of(Rgba8 c)` — A solid raster paint of straight colour `c`.
* `void begin_path(^Ctx2D c)`
* `void move_to(^Ctx2D c, f64 x, f64 y)`
* `void line_to(^Ctx2D c, f64 x, f64 y)`
* `void quadratic_curve_to(^Ctx2D c, f64 cx, f64 cy, f64 x, f64 y)`
* `void bezier_curve_to(^Ctx2D c, f64 c1x, f64 c1y, f64 c2x, f64 c2y, f64 x, f64 y)`
* `void arc(^Ctx2D c, f64 x, f64 y, f64 r, f64 a0, f64 a1, bool ccw)`
* `void ellipse(^Ctx2D c, f64 x, f64 y, f64 rx, f64 ry, f64 rot, f64 a0, f64 a1, bool ccw)`
* `void arc_to(^Ctx2D c, f64 x1, f64 y1, f64 x2, f64 y2, f64 r)`
* `void rect(^Ctx2D c, f64 x, f64 y, f64 w, f64 h)`
* `void round_rect(^Ctx2D c, f64 x, f64 y, f64 w, f64 h, [8]f64 radii)`
* `void close_path(^Ctx2D c)`
* `i64 path2d_new(i64 doc)` — new Path2D() (empty), owned by document `doc`.
* `i64 path2d_copy(i64 doc, i64 other)` — new Path2D(other): a copy.
* `i64 path2d_svg(i64 doc, []const char8 d)` — new Path2D(svgPathData) (SVG path syntax; parsing stops at the first error,…
* `void path2d_add(i64 dst, i64 src, f64 a, f64 b, f64 c, f64 d, f64 e, f64 f)` — path.addPath(other, matrix).
* `^raster.Path path2d(i64 h)` — The path of Path2D `h` (nil when it is not one).
* `void p_move_to(i64 h, f64 x, f64 y)` — Path2D building ops (the same as the context's, in the path's own space).
* `void p_line_to(i64 h, f64 x, f64 y)`
* `void p_quadratic_curve_to(i64 h, f64 cx, f64 cy, f64 x, f64 y)`
* `void p_bezier_curve_to(i64 h, f64 c1x, f64 c1y, f64 c2x, f64 c2y, f64 x, f64 y)`
* `void p_ellipse(i64 h, f64 x, f64 y, f64 rx, f64 ry, f64 rot, f64 a0, f64 a1, bool ccw)`
* `void p_arc_to(i64 h, f64 x1, f64 y1, f64 x2, f64 y2, f64 r)`
* `void p_rect(i64 h, f64 x, f64 y, f64 w, f64 hh)`
* `void p_round_rect(i64 h, f64 x, f64 y, f64 w, f64 hh, [8]f64 radii)`
* `void p_close_path(i64 h)`
* `i32 winding(^raster.Polylines pl, f32 x, f32 y)` — The winding number of flattened contours `pl` (each closed implicitly)
* `bool point_inside(^raster.Polylines pl, f32 x, f32 y, raster.FillRule rule)` — Whether (x, y) is inside contours `pl` under `rule` (or on an edge).
* `bool is_point_in_path(^Ctx2D c, i64 p, f64 x, f64 y, raster.FillRule rule)` — isPointInPath(x, y, rule) on the default path (x, y in bitmap pixels,…
* `bool is_point_in_stroke(^Ctx2D c, i64 p, f64 x, f64 y)` — isPointInStroke(x, y): whether the point is in the area stroke() would…
* `bool has_lone_move(^raster.Path p)`
* `void copy_strokable(^raster.Path src, raster.Transform m, ^raster.Path dst)` — `dst` (reset first) = `src` transformed by `m`, without its lone moves.
* `^u8 veneer_pngw_png(^const u8 rgba, i32 w, i32 h, ^i32 out_len)`
* `^u8 veneer_pngw_jpeg(^const u8 rgb, i32 w, i32 h, i32 quality, ^i32 out_len)`
* `void veneer_pngw_free(^u8 bytes)`
* `ref []u8 straight_pixels(^Ctx2D c)` — The bitmap of `c` as straight RGBA8 (from the current allocator).
* `ref []u8 encode(^Ctx2D c, bool jpeg, i32 quality)` — The bitmap encoded as PNG (`jpeg` false) or JPEG of quality 1..100: the…
* `ref []char8 base64_append(ref []char8 out_in, []u8 bytes)` — Standard base64 of `bytes`, appended to `out`.
* `ref []char8 to_data_url(^Ctx2D c, []const char8 mime, f64 quality)` — toDataURL(type, quality) of context `h` (no context: a canvas never drawn…
* `const u8 STYLE_COLOR = 0` — What a fill or stroke style is.
* `const u8 STYLE_GRADIENT = 1`
* `const u8 STYLE_PATTERN = 2`
* `type Style` — A fill or stroke style: a colour, or a gradient or pattern object…
* `const i32 MAX_DASH = 32` — The most dash lengths kept (a longer list is cut; canvas pages use two…
* `const i32 MAX_FONT = 200` — The longest `font` text kept.
* `const u8 ALIGN_START = 0` — textAlign values.
* `const u8 ALIGN_END = 1`
* `const u8 ALIGN_LEFT = 2`
* `const u8 ALIGN_RIGHT = 3`
* `const u8 ALIGN_CENTER = 4`
* `const u8 BASE_ALPHABETIC = 0` — textBaseline values.
* `const u8 BASE_TOP = 1`
* `const u8 BASE_HANGING = 2`
* `const u8 BASE_MIDDLE = 3`
* `const u8 BASE_IDEOGRAPHIC = 4`
* `const u8 BASE_BOTTOM = 5`
* `const u8 DIR_INHERIT = 0` — direction values.
* `const u8 DIR_LTR = 1`
* `const u8 DIR_RTL = 2`
* `type FontSpec` — A parsed `font` (text.dado): size in px, weight, style, and the family…
* `type State`
* `State default_state()` — The initial state (HTML: black styles, 1px butt/miter lines with a miter…
* `void reset_state(^Ctx2D c)` — Back to the initial state with no saved states and an empty path (a…
* `void save(^Ctx2D c)` — save(): pushes a copy of the state.
* `void restore(^Ctx2D c)` — restore(): pops the last saved state (nothing when none).
* `void transform(^Ctx2D c, f64 a, f64 b, f64 cc, f64 d, f64 e, f64 f)` — transform(a, b, c, d, e, f): multiplies the current transform.
* `void translate(^Ctx2D c, f64 x, f64 y)`
* `void scale(^Ctx2D c, f64 x, f64 y)`
* `void rotate(^Ctx2D c, f64 angle)`
* `void set_transform(^Ctx2D c, f64 a, f64 b, f64 cc, f64 d, f64 e, f64 f)`
* `void reset_transform(^Ctx2D c)`
* `void set_line_width(^Ctx2D c, f64 w)`
* `void set_miter_limit(^Ctx2D c, f64 v)`
* `void set_dash_offset(^Ctx2D c, f64 v)`
* `void set_line_dash(^Ctx2D c, []f64 segs)` — setLineDash(segments): ignored when a value is negative or not finite;…
* `ref []f64 line_dash(^Ctx2D c)` — getLineDash(), as f64s from the current allocator.
* `void set_global_alpha(^Ctx2D c, f64 a)`
* `bool set_composite(^Ctx2D c, []const char8 name)` — globalCompositeOperation; false (unchanged) for an unknown name.
* `bool set_line_cap(^Ctx2D c, []const char8 v)`
* `bool set_line_join(^Ctx2D c, []const char8 v)`
* `bool set_text_align(^Ctx2D c, []const char8 v)`
* `bool set_text_baseline(^Ctx2D c, []const char8 v)`
* `bool set_direction(^Ctx2D c, []const char8 v)`
* `void set_smoothing(^Ctx2D c, bool on)`
* `bool set_smoothing_quality(^Ctx2D c, []const char8 v)`
* `void set_shadow_blur(^Ctx2D c, f64 v)`
* `void set_shadow_offset(^Ctx2D c, f64 x, f64 y)`
* `bool set_shadow_color(^Ctx2D c, []const char8 v)` — shadowColor: false (unchanged) when `v` is not a colour.
* `bool set_fill_color(^Ctx2D c, []const char8 v)` — fillStyle / strokeStyle as a colour string: false (unchanged) when it is…
* `bool set_stroke_color(^Ctx2D c, []const char8 v)`
* `bool shadows_on(^Ctx2D c)` — Whether shadows are drawn (HTML: a non-transparent colour and a blur or…
* `FontSpec default_font()` — "10px sans-serif".
* `[]const char8 font_text(^Ctx2D c)` — The serialization (`font` getter).
* `[]const char8 font_families(^FontSpec f)`
* `(FontSpec f, bool ok) parse_font([]const char8 text_in)` — Parses CSS `font` shorthand `text` (Fonts 4 §3.7; system font keywords…
* `bool set_font(^Ctx2D c, []const char8 v)` — `font` setter: false (unchanged) when `v` is not a font.
* `ref []char8 format_num(f64 v)` — `v` with at most six significant digits, trailing zeros dropped.
* `void forget_fonts()` — Forgets the resolved fonts (a new text system).
* `void draw_text(^Ctx2D c, []const char8 s, f64 x, f64 y, f64 max_width, bool stroke)` — fillText (`stroke` false) or strokeText: `max_width` < 0 for none.
* `type Metrics` — TextMetrics (HTML §4.12.5.1.15): width; actualBoundingBox left, right,…
* `Metrics measure_text(^Ctx2D c, []const char8 s)` — measureText(s) (zero metrics without a text system).
