<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:lexbor

vendor:lexbor — Dado bindings for lexbor 3.1.0, a C library that parses
HTML into a DOM as browsers do (HTML5 tree construction), serializes and
mutates it, and parses and matches CSS selectors (Apache-2.0; see LICENSE
and NOTICE). Native targets only: a web build has no C library.

    import lexbor "vendor:lexbor"

    try lexbor.Document doc = lexbor.parse("<p id=a>Hello <b>world</b></p>") else:
        return 1
    defer lexbor.destroy(&doc)
    lexbor.Node p = lexbor.first_child(lexbor.body(&doc))
    ([]const char8 id, bool found) = lexbor.get_attr(p, "id")
    ref []char8 html = lexbor.serialize_node(p)

A `Node` is lexbor's, valid until `destroy` of its `Document`; text the
binding answers as a `[]const char8` is a view into lexbor's memory, and a
`ref []char8` is a copy from the current allocator; `node_key` names a
node as a `u64` for a package that does not import this one. html.dado
walks and reads the tree, mutate.dado changes it, serializes it and parses
fragments, and selectors.dado parses, walks and matches selector lists.

The declarations below restate lexbor's own headers (`lexbor/...`, vendored
beside this file and found through the package's include path); the emitted
C includes the real header and checks each function's type with `_Generic`
and each transparent struct's layout member by member. The implementation
is compiled once, from `lexbor_impl.c` (the amalgamation), as this
package's sidecar unit, beside `glue.c`.

Conventions:
  * `lxb_char_t` is `unsigned char`, which is `u8` here (`uint8_t` is the
    same C type). `lxb_status_t` is `unsigned int`: `#c.uint`.
    `size_t` is `#c.size_t`, `uintptr_t` (tag and namespace ids) is
    `#c.uintptr_t`.
  * Inline accessors (`lxb_inline`) have no symbol: the exported `*_noi`
    twins are bound instead.
  * The DOM node, character data and the CSS selector structures are
    transparent (their fields are read directly); every other lexbor
    object is `@incomplete` and only ever held by pointer.
  * lexbor's "interface" casts (`lxb_dom_interface_node(x)` and friends)
    are plain C pointer casts between structs that begin with one another.
    They, a pseudo-class's `void *` argument and the two callback APIs
    (serialization, selector matching) are written in C, in `glue.c`, and
    bound below with typed pointers, so no wrapper converts a `rawptr`.

## Declarations

302 declarations, 206 public.

* `type @incomplete @c("lxb_html_document_t") HtmlDocument`
* `type @incomplete @c("lxb_dom_document_t") DomDocument`
* `type @incomplete @c("lxb_dom_element_t") DomElement`
* `type @incomplete @c("lxb_dom_attr_t") DomAttr`
* `type @incomplete @c("lxb_html_head_element_t") HtmlHeadElement`
* `type @incomplete @c("lxb_html_body_element_t") HtmlBodyElement`
* `type @incomplete @c("lxb_dom_text_t") DomText`
* `type @incomplete @c("lxb_html_parser_t") HtmlParser`
* `enum @c("lxb_dom_node_type_t") node_type` — `lxb_dom_node_type_t`.
* `type @c("lxb_dom_event_target_t") DomEventTarget` — `struct lxb_dom_event_target` (dom/interfaces/event_target.h).
* `type @c("lxb_dom_node_t") DomNode` — `struct lxb_dom_node` (dom/interfaces/node.h). lexbor is built without…
* `type @c("lexbor_str_t") LexborStr` — `lexbor_str_t` (core/str.h).
* `type @c("lxb_dom_character_data_t") DomCharacterData` — `struct lxb_dom_character_data` (text, comment, CDATA and processing…
* `const i32 LXB_TAG__UNDEF` — Tag ids (`lxb_tag_id_enum_t`, tag/const.h): enumerators, so C's `int`.
* `const i32 LXB_TAG__TEXT`
* `const i32 LXB_TAG__DOCUMENT`
* `const i32 LXB_TAG__EM_COMMENT`
* `const i32 LXB_TAG__EM_DOCTYPE`
* `const i32 LXB_TAG_HTML`
* `const i32 LXB_TAG_HEAD`
* `const i32 LXB_TAG_BODY`
* `const i32 LXB_TAG_STYLE`
* `const i32 LXB_TAG_TEMPLATE`
* `const i32 LXB_TAG_SCRIPT`
* `const i32 LXB_TAG_LINK`
* `const i32 LXB_TAG__LAST_ENTRY`
* `const i32 LXB_NS__UNDEF` — Namespace ids (`lxb_ns_id_enum_t`, ns/const.h).
* `const i32 LXB_NS_HTML`
* `const i32 LXB_NS_MATH`
* `const i32 LXB_NS_SVG`
* `const i32 LXB_NS_XLINK`
* `const i32 LXB_NS_XML`
* `const i32 LXB_NS_XMLNS`
* `type @incomplete @c("lxb_css_parser_t") CssParser`
* `type @incomplete @c("lxb_css_memory_t") CssMemory`
* `type @incomplete @c("lxb_css_selectors_t") CssSelectorsState`
* `type @incomplete @c("lxb_css_log_t") CssLog`
* `type @incomplete @c("lxb_css_syntax_tokenizer_t") CssTokenizer`
* `enum @c("lxb_css_selector_type_t") selector_type` — `lxb_css_selector_type_t` (css/selectors/selector.h).
* `enum @c("lxb_css_selector_combinator_t") selector_combinator` — `lxb_css_selector_combinator_t`: the combinator *in front of* a…
* `enum @c("lxb_css_selector_match_t") selector_match` — `lxb_css_selector_match_t`: the attribute selector's operator.
* `enum @c("lxb_css_selector_modifier_t") selector_modifier` — `lxb_css_selector_modifier_t`: the attribute selector's `i`/`s` flag.
* `type @c("lxb_css_selector_attribute_t") CssSelectorAttribute`
* `type @c("lxb_css_selector_pseudo_t") CssSelectorPseudo` — `data` is a `lxb_css_selector_list_t *` for :is :where :not :has…
* `cunion @c("union lxb_css_selector_u") CssSelectorU`
* `type @c("lxb_css_selector_t") CssSelector` — `struct lxb_css_selector`: one simple selector in a compound/complex…
* `type @c("lxb_css_selector_list_t") CssSelectorList` — `struct lxb_css_selector_list`: one complex selector (`first`..`last`),…
* `type @c("lxb_css_syntax_anb_t") CssAnb` — `lxb_css_syntax_anb_t` (css/syntax/anb.h).
* `type @c("lxb_css_selector_anb_of_t") CssAnbOf`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_ACTIVE` — Pseudo-class ids (`lxb_css_selector_pseudo_class_id_t`,…
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_ANY_LINK`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_BLANK`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_CHECKED`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_DISABLED`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_EMPTY`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_ENABLED`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FIRST_CHILD`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FIRST_OF_TYPE`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FOCUS`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_HOVER`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_LAST_CHILD`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_LAST_OF_TYPE`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_LINK`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_ONLY_CHILD`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_ONLY_OF_TYPE`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_OPTIONAL`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_PLACEHOLDER_SHOWN`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_READ_ONLY`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_READ_WRITE`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_REQUIRED`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_ROOT`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_CURRENT` — Pseudo-class function ids (`lxb_css_selector_pseudo_class_function_id_t`).
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_DIR`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_HAS`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_IS`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_LANG`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_LEXBOR_CONTAINS`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_NOT`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_NTH_CHILD`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_NTH_COL`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_NTH_LAST_CHILD`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_NTH_LAST_COL`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_NTH_LAST_OF_TYPE`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_NTH_OF_TYPE`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_CLASS_FUNCTION_WHERE`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_ELEMENT_AFTER` — Pseudo-element ids (`lxb_css_selector_pseudo_element_id_t`).
* `const i32 LXB_CSS_SELECTOR_PSEUDO_ELEMENT_BEFORE`
* `const i32 LXB_CSS_SELECTOR_PSEUDO_ELEMENT_MARKER`
* `type @incomplete @c("lxb_selectors_t") Selectors`
* `enum @c("lxb_selectors_opt_t") selectors_opt` — `lxb_selectors_opt_t`.
* `type Node: ^DomNode` — A DOM node (element, text, comment, document, …), owned by lexbor.
* `type Attr: ^DomAttr` — An attribute of an element, owned by lexbor.
* `type Document` — A parsed HTML document. `destroy` frees it and every `Node` in it.
* `enum i32 NodeKind` — What a node is.
* `enum i32 Namespace` — The namespace of an element.
* `!Document parse([]const char8 html)` — Parses UTF-8 HTML into a new document (full HTML5 tree construction,…
* `!Document parse_begin(bool scripting)` — Starts an incremental parse into a new, empty document. With `scripting`
* `!void parse_chunk(^Document d, []const char8 chunk)` — Feeds the next piece of the HTML (UTF-8; cut anywhere). Fails ERR_PARSE…
* `!void parse_end(^Document d)` — Ends the input: the held-back token is finished, end-of-file tree…
* `void destroy(^Document d)` — Frees the document and every node in it.
* `Node document_node(^Document d)` — The document node itself (the root of the DOM tree, kind `Doc`).
* `Node root_element(^Document d)` — The document element (`<html>`), or nil.
* `Node head(^Document d)` — The `<head>` element, or nil.
* `Node body(^Document d)` — The `<body>` element (or the frameset), or nil.
* `u64 node_key(Node n)` — A key that names `n` among the nodes of every live document: two nodes…
* `Node first_child(Node n)` — The first child, or nil.
* `Node last_child(Node n)` — The last child, or nil.
* `Node next_sibling(Node n)` — The next sibling, or nil.
* `Node prev_sibling(Node n)` — The previous sibling, or nil.
* `Node parent(Node n)` — The parent, or nil (the document node has none).
* `Node next_in_tree(Node n, Node root)` — The node after `n` in document (pre)order inside `root`'s subtree, or nil.
* `NodeKind kind(Node n)` — What kind of node `n` is.
* `bool is_element(Node n)` — Whether `n` is an element.
* `[]const char8 kind_name(NodeKind k)` — The NodeKind's name, for printing.
* `u64 tag_id(Node n)` — lexbor's tag id of an element (for text and comments, lexbor's internal…
* `bool is_html_tag(Node n, i32 tag)` — Whether `n` is an HTML-namespace element with tag id `tag` (an `LXB_TAG_*`).
* `[]const char8 local_name(Node n)` — The element's local name: lowercase for HTML elements, as written in the…
* `[]const char8 qualified_name(Node n)` — The element's qualified name, with its prefix if it has one.
* `Namespace namespace_of(Node n)` — The element's namespace.
* `[]const char8 namespace_name(Namespace ns)` — The Namespace's name, for printing.
* `Attr first_attr(Node element)` — The element's first attribute in source order, or nil.
* `Attr next_attr(Attr a)` — The attribute after `a`, or nil.
* `[]const char8 attr_name(Attr a)` — The attribute's qualified name (`class`, `xlink:href`); lowercase for HTML.
* `[]const char8 attr_local_name(Attr a)` — The attribute's local name (without a prefix).
* `[]const char8 attr_value(Attr a)` — The attribute's value, with character references decoded ("" when it was…
* `Attr find_attr(Node element, []const char8 qualified_name)` — The attribute named `qualified_name` (matched as lexbor does: ASCII…
* `([]const char8 value, bool found) get_attr(Node element, []const char8 qualified_name)` — The value of the attribute named `qualified_name`, and whether it exists.
* `[]const char8 text(Node n)` — The data of a text, comment, CDATA or processing-instruction node (a view…
* `ref []char8 child_text(Node element)` — The concatenated data of an element's text children (not descendants):
* `const i32 ERR_MEMORY = 1` — What a mutation fails with.
* `const i32 ERR_PARSE = 2` — The (chunk) parser failed or was used out of order (`parse_chunk` before…
* `const i32 ERR_NOT_ELEMENT = 3` — The node is not an element.
* `const i32 ERR_INVALID_NAME = 4` — A tag or attribute name that is empty or contains a character no HTML…
* `const i32 ERR_HIERARCHY = 5` — The insertion would break the tree: the parent cannot have children (text,…
* `const i32 ERR_NOT_CHILD = 6` — `insert_before`'s reference node is not a child of the parent.
* `const i32 ERR_WRONG_DOCUMENT = 7` — The two nodes belong to different documents.
* `ref []char8 text_content(Node n)` — DOM `textContent`, copied from the current allocator: the concatenated…
* `!void set_text_content(Node n, []const char8 text)` — DOM `textContent = text`. On an element or fragment: every child is…
* `!Attr set_attribute(Node element, []const char8 name, []const char8 value)` — Sets the attribute `name` of `element` to `value`, adding it after the…
* `!bool remove_attribute(Node element, []const char8 name)` — Removes the attribute `name` (matched as `find_attr` matches) from…
* `bool has_attribute(Node element, []const char8 name)` — Whether `element` has an attribute named `name`.
* `!Node create_element(^Document d, []const char8 local_name)` — A new element named `local_name` (lowercased) in the document's namespace…
* `!Node create_text_node(^Document d, []const char8 data)` — A new text node holding `data` (not in the tree yet).
* `!void append_child(Node parent, Node child)` — Appends `child` as the last child of `parent` (DOM `appendChild`); a child…
* `!void insert_before(Node parent, Node child, Node reference)` — Inserts `child` into `parent` just before `reference` (DOM…
* `void remove(Node n)` — Detaches `n` from its parent (DOM `remove()`); its subtree stays with it…
* `ref []char8 serialize_node(Node n)` — `n` and its subtree as HTML (DOM `outerHTML`; a text node gives its…
* `ref []char8 serialize_children(Node n)` — The children of `n` as HTML (DOM `innerHTML`). Copied.
* `ref []char8 serialize_document(^Document d)` — The whole document as HTML. Copied.
* `!ref []Node parse_fragment(^Document d, Node context, []const char8 html)` — HTML's fragment parsing algorithm (HTML §13.4, what `innerHTML`,…
* `type SelectorList: ^CssSelectorList` — A parsed selector list: the first of its complex selectors (lexbor chains…
* `type Complex: ^CssSelectorList` — One complex selector of a list (`a > b.c`).
* `type Simple: ^CssSelector` — One simple selector in a complex selector's chain (`a`, `b`, `.c`).
* `enum i32 SimpleKind` — What a simple selector is.
* `enum i32 Combinator` — The combinator in front of a simple selector. `Compound` joins two simple…
* `enum i32 AttrMatch` — An attribute selector's operator.
* `enum i32 AttrCase` — An attribute selector's case flag.
* `const u32 SP_FIELD = 0x1FF` — The mask of one specificity count (9 bits).
* `type Specificity` — A specificity's three counts.
* `u32 sp_important(u32 sp)` — The !important flag of a packed specificity (`lxb_css_selector_sp_i`).
* `u32 sp_style(u32 sp)` — The style-attribute flag (`lxb_css_selector_sp_s`).
* `u32 sp_a(u32 sp)` — The id count (`lxb_css_selector_sp_a`).
* `u32 sp_b(u32 sp)` — The class/attribute/pseudo-class count (`lxb_css_selector_sp_b`).
* `u32 sp_c(u32 sp)` — The type/pseudo-element count (`lxb_css_selector_sp_c`).
* `u32 sp_pack(u32 a, u32 b, u32 c)` — Packs (a, b, c), each saturated at 511.
* `Specificity unpack(u32 sp)` — The three counts of a packed specificity.
* `u32 sp_add(u32 x, u32 y)` — The sum of two packed specificities (flags dropped), saturating per count.
* `type SelectorParser` — A reusable lexbor CSS parser with one selectors state and one memory pool.
* `type Parsed` — The outcome of `parse_selector_list`.
* `!SelectorParser parser_create()` — Makes a parser. Fails 1 when lexbor cannot allocate or initialise it.
* `void parser_destroy(^SelectorParser p)` — Frees the parser and every selector list it parsed.
* `Parsed parse_selector_list(^SelectorParser p, []const char8 text)` — Parses `text` (a style rule's prelude) as a <selector-list>.
* `ref []char8 serialize(SelectorList list)` — lexbor's own serialization of a list (normalised: `a>b` is "a > b").
* `Complex first_complex(SelectorList list)` — The first complex selector of a list (the list handle itself), or nil.
* `Complex next_complex(Complex c)` — The next complex selector of the same list, or nil.
* `i32 complex_count(SelectorList list)` — How many complex selectors a list has.
* `Simple first_simple(Complex c)` — The leftmost simple selector of a complex selector.
* `Simple last_simple(Complex c)` — The rightmost simple selector (the subject's last one).
* `Simple next_simple(Simple s)` — The next simple selector to the right, or nil.
* `Simple prev_simple(Simple s)` — The previous simple selector to the left, or nil.
* `u32 lexbor_specificity(Complex c)` — The specificity lexbor computed for a complex selector.
* `SimpleKind simple_kind(Simple s)` — What a simple selector is.
* `[]const char8 simple_kind_name(SimpleKind k)` — The SimpleKind's name, for printing.
* `Combinator combinator_before(Simple s)` — The combinator in front of `s`.
* `[]const char8 combinator_text(Combinator c)` — The Combinator as CSS writes it ("" for Compound, " " for Descendant).
* `[]const char8 simple_name(Simple s)` — The name in a simple selector: the tag, id, class or attribute name, or…
* `([]const char8 prefix, bool has) simple_namespace(Simple s)` — Whether a type, universal or attribute selector carries a namespace…
* `u32 pseudo_id(Simple s)` — The lexbor id of a pseudo-class, pseudo-class function or pseudo-element…
* `SelectorList pseudo_args(Simple s)` — The selector-list argument of :is() :where() :not() :has() :current(), or…
* `(i64 a, i64 b, bool ok) nth_anb(Simple s)` — The An+B of an :nth-*() pseudo-class; `ok` false for anything else.
* `AttrMatch attr_match(Simple s)` — An attribute selector's operator (`Exists` for `[a]`).
* `[]const char8 attr_match_text(AttrMatch m)` — An attribute selector's operator as CSS writes it ("" for Exists).
* `[]const char8 attr_selector_value(Simple s)` — An attribute selector's value (unescaped), "" for `[a]`.
* `AttrCase attr_case(Simple s)` — An attribute selector's `i`/`s` flag.
* `enum i32 PseudoElement` — Which pseudo-element a selector targets.
* `[]const char8 pseudo_element_name(PseudoElement p)` — The PseudoElement's name, for printing.
* `PseudoElement simple_pseudo_element(Simple s)` — The pseudo-element a simple selector names, by lexbor id (None when `s` is…
* `u32 specificity_of(Complex c)` — The specificity of one complex selector by Selectors 4 §17: ids → a;…
* `u32 max_specificity(SelectorList list)` — The largest specificity among a list's complex selectors.
* `type Matcher` — A reusable lexbor selector engine.
* `type Match` — The outcome of `match`.
* `!Matcher matcher_create()` — Makes a matcher. Fails 1 when lexbor cannot allocate or initialise it.
* `void matcher_destroy(^Matcher m)` — Frees the matcher.
* `Match match(^Matcher m, Node element, SelectorList list)` — Matches `list` against one element. lexbor's pseudo-element arm always…
* `bool match_complex(^Matcher m, Node element, Complex c)` — Matches one complex selector of a list against one element (the others…
* `ref []Node find_all(^Matcher m, Node root, SelectorList list)` — Every element in `root`'s subtree (root included when it is an element)
