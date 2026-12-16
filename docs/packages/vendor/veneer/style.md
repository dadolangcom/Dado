<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/style

package style — the cascade: collect the document's style sheets, evaluate
@media/@supports/@layer, match selectors, sort declarations by CSS
Cascade 5, substitute var(), compute values, and build the styled tree.

Entry points (pipeline.dado): `style_document` (parse HTML text, then
style it) and `style_dom` (style an already-parsed, possibly script-mutated
lexbor document; re-runnable). The pipeline, by file:

  sources.dado    register the HTML, the UA sheet, host sheets, every
                  <style> and style="" as diag sources; HTM01xx notes
  tagscan.dado    start-tag spans for HTM01xx (lexbor keeps no positions)
  rules.dado      walk each sheet's rules: style rules, at-rules (CSS06xx)
  media.dado      Media Queries 4 parsing and evaluation
  supports.dado   @supports (Conditional 3) against the subset
  layers.dado     @layer names and Cascade 5 layer order
  hints.dado      HTML presentational hints (§15) as author declarations
  cascade.dado    matching and the Cascade 5 sort; winners per property
  vars.dado       custom properties, var() substitution, cycles
  compute*.dado   specified → computed values (css/computed)
  counters.dado   counters and counter styles (the css/counters seam)
  content.dado    ::before/::after/::marker text, quotes
  pipeline.dado   the per-element walk producing the styletree

Conventions (ARCHITECTURE.md): flat arrays and i32 indices, spans not
views, one arena per document (the caller's), never print.

## Declarations

482 declarations, 216 public.

* `void anim_style(^Walker w, lexbor.Node el, Target t, ^Comp c)` — The hook (see the file comment).
* `lexbor.Node anim_element(^Session s, u64 key)` — The element the animation engine knows by `key` (anim.key_of), or nil.
* `(i32 style, i32 node) session_lookup(^Session s, lexbor.Node el, i32 target)` — Where element `el`'s styles are after the session's last walk: the…
* `enum i32 Target: (Element, Before, After, Marker, Placeholder)` — Which target of an element a cascade is for.
* `type Match` — A rule that matched an element, for one target.
* `type Entry` — One declaration in a cascade.
* `type Cascade` — The sorted declarations for one target of one element.
* `void cascade_reset(^Cascade c)` — Clears `c` for reuse.
* `void collect_matches(^Engine e, lexbor.Node el, ^ref []Match out)` — Every rule matching `el` or its pseudo-elements, deduplicated per (rule,…
* `void build_cascade(^Engine e, []Match matches, Target target, ^Cascade c)` — Builds the sorted cascade of the matches for `target`.
* `i32 entry_node(^Engine e, ^Cascade c, i32 i)` — The value node of entry `i`.
* `i32 winner(^Engine e, ^Cascade c, i32 head)` — The winning entry starting from `head` (a property's highest entry),…
* `i32 winner_for(^Engine e, ^Cascade c, i32 prop)` — The winning entry for physical longhand `prop`, or -1.
* `type ElemInfo` — What a computed style carries besides ComputedStyle.
* `type Comp` — The state of computing one element's (or pseudo-element's) style.
* `[]const char8 kw_of(^Engine e, i32 n)` — The keyword name of value node `n` ("" when it is not a keyword).
* `i32 word_index([]const char8 word, []const char8 list)` — The position of `word` in the space-separated `list`, or -1.
* `computed.LengthPercentage lp_of(^Comp c, i32 n)` — A <length-percentage> node as computed: px absolute, percentages kept.
* `f32 px_of(^Comp c, i32 n)` — A length node in px (percentages resolve against nothing: 0).
* `f64 number_of(^Comp c, i32 n)` — A number node (Number, Integer, Percentage as its number, Calc).
* `computed.Color color_of(^Comp c, i32 n)` — A colour node (or `auto`) as a computed colour.
* `void apply_wide_kf(^Comp c, props.PropId p, values.Wide w)` — `apply_wide` for keyframes (anim_hook.dado).
* `void compute_style(^Comp c)` — Computes the style of one element or pseudo-element into `c.s`.
* `computed.Display blockify(computed.Display d)` — Blockification (Display 3 §2.7).
* `computed.Easing easing_of(^Comp c, i32 n)` — An <easing-function> node.
* `bool apply_fx(^Comp c, props.PropId p, i32 n)` — Applies node `n` as the value of FxProps longhand `p`; false when `p`
* `bool apply_grid(^Comp c, props.PropId p, i32 n)` — Applies node `n` as the value of grid longhand `p`; false for any other property.
* `computed.BgPos bg_pos_of(^Comp c, i32 n)` — One axis of a position node: a keyword, a <length-percentage>, or a…
* `bool apply_image_value(^Comp c, i32 p, i32 n)` — Applies the image properties' values; false when `p` is not one of them.
* `const f32 SYSTEM_FONT_SIZE = 13.333` — The size of a system font the host did not describe (Blink's 13.333px).
* `computed.CounterStyleRef counter_style_of(^Comp c, i32 n)` — A <counter-style> node (CustomIdent name, Keyword, Function symbols()).
* `void apply_value(^Comp c, props.PropId p, i32 n)` — Applies node `n` as the value of physical longhand `p`.
* `bool apply_table_value(^Comp c, i32 p, i32 n)` — Applies node `n` as the value of a table longhand `p`; false when `p` is not one.
* `void table_spans(lexbor.Node el, ^computed.ComputedStyle s)` — The span attributes of HTML table elements (HTML §4.9.11 "forming a…
* `computed.DisplayInner table_inner([]const char8 k)` — The DisplayInner of a table display keyword (`table`, `table-row`, …).
* `bool is_table_keyword([]const char8 k)` — Whether `k` is `table` or one of the layout-internal table keywords.
* `void th_text_align(^Walker w, lexbor.Node el, ^computed.ComputedStyle s, ^computed.ComputedStyle parent)` — HTML §15.3.8: a `th` is centred only when its parent's `text-align` is the…
* `ref []char8 content_text(^Engine e, ^computed.ComputedStyle s, lexbor.Node el)` — The text of `content` items for a pseudo-element styled `s` of `el`.
* `(bool, ref []char8) marker_text(^Engine e, ^computed.ComputedStyle ms, lexbor.Node el)` — The marker text of a list item (`ms`: its ::marker's style), and whether…
* `bool is_control_element(lexbor.Node el)` — Whether `el` is a form control element style makes a Control for (or whose…
* `[]const char8 input_type_of(lexbor.Node el)` — The `type` of an input, as its canonical lowercase keyword when it is one…
* `bool is_out_input_type([]const char8 t)` — Whether input type `t` (from input_type_of) is out for now (HTM0111).
* `(bool, i64) parse_non_negative([]const char8 s)` — HTML's rules for parsing non-negative integers: (ok, value).
* `i32 select_display_size(lexbor.Node sel)` — A select's display size (§4.10.7): `size` when > 0, else 4 with `multiple`, else 1.
* `bool select_is_list_box(lexbor.Node sel)` — Whether `sel` is a list box (§4.10.7): `multiple`, or a display size > 1.
* `styletree.ControlKind control_kind_of(lexbor.Node el)` — The control kind of `el` (None for anything else, and for hidden inputs).
* `bool author_frame_of(^Engine e, ^Cascade c)` — Whether an author-origin declaration (an author sheet or style="", not a…
* `void control_style(^Walker w, lexbor.Node el, ^computed.ComputedStyle s)` — Hook 1 (pipeline.dado, walk_element): `s` was just computed from the…
* `u16 appearance_flags(styletree.ControlKind k, ^const computed.ComputedStyle s)` — The Control flags of the effective appearance (FORMS.md, `appearance`;…
* `bool add_control_node(^Walker w, lexbor.Node el, i32 node, ^computed.ComputedStyle s, ElemInfo info, i32 scope, []const char8 who)` — Hook 2 (pipeline.dado, walk_element): element node `node` (style `s`,…
* `u32 form_deps_of(^Engine e)` — selectors.DEP_* of every author and user style rule (Styled.form_deps):
* `void register_counter_style(^Engine e, ^syntax.Stylesheet s, i32 rule)` — Hands a `@counter-style` rule to the registry (in cascade order).
* `void finalize_counter_styles(^Engine e)` — Resolves `extends` and fallbacks once every rule is registered.
* `void counters_enter(^Engine e, ^computed.ComputedStyle s, bool list_item)` — Enters an element or pseudo-element styled `s` for counter scoping, and…
* `void counters_leave(^Engine e)` — Leaves the current element or pseudo-element.
* `i64 counter_value(^Engine e, []const char8 name)` — The value of the innermost counter `name` for the current element.
* `i32 style_id(^Engine e, computed.CounterStyleRef style)` — The registry id of a computed counter style reference (decimal when the…
* `void check_counter_style(^Engine e, computed.CounterStyleRef style, base.Span sp)` — Reports CSS0706 when the counter style a value names is not defined.
* `ref []char8 format_counter(^Engine e, i64 value, computed.CounterStyleRef style)` — `value` in counter style `style` (no prefix or suffix): `counter()`.
* `ref []char8 counters_text(^Engine e, []const char8 name, []const char8 sep, computed.CounterStyleRef style)` — `counters(name, sep, style)` for the current element.
* `ref []char8 marker_counter_text(^Engine e, computed.CounterStyleRef style)` — A list marker's text from `list-style-type: <counter-style>`: the style's…
* `enum i32 Origin: (UserAgent, User, Author)` — The cascade origins (Cascade 5 §6.2), in increasing normal precedence.
* `enum i32 RuleKind` — What kind of declaration block a RuleRec is.
* `type SheetRec` — One parsed style sheet (a host sheet, the UA sheet, a <style>, a style="").
* `type RuleRec` — One block of declarations that takes part in the cascade.
* `type CustomName` — One registered custom property name.
* `type Engine` — Everything one `style_document`/`style_dom` call works with. Lives on the caller's…
* `[]const char8 source_text(^Engine e, i32 src)` — The text of source `src`.
* `void report_once(^Engine e, []const char8 code, base.Span sp, []const char8 message, []const char8 reason = "", []const char8 key = "", []const char8 extra = "")` — Reports a computed-value-time diagnostic once per (code, span).
* `u64 hash_text([]const char8 t)` — FNV-1a of `t`.
* `ref []char8 lower_copy([]const char8 t)` — `t` with ASCII letters lowercased, as a new text.
* `bool is_space(char8 c)` — Whether `c` is HTML/CSS ASCII whitespace.
* `void register_font_face(^Engine e, ^syntax.Stylesheet s, i32 rule)` — Parses `@font-face` rule `rule` of `s`; a rule that defines a face is kept.
* `void announce_font_faces(^Engine e)` — Hands the collected `@font-face` rules to the host (when it has one).
* `(bool, i32) parse_html_int([]const char8 v)` — HTML's "rules for parsing integers": optional whitespace, sign, digits.
* `(bool, f64, bool) parse_dimension([]const char8 v)` — HTML's "rules for parsing dimension values": a number, and whether it is…
* `ref []char8 legacy_color([]const char8 raw)` — HTML's "rules for parsing a legacy colour value", as CSS text; "" on failure.
* `ref []char8 hint_text(lexbor.Node el)` — The CSS text of `el`'s presentational hints ("" when it has none).
* `i32 build_hints(^Engine e, lexbor.Node el)` — Registers and parses `el`'s presentational hints; answers the Hint…
* `enum i32 ChangeLevel` — How much an element's computed style changed.
* `type NodeChange` — One element whose style changed in a walk: its styletree node and how much.
* `type ElemCache` — What a walk remembers of one element (for the next walk to reuse).
* `bool styles_equal(^computed.StyleStore sa, ^computed.ComputedStyle a, ^computed.StyleStore sb, ^computed.ComputedStyle b)` — Whether style `a` of store `sa` and style `b` of store `sb` hold the same…
* `i32 first_difference(^Styled a, ^Styled b)` — The first node at which two styled trees differ (kind, links, element,…
* `ChangeLevel classify(^computed.StyleStore st, ^computed.ComputedStyle a, ^computed.ComputedStyle b)` — How much `b` (new) differs from `a` (old).
* `(bool, bool, bool) session_element(^Session s, ^Walker w, lexbor.Node el, ^computed.ComputedStyle parent, ElemInfo pinfo, i32 parent_scope, computed.Display box_parent, bool has_box_parent, bool is_root, bool sub, bool pchanged, ^ElemStyles out)` — Styles element `el` for walk_element in a session: reuses the previous…
* `void session_placed(^Session s, lexbor.Node el, i32 node)` — The element just styled by `session_element` got styletree node `node`.
* `void walk_session(^Session s, bool full)` — One walk of the session (the sheets are collected): `full` computes every…
* `const u8 DIRTY_SELF = 1` — Dirty marks.
* `const u8 DIRTY_SUBTREE = 2`
* `enum i32 ChangeKind: (ChildList, Text, Attribute)` — What kind of DOM change a Change is (dom's mutation log).
* `type Change` — One DOM change since the last restyle.
* `type StateChange` — A form-state pseudo-class whose answer may have changed for an element.
* `type Invalidation` — What changed since the last restyle, as the host knows it.
* `type FeatureInfo` — Where one feature occurs (see the file comment). `*_any`: in a compound…
* `type Features` — The features of a session's selectors.
* `bool is_structural(selectors.Pseudo p)` — Whether `p` is a structural pseudo-class (it depends on siblings or children).
* `bool is_attr_dependent(selectors.Pseudo p)` — Whether `p` can change answer when an attribute changes (other than class and id).
* `void build_features(^Session s)` — Reads every style rule's selectors into `s.feats`.
* `(bool, bool) mark_dirty(^Session s, ^const Invalidation inv)` — Marks the elements the changes and the state changes can restyle…
* `type KfRule` — One @keyframes rule: its name (in `Engine.kf_text`) and its frames.
* `type KfFrame` — One keyframe selector of a rule: its offset (0..1) and its block's…
* `void register_keyframes(^Engine e, i32 sheet, i32 ri)` — Registers `@keyframes` rule `ri` of the sheet being walked. A rule with…
* `i32 find_keyframes(^Engine e, []const char8 name)` — The last @keyframes rule named `name` (names are case-sensitive), or -1.
* `type Layer` — One layer node.
* `void init_layers(^Engine e)` — Creates the three origins' root layers.
* `i32 root_layer(^Engine e, Origin o)` — The root layer (unlayered declarations) of origin `o`.
* `i32 layer_child(^Engine e, i32 parent, []const char8 name)` — The child of `parent` named `name`, created (last in order) when new.
* `i32 layer_anonymous(^Engine e, i32 parent)` — A new anonymous child layer of `parent` (`@layer { … }`).
* `i32 layer_from_tokens(^Engine e, i32 parent, ^syntax.Stylesheet s, syntax.Range r)` — Parses one `<layer-name>` (idents joined by `.` with no whitespace) in the…
* `bool is_wide_keyword([]const char8 w)` — Whether `w` is a CSS-wide keyword (not allowed as a layer name).
* `void rank_layers(^Engine e)` — Numbers every layer of every origin in precedence order (post-order).
* `bool equal_ci([]const char8 a, []const char8 b)` — ASCII case-insensitive equality.
* `const i32 MQ_FALSE = 0`
* `const i32 MQ_TRUE = 1`
* `const i32 MQ_UNKNOWN = 2`
* `enum i32 FeatType` — How a feature's value is typed.
* `type Feature` — One media feature.
* `bool in_list([]const char8 word, []const char8 list)` — Whether `word` is one of the space-separated `list` (case-insensitive).
* `type Mq` — The state of evaluating one media query.
* `(i32, i32) Mq.condition(^self, i32 i, i32 end, bool allow_or)` — <media-condition> (or <media-condition-without-or>) in [i, end):
* `(i32, i32) Mq.in_parens(^self, i32 i, i32 end)` — <media-in-parens>: `( <media-condition> )`, a <media-feature>, or a…
* `i32 Mq.feature(^self, syntax.Range r)` — A <media-feature> in the trimmed contents `r` of its parentheses.
* `i32 Mq.boolean(^self, i32 tok)`
* `i32 Mq.plain(^self, i32 tok, syntax.Range vr, syntax.Range whole)`
* `(bool, f64) Mq.value(^self, Feature ft, syntax.Range r)` — The value of tokens `r` for feature `ft` as a number (px for lengths,…
* `i32 Mq.range_form(^self, syntax.Range r)` — `name op value`, `value op name`, `value op name op value`.
* `f64 env_number(^Environment env, []const char8 name)` — The environment's value of a numeric feature.
* `[]const char8 env_keyword(^Environment env, []const char8 name)` — The environment's value of a discrete (keyword) feature.
* `bool eval_media_list(^Engine e, ^syntax.Stylesheet s, syntax.Range r, bool report)` — Evaluates the <media-query-list> in tokens `r` of `s`: true when any…
* `bool eval_media_text(^Engine e, []const char8 text, []const char8 name, i32 parent, i32 base_offset)` — Evaluates a media query list given as text (a `<style media>` attribute…
* `enum i32 Pointer: (None, Coarse, Fine)` — Which pointing device the host says the page is viewed with (Media…
* `enum i32 Update: (None, Slow, Fast)` — How often the output can change (Media Queries 4 `update`).
* `enum i32 OverflowBlock: (None, Scroll, Paged)` — Media Queries 4 `overflow-block`.
* `enum i32 Gamut: (Srgb, P3, Rec2020)` — Media Queries 4 `color-gamut`: the widest gamut the output covers.
* `type SystemFont` — A host system font, the value of a `font: caption | icon | menu |…
* `type Environment` — What the host knows about the output medium and the user, answered to…
* `Environment default_environment()` — A light, static 800×600 screen with no pointer, which is what a headless…
* `type HostSheet` — A stylesheet the host passes to the API (in place of `<link…
* `type FontRatios` — Font-relative units style resolves without fonts (Values 4 §6.1.1 allows…
* `const FontRatios DEFAULT_RATIOS = FontRatios(0.5, 0.7, 0.5, 1.0, 1.2)` — The fallbacks: ex 0.5em, cap 0.7em, ch 0.5em, ic 1em, normal line-height 1.2em.
* `trait FontMetricsSource` — The host's font metrics, for the font-relative units (Values 4 §6.1.1):
* `trait FontFaceHost` — Where the document's `@font-face` rules go (css/fontface): the host…
* `type NoFontFaces using FontFaceHost` — A FontFaceHost that loads nothing (the default; see `FixedRatios` for why…
* `void NoFontFaces.font_faces(^self, []fontface.FaceRule faces, ^diag.List diags)`
* `type Options` — How a document is styled.
* `type FixedRatios using FontMetricsSource` — A FontMetricsSource answering fixed ratios, which `default_options` installs.
* `FontRatios FixedRatios.ratios(^self, ^const computed.ComputedStyle s, ^const computed.StyleStore ss)`
* `Options default_options()` — Default options: `default_environment()`, no host sheets, default ratios.
* `const u16 FLAG_ORIG_BLOCK = 0x4000` — A styletree.Node flag set by style (it belongs with styletree's FLAG_*
* `type Styled` — The result of styling a document.
* `i32 find_by_id(^Styled s, []const char8 id)` — The styletree node of the element whose `id` attribute is `id`, or -1.
* `computed.ComputedStyle style_of(^Styled s, i32 node)` — The ComputedStyle of styletree node `node`.
* `i32 child_of_kind(^Styled s, i32 node, styletree.NodeKind kind)` — The first child of `node` of kind `kind` (Before, After, Marker, …), or -1.
* `ref []char8 text_content(^Styled s, i32 node)` — The concatenated text of the Text children (and a Marker's own text) of…
* `Styled style_document([]const char8 html, ^const Options opts, ^diag.Sources sources, ^diag.List diags)` — Styles `html`: parses it (lexbor), collects every style sheet, runs the…
* `Styled style_dom(^lexbor.Document doc, []const char8 html, ^const Options opts, ^diag.Sources sources, ^diag.List diags)` — Styles an already-parsed lexbor document, which a script may have changed…
* `void engine_begin(^Engine e, ^lexbor.Document doc, []const char8 html, ^const Options opts, ^diag.Sources sources, ^diag.List diags, bool fresh)` — Sets up `e` for styling `doc` (from `html`): sources and diagnostics, the…
* `void collect_all(^Engine e)` — Collects every sheet (host, UA, the document's) and finishes the layers…
* `void restart_walk(^Engine e)` — Resets the per-walk state (generated content, counters) for another walk.
* `void walk_document(^Engine e, ^Session sess)` — One walk over the document from its root element, into `e.tree` and…
* `void host_state(^Engine e)` — The host's user-action state, target and language, for the matcher.
* `type Walker` — The walk's reusable state.
* `type ElemStyles` — One element's styles: the element's, and its ::marker, ::before and…
* `i32 add_sheet(^Engine e, i32 src, Origin origin, bool block)` — Parses source `src` (a style sheet, or a style="" block when `block`) as…
* `type Walk` — The state of walking one sheet.
* `void walk_sheet(^Engine e, i32 sheet)` — Walks every rule of sheet `sheet` into RuleRecs.
* `i32 walk_attribute(^Engine e, i32 sheet)` — Walks a style="" block (its sheet was added with `block`): one Attribute…
* `const u64 MEM_LIMIT = 48 * 1024 * 1024` — Arena sizes past which the session starts again (sheets) or compacts the…
* `const u64 STORE_LIMIT = 32 * 1024 * 1024`
* `const bool REUSE_STYLES = true` — Whether a walk reuses the styles of elements the changes cannot reach…
* `enum i32 RestyleKind` — What a restyle did.
* `type RestyleResult` — The answer of `session_restyle`.
* `type Known` — One element the session collected: hashes of what its style="" and its…
* `type StyleSeen` — One `<style>` element the session collected, in document order.
* `type Session`
* `ref Session new_session()` — A new session, on the heap; its arenas take their blocks from the heap.
* `void free_session(ref Session s)` — Frees a session and everything it made (the styled tree and store…
* `Styled session_styled(^Session s)` — The session's styled document after a restyle (the tree and the store are…
* `u64 options_key(^const Options o)` — A hash of everything in `o` the collected sheets, the media queries and…
* `RestyleResult session_restyle(^Session s, ^lexbor.Document doc, []const char8 html, ^const Options opts, ^const Invalidation inv)` — Styles `doc` again after the changes `inv` describes (the first call, or…
* `void session_adopt_store(^Session s, ^computed.StyleStore st)` — Takes back the style store a layout grew (layout appends the styles of…
* `ref []char8 ua_text()` — The UA sheet's text, from the generated line table.
* `void collect_host_sheets(^Engine e)` — Registers and walks the UA sheet and the host sheets.
* `type DocScan` — The state of the document walk for sources and HTML diagnostics.
* `void collect_document(^Engine e)` — Walks the DOM: `<style>` sheets, style="" blocks, presentational hints,…
* `void scan_document(^Engine e, ^DocScan d)` — Locates the `<style>`s and `style=""`s of the HTML (`d.pos`) and pairs…
* `void collect_scanned(^Engine e, ^DocScan d)` — The document walk of `collect_document`, over a scan.
* `void collect_element(^Engine e, ^DocScan d, lexbor.Node n)` — One element's part of `collect_document`: its HTML diagnostics, its…
* `void collect_attribute(^Engine e, ^DocScan d, lexbor.Node n)` — Parses `n`'s style="" (HTML, SVG and MathML elements), when it has one.
* `bool is_html_element(lexbor.Node n, []const char8 name)` — Whether `n` is an HTML element named `name`.
* `type Sup` — The state of evaluating one condition.
* `(bool, i32) Sup.condition(^self, i32 i, i32 end, bool positive)` — <supports-condition> in [i, end): the value and the index after it.
* `(bool, i32) Sup.in_parens(^self, i32 i, i32 end, bool positive)` — <supports-in-parens>.
* `bool Sup.decl_test(^self, syntax.Range r, bool positive)` — `( <declaration> )`.
* `bool Sup.selector_test(^self, i32 i, bool positive)` — `selector( <complex-selector> )`.
* `bool eval_supports(^Engine e, i32 sheet, syntax.Range r)` — Evaluates the `@supports` prelude `r` of sheet `sheet`; reports CSS0605…
* `ref []selectors.NamespaceDecl namespace_decls(^SheetRec r)` — The sheet's @namespace declarations as css/selectors wants them (views of…
* `type TagPos` — One start tag in the HTML: `[begin, end)` from `<` through `>`, and its…
* `ref []TagPos scan_tags([]const char8 h)` — Every start tag of `h`, in source order.
* `void correlate_tags(^Engine e, []TagPos tags, ^{u64: i32} out)` — Pairs every DOM element (tree order) with its start tag: element key →…
* `base.Span tag_span(^Engine e, []TagPos tags, ^{u64: i32} map, lexbor.Node el)` — The span of `el`'s start tag in the HTML, or NO_SPAN.
* `const [349][]const char8 UA_LINES = [ "@namespace \"http://www.w3.org/1999/xhtml\";", "@namespace svg \"http://www.w3.org/2000/svg\";", "@namespace math \"http://www.w3.org/1998/Math/MathML\";", "area, base, basefont, datalist, head, link, meta, noembed,", "noframes, param, script, style, template, title {", " display: none;", "}", "[hidden]:not([hidden=until-found i]):not(embed) {", " display: none;", "}", "[hidden=until-found i]:not(embed) {", " block-size: 0;", " min-block-size: 0;", " overflow: clip;", " overflow-clip-margin: content-box;", "}", "embed[hidden] { display: inline; height: 0; width: 0; }", "input[type=hidden i] { display: none !important; }", "@media (scripting) {", " noscript { display: none !important; }", "}", "html, body { display: block; }", "body { margin: 8px; }", "html { color: CanvasText; }", "address, blockquote, center, dialog, div, figure, figcaption, footer, form,", "header, hr, legend, listing, main, p, plaintext, pre, search, xmp {", " display: block;", "}", "blockquote, figure, listing, p, plaintext, pre, xmp {", " margin-block: 1em;", "}", "blockquote, figure { margin-inline: 40px; }", "address { font-style: italic; }", "listing, plaintext, pre, xmp {", " font-family: monospace;", " white-space: pre;", "}", "pre[wrap] { white-space: pre-wrap; }", "dialog:not([open]) { display: none; }", "dialog {", " position: absolute;", " inset-inline-start: 0;", " inset-inline-end: 0;", " width: fit-content;", " height: fit-content;", " margin: auto;", " border: solid;", " padding: 1em;", " background-color: Canvas;", " color: CanvasText;", "}", "[popover]:not(dialog[open]) { display: none; }", "[popover] {", " position: fixed;", " inset: 0;", " width: fit-content;", " height: fit-content;", " margin: auto;", " border: solid;", " padding: 0.25em;", " overflow: auto;", " color: CanvasText;", " background-color: Canvas;", "}", "slot { display: contents; }", "center { text-align: center; }", "div[align=left i] { text-align: left; }", "div[align=right i] { text-align: right; }", "div:is([align=center i], [align=middle i]) { text-align: center; }", "div[align=justify i] { text-align: justify; }", "cite, dfn, em, i, var { font-style: italic; }", "b, strong { font-weight: bolder; }", "code, kbd, samp, tt { font-family: monospace; }", "big { font-size: larger; }", "small { font-size: smaller; }", "sub { vertical-align: sub; }", "sup { vertical-align: super; }", "sub, sup { line-height: normal; font-size: smaller; }", ":link { color: #0000EE; }", ":visited { color: #551A8B; }", ":link:active, :visited:active { color: #FF0000; }", ":link, :visited { text-decoration: underline; }", ":focus-visible { outline: auto; }", "mark { background: yellow; color: black; }", "abbr[title], acronym[title] { text-decoration: dotted underline; }", "ins, u { text-decoration: underline; }", "del, s, strike { text-decoration: line-through; }", "q::before { content: open-quote; }", "q::after { content: close-quote; }", "nobr { white-space: nowrap; }", "nobr wbr { white-space: normal; }", "font[size=\"1\"], font[size=\"-2\"] { font-size: x-small; }", "font[size=\"2\"], font[size=\"-1\"] { font-size: small; }", "font[size=\"3\"], font[size=\"+0\"], font[size=\"-0\"] { font-size: medium; }", "font[size=\"4\"], font[size=\"+1\"] { font-size: large; }", "font[size=\"5\"], font[size=\"+2\"] { font-size: x-large; }", "font[size=\"6\"], font[size=\"+3\"] { font-size: xx-large; }", "font[size=\"7\"], font[size=\"+4\"] { font-size: xxx-large; }", "article, aside, h1, h2, h3, h4, h5, h6, hgroup, nav, section {", " display: block;", "}", "h1 { margin-block: 0.67em; font-size: 2.00em; font-weight: bold; }", "h2 { margin-block: 0.83em; font-size: 1.50em; font-weight: bold; }", "h3 { margin-block: 1.00em; font-size: 1.17em; font-weight: bold; }", "h4 { margin-block: 1.33em; font-size: 1.00em; font-weight: bold; }", "h5 { margin-block: 1.67em; font-size: 0.83em; font-weight: bold; }", "h6 { margin-block: 2.33em; font-size: 0.67em; font-weight: bold; }", ":is(h1, h2, h3, h4, h5, h6, p)[align=left i] { text-align: left; }", ":is(h1, h2, h3, h4, h5, h6, p)[align=right i] { text-align: right; }", ":is(h1, h2, h3, h4, h5, h6, p)[align=center i] { text-align: center; }", ":is(h1, h2, h3, h4, h5, h6, p)[align=justify i] { text-align: justify; }", "dir, dd, dl, dt, menu, ol, ul { display: block; }", "li { display: list-item; text-align: match-parent; }", "dir, dl, menu, ol, ul { margin-block: 1em; }", ":is(dir, dl, menu, ol, ul) :is(dir, dl, menu, ol, ul) {", " margin-block: 0;", "}", "dd { margin-inline-start: 40px; }", "dir, menu, ol, ul { padding-inline-start: 40px; }", "ol, ul, menu { counter-reset: list-item; }", "ol[reversed] { counter-reset: reversed(list-item); }", "ol { list-style-type: decimal; }", "dir, menu, ul { list-style-type: disc; }", ":is(dir, menu, ol, ul) :is(dir, menu, ul) { list-style-type: circle; }", ":is(dir, menu, ol, ul) :is(dir, menu, ol, ul) :is(dir, menu, ul) {", " list-style-type: square;", "}", "ol[type=\"1\"], li[type=\"1\"] { list-style-type: decimal; }", "ol[type=a s], li[type=a s] { list-style-type: lower-alpha; }", "ol[type=A s], li[type=A s] { list-style-type: upper-alpha; }", "ol[type=i s], li[type=i s] { list-style-type: lower-roman; }", "ol[type=I s], li[type=I s] { list-style-type: upper-roman; }", "ul[type=none i], li[type=none i] { list-style-type: none; }", "ul[type=disc i], li[type=disc i] { list-style-type: disc; }", "ul[type=circle i], li[type=circle i] { list-style-type: circle; }", "ul[type=square i], li[type=square i] { list-style-type: square; }", "::marker { white-space: pre; text-transform: none; }", "table {", " display: table;", " box-sizing: border-box;", " border-spacing: 2px;", " border-collapse: separate;", " text-indent: initial;", "}", "caption { display: table-caption; text-align: center; }", "colgroup { display: table-column-group; }", "col { display: table-column; }", "thead { display: table-header-group; }", "tbody { display: table-row-group; }", "tfoot { display: table-footer-group; }", "tr { display: table-row; }", "td, th { display: table-cell; }", "thead, tbody, tfoot, table > tr { vertical-align: middle; }", "tr, td, th { vertical-align: inherit; }", "td, th { padding: 1px; }", "th { font-weight: bold; }", "th { text-align: center; }", "table, td, th { border-color: gray; }", "thead, tbody, tfoot, tr { border-color: inherit; }", "table[border]:not([border=\"0\"]) { border-style: outset; border-color: inherit; }", "table[border]:not([border=\"0\"]) { border-width: 1px; }", "table[border]:not([border=\"0\"]) > tr > :is(td, th),", "table[border]:not([border=\"0\"]) > :is(thead, tbody, tfoot) > tr > :is(td, th) {", " border-width: 1px; border-style: inset; border-color: inherit;", "}", "table[align=center i] { margin-inline: auto; }", "caption[align=left i] { text-align: left; }", "caption[align=right i] { text-align: right; }", "caption[align=bottom i] { caption-side: bottom; }", ":is(video, audio, canvas, iframe, object, embed) > *,", "svg|svg > *, math|math > * {", " display: none !important;", "}", "input, textarea, select, button {", " margin: 0;", " font: 13.333333px Arial;", " color: FieldText;", " letter-spacing: normal;", " word-spacing: normal;", " line-height: normal;", " text-transform: none;", " text-indent: 0;", " display: inline-block;", " text-align: start;", " appearance: auto;", "}", "input {", " padding-block: 1px;", " padding-inline: 2px;", " border: 2px inset #767676;", " background-color: Field;", " cursor: text;", "}", "input:not([type=range i]):not([type=checkbox i]):not([type=radio i]) {", " overflow: clip !important;", " overflow-clip-margin: 0 !important;", "}", "input[type=search i] { box-sizing: border-box; }", "input[type=hidden i] { appearance: none; }", "input:is([type=checkbox i], [type=radio i]) {", " box-sizing: border-box;", " padding: 0;", " border: none;", " background-color: transparent;", " cursor: default;", "}", "input[type=checkbox i] { margin: 3px 3px 3px 4px; }", "input[type=radio i] { margin: 3px 3px 0 5px; border-radius: 50%; }", "input[type=range i] {", " margin: 2px;", " padding: 0;", " border: none;", " color: #9d968e;", " cursor: default;", "}", "input:is([type=button i], [type=submit i], [type=reset i], [type=image i]), button {", " padding-block: 1px;", " padding-inline: 6px;", " border: 2px outset #000000;", " background-color: ButtonFace;", " color: ButtonText;", " text-align: center;", " cursor: default;", " box-sizing: border-box;", "}", "input:is([type=button i], [type=submit i], [type=reset i], [type=image i]) {", " user-select: none;", " white-space: pre;", "}", "input[type=image i] { cursor: pointer; }", "textarea {", " font-family: monospace;", " padding: 2px;", " border: 1px solid #767676;", " background-color: Field;", " cursor: text;", " white-space: pre-wrap;", " overflow-wrap: break-word;", " overflow: auto;", " resize: both;", "}", "select {", " box-sizing: border-box;", " border: 1px solid #767676;", " border-radius: 0;", " background-color: ButtonFace;", " cursor: default;", " white-space: pre;", "}", "select:not(:-internal-list-box) {", " overflow: clip !important;", " overflow-clip-margin: 0 !important;", "}", "select:-internal-list-box {", " background-color: Field;", " border-radius: 2px;", " overflow-x: hidden;", " overflow-y: scroll;", " vertical-align: text-bottom;", " white-space: nowrap;", "}", "option {", " display: block;", " font-weight: normal;", " white-space: nowrap;", " min-block-size: 1.2em;", " padding-block-end: 1px;", " padding-inline: 2px;", "}", "select:not(:-internal-list-box) option { min-block-size: 24px; }", "optgroup { display: block; font-weight: bolder; }", "select:-internal-list-box optgroup option { padding-inline-start: 20px; }", "select hr { border-style: none; margin: 0.5em 0 0; }", "input:disabled, textarea:disabled {", " color: rgb(84, 84, 84);", " cursor: default;", "}", "input:disabled:not([type=checkbox i]):not([type=radio i]), textarea:disabled {", " background-color: rgba(239, 239, 239, 0.3);", " border-color: rgba(118, 118, 118, 0.3);", "}", "input[type=range i]:disabled { color: rgb(197, 197, 197); background-color: transparent; }", "input:is([type=button i], [type=submit i], [type=reset i], [type=image i]):disabled, button:disabled {", " color: rgba(16, 16, 16, 0.3);", " background-color: rgba(239, 239, 239, 0.3);", " border-color: rgba(118, 118, 118, 0.3);", "}", "select:disabled {", " color: rgb(128, 128, 128);", " opacity: 0.7;", " border-color: rgba(118, 118, 118, 0.3);", "}", "option:disabled { color: rgb(128, 128, 128); }", "::placeholder { color: #757575; }", "input::placeholder { white-space: pre; }", "label { cursor: default; }", "meter, progress { appearance: auto; box-sizing: border-box; }", "meter { display: inline-block; block-size: 1em; inline-size: 5em; vertical-align: -0.2em; }", "progress { display: inline-block; block-size: 1em; inline-size: 10em; vertical-align: -0.2em; }", "marquee {", " display: inline-block;", " text-align: initial;", " overflow: hidden !important;", "}", "hr {", " color: gray;", " border-style: inset;", " border-width: 1px;", " margin-block: 0.5em;", " margin-inline: auto;", " overflow: hidden;", "}", "hr[align=left i] { margin-left: 0; margin-right: auto; }", "hr[align=right i] { margin-left: auto; margin-right: 0; }", "hr[align=center i] { margin-left: auto; margin-right: auto; }", "hr[noshade] { border-style: solid; }", "fieldset {", " display: block;", " margin-inline-start: 2px;", " margin-inline-end: 2px;", " border: groove 2px ThreeDFace;", " padding-block-start: 0.35em;", " padding-inline-end: 0.75em;", " padding-block-end: 0.625em;", " padding-inline-start: 0.75em;", " min-inline-size: min-content;", "}", "legend {", " padding-inline-start: 2px;", " padding-inline-end: 2px;", "}", "fieldset > legend:first-of-type { inline-size: fit-content; }", "iframe, video, audio, object, embed { display: inline-block; }", "svg|svg, math|math { display: inline-block; }", "audio:not([controls]) { display: none !important; }", "img { display: inline; }", "img[alt]::before { content: attr(alt); }", "details, summary { display: block; }", "details > summary:first-of-type {", " display: list-item;", " counter-increment: list-item 0;", " list-style: disclosure-closed inside;", "}", "details[open] > summary:first-of-type {", " list-style-type: disclosure-open;", "}", "details:not([open]) > :not(summary:first-of-type) {", " display: none;", "}", ]` — The user-agent stylesheet, one line per entry (joined with '\n').
* `values.Ctx values_ctx(^Engine e, i32 sheet)` — The css/values context for parsing declarations of sheet `sheet` (css/values…
* `const i32 SUBST_LIMIT = 65536` — The substitution limit (CSS0705), in bytes of substituted text.
* `type VarBinding` — One custom property value bound in a scope.
* `type VarScope` — An element's custom properties: its own bindings, then its parent's scope.
* `type SubstResult` — A cached re-parse of substituted text: a run of `vals.out` (count -1: failed).
* `i32 custom_id(^Engine e, []const char8 name)` — The custom id of a custom property name (registered on first use).
* `i32 custom_of_spec(^Engine e, i32 si)` — The custom id of custom-property Specified `si`.
* `ref []char8 custom_name(^Engine e, i32 id)` — The name of custom id `id`, copied.
* `i32 lookup_binding(^Engine e, []VarScope scopes, []VarBinding binds, i32 scope, i32 custom)` — The binding of `custom` visible in scope `scope` (or -1 when none).
* `type VarCtx` — The state of computing one element's custom properties.
* `type Subst` — A substitution in progress: the output text and whether it failed.
* `i32 compute_customs(^Engine e, ^Cascade c, ^ref []VarScope scopes, ^ref []VarBinding binds, i32 parent_scope, []const char8 who)` — Computes the custom properties of an element whose cascade is `c`, on top…
* `i32 resolve_pending(^Engine e, ^Cascade c, i32 ei, i32 prop, ^ref []VarScope scopes, ^ref []VarBinding binds, i32 scope, []const char8 who)` — The value node for physical longhand `prop` from the Pending entry `ei`
