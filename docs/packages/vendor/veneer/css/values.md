<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/css/values

package values: CSS value grammars → typed specified values, CSS Values 4
math functions, and the subset gate (SUBSET.md rules 1–5).

`parse_declaration` (gate.dado) is the entry point: one declaration of a
parsed stylesheet in, zero or more `Specified` (longhand, value) pairs out,
appended to the document's `Values` store, and every reason a declaration
is dropped reported to the `diag.List`.

The store is flat and index-linked (ARCHITECTURE.md): `nodes` holds every
value node; a list's or function's children are a run of `kids`; text
(strings, custom idents, function names, custom property names) lives in
`pool` as (begin, len); calc trees are `calc` nodes whose children are runs
of `calc_kids`; colours are `colors`.

## Declarations

431 declarations, 150 public.

* `i32 grammar_anim(^Parser p, props.PropId prop, i32 i, i32 e)` — Dispatches the batch's longhands and shorthands; NOT_MINE for the rest.
* `Got anim_word(^Parser p, i32 i, i32 e, []const char8 opts)` — One keyword among the space-separated `opts`, as a CustomIdent node with…
* `Got p_time(^Parser p, i32 i, i32 e, bool nonneg)` — <time>; `nonneg`: [0s,∞].
* `Got p_easing(^Parser p, i32 i, i32 e)` — linear | ease | ease-in | ease-out | ease-in-out | step-start | step-end |…
* `Got p_transform_function(^Parser p, i32 i, i32 e)` — One <transform-function>.
* `type ShortItem` — The per-item value nodes of the `transition`/`animation` shorthands, by…
* `type Item: (Got)(^Parser, i32, i32)` — A component parser, passed to the combinators below.
* `const []const char8 EXPECT_CLOSE = "$)"` — The expectation sentinel for a closing `)`, and for a `,` between layers.
* `const []const char8 EXPECT_COMMA = "$,"`
* `i32 grammar_box(^Parser p, props.PropId prop, i32 i, i32 e)` — Dispatches longhand or shorthand `prop` to its grammar; NOT_MINE for the…
* `const []const char8 TABLE_INTERNAL = "table-row-group table-header-group table-footer-group table-row table-cell table-column-group table-column table-caption"` — The layout-internal table display keywords (Display 3 <display-internal>).
* `Got bg_position_of(^Parser p, i32 i, i32 e, ^i32 y)` — One <bg-position> (or <position>), for images.dado.
* `enum i32 CalcOp` — What a calc tree node is.
* `enum i32 RoundMode: (Nearest, Up, Down, ToZero)` — round()'s <rounding-strategy>.
* `type CalcType` — A §10.9 type: an exponent per base type (indexed by Cat; slot 0 unused)
* `type CalcNode` — One calc tree node.
* `const i32 A_NUMBER = 1` — What a math function's result may be (bits for `parse_math`).
* `const i32 A_PERCENT = 2`
* `const i32 A_LENGTH = 4`
* `const i32 A_ANGLE = 8`
* `const i32 A_TIME = 16`
* `const i32 A_RESOLUTION = 32`
* `const i32 A_INTEGER = 64` — With A_NUMBER: an <integer> is wanted; the result is rounded (§10.12).
* `const i32 A_FREQUENCY = 128`
* `const f64 CALC_HUGE = 3.4e38` — The largest finite value a top-level infinity clamps to (§10.12).
* `bool is_math_function([]const char8 name)` — Whether `name` is a Values 4 math function (ASCII case-insensitive).
* `ref []char8 type_text(CalcType t)` — A readable name for a type: "<length>", "<length-percentage>", "<length>^2", "<length>×<angle>^-1".
* `[]i32 calc_children(^Values v, i32 n)` — The children of calc node `n`.
* `i32 ckid(^Values v, i32 n, i32 j)` — The `j`th child of calc node `n`.
* `Got parse_math(^Parser p, i32 i, i32 e, i32 accept, Cat hint, i32 range = 0)` — Parses the math function at token `i` (a function token for which…
* `void report_unknown_unit(^Parser p, i32 i)` — CSS0107 for the dimension token at `i`, with a did-you-mean among the units.
* `i32 simplify(^Values v, i32 n)` — Simplifies calc tree `n`; answers the (possibly new) root.
* `f64 eval_calc(^Values v, i32 n, ^Resolver r)` — Evaluates calc tree `n` under `r`: lengths in px, angles in deg, times in…
* `f64 length_px(^Values v, i32 node, ^Resolver r)` — The value of a length-like node in px under `r`: a Dimension, a Number…
* `f64 number_value(^Values v, i32 node, ^Resolver r)` — The value of a Number, Integer, Percentage (as its number) or Calc node,…
* `(bool ok, f64 px, f64 percent) reduce_px_percent(^Values v, i32 node, ^Resolver r)` — "Reduce to px + percent": a length-percentage node as `px + percent% of…
* `const [19][]const char8 SYSTEM_COLORS = [ "accentcolor", "accentcolortext", "activetext", "buttonborder", "buttonface", "buttontext", "canvas", "canvastext", "field", "fieldtext", "graytext", "highlight", "highlighttext", "linktext", "mark", "marktext", "selecteditem", "selecteditemtext", "visitedtext", ]` — Color 4 §6.2's system colours, lowercase, in the order of…
* `bool is_color_function([]const char8 name)` — Whether `name` is a Color 4 colour function.
* `type CalcHook using color.MathParser` — css/color's math hook: a math function in a colour channel, parsed and…
* `color.MathValue CalcHook.parse_math(^self, ^syntax.Stylesheet s, i32 at, color.MathRequest want, ^diag.List l)` — Resolves the math function at token `at` of `s` (the parser's sheet)
* `Got p_color(^Parser p, i32 i, i32 e)` — <color>: hex, named and system colours, `transparent`, `currentcolor` and…
* `ColorVal transparent_color()` — A transparent black `ColorVal` (the `background` shorthand's default colour).
* `void add_color_names(^ref [][]const char8 out)` — Every colour keyword (named, `transparent`, `currentcolor`, system), for did-you-mean.
* `[]const char8 system_color_name(i32 k)` — The lowercase name of a `ColorVal.system` index ("" for none).
* `const i32 NOT_MINE = -2` — The answer of a grammar dispatcher for a property it does not handle.
* `DeclResult parse_declaration(^syntax.Stylesheet s, i32 decl, ^Values v, ^diag.List diags, Ctx ctx)` — Parses declaration `decl` of `s` into `v.out`; answers the run it appended…
* `DeclResult parse_value(^syntax.Stylesheet s, props.PropId prop, syntax.Range r, base.Span span, bool important, ^Values v, ^diag.List diags, Ctx ctx)` — Parses tokens `r` of `s` as a value of property `prop` (longhand or…
* `[]const char8 code_title([]const char8 code)` — The catalogue title of `code` ("grid layout is out").
* `void report_mismatch(^Parser p, i32 b, i32 e)` — Reports why the value did not match: CSS0108 for a math function of the…
* `const []const char8 KNOWN_FUNCTIONS = "calc min max clamp round mod rem sin cos tan asin acos atan atan2 pow sqrt hypot log exp abs sign rgb rgba hsl hsla hwb lab lch oklab oklch color var fit-content minmax repeat attr counter counters symbols reversed generic target-counter target-counters target-text leader string content running"` — Every function some in-subset grammar takes (out ones are reported before…
* `const []const char8 LINE_NAMES_FN = "["` — The name of a line-name set's Function node.
* `i32 grammar_grid(^Parser p, props.PropId prop, i32 i, i32 e)` — Dispatches the grid batch's longhands and shorthands; NOT_MINE for the rest.
* `type AreaCell` — One cell of a `grid-template-areas` row: a name at (begin, len) in the…
* `ref []AreaCell area_cells([]const char8 s, ^bool ok)` — The cells of one `grid-template-areas` row string (Grid 1 §7.3); `ok` is…
* `type AreaRect` — A named area found by `area_rects`: its name (row `row`'s text at…
* `[]const char8 area_rects(^ref [][]const char8 rows, ^ref []AreaRect out, ^i32 columns)` — The named areas of rows `rows` (Grid 1 §7.3), into `out`, and the column…
* `const []const char8 GRADIENT_FUNCTIONS = "linear-gradient radial-gradient conic-gradient repeating-linear-gradient repeating-radial-gradient repeating-conic-gradient"` — The gradient functions (with and without `repeating-`).
* `Got p_image(^Parser p, i32 i, i32 e)` — <image> in the forms Veneer draws: `url()` and the gradient functions.
* `Got it_aspect_ratio(^Parser p, i32 i, i32 e)` — `auto || <ratio>`.
* `Got it_object_fit(^Parser p, i32 i, i32 e)` — `fill | contain | cover | none | scale-down`.
* `Got it_object_position(^Parser p, i32 i, i32 e)` — `<position>`: a Space List [x, y].
* `enum i32 Kw` — Every keyword a property grammar stores, as one global table: a Keyword…
* `const i32 KW_COUNT = 260` — How many keywords `Kw` has.
* `const [260][]const char8 KW_NAMES = [ "auto", "none", "normal", "block", "inline", "run-in", "flow", "flow-root", "flex", "list-item", "contents", "content-box", "border-box", "padding-box", "min-content", "max-content", "fit-content", "thin", "medium", "thick", "hidden", "dotted", "dashed", "solid", "double", "groove", "ridge", "inset", "outset", "visible", "collapse", "static", "relative", "absolute", "fixed", "sticky", "clip", "scroll", "stable", "both-edges", "row", "row-reverse", "column", "column-reverse", "nowrap", "wrap", "wrap-reverse", "content", "center", "start", "end", "flex-start", "flex-end", "self-start", "self-end", "left", "right", "top", "bottom", "x-start", "x-end", "y-start", "y-end", "space-between", "space-around", "space-evenly", "stretch", "baseline", "first", "last", "safe", "unsafe", "legacy", "repeat", "repeat-x", "repeat-y", "space", "round", "no-repeat", "local", "cover", "contain", "overlay", "default", "context-menu", "help", "pointer", "progress", "wait", "cell", "crosshair", "text", "vertical-text", "alias", "copy", "move", "no-drop", "not-allowed", "grab", "grabbing", "e-resize", "n-resize", "ne-resize", "nw-resize", "s-resize", "se-resize", "sw-resize", "w-resize", "ew-resize", "ns-resize", "nesw-resize", "nwse-resize", "col-resize", "row-resize", "all-scroll", "zoom-in", "zoom-out", "visiblepainted", "visiblefill", "visiblestroke", "painted", "fill", "stroke", "all", "bounding-box", "pan-x", "pan-left", "pan-right", "pan-y", "pan-up", "pan-down", "pinch-zoom", "manipulation", "both", "horizontal", "vertical", "smooth", "serif", "sans-serif", "cursive", "fantasy", "monospace", "system-ui", "emoji", "math", "fangsong", "ui-serif", "ui-sans-serif", "ui-monospace", "ui-rounded", "kai", "nastaliq", "xx-small", "x-small", "small", "large", "x-large", "xx-large", "xxx-large", "larger", "smaller", "bold", "bolder", "lighter", "italic", "oblique", "ultra-condensed", "extra-condensed", "condensed", "semi-condensed", "semi-expanded", "expanded", "extra-expanded", "ultra-expanded", "small-caps", "all-small-caps", "petite-caps", "all-petite-caps", "unicase", "titling-caps", "caption", "icon", "menu", "message-box", "small-caption", "status-bar", "sub", "super", "text-top", "middle", "text-bottom", "justify", "match-parent", "justify-all", "inter-word", "inter-character", "hanging", "each-line", "capitalize", "uppercase", "lowercase", "full-width", "full-size-kana", "pre", "pre-wrap", "break-spaces", "pre-line", "keep-all", "break-all", "break-word", "loose", "strict", "anywhere", "manual", "force-end", "allow-end", "ellipsis", "underline", "overline", "line-through", "blink", "wavy", "from-font", "under", "inside", "outside", "open-quote", "close-quote", "no-open-quote", "no-close-quote", "cyclic", "numeric", "alphabetic", "symbolic", "distribute", "textfield", "menulist-button", "searchfield", "textarea", "checkbox", "radio", "menulist", "listbox", "meter", "progress-bar", "button", "scale-down", "separate", "show", "hide", "table", "table-row-group", "table-header-group", "table-footer-group", "table-row", "table-cell", "table-column-group", "table-column", "table-caption", "grid", ]` — The canonical spelling of each `Kw`, in order.
* `i32 kw_find([]const char8 name)` — The `Kw` spelled `name` (ASCII case-insensitive), or -1 when the table has none.
* `[]const char8 kw_name(Kw k)` — The canonical spelling of keyword `k`; "" for an invalid one.
* `enum i32 Wide: (Initial, Inherit, Unset, Revert, RevertLayer)` — The CSS-wide keywords (Cascade 5): a declaration's whole value or nothing.
* `i32 wide_find([]const char8 name)` — The CSS-wide keyword spelled `name` (case-insensitive), or -1.
* `enum i32 NodeKind` — What a value node is. The meaning of `Node`'s slots depends on it (see Node).
* `enum i32 Sep: (Space, Comma, Slash)` — How a List's children are separated.
* `const u8 FROM_CALC = 1` — Node flag: the value came from a math function that simplified to a single…
* `const i32 RANGE_NONNEG = 1` — Range bits for a Calc node's `d`: clamp the result at computed-value time…
* `const i32 RANGE_INTEGER = 2`
* `const i32 RANGE_POSITIVE_INT = 4`
* `type Node` — One value node.
* `enum i32 ColorKind: (Rgba, CurrentColor, System)` — What a colour value is.
* `type ColorVal` — A colour value. `Rgba`: `rgba` is the colour in sRGB (gamut-mapped, straight…
* `type Specified` — One declaration's result: a longhand and its specified value. Logical…
* `type DeclResult: (i32 begin, i32 count)` — The run of `Values.out` one declaration produced; `count` 0 when dropped.
* `type Values` — The per-document store of specified values.
* `i32 Values.add(^self, Node n)` — Appends a node; answers its index.
* `i32 Values.intern(^self, []const char8 t)` — Copies `t` into the pool; answers its begin.
* `[]const char8 Values.pool_text(^self, i32 begin, i32 len)` — The pool text at (begin, len).
* `[]const char8 Values.text(^self, i32 node)` — The text of a String, CustomIdent, Url or Function node ("" otherwise).
* `[]i32 Values.children(^self, i32 node)` — The children of a List or the arguments of a Function (empty otherwise).
* `bool Values.is_kw(^self, i32 node, Kw k)` — Whether node `node` is the keyword `k`.
* `ColorVal Values.color(^self, i32 node)` — The colour of a Color node.
* `[]Specified Values.results(^self, DeclResult r)` — The results of one declaration.
* `void Values.free(^self)` — Frees every array. Not needed under a document arena.
* `i32 new_keyword(^Values v, Kw k, base.Span sp)`
* `i32 new_number(^Values v, NodeKind kind, f64 x, base.Span sp)`
* `i32 new_dimension(^Values v, f64 x, Unit u, base.Span sp)`
* `i32 new_text(^Values v, NodeKind kind, []const char8 t, base.Span sp)`
* `i32 new_color(^Values v, ColorVal c, base.Span sp)`
* `i32 new_wide(^Values v, Wide w, base.Span sp)`
* `i32 new_list(^Values v, Sep sep, []i32 items, base.Span sp)` — A List of `items` (copied into kids).
* `i32 new_function(^Values v, []const char8 name, []i32 args, base.Span sp)` — A Function node `name(args…)`.
* `i32 new_tokens(^Values v, NodeKind kind, i32 sheet, i32 b, i32 e, i32 shorthand, base.Span sp)` — A Pending (var()) or Raw (custom property) node over tokens [b, e) of sheet `sheet`.
* `type Ctx` — How a declaration is being parsed.
* `Ctx context(^diag.Sources sources, i32 sheet_id)` — The usual context: important allowed, not substituted.
* `type Emit: (props.PropId prop, i32 value)` — One emitted (longhand, value) pair, before the declaration is accepted.
* `type Parser` — The state of parsing one value: what grammars, primitives and math…
* `Parser parser(^syntax.Stylesheet s, ^Values v, ^diag.List diags, Ctx ctx, props.PropId prop, []const char8 name)` — A parser over sheet `s` for property `prop` (named `name` as written).
* `type Got: (i32 node, i32 next)` — The answer of a primitive or grammar function: the node (-1 for no match)
* `const Got NO = Got(-1, -1)`
* `void expect(^Parser p, i32 i, []const char8 what)` — Records that `what` (a type like "<length>" or a keyword like "`auto`") was…
* `void hint(^Parser p, i32 i, []const char8 opts)` — Records the keywords `opts` (space-separated) behind an expectation at `i`
* `i32 ws(^Parser p, i32 i, i32 e)` — The first non-whitespace token at or after `i` (before `e`).
* `[]const char8 src(^Parser p, i32 b, i32 e)` — The source text of tokens [b, e).
* `[]const char8 src_cv(^Parser p, i32 i, i32 e)` — The source text of the component value at token `i`.
* `base.Span span_cv(^Parser p, i32 i, i32 e)` — The span of the component value at token `i`.
* `void emit(^Parser p, props.PropId prop, i32 value)` — Records a (longhand, value) pair.
* `void fail_with(^Parser p, []const char8 code, base.Span sp, []const char8 message, []const char8 key = "", []const char8 extra_help = "")` — Reports `code` (a catalogued code) at `sp`, and marks the parse failed.
* `ref []char8 quoted([]const char8 t)` — "`a`" with backticks, as a new text.
* `const []const char8 EXPECT_END = "$end"` — The expectation sentinel for "the end of the value".
* `void range_error(^Parser p, i32 i, i32 e, []const char8 why)` — Reports CSS0111 for the value at `i` and fails the parse.
* `bool at_math(^Parser p, i32 i, i32 e)` — Whether token `i` is a math function.
* `Got p_length(^Parser p, i32 i, i32 e, bool percent, bool nonneg)` — <length> (percent false) or <length-percentage> (percent true). A unitless…
* `Got p_number(^Parser p, i32 i, i32 e, bool nonneg)` — <number>; `nonneg`: [0,∞].
* `Got p_integer(^Parser p, i32 i, i32 e, i32 min)` — <integer>, at least `min` (pass a very negative number for no minimum).
* `Got p_percentage(^Parser p, i32 i, i32 e, bool nonneg)` — <percentage>.
* `Got p_number_or_percentage(^Parser p, i32 i, i32 e)` — <number> | <percentage> (e.g. `opacity`, an <alpha-value>).
* `Got p_angle(^Parser p, i32 i, i32 e, bool unitless_zero)` — <angle>; `unitless_zero` for the legacy grammars that take a plain 0.
* `Got p_string(^Parser p, i32 i, i32 e)` — <string>.
* `Got p_custom_ident(^Parser p, i32 i, i32 e, []const char8 excluded = "")` — <custom-ident>: an identifier that is not a CSS-wide keyword, not…
* `Got p_dashed_ident(^Parser p, i32 i, i32 e)` — <dashed-ident>: an identifier starting with `--`.
* `[]const char8 option_of([]const char8 word, []const char8 opts)` — The option among the space-separated `opts` that equals `word`
* `bool has_option([]const char8 word, []const char8 opts)` — Whether `word` is one of the space-separated `opts`.
* `void expect_options(^Parser p, i32 i, []const char8 opts)` — Records every option of `opts` as expected at `i`.
* `bool at_option(^Parser p, i32 i, i32 e, []const char8 opts)` — Whether token `i` is an identifier among `opts` (no expectation recorded).
* `Got p_kw(^Parser p, i32 i, i32 e, []const char8 opts)` — One keyword among the space-separated `opts` (each must be in the `Kw`
* `Got p_kw_as(^Parser p, i32 i, i32 e, []const char8 opts, []const char8 what)` — Like `p_kw`, but a failure is recorded as expecting `what` (a type name…
* `const []const char8 GENERIC_FAMILIES = "serif sans-serif cursive fantasy monospace system-ui emoji math fangsong ui-serif ui-sans-serif ui-monospace ui-rounded"` — The generic font families of Fonts 4 (`generic()` is separate).
* `const []const char8 SYSTEM_FONTS = "caption icon menu message-box small-caption status-bar"` — The system font keywords of the `font` shorthand.
* `const []const char8 FONT_WIDTHS = "ultra-condensed extra-condensed condensed semi-condensed semi-expanded expanded extra-expanded ultra-expanded"` — The <font-width-css3> keywords.
* `const []const char8 PREDEFINED_COUNTER_STYLES = "decimal decimal-leading-zero arabic-indic armenian upper-armenian lower-armenian bengali cambodian khmer cjk-decimal devanagari georgian gujarati gurmukhi hebrew kannada lao malayalam mongolian myanmar oriya persian lower-roman upper-roman tamil telugu thai tibetan lower-alpha lower-latin upper-alpha upper-latin lower-greek hiragana hiragana-iroha katakana katakana-iroha disc circle square disclosure-open disclosure-closed japanese-informal japanese-formal korean-hangul-formal korean-hanja-informal korean-hanja-formal simp-chinese-informal simp-chinese-formal trad-chinese-informal trad-chinese-formal ethiopic-numeric cjk-earthly-branch cjk-heavenly-stem cjk-ideographic"` — The predefined counter styles of Counter Styles 3 §6–7 (their names match…
* `i32 grammar_text(^Parser p, props.PropId prop, i32 i, i32 e)` — Dispatches longhand or shorthand `prop` of this batch to its grammar;…
* `enum i32 Unit` — Every unit of Values and Units 4 (plus `fr`, so a grid track size in the…
* `const i32 UNIT_COUNT = 64` — How many units `Unit` has (the pseudo-units included).
* `const [64][]const char8 UNIT_NAMES = [ "", "%", "px", "cm", "mm", "q", "in", "pt", "pc", "em", "rem", "ex", "rex", "cap", "rcap", "ch", "rch", "ic", "ric", "lh", "rlh", "vw", "vh", "vi", "vb", "vmin", "vmax", "svw", "svh", "svi", "svb", "svmin", "svmax", "lvw", "lvh", "lvi", "lvb", "lvmin", "lvmax", "dvw", "dvh", "dvi", "dvb", "dvmin", "dvmax", "cqw", "cqh", "cqi", "cqb", "cqmin", "cqmax", "deg", "grad", "rad", "turn", "s", "ms", "hz", "khz", "dpi", "dpcm", "dppx", "x", "fr", ]` — Each unit's spelling (lowercase), in the order of `Unit`.
* `enum i32 Cat: (Number = 0, Percent, Length, Angle, Time, Frequency, Resolution, Flex)` — The kind of quantity a unit measures; also the base types of Values 4…
* `i32 unit_find([]const char8 name)` — The unit spelled `name` (ASCII case-insensitive), or -1. `%` is not a…
* `[]const char8 unit_name(Unit u)` — The spelling of `u` ("" for Number, "%" for Percent).
* `Cat unit_cat(Unit u)` — What `u` measures.
* `bool unit_is_absolute(Unit u)` — Whether `u` converts to its category's canonical unit with no context…
* `Unit canonical_unit(Cat c)` — The canonical unit of a category: px, deg, s, hz, dppx; Number and…
* `f64 absolute_factor(Unit u)` — How many canonical units one `u` is, for an absolute unit (1in = 96px,…
* `type Resolver` — What relative units resolve against at computed-value time (Values 4 §6):
* `Resolver default_resolver(f64 w, f64 h)` — A resolver for a 16px font in a `w`×`h` viewport with the usual…
* `f64 unit_factor(Unit u, ^Resolver r)` — How many px one `u` is under `r` (lengths); for other categories, how…
