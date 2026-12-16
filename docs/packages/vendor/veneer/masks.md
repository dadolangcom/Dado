<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/masks

package masks — coverage masks for anti-aliased rounded shapes, rings and
blurred shadows, computed on the CPU (no backend, no graphics).

A `Mask` describes a coverage function over the plane: shape `a` (a
rounded rect, blurred by `sigma_a`) combined with shape `b` (blurred by
`sigma_b`) by `op`:
  Only       a                (a filled rounded rect, a blurred shadow)
  Subtract   max(0, a − b)    (a ring: a border or outline, b inside a)
  Multiply   a · (1 − b)      (a shadow with the border box cut out; an
                               inset shadow: the padding box minus the
                               blurred hole)
  Intersect  a · b
Coverage of an unblurred shape is its exact area in each pixel (16
sub-rows per pixel, each row's span exact); a blurred one is the shape
convolved with a Gaussian of `sigma` (CSS's blur radius / 2,
Backgrounds 3 §7.1.1), integrated separably: the shape is cut into
horizontal slabs, each slab's span blurred across (Φ at both ends) and
weighted by the Gaussian's mass over the slab's height.

# Drawing a mask: nine-patch cells (`plan`)

A backend draws `fill_mask(dst, mask, colour)` by planning it at its
device scale into *cells*. Along x, every vertical edge of a shape has an
influence zone (the edge ± 4σ + 1 px, widened by its corners' radii);
columns outside every zone do not depend on x. The same along y. So the
window `dst` splits into a grid where a cell is
- uniform (outside every zone in both axes): coverage 0 or 1 (a rect, or
  nothing);
- a strip (outside every zone in one axis): a 1 × h or w × 1 mask image,
  stretched;
- an image (inside zones in both axes, tiles of at most TILE px): the
  corners.
A 1000 × 600 card with radius 8 and a 1 px border is 4 corner images
(10 × 10), 4 strips and nothing in the middle.

Each image cell has a `Key`: its size and the shapes relative to the cell,
quantised to 1/4 device px, with everything too far to matter clamped to
canonical values (`normalise`). Equal keys give equal pixels, so every
box with the same radii, border widths and blur shares its corner masks
whatever its size. `render` makes a key's coverage bytes; `Cache` maps
keys to whatever a backend stores for them (an atlas slot).

Pixel snapping: `dst`'s top-left is rounded to whole device px and the
shapes, given relative to it, move with it (as Blink snaps box rects).

## Declarations

58 declarations, 43 public.

* `const i32 TL = 0` — Corners, clockwise from the top-left.
* `const i32 TR = 1`
* `const i32 BR = 2`
* `const i32 BL = 3`
* `type RRect` — A rounded rect: `r` and its corners' horizontal (`rx`) and vertical…
* `enum u8 Op` — How a mask combines its two shapes.
* `type Mask` — A coverage mask (see the package comment). Shapes are in CSS px relative…
* `RRect rrect(base.Rect r, f32 radius)` — A rounded rect with every corner of radius `r`.
* `RRect moved(RRect q, f32 dx, f32 dy)` — `q` moved by (dx, dy).
* `Mask fill(RRect a)` — Rounded rect `a`, filled.
* `Mask ring(RRect outer, RRect inner)` — The ring between rounded rect `outer` and `inner` (inside it).
* `Mask shadow(RRect s, f32 sigma, RRect cut)` — Rounded rect `s` blurred with `sigma`, with `cut` (unblurred) cut out of it.
* `Mask inset_shadow(RRect area, RRect hole, f32 sigma)` — Rounded rect `area` minus `hole` blurred with `sigma` (an inset shadow).
* `const i32 QUANT = 4` — Sub-pixel steps of a key's lengths, per device px.
* `const i32 TILE = 256` — The largest image cell, device px per side.
* `const i32 KEY_LEN = 29` — Ints in a Key: mask width, height, op, σa, σb, then per shape x0, y0, x1,…
* `type Key` — An image cell's description, from which `render` makes its pixels.
* `type Shape` — A shape in device px (edges, not size), relative to some origin.
* `f32 reach(f32 sigma)` — How far (device px) a shape's coverage reaches past an edge.
* `Shape device_shape(RRect r, f32 sigma, f32 s)` — `q` at scale `s`, relative to the snapped origin, quantised.
* `Shape normalise(Shape sh, f32 cx, f32 cy, f32 mw, f32 mh)` — `sh` relative to (`cx`, `cy`), with what cannot reach the window…
* `(Key key, bool zero) make_key(Shape a, Shape b, Op op, f32 cx, f32 cy, i32 mw, i32 mh)` — The key of the `mw` × `mh` window at (`cx`, `cy`) (device px from the…
* `u64 key_hash(^Key k)` — A hash of `k` (FNV-1a over its ints).
* `bool key_equal(^Key a, ^Key b)`
* `(f32 l, f32 r) row_span(^Shape s, f32 y)` — The span [x0, x1) of shape `s` on row `y` (x1 <= x0: none).
* `bool inside(^Shape s, f32 x, f32 y)` — Whether point (x, y) is inside shape `s`.
* `f32 normal_cdf(f32 x)` — The standard normal CDF Φ(x) (Abramowitz–Stegun 7.1.26, |error| < 2e-7).
* `ref []f32 phi_table()` — Φ sampled for `phi` (linear interpolation between table entries).
* `void shape_coverage(^Shape s, i32 mw, i32 mh, ^ref []f32 tab, []f32 out)` — Adds shape `s`'s coverage of the `mw` × `mh` pixels (row-major) to `out`.
* `ref []u8 render(^Key k)` — The coverage bytes (0..255) of key `k`: v[0] × v[1] pixels, row-major.
* `bool is_uniform([]u8 px)` — Whether every byte of `px` is the same (then `px[0]` is the coverage).
* `type Seg` — A run of device px along one axis: [a, b), and whether coverage varies…
* `type Cell` — One cell of a planned mask, in device px. A uniform cell (`image` false)
* `type Planner` — Scratch space for `plan`; its `cells` are the result.
* `f32 combine(Op op, f32 a, f32 b)` — Coverage `a` and `b` combined by `op`.
* `(f32 ox, f32 oy, i32 w, i32 h) snapped(base.Rect dst, f32 s)` — The device-px origin `dst` snaps to at scale `s`, and the device size.
* `void plan(^Planner p, base.Rect dst, Mask m, f32 s)` — Plans mask `m` drawn into `dst` (CSS px) at device scale `s` into…
* `f32 coverage_area(base.Rect dst, Mask m, f32 s)` — The total coverage of mask `m` drawn into `dst` at scale `s`, in CSS px²…
* `type Cache` — Rendered keys → a value the owner chooses (an atlas slot), with the…
* `i32 cache_get(^Cache c, ^Key k)` — The value stored for `k`, or -1.
* `void cache_put(^Cache c, ^Key k, i32 val, i64 px)` — Stores `val` for `k` (not already there), which holds `px` pixels.
* `void cache_reset(^Cache c)` — Forgets everything.
* `i32 cache_count(^Cache c)` — How many keys `c` holds.
