<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/css/selectors

Selector dependencies on form control state: which
kinds of control state change can change what a rule set matches, so live
knows when a form edit needs a restyle (style/ reads them).

## Declarations

185 declarations, 98 public.

* `const u32 DEP_VALUE = 1` — :valid :invalid :user-valid :user-invalid :placeholder-shown :blank :in-range :out-of-range…
* `const u32 DEP_CHECKED = 2` — :checked :indeterminate…
* `const u32 DEP_OPEN = 4` — :open…
* `u32 pseudo_dependency(Pseudo p)` — The DEP_* bit of one pseudo-class (0: none).
* `u32 form_dependencies(^Selectors sel, i32 list)` — The DEP_* bits of the selector list `list` of `sel` (nested lists of…
* `lexbor.Node parent_element(lexbor.Node n)` — The parent element, or nil (also for the root, whose parent is the document).
* `lexbor.Node prev_element(lexbor.Node n)` — The previous element sibling, or nil.
* `lexbor.Node next_element(lexbor.Node n)` — The next element sibling, or nil.
* `lexbor.Node first_element_child(lexbor.Node n)` — The first element child, or nil.
* `lexbor.Node next_element_in(lexbor.Node n, lexbor.Node root)` — The next element after `n` in tree order inside `root`'s subtree, or nil.
* `bool is_ancestor(lexbor.Node a, lexbor.Node n)` — Whether `a` is a proper ancestor of `n`.
* `bool is_inclusive_ancestor(lexbor.Node a, lexbor.Node n)` — Whether `a` is `n` or one of its ancestors.
* `lexbor.Node tree_root(lexbor.Node n)` — The topmost node above `n` (the document node, for a node in a document).
* `bool is_root_element(lexbor.Node n)` — Whether `n` is the root element (its parent is the document node).
* `bool is_html_element(lexbor.Node n)` — Whether `n` is an HTML-namespace element.
* `bool is_html(lexbor.Node n, []const char8 name)` — Whether `n` is the HTML element `name` (lowercase).
* `([]const char8 value, bool found) attr(lexbor.Node el, []const char8 name)` — The attribute with qualified name `name` (exact; HTML attribute names…
* `bool has_attr(lexbor.Node el, []const char8 name)` — Whether the element has the attribute `name`.
* `[]const char8 attr_or_empty(lexbor.Node el, []const char8 name)` — The value of attribute `name`, "" when absent.
* `u64 key_of(lexbor.Node n)` — The node's address, as a map key.
* `enum i32 KeyKind` — The bucket a complex selector goes in.
* `type RuleKey` — A rule key: kind and the key's text in the store's pool (empty for Universal).
* `RuleKey rule_key(^Selectors s, i32 c)` — The key of complex selector `c`: the rightmost compound's id if it has…
* `type IndexEntry` — One indexed complex selector, with the caller's payload (e.g. the rule's…
* `type Candidate` — A candidate for an element: a complex selector and its payload.
* `type RuleIndex` — Complex selectors bucketed by `rule_key`. Buckets keep insertion order,…
* `void RuleIndex.add(^self, i32 c, i32 payload)` — Adds complex selector `c` with `payload`.
* `void RuleIndex.add_list(^self, i32 l, i32 payload)` — Adds every complex selector of list `l` with `payload`.
* `void RuleIndex.candidates(^self, lexbor.Node el, ^ref []Candidate out)` — Appends to `out` every indexed complex selector that may match `el`
* `void RuleIndex.free(^self)`
* `RuleIndex rule_index(^Selectors sel)` — An empty index over the selectors of `sel`.
* `const bool EMPTY_IGNORES_WHITESPACE = true` — Selectors 4 (Editor's Draft) §14.2: ":empty represents an element that has…
* `type MatchContext` — What the host supplies, and per-document caches. Make one with…
* `void MatchContext.free(^self)` — Frees the lists and caches. Not needed under a document arena.
* `MatchContext context(^Selectors sel)` — A context for matching selectors of `sel` with no host state.
* `type ListMatch` — The answer of `match_list`.
* `bool matches(^MatchContext ctx, i32 c, lexbor.Node el)` — Whether complex selector `c` matches element `el` (for a pseudo-element…
* `ListMatch match_list(^MatchContext ctx, i32 l, lexbor.Node el, PseudoElement which = PseudoElement.None)` — Whether list `l` matches `el` for pseudo-element `which` (None: the…
* `bool matches_any(^MatchContext ctx, i32 l, lexbor.Node el)` — Whether any complex selector of list `l` matches `el` (pseudo-element…
* `bool has_token([]const char8 list, []const char8 token, bool ci)` — Whether the whitespace-separated list `list` contains `token`.
* `bool anb_matches(i32 a, i32 b, i32 pos)` — Whether An+B matches the 1-based position `pos`: pos = a·n + b for some n ≥ 0.
* `[]const char8 element_language(^MatchContext ctx, lexbor.Node el)` — HTML §3.2.6.2: the language of an element is that of the nearest…
* `bool lang_matches([]const char8 range, []const char8 tag)` — Selectors 4 §7.2: a language range matches a tag by RFC 4647 §3.3.2…
* `lexbor.Node resolve_target(lexbor.Node root, []const char8 fragment)` — HTML §7.4.6.4 "find a potential indicated element": the first element in…
* `[]const char8 document_language(lexbor.Node root)` — HTML §4.2.5.3 "pragma-set default language": the `content` of the last…
* `enum i32 Combinator` — How a compound is joined to the compound on its left.
* `enum i32 SimpleKind` — What a simple selector is.
* `enum i32 NsMatch` — The namespace an element or attribute must be in.
* `enum i32 AttrOp` — The matcher of an attribute selector.
* `enum i32 AttrCase` — The case-sensitivity flag of an attribute selector.
* `enum i32 PseudoElement` — The pseudo-element a complex selector selects.
* `type Specificity: u32` — A packed specificity (a, b, c): `a << 20 | b << 10 | c`, each component…
* `Specificity specificity(i32 a, i32 b, i32 c)` — The specificity (a, b, c) packed; each component saturates at 1023.
* `i32 spec_a(Specificity s)` — The `a` (id) component.
* `i32 spec_b(Specificity s)` — The `b` (class, attribute, pseudo-class) component.
* `i32 spec_c(Specificity s)` — The `c` (type, pseudo-element) component.
* `Specificity spec_add(Specificity x, Specificity y)` — Component-wise sum, each saturating.
* `Specificity spec_max(Specificity x, Specificity y)` — The larger of two specificities.
* `type Simple` — One simple selector. Which slots mean something depends on `kind`.
* `type Compound` — A compound selector: simple selectors with no combinator between them.
* `type Complex` — A complex selector: compounds joined by combinators.
* `type SelectorList` — A selector list.
* `type TextRef: (i32 begin, i32 len)` — A `(begin, len)` reference into the store's pool.
* `type Selectors` — Every parsed selector of a document (or stylesheet). See the file comment.
* `[]const char8 Selectors.text(^self, i32 begin, i32 len)` — Pool text at (begin, len).
* `i32 Selectors.intern(^self, []const char8 t)` — Copies `t` into the pool; answers its begin.
* `i32 Selectors.intern_lower(^self, []const char8 t)` — Copies `t` ASCII-lowercased into the pool; answers its begin.
* `SelectorList Selectors.list(^self, i32 l)` — The list at index `l`.
* `i32 Selectors.complex_of(^self, i32 l, i32 i)` — The index (in `complexes`) of the `i`th complex selector of list `l`.
* `Specificity Selectors.complex_specificity(^self, i32 c)` — The specificity of complex selector `c`.
* `PseudoElement Selectors.complex_element(^self, i32 c)` — The pseudo-element complex selector `c` selects.
* `Specificity Selectors.list_max_specificity(^self, i32 l)` — The largest specificity among the complex selectors of list `l`
* `void Selectors.free(^self)` — Frees every array. Not needed under a document arena.
* `char8 ascii_lower(char8 c)` — `c` ASCII-lowercased.
* `bool equal_ci([]const char8 a, []const char8 b)` — Whether `a` and `b` are equal ignoring ASCII case.
* `bool is_ws(char8 c)` — Whether `c` is CSS/HTML ASCII whitespace (space, tab, LF, FF, CR).
* `enum i32 Pseudo` — Every known pseudo-class.
* `enum i32 ArgKind` — What a functional pseudo-class takes.
* `enum i32 Family` — How the subset treats a pseudo-class.
* `type PseudoClassInfo` — One pseudo-class name.
* `const [75]PseudoClassInfo PSEUDO_CLASSES = [ PseudoClassInfo("is", true, Pseudo.Is, ArgKind.Forgiving, Family.Matched), PseudoClassInfo("where", true, Pseudo.Where, ArgKind.Forgiving, Family.Matched), PseudoClassInfo("not", true, Pseudo.Not, ArgKind.List, Family.Matched), PseudoClassInfo("has", true, Pseudo.Has, ArgKind.Relative, Family.Matched), PseudoClassInfo("root", false, Pseudo.Root, ArgKind.Nothing, Family.Matched), PseudoClassInfo("empty", false, Pseudo.Empty, ArgKind.Nothing, Family.Matched), PseudoClassInfo("first-child", false, Pseudo.FirstChild, ArgKind.Nothing, Family.Matched), PseudoClassInfo("last-child", false, Pseudo.LastChild, ArgKind.Nothing, Family.Matched), PseudoClassInfo("only-child", false, Pseudo.OnlyChild, ArgKind.Nothing, Family.Matched), PseudoClassInfo("nth-child", true, Pseudo.NthChild, ArgKind.AnBOf, Family.Matched), PseudoClassInfo("nth-last-child", true, Pseudo.NthLastChild, ArgKind.AnBOf, Family.Matched), PseudoClassInfo("first-of-type", false, Pseudo.FirstOfType, ArgKind.Nothing, Family.Matched), PseudoClassInfo("last-of-type", false, Pseudo.LastOfType, ArgKind.Nothing, Family.Matched), PseudoClassInfo("only-of-type", false, Pseudo.OnlyOfType, ArgKind.Nothing, Family.Matched), PseudoClassInfo("nth-of-type", true, Pseudo.NthOfType, ArgKind.AnB, Family.Matched), PseudoClassInfo("nth-last-of-type", true, Pseudo.NthLastOfType, ArgKind.AnB, Family.Matched), PseudoClassInfo("nth-col", true, Pseudo.NthCol, ArgKind.AnB, Family.Column), PseudoClassInfo("nth-last-col", true, Pseudo.NthLastCol, ArgKind.AnB, Family.Column), PseudoClassInfo("lang", true, Pseudo.Lang, ArgKind.Lang, Family.Matched), PseudoClassInfo("dir", true, Pseudo.Dir, ArgKind.Dir, Family.Matched), PseudoClassInfo("any-link", false, Pseudo.AnyLink, ArgKind.Nothing, Family.Matched), PseudoClassInfo("link", false, Pseudo.Link, ArgKind.Nothing, Family.Matched), PseudoClassInfo("visited", false, Pseudo.Visited, ArgKind.Nothing, Family.Visited), PseudoClassInfo("local-link", false, Pseudo.LocalLink, ArgKind.Nothing, Family.Never), PseudoClassInfo("target", false, Pseudo.Target, ArgKind.Nothing, Family.Matched), PseudoClassInfo("target-within", false, Pseudo.TargetWithin, ArgKind.Nothing, Family.Matched), PseudoClassInfo("scope", false, Pseudo.Scope, ArgKind.Nothing, Family.Matched), PseudoClassInfo("hover", false, Pseudo.Hover, ArgKind.Nothing, Family.UserAction), PseudoClassInfo("active", false, Pseudo.Active, ArgKind.Nothing, Family.UserAction), PseudoClassInfo("focus", false, Pseudo.Focus, ArgKind.Nothing, Family.UserAction), PseudoClassInfo("focus-visible", false, Pseudo.FocusVisible, ArgKind.Nothing, Family.UserAction), PseudoClassInfo("focus-within", false, Pseudo.FocusWithin, ArgKind.Nothing, Family.UserAction), PseudoClassInfo("current", false, Pseudo.Current, ArgKind.Nothing, Family.Never), PseudoClassInfo("current", true, Pseudo.CurrentOf, ArgKind.Compounds, Family.Never), PseudoClassInfo("past", false, Pseudo.Past, ArgKind.Nothing, Family.Never), PseudoClassInfo("future", false, Pseudo.Future, ArgKind.Nothing, Family.Never), PseudoClassInfo("playing", false, Pseudo.Playing, ArgKind.Nothing, Family.Never), PseudoClassInfo("paused", false, Pseudo.Paused, ArgKind.Nothing, Family.Never), PseudoClassInfo("seeking", false, Pseudo.Seeking, ArgKind.Nothing, Family.Never), PseudoClassInfo("buffering", false, Pseudo.Buffering, ArgKind.Nothing, Family.Never), PseudoClassInfo("stalled", false, Pseudo.Stalled, ArgKind.Nothing, Family.Never), PseudoClassInfo("muted", false, Pseudo.Muted, ArgKind.Nothing, Family.Never), PseudoClassInfo("volume-locked", false, Pseudo.VolumeLocked, ArgKind.Nothing, Family.Never), PseudoClassInfo("enabled", false, Pseudo.Enabled, ArgKind.Nothing, Family.Matched), PseudoClassInfo("disabled", false, Pseudo.Disabled, ArgKind.Nothing, Family.Matched), PseudoClassInfo("read-only", false, Pseudo.ReadOnly, ArgKind.Nothing, Family.Matched), PseudoClassInfo("read-write", false, Pseudo.ReadWrite, ArgKind.Nothing, Family.Matched), PseudoClassInfo("placeholder-shown", false, Pseudo.PlaceholderShown, ArgKind.Nothing, Family.Matched), PseudoClassInfo("default", false, Pseudo.Default, ArgKind.Nothing, Family.Matched), PseudoClassInfo("checked", false, Pseudo.Checked, ArgKind.Nothing, Family.Matched), PseudoClassInfo("indeterminate", false, Pseudo.Indeterminate, ArgKind.Nothing, Family.Matched), PseudoClassInfo("blank", false, Pseudo.Blank, ArgKind.Nothing, Family.Matched), PseudoClassInfo("valid", false, Pseudo.Valid, ArgKind.Nothing, Family.Matched), PseudoClassInfo("invalid", false, Pseudo.Invalid, ArgKind.Nothing, Family.Matched), PseudoClassInfo("in-range", false, Pseudo.InRange, ArgKind.Nothing, Family.Matched), PseudoClassInfo("out-of-range", false, Pseudo.OutOfRange, ArgKind.Nothing, Family.Matched), PseudoClassInfo("required", false, Pseudo.Required, ArgKind.Nothing, Family.Matched), PseudoClassInfo("optional", false, Pseudo.Optional, ArgKind.Nothing, Family.Matched), PseudoClassInfo("user-valid", false, Pseudo.UserValid, ArgKind.Nothing, Family.Matched), PseudoClassInfo("user-invalid", false, Pseudo.UserInvalid, ArgKind.Nothing, Family.Matched), PseudoClassInfo("autofill", false, Pseudo.Autofill, ArgKind.Nothing, Family.Never), PseudoClassInfo("open", false, Pseudo.Open, ArgKind.Nothing, Family.Matched), PseudoClassInfo("modal", false, Pseudo.Modal, ArgKind.Nothing, Family.Never), PseudoClassInfo("fullscreen", false, Pseudo.Fullscreen, ArgKind.Nothing, Family.Never), PseudoClassInfo("picture-in-picture", false, Pseudo.PictureInPicture, ArgKind.Nothing, Family.Never), PseudoClassInfo("popover-open", false, Pseudo.PopoverOpen, ArgKind.Nothing, Family.Never), PseudoClassInfo("defined", false, Pseudo.Defined, ArgKind.Nothing, Family.Matched), PseudoClassInfo("host", false, Pseudo.Host, ArgKind.Nothing, Family.Never), PseudoClassInfo("host", true, Pseudo.HostOf, ArgKind.Compounds, Family.Never), PseudoClassInfo("host-context", true, Pseudo.HostContext, ArgKind.Compounds, Family.Never), PseudoClassInfo("state", true, Pseudo.State, ArgKind.Idents, Family.Never), PseudoClassInfo("has-slotted", false, Pseudo.HasSlotted, ArgKind.Nothing, Family.Never), PseudoClassInfo("active-view-transition", false, Pseudo.ActiveViewTransition, ArgKind.Nothing, Family.Never), PseudoClassInfo("active-view-transition-type", true, Pseudo.ActiveViewTransitionType, ArgKind.Idents, Family.Never), PseudoClassInfo("target-current", false, Pseudo.TargetCurrent, ArgKind.Nothing, Family.Never), ]` — Every pseudo-class name. A name that exists in both forms (`:host`,…
* `type PseudoElementInfo` — One pseudo-element name.
* `const [33]PseudoElementInfo PSEUDO_ELEMENTS = [ PseudoElementInfo("before", false, PseudoElement.Before, ""), PseudoElementInfo("after", false, PseudoElement.After, ""), PseudoElementInfo("marker", false, PseudoElement.Marker, ""), PseudoElementInfo("first-line", false, PseudoElement.None, "first-line"), PseudoElementInfo("first-letter", false, PseudoElement.None, "first-letter"), PseudoElementInfo("selection", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("placeholder", false, PseudoElement.Placeholder, ""), PseudoElementInfo("backdrop", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("file-selector-button", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("cue", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("cue", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("cue-region", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("cue-region", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("slotted", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("part", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("highlight", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("target-text", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("spelling-error", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("grammar-error", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("search-text", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("view-transition", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("view-transition-group", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("view-transition-image-pair", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("view-transition-old", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("view-transition-new", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("details-content", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("picker", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("picker-icon", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("checkmark", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("scroll-marker", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("scroll-marker-group", false, PseudoElement.None, "pseudo-element"), PseudoElementInfo("scroll-button", true, PseudoElement.None, "pseudo-element"), PseudoElementInfo("column", false, PseudoElement.None, "pseudo-element"), ]` — Every pseudo-element name (CSS Pseudo 4, Scoping, Shadow Parts, WebVTT,…
* `i32 find_pseudo_class([]const char8 name, bool functional, bool any_form = false)` — Index in PSEUDO_CLASSES of `name` (ASCII case-insensitive) in the given…
* `i32 find_pseudo_element([]const char8 name, bool functional, bool any_form = false)` — Index in PSEUDO_ELEMENTS of `name` (ASCII case-insensitive) in the given…
* `bool is_vendor_name([]const char8 name)` — Whether `name` is vendor-prefixed (`-webkit-…`, `-moz-…`, `-ms-…`, …):
* `ref [][]const char8 pseudo_class_names()` — The pseudo-class names, for "did you mean" (the caller owns the answer).
* `ref [][]const char8 pseudo_element_names()` — The pseudo-element names, for "did you mean" (the caller owns the answer).
* `type NamespaceDecl` — A namespace prefix declared by `@namespace` (`prefix` "" for the default…
* `enum i32 ListMode` — What a list being parsed is.
* `` const []const char8 FORGIVING_REASON = "`:is()` and `:where()` take a forgiving selector list: an argument that is invalid or out of the subset is dropped on its own, and the rest of the rule is kept" `` — The "why:" sentence of a problem inside `:is()`/`:where()`.
* `type Parser` — Settings and per-stylesheet state for parsing selectors out of one…
* `i32 Parser.parse_list(^self, syntax.Range r)` — Parses the selector list in tokens `r` (a style rule's prelude):
* `bool Parser.supports_selector(^self, syntax.Range r)` — Whether the tokens `r` are one complex selector that parses and is in…
* `AnB Parser.parse_anb(^self, i32 start, i32 end)` — Parses `<an+b>` starting at `start` (whitespace skipped): answers a,…
* `Parser parser(^Selectors store, ^syntax.Stylesheet sheet, ^diag.Sources sources, ^diag.List diags, []NamespaceDecl namespaces = nil)` — A parser for one stylesheet's selectors. `namespaces` are its…
* `NsMatch ns_of_uri([]const char8 uri)` — The namespace constraint of a namespace URI.
* `type AnB` — The result of parsing An+B: `next` is the index past its last token.
