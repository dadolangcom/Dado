<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/base

package base — the small shared vocabulary every Veneer package speaks:
geometry in CSS pixels, colours, and source spans.

Everything here is plain data with no allocation. Geometry is `f32` CSS px
with the origin at the top-left of the viewport, y growing downwards.

## Declarations

42 declarations, 42 public.

* `type Affine` — A 2D affine transform in CSS px: (x, y) → (a·x + c·y + e, b·x + d·y + f),…
* `const Affine IDENTITY = Affine(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)`
* `Affine translation(f32 x, f32 y)` — A translation by (x, y).
* `Affine mul(Affine m, Affine n)` — `m` after `n` (apply `n`, then `m`).
* `Point apply(Affine m, Point p)` — Where `m` maps point `p`.
* `f32 det(Affine m)` — The determinant of the linear part.
* `bool invertible(Affine m)` — Whether `m` can be inverted (a non-zero determinant).
* `Affine invert(Affine m)` — The inverse of `m` (identity when `m` is singular).
* `bool is_identity(Affine m)` — Whether `m` is the identity.
* `bool is_translation(Affine m)` — Whether `m` only translates.
* `bool is_axis_aligned(Affine m)` — Whether `m` keeps axis-aligned rects axis-aligned (no rotation or skew).
* `Affine conjugate(Affine m, f32 dx, f32 dy)` — `m` conjugated by a translation (dx, dy): T(d) · m · T(-d) — `m` as seen…
* `Rect bounds(Affine m, Rect r)` — The axis-aligned bounding box of `r` mapped by `m` (empty stays empty).
* `f32 max_scale(Affine m)` — The largest factor by which `m` stretches a length (its larger singular value).
* `f32 sqrtf(f32 x)` — The square root of `x` (0 for x ≤ 0).
* `distinct type Color` — A colour as the renderer uses it: sRGB, straight (not premultiplied) alpha,…
* `const Color TRANSPARENT = Color(0.0, 0.0, 0.0, 0.0)`
* `const Color BLACK = Color(0.0, 0.0, 0.0, 1.0)`
* `const Color WHITE = Color(1.0, 1.0, 1.0, 1.0)`
* `Color rgba8(i32 r, i32 g, i32 b, i32 a)`
* `bool is_transparent(Color c)`
* `Color fade(Color c, f32 k)` — `c` with its alpha multiplied by `k` (opacity applied to a single paint).
* `u8 to_byte(f32 v)` — A channel as a byte, rounded and clamped: what an 8-bit backend wants.
* `distinct type ElementKey: u64` — An element's identity as a value, for a package that does not hold the DOM…
* `const ElementKey NO_ELEMENT = ElementKey(0)` — No element.
* `type Point` — A position in CSS px.
* `type Size` — A size in CSS px.
* `distinct type Rect` — An axis-aligned rectangle in CSS px: its top-left corner and its size.
* `distinct type Edges` — Four lengths around a box, in CSS px: margins, borders, paddings.
* `Rect rect(f32 x, f32 y, f32 w, f32 h)`
* `f32 right(Rect r)`
* `f32 bottom(Rect r)`
* `bool is_empty(Rect r)`
* `Rect intersect(Rect a, Rect b)` — The overlap of `a` and `b`; a zero-size rect at `a`'s corner when none.
* `Rect outset(Rect r, Edges e)` — `r` grown outwards by `e` (shrunk where `e` is negative).
* `Rect inset(Rect r, Edges e)` — `r` shrunk inwards by `e`, never below zero size.
* `Rect translate(Rect r, f32 dx, f32 dy)`
* `type Span` — Where a piece of input came from: which source, and the byte range in it.
* `const Span NO_SPAN = Span(-1, 0, 0)`
* `bool has_span(Span s)`
* `i32 span_len(Span s)`
* `Span join(Span a, Span b)` — The smallest span holding both (same source assumed; `a`'s source wins).
