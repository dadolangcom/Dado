<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/editing

package editing — contenteditable (FORMS.md "contenteditable"): the DOM selection, the editing commands over the
lexbor DOM, undo, and execCommand / queryCommandState.

Every change goes through dom/'s mutation API (dom.set_text,
dom.insert_before, dom.remove, …), so the mutation log tells style and
layout what changed: typing is a text-node change (incremental restyle
with no selector matching, the paragraph reshaped under its relayout
boundary); Enter and formatting are child-list changes. Reads use the
lexbor tree directly.

Positions (`Pos`) are DOM boundary points with *byte* offsets into a text
node's data (UTF-8), child indices otherwise; the script bindings convert
to UTF-16 code units (`utf16_offset`, `byte_offset`).

No layout here: the caret's geometry, hit-testing and visual moves
(lines, Home/End, up/down) are live/editing.dado's, which hands this
package DOM positions. Blocks are recognised by tag (`is_block`), as
editing needs to know paragraphs before style ran.

## Declarations

225 declarations, 171 public.

* `enum i32 Cmd: (InsertText, Paste, InsertParagraph, InsertLineBreak, DeleteBackward, DeleteForward, DeleteWordBackward, DeleteWordForward, Cut, Bold, Italic, Underline, RemoveFormat, UnorderedList, OrderedList)` — The editing commands.
* `Ctx context()` — The command context of the selection: its editing host (nil when the…
* `void set_preserves_spaces(lexbor.Node host, bool preserve)` — Tells editing whether `host`'s `white-space` preserves spaces (live sets…
* `[]const char8 input_type(Cmd cmd, bool plain = false)` — The inputType a command's events carry.
* `bool command(Cmd cmd, []const char8 text = "", bool user = true)` — Runs `cmd` on the selection with its events: `user` edits fire a…
* `bool history(bool redo_it, bool user = true)` — Undo (redo) with its events at the step's host (`user`: beforeinput first).
* `void focus_host(lexbor.Node host)` — `host` gained focus: the caret goes to its first position unless the…
* `void select_all(lexbor.Node host)` — Selects the contents of the focused host (Ctrl+A).
* `ref []char8 selected_text()` — The selected text (plain: `<br>` and paragraph breaks as "\n").
* `void move(bool forward, bool word, bool extend)` — Moves the caret (or the selection's focus, `extend`) by one grapheme…
* `bool command_supported([]const char8 name)` — Whether `name` is an execCommand this subset knows (queryCommandSupported).
* `bool exec_command([]const char8 name, []const char8 value = "")` — document.execCommand(name, false, value): answers whether it ran.
* `bool query_command_state([]const char8 name)` — document.queryCommandState(name): bold/italic/underline (the selection's…
* `bool query_command_enabled([]const char8 name)` — document.queryCommandEnabled(name): supported and the selection is in an…
* `ref []lexbor.Node texts_in(lexbor.Node host, Pos s, Pos e)` — The text leaves `s ..< e` touches (non-empty intersection), in order.
* `(Pos s, Pos e) split_ends(Pos s0, Pos e0)` — Splits the text nodes at the range's ends so that every text the range…
* `bool style_state(lexbor.Node host, Pos s, Pos e, u8 bit)` — Whether every text in `s ..< e` (or the caret's place, collapsed) has style `bit`.
* `(Pos s, Pos e) apply_style(lexbor.Node host, Pos s0, Pos e0, u8 bit, bool on)` — Applies (`on`) or removes style `bit` over `s ..< e` (not collapsed):
* `(Pos s, Pos e) remove_format(lexbor.Node host, Pos s0, Pos e0)` — removeFormat over `s ..< e`: every text is lifted out of the formatting…
* `ref []Para paras_in(lexbor.Node host, Pos s, Pos e)` — The paragraphs `s ..< e` touches, in order (the caret's one when collapsed).
* `bool list_state(lexbor.Node host, Pos s, Pos e, []const char8 tag)` — Whether the paragraphs of `s ..< e` are all items of `tag` lists.
* `Pos toggle_list(lexbor.Node host, Pos s, Pos e, []const char8 tag)` — insertUnorderedList / insertOrderedList (`tag` "ul" / "ol") over the…
* `type Ctx` — What a command works on: the editing host and how it edits.
* `type Para` — A run of inline siblings of `block` (`first ..= last`; nil, nil: empty).
* `const []const char8 NBSP = "\xC2\xA0"` — The U+00A0 NO-BREAK SPACE in UTF-8.
* `bool is_br(lexbor.Node n)`
* `bool is_leaf(lexbor.Node n)` — Whether `n` is a leaf (see the file comment).
* `lexbor.Node deepest_last(lexbor.Node n)` — The deepest last descendant of `n` (itself when it has no children).
* `lexbor.Node leaf_before(lexbor.Node host, Pos p)` — The last leaf before position `p` within `host`, or nil.
* `lexbor.Node leaf_after(lexbor.Node host, Pos p)` — The first leaf after position `p` within `host`, or nil.
* `Para run_around(lexbor.Node b, lexbor.Node x)` — The run of inline siblings of `b` around its child `x` (not a block).
* `Para para_of_node(lexbor.Node host, lexbor.Node n)` — The paragraph holding node `n` (inline-level) inside `host`.
* `Para para_of_pos(lexbor.Node host, Pos p)` — The paragraph holding position `p` inside `host`.
* `bool same_para(Para a, Para b)` — Whether two paragraphs are the same.
* `ref []lexbor.Node para_nodes(Para pa)` — The nodes of paragraph `pa`, in order.
* `ref []lexbor.Node para_leaves(Para pa)` — The leaves of paragraph `pa`, in order.
* `(bool empty, lexbor.Node br) para_empty(Para pa)` — Whether paragraph `pa` shows nothing but (at most) a placeholder `<br>`;…
* `bool has_content(lexbor.Node n)` — Whether `n` has a child that is not white space between blocks.
* `bool has_leaf(lexbor.Node n)` — Whether `n` holds any leaf.
* `Pos norm(Pos p)` — `p` moved into the text it touches when it is between children (Chrome's…
* `Pos first_pos(lexbor.Node n)` — The first caret position in `n`: the start of its first text leaf, or…
* `Pos last_pos(lexbor.Node n)` — The last caret position in `n`: the end of its last text leaf, or…
* `Pos para_start(Para pa)` — The first caret position of paragraph `pa`.
* `Pos para_end(Para pa)` — The last caret position of paragraph `pa` (before its terminating `<br>`).
* `void remove_text(lexbor.Node t, i32 a, i32 b)` — Removes bytes `a ..< b` of text node `t`.
* `void insert_into(lexbor.Node t, i32 at, []const char8 s)` — Inserts `s` at byte `at` of text node `t`.
* `lexbor.Node split_text(lexbor.Node t, i32 at)` — Splits text node `t` at byte `at` (0 < at < length): `t` keeps the start;…
* `void insert_node_at(Pos p, lexbor.Node n)` — Inserts node `n` at position `p` (a text position splits the text);…
* `lexbor.Node clone_shallow(lexbor.Node el)` — A shallow copy of element `el`: same tag, same attributes but `id`.
* `i32 split_to(Pos p, lexbor.Node stop)` — Splits the ancestors of `p` up to (not including) `stop`: answers the…
* `void unwrap(lexbor.Node el)` — Replaces element `el` by its children.
* `void lift(lexbor.Node n, lexbor.Node a)` — Takes node `n` out of its ancestor element `a` (an inline element):
* `Pos remove_empty_chain(lexbor.Node host, lexbor.Node n)` — Removes `n` (an emptied text or inline element) and the inline…
* `void remove_empty_blocks(lexbor.Node host, lexbor.Node x)` — Removes empty blocks from `x` up (not `host`): what a paragraph merge left behind.
* `i32 rebalance(lexbor.Node host, lexbor.Node t, i32 at)` — Rewrites the run of spaces (U+0020/U+00A0) of text node `t` that touches…
* `Pos settle(^Ctx c, Pos p)` — Clean-up around caret `p` after a deletion: an emptied text node and the…
* `Pos merge(lexbor.Node host, Para a, Para b)` — Moves paragraph `b`'s content to the end of paragraph `a` (which…
* `Pos delete_range(^Ctx c, Pos s0, Pos e0)` — Deletes `s ..< e` (s before e): text truncated, nodes wholly inside…
* `Pos delete_backward(^Ctx c, Pos s, Pos e, bool word)` — Backspace: the selection, else the code point (emoji cluster) or `<br>`
* `Pos delete_forward(^Ctx c, Pos s, Pos e, bool word)` — Delete: the selection, else the grapheme cluster or `<br>` after the…
* `u8 styles_at(lexbor.Node host, lexbor.Node n)` — The style bits whose elements are inclusive ancestors of `n` below `host`.
* `u8 style_bit_of(lexbor.Node el)` — The style bit element `el` applies (STYLE_*), or 0.
* `[]const char8 style_tag(u8 bit)` — The tag Chrome writes for style bit `bit` (styleWithCSS false).
* `lexbor.Node wrap(lexbor.Node n, []const char8 tag)` — Wraps node `n` in a new `tag` element; answers it.
* `void lift_style(lexbor.Node host, lexbor.Node n, u8 bit)` — Takes `n` out of every ancestor (below `host`) that applies `bit`.
* `Pos insert_text(^Ctx c, Pos s0, Pos e0, []const char8 s, u8 on, u8 off)` — Types `s` at the caret (the selection `s0 ..< e0` deleted first), with…
* `Pos insert_paragraph(^Ctx c, Pos s0, Pos e0)` — Enter (insertParagraph): splits the paragraph at the caret as Chrome…
* `Pos exit_list(lexbor.Node li)` — Enter in an empty list item: it leaves its list as `<div><br></div>`
* `Pos insert_line_break(^Ctx c, Pos s0, Pos e0)` — Shift+Enter (insertLineBreak) in a rich host: a `<br>` at the caret, and…
* `type Flat` — A paragraph's text flattened (text leaves, `<br>` as "\n"), with each…
* `Pos move_char(^Ctx c, Pos p0, bool forward)` — The caret position one grapheme cluster from `p` (forward or back),…
* `Pos move_word(^Ctx c, Pos p0, bool forward)` — The caret position one word from `p` (the text controls' word rules),…
* `(Pos start, Pos end) word_at(^Ctx c, Pos p0)` — The word around `p` (a double click): its start and end.
* `ref []char8 text_between(lexbor.Node root, Pos a, Pos b)` — The plain text of `a ..< b` (Selection.toString(), copy): text data,…
* `const i32 INDEX_SIZE = 1` — DOM IndexSizeError (an offset past the node's length).
* `const i32 INVALID_NODE = 2` — DOM InvalidNodeTypeError (a doctype as a boundary point) / no node.
* `(dom.Node anchor, i32 anchor_offset, dom.Node focus, i32 focus_offset, bool has) script_selection()` — The selection for scripts: anchor node, anchor offset, focus node, focus…
* `!void script_set_selection(dom.Node an, i32 ao, dom.Node fn, i32 fo)` — Selection.setBaseAndExtent (collapse: the same point twice). Fails…
* `void script_clear_selection()` — Selection.removeAllRanges.
* `ref []char8 script_selection_text()` — Selection.toString().
* `!ref []char8 script_range_text(dom.Node sc, i32 so, dom.Node ec, i32 eo)` — Range.toString() of `sc:so ..< ec:eo` (UTF-16 offsets).
* `!i32 script_compare(dom.Node an, i32 ao, dom.Node bn, i32 bo)` — The order of two boundary points (UTF-16 offsets): -1, 0, 1.
* `i32 script_length(dom.Node n)` — The UTF-16 length of a node (a boundary point's maximum offset).
* `i32 script_index(dom.Node n)` — The child index of a node in its parent (setStartBefore and friends).
* `bool script_is_editable(dom.Node n)` — element.isContentEditable.
* `[]const char8 script_content_editable(dom.Node n)` — element.contentEditable: "true", "false", "plaintext-only" or "inherit".
* `bool script_contains_node(dom.Node n, bool partial)` — Whether the selection's anchor or focus is inside `n` (Selection.containsNode, partly).
* `ref []char8 inner_text(dom.Node n)` — element.innerText (getter): the rendered text as Chrome builds it for…
* `!void set_inner_text(dom.Node n, []const char8 text)` — element.innerText = text: the children are replaced by text nodes and a…
* `const u8 STYLE_BOLD = 1` — Typing-style bits (bold, italic, underline).
* `const u8 STYLE_ITALIC = 2`
* `const u8 STYLE_UNDERLINE = 4`
* `const u8 GROUP_NONE = 0` — Undo coalescing groups (typing continues an open group of its kind).
* `const u8 GROUP_TYPING = 1`
* `const u8 GROUP_DELETE_BACK = 2`
* `const u8 GROUP_DELETE_FORWARD = 3`
* `enum u8 OpKind: (SetData, Insert, Remove, SetAttr, RemoveAttr)` — What a primitive mutation was.
* `type Op` — One primitive mutation (strings on the heap).
* `type Step` — One undo step: a command's mutations and the selection around it.
* `type DocState` — One document's editing state.
* `^DocState cur()` — The state of the current document (created on first use).
* `void forget(i64 doc_id)` — Drops the state of document `doc_id` (live calls it when a page closes).
* `bool has_selection()` — Whether there is a selection (rangeCount 1).
* `(Pos anchor, Pos focus) selection()` — The anchor and focus (NO_POS when there is no selection).
* `(Pos start, Pos end) range()` — The selection's start and end in tree order.
* `bool collapsed()` — Whether the selection is collapsed (or absent).
* `i64 serial()` — A selection change counter (paint and events compare it).
* `void set_selection(Pos anchor, Pos focus)` — Sets the selection (a script, a click, a command); a real change bumps…
* `void collapse_to(Pos p)` — Collapses the selection to `p`.
* `void clear_selection()` — Removes the selection (removeAllRanges).
* `Pos clamp(Pos p)` — `p` with its offset clamped to its node's length (nil node: NO_POS).
* `f32 goal_x()` — The remembered x for vertical caret moves (-1 none), and setting it.
* `void set_goal_x(f32 x)`
* `void flush_events()` — Fires the pending `selectionchange` at the document (once; live calls…
* `void begin_step(lexbor.Node host, u8 group)` — Starts recording a command's mutations at `host` (group: coalescing).
* `void end_step()` — Ends recording: a step with mutations goes on the undo stack (typing…
* `bool can_undo()` — Whether undo / redo has a step for `host` (nil: any).
* `bool can_redo()`
* `void p_set_data(lexbor.Node n, []const char8 data)` — Sets text node `n`'s data.
* `void p_insert(lexbor.Node parent, lexbor.Node n, lexbor.Node next)` — Inserts `n` into `parent` before `next` (nil: at the end), moving it if it is in a tree.
* `void p_remove(lexbor.Node n)` — Takes `n` out of its parent.
* `void p_set_attr(lexbor.Node el, []const char8 name, []const char8 value)` — Sets attribute `name` of element `el`.
* `void p_remove_attr(lexbor.Node el, []const char8 name)` — Removes attribute `name` of element `el`.
* `lexbor.Node new_element([]const char8 tag)` — A new element (not in the tree).
* `lexbor.Node new_text([]const char8 data)` — A new text node (not in the tree).
* `bool undo()` — Undoes the last step; answers whether there was one.
* `bool redo()` — Redoes the last undone step; answers whether there was one.
* `(u8 on, u8 off) typing_style()` — The typing style: bits forced on / off at the caret.
* `void set_typing_style(u8 on, u8 off)` — Sets the typing style for the caret where it is now.
* `type Pos` — A DOM boundary point: a node and an offset (bytes into a text node's…
* `const Pos NO_POS = Pos(nil, 0)` — No position.
* `bool is_text(lexbor.Node n)` — Whether `n` is a text (or CDATA) node.
* `bool is_tag(lexbor.Node n, []const char8 name)` — Whether `n` is an HTML element named `name` (lowercase).
* `[]const char8 tag_of(lexbor.Node n)` — The local name of element `n` ("" for anything else).
* `i32 length(lexbor.Node n)` — The node's length (DOM §5.2): a text node's data bytes, else its child count.
* `i32 index_of(lexbor.Node n)` — The index of `n` among its parent's children.
* `lexbor.Node child_at(lexbor.Node n, i32 i)` — The child of `n` at `i`, or nil.
* `bool contains(lexbor.Node a, lexbor.Node b)` — Whether `a` is an inclusive ancestor of `b`.
* `bool connected(lexbor.Node n)` — Whether `n` is in the document (its root is a document node).
* `lexbor.Node next_node(lexbor.Node n, lexbor.Node root)` — The next node in tree order after `n` (descending), or nil past `root`'s subtree.
* `lexbor.Node prev_node(lexbor.Node n, lexbor.Node root)` — The previous node in tree order (the deepest last descendant of the…
* `lexbor.Node next_skipping(lexbor.Node n, lexbor.Node root)` — The node after `n`'s subtree in tree order within `root`, or nil.
* `bool is_block(lexbor.Node n)` — Whether element `n` starts a paragraph of its own (a block by its tag:
* `bool is_list(lexbor.Node n)` — Whether `n` is a list (`ul`/`ol`).
* `bool has_block_child(lexbor.Node n)` — Whether `n` holds block children.
* `bool blank_text(lexbor.Node n)` — Whether text node `n` is only ASCII white space.
* `bool ignorable(lexbor.Node n)` — Whether `n` is white space between blocks (formatting the source, not content).
* `i32 ce_state(lexbor.Node el)` — The contenteditable state of element `el`: 1 true, 2 plaintext-only, 0…
* `i32 editability(lexbor.Node n)` — The editability of `n` (a text node asks its parent): 1, 2, or 0.
* `bool is_editable(lexbor.Node n)` — Whether `n` is editable (element.isContentEditable; for a text node, its parent's).
* `lexbor.Node editing_host(lexbor.Node n)` — The editing host of `n`: the outermost editable inclusive ancestor…
* `bool is_host(lexbor.Node el)` — Whether `el` is an editing host.
* `bool plaintext_only(lexbor.Node host)` — Whether host `host` is `plaintext-only`.
* `lexbor.Node block_of(lexbor.Node n, lexbor.Node host)` — The nearest block inclusive ancestor of `n` inside `host` (the host itself…
* `dom.Node handle(lexbor.Node n)` — The dom handle of `n`.
* `i32 utf16_offset(lexbor.Node n, i32 off)` — The UTF-16 offset of byte offset `off` in a text node's data (a child…
* `i32 byte_offset(lexbor.Node n, i32 units)` — The byte offset of UTF-16 offset `units` in a text node's data (a child…
* `i32 utf16_length(lexbor.Node n)` — The UTF-16 length of a node (DOM length as scripts see it).
* `lexbor.Node child_toward(lexbor.Node ancestor, lexbor.Node n)` — The child of `ancestor` that is an inclusive ancestor of `n`, or nil.
* `i32 node_order(lexbor.Node a, lexbor.Node b)` — Tree order of two nodes: -1 when `a` precedes `b`, 0 same, 1 follows.
* `i32 compare(Pos a, Pos b)` — The position of boundary point `a` relative to `b` (DOM §5.2): -1 before, 0 equal, 1 after.
* `Pos before(lexbor.Node n)` — The position before `n` (in its parent).
* `Pos after(lexbor.Node n)` — The position after `n` (in its parent).
* `bool node_inside(lexbor.Node n, Pos a, Pos b)` — Whether node `n` lies wholly inside `a ..< b` (`a` ≤ before(n), after(n) ≤ `b`).
* `i32 next_cluster([]const char8 t, i32 at)` — The grapheme cluster boundary after `at`.
* `i32 prev_cluster([]const char8 t, i32 at)` — The grapheme cluster boundary before `at` (scans from the line start: a…
* `i32 backspace_from([]const char8 t, i32 at)` — Where Backspace at `at` deletes from.
* `i32 segment_end([]const char8 t, i32 at)` — The end of the segment that starts at `at`.
* `i32 segment_start([]const char8 t, i32 at)` — The start of the segment holding byte `at` (at < len).
* `i32 word_right([]const char8 t, i32 at)` — Word move right: skip whitespace, then to the end of the next segment.
* `i32 word_left([]const char8 t, i32 at)` — Word move left: skip whitespace back, then to the start of the segment.
