<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/styletree

package styletree — the styled tree: what the cascade (style) produces and
layout consumes.

A flat, index-linked tree (ARCHITECTURE.md conventions: `i32` indices, -1 =
none). Every node is one of:

- **Element**: an element that the cascade styled. `style` indexes the
  document's `computed.StyleStore.styles`. Element facts layout needs are
  flags (`FLAG_ROOT`, `FLAG_BODY`, …).
- **Text**: a DOM text node. Its text is owned by the tree (`text_begin`,
  `text_len` into `Tree.text`). Its `style` is its parent's style index (text
  has no style of its own: CSS styles text through its parent), copied when
  the node is added.
- **Before** / **After**: a `::before` / `::after` pseudo-element whose
  `content` computed to something other than none/normal. `style` is the
  pseudo-element's own ComputedStyle. The cascade has already turned the
  `content` items (strings, counters, quotes, attr()) into children: Text
  nodes (and, should it want to, Elements). It is the first (Before) or last
  (After) child of its originating element.
- **Marker**: a `::marker` of a list item (`display: list-item`). `style` is
  the marker's ComputedStyle and the marker text (the counter rendered in its
  counter style plus suffix, or the `content`/string value) is the node's
  own text. It is the first child of its list item. A list item with no
  Marker child has no marker (list-style-type: none, or content: none).

Children are in document order: Marker, Before, the DOM children, After.
Replaced elements: the cascade sets `FLAG_REPLACED` on every `<img>`; its
image (state, natural size, the document's image index) is filled in by
veneer before each layout (`Tree.replaced`, replaced.dado). An `<img>`
whose image is not available renders as an ordinary inline with its alt
text, which arrives as a UA `::before` text child.

## Declarations

41 declarations, 39 public.

* `enum u8 ControlKind`
* `const u16 CTRL_NATIVE = 1` — Effective appearance auto: paint draws the native parts.
* `const u16 CTRL_NATIVE_FRAME = 2` — And the native frame (not author-styled; text fields, textarea, buttons, select).
* `const u16 CTRL_SPIN = 4` — Number with a spin box (appearance auto, not textfield).
* `const u16 CTRL_RENDERED_LEGEND = 8` — A rendered legend of a fieldset (on the element node of the legend).
* `const u16 CTRL_WRAP = 16` — Textarea wraps (wrap != off and white-space wraps).
* `type Control`
* `const u8 OPT_GROUP_LABEL = 1`
* `const u8 OPT_DISABLED = 2`
* `const u8 OPT_IN_GROUP = 4`
* `const u8 OPT_SEPARATOR = 8`
* `type ControlOption`
* `i32 add_control(^Tree t, i32 node, Control c)` — Adds control `c` for element node `node` (sets the node's `control`); answers its index.
* `i32 add_option(^Tree t, ControlOption o, []const char8 label)` — Adds an option (its label copied into Tree.text); answers its index.
* `i32 add_control_text(^Tree t, []const char8 s)` — Copies `s` into `Tree.text`; answers its first byte (for Control's placeholder and label spans).
* `[]const char8 placeholder_of(^const Tree t, i32 ci)` — The placeholder text of control `ci` (a view into `t.text`).
* `[]const char8 label_of(^const Tree t, i32 ci)` — The input button label of control `ci` (a view into `t.text`).
* `[]const char8 option_label(^const Tree t, i32 oi)` — The label of option `oi` (a view into `t.text`).
* `i32 control_of(^const Tree t, i32 node)` — The control of element node `node`, or -1.
* `enum u8 ReplacedState` — The state of a replaced element's image.
* `type Replaced` — One replaced element: its node, the image's state, its index in the…
* `i32 replaced_of(^const Tree t, i32 node)` — The index in `t.replaced` of node `node`'s entry, or -1.
* `bool is_replaced_box(^const Tree t, i32 node)` — Whether node `node` is a replaced element whose image is to be drawn…
* `enum u8 NodeKind` — What a node is.
* `const u16 FLAG_ROOT = 1` — The root element (`<html>`): the principal box is the root box and…
* `const u16 FLAG_BODY = 2` — The HTML `<body>` element that is a child of the root: its `overflow`
* `const u16 FLAG_REPLACED = 4` — A replaced element (`<img>`, `<canvas>`): see `Tree.replaced`.
* `const u16 FLAG_BR = 8` — The element is an HTML `<br>`; informational (the UA sheet expresses its…
* `type Node` — One node of the styled tree.
* `type Tree` — The styled tree of one document.
* `Tree new_tree()` — An empty tree.
* `i32 add_element(^Tree t, i32 parent, i32 style, []const char8 tag = "", u16 flags = 0, lexbor.Node dom = nil)` — Adds an element as the last child of `parent` (-1 for the root element)
* `i32 add_text(^Tree t, i32 parent, []const char8 text)` — Adds a text node (its text copied) as the last child of `parent`, styled by…
* `i32 add_pseudo(^Tree t, i32 parent, NodeKind kind, i32 style)` — Adds a ::before (`kind` Before) or ::after (`kind` After) pseudo-element…
* `i32 add_marker(^Tree t, i32 parent, i32 style, []const char8 text)` — Adds the ::marker of list item `parent` with ComputedStyle `style` and its…
* `[]const char8 text_of(^const Tree t, i32 node)` — The text of a Text or Marker node, as a view into `t.text` (valid until the tree grows).
* `[]const char8 tag_of(^const Tree t, i32 node)` — The tag name of an Element node (empty for others), as a view.
* `i32 count(^const Tree t)` — How many nodes the tree holds.
* `bool has_own_style(^const Tree t, i32 node)` — Whether `node` is an element or a ::before/::after/::marker (a node with a style of its own).
