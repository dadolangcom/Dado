<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/layout

package layout — the box tree, formatting contexts and fragments.

Input: a `styletree.Tree` (the cascade's styled tree) and its
`computed.StyleStore`. Output: a `Layout`, which holds the box tree it
generated and flat arrays of fragments that paint consumes.

# The box tree (CSS Display 3, CSS 2.1 §9.2)

`Layout.boxes` is index-linked like every Veneer tree. Each box has a
`BoxKind`: Block (block-level block containers, flex containers, anonymous
blocks), Inline (inline boxes), Atomic (inline-block / inline-flex: atomic
inline-level boxes), Text (a run of text: the text of an anonymous inline
box, styled by its parent) and Marker (an outside list marker, kept off the
child list: see `Box.marker`). Anonymous boxes have `node` -1 and a style
of their own (`computed.start_style` of their parent), added to the
StyleStore by layout.

# The fragment model (what paint reads)

After `layout_document` every rect is **absolute** (CSS px, origin at the
top-left of the initial containing block, y down, scroll position 0).

- `BoxFragment`: one per block-level box, per atomic inline, and one per
  *line* an inline box appears on (an inline box split across lines has one
  fragment per line; `FRAG_HAS_START` / `FRAG_HAS_END` say which pieces
  carry the start/end margin+border+padding: box-decoration-break: slice).
  `rect` is the border box; `margin`, `border`, `padding` are used values
  (for inline fragments the inline-axis edges are 0 on a side without
  FRAG_HAS_START/END; the block-axis padding and border are the box's, and
  the rect's height is the content area (font ascent + descent) plus them:
  CSS 2.1 §10.6.1). `clip` is the overflow clip rect when `FRAG_CLIPS`.
  Tree: `parent` is the fragment of the containing box (for content of an
  inline formatting context: the innermost inline box fragment on that line,
  or the block container's); block-level children are linked with
  `first_child` / `next_sibling` (in-flow ones in box tree order; an
  absolutely positioned or fixed box is linked into the fragment of the box
  it was generated in when its containing block has finished layout, so
  after its in-flow siblings; its `parent` is that fragment, or, when its
  containing block is an inline box, that box's first fragment: see
  positioned.dado). A block container with inline content has line boxes
  `lines[line_begin ..< line_begin + line_count]`.
- `LineFragment`: one line box. `rect` spans the containing block's content
  width; `baseline` is the absolute y of the root inline box's baseline.
  Its contents, in order (tree order = paint order for inline content,
  CSS 2.1 Appendix E step 7): `line_items[item_begin ..< item_begin + item_count]`,
  each naming a BoxFragment (inline box piece, atomic inline) or a TextFragment.
- `TextFragment`: one run of text of one font on one line: `text_begin`,
  `text_len` into `Layout.text` (after white-space processing,
  text-transform, small-caps, soft hyphens removed, a hyphen appended when
  the line broke at a soft hyphen, ellipsis-truncated), and its shaped
  glyphs `glyphs[glyph_begin ..< glyph_begin + glyph_count]` (the
  TextSystem's glyphs: font handles may be fallback faces; each glyph's
  `cluster` is a byte offset into `text` inside the fragment's range; soft
  hyphens have no glyph). `origin` is the left end of its baseline. To draw
  it, place the glyphs at their advances and, after the last glyph of each
  grapheme cluster, add `letter_spacing`, and after each word-separator
  character (U+0020, U+00A0, U+1361, U+10100, U+10101, U+1039F, U+1091F)
  add `word_spacing` (which includes text-align: justify's share). `width`
  is the run's advance including those spacings. `font` indexes
  `Layout.fonts` (handle + metrics: underline/strikeout offsets and
  thicknesses for decorations).
  `style` is the style the text is drawn with (colour, decorations of the
  inline box it is in; decorations propagated from ancestors are found by
  walking `parent` fragments / `Box.parent`).
- `MarkerFragment`: an outside list marker. `rect` is its box; its text is
  the TextFragment `text`. (An inside marker is an ordinary inline box with
  `BOX_MARKER` on the line.)

Text decorations, backgrounds (including propagation to the canvas from
the root / body: `Layout.root_node`, `Layout.body_node`) and outlines are
paint's.

## Declarations

744 declarations, 353 public.

* `type Strut` — A set of adjoining margins being collapsed (CSS 2.1 §8.3.1): the largest…
* `void strut_add(^Strut s, f32 m)` — Adds one margin to the set.
* `void strut_join(^Strut s, Strut o)` — Adds another set's margins to this one.
* `f32 strut_sum(Strut s)` — The collapsed margin: the largest positive plus the most negative.
* `Strut strut_of(f32 m)` — A set holding one margin.
* `type BlockResult` — What laying out a block-level box answers to its parent.
* `const u32 LB_SHRINK = 1` — layout_block options.
* `const u32 LB_ON_LINE = 2` — The box sits on a line: its fragment is not linked into the parent's block children.
* `const u32 LB_AUTO_HEIGHT = 4` — Lay the box out as if its `height` were auto (min/max-height still apply):
* `type Widths` — Margins of inline-axis sizes.
* `i32 reserve_frag(^Ctx c, i32 box, i32 parent, bool on_line)` — Creates the fragment of `box`, child of `parent` (linked as a block-level…
* `f32 resolve_width(^Ctx c, i32 box, computed.Size sz, f32 cbw, f32 bp, bool border_box, f32 avail)` — The content-box inline size `sz` asks for, or -1 for auto / none / a…
* `f32 fit_content(^Ctx c, i32 box, f32 avail)` — Sizing 3 §5.2: fit-content = min(max-content, max(min-content, available)).
* `f32 resolve_height(^Ctx c, computed.Size sz, f32 cbh, f32 bp, bool border_box)` — The content-box block size `sz` asks for, or -1 for auto / none / the…
* `computed.AlignKeyword justify_self_of(^Ctx c, i32 box)` — The used justify-self of a block-level box (Box Alignment 3 §6.1): its…
* `Widths block_widths(^Ctx c, i32 box, ^const computed.ComputedStyle s, f32 cbw, f32 bph, bool border_box, f32 forced, bool shrink)` — CSS 2.1 §10.3.3 for a block-level box in normal flow (§10.3.9 with…
* `(f32 dx, f32 dy) inline_relative_offset(^Ctx c, i32 style, f32 cbw)` — The relative offset of an inline box's style (for line content).
* `void place(^Ctx c, BlockResult r, f32 x, f32 y)` — Puts a laid-out block-level box's border box at (x, y) relative to its…
* `type FlowResult` — What laying out a container's in-flow content answers.
* `BlockResult layout_block(^Ctx c, i32 box, f32 cbw, f32 cbh, i32 parent, f32 forced_cw, u32 opts, f32 forced_ch = -1.0)` — Lays out block-level box `box` in a containing block of content width…
* `FlowResult layout_block_children(^Ctx c, i32 box, i32 frag, f32 cw, f32 cbh, f32 ox, f32 oy, bool can_top, f32 mt)` — Lays out the block-level children of `box` (content width `cw`, height…
* `void layout_marker(^Ctx c, i32 box, i32 frag, f32 first_baseline, f32 ox, f32 oy)` — Lists 3 §3.1: an outside marker sits in the list item's start margin, its…
* `bool collapsible_ws_only(^Ctx c, i32 node)` — Whether `node`'s text is all collapsible white space under its style (so a…
* `i32 new_box(^Ctx c, BoxKind kind, u32 flags, i32 node, i32 style, i32 parent)` — Appends a box as the last child of `parent` (unlinked when parent is -1); answers it.
* `i32 anon_style(^Ctx c, i32 parent_style)` — A new style for an anonymous box inside a box styled `parent_style`:
* `void generate_boxes(^Ctx c)` — Generates the box tree (Layout.boxes) from the styled tree.
* `i32 gen_block_level(^Ctx c, i32 node, i32 parent, u32 extra)` — The principal box of block-level element `node` (or a blockified one),…
* `u32 element_flags(^Ctx c, i32 node, ^const computed.ComputedStyle s)` — Flags every principal box of `node` gets from its style.
* `void gen_contents(^Ctx c, i32 b, i32 node)` — Generates the children of box `b` (a block container, flex container or…
* `void gen_outside_marker(^Ctx c, i32 b, i32 node, ^const computed.ComputedStyle s)` — Lists 3 §3: an outside ::marker becomes a Marker box beside the list item.
* `bool has_block_level(^Ctx c, i32 node)` — Whether `node` has block-level in-flow content among its children…
* `void gen_block_children(^Ctx c, i32 b, i32 node)` — A block container's children: inline runs and block-level boxes.
* `void gen_block_children_run(^Ctx c, i32 b, i32 first, i32 stop)` — The children of block container `b` from the sibling run `first ..< stop`
* `void gen_flex_children(^Ctx c, i32 b, i32 node)` — Flexbox 1 §4: every in-flow child is a flex item (blockified); each…
* `type TextSource` — Where a text fragment's text came from: the styletree Text node (-1 for…
* `ref []TextSource text_sources(^const Layout l, ^const styletree.Tree t)` — Per TextFragment, the text it shows (see the file comment). Allocated in…
* `i32 raw_offset_at(^const Layout l, ^const styletree.Tree t, TextSource s, i32 ti, i32 k)` — The raw offset (into the source node's text) of byte `k` of fragment…
* `i32 fragment_offset_of(^const Layout l, ^const styletree.Tree t, TextSource s, i32 ti, i32 raw_off)` — The processed byte offset in fragment `ti` that raw offset `raw_off` of…
* `f32 text_x_at(^const Layout l, i32 ti, i32 k)` — The advance from fragment `ti`'s origin to byte `k` of its text: the…
* `i32 offset_in_fragment(^const Layout l, i32 ti, f32 x)` — The byte offset in fragment `ti` of the character boundary nearest to…
* `base.Rect caret_in_fragment(^const Layout l, i32 ti, i32 k)` — The caret before byte `k` of fragment `ti`: 1 px wide, the font's…
* `base.Rect span_in_fragment(^const Layout l, i32 ti, i32 a, i32 b)` — The highlight of bytes `a ..< b` of fragment `ti` (its content area tall).
* `i32 node_of_fragment(^const Layout l, i32 f)` — The styletree node of fragment `f` or its nearest box ancestor with one.
* `bool same_layout(^const Layout a, ^const Layout b, bool styles, ^ref []char8 why)` — Describes the first difference between `a` and `b` into `why` and answers…
* `const f32 INTRINSIC_EPSILON = 0.015625` — Within this, two intrinsic widths are the same (text measurement noise).
* `bool near_width(f32 a, f32 b)`
* `(bool, bool) intrinsic_readers(^Ctx c, i32 b)` — Whether box `b`'s parent's layout reads b's (min-content, max-content).
* `bool intrinsic_unread(^Ctx c, ^const Layout old, i32 x)` — Whether nobody reads the intrinsic widths of `x` and of its ancestors…
* `bool baseline_unread(^Ctx c, i32 x)` — Whether nobody reads `x`'s baselines, nor those of the ancestors they…
* `bool same_but_baselines(BlockResult a, BlockResult b)` — `same_result` but for the baselines.
* `bool trial_heights_ok(^Ctx c, ^const Layout old, i32 x)` — Whether nobody reads the trial heights of `x` and of the ancestors whose…
* `bool same_but_height(BlockResult a, BlockResult b)` — `same_result` but for the height and the baselines.
* `const u32 BOX_CONTROL = 131072` — A control's box (Atomic or Block) carries this flag; `Box.control` is its Tree.controls index.
* `const u32 BOX_RENDERED_LEGEND = 262144` — The rendered legend of a fieldset (HTML §15.3.12): laid out on the fieldset's top border.
* `const u32 BOX_HAS_LEGEND = 524288` — A block box (a fieldset) with a rendered legend child.
* `const f32 SPIN_WIDTH = 15.0` — Chrome's native metrics (Linux, Chrome 158; see the package comment).
* `const f32 TEXTAREA_SCROLLBAR = 15.0` — What Chrome adds to a textarea's intrinsic width for its (classic) scrollbar.
* `const f32 MENU_PAD_START = 4.0` — A drop-down select's internal padding: inline start, inline end (the arrow area), block.
* `const f32 MENU_PAD_END = 16.0`
* `const f32 MENU_PAD_BLOCK = 1.0`
* `const f32 CHECK_SIZE = 13.0` — Checkbox and radio size.
* `const f32 RANGE_WIDTH = 129.0` — Range: default track length and height; thumb size; track thickness.
* `const f32 RANGE_HEIGHT = 16.0`
* `const f32 THUMB_SIZE = 16.0`
* `const f32 TRACK_THICKNESS = 8.0`
* `const i32 POPUP_MAX_ROWS = 20` — The most rows a drop-down popup shows before it scrolls.
* `const f32 RESIZE_GRIP = 13.0` — The textarea resize grip (bottom-right corner of the padding box).
* `const u16 ST_CHECKED = 1` — Dynamic facts of one control at layout time (from the ControlSource).
* `const u16 ST_INDETERMINATE = 2`
* `const u16 ST_FOCUSED = 4`
* `const u16 ST_OPEN = 8`
* `const u16 ST_HOVER = 16`
* `const u16 ST_ACTIVE = 32`
* `const u16 ST_DISABLED = 64`
* `const u16 ST_READONLY = 128`
* `const u16 ST_SPIN_UP = 256` — Up half hovered/pressed (with ST_ACTIVE: pressed).
* `const u16 ST_SPIN_DOWN = 512`
* `const u16 ST_THUMB = 1024` — Range thumb hovered/dragged.
* `type ControlState`
* `trait ControlSource` — Supplies ControlState for the element `dom` (a lexbor node) of control `c`.
* `type NoControlSource using ControlSource` — A ControlSource that supplies nothing (every control shows its defaults).
* `void NoControlSource.control_state(^self, lexbor.Node dom, styletree.ControlKind kind, ^ControlState out)`
* `type ControlSourceRef` — How a ControlSource is passed to layout: a pointer to this record, so the…
* `enum u8 PartKind` — What paint draws natively, one per part.
* `type Part` — One native part. Rects (absolute):
* `type ControlLayout` — One control's laid-out inside (an island: not in Layout.texts/lines).
* `bool is_control_node(^Ctx c, i32 node)` — Whether styletree node `node` generates a control box: it has a Control of a kind other than None.
* `bool is_rendered_legend_node(^Ctx c, i32 node)` — Whether styletree node `node` is a rendered legend (CTRL_RENDERED_LEGEND on its Control).
* `bool mark_control(^Ctx c, i32 b, i32 node)` — Makes box `b` the control box of `node`; answers whether its children are…
* `bool control_has_flow(^Ctx c, i32 box)` — Whether control box `box` lays its children out as flow content…
* `bool is_island_box(^Ctx c, i32 box)` — Whether `box` is a control box whose inside is an island (no child boxes).
* `f32 control_content_width(^Ctx c, i32 box)` — The content-box inline size of island control box `box` (min-content = max-content).
* `f32 control_content_height(^Ctx c, i32 box)` — The content-box block size of island control box `box`.
* `FlowResult control_flow(^Ctx c, i32 box)` — The in-flow "content" of an island control box: its intrinsic block size.
* `(f32 first, f32 last) control_baselines(^Ctx c, i32 box, f32 fb, f32 used, f32 bb_h, f32 oy)` — The first and last baselines of control box `box` (relative to its border…
* `f32 layout_rendered_legend(^Ctx c, i32 box, i32 frag, f32 cw, f32 cbh, base.Edges bd, base.Edges pd)` — Lays out the rendered legend of fieldset box `box` (fragment `frag`,…
* `i32 rendered_legend_of(^const Layout l, i32 frag)` — The rendered legend fragment of fieldset fragment `frag`, or -1 (for paint's border gap).
* `f32 fieldset_border_offset(^const Layout l, i32 frag)` — Where fieldset fragment `frag`'s top border is drawn, as an offset below…
* `void build_controls(^Ctx c, ^ControlSourceRef src, ^const Layout old = nil, []i32 carry = nil)` — Builds the islands of every control box and the open popup (layout_document, after `absolutize`).
* `bool relayout_control(^Layout l, ^styletree.Tree t, ^computed.StyleStore ss, ^text.TextSystem ts, i32 ci, ^ControlSourceRef src)` — Rebuilds control `ci`'s island in its existing box (`ci` indexes…
* `void release_controls(^Layout l)` — Frees every island's heap storage (call before dropping or re-laying a Layout).
* `i32 control_of_node(^const Layout l, i32 node)` — The island of the control generated by styletree node `node`, or -1.
* `i32 offset_at(^const Layout l, i32 ci, base.Point pt)` — Display-text offset nearest to `pt` (absolute document coordinates, in…
* `base.Rect caret_rect(^const Layout l, i32 ci, i32 off)` — Caret rect for display offset `off` in island `ci` (absolute).
* `(i32 begin, i32 end) line_bounds(^const Layout l, i32 ci, i32 off)` — Start/end display offsets of the visual line holding `off`.
* `i32 page_lines(^const Layout l, i32 ci)` — How many lines a page moves in island `ci` (PageUp/PageDown in a…
* `i32 offset_vertical(^const Layout l, i32 ci, i32 off, f32 goal_x, i32 dir)` — The offset on the line `dir` lines from the one holding `off` (-1 up, +1…
* `i32 row_at(^const Layout l, i32 ci, base.Point pt)` — The row (option index) at `pt` in a list box or the popup, -1.
* `(PartKind, base.Rect) part_at(^const Layout l, i32 ci, base.Point pt)` — The native part at `pt` in island `ci` (Frame when none in particular), and its rect.
* `f32 range_position_at(^const Layout l, i32 ci, f32 x)` — Range: the position 0..1 for x `x` (the thumb's centre travels the content box less a thumb).
* `base.Point scroll_to_show(^const Layout l, i32 ci, i32 off)` — The scroll offset that keeps display offset `off` visible in island `ci`
* `type Ctx` — The layout state of one document: inputs, the output being built, caches.
* `computed.ComputedStyle st(^Ctx c, i32 i)` — The ComputedStyle at `i`.
* `f32 lp(^Ctx c, computed.LengthPercentage v, f32 basis)` — The used px of `lp` against `basis`; an indefinite basis (< 0) makes a percentage 0.
* `f32 margin(^Ctx c, computed.LpAuto m, f32 cbw)` — A margin's used value against the containing block width (auto → 0).
* `f32 pad(^Ctx c, computed.LengthPercentage v, f32 cbw)` — Padding (never negative) against the containing block width.
* `base.Edges padding_of(^Ctx c, i32 style, f32 cbw)` — Used paddings of `style` against containing block width `cbw` (-1: percentages are 0).
* `base.Edges border_of(^Ctx c, i32 style)` — Used border widths of `style`.
* `base.Edges margin_of(^Ctx c, i32 style, f32 cbw)` — Margins with `auto` as 0.
* `void not_implemented(^Ctx c, []const char8 what)` — Reports an IMP0001 note (in the subset, not implemented yet).
* `i32 font_for(^Ctx c, i32 style, bool small)` — The font of `style` (Layout.fonts index); `small` asks for the…
* `text.FontMetrics metrics(^Ctx c, i32 font)` — The metrics of Layout.fonts entry `font`.
* `f32 advance(^Ctx c, i32 font, []const char8 s, text.ShapeOptions o)` — The advance of `s` shaped in Layout.fonts entry `font` (no spacing).
* `void shape_range(^Ctx c, i32 font, i32 begin, i32 end, text.ShapeOptions o, ^ref []text.Glyph dst)` — Shapes paragraph text `begin..<end` (Layout.text) in Layout.fonts entry…
* `void shape_run(^Ctx c, i32 h, []const char8 s, text.ShapeOptions o)` — Shapes `s` in TextSystem handle `h` into `c.run`, through the shaped-run…
* `f32 line_height(^Ctx c, i32 style)` — The used line-height of `style` (CSS 2.1 §10.8.1; normal = ascent + descent + line gap).
* `f32 half_leading(f32 lh, text.FontMetrics m)` — The half-leading above a line's content area (CSS 2.1 §10.8.1), floored…
* `const f32 SMALL_CAPS_SCALE = 0.7` — The size factor of synthesised small capitals (Fonts 4 §2.6 leaves it to…
* `[]const char8 generic_name(computed.GenericFamily g)` — The family name a generic family is asked for with (text.FontRequest's family list).
* `f32 maxf(f32 a, f32 b)` — The larger of two.
* `f32 minf(f32 a, f32 b)` — The smaller of two.
* `Layout layout_document(^styletree.Tree t, ^computed.StyleStore ss, ^text.TextSystem ts, base.Size viewport, ^diag.List diags, ^ControlSourceRef src = nil, ^textcache.Cache cache = nil)` — Lays out a styled document in a viewport of size `viewport` (the initial…
* `void propagate_overflow(^Ctx c)` — Overflow 3 §3.3: the root's overflow goes to the viewport; when it is…
* `void absolutize(^Ctx c)` — Makes every rect absolute (fragments are created after the fragment their…
* `const i32 MAX_CLIMB_EXPLAIN = 64` — How far a climb goes while explaining.
* `type ExplainStep` — One box a climb considered.
* `void explain_enable(bool on)` — Turns the explanation on or off (and clears it).
* `bool explain_enabled()`
* `[]ExplainStep explain_steps()` — The steps recorded since the last `explain_clear`.
* `void explain_clear()`
* `type Measured` — A trial layout's answer, cached per box in `Ctx.measured`.
* `Measured measure(^Ctx c, i32 box, f32 cbw, f32 cbh, i32 parent, f32 fcw, f32 fch, u32 opts)` — Lays `box` out as a trial (undone at once with frag_mark / frag_reset)
* `FlowResult layout_flex(^Ctx c, i32 box, i32 frag, f32 cw, f32 cbh, f32 ox, f32 oy, f32 min_h = 0.0, f32 max_h = 33554428.0)` — STUB replaced: Flexbox 1 §9. Lays out the items of flex container `box`
* `(f32 x, f32 y) flex_static_position(^Ctx c, i32 box, i32 child, f32 outer_w, f32 outer_h, f32 cw, f32 ch)` — Flexbox 1 §4.1: the static position of absolutely positioned child…
* `f32 flex_intrinsic(^Ctx c, i32 box, bool min)` — STUB replaced: the min-content (`min`) or max-content inline size of flex…
* `const f32 GINF = 1.0e30` — Infinity for growth limits (an f32 well past any layout size).
* `const i32 GRID_MAX_LINE = 10000` — Lines further than this from the explicit grid are clamped (Blink's limit…
* `type GridName` — A line name of a grid container's explicit grid (from its templates): the…
* `type GridSave` — What a grid container's layout left for its absolutely positioned…
* `type GTrack` — One track during layout: its sizing functions (Lp resolved to px; a…
* `type GItem` — One grid item during layout.
* `type GState` — The state of laying out (or measuring) one grid container.
* `^ref []GTrack tracks_of(^GState g, i32 axis)` — The tracks of `axis`.
* `f32 span_base(^GState g, i32 axis, i32 a, i32 b)` — The size of the tracks [a, b) of `axis` plus the gutters between them,…
* `bool automin_applies(^Ctx c, ^GState g, i32 i, i32 axis)` — Whether the automatic minimum size of §6.6 applies to item `i` in `axis`:
* `FlowResult layout_grid(^Ctx c, i32 box, i32 frag, f32 cw, f32 cbh, f32 ox, f32 oy, f32 min_h = 0.0, f32 max_h = 33554428.0)` — Lays out the items of grid container `box` (content width `cw`, definite…
* `base.Rect grid_area_cb(^Ctx c, i32 grid, i32 child, base.Rect pad)` — Grid 1 §9.1: the containing block of absolutely positioned child `child`
* `f32 grid_intrinsic(^Ctx c, i32 box, bool min)` — The min-content (`min`) or max-content inline size of grid container…
* `const i32 GMODE_LAYOUT = 0` — Sizing for layout, or under a min-content / max-content constraint (the…
* `const i32 GMODE_MIN = 1`
* `const i32 GMODE_MAX = 2`
* `type GJob` — One run of the algorithm: the axis, the mode, the available space (the…
* `void size_tracks(^Ctx c, ^GState g, ^GJob j)` — The whole track sizing algorithm for one axis (§11.3): the tracks' base…
* `base.Rect ink_union(base.Rect a, base.Rect b)` — The union of two rects, an empty one counting as nothing.
* `bool ink_meets(base.Rect r, base.Rect area)` — Whether `r` (ink: empty = none) can draw inside `area`.
* `base.Rect own_ink(^const Layout l, ^const computed.StyleStore ss, i32 f)` — What paint may draw for BoxFragment `f` itself: its border box, its…
* `base.Rect text_ink_of(^const Layout l, i32 t)` — The ink of text fragment `t` (see the file comment).
* `void compute_ink(^Layout l, ^const computed.StyleStore ss)` — Fills `l.ink`, `l.line_ink` and `l.text_ink` (in the current allocator).
* `enum u8 ItemKind` — What an item is.
* `type Item` — One item of a paragraph.
* `enum u8 PieceKind` — What a piece is.
* `const u8 BRK_NONE = 0` — No break after a piece.
* `const u8 BRK_ALLOWED = 1` — A soft wrap opportunity after a piece.
* `const u8 BRK_FORCED = 2` — A forced line break after a piece.
* `type Piece` — A piece: the unit of line breaking.
* `type Ifc` — One inline formatting context's prepared content.
* `bool ws_collapses(computed.WhiteSpace ws)` — Whether white-space `ws` collapses spaces and tabs.
* `bool ws_keeps_newlines(computed.WhiteSpace ws)` — Whether white-space `ws` keeps segment breaks.
* `bool ws_wraps(computed.WhiteSpace ws)` — Whether white-space `ws` allows soft wrapping.
* `f32 letter_spacing_of(^Ctx c, i32 style)` — The used letter-spacing of `style` in px.
* `f32 word_spacing_of(^Ctx c, i32 style)` — The used word-spacing of `style` in px.
* `i32 ifc_for(^Ctx c, i32 box)` — The prepared inline content of block container `box` (built on first use).
* `Item shaped_item(^Ctx c, i32 box, i32 style, i32 begin, i32 end, i32 font, bool small, bool smcp)` — A Text item over Layout.text `begin..<end`, shaped (no glyphs when `font` < 0).
* `text.ShapeOptions shape_options(^Ctx c, i32 style, bool smcp)` — How text in `style` is shaped: true small caps when `smcp`, and no optional…
* `text.ShapeOptions item_options(^Ctx c, Item it)` — The shape options item `it` was shaped with.
* `const []const char8 OBJ_CHAR = "\xEF\xBF\xBC"` — U+FFFC in UTF-8.
* `const []const char8 ZWSP_TEXT = "\xE2\x80\x8B"` — U+200B ZERO WIDTH SPACE in UTF-8: the text of a <wbr>.
* `bool is_wbr_item(^Ctx c, Item it)` — Whether item `it` is the break opportunity of a <wbr> (no width, never drawn).
* `unicode.BreakOptions break_options(^Ctx c, i32 style)` — unicode.BreakOptions for a style's word-break and line-break.
* `i32 first_glyph_at(^Ctx c, Item it, i32 at)` — The first glyph of item `it` whose cluster is at or after byte `at`
* `bool shy_at(^Ctx c, i32 at)` — Whether a soft hyphen (U+00AD) starts at byte `at` of Layout.text.
* `f32 glyph_width(^Ctx c, Item it, i32 begin, i32 end)` — The advance of the glyphs of item `it` whose cluster starts in…
* `f32 measure_text(^Ctx c, Item it, i32 begin, i32 end)` — Measures text `begin..<end` of item `it`: the shaped advance with soft…
* `bool strings_has_shy([]const char8 s)` — Whether `s` holds U+00AD.
* `ref []char8 strip_shy([]const char8 s)` — `s` without U+00AD. Caller owns.
* `i32 count_separators([]const char8 s)` — How many word-separator characters `s` holds.
* `type InlineResult` — What laying out an inline formatting context answers.
* `const []const char8 HYPHEN_TEXT = "-"` — The hyphen shown at a soft hyphen break (Text 3 §5.4): U+002D, which every font has.
* `InlineResult layout_inline(^Ctx c, i32 box, i32 frag, f32 cw, f32 ox, f32 oy)` — Lays out the inline content of block container `box` in content width…
* `const []const char8 ELLIPSIS_TEXT = "\xE2\x80\xA6"` — U+2026 HORIZONTAL ELLIPSIS.
* `f32 leading_ascent(f32 lh, text.FontMetrics m)` — A' (CSS 2.1 §10.8.1): the ascent plus the half-leading above the content…
* `void emit_glyphs(^Ctx c, Item it, i32 begin, i32 end, i32 dst_begin)` — Copies the glyphs of item `it` whose cluster starts in `begin..<end` to…
* `f32 min_content(^Ctx c, i32 box)` — The min-content inline size of `box`'s content box.
* `f32 max_content(^Ctx c, i32 box)` — The max-content inline size of `box`'s content box.
* `f32 contribution(^Ctx c, i32 box, bool min)` — `box`'s outer min-content (`min`) or max-content contribution: its…
* `enum u8 BoxKind` — What a box is.
* `const u32 BOX_ANON = 1` — Box flags.
* `const u32 BOX_BFC_ROOT = 2` — Establishes an independent formatting context (BFC root or flex container).
* `const u32 BOX_INLINE_CONTENT = 4` — A block container whose children are all inline-level: it holds an inline formatting context.
* `const u32 BOX_FLEX = 8` — A flex container (its children are flex items).
* `const u32 BOX_FLEX_ITEM = 16` — A flex item.
* `const u32 BOX_OUT_OF_FLOW = 32` — Absolutely positioned (absolute or fixed): out of flow.
* `const u32 BOX_LIST_ITEM = 64` — A list item (display: list-item).
* `const u32 BOX_NO_START = 128` — A piece of an inline box split around a block (CSS 2.1 §9.2.1.1) that has no start edge.
* `const u32 BOX_NO_END = 256` — A piece of a split inline box that has no end edge.
* `const u32 BOX_ROOT = 512` — The root element's box.
* `const u32 BOX_CLIP_X = 1024` — overflow-x is not visible: content is clipped horizontally.
* `const u32 BOX_CLIP_Y = 2048` — overflow-y is not visible: content is clipped vertically.
* `const u32 BOX_SCROLL = 4096` — A scroll container (overflow hidden/scroll/auto on some axis).
* `const u32 BOX_MARKER = 8192` — The box of a ::marker (an inside marker inline box, or an outside Marker box).
* `const u32 BOX_BODY = 16384` — The body element's box.
* `const u32 BOX_LINE_BREAK = 32768` — A Text box that is the forced line break of an HTML `<br>` (HTML §15.3.4…
* `const u32 BOX_WBR = 65536` — A Text box that is the soft wrap opportunity of an HTML `<wbr>` (HTML…
* `const u32 BOX_GRID = 16777216` — A grid container (its children are grid items; grid.dado).
* `const u32 BOX_GRID_ITEM = 33554432` — A grid item.
* `type Box` — One box of the box tree.
* `const u16 FRAG_HAS_START = 1` — Fragment flags. An inline box piece that carries the box's start (left) edges.
* `const u16 FRAG_HAS_END = 2` — An inline box piece that carries the box's end (right) edges.
* `const u16 FRAG_CLIPS = 4` — The fragment clips its content to `clip` (overflow other than visible).
* `const u16 FRAG_POSITIONED = 8` — position is not static.
* `const u16 FRAG_STACKING_CONTEXT = 16` — It establishes a stacking context (CSS 2.1 §9.9.1, Position 3, Color 4 opacity).
* `const u16 FRAG_OPACITY = 32` — opacity < 1: paint composites it through push_layer.
* `const u16 FRAG_SCROLL = 64` — A scroll container (at scroll position 0, overlay scrollbars).
* `const u16 FRAG_ON_LINE = 128` — Generated for an inline-level box on a line (inline box piece or atomic inline).
* `type BoxFragment` — A box fragment: see the package comment.
* `type LineFragment` — A line box.
* `enum u8 LineItemKind` — What a line item names.
* `type LineItem` — One item on a line, in tree (paint) order.
* `type TextFragment` — A run of text: see the package comment.
* `type MarkerFragment` — An outside list marker.
* `type FontInfo` — A font layout used: the TextSystem handle and its metrics.
* `const f32 NO_BASELINE = -1.0e30` — No baseline.
* `type Layout` — The result of laying out a document.
* `[]const char8 fragment_text(^const Layout l, i32 text_fragment)` — The text of a TextFragment, as a view into `l.text`.
* `i32 fragment_of_node(^const Layout l, i32 node)` — The first BoxFragment generated for styletree node `node`, or -1.
* `ref []i32 fragments_of_node(^const Layout l, i32 node)` — Every BoxFragment of `node`, in order (an inline box split over lines has several). Caller owns.
* `bool is_word_separator(i32 cp)` — Whether `cp` is a word-separator character (CSS Text 3 §7.1): where…
* `enum u8 StaticKind` — How a static-position rectangle was found (Position 3 §3.5.2).
* `type Pending` — An absolutely positioned or fixed box waiting for its containing block.
* `void defer_positioned(^Ctx c, i32 box, i32 parent, StaticKind kind, base.Rect rect, i32 flex_box)` — Records out-of-flow box `box`, generated in fragment `parent`, with its…
* `i32 box_of_node(^Ctx c, i32 node)` — The first box of styletree node `node`, or -1.
* `void flush_positioned(^Ctx c, i32 box, i32 frag)` — Lays out the out-of-flow boxes whose containing block box `box` (with…
* `(f32 x, f32 y) rel_origin(^Ctx c, i32 f, i32 ref)` — The offset of fragment `f`'s border box from fragment `ref`'s (`ref` must…
* `const u16 NODE_ORIG_BLOCK = 0x4000` — style's `FLAG_ORIG_BLOCK` (style/model.dado), mirrored here because layout…
* `bool originally_block(^Ctx c, i32 box)` — Whether out-of-flow box `box`'s element was block-level before it was…
* `void apply_sticky(^Ctx c)` — Offsets every sticky box: run after all layout, before `absolutize`
* `const u32 BOX_REPLACED = 1048576` — A replaced element's box (an `<img>` with an image to show).
* `const u32 BOX_BROKEN_ICON = 2097152` — The broken-image icon box at the start of an unavailable `<img>`'s alt…
* `const f32 BROKEN_ICON_SIZE = 16.0` — Size of the broken-image icon, CSS px.
* `void gen_broken_icon(^Ctx c, i32 node, i32 ib)` — Adds the broken-image icon box as the first child of inline box `ib` of…
* `bool is_replaced_node(^Ctx c, i32 node)` — Whether styletree node `node` generates a replaced box.
* `(f32 w, f32 h, f32 ratio) natural_of(^Ctx c, i32 box)` — The natural size (w, h: -1 when it has none) and the preferred aspect…
* `f32 ratio_of(^Ctx c, i32 box)` — The preferred aspect ratio of box `box` (0: none): a replaced box's…
* `f32 ratio_width(^Ctx c, i32 box, f32 cbh)` — The content width of an auto-width box `box` sized by its ratio from a…
* `f32 replaced_auto_width(^Ctx c, i32 box)` — A replaced box's content width when its width is auto (CSS 2.1…
* `f32 ratio_height(^Ctx c, i32 box, f32 cw, f32 bph, f32 bpv)` — The content height an auto-height box `box` of content width `cw` gets…
* `const u8 CHANGE_NONE = 0` — Change levels (see the file comment).
* `const u8 CHANGE_PAINT = 1`
* `const u8 CHANGE_LAYOUT = 2`
* `const u8 CHANGE_BOX_TREE = 3`
* `const i32 MAX_CLIMB = 6` — Boxes climbed upwards from one change before laying everything out…
* `type CallRecord` — One `layout_block` call of a pass: its inputs, its answer, and what it…
* `enum i32 ReuseMode` — What `update_layout` did.
* `type ReuseStats` — Inputs and outcome of `update_layout`.
* `void record_call(^Ctx c, i32 box, f32 cbw, f32 cbh, f32 fcw, f32 fch, u32 opts, i32 marker_in, BlockResult r, FragMark m0, i32 bytes0, i32 seq0)` — Records a layout_block call (block.dado). A trial call with the inputs…
* `^const computed.ComputedStyle store_mark(^const computed.StyleStore ss)` — Where `ss`'s styles are stored now (nil when empty): with the length, how…
* `bool same_store(^const Layout l, ^const computed.StyleStore ss)` — Whether `ss` is the store `l` was made with, nothing added since.
* `void link_calls(^Layout l)` — Rebuilds the per-box chains of `l.calls` (after the list was rebuilt).
* `void keep_records(^Ctx c)` — At the end of a pass: what the next update needs, kept in the layout.
* `const base.Point NO_STATIC = base.Point(-1.0e30, -1.0e30)` — No static position (Layout.static_at).
* `void record_statics(^Ctx c)` — Layout.static_at from the pass's pending boxes (after `absolutize`).
* `type MovedAbs` — An out-of-flow box of a boundary, whose containing block is outside it,…
* `Layout copy_layout(^const Layout l)` — A copy of `l` in the current allocator (every array its own).
* `bool same_dom(styletree.Node a, styletree.Node b)` — Whether styletree nodes `a` (previous tree) and `b` (new) stand for the…
* `Layout update_layout(^const Layout old, ^styletree.Tree t, ^computed.StyleStore ss, ^text.TextSystem ts, base.Size viewport, ^diag.List diags, []u8 changes, ^ControlSourceRef src, ^textcache.Cache cache, ^ReuseStats st)` — The layout of the styled tree `t` after the changes `changes` (one level…
* `bool restyle_in_place(^Layout l, ^styletree.Tree t, ^computed.StyleStore ss, []u8 changes, ^ReuseStats st)` — Re-derives every style index of `l` from `t` (see the file comment);…
* `void compact_text(^Layout l)` — Compacts Layout.text when it is past the slack (see above): writes it…
* `const i32 CB_FIXED = -2` — `cb_parent` for a fixed-position box: its containing block is the viewport.
* `type ScrollBox` — One scroll container (or the viewport, `frag` -1).
* `type ScrollContent` — Scrollable content that has no fragments (a form control's island:
* `base.Size scroll_size(ScrollBox s)` — The scroll width and height (CSSOM View §6: the scrolling area's size).
* `type StickyInfo` — One sticky positioned box's constraints (all absolute, at scroll 0).
* `base.Point sticky_shift(StickyInfo s, base.Point scroll)` — The sticky shift of `s` when its scrollport is scrolled by `scroll`
* `i32 cb_parent(^const Layout l, i32 f)` — The fragment whose containing block holds fragment `f` for clipping and…
* `i32 scroller_of_fragment(^const Layout l, i32 f)` — The index in `l.scrollers` of scroll container fragment `f`, or -1.
* `i32 enclosing_scroller(^const Layout l, i32 f)` — The innermost scroll container on `f`'s containing-block chain, `f`
* `void measure_scrollers(^Ctx c)` — Records every scroll container and the viewport with their scrollable…
* `void add_scroll_content(^Layout l, i32 frag, base.Size size)` — Records that scroll container fragment `frag` has scrollable content of…
* `type FragMark` — A mark of how many fragments of each kind exist, for undoing a trial layout.
* `FragMark frag_mark(^Ctx c)` — The current fragment counts.
* `void frag_reset(^Ctx c, FragMark m)` — Drops every fragment made since `m` (a trial layout, e.g. flex measuring…
* `type TableCache` — The tables of one layout pass (Ctx.tables).
* `type ColC` — One column's width constraints (auto layout).
* `type TableInfo` — What one table's layout keeps between calls of a pass.
* `i32 table_info(^Ctx c, i32 t)` — The TableInfo of table box `t` in this pass (built on first use).
* `base.Edges used_border(^Ctx c, i32 box)` — The used border of `box`: its style's, except for table parts (rows,…
* `base.Edges used_padding(^Ctx c, i32 box, f32 cbw)` — The used padding of `box` against `cbw`: its style's, except that rows,…
* `ref []f32 distribute_widths([]ColC cols, f32 target_in, bool treat_constrained)` — CSS Tables 3 §3.9.3, as Blink's DistributeInlineSizeToComputedInlineSizeAuto:
* `f32 table_intrinsic(^Ctx c, i32 t, bool min)` — The table's min-content (`min`) or max-content content-box width.
* `f32 table_used_width(^Ctx c, i32 t, ^const computed.ComputedStyle s, f32 cbw, f32 bph, bool border_box, f32 avail, f32 forced)` — The used content-box width of table box `t` (block_widths): `width`
* `FlowResult layout_table(^Ctx c, i32 box, i32 frag, f32 cw, f32 cbh, base.Edges bd, base.Edges pd, f32 min_h, f32 forced_ch)` — Lays out table box `box` (fragment `frag`, content width `cw`) whose used…
* `const u32 BOX_TABLE = 4194304` — A table box (`display: table` / `inline-table`, or an anonymous one).
* `const u32 BOX_TABLE_PART = 8388608` — A row group, row, cell, column or column group (not a caption).
* `const u8 TP_NONE = 0` — Box.tpart values.
* `const u8 TP_GROUP = 1` — A row group (`table-row-group`).
* `const u8 TP_HEADER = 2` — A header group (`table-header-group`).
* `const u8 TP_FOOTER = 3` — A footer group (`table-footer-group`).
* `const u8 TP_ROW = 4`
* `const u8 TP_CELL = 5`
* `const u8 TP_COLGROUP = 6`
* `const u8 TP_COL = 7`
* `const u8 TP_CAPTION = 8`
* `bool is_group_part(u8 p)` — Whether tpart `p` is a row group of any kind.
* `i32 anon_table_style(^Ctx c, i32 parent_style, computed.DisplayInner inner, bool inline_table)` — The style of an anonymous table object inside a box styled `parent_style`:
* `bool is_table_internal_node(^Ctx c, i32 n)` — Whether node `n` is an element with a layout-internal table display (a box of it needs a table).
* `i32 table_run_end(^Ctx c, i32 first, i32 stop)` — The end of a run of table-internal siblings starting at `first` (white…
* `void gen_table_children(^Ctx c, i32 t, i32 node)` — Generates the children of table box `t` from `node`'s children.
* `void gen_table_run(^Ctx c, i32 t, i32 first, i32 stop)` — Generates the children of table box `t` from the siblings `first ..< stop`
* `ref []i32 group_order([]Box boxes, i32 t)` — The row groups of table `t` in the order they are laid out: the first…
* `void place_grid(^Ctx c, i32 t)` — Places every part of table `t` in its grid (Box.trow/tcol/spans) and…
* `type Grid` — The parts of one table, by grid position.
* `Grid grid_of([]Box boxes, i32 t)` — The grid of table box `t` (its parts must have been placed: place_grid).
* `i32 table_of_part([]Box boxes, i32 b)` — The table box a part belongs to (its nearest BOX_TABLE ancestor), or -1.
* `const u8 CB_NONE = 0` — Origins of a border, by precedence (CSS 2.1 §17.6.2.1 rule 4).
* `const u8 CB_TABLE = 1`
* `const u8 CB_COLGROUP = 2`
* `const u8 CB_COL = 3`
* `const u8 CB_GROUP = 4`
* `const u8 CB_ROW = 5`
* `const u8 CB_CELL = 6`
* `type CBorder` — One collapsed border: the winner of a grid edge segment.
* `type Collapsed` — Every edge of a grid: `h[r * ncols + c]` is the horizontal edge above row…
* `bool beats(CBorder a, CBorder b)` — Whether border `a` wins over `b` (rules 1–4; a tie keeps `b`, which was…
* `Collapsed collapse_borders([]Box boxes, ^const computed.StyleStore ss, ^Grid g)` — Resolves every edge of grid `g` from the current styles of its parts.
* `f32 cb_width(CBorder e)` — The width of a collapsed border (0 for none and hidden).
* `base.Edges cell_collapsed_border([]Box boxes, ^Collapsed k, i32 b)` — Cell `b`'s used border: half of the widest edge along each side (CSS 2.1 §17.6.2).
* `base.Edges table_collapsed_border(^Collapsed k)` — The table's used border in the collapsing model: half of its widest outer edge on each side.
* `const u16 FRAG_TRANSFORM = 0x4000` — The fragment is transformed (see the file comment).
* `bool transformable(BoxKind kind)` — Whether a box of `kind` can be transformed.
* `base.Rect reference_box(^const Layout l, ^const computed.ComputedStyle s, i32 f)` — The reference box of fragment `f` under style `s`.
* `base.Affine frag_matrix(^const Layout l, ^const computed.StyleStore ss, i32 f)` — The used transformation matrix of fragment `f` (identity when it is not transformed).
* `base.Rect outer_ink(^const Layout l, ^const computed.StyleStore ss, i32 f)` — Fragment `f`'s subtree ink as its parent sees it: transformed by its matrix.
* `void grow_ink(^Layout l, ^const computed.StyleStore ss, i32 f)` — After a frame changed fragment `f`'s transform (or its own ink) without a…
