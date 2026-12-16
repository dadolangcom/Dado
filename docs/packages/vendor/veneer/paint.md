<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/paint

package paint — stacking contexts and the CSS 2.1 Appendix E painting
order, turning a `layout.Layout` into `backend.Backend` calls.

# Stacking (CSS 2.1 §9.9.1, Appendix E; Position 3 §6; Flexbox 1 §5.4; Color 4 opacity)

A *layer* is an element (styletree node) whose fragments carry
FRAG_POSITIONED or FRAG_STACKING_CONTEXT (layout sets the latter for the
root, positioned boxes with z-index ≠ auto, fixed and sticky boxes, flex
items with z-index ≠ auto and opacity < 1). A layer that is a stacking
context is *real*; a positioned box with z-index: auto is a *pseudo*
stacking context (Appendix E: "painted as if it created a new stacking
context, but any positioned descendants and descendants which actually
create a new stacking context are part of the parent stacking context").

Every node, fragment and text fragment has an *owner*: the nearest layer
at or above it in the element tree. A layer paints only what it owns;
every layer is painted, at its stack level (z-index, `auto` = 0), by the
nearest real stacking context above it. Inline-blocks and flex items are
painted atomically ("as if they created a stacking context") where they
occur, with the same owner. See `paint_layer` for the step order.

# Clipping

Overflow clips follow the containing-block chain, not the element tree:
each fragment's clip is the nearest clipping fragment on its containing
block chain (an absolutely positioned box's containing block is its
nearest positioned ancestor, a fixed one's the viewport), so a positioned
descendant whose containing block is outside a clipping box escapes it
(CSS 2.1 §11.1.1, Overflow 3 §3). Before each draw the backend's clip
stack is brought to that fragment's clip chain (`clip.dado`).

# Culling

`paint_placed_in` paints only what can reach an area (the viewport, or a
damage rect): layout's ink bounds (layout/ink.dado: per fragment subtree,
per line, per text, each in its own scroll frame), moved by the
Placement's translation, let it skip a layer, a block subtree, a line, a
text or a box whose ink misses the area. It only *skips*: what it draws is
the full paint's call list without the skipped calls, in the same order
(clip pushes follow the draws that need them). Content of a scroll
container is tested at its scrolled position; a subtree's ink leaves out
what scrolls inside it (that is clipped to the scrollport, inside the
container's own border box).

## Declarations

360 declarations, 270 public.

* `void paint_bg_images(^Painter p, i32 f, ^computed.ComputedStyle s)` — Paints the background image layers of fragment `f` (style `s`), over its…
* `void paint_canvas_images(^Painter p, i32 node, ^computed.ComputedStyle s, base.Rect area, base.Rect r)` — The canvas's image layers (the root's or the propagated body's): painted…
* `void paint_replaced(^Painter p, i32 f, ^computed.ComputedStyle s)` — Paints the image of replaced fragment `f` (an `<img>`) in its content box,…
* `bool is_replaced_frag(^Painter p, i32 f)` — Whether fragment `f` is a replaced element's box.
* `const i32 SIDE_TOP = 0` — The four sides, clockwise from the top.
* `const i32 SIDE_RIGHT = 1`
* `const i32 SIDE_BOTTOM = 2`
* `const i32 SIDE_LEFT = 3`
* `type Frame` — What a frame (border or outline) is drawn from: the outer rect, the four…
* `type SideGeom` — One side's geometry: outer start corner, unit vector along the side,…
* `SideGeom side_geom(^Frame fr, i32 side)`
* `base.Point side_point(^SideGeom g, f32 u, f32 depth)` — The point `u` along the side and `depth` px inwards.
* `void band(^Painter p, ^SideGeom g, f32 fa, f32 fb, f32 s, f32 e, base.Color c)` — The part of the side's trapezoid between depth fractions fa..fb (0 outer,…
* `void full_band(^Painter p, ^SideGeom g, f32 fa, f32 fb, base.Color c)` — The whole side band between depth fractions fa..fb.
* `base.Color dark(base.Color c)` — Chromium's Color::Dark().
* `base.Color shade(base.Color c, i32 side, bool inset)` — The colour of `side` drawn in 3D style inset (`inset` true) or outset.
* `f32 dash_length(f32 w)` — Dash length for a line `w` thick (Chromium: 3w for thin lines, 2w from 3px).
* `void paint_side(^Painter p, ^Frame fr, i32 side)` — Paints one side of frame `fr`.
* `void paint_dashes(^Painter p, ^SideGeom g, base.Color c)`
* `void paint_dots(^Painter p, ^Frame fr, ^SideGeom g, i32 side, base.Color c)`
* `void paint_frame(^Painter p, ^Frame fr)`
* `void border_frame(^Painter p, i32 f, ^computed.ComputedStyle s, ^Frame fr)` — Frame `fr` of fragment `f`'s border: its border box, widths, styles and…
* `void paint_borders(^Painter p, i32 f, ^computed.ComputedStyle s)` — The borders of fragment `f` (an inline piece has only the sides layout…
* `void paint_outline(^Painter p, i32 f)` — The outline of fragment `f` (UI 4 §5): a frame outline-width wide around…
* `i32 own_clip(^Painter p, i32 f)` — The clipping fragment whose clip applies to `f`'s own painting (and, via…
* `i32 inner_clip(^Painter p, i32 f)` — The clip that applies to the content of fragment `f`: f itself when it…
* `void sync_clip(^Painter p, i32 x)` — Brings the backend's clip stack to the chain of clipping fragment `x` (-1: none).
* `void unwind_clips(^Painter p)` — Pops every clip (down to the innermost transform's floor).
* `void begin_group(^Painter p, f32 opacity)` — Starts an opacity group (Color 4 §3.2 `opacity`: the element and its…
* `void end_group(^Painter p)`
* `i32 tree_control(^Painter p, i32 f)` — The styletree control (Tree.controls index) whose box fragment `f` is, or -1.
* `i32 island_of(^Painter p, i32 f)` — The island (Layout.controls index) of control fragment `f`, or -1.
* `bool paint_native_frame(^Painter p, i32 f, i32 tc)` — Draws the native frame of control `tc` (fragment `f`) when it has one and…
* `void paint_control(^Painter p, i32 f, i32 tc, ^computed.ComputedStyle s)` — Paints control `tc`'s native parts and its island (fragment `f`, style `s`).
* `void stroke_polyline2(^Painter p, base.Point a, base.Point b, base.Point c, f32 w, base.Color col)` — A two-segment stroke a→b→c of width `w`, mitred at b: two quads that share…
* `void paint_popup(^Painter p)` — The open select's popup (Layout.popup), on top of everything: its frame,…
* `void paint_focus_ring(^Painter p, i32 f, ^computed.ComputedStyle s)` — Chrome's focus ring for fragment `f`: a 2px ring in outline-color whose…
* `i32 rendered_legend(^Painter p, i32 f)` — The rendered legend's fragment among fieldset fragment `f`'s children, or -1.
* `f32 legend_top(^Painter p, i32 f, i32 lg)` — The painted top of fieldset `f` with rendered legend `lg`: its top border…
* `void paint_borders_with_gap(^Painter p, i32 f, ^computed.ComputedStyle s, i32 lg)` — The borders of fieldset `f` with a gap under rendered legend `lg`'s border box.
* `type EditSpan` — One selected piece of a text fragment: layout x from `x0` to `x1`.
* `type EditOverlay` — What a host paints over a layout: selection spans and the caret.
* `const base.Color TH_SELECTION_INACTIVE = base.Color(200.0 / 255.0, 200.0 / 255.0, 200.0 / 255.0, 1.0)` — The inactive selection's background (Chrome's light grey).
* `void register_overlay(^EditOverlay o)` — Paints `o` over the layout `o.layout` names whenever that layout is painted.
* `void unregister_overlay(^EditOverlay o)` — Stops painting `o`.
* `^EditOverlay overlay_for(^const layout.Layout l)` — The overlay registered for layout `l`, or nil.
* `void edit_overlay_begin(^const layout.Layout l)` — Before painting layout `l` (paint_placed_in): its overlay, if any.
* `void paint_selection_under(^Painter p, i32 ti)` — Selection backgrounds of text fragment `ti` (under its text).
* `void paint_selection_text(^Painter p, i32 ti)` — Text fragment `ti` drawn again in HighlightText inside its selected spans.
* `void paint_edit_caret(^Painter p)` — The caret, on top of the content (paint_placed_in calls it).
* `type Layer` — One layer: an element painted as a (real or pseudo) stacking context.
* `type Painter` — The painter's state for one `paint` call.
* `void paint(^layout.Layout l, ^computed.StyleStore ss, ^styletree.Tree t, ^backend.Backend b, base.Rect viewport_rect, bool caret_on = true)` — Paints a laid-out document through backend `b`: the canvas background…
* `computed.ComputedStyle style_at(^Painter p, i32 i)`
* `computed.ComputedStyle frag_style(^Painter p, i32 f)`
* `f32 maxf(f32 a, f32 b)`
* `f32 minf(f32 a, f32 b)`
* `f32 floorf(f32 x)`
* `base.Rect snap_box(^Painter p, base.Rect r)` — Box rect `r` (layout coordinates) with each edge on the nearest whole…
* `f32 roundf(f32 x)` — Rounds half away from zero (for positive x: half up).
* `bool frag_visible(^Painter p, i32 f)` — Whether fragment `f`'s subtree can draw in the culling area.
* `bool own_visible(^Painter p, i32 f)` — Whether fragment `f`'s own box decorations and outline can.
* `bool text_visible(^Painter p, i32 t)` — Whether text fragment `t` can.
* `bool line_visible(^Painter p, i32 li)` — Whether anything on line box `li` can.
* `bool is_atomic(^Painter p, i32 f)`
* `bool is_flex_item(^Painter p, i32 f)`
* `i32 frag_node(^Painter p, i32 f)` — The node of `f`, or of its nearest box ancestor with one (anonymous boxes).
* `base.Rect union_rect(base.Rect a, base.Rect b)`
* `void paint_layer(^Painter p, i32 li)` — Paints layer `li`:
* `ref []i32 child_layers(^Painter p, i32 li)` — The layers painted by real stacking context `li`, by stack level then tree order.
* `ref []i32 children_of(^Painter p, i32 f)` — The block-level children of `f`, in paint order: box tree order, except…
* `void walk_blocks(^Painter p, i32 f, i32 owner)` — Step 4: block-level descendants' backgrounds and borders.
* `void walk_inline(^Painter p, i32 f, i32 owner)` — Step 6: inline content of `f` and its block-level descendants.
* `void paint_lines(^Painter p, i32 f, i32 owner)` — The outside marker and line boxes of block container `f`: what `owner` owns.
* `void paint_atomic(^Painter p, i32 f, i32 owner)` — An inline-block or flex item, painted as if it created a stacking context…
* `void paint_box(^Painter p, i32 f)` — A fragment's own box decorations, in the order of CSS 2.1 Appendix E as…
* `i32 rounded_clip(^Painter p, i32 f)` — The nearest clipping fragment on `f`'s clip chain whose clip is its own…
* `f32 absf(f32 x)`
* `void paint_shadows(^Painter p, i32 f, ^computed.ComputedStyle s, Radii q, bool inset, bool propagated)` — Fragment `f`'s outer (`inset` false) or inset box-shadows, last listed…
* `void flush_outlines(^Painter p, i32 start)`
* `void paint_background(^Painter p, i32 f, ^computed.ComputedStyle s)` — background-color over the background painting area (Backgrounds 3 §3.7…
* `enum u8 CallKind` — What a recorded call was.
* `type Call` — One recorded drawing call. `r` is the rect (fill_rect, fill_ellipse,…
* `type RecorderText using text.TextSystem` — The text system to lay out with when painting into a Recorder.
* `i32 RecorderText.font(^self, []const []const char8 families, text.FontRequest req)`
* `text.FontMetrics RecorderText.metrics(^self, i32 font)`
* `bool RecorderText.has_small_caps(^self, i32 font)`
* `void RecorderText.shape(^self, i32 font, []const char8 s, text.ShapeOptions o, ^text.GlyphRun out)`
* `text.GlyphImage RecorderText.rasterize(^self, i32 font, u32 glyph, f32 scale, f32 subpixel_x)`
* `text.MaskGamma RecorderText.mask_gamma(^self)`
* `type Recorder using backend.Backend` — The recording backend.
* `void Recorder.fill_rect(^self, base.Rect r, base.Color c)`
* `void Recorder.fill_quad(^self, base.Point a, base.Point b, base.Point c, base.Point d, base.Color col)`
* `void Recorder.fill_ellipse(^self, base.Rect bounds, base.Color c)`
* `void Recorder.fill_mask(^self, base.Rect dst, masks.Mask m, base.Color c)`
* `void Recorder.draw_glyphs(^self, []text.PlacedGlyph glyphs, base.Point origin, base.Color c)`
* `void Recorder.draw_image(^self, base.Rect dst, images.Image img, base.Rect src, f32 opacity)`
* `void Recorder.push_clip(^self, base.Rect r)`
* `void Recorder.pop_clip(^self)`
* `void Recorder.push_layer(^self, f32 opacity)`
* `void Recorder.pop_layer(^self)`
* `bool Recorder.push_transform(^self, base.Affine m, base.Rect bounds, u64 key, i64 serial)` — Logged as "transform a b c d e f" (the linear part in hundredths,…
* `void Recorder.pop_transform(^self)`
* `i32 rnd(f32 v)` — `v` rounded to the nearest integer.
* `[]const char8 call_text(^Recorder r, i32 i)` — The text a DrawGlyphs call drew, as a view (valid until the recorder grows).
* `f32 call_glyph_x(^Recorder r, i32 i, i32 g)` — The x of glyph `g` of call `i`, relative to the call's origin.
* `(u32 cp, i32 len) decode_utf8([]const char8 s, i32 i)` — The code point starting at byte `i` of `s` and its length (1 for a stray byte).
* `void append_utf8(^ref []char8 out, u32 cp)` — Appends `cp` to `out` as UTF-8.
* `type CornerGeom` — One corner of a rounded frame.
* `CornerGeom corner_geom(^Frame fr, Radii q, i32 c)` — Corner `c` of frame `fr` with outer radii `q`.
* `base.Point corner_outer(^CornerGeom g, i32 c, f32 phi)`
* `base.Point corner_inner(^CornerGeom g, i32 c, f32 phi)`
* `const i32 RIBBON_MAX = 40` — The most pairs a ribbon holds.
* `type Ribbon` — One side of a rounded frame: (outer, inner) pairs and the cumulative length…
* `void side_ribbon(^Ribbon rb, [4]CornerGeom cg, i32 side)` — The ribbon of `side` (its start corner is corner `side`, its end corner the next).
* `base.Point ribbon_point(^Ribbon rb, f32 u, f32 f)` — The point at middle-line length `u` of the ribbon, depth fraction `f`.
* `void ribbon_band(^Painter p, ^Ribbon rb, f32 fa, f32 fb, f32 s, f32 e, base.Color c)` — The ribbon's band between depth fractions fa..fb, along lengths s..e…
* `void paint_rounded_side(^Painter p, ^Frame fr, [4]CornerGeom cg, i32 side)` — Paints one side of a rounded frame.
* `void paint_rounded_frame(^Painter p, ^Frame fr, Radii q)` — Paints frame `fr` with outer corner radii `q` (fitted to fr.r). One solid…
* `bool frame_uniform_solid(^Frame fr)` — Whether frame `fr` is four solid sides of one opaque colour (it can then be…
* `const i32 CORNER_TL = 0`
* `const i32 CORNER_TR = 1`
* `const i32 CORNER_BR = 2`
* `const i32 CORNER_BL = 3`
* `type Radii` — The four corners' radii in px, clockwise from the top-left: `rx` horizontal,…
* `Radii uniform_radii(f32 r)` — Every corner with radius `r` in both axes.
* `bool is_square(Radii q)` — Whether every corner is square.
* `f32 max_radius(Radii q)` — The largest radius of any corner.
* `Radii fit_radii(base.Rect r, Radii q)` — `q` fitted to `r` (Backgrounds 3 §5.5): negative radii become 0, a corner…
* `Radii inner_radii(Radii q, base.Edges w)` — The radii of the edge `w` inside an edge with radii `q` (§5.3: the padding…
* `Radii grow_radii(Radii q, f32 d)` — Every rounded corner grown by `d` (shrunk when negative, never below 0);…
* `Radii spread_radii(Radii q, f32 s)` — The radii of a shadow shape spread by `s` (Backgrounds 3 §7.1.1): r + s,…
* `(f32, f32, f32, f32) corner_frame(base.Rect r, i32 c)` — Corner `c` of `r`: the outer corner point (X, Y) and the inward directions.
* `base.Point arc_point(f32 X, f32 Y, f32 ux, f32 uy, f32 rx, f32 ry, i32 c, f32 phi)` — The point at parameter `phi` (0..π/2) on corner `c`'s arc: an ellipse…
* `i32 arc_segments(f32 r)` — How many chords an arc of radius up to `r` is drawn with.
* `const i32 POLY_MAX = 200` — The most vertices a Poly holds.
* `type Poly` — A convex polygon, clockwise on screen (y down).
* `void poly_add(^Poly p, base.Point q)`
* `void rrect_polygon(base.Rect r, Radii q, i32 seg, bool fixed, ^Poly out)` — Rounded rect `r` with radii `q` as a polygon in `out`: `seg` chords per…
* `bool rrect_contains(base.Rect r, Radii q, base.Point pt)` — Whether point `pt` is inside rounded rect `r` / `q` (edges included, with…
* `bool poly_inside(^Poly p, base.Rect r, Radii q)` — Whether every vertex of `p` is inside rounded rect `r` / `q` (then the…
* `void clip_convex(^Poly subject, ^Poly clip, ^Poly out)` — `subject` ∩ `clip` (both convex, clockwise on screen) into `out`
* `void fill_convex(^Painter p, ^Poly poly, base.Color c)` — Fills convex polygon `poly` (a fan of quads from its first vertex).
* `masks.RRect mask_rrect(base.Rect r, Radii q, base.Point origin)` — `r` / `q` as a mask shape, relative to `origin`.
* `void fill_rounded_rect(^Painter p, base.Rect r, Radii radii, base.Color c)` — Fills rect `r` with corner radii `radii` (fitted to `r` here) in colour…
* `void fill_rounded_rect_in(^Painter p, base.Rect r, Radii radii, base.Rect clip, Radii clip_radii, base.Color c)` — Fills rounded rect `r` / `radii` intersected with rounded rect `clip` /…
* `void fill_ring(^Painter p, base.Rect r, Radii radii, base.Edges w, base.Color c)` — Fills the ring between rounded rect `r` / `radii` (fitted here) and the…
* `void stroke_rounded_rect(^Painter p, base.Rect r, Radii radii, f32 width, base.Color c)` — Strokes the ring between rounded rect `r` / `radii` and the rect inset by…
* `f32 shadow_extent(f32 sigma)` — How far past its shape a shadow blurred with `sigma` is drawn (3σ: the…
* `void fill_shadow(^Painter p, base.Rect r, Radii radii, f32 blur, base.Color c, base.Rect cut, Radii cut_radii)` — An outer shadow: rounded rect `r` / `radii` (the shadow shape, already…
* `void fill_inset_shadow(^Painter p, base.Rect pad, Radii pad_radii, base.Rect hole, Radii hole_radii, f32 blur, base.Color c)` — An inset shadow: inside the padding box `pad` / `pad_radii`, everything…
* `Radii box_radii(^Painter p, i32 f, ^computed.ComputedStyle s)` — The used border radii of fragment `f` (style `s`): percentages resolved…
* `type Placement` — The scroll offsets of one paint (or hit test): see the file comment.
* `Placement new_placement(^layout.Layout l)` — A placement for layout `l` with every offset 0 and no scrollbar shown…
* `void invalidate(^Placement pl)` — Forgets the memoised translations (call after changing offsets).
* `base.Point offset_of(^Placement pl, i32 k)` — The scroll offset of scroller `k` (an index in `l.scrollers`; -1: the viewport).
* `base.Point box_offset(^Placement pl, i32 f)` — T(f): where fragment `f` is painted, relative to where layout put it.
* `base.Point content_offset(^Placement pl, i32 x)` — C(x): where the content of fragment `x` is painted (x = -1: the document).
* `base.Point text_offset(^Placement pl, i32 ti)` — The translation of a text fragment (its containing fragment's content).
* `type Shift using backend.Backend` — A Backend that forwards every call to `inner`, moved by (`dx`, `dy`) CSS px.
* `void Shift.fill_rect(^self, base.Rect r, base.Color c)`
* `void Shift.fill_quad(^self, base.Point a, base.Point b, base.Point c, base.Point d, base.Color col)`
* `void Shift.fill_ellipse(^self, base.Rect bounds, base.Color c)`
* `void Shift.fill_mask(^self, base.Rect dst, masks.Mask m, base.Color c)` — The mask's shapes are relative to `dst`: only `dst` moves.
* `void Shift.draw_glyphs(^self, []text.PlacedGlyph glyphs, base.Point origin, base.Color c)`
* `void Shift.draw_image(^self, base.Rect dst, images.Image img, base.Rect src, f32 opacity)`
* `void Shift.push_clip(^self, base.Rect r)`
* `void Shift.pop_clip(^self)`
* `void Shift.push_layer(^self, f32 opacity)`
* `void Shift.pop_layer(^self)`
* `bool Shift.push_transform(^self, base.Affine m, base.Rect bounds, u64 key, i64 serial)` — The matrix as seen by the inner backend, which receives every…
* `void Shift.pop_transform(^self)`
* `void paint_placed(^layout.Layout l, ^computed.StyleStore ss, ^styletree.Tree t, ^backend.Backend b, base.Rect viewport_rect, ^Placement pl, bool caret_on = true)` — Paints a laid-out document scrolled as `pl` says (see `paint`, which is…
* `void paint_placed_in(^layout.Layout l, ^computed.StyleStore ss, ^styletree.Tree t, ^backend.Backend b, base.Rect viewport_rect, ^Placement pl, bool caret_on, bool cull, base.Rect area, ^svg.Host svgs = nil, ^images.Store svg_store = nil)` — `paint_placed`, culled when `cull` (paint.dado "Culling"): only what can…
* `void set_shift(^Painter p, base.Point o)` — Sets the translation of the next drawing calls.
* `void enter_box(^Painter p, i32 f)` — Before drawing fragment `f` itself: its clip chain and its translation.
* `void enter_content(^Painter p, i32 f)` — Before drawing content of fragment `f` (its text, its marker): the clip…
* `void enter_clip(^Painter p, i32 c)` — Before pushing clipping fragment `c`'s clip rect: c's own translation.
* `const f32 BAR_THICKNESS = 6.0` — Thickness, inset from the scrollport's edges, minimum length (CSS px), opacity of the thumb.
* `const f32 BAR_INSET = 2.0`
* `const f32 BAR_MIN_LENGTH = 18.0`
* `const f32 BAR_ALPHA = 0.5`
* `base.Rect thumb_rect(base.Rect port, f32 off, f32 max, bool vertical)` — One overlay scrollbar thumb's rectangle (in layout coordinates of the…
* `void paint_overlay_scrollbar(^Painter p, base.Rect port, base.Size content, base.Point offset, f32 alpha)` — Draws overlay scrollbar thumbs for a scrolling area that is not a CSS…
* `void paint_svg(^Painter p, i32 f, ^computed.ComputedStyle s)` — Draws fragment `f`'s <svg> content (nothing for any other element, or…
* `const i32 TROLE_NONE = 0` — What a fragment is to its table.
* `const i32 TROLE_PART = 1` — A row, row group, column or column group: nothing of its own is drawn.
* `const i32 TROLE_CELL = 2`
* `const i32 TROLE_TABLE = 3`
* `i32 table_role(^Painter p, i32 f)` — Fragment `f`'s table role.
* `base.Rect table_grid_rect(^Painter p, i32 f)` — The rect of table fragment `f`'s grid (its border box less its captions).
* `(bool, bool) table_own_decorations(^Painter p, i32 f, i32 role)` — What a cell or table draws of its own box decorations: (background, borders).
* `void paint_part_backgrounds(^Painter p, i32 f, base.Rect r)` — The backgrounds of cell fragment `f`'s column group, column, row group…
* `void paint_table_after_blocks(^Painter p, i32 f)` — After table fragment `f`'s block descendants: its collapsed borders.
* `void paint_text(^Painter p, i32 ti, bool marker)` — Paints TextFragment `ti` with its decorations; `marker`: an outside list…
* `void draw_runs(^Painter p, i32 ti, base.Color c)` — Draws the glyphs of `ti`, with letter- and word-spacing added.
* `void place_glyphs(^Painter p, i32 ti)` — Fills p.placed with the glyphs of text `ti`, positioned relative to its origin.
* `void place_run(^Painter p, layout.TextFragment t, []const char8 all, []text.Glyph glyphs)` — Fills p.placed with the glyphs of text fragment `t`, whose bytes index…
* `void collect_decorations(^Painter p, i32 ti, bool marker)` — Fills p.decos with the decorating elements of text `ti`, innermost first.
* `void decorate(^Painter p, i32 ti, i32 e, u8 which)` — Draws `which` line of decorating element `e` across text `ti`, if `e` has it.
* `void deco_line(^Painter p, f32 x0, f32 x1, f32 top, f32 th, computed.DecorationStyle st, base.Color c)` — One decoration line from x0 to x1, its top at `top`, `th` thick.
* `const base.Color TH_ACCENT = base.Color(0.0, 117.0 / 255.0, 1.0, 1.0)`
* `const base.Color TH_FIELD = base.Color(1.0, 1.0, 1.0, 1.0)`
* `const base.Color TH_BORDER = base.Color(118.0 / 255.0, 118.0 / 255.0, 118.0 / 255.0, 1.0)`
* `const base.Color TH_BORDER_PRESSED = base.Color(141.0 / 255.0, 141.0 / 255.0, 141.0 / 255.0, 1.0)`
* `const base.Color TH_BUTTON = base.Color(239.0 / 255.0, 239.0 / 255.0, 239.0 / 255.0, 1.0)`
* `const base.Color TH_BUTTON_PRESSED = base.Color(245.0 / 255.0, 245.0 / 255.0, 245.0 / 255.0, 1.0)`
* `const base.Color TH_BUTTON_DISABLED = base.Color(238.0 / 255.0, 238.0 / 255.0, 238.0 / 255.0, 1.0)`
* `const base.Color TH_BUTTON_BORDER_DISABLED = base.Color(208.0 / 255.0, 208.0 / 255.0, 208.0 / 255.0, 1.0)`
* `const base.Color TH_FIELD_DISABLED = base.Color(248.0 / 255.0, 248.0 / 255.0, 248.0 / 255.0, 1.0)`
* `const base.Color TH_BORDER_DISABLED = base.Color(209.0 / 255.0, 209.0 / 255.0, 209.0 / 255.0, 1.0)`
* `const base.Color TH_SELECT_DISABLED = base.Color(250.0 / 255.0, 250.0 / 255.0, 250.0 / 255.0, 1.0)`
* `const base.Color TH_SELECT_BORDER_DISABLED = base.Color(223.0 / 255.0, 223.0 / 255.0, 223.0 / 255.0, 1.0)`
* `const base.Color TH_SPIN_FILL = base.Color(252.0 / 255.0, 252.0 / 255.0, 252.0 / 255.0, 1.0)`
* `const base.Color TH_SPIN_ARROW = base.Color(139.0 / 255.0, 139.0 / 255.0, 139.0 / 255.0, 1.0)`
* `const base.Color TH_SPIN_ARROW_PRESSED = base.Color(99.0 / 255.0, 99.0 / 255.0, 99.0 / 255.0, 1.0)`
* `const base.Color TH_TRACK = base.Color(239.0 / 255.0, 239.0 / 255.0, 239.0 / 255.0, 1.0)`
* `const base.Color TH_TRACK_PRESSED = base.Color(245.0 / 255.0, 245.0 / 255.0, 245.0 / 255.0, 1.0)`
* `const base.Color TH_TRACK_DISABLED = base.Color(250.0 / 255.0, 250.0 / 255.0, 250.0 / 255.0, 1.0)`
* `const base.Color TH_TRACK_BORDER_DISABLED = base.Color(210.0 / 255.0, 210.0 / 255.0, 210.0 / 255.0, 1.0)`
* `const base.Color TH_FILL_DISABLED = base.Color(203.0 / 255.0, 203.0 / 255.0, 203.0 / 255.0, 1.0)`
* `const base.Color TH_FILL_BORDER_DISABLED = base.Color(177.0 / 255.0, 177.0 / 255.0, 177.0 / 255.0, 1.0)`
* `const f32 TH_TRACK_BORDER_ALPHA = 0.5` — The track border: #767676 at this opacity over whatever fill is under it.
* `const base.Color TH_METER_BORDER = base.Color(203.0 / 255.0, 203.0 / 255.0, 203.0 / 255.0, 1.0)`
* `const base.Color TH_METER_OPTIMUM = base.Color(16.0 / 255.0, 124.0 / 255.0, 16.0 / 255.0, 1.0)`
* `const base.Color TH_METER_SUBOPTIMUM = base.Color(1.0, 185.0 / 255.0, 0.0, 1.0)`
* `const base.Color TH_METER_EVEN_LESS_GOOD = base.Color(216.0 / 255.0, 59.0 / 255.0, 1.0 / 255.0, 1.0)`
* `const base.Color TH_SELECTION = base.Color(51.0 / 255.0, 103.0 / 255.0, 209.0 / 255.0, 1.0)`
* `const base.Color TH_SELECTION_TEXT = base.Color(1.0, 1.0, 1.0, 1.0)`
* `const base.Color TH_ROW_SELECTED = base.Color(25.0 / 255.0, 103.0 / 255.0, 210.0 / 255.0, 1.0)`
* `const base.Color TH_ROW_SELECTED_INACTIVE = base.Color(206.0 / 255.0, 206.0 / 255.0, 206.0 / 255.0, 1.0)`
* `const base.Color TH_GRIP = base.Color(102.0 / 255.0, 102.0 / 255.0, 102.0 / 255.0, 1.0)`
* `const f32 TH_MARK_MIN_CONTRAST = 3.0` — A light accent (contrast with white under this) gets a dark check mark.
* `const base.Color TH_MARK_DARK = base.Color(16.0 / 255.0, 16.0 / 255.0, 16.0 / 255.0, 1.0)`
* `const f32 TH_PRESSED_MIX = 0.216` — Pressed accent: mixed toward white by this much.
* `const f32 TH_FRAME_BORDER = 1.0` — Frame: 1px border at the border-box edge, corner radius.
* `const f32 TH_FRAME_RADIUS = 2.0`
* `const f32 TH_CHECK_RADIUS = 2.0` — Checkbox (per 13px box, scaled with the box): radius; check mark path as…
* `const f32 TH_CHECK_STROKE = 0.16`
* `const f32 TH_DASH_INSET_X = 0.2`
* `const f32 TH_DASH_HEIGHT = 2.0 / 13.0`
* `const f32 TH_RADIO_EDGE_INSET = 0.15` — Radio: the border ring is drawn this much inside the box (Chrome's stroke…
* `const f32 TH_RADIO_DOT = 0.3`
* `const f32 TH_RANGE_TRACK = 8.0` — Range: track height and horizontal inset; thumb diameter.
* `const f32 TH_RANGE_TRACK_INSET = 1.0`
* `const f32 TH_THUMB = 16.0`
* `const f32 TH_BAR_TRACK = 0.5` — Progress/meter: the track is this fraction of the content height, centred.
* `const f32 TH_INDETERMINATE = 0.2` — Indeterminate progress: Chrome's first animation frame, a bar from the start.
* `const f32 TH_ARROW_RIGHT = 8.25` — Select chevron (the same at every font-size): centre from the padding…
* `const f32 TH_ARROW_TIP_DY = 1.34`
* `const f32 TH_ARROW_HALF = 3.85`
* `const f32 TH_ARROW_RISE = 4.15`
* `const f32 TH_ARROW_STROKE = 2.0`
* `const f32 TH_SPIN_TRI_W = 8.0` — Spin box triangles: base width and height.
* `const f32 TH_SPIN_TRI_H = 4.0`
* `const f32 TH_RING_WIDTH = 2.0` — Focus ring (`outline-style: auto`): stroke width; corner radius of the…
* `const f32 TH_RING_RADIUS = 2.0`
* `const f32 TH_RING_RADIUS_NATIVE = 3.0`
* `const f32 TH_GRIP_LONG = 7.0` — Resize grip: two 1px diagonals from the padding box's bottom-right corner.
* `const f32 TH_GRIP_SHORT = 3.0`
* `base.Color theme_accent(base.Color accent)` — The accent: `accent` itself, or the theme's when transparent.
* `base.Color pressed_accent(base.Color accent)` — The pressed shade of an accent colour.
* `base.Color track_border_over(base.Color under)` — `under` with the track border (#767676 at 50%) over it.
* `base.Color mark_color(base.Color accent)` — The check mark's colour on `accent`: white, or dark on a light accent.
* `base.Color theme_color(layout.PartKind part, u16 state, base.Color accent, bool fill)` — The theme colour of `part` in `state` (layout.ST_* bits) with `accent`
* `base.Color meter_color(u8 level)` — The meter's value colour for level `level` (0 optimum, 1 suboptimum, 2 even less good).
* `base.Affine device_matrix(^layout.Layout l, ^computed.StyleStore ss, i32 f, base.Point o)` — The matrix fragment `f`'s painting is mapped by on screen, given the…
* `base.Rect device_rect(^Placement pl, ^computed.StyleStore ss, i32 f, base.Rect r, bool self = true)` — Where rect `r` (layout coordinates, drawn with fragment `f`'s…
* `bool under_transform(^layout.Layout l, i32 f)` — Whether fragment `f` or a fragment on its containing-block chain is transformed.
* `(base.Point, bool) local_point(^Placement pl, ^computed.StyleStore ss, i32 f, base.Point pt)` — Screen point `pt` in the coordinates fragment `f`'s drawing calls are…
