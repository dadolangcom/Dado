<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/raster

package raster — the shared software rasterizer: paths, flattening,
anti-aliased coverage (nonzero and even-odd), strokes (caps, joins, miter
limit, dashes, hairlines), clip masks and compositing into a premultiplied
RGBA8 surface. It knows nothing of the DOM or CSS: inline <svg> (svg/) and
the <canvas> 2D context build on it.

The pipeline:

  Path (user space: move/line/quad/cubic/close; arcs, ellipses, rects and
  rounded rects become cubics as they are added)
    ── flatten(Transform, tolerance) ──▶ Polylines (device px)
    ── Rasterizer.fill(nonzero | evenodd, clip) ──▶ Mask (A8, exact area)
    ── composite(Surface, Mask, Paint, Op, alpha, clip Mask) ──▶ pixels

A stroke is flattened in user space (the tolerance divided by the
transform's scale), outlined there by `stroke_outline` (Skia's stroker:
the offset sides joined, the inner side through the pivot, caps; filled
with nonzero it is the stroke's area with no union needed) and the outline
transformed to device px, so `scale(2, 1)` strokes are as wide as they
should be in each direction.

Coverage is the exact area of the path in each pixel (signed area and cover
accumulated per cell, then one prefix sum per row: font-rs's scheme, which
is also what Skia's analytic AA computes), so a half-covered pixel is 50%.

## Declarations

145 declarations, 102 public.

* `void mask_intersect(^Mask a, ^Mask b, ^Mask out)` — `out` = `a` ∩ `b`: their rects' overlap, each pixel's coverage the…
* `void mask_clip_rect(^Mask m, IRect r)` — `m` with every pixel outside `r` dropped (its rect shrunk to the overlap).
* `void rect_mask(f32 x0, f32 y0, f32 x1, f32 y1, IRect clip, ^Mask out)` — The exact coverage mask of the rectangle (x0, y0)–(x1, y1) (device px)
* `bool rect_is_pixel_aligned(f32 x0, f32 y0, f32 x1, f32 y1)` — Whether the rectangle (x0, y0)–(x1, y1) lies on whole device pixels (a…
* `enum u8 FillRule: (NonZero, EvenOdd)` — Which regions of a self-overlapping path are inside.
* `type IRect` — An integer device rect.
* `IRect irect_intersect(IRect a, IRect b)` — The overlap of two rects (w or h 0 when none).
* `bool irect_empty(IRect r)`
* `type Mask` — An A8 coverage mask over the device rect (x, y, w, h): `cov[row * w + col]`,…
* `IRect mask_rect(^Mask m)`
* `void free_mask(^Mask m)`
* `void mask_reset(^Mask m, IRect r)` — Sets `m` to cover `r` with every byte 0 (storage grown as needed).
* `void zero_bytes([]u8 b, int n)` — Sets the first `n` bytes of `b` to 0 at block-copy speed (one zeroed…
* `u8 mask_at(^Mask m, i32 x, i32 y)` — Coverage of `m` at device pixel (x, y) (0 outside it).
* `type Rasterizer` — Scratch for filling and stroking, reused across calls so that a steady…
* `Rasterizer create()`
* `void destroy(^Rasterizer r)`
* `IRect fill_bounds(^Polylines pl, IRect clip)` — The device rect a fill of `pl` touches, within `clip`.
* `void fill_path(^Rasterizer r, ^Path p, Transform m, FillRule rule, IRect clip, ^Mask out)` — Fills `p` transformed by `m` with `rule` into `out`, a mask over the…
* `void fill_polylines(^Rasterizer r, ^Polylines pl, FillRule rule, IRect clip, ^Mask out)` — Fills the contours of `pl` (each closed implicitly) with `rule` into…
* `void fill_polylines_scaled(^Rasterizer r, ^Polylines pl, FillRule rule, IRect clip, f32 scale, ^Mask out)` — Like `fill_polylines`, every coverage value multiplied by `scale` (0..1):
* `f32 absf(f32 v)`
* `type Polylines` — Flattened contours: points (x, y pairs) back to back, `ends[i]` one past…
* `void clear(^Polylines pl)`
* `void free_polylines(^Polylines pl)`
* `i32 point_count(^Polylines pl)`
* `i32 contour_count(^Polylines pl)`
* `i32 contour_start(^Polylines pl, i32 i)` — First point index of contour `i`.
* `void add_point(^Polylines pl, f32 x, f32 y)` — Appends a point to the open contour.
* `void end_contour(^Polylines pl, i32 start, bool closed)` — Ends the contour begun at point index `start` (dropped when empty).
* `const f32 TOLERANCE = 0.02` — The flattening tolerance used when none is given: device px a curve's…
* `void flatten(^Path p, Transform m, f32 tol, ^Polylines out)` — Flattens `p` (transformed by `m`) into `out` (cleared first): curves become…
* `void flatten_quad(^Polylines out, f32 x0, f32 y0, f32 x1, f32 y1, f32 x2, f32 y2, f32 tol)` — Chords of the quadratic (x0,y0) (x1,y1) (x2,y2), the start not added…
* `void flatten_cubic(^Polylines out, f32 x0, f32 y0, f32 x1, f32 y1, f32 x2, f32 y2, f32 x3, f32 y3, f32 tol)` — Chords of the cubic (x0,y0) … (x3,y3), the start not added.
* `void transform_polylines(^Polylines pl, Transform m)` — Applies `m` to every point of `pl` in place.
* `(f32 x0, f32 y0, f32 x1, f32 y1) bounds(^Polylines pl)` — The bounds (x0, y0, x1, y1) of every point; empty (x1 < x0) when none.
* `const u8 MOVE = 0` — Path verbs.
* `const u8 LINE = 1`
* `const u8 QUAD = 2`
* `const u8 CUBIC = 3`
* `const u8 CLOSE = 4`
* `type Path` — A path: verbs and their points (x, y pairs; a move or line has one point, a…
* `type Transform` — A 2×3 affine transform: x' = a·x + c·y + e, y' = b·x + d·y + f (the…
* `const Transform IDENTITY = Transform(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)`
* `type Pt` — A point in f32.
* `Transform translate(f64 x, f64 y)`
* `Transform scale(f64 sx, f64 sy)`
* `Transform rotate(f64 radians)` — A rotation by `radians` (clockwise on screen, y down).
* `Transform skew_x(f64 radians)`
* `Transform skew_y(f64 radians)`
* `Transform mul(Transform m, Transform n)` — `m` then `n`: the transform that applies `n` first, then `m` (m × n, as SVG…
* `(Transform inv, bool ok) invert(Transform m)` — The inverse of `m`, and whether it has one.
* `Pt apply(Transform m, f32 x, f32 y)`
* `bool is_identity(Transform m)`
* `f64 max_scale(Transform m)` — The largest factor by which `m` stretches a length (the larger singular…
* `f64 min_scale(Transform m)` — The smallest factor by which `m` stretches a length.
* `void reset(^Path p)` — Empties `p`, keeping its storage.
* `void free_path(^Path p)` — Frees `p`'s storage.
* `bool is_empty_path(^Path p)`
* `void move_to(^Path p, f32 x, f32 y)`
* `void line_to(^Path p, f32 x, f32 y)`
* `void quad_to(^Path p, f32 x1, f32 y1, f32 x, f32 y)`
* `void cubic_to(^Path p, f32 x1, f32 y1, f32 x2, f32 y2, f32 x, f32 y)`
* `void close_path(^Path p)` — Closes the current subpath; the current point goes back to its start.
* `void add_path(^Path dst, ^Path src, Transform m)` — Appends `src` to `dst`, its points transformed by `m`.
* `int verb_points(u8 v)` — How many points verb `v` carries.
* `void rect(^Path p, f32 x, f32 y, f32 w, f32 h)` — A closed rectangle subpath (canvas rect(): clockwise from (x, y)).
* `const f32 KAPPA = 0.5522847498` — The cubic control distance for a quarter circle of radius 1.
* `void round_rect(^Path p, f32 x0, f32 y0, f32 w0, f32 h0, [4]f32 rx_in, [4]f32 ry_in)` — A closed rounded rectangle with corner radii (rx, ry) per corner,…
* `void ellipse_shape(^Path p, f32 cx, f32 cy, f32 rx, f32 ry)` — A closed ellipse subpath centred at (cx, cy) with radii (rx, ry), as SVG's…
* `void ellipse(^Path p, f32 cx, f32 cy, f32 rx, f32 ry, f64 rotation, f64 a0_in, f64 a1_in, bool anticlockwise)` — Canvas's ellipse(): an arc of the ellipse centred (cx, cy), radii (rx, ry),…
* `void arc(^Path p, f32 cx, f32 cy, f32 r, f64 a0, f64 a1, bool anticlockwise)` — Canvas's arc(): a circular arc (ellipse with equal radii, no rotation).
* `void arc_to(^Path p, f32 x1, f32 y1, f32 x2, f32 y2, f32 r)` — Canvas's arcTo(): a line towards (x1, y1) and an arc of radius `r` tangent…
* `void svg_arc_to(^Path p, f32 rx_in, f32 ry_in, f32 phi_deg, bool large, bool sweep, f32 x, f32 y)` — SVG's elliptical arc command (SVG 1.1 Appendix F.6): from the current point…
* `enum u8 Cap: (Butt, Round, Square)` — How an open contour's ends are drawn.
* `enum u8 Join: (Miter, Round, Bevel)` — How two segments meet at a corner.
* `type StrokeStyle` — A stroke's geometry, in the user space of the path (the transform scales…
* `StrokeStyle stroke_style(f32 width)`
* `void stroke_path(^Rasterizer r, ^Path p, Transform m, StrokeStyle st, []f32 dash, IRect clip, ^Mask out)` — Strokes `p` (in the user space of `m`) with `st` and the dash pattern…
* `bool has_dashes([]f32 dash)` — Whether `dash` is a pattern that dashes (some positive length, none…
* `void dash_polylines(^Polylines src, []f32 dash, f32 offset, ^Polylines dst)` — Splits every contour of `src` into its dashes (open contours) in `dst`.
* `void stroke_outline(^Polylines src, f32 width, Cap cap, Join join, f32 miter_limit, f32 tol, ^Polylines dst, ^ref []i32 scratch)` — Writes into `dst` (cleared first) closed contours whose nonzero fill is…
* `type Surface` — A premultiplied RGBA8 bitmap, row-major, `w * 4` bytes a row (the layout…
* `Surface surface_create(i32 w, i32 h)` — A transparent `w` × `h` surface on the heap.
* `void surface_free(^Surface s)`
* `void surface_clear(^Surface s)` — Every pixel transparent.
* `IRect surface_rect(^Surface s)`
* `[4]u8 pixel(^Surface s, i32 x, i32 y)` — The premultiplied pixel at (x, y).
* `enum u8 Op` — Compositing operators: canvas's globalCompositeOperation values (the…
* `(Op op, bool ok) op_from_name([]const char8 name)` — The operator named `name` (canvas spelling), and whether there is one.
* `bool op_unbounded(Op op)` — Whether `op` changes the destination where the source is transparent…
* `type SpanFn: (void(rawptr, i32, i32, i32, []u8) proc, rawptr data)` — A span source: fills `out` with `n` premultiplied RGBA pixels for the…
* `type Paint` — What a mask is filled with: a solid premultiplied colour, or a span…
* `Paint solid(f32 r, f32 g, f32 b, f32 a)` — A solid paint from straight (not premultiplied) 0..1 RGBA.
* `Paint shaded(SpanFn f)` — A paint drawing through span source `f`.
* `u8 unit_byte(f32 v)`
* `u32 div255(u32 x)` — x / 255, rounded, for 0 <= x <= 255 * 255 * 2.
* `type Compositor` — Scratch for `composite` (one row of source pixels).
* `Compositor compositor()`
* `void compositor_free(^Compositor c)`
* `void composite(^Compositor cp, ^Surface s, ^Mask m, Paint paint, Op op, f32 alpha, IRect clip_rect, ^Mask clip)` — Draws `paint` through coverage mask `m` into `s` with operator `op` and…
* `void composite_surface(^Surface dst, ^Surface src, i32 dx, i32 dy, f32 alpha)` — Draws surface `src` with its top-left at (dx, dy) into `dst`, source-over,…
