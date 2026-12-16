# Spec for diag/catalog.dado's CODES table and docs/codes/*.md (generator; not shipped).
# Fields: code, sev, why, out, title, reason, key, rule, meaning, example(lang, text), does, extra_workaround
import re, os, sys

C = []
def code(code, sev, why, out, title, reason, key, rule, meaning, example, does, work=None):
    C.append(dict(code=code, sev=sev, why=why, out=out, title=title, reason=reason, key=key,
                  rule=rule, meaning=meaning, example=example, does=does, work=work))

DROP = "The declaration is dropped, exactly as a browser drops one it cannot parse (SUBSET.md rule 5): the cascade falls back to whatever else applies to the element."
SYNTAX_RULE = "Not a subset rule: this is invalid CSS, and every browser rejects it too (SUBSET.md, Diagnostics: severity **error**)."
JS_RULE = "SCRIPTING.md, *Diagnostics*: every script failure becomes a diagnostic at its source position, and the page keeps running (rule 5)."

# ---------------- CSS01xx: invalid declarations ----------------
code("CSS0101", "Error", "UnknownProperty", "No", "unknown property",
     "no CSS specification defines a property of this name, so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "The declaration names a property that no CSS specification defines: usually a typo, or a property from a draft that never shipped. When a known property name is close (Damerau-Levenshtein distance), the diagnostic suggests it.",
     ("css", "p { colr: red; }"),
     DROP,
     ["fix the name: the help line suggests the nearest known property, e.g. `colr` → `color`"])
code("CSS0102", "Error", "InvalidValue", "No", "value does not match the property's grammar",
     "the value does not match the property's grammar, so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "The property is known, but its value is not one its specification's grammar allows: a keyword the property does not take, a missing or extra component, a type in the wrong place (a `<length>` where a `<color>` goes), or components in an order the grammar does not allow.",
     ("css", "p { display: blok; margin: 1px 2px 3px 4px 5px; }"),
     DROP,
     ["write a value the grammar allows; the diagnostic quotes the component that did not match and, for a keyword, suggests the nearest one the property takes"])
code("CSS0103", "Error", "InvalidValue", "No", "empty value",
     "a declaration needs a value, so every browser drops it too", "",
     SYNTAX_RULE,
     "The declaration has a name and a colon but no value (only whitespace, comments or `!important`). A custom property (`--x:`) may be empty, so this is never reported for one.",
     ("css", "p { color: ; margin: !important; }"),
     DROP,
     ["write the value, or delete the declaration"])
code("CSS0104", "Error", "InvalidValue", "No", "`!important` where it is not allowed",
     "`!important` is not allowed in this place, so the declaration is invalid in every browser", "",
     SYNTAX_RULE,
     "`!important` is only meaningful on a property declaration in a style rule (or `style=\"\"`). In an at-rule's descriptor block (`@counter-style`, `@font-face`, `@page` descriptors) or in a `@keyframes` block, a declaration marked `!important` is invalid and dropped.",
     ("css", "@counter-style thumbs { system: cyclic !important; symbols: \"👍\"; }"),
     "The descriptor (or keyframe declaration) is dropped, as in every browser.",
     ["delete `!important`: descriptors do not cascade, so it has nothing to do"])
code("CSS0105", "Error", "UnknownProperty", "No", "unknown descriptor",
     "this at-rule defines no descriptor of this name, so every browser drops it too", "",
     SYNTAX_RULE,
     "A declaration inside an at-rule's block (`@counter-style`, `@layer` has none, …) names a descriptor that at-rule does not define, or a property where only descriptors are allowed.",
     ("css", "@counter-style stars { system: cyclic; symbol: \"*\"; }"),
     "The descriptor is dropped. If a descriptor the at-rule requires is now missing, CSS0608 follows.",
     ["fix the name: the help line suggests the nearest descriptor, e.g. `symbol` → `symbols`"])
code("CSS0106", "Error", "InvalidValue", "No", "descriptor value does not match its grammar",
     "the value does not match the descriptor's grammar, so every browser drops it too", "",
     SYNTAX_RULE,
     "A descriptor inside an at-rule (`@counter-style`'s `system`, `symbols`, `range`, `pad`, …; `@namespace`'s URL) has a value its grammar does not allow.",
     ("css", "@counter-style c { system: rotating; symbols: a b; }"),
     "The descriptor is dropped; if that leaves the at-rule invalid, CSS0608 follows.",
     ["write a value the descriptor's grammar allows"])
code("CSS0107", "Error", "InvalidValue", "No", "unknown unit",
     "no CSS specification defines this unit, so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "A number is followed by a unit that is not a CSS unit (`10pz`), or a unit of the wrong kind for the property. Every `<length>` unit of Values 4 is in (including `rlh`, `cap`, `ic`, the `s`/`l`/`d` viewport units and the `cq*` units).",
     ("css", "p { margin: 10pz; width: 3 px; }"),
     DROP,
     ["fix the unit: the help line suggests the nearest one (`pz` → `px`); a space between the number and the unit makes two tokens, so write `3px`"])
code("CSS0108", "Error", "InvalidValue", "No", "invalid math expression",
     "the math function's expression is not valid, so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "A `calc()` (or `min()`, `max()`, `clamp()`, `round()`, …) is malformed or its types do not combine: `+` and `-` need whitespace on both sides, a length cannot be multiplied by a length, `px + %` is fine but `px + deg` is not, and the result's type must be the one the property takes.",
     ("css", "p { width: calc(100%-10px); height: calc(2px * 3px); }"),
     DROP,
     ["put spaces around `+` and `-`: `calc(100% - 10px)`; multiply and divide by plain numbers only"])
code("CSS0109", "Error", "InvalidValue", "No", "unknown function",
     "no CSS specification defines this function, so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "The value calls a function that no specification defines (often a typo: `rbg()`). Functions that exist but are out of the subset are reported under their own codes: `url()` CSS0301, Color 5 CSS0302, gradients CSS0304, `<image>` functions CSS0305, Values 5 functions CSS0306.",
     ("css", "p { color: rbg(0 0 0); }"),
     DROP,
     ["fix the name: the help line suggests the nearest function, e.g. `rbg` → `rgb`"])
code("CSS0110", "Error", "InvalidValue", "No", "invalid colour",
     "this is not a `<color>`, so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "A value in a `<color>` position is not a Color 4 colour: a hex colour with a length other than 3, 4, 6 or 8 digits or a non-hex digit, an unknown colour name, or a colour function with the wrong number of arguments or mixed legacy and modern syntax (`rgb(0, 0 0)`).",
     ("css", "p { color: #ggg; background-color: grren; border-color: rgb(0, 0 0); }"),
     DROP,
     ["write a Color 4 colour: `#0f0`, a named colour (the help line suggests the nearest: `grren` → `green`), `rgb(0 0 0)` or `rgb(0, 0, 0)`"])
code("CSS0111", "Error", "InvalidValue", "No", "value out of range",
     "the value is outside the range the property allows, so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "The value has the right type but is outside the property's range: a negative `padding`, `width` or `border-width`; a `font-weight` outside 1–1000; a negative `flex-grow`; `z-index: 1.5` (it takes an `<integer>`). (A value outside the range *after* `calc()` is clamped instead, as the spec says, and not reported.)",
     ("css", "p { padding: -4px; font-weight: 1200; }"),
     DROP,
     ["write a value in range, or compute it with `max()`: `padding: max(0px, var(--p))`"])
code("CSS0112", "Error", "InvalidValue", "No", "CSS-wide keyword combined with other values",
     "a CSS-wide keyword must be a declaration's whole value, so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "`initial`, `inherit`, `unset`, `revert` and `revert-layer` stand alone: `margin: inherit 0` is invalid. They are also not allowed as a `<custom-ident>` (e.g. a `@layer` or counter name).",
     ("css", "p { margin: inherit 0; }"),
     DROP,
     ["write the keyword alone (`margin: inherit`), or set the longhands separately: `margin: 0; margin-top: inherit`"])
code("CSS0113", "Error", "InvalidValue", "No", "invalid `var()`",
     "`var()` must name a custom property (`--name`), so every browser drops the declaration too", "",
     SYNTAX_RULE,
     "A `var()` whose first argument is not a custom property name (`var(color)`), or whose fallback is malformed (an unbalanced bracket, a stray `;`), makes the declaration invalid at parse time.",
     ("css", "p { color: var(main-color); }"),
     DROP,
     ["name the custom property with its two dashes: `var(--main-color)`; a fallback follows a comma: `var(--main-color, black)`"])

# ---------------- CSS02xx: properties out ----------------
code("CSS0201", "Warning", "PropertyOut", "ForNow", "property out of the subset for now",
     "the property is out of the subset for now (SUBSET.md rule 1), so the declaration is dropped as if invalid (rule 5)", "",
     "SUBSET.md rule 1: a property is in or out, whole. Rule 5: out behaves like invalid. The property is listed as *out for now* in SUBSET.md's Properties section, or is absent from the list of properties that are in.",
     "The property is valid CSS that browsers apply, but Veneer does not implement it in this version (it is a candidate for a later one). Each out property carries a workaround key; the diagnostic's help lines come from that key.",
     ("css", ".card { text-shadow: 0 1px 2px #0003; filter: blur(2px); }"),
     DROP + " A later declaration of the same property, or one inside `@supports`, behaves as it would in a browser that does not know the property.",
     ["see the help lines: they depend on the property (e.g. `border-image`, `text-shadow`, `transform`, `filter`)",
      "the general pattern: declare the subset's fallback first, and keep the out property for browsers, or wrap it in `@supports (property: value) { … }`, which is false here"])
code("CSS0202", "Warning", "PropertyOut", "ByDesign", "property out of the subset by design",
     "the property is out of the subset by design: it has no meaning for a static renderer (SUBSET.md rule 1), so the declaration is dropped (rule 5)", "",
     "SUBSET.md rule 1 and the *out by design* group: it makes no sense for a static renderer. Rule 5: out behaves like invalid.",
     "The property is about time, interaction, navigation, printing or input (animations, transitions, `cursor`, `pointer-events`, `user-select`, `scroll-behavior`, page breaks, …). A static render has none of those, so Veneer will never implement it.",
     ("css", "a { transition: color 0.2s; cursor: pointer; }"),
     DROP + " Leaving the declaration in the stylesheet is harmless: browsers still apply it.",
     ["remove it, or keep it for browsers inside `@supports (…) { … }` so this warning is not reported"])
code("CSS0203", "Warning", "PropertyOut", "ByDesign", "vendor-prefixed property",
     "Veneer implements no vendor-prefixed properties, so the declaration is dropped (SUBSET.md rule 5)", "vendor-prefix",
     "SUBSET.md rule 1 (no vendor property is in the subset) and rule 5.",
     "The property name starts with a vendor prefix (`-webkit-`, `-moz-`, `-ms-`, `-o-`). These are not in any specification Veneer follows; most have a standard twin.",
     ("css", "div { -webkit-box-sizing: border-box; -webkit-line-clamp: 3; }"),
     DROP,
     None)
code("CSS0204", "Warning", "PropertyOut", "ForNow", "shorthand out because a longhand is out",
     "a shorthand is in exactly when all of its longhands are in (SUBSET.md rule 4), and one of this one's is out", "",
     "SUBSET.md rule 4: a shorthand is in exactly when all of its longhands are in. (A shorthand that only *resets* an out longhand to its initial value is still in.)",
     "The shorthand sets a longhand that is out of the subset to something other than its initial value, so the whole declaration is out. The diagnostic names the longhand.",
     ("css", "p { font-variant: small-caps oldstyle-nums; }"),
     DROP,
     ["set the longhands that are in one by one (e.g. `font-variant-caps: small-caps`); the help lines for the out longhand say what to do about it"])
code("CSS0205", "Note", "Info", "No", "property has no effect here",
     "the property is in, but what it acts on is out, so it changes nothing in this render", "background-image",
     "SUBSET.md rule 1 and rule 2: the property is in whole, but it acts only on something that is out everywhere (for example `<image>`, so `background-image` is always `none`).",
     "The declaration is accepted and cascades normally, but has no visible effect: `background-position`, `background-size`, `background-repeat` and `background-attachment` act on a background image, and there is none; `list-style-image` is always `none`; `scrollbar-gutter` reserves nothing with overlay scrollbars.",
     ("css", "body { background-size: cover; background-repeat: no-repeat; }"),
     "Nothing is dropped: the value is kept (it is visible to `getComputedStyle`-like queries and inheritance), and nothing is painted for it.",
     None)

# ---------------- CSS03xx: value types out ----------------
code("CSS0301", "Warning", "ValueTypeOut", "ByDesign", "`url()` is out: Veneer loads no resources",
     "`<url>` is out everywhere by design (SUBSET.md rule 2): Veneer loads no resources", "url",
     "SUBSET.md rule 2 and *Value types that are out*: `<url>` (and `<image>` through `url()`) is out by design.",
     "The declaration uses `url()` (or a bare `<url>`). Veneer never loads a resource, so any declaration that contains one is out, whatever the property: `background: url(a.png) red` is dropped as a whole, colour included.",
     ("css", "body { background: url(paper.png) #fdf6e3; }"),
     DROP + " Because the whole declaration goes, split shorthands so the parts that are in survive.",
     None)
code("CSS0302", "Warning", "ValueTypeOut", "ForNow", "Color 5 function is out",
     "Color 4 is the level, and Color 5's functions are out everywhere for now (SUBSET.md rule 2)", "color-mix",
     "SUBSET.md rule 2 and *Value types that are out*: Color 5 functions (`color-mix()`, relative colour syntax, `light-dark()`, `contrast-color()`). Rule 7: Color 4 is the level.",
     "The value uses a colour function from CSS Color 5. Every Color 4 colour is in (including `lab()`, `oklch()` and `color()`), but these are not. The help lines depend on which function it is (keys `color-mix`, `relative-color`, `light-dark`, `contrast-color`).",
     ("css", ".btn { background-color: color-mix(in srgb, #36c 80%, white); color: rgb(from #36c r g b / 50%); }"),
     DROP,
     None)
code("CSS0303", "Warning", "ValueTypeOut", "ForNow", "`attr()` with a type is out",
     "typed `attr()` (Values 5) is out everywhere for now; only the CSS 2.1 string form in `content` is in (SUBSET.md rule 2)", "attr-type",
     "SUBSET.md rule 2 and *Value types that are out*: `attr()` with a type.",
     "The value uses `attr()` with a type or a unit (`attr(data-w type(<length>))`, `attr(data-w px)`), or uses `attr()` outside `content`. The CSS 2.1 form, `content: attr(name)`, is in.",
     ("css", ".bar { width: attr(data-width type(<percentage>)); }"),
     DROP,
     None)
code("CSS0304", "Warning", "ValueTypeOut", "ForNow", "gradients are out",
     "`<image>` is out everywhere (SUBSET.md rule 2), and gradients are out for now", "gradient",
     "SUBSET.md rule 2 and *Value types that are out*: `<image>`, which covers every gradient (out for now).",
     "The value uses `linear-gradient()`, `radial-gradient()`, `conic-gradient()` or a `repeating-` form. A gradient is an `<image>`, which is out wherever it appears.",
     ("css", "header { background: linear-gradient(#3a7bd5, #00d2ff); }"),
     DROP,
     None)
code("CSS0305", "Warning", "ValueTypeOut", "ForNow", "`<image>` function is out",
     "`<image>` is out everywhere (SUBSET.md rule 2)", "image",
     "SUBSET.md rule 2 and *Value types that are out*: `<image>` (`image()`, `image-set()`, `cross-fade()`, `element()`).",
     "The value uses an `<image>` function other than `url()` or a gradient: `image()`, `image-set()` (and `-webkit-image-set()`), `cross-fade()`, `element()`, `paint()`.",
     ("css", "div { background-image: image-set(\"a.avif\" type(\"image/avif\"), \"a.jpg\"); }"),
     DROP,
     None)
code("CSS0306", "Warning", "ValueTypeOut", "ForNow", "function from a later Values level",
     "each feature follows a named specification level (SUBSET.md rule 7): Values and Units 4 is the level, and this function is newer", "values5",
     "SUBSET.md rule 7 (Values and Units 4 is the level) with rule 2 and rule 5.",
     "The value uses a function that is not in Values and Units 4 or the other specifications the subset names: `env()`, `if()`, `calc-size()`, `random()`, `progress()`, `sibling-index()`, `sibling-count()`, `anchor()`, `anchor-size()`, `first-valid()`, …",
     ("css", "main { padding-top: env(safe-area-inset-top); }"),
     DROP,
     None)

# ---------------- CSS04xx: layout modes out ----------------
code("CSS0401", "Warning", "LayoutModeOut", "ForNow", "grid layout is out",
     "layout is cut by layout mode (SUBSET.md rule 3), and grid is out for now", "grid",
     "SUBSET.md rule 3: layout is cut by layout mode, and a `display` value is in exactly when its mode is in. Grid (Grid 2) is out for now.",
     "`display: grid` or `inline-grid` (or `block grid`, `inline grid`) selects grid layout, which is out. Every grid property (`grid-template-*`, `grid-area`, `grid-column`, `grid-auto-*`, …) is reported here too. Box Alignment and `gap` are in, for flex and block layout.",
     ("css", ".cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1em; }"),
     DROP + " With no other `display`, the element keeps the one the cascade gives it otherwise (for a `<div>`, `block`).",
     None)
code("CSS0402", "Warning", "LayoutModeOut", "ForNow", "floats are out",
     "layout is cut by layout mode (SUBSET.md rule 3), and floats are out for now", "float",
     "SUBSET.md rule 3: floats (CSS 2.1 §9.5) are a layout mode, out for now.",
     "`float: left`, `right`, `inline-start` or `inline-end` floats the box, which is out (`float: none` is accepted). `clear` is reported here too.",
     ("css", "img.avatar { float: left; margin-right: 1em; }"),
     DROP + " The box stays in normal flow.",
     None)
code("CSS0403", "Warning", "LayoutModeOut", "ForNow", "table layout is out",
     "layout is cut by layout mode (SUBSET.md rule 3), and table layout is out for now", "table",
     "SUBSET.md rule 3: table layout (CSS 2.1 §17) is out for now.",
     "`display: table`, `inline-table` or any `table-*` value selects table layout. The table properties (`border-collapse`, `border-spacing`, `caption-side`, `empty-cells`, `table-layout`) are reported here too. HTML `<table>` markup gets its own note, HTM0101.",
     ("css", ".row { display: table-row; } .cell { display: table-cell; }"),
     DROP,
     None)
code("CSS0404", "Warning", "LayoutModeOut", "ForNow", "multi-column layout is out",
     "layout is cut by layout mode (SUBSET.md rule 3), and multi-column layout is out for now", "multicol",
     "SUBSET.md rule 3: multi-column layout (Multicol 1), chosen by `columns` / `column-count` / `column-width`, is out for now.",
     "The declaration sets `columns`, `column-count`, `column-width`, `column-fill`, `column-span` or `column-rule*`. (`column-gap` is in: it belongs to `gap`, which flex layout uses.)",
     ("css", "article { column-count: 2; column-rule: 1px solid #ccc; }"),
     DROP,
     None)
code("CSS0405", "Warning", "LayoutModeOut", "ForNow", "ruby layout is out",
     "layout is cut by layout mode (SUBSET.md rule 3), and ruby layout is out for now", "ruby",
     "SUBSET.md rule 3: ruby layout (Ruby 1) is out for now.",
     "`display: ruby`, `ruby-base`, `ruby-text`, `ruby-base-container` or `ruby-text-container`, and the ruby properties (`ruby-position`, `ruby-align`, `ruby-merge`, `ruby-overhang`).",
     ("css", "rt { display: ruby-text; ruby-position: over; }"),
     DROP,
     None)
code("CSS0406", "Warning", "LayoutModeOut", "ForNow", "vertical writing modes are out",
     "the writing mode is horizontal-tb, left to right; vertical writing needs vertical layout, which is out for now (SUBSET.md, Layout modes)", "writing-mode",
     "SUBSET.md, *Layout modes*, Writing mode: `writing-mode` and `text-orientation` are out for now. Logical properties that are in map through `horizontal-tb` / `ltr`.",
     "The declaration sets `writing-mode`, `text-orientation` or `text-combine-upright`.",
     ("css", "h2.side { writing-mode: vertical-rl; text-orientation: upright; }"),
     DROP,
     None)
code("CSS0407", "Warning", "LayoutModeOut", "ForNow", "bidirectional text is out",
     "Veneer lays text out left to right; `direction` and `unicode-bidi` need the Unicode bidirectional algorithm, which is out for now (SUBSET.md, Layout modes)", "bidi",
     "SUBSET.md, *Layout modes*, Writing mode: `direction` and `unicode-bidi` are out for now. (The HTML `dir` attribute is HTM0108.)",
     "The declaration sets `direction` or `unicode-bidi`. Text is laid out left to right in logical order; right-to-left scripts render in logical order too.",
     ("css", "blockquote[lang=ar] { direction: rtl; unicode-bidi: isolate; }"),
     DROP,
     None)
code("CSS0408", "Warning", "LayoutModeOut", "ForNow", "`display` value of an out layout mode",
     "a `display` value is in exactly when its layout mode is in (SUBSET.md rule 3)", "",
     "SUBSET.md rule 3.",
     "The `display` value selects a layout mode not covered by CSS0401–CSS0405: `display: math` (MathML layout), or the legacy flexbox `display: -webkit-box` / `-webkit-inline-box`. The help lines depend on the value (`webkit-box`, `svg`).",
     ("css", ".clamp { display: -webkit-box; -webkit-box-orient: vertical; }"),
     DROP,
     None)

# ---------------- CSS05xx: selectors ----------------
code("CSS0501", "Error", "Syntax", "No", "invalid selector",
     "the selector does not parse, so every browser drops the whole selector list and its rule too", "",
     "Selectors 4 (and SUBSET.md rule 6: a selector list with an invalid selector is invalid as a whole).",
     "The rule's prelude is not a valid selector list: a dangling combinator (`a >`), an empty list item (`a, , b`), a pseudo-element followed by something it cannot be (`::before span`), a malformed attribute selector, or an invalid `An+B`.",
     ("css", "nav a >, h1 { color: red; }"),
     "The rule is dropped with all of its declarations, as in every browser. The diagnostic points at the token where parsing failed.",
     ["fix the selector; when one item of a list is wrong, every item is dropped with it, so a quick fix is to move the doubtful item into a rule of its own"])
code("CSS0502", "Error", "Syntax", "No", "unknown pseudo-class",
     "no specification defines this pseudo-class, so every browser drops the selector list and its rule too", "",
     SYNTAX_RULE + " SUBSET.md rule 6 for the whole-list consequence.",
     "The selector uses `:name` (or `:name()`) that no specification defines, often a typo. Vendor-prefixed pseudo-classes are CSS0507.",
     ("css", "a:hovr { color: red; }"),
     "The rule is dropped, as in every browser.",
     ["fix the name: the help line suggests the nearest pseudo-class (`hovr` → `hover`)"])
code("CSS0503", "Error", "Syntax", "No", "unknown pseudo-element",
     "no specification defines this pseudo-element, so every browser drops the selector list and its rule too", "",
     SYNTAX_RULE + " SUBSET.md rule 6 for the whole-list consequence.",
     "The selector uses `::name` that no specification defines. Pseudo-elements that exist but are out are CSS0504; vendor-prefixed ones are CSS0507.",
     ("css", "p::befor { content: \"»\"; }"),
     "The rule is dropped, as in every browser.",
     ["fix the name: the help line suggests the nearest pseudo-element (`befor` → `before`)"])
code("CSS0504", "Warning", "SelectorOut", "ForNow", "pseudo-element out of the subset",
     "selectors are cut by family (SUBSET.md rule 6): only `::before`, `::after` and `::marker` are in", "pseudo-element",
     "SUBSET.md rule 6 and *Selectors*: every pseudo-element other than `::before`, `::after` and `::marker` is out for now.",
     "The selector uses `::first-line`, `::first-letter`, `::selection`, `::placeholder`, `::backdrop`, `::file-selector-button`, `::target-text`, `::cue`, `::part()`, `::slotted()`, … (or the CSS 2 one-colon forms `:first-line`, `:first-letter`, `:before`, `:after` — the last two are in). The help lines depend on the pseudo-element (keys `first-letter`, `first-line`, `pseudo-element`).",
     ("css", "p::first-letter, .lead { font-size: 2em; }"),
     "The whole selector list is invalid, as CSS says, and its rule is dropped: in the example `.lead` loses its style too.",
     None)
code("CSS0505", "Warning", "SelectorOut", "ForNow", "column selectors are out",
     "selectors are cut by family (SUBSET.md rule 6): the column combinator and `:nth-col()` select table and grid columns, and those layout modes are out", "column-selector",
     "SUBSET.md rule 6 and *Selectors*: the column combinator `||`, `:nth-col()` and `:nth-last-col()` are out for now.",
     "The selector uses `||`, `:nth-col()` or `:nth-last-col()`.",
     ("css", "col.price || td { text-align: right; }"),
     "The whole selector list and its rule are dropped.",
     None)
code("CSS0506", "Warning", "SelectorOut", "ForNow", "nested style rules are out",
     "CSS Nesting is out for now (SUBSET.md, At-rules)", "nesting",
     "SUBSET.md, *At-rules*: nested style rules and `&` (CSS Nesting 1) are out for now.",
     "A style rule (or a conditional group rule such as `@media`) appears inside another style rule's block, or a selector uses `&`.",
     ("css", ".card { padding: 1em; & h2 { margin: 0; } @media (width > 40em) { padding: 2em; } }"),
     "The nested rule is dropped; the declarations of the outer rule are kept. (Following CSS Syntax 3, what a browser without nesting does is to treat the nested rule as a malformed declaration; Veneer reports it as nesting instead.)",
     None)
code("CSS0507", "Warning", "SelectorOut", "ByDesign", "vendor-prefixed selector",
     "Veneer implements no vendor-prefixed pseudo-classes or pseudo-elements (SUBSET.md rule 6)", "vendor-selector",
     "SUBSET.md rule 6.",
     "The selector uses a vendor-prefixed pseudo-class or pseudo-element (`::-webkit-scrollbar`, `:-moz-focusring`, `::-ms-clear`, `::-webkit-input-placeholder`).",
     ("css", "::-webkit-scrollbar { width: 6px; }"),
     "The whole selector list and its rule are dropped.",
     None)
code("CSS0508", "Error", "Syntax", "No", "undeclared namespace prefix",
     "a namespace prefix must be declared by `@namespace`, so every browser drops the selector list and its rule too", "",
     SYNTAX_RULE + " (Selectors 4 §6.1, Namespaces 3.)",
     "The selector uses `prefix|name` but no `@namespace prefix …` rule in this stylesheet declares the prefix.",
     ("css", "svg|rect { fill: red; }"),
     "The rule is dropped, as in every browser.",
     ["declare the prefix at the top of the stylesheet: `@namespace svg url(http://www.w3.org/2000/svg);`"])
code("CSS0509", "Note", "Info", "No", "`:visited` never matches",
     "Veneer has no browsing history, so `:visited` never matches (SUBSET.md, Selectors)", "",
     "SUBSET.md, *Selectors*, location pseudo-classes: in, and `:visited` never matches.",
     "The selector is valid and in the subset, but the compound containing `:visited` can never match, so the rule (or that selector of its list) never applies.",
     ("css", "a:visited { color: purple; }"),
     "The rule is kept; it just matches no element. `:link` matches every link.",
     ["nothing to do; style `:link` (or plain `a`) for the look you want in the render"])
code("CSS0510", "Note", "Info", "No", "user-action pseudo-class matches host-supplied state",
     "`:hover`, `:active`, `:focus`, `:focus-visible` and `:focus-within` match only the state the host supplies, by default none (SUBSET.md, Selectors)", "",
     "SUBSET.md, *Selectors*, user action pseudo-classes: in, matching the host-supplied state.",
     "The selector depends on interaction state. In a static render nothing is hovered or focused unless the host's `Environment` says so. Reported once per stylesheet, at the first such selector.",
     ("css", "button:hover { background-color: #eef; }"),
     "The rule is kept and matched against the host-supplied state.",
     ["to render a state, have the host set it in the `Environment` (e.g. the hovered element), or add a class: `button:hover, button.is-hover { … }`"])
code("CSS0511", "Note", "Info", "No", "pseudo-class never matches here",
     "this pseudo-class depends on something a static render does not have, so it never matches (SUBSET.md, Selectors)", "",
     "SUBSET.md, *Selectors*: time-dimensional (`:current`, `:past`, `:future`) and resource-state (`:playing`, `:paused`, `:seeking`, `:buffering`, `:stalled`, `:muted`, `:volume-locked`) pseudo-classes are in, never matching. Shadow-tree selectors (`:host`, `:host()`, `:host-context()`) never match outside a shadow tree, and there is none.",
     "The selector is valid and in the subset, but the compound containing this pseudo-class can never match.",
     ("css", "video:playing + .caption { display: block; }"),
     "The rule is kept; it matches no element.",
     ["nothing to do; style the state you want shown with a class instead"])
code("CSS0512", "Note", "Info", "No", "`:dir(rtl)` never matches",
     "the writing mode is left to right, so `:dir(ltr)` matches every element and `:dir(rtl)` none (SUBSET.md, Selectors)", "bidi",
     "SUBSET.md, *Selectors*, linguistic pseudo-classes: `:dir(ltr)` matches everything because the writing mode is LTR. Bidi is out (CSS0407, HTM0108).",
     "The selector uses `:dir(rtl)`, which can never match here.",
     ("css", "p:dir(rtl) { text-align: right; }"),
     "The rule is kept; it matches no element.",
     None)

# ---------------- CSS06xx: at-rules ----------------
code("CSS0601", "Error", "Syntax", "No", "unknown at-rule",
     "no specification defines this at-rule, so every browser drops it and its block too", "",
     SYNTAX_RULE,
     "The stylesheet uses `@name` that no specification defines (often a typo: `@meida`). At-rules that exist but are out have their own codes (CSS0610–CSS0622).",
     ("css", "@meida (min-width: 40em) { body { margin: 2em; } }"),
     "The at-rule is dropped with everything in its block, as in every browser.",
     ["fix the name: the help line suggests the nearest at-rule (`@meida` → `@media`)"])
code("CSS0602", "Error", "Syntax", "No", "at-rule not allowed here",
     "this at-rule is not allowed in this position, so every browser ignores it too", "",
     SYNTAX_RULE + " (Cascade 5, Namespaces 3, Conditional 3.)",
     "The at-rule is valid but placed where CSS does not allow it: `@namespace` (or `@import`) after a style rule or another at-rule other than `@charset`, `@import` and `@layer` statements; `@namespace` inside `@media`; `@counter-style` inside a style rule; a `@layer` statement in a declaration block.",
     ("css", "p { color: red; }\n@namespace svg url(http://www.w3.org/2000/svg);"),
     "The at-rule is ignored, as in every browser.",
     ["move it to where it is allowed: `@namespace` (and `@layer` statements) at the top of the stylesheet, before every style rule"])
code("CSS0603", "Error", "Syntax", "No", "invalid media query",
     "the media query does not parse; Media Queries 4 makes it `not all`, so it never matches", "",
     SYNTAX_RULE + " (Media Queries 4 §3.2: a malformed query in a list becomes `not all`; the other queries in the list still count.)",
     "A query in a `@media` prelude (or a `<style media>` / host sheet's media list) is malformed: an unbalanced bracket, `and` without whitespace, a range written backwards (`(400px > width > 600px)` is fine; `(width >< 400px)` is not), `and` mixed with `or` at one level without brackets.",
     ("css", "@media screen and(max-width: 600px) { nav { display: none; } }"),
     "Only the malformed query becomes `not all`; if it was the whole list, the block never applies. The rules inside are still parsed and checked.",
     ["fix the query; for a range, `(width <= 600px)` or `(max-width: 600px)`; `and` needs a space after it"])
code("CSS0604", "Error", "Syntax", "No", "unknown media feature",
     "Media Queries 4 defines no feature of this name (or not this value for it), so the query is `not all`", "",
     SYNTAX_RULE + " (Media Queries 4: every media type and feature is in, answered by the host's environment.)",
     "A media feature in a query is not one Media Queries 4 defines (`(max-widht: 600px)`), or its value has the wrong type (`(width: red)`). A media *type* that is not known (`@media tv`) is not an error: it just does not match.",
     ("css", "@media (max-widht: 600px) { nav { display: none; } }"),
     "The query becomes `not all`.",
     ["fix the name: the help line suggests the nearest media feature (`max-widht` → `max-width`)"])
code("CSS0605", "Error", "Syntax", "No", "invalid `@supports` condition",
     "the `@supports` condition does not parse, so every browser drops the rule and its block too", "",
     SYNTAX_RULE + " (Conditional 3.)",
     "The condition is malformed: a declaration not in brackets (`@supports display: grid`), `and`/`or` mixed without brackets, `not` without brackets around its operand. (An unknown *function* in the condition, like `font-tech()`, is not an error: it is false.)",
     ("css", "@supports display: grid { .x { display: grid; } }"),
     "The `@supports` rule and its block are dropped, as in every browser.",
     ["put each declaration in brackets: `@supports (display: grid) { … }`, and bracket each side of a mixed `and`/`or`"])
code("CSS0606", "Note", "Info", "No", "`@supports` condition is always false here",
     "`@supports` answers truthfully against this subset (SUBSET.md rule 5), and the condition names something out, so it is always false here", "",
     "SUBSET.md rule 5: `@supports` answers truthfully, so `@supports (display: grid)` is false here.",
     "The condition tests a property, value or selector that is out of the subset. The block never applies here; the rules inside it are not reported (that is the point of the pattern), but this note says the condition is always false so a typo in a condition meant to be true does not go unnoticed. A `not (…)` around such a test is always true here and gets no note.",
     ("css", "@supports (display: grid) { .cards { display: grid; } }"),
     "The block is skipped, without diagnostics for its contents.",
     ["nothing to do when this is the fallback pattern; otherwise put the subset's styles outside the block (before it), as the `@supports` workaround lines elsewhere show"])
code("CSS0607", "Error", "Syntax", "No", "invalid `@layer`",
     "the `@layer` rule is malformed, so every browser drops it too", "",
     SYNTAX_RULE + " (Cascade 5 §6.4.)",
     "The `@layer` rule is misused: the statement form (`@layer a, b;`) with no name; a block form with more than one name (`@layer a, b { … }`); a name that is not a dotted `<ident>` sequence or is a CSS-wide keyword; a block form with no block.",
     ("css", "@layer base, theme { p { color: red; } }"),
     "The `@layer` rule (and, for the block form, its contents) is dropped, as in every browser.",
     ["declare the order with a statement first, then fill each layer with its own block: `@layer base, theme;` then `@layer theme { … }`"])
code("CSS0608", "Error", "InvalidValue", "No", "invalid `@counter-style`",
     "the `@counter-style` rule is invalid, so every browser ignores it too", "",
     SYNTAX_RULE + " (Counter Styles 3 §3.)",
     "The rule's name is not allowed (`none`, `decimal`, `disc`, `square`, `circle`, `disclosure-open`, `disclosure-closed`, or a CSS-wide keyword), or it lacks a descriptor its `system` requires (`symbols` for `cyclic`, `fixed`, `symbolic`, `alphabetic` and `numeric` — at least two for the last two; `additive-symbols` for `additive`; an `extends` system with `symbols`).",
     ("css", "@counter-style decimal { system: cyclic; symbols: \"•\"; }\n@counter-style abc { system: alphabetic; symbols: a; }"),
     "The rule is ignored; a `list-style-type` naming it falls back to `decimal` (CSS0706).",
     ["give it another name, and the descriptors its system needs: `system: alphabetic; symbols: a b c;`"])
code("CSS0609", "Note", "Info", "No", "`@charset` has no effect here",
     "the text is already decoded when Veneer reads it, so `@charset` changes nothing", "",
     "CSS Syntax 3 §3.2: `@charset` is only an encoding marker at the start of a stylesheet's bytes.",
     "The stylesheet contains `@charset`. In a `<style>` element or in text the host passes to the API, the text is already characters, so it has no effect (and anywhere but at the very start it is an invalid rule in browsers too).",
     ("css", "@charset \"utf-8\";\nbody { margin: 0; }"),
     "Nothing happens; the rule is ignored.",
     ["delete it"])
code("CSS0610", "Warning", "AtRuleOut", "ByDesign", "vendor-prefixed at-rule",
     "Veneer implements no vendor-prefixed at-rules", "",
     "SUBSET.md, *At-rules*: no vendor at-rule is in.",
     "The stylesheet uses a vendor-prefixed at-rule, e.g. `@-webkit-keyframes` or `@-moz-document`. Where it has a standard twin, the help line names it; that twin may be out too.",
     ("css", "@-webkit-keyframes spin { to { -webkit-transform: rotate(1turn); } }"),
     "The at-rule is dropped with its block.",
     ["delete it, or write the standard at-rule (see that at-rule's code)"])
code("CSS0611", "Warning", "AtRuleOut", "ByDesign", "`@import` is out: Veneer loads no resources",
     "`@import` is out by design: Veneer loads no resources (SUBSET.md, At-rules)", "import",
     "SUBSET.md, *At-rules*: `@import` is out by design; the host passes extra stylesheets to the API instead.",
     "The stylesheet imports another one. Veneer never fetches a file, so the imported rules are missing.",
     ("css", "@import url(theme.css) layer(theme);"),
     "The `@import` is dropped.",
     None)
code("CSS0612", "Warning", "AtRuleOut", "ByDesign", "`@font-face` is out (no longer reported)",
     "`@font-face` is in now (SUBSET.md, At-rules), so this code is no longer reported; it is kept because codes are never reused", "",
     "SUBSET.md, *At-rules*: `@font-face` is in (fonts load through the host's loader).",
     "Earlier versions dropped every `@font-face` rule with this warning. Web fonts are loaded now: see CSS0623–CSS0626 for what can still go wrong.",
     ("css", "@font-face { font-family: Inter; src: url(fonts/Inter-Regular.ttf); }"),
     "Nothing: the code is no longer reported.",
     None)
code("CSS0613", "Warning", "AtRuleOut", "ByDesign", "`@keyframes` is out: a static render has no animation",
     "`@keyframes` is out by design: a static render has no time (SUBSET.md, At-rules)", "animation",
     "SUBSET.md, *At-rules*: `@keyframes` is out by design (animation).",
     "The stylesheet defines an animation.",
     ("css", "@keyframes fade { from { opacity: 0; } to { opacity: 1; } }"),
     "The `@keyframes` rule is dropped (the `animation*` properties are CSS0202).",
     None)
code("CSS0614", "Warning", "AtRuleOut", "ByDesign", "`@page` is out: Veneer renders one continuous page",
     "`@page` is out by design: Veneer does not paginate (SUBSET.md, At-rules)", "page",
     "SUBSET.md, *At-rules*: `@page` is out by design (paging).",
     "The stylesheet styles printed pages.",
     ("css", "@page { size: A4; margin: 2cm; }"),
     "The `@page` rule is dropped.",
     None)
code("CSS0615", "Warning", "AtRuleOut", "ByDesign", "`@starting-style` is out: a static render has no transitions",
     "`@starting-style` is out by design: it only feeds transitions, and a static render has none (SUBSET.md, At-rules)", "transition",
     "SUBSET.md, *At-rules*: `@starting-style` is out (by design, as part of animation).",
     "The stylesheet gives starting styles for an entry transition.",
     ("css", "@starting-style { .toast { opacity: 0; } }"),
     "The `@starting-style` rule is dropped with its contents.",
     None)
code("CSS0616", "Warning", "AtRuleOut", "ByDesign", "`@view-transition` is out",
     "`@view-transition` is out by design: a static render has no navigation (SUBSET.md, At-rules)", "view-transition",
     "SUBSET.md, *At-rules*: `@view-transition` is out (by design, as part of animation).",
     "The stylesheet opts in to view transitions.",
     ("css", "@view-transition { navigation: auto; }"),
     "The rule is dropped.",
     None)
code("CSS0617", "Warning", "AtRuleOut", "ForNow", "container queries are out",
     "`@container` is out for now (SUBSET.md, At-rules)", "container-query",
     "SUBSET.md, *At-rules*: `@container` is out for now. (`cq*` units are in, and resolve to the small-viewport units.)",
     "The stylesheet uses a container query. `container`, `container-type` and `container-name` are reported here too.",
     ("css", ".card { container-type: inline-size; }\n@container (min-width: 30em) { .card h2 { font-size: 2em; } }"),
     "The `@container` rule is dropped with its contents.",
     None)
code("CSS0618", "Warning", "AtRuleOut", "ForNow", "`@scope` is out",
     "`@scope` is out for now (SUBSET.md, At-rules)", "scope",
     "SUBSET.md, *At-rules*: `@scope` is out for now.",
     "The stylesheet scopes rules to a subtree with `@scope`.",
     ("css", "@scope (.card) to (.content) { img { border: 1px solid; } }"),
     "The `@scope` rule is dropped with its contents.",
     None)
code("CSS0619", "Warning", "AtRuleOut", "ForNow", "`@property` is out",
     "`@property` is out for now (SUBSET.md, At-rules); custom properties stay untyped and inherited", "registered-property",
     "SUBSET.md, *At-rules*: `@property` is out for now. Custom properties and `var()` are in (Variables 1).",
     "The stylesheet registers a custom property's syntax, inheritance and initial value. Without the registration, the custom property is an ordinary one: untyped, inherited, with no initial value.",
     ("css", "@property --angle { syntax: \"<angle>\"; inherits: false; initial-value: 0deg; }"),
     "The `@property` rule is dropped.",
     None)
code("CSS0620", "Warning", "AtRuleOut", "ForNow", "`@font-feature-values` is out",
     "`@font-feature-values` is out for now, with the `font-variant-alternates` it feeds (SUBSET.md, At-rules)", "font-variant",
     "SUBSET.md, *At-rules*: `@font-feature-values` is out for now.",
     "The stylesheet names OpenType alternates for a family.",
     ("css", "@font-feature-values Font One { @styleset { nice-style: 12; } }"),
     "The rule is dropped.",
     None)
code("CSS0621", "Warning", "AtRuleOut", "ForNow", "`@font-palette-values` is out",
     "`@font-palette-values` is out for now, with the `font-palette` it feeds (SUBSET.md, At-rules)", "font-palette",
     "SUBSET.md, *At-rules*: `@font-palette-values` is out for now.",
     "The stylesheet defines a palette for a colour font.",
     ("css", "@font-palette-values --warm { font-family: Bixa; override-colors: 0 red; }"),
     "The rule is dropped.",
     None)
code("CSS0622", "Warning", "AtRuleOut", "ForNow", "`@position-try` is out",
     "anchor positioning is not in the subset (Position 3 is the level), so `@position-try` is out for now", "anchor",
     "SUBSET.md rule 7 (Position 3 is the level) and *At-rules*: only the at-rules listed as in are in.",
     "The stylesheet defines a fallback position for anchor positioning (CSS Anchor Positioning). Anchor positioning's properties are reported as CSS0201.",
     ("css", "@position-try --below { top: anchor(bottom); }"),
     "The rule is dropped.",
     None)
code("CSS0623", "Error", "InvalidValue", "No", "invalid `@font-face`",
     "the `@font-face` rule defines no usable face (it needs a `font-family` and a `src` with at least one source), so every browser ignores it too", "",
     SYNTAX_RULE + " (CSS Fonts 4 §4.1: `font-family` and `src` are required.)",
     "The rule has no `font-family` descriptor, no `src`, or no `src` entry that parses, or it has a prelude (`@font-face` takes none).",
     ("css", "@font-face { src: url(fonts/Inter-Regular.ttf); }"),
     "The rule is dropped; text in the family falls back through the rest of its `font-family` list.",
     ["give the rule both descriptors: `@font-face { font-family: Inter; src: url(fonts/Inter-Regular.ttf) format(\"truetype\"); }`"])
code("CSS0624", "Note", "Info", "No", "font source skipped",
     "this `src` entry names a format or technology Veneer does not load (WOFF2, EOT, SVG fonts, color fonts other than bitmap/COLRv0), or a `local()` face, so the next entry is tried, as a browser does with a source it does not support", "",
     "CSS Fonts 4 §4.3: a user agent skips sources whose format or technologies it does not support and tries the next one.",
     "Veneer loads TrueType and OpenType files (`format(truetype)`, `format(opentype)`, `format(collection)`: the first face) and WOFF 1.0 (`format(woff)`). WOFF2 needs Brotli, which Veneer does not ship; `local()` faces are not looked up.",
     ("css", "@font-face { font-family: Inter; src: url(Inter.woff2) format(woff2), url(Inter.ttf) format(truetype); }"),
     "The entry is skipped and the next one is tried; when none is left, the face is not loaded (CSS0625).",
     ["list a TrueType/OpenType or WOFF 1.0 file after the WOFF2 one: `src: url(a.woff2) format(woff2), url(a.ttf) format(truetype)`"])
code("CSS0625", "Warning", "Info", "No", "web font not loaded",
     "no entry of the `src` could be loaded as a font (the host's loader failed or refused the URL, or the bytes are not a font this text system can open), so the face is not available, as in a browser whose download failed", "",
     "CSS Fonts 4 §4.3: when every source fails, the face is treated as not existing for matching.",
     "Each `src` entry was tried: the host has no loader (`veneer.Options.loader` is nil), the loader failed (file not found, a scheme it does not fetch), or the data is not a TrueType/OpenType/WOFF font. The reason names each failure.",
     ("css", "@font-face { font-family: Brand; src: url(fonts/missing.ttf); }"),
     "The face is left out; text in the family uses the next family in its `font-family` list.",
     ["check the path against the page's directory; pass a `resources.FileLoader` in `veneer.Options.loader`"])
code("CSS0626", "Warning", "AtRuleOut", "ForNow", "`@font-face` descriptor out for now",
     "this `@font-face` descriptor is out for now (SUBSET.md, At-rules), so it is ignored and the rest of the rule is used", "",
     "SUBSET.md, *At-rules*: `@font-face` is in with `font-family`, `src`, `font-weight`, `font-style`, `font-stretch`/`font-width`, `unicode-range` and `font-display`.",
     "The rule uses a descriptor CSS Fonts 4/5 defines that Veneer does not apply: `font-feature-settings`, `font-variation-settings`, `ascent-override`, `descent-override`, `line-gap-override`, `size-adjust`, `font-named-instance`, `font-language-override`.",
     ("css", "@font-face { font-family: Inter; src: url(Inter.ttf); size-adjust: 105%; }"),
     "The descriptor is ignored; the face is loaded and matched without it.",
     None)

# ---------------- CSS07xx: computed-value time ----------------
code("CSS0701", "Error", "ComputedTime", "No", "custom property cycle",
     "custom properties that reference each other in a cycle are invalid at computed-value time (Variables 1 §2.3), in every browser", "",
     "Not a subset rule: CSS Variables 1 §2.3 (dependency cycles).",
     "Two or more custom properties on one element depend on each other through `var()` (`--a: var(--b); --b: var(--a)`), or one depends on itself. Every custom property in the cycle becomes the guaranteed-invalid value.",
     ("css", ":root { --a: var(--b); --b: calc(var(--a) + 1px); }\np { margin: var(--a); }"),
     "The custom properties in the cycle compute to the guaranteed-invalid value; a property using them is invalid at computed-value time (CSS0702), as in every browser.",
     ["break the cycle: give one of them a literal value"])
code("CSS0702", "Error", "ComputedTime", "No", "`var()` of an undefined custom property",
     "the custom property is not defined on this element and the `var()` has no fallback, so the declaration is invalid at computed-value time, in every browser", "",
     "Not a subset rule: CSS Variables 1 §3 (invalid at computed-value time).",
     "A `var(--x)` with no fallback names a custom property that has no value on the element (never declared, misspelt, or made invalid by a cycle). The declaration was valid when parsed, so the cascade has already chosen it: the property behaves as `unset` (it inherits, or takes its initial value), not as if the declaration were absent.",
     ("css", ":root { --brand: #36c; }\na { color: var(--bramd); }"),
     "The property computes as `unset` on that element, as in every browser. The diagnostic is reported once per declaration, not once per element.",
     ["check the name (the help line suggests the nearest custom property defined in the stylesheets), or give a fallback: `var(--brand, #36c)`"])
code("CSS0703", "Error", "ComputedTime", "No", "value invalid after `var()` substitution",
     "after `var()` substitution the value does not match the property's grammar, so the declaration is invalid at computed-value time, in every browser", "",
     "Not a subset rule: CSS Variables 1 §3 (invalid at computed-value time).",
     "The declaration contains `var()`, so it could only be checked after substitution. The substituted text (shown in the diagnostic, as a generated source) does not match the property's grammar. A shorthand with `var()` makes all of its longhands invalid.",
     ("css", ":root { --gap: 10; }\n.row { gap: var(--gap); }"),
     "The property behaves as `unset` on that element, as in every browser.",
     ["make the custom property's value fit every place it is used: `--gap: 10px`"])
code("CSS0704", "Warning", "ComputedTime", "ForNow", "value out of the subset after `var()` substitution",
     "after `var()` substitution the value uses something out of the subset (SUBSET.md rules 2 and 3), so it is treated as invalid at computed-value time (rule 5)", "",
     "SUBSET.md rules 2, 3 and 5, applied at computed-value time.",
     "The declaration was accepted at parse time because it contains `var()`. The substituted value uses something out: a value type out everywhere (`url()`, a gradient, a Color 5 function) or a layout mode that is out (`display: var(--d)` with `--d: grid`). A browser would apply it; Veneer treats it as invalid at computed-value time. The help lines are those of the out feature.",
     ("css", ":root { --bg: linear-gradient(#fff, #eee); }\nbody { background-image: var(--bg); }"),
     "The property behaves as `unset` on that element (it cannot fall back to an earlier declaration: the cascade already chose this one).",
     ["keep a subset-safe value in a second custom property and use it where Veneer renders: `--bg-color: #f6f6f6`, `background-color: var(--bg-color)`"])
code("CSS0705", "Error", "ComputedTime", "No", "`var()` substitution too long",
     "the value grew past the substitution limit, which guards against exponential `var()` expansion; browsers apply such a limit too", "",
     "Not a subset rule: CSS Variables 1 §3 allows a UA to limit the length of substituted values.",
     "Repeated `var()` references expanded the value past Veneer's limit (a \"billion laughs\": `--b: var(--a) var(--a); --c: var(--b) var(--b); …`).",
     ("css", ":root { --a: x x x x; --b: var(--a) var(--a) var(--a); --c: var(--b) var(--b) var(--b); /* … */ }"),
     "The custom property is treated as the guaranteed-invalid value.",
     ["avoid custom properties that multiply each other's length"])
code("CSS0706", "Note", "ComputedTime", "No", "counter style not defined",
     "no `@counter-style` rule and no predefined style has this name, so `decimal` is used (Counter Styles 3)", "",
     "Not a subset rule: Counter Styles 3 §3 (an undefined counter style name behaves as `decimal`).",
     "`list-style-type`, `counter()`, `counters()` or a `@counter-style`'s `system: extends …` / `fallback` names a counter style that is not defined (misspelt, or its `@counter-style` was invalid, CSS0608).",
     ("css", "ol { list-style-type: lower-roma; }"),
     "The counter is rendered with `decimal`, as in every browser.",
     ["fix the name: the help line suggests the nearest counter style (`lower-roma` → `lower-roman`)"])

# ---------------- HTM01xx: HTML ----------------
code("HTM0101", "Warning", "ElementOut", "ForNow", "table rendered as blocks and flex rows",
     "table layout is out (SUBSET.md, HTML), so the user-agent stylesheet makes `<table>` and its parts blocks, and rows flex rows", "table",
     "SUBSET.md, *HTML*: table layout is out, so the UA stylesheet makes table elements blocks (and rows flex rows); a diagnostic says so. *Layout modes*: Table is out for now.",
     "The document contains a `<table>`. Its rows are laid out as flex rows of cells, so columns line up only where cells have equal widths: there is no column width negotiation, no `colspan`/`rowspan`, no `border-collapse`.",
     ("html", "<table>\n  <tr><td>Name</td><td>Price</td></tr>\n</table>"),
     "The table renders with `display: block` (table, row groups, caption) and `display: flex` (rows); cells are flex items. Reported once per `<table>`.",
     None)
code("HTM0102", "Warning", "ElementOut", "ForNow", "form control not rendered (no longer reported)",
     "form controls are rendered now (FORMS.md), so this code is no longer reported; it is kept because codes are never reused", "form-controls",
     "FORMS.md, *Diagnostics*: HTM0102 is no longer reported for anything. Form controls are in the subset as FORMS.md describes; what is still out has its own code (HTM0111–HTM0116).",
     "Earlier versions of Veneer did not render form controls and reported this warning for each `<input>`, `<select>`, `<textarea>` and `<button>`. Form controls are rendered now (FORMS.md), so nothing reports it. The parts of forms that are still out have their own codes: HTM0111 (date, color and file inputs), HTM0112 (`<datalist>`), HTM0113 (form `action`/`target`), HTM0115 (`<input type=image>`), HTM0116 (an invalid `pattern`).",
     ("html", "<label>Name <input type=text value=\"Ada\"></label>"),
     "Nothing: the control renders as FORMS.md describes.",
     None)
code("HTM0103", "Warning", "ElementOut", "ForNow", "embedded content not rendered",
     "replaced elements are out for now, and Veneer loads no resources (SUBSET.md, HTML)", "embedded",
     "SUBSET.md, *HTML*: `<video>`, `<audio>`, `<canvas>`, `<iframe>`, `<object>`, `<embed>` render as empty inline boxes.",
     "The document embeds media, a canvas or another document. None of them is drawn.",
     ("html", "<video src=\"intro.mp4\" controls></video>"),
     "The element renders as an empty inline box; reported once per element.",
     None)
code("HTM0104", "Warning", "ElementOut", "ForNow", "`<svg>` or `<math>` not rendered",
     "inline SVG and MathML are out for now (SUBSET.md, HTML)", "svg",
     "SUBSET.md, *HTML*: `<svg>` and `<math>` are out for now and render as empty inline boxes.",
     "The document contains inline SVG or MathML.",
     ("html", "<svg width=\"16\" height=\"16\"><circle cx=\"8\" cy=\"8\" r=\"8\"/></svg> Done"),
     "The element renders as an empty inline box; its content is not rendered. Reported once per element.",
     None)
code("HTM0105", "Warning", "ElementOut", "ByDesign", "`<img>` renders its alt text",
     "Veneer loads no images, so `<img>` renders its `alt` text as an inline box, as the HTML Standard says for an image that is not available (SUBSET.md, HTML)", "img",
     "SUBSET.md, *HTML*: `<img>` renders its `alt` text as an inline box.",
     "The document contains an `<img>` with a non-empty `alt`. The image is never loaded; its `alt` text takes its place.",
     ("html", "<p><img src=\"logo.png\" alt=\"ACME\"> Products</p>"),
     "The `alt` text renders as an inline box styled by the `img` rules that apply. Reported once per document, with the count of images.",
     None)
code("HTM0106", "Note", "ElementOut", "ByDesign", "`<img>` without `alt` renders nothing",
     "Veneer loads no images, and this `<img>` has no `alt` text to render instead (SUBSET.md, HTML)", "img",
     "SUBSET.md, *HTML*: `<img>` renders its `alt` text, and here there is none.",
     "The `<img>` has no `alt` attribute (or an empty one), so nothing renders in its place. `alt=\"\"` is the right markup for a decorative image, so this is a note.",
     ("html", "<img src=\"divider.png\">"),
     "The element generates an empty inline box.",
     None)
code("HTM0107", "Warning", "ElementOut", "ByDesign", "`<link rel=stylesheet>` not loaded",
     "Veneer loads no resources (SUBSET.md, HTML); the host may pass stylesheets to the API", "import",
     "SUBSET.md, *HTML*: `<link rel=stylesheet>` is not loaded.",
     "The document links an external stylesheet. Veneer never fetches it, so its rules are missing unless the host passes the same stylesheet to the API.",
     ("html", "<link rel=\"stylesheet\" href=\"site.css\">"),
     "The element is ignored (it is `display: none` like the rest of `<head>`).",
     None)
code("HTM0108", "Warning", "ElementOut", "ForNow", "`dir` attribute ignored: bidi is out",
     "bidirectional text is out for now (SUBSET.md, HTML and Layout modes), so `dir` and `<bdo>`/`<bdi>` do not change the direction", "bidi",
     "SUBSET.md, *HTML*: the `dir` attribute is out (bidi is out); diagnostic.",
     "An element has `dir=\"rtl\"` or `dir=\"auto\"`, or the document uses `<bdo dir=rtl>`. Text is still laid out left to right in logical order. (`dir=\"ltr\"` changes nothing and is not reported.)",
     ("html", "<p dir=\"rtl\" lang=\"he\">שלום</p>"),
     "The attribute is ignored for layout. `[dir]` attribute selectors still match it.",
     None)
code("HTM0109", "Note", "ElementOut", "No", "`<script>` is not run",
     "this document is rendered with scripting off, so `<noscript>` content renders, as in a browser with scripting off (SUBSET.md, HTML)", "script",
     "SUBSET.md, *HTML*: `script` is not run unless the host runs scripts; `noscript` content renders. SCRIPTING.md: with scripting on (`Options.scripting`), this note is not reported.",
     "The document contains a `<script>` and was loaded with scripting off (the default, and what `tools/snap` does). Anything the script would add or change in the DOM is missing from the render. Reported once per document. A host that embeds a script runtime loads the page with `Options.scripting` set; then the note is not reported and `<noscript>` does not render.",
     ("html", "<div id=app></div>\n<script src=\"app.js\"></script>"),
     "The script is ignored; `<noscript>` content renders.",
     None)
code("HTM0110", "Note", "Info", "No", "`<style>` of another type ignored",
     "only `<style>` elements whose `type` is empty or `text/css` hold CSS, so this one is ignored, in every browser", "",
     "Not a subset rule: the HTML Standard's `<style>` processing model.",
     "A `<style>` element has a `type` other than `text/css` (e.g. `text/less`, `text/x-template`). Browsers ignore it too; it is reported so a stray `type` does not go unnoticed.",
     ("html", "<style type=\"text/scss\">.a { .b { color: red } }</style>"),
     "The element's text is not parsed as CSS.",
     ["compile it to CSS first, and use `<style>` with no `type`"])

code("HTM0111", "Warning", "ElementOut", "ForNow", "input type out for now: behaves as `type=text`",
     "date, time, colour and file inputs are out for now (FORMS.md), so the control behaves as a text input, as a browser does for an input type it does not support", "input-type",
     "FORMS.md, *Controls*: `<input type=date month week time datetime-local color file>` are out for now and get the Text state (FORMS.md rule 2).",
     "The `<input>` has a `type` that is out for now (`date`, `month`, `week`, `time`, `datetime-local`, `color` or `file`). It renders and edits as a text field, its `type` IDL attribute reads `\"text\"`, and its value is sanitized as text, which is what a browser does for an input type it does not support.",
     ("html", "<label>Due <input type=date name=due></label>"),
     "The control is a text field (Text state). Reported once per element.",
     None)
code("HTM0112", "Note", "ElementOut", "ForNow", "`<datalist>` suggestions are not shown",
     "`<datalist>` and the `list` attribute are out for now (FORMS.md): no suggestion drop-down is shown", "datalist",
     "FORMS.md, *Controls*: `<datalist>` and the `list` attribute are out for now; `datalist` stays `display: none`.",
     "A field names a `<datalist>` with `list`, or the document contains a `<datalist>`. The field works as without `list`: no suggestions are offered. The `<datalist>` is not rendered, as in a browser.",
     ("html", "<input list=fruits name=fruit>\n<datalist id=fruits><option value=Apple><option value=Pear></datalist>"),
     "The field renders and edits normally; no suggestions are shown.",
     None)
code("HTM0113", "Note", "ElementOut", "ByDesign", "form submission is handed to the host",
     "Veneer loads nothing (SUBSET.md, HTML): a submission is handed to the host application with its form data set, and the page is not navigated (FORMS.md)", "form-submit",
     "FORMS.md, *Attributes*: `action`, `method`, `enctype`, `target` and the `form*` overrides are in as data: they are handed to the host with the submission; nothing is fetched.",
     "A `<form>` has an `action` or a `target`. Submitting it fires `submit` as in a browser, and then the submission (form, submitter, action, method, enctype, target, entries) goes to the host instead of a navigation. Reported once per form.",
     ("html", "<form action=\"/search\" method=get>\n  <input name=q> <button>Search</button>\n</form>"),
     "The submission is handed to the host (`live.take_submissions`); the page stays.",
     None)
code("HTM0114", "Warning", "ElementOut", "ForNow", "`contenteditable` not editable (no longer reported)",
     "`contenteditable` is in now (FORMS.md, *contenteditable*), so this code is no longer reported; it is kept because codes are never reused", "contenteditable",
     "FORMS.md, *contenteditable*: an element with `contenteditable` is an editing host (caret, selection, typing, Enter, Backspace/Delete, clipboard, undo, `execCommand` for bold/italic/underline and lists, the Selection API subset). `designMode` stays out: a script that touches `document.designMode` gets JS0301.",
     "Earlier versions of Veneer did not edit `contenteditable` elements and reported this warning for each. Editing hosts work now (FORMS.md, *contenteditable*), so nothing reports it. `document.designMode` is still out: touching it from a script reports JS0301.",
     ("html", "<div contenteditable>Write here…</div>"),
     "Nothing: the element is an editing host as FORMS.md describes.",
     None)
code("HTM0115", "Note", "ElementOut", "ByDesign", "`<input type=image>` renders as a submit button",
     "Veneer loads no images, so an image button renders as the HTML Standard says for one whose image is not available: a submit button labelled with its `alt` (FORMS.md)", "input-image",
     "FORMS.md, *Controls*: `<input type=image>` is in, rendered as a submit button labelled with `alt` (else \"Submit\"); `src` never loads.",
     "The `<input type=image>` is drawn as a push button showing its `alt` text. It submits its form like a browser's image button, with the coordinates `name.x=0` and `name.y=0`.",
     ("html", "<input type=image src=\"go.png\" alt=\"Go\" name=go>"),
     "The control renders as a submit button labelled with `alt`. Reported once per element.",
     None)
code("HTM0116", "Error", "Syntax", "No", "`pattern` is not a valid regular expression",
     "the `pattern` attribute does not compile as an ECMAScript regular expression with the `v` flag, so it is ignored, as in every browser", "pattern",
     "Not a subset rule: HTML §4.10.5.3.6 says an invalid `pattern` is ignored (FORMS.md, *Attributes*).",
     "The field's `pattern` is not a valid regular expression under the `v` flag (which is stricter than the `u` flag about some characters in classes, e.g. an unescaped `-` or `(` inside `[…]`). Browsers ignore such a pattern and log a console error; the field never has a pattern mismatch.",
     ("html", "<input name=code pattern=\"[a-z-]+\">"),
     "The pattern is ignored: the field never suffers a pattern mismatch.",
     None)

# ---------------- IMP ----------------
code("IMP0001", "Note", "NotImplemented", "No", "in the subset, not implemented yet",
     "it is in the subset, but this version of Veneer does not implement it yet; it is dropped for now", "",
     "SUBSET.md, *Not yet implemented ≠ out*: while Veneer is being built, something can be in the subset and not yet implemented; it gets this note and is never reported as out. ARCHITECTURE.md: it behaves as if the declaration was dropped.",
     "The feature is part of the subset, so it will be rendered, but the current build does not do it yet. STATUS.md tracks what is implemented. This is not a reason to change the CSS.",
     ("css", "/* whatever is still missing; e.g. while @counter-style is being built: */\n@counter-style thumbs { system: cyclic; symbols: \"👍\"; }"),
     "The declaration (or rule) is dropped, as for out features, until it is implemented.",
     ["keep the CSS as it is; if the render must be right today, declare a simpler fallback first"])


# ---------------- JS: JavaScript (SCRIPTING.md) ----------------
code("JS0001", "Error", "Script", "No", "uncaught exception",
     "the exception reached the top of a script, listener or timer callback; as in a browser, that task stops and the page keeps running", "",
     JS_RULE,
     "A `throw` (or a runtime error such as a `TypeError` or `ReferenceError`) was not caught by the script. It can come from the script's own code, an event listener or a timer callback. The diagnostic points at the throwing line (in the HTML for an inline script, in the file for a `src` script or a module) and quotes the error's message.",
     ("html", "<script>\n  document.getElementById(\"missing\").textContent = \"hi\";\n</script>"),
     "The task that threw stops; earlier DOM changes stay, later scripts and events still run, as in a browser (which reports it in the console).",
     ["fix the error the message names; guard a lookup that may fail: `const el = document.getElementById(\"x\"); if (el) { … }`",
      "catch what is expected to fail: `try { … } catch (e) { console.warn(e) }`"])
code("JS0002", "Error", "Script", "No", "unhandled promise rejection",
     "a promise was rejected and no handler was attached by the end of the task's microtask checkpoint; as in a browser, the page keeps running", "",
     JS_RULE,
     "A promise was rejected (`Promise.reject(…)`, a `throw` inside an `async` function, a failed dynamic `import()`) and nothing handled it: no `.catch()`, no second argument to `.then()`, no `await` inside a `try`.",
     ("html", "<script type=\"module\">\n  async function load() { throw new Error(\"no data\"); }\n  load();\n</script>"),
     "The rejection is reported once, at the line that rejected; the page keeps running. (Browsers fire `unhandledrejection` and log it the same way.)",
     ["handle it: `load().catch(e => console.error(e))`, or `try { await load() } catch (e) { … }`"])
code("JS0101", "Note", "Script", "No", "`console.log` output",
     "the script wrote to the console; Veneer shows console output as diagnostics at the calling line", "",
     "SCRIPTING.md, *Diagnostics*: `console` is routed to diagnostics.",
     "The script called `console.log`, `console.info` or `console.debug`. The message is the arguments formatted as a browser's console formats them (strings as they are, other values as `String(v)`; objects as JSON where possible).",
     ("html", "<script>\n  console.log(\"ready\", 3);\n</script>"),
     "A note with the message, at the line of the call. Nothing else happens.",
     ["remove the call when it was left in for debugging; a host can filter notes out"])
code("JS0102", "Warning", "Script", "No", "`console.warn` output",
     "the script wrote a warning to the console; Veneer shows console output as diagnostics at the calling line", "",
     "SCRIPTING.md, *Diagnostics*: `console` is routed to diagnostics.",
     "The script called `console.warn`.",
     ("html", "<script>\n  if (!window.matchMedia) console.warn(\"no matchMedia\");\n</script>"),
     "A warning with the message, at the line of the call.",
     None)
code("JS0103", "Error", "Script", "No", "`console.error` output or failed `console.assert`",
     "the script wrote an error to the console (or an assertion failed); Veneer shows console output as diagnostics at the calling line", "",
     "SCRIPTING.md, *Diagnostics*: `console` is routed to diagnostics.",
     "The script called `console.error`, or `console.assert` with a false first argument (the message is then \"Assertion failed\" followed by the other arguments).",
     ("html", "<script>\n  console.assert(document.body, \"no body\");\n</script>"),
     "An error with the message, at the line of the call. The script keeps running: unlike a `throw`, a console error stops nothing.",
     None)
code("JS0201", "Error", "Script", "ByDesign", "network URL in a script `src` or `import`",
     "Veneer loads nothing from a network (SCRIPTING.md rule 4): scripts come only from the page's own directory", "script-local",
     "SCRIPTING.md rule 4: nothing is loaded from a network.",
     "A `<script src>`, a static `import` or a dynamic `import()` names an `http:` or `https:` URL (or a scheme-relative `//host/…` one).",
     ("html", "<script src=\"https://cdn.example.com/lib.js\"></script>"),
     "The script (or the module graph that imports it) is not run; for a dynamic `import()` the promise rejects. The rest of the page runs.",
     None)
code("JS0202", "Error", "Script", "ByDesign", "script path not allowed",
     "a script may only name a file in the page's directory (or below it) by a relative path (SCRIPTING.md rule 4)", "script-local",
     "SCRIPTING.md rule 4 and *Tags and attributes*: `src` with a scheme, or escaping the page directory, is refused.",
     "A `src` or `import` specifier is a bare name (`import \"lodash\"`, which needs an import map), uses another scheme (`data:`, `blob:`, `file:`), is absolute (`/js/app.js`), or climbs out of the page's directory with `..`.",
     ("html", "<script type=\"module\">\n  import _ from \"lodash\";\n</script>"),
     "The script (or the module graph that imports it) is not run; for a dynamic `import()` the promise rejects.",
     None)
code("JS0203", "Error", "Script", "No", "script file not found",
     "the file the script names does not exist in the page's directory, so nothing is run, as a browser runs nothing for a 404", "",
     "SCRIPTING.md, *Tags and attributes*: `<script src>` loads from the page's directory.",
     "A `<script src>` or an `import` names a relative path that is allowed but has no file behind it (often a typo, or a build output that was not copied next to the page).",
     ("html", "<script src=\"js/ap.js\"></script>"),
     "The script is not run (a browser fires `error` on the element and runs nothing too); the rest of the page runs.",
     ["check the path: it is resolved against the page's directory, as a browser resolves it against the page's URL"])
code("JS0204", "Note", "Script", "ForNow", "`<script type=importmap>` not supported",
     "import maps are out for now (SCRIPTING.md, Tags and attributes): `import` specifiers must be relative paths", "importmap",
     "SCRIPTING.md, *Tags and attributes*: `<script type=\"importmap\">` is not supported.",
     "The page declares an import map. Veneer resolves only relative module specifiers, so the map has no effect, and a bare specifier it would have mapped is refused with JS0202.",
     ("html", "<script type=\"importmap\">{ \"imports\": { \"preact\": \"./vendor/preact.js\" } }</script>"),
     "The element is ignored.",
     None)
code("JS0301", "Warning", "Script", "ForNow", "out of the DOM subset",
     "the member or global is not in Veneer's DOM subset (SCRIPTING.md rule 3), so it reads as `undefined`, as in a browser that lacks the API", "dom-subset",
     "SCRIPTING.md rules 2 and 3: the host APIs are a listed subset, and an out member reads as absent.",
     "The script read a member or global that a browser has but Veneer does not supply (`fetch`, `localStorage`, `el.animate`, `getComputedStyle` before v3, …). It evaluates to `undefined`; calling it is an ordinary `TypeError` (then JS0001). Reported once per member per page, at the first line that touched it. Members out by design (network, storage, navigation) and members out for now are both reported here; SCRIPTING.md lists which is which.",
     ("html", "<script>\n  fetch(\"data.json\").then(r => r.json());\n</script>"),
     "The member reads as `undefined`; the script continues (and usually throws a `TypeError` at the call, JS0001).",
     None)
code("JS0401", "Error", "Script", "No", "script task stopped: time budget exceeded",
     "each script task runs under an interrupt budget (SCRIPTING.md, Decisions: 50 ms by default), so a runaway task cannot take the host down", "script-budget",
     "SCRIPTING.md rule 5 and *Decisions* (3): a task that exceeds its budget is interrupted.",
     "A script, event listener, timer or `requestAnimationFrame` callback ran longer than the host's per-task budget (50 ms by default, host-configurable): usually a loop that never ends, or heavy work done in one go.",
     ("html", "<script>\n  while (true) {}\n</script>"),
     "The task is interrupted at the line shown, as if it had thrown an uncatchable error; DOM changes it made before stay. Later tasks run.",
     None)

# ---------------- SCR: DadoScript (SCRIPTING.md) ----------------
code("SCR0101", "Error", "Script", "No", "no registered DadoScript class",
     "a page can only select among the DadoScript classes the application compiled and registered with the page loader (SCRIPTING.md, DadoScript)", "dados-register",
     "SCRIPTING.md, *DadoScript*: `src` names a class compiled into the host application; an unregistered name is SCR0101.",
     "A `<script type=\"text/dados\" src=\"Name.dados\">` names a class that the application did not register (a typo, or a `.dados` file that is not part of the application's build). DadoScript is compiled with the application by dadoc; nothing is loaded or compiled at run time.",
     ("html", "<script type=\"text/dados\" src=\"Counter.dados\"></script>"),
     "The tag is not run; the rest of the page runs.",
     None)
code("SCR0102", "Error", "Script", "ByDesign", "inline DadoScript body",
     "DadoScript is compiled with the application by dadoc, and nothing is compiled at run time, so an inline body cannot run (SCRIPTING.md, Tags and attributes)", "dados-inline",
     "SCRIPTING.md, *Tags and attributes*: `<script type=\"text/dados\">` with an inline body is not run.",
     "A `<script type=\"text/dados\">` has a body instead of (or as well as) a `src` naming a compiled class.",
     ("html", "<script type=\"text/dados\">\n  class Hello: …\n</script>"),
     "The body is not run (with a `src`, the class it names runs as usual).",
     None)
code("SCR0103", "Error", "Script", "No", "DadoScript failed in `init` or `ready`",
     "the DadoScript class failed (a `fail`, a trap, or an error from a DOM call) while starting; the page keeps running (SCRIPTING.md rule 5)", "",
     "SCRIPTING.md rule 5 and *DadoScript*: each tag runs `init`, then `ready`; a failure becomes a diagnostic at the tag.",
     "The class's `init` or `ready` failed. The diagnostic quotes the script's error text and its stack line (`at Counter.dados:6:5 (main.Counter.ready)`); DOM calls fail with 601 (no document), 602 (bad handle), 603 (not an element) or 604 (DOM failure).",
     ("html", "<script type=\"text/dados\" src=\"Counter.dados\"></script>\n<!-- Counter.ready calls dom.get_by_id(\"count\"), and there is no #count -->"),
     "That class stops (if `init` failed, `ready` is not called); DOM changes it made before stay, and the other tags run.",
     ["fix the failure the stack line points to; check a handle before use: `if dom.exists(n): …`"])

code("SCR0104", "Error", "Script", "No", "DadoScript stopped: exceeded its time budget",
     "a call into the page's DadoScript took longer than the per-call budget (50 ms by default), so its engine was stopped; the page keeps running (SCRIPTING.md rule 5, Decisions 3)", "script-budget",
     "SCRIPTING.md rule 5 and Decisions 3: each call into a script runs under a time budget, host-configurable.",
     "A call (`init`, `ready`, a handler, a channel pump) ran past the budget. Stopping a DadoScript engine ends every instance in it: the page's later scripts run in a fresh engine, and handlers the stopped scripts registered fail harmlessly afterwards.",
     ("html", "<script type=\"text/dados\" src=\"Looper.dados\"></script>\n<!-- Looper.ready runs `for true: pass` -->"),
     "The engine is stopped; DOM changes made before the stop stay; later tags run in a new engine.",
     ["split long work across frames (handle one item per call), or raise the host's budget"])
code("SCR0105", "Error", "Script", "No", "a DadoScript event or channel handler failed",
     "a handler registered by a DadoScript class failed while the host delivered an event or a channel message; the page keeps running (SCRIPTING.md rule 5)", "",
     "SCRIPTING.md rule 5: every failure becomes a diagnostic; the page keeps running.",
     "A handler (registered with `dom.on_click`, `dom.add_listener`, or a channel `receive`) failed when it was called. It runs outside any one `<script>` tag, so the diagnostic has no source position; the reason quotes the script's error text and stack line.",
     ("html", "<script type=\"text/dados\" src=\"Clicker.dados\"></script>\n<!-- its click handler calls dom.set_text on a removed node -->"),
     "That call fails; the other listeners for the event still run.",
     ["fix the failure the stack line points to; check handles before use: `if dom.exists(n): …`"])

DOCKEYS = {
    'CSS0302': ['color-mix', 'relative-color', 'light-dark', 'contrast-color'],
    'CSS0504': ['first-letter', 'first-line', 'pseudo-element'],
    'CSS0408': ['webkit-box', 'svg'],
}
# ---------------------------------------------------------------------------
def esc(s): return s.replace('\\', '\\\\').replace('"', '\\"')

def parse_workarounds(path):
    src = open(path, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^    Workaround\("([^"]+)", "((?:[^"\\]|\\.)*)"\),$', src, re.M):
        help_ = m.group(2).encode('utf-8').decode('unicode_escape').encode('latin-1').decode('utf-8')
        out[m.group(1)] = help_.split('\n')
    return out

if __name__ == '__main__':
    root = sys.argv[1]
    W = parse_workarounds(os.path.join(root, 'diag/workarounds.dado'))
    codes = [c['code'] for c in C]
    assert len(codes) == len(set(codes)), 'dup code'
    for c in C:
        assert c['key'] == '' or c['key'] in W, (c['code'], c['key'])
    # Dado table rows
    rows = []
    for c in C:
        rows.append('    CodeInfo("%s", Severity.%s, Why.%s, Out.%s, "%s", "%s", "%s"),' % (
            c['code'], c['sev'], c['why'], c['out'], esc(c['title']), esc(c['reason']), c['key']))
    # Splice the rows into diag/catalog.dado's CODES table (between its header
    # line and the closing `]`), fixing the array length.
    cat_path = os.path.join(root, 'diag/catalog.dado')
    cat = open(cat_path, encoding='utf-8').read()
    m = re.search(r'^const \[\d+\]CodeInfo CODES = \[\n.*?^\]$', cat, re.M | re.S)
    assert m, 'CODES table not found in diag/catalog.dado'
    table = 'const [%d]CodeInfo CODES = [\n%s\n]' % (len(rows), '\n'.join(rows))
    open(cat_path, 'w', encoding='utf-8').write(cat[:m.start()] + table + cat[m.end():])
    print(len(rows), 'rows written to diag/catalog.dado')
    WHY = {'Syntax': 'syntax (invalid CSS or HTML)', 'UnknownProperty': 'unknown name', 'InvalidValue': 'invalid value',
           'PropertyOut': 'property out (rule 1)', 'ValueTypeOut': 'value type out (rule 2)', 'LayoutModeOut': 'layout mode out (rule 3)',
           'SelectorOut': 'selector family out (rule 6)', 'AtRuleOut': 'at-rule out', 'ElementOut': 'HTML element or attribute out',
           'NotImplemented': 'not implemented yet', 'ComputedTime': 'computed-value time', 'Script': 'script', 'Info': 'information'}
    OUT = {'No': None, 'ForNow': 'out for now', 'ByDesign': 'out by design'}
    d = os.path.join(root, 'docs/codes')
    os.makedirs(d, exist_ok=True)
    for c in C:
        lines = ['# %s: %s' % (c['code'], c['title']), '']
        meta = '**Severity:** %s · **Why:** %s' % (c['sev'].lower(), WHY[c['why']])
        if OUT[c['out']]: meta += ' · **Status:** %s' % OUT[c['out']]
        lines += [meta, '', '> %s' % (c['reason'][0].upper() + c['reason'][1:] + '.'), '']
        lines += ['## What it means', '', c['meaning'], '']
        lines += ['## Rule', '', c['rule'], '']
        lang, ex = c['example']
        lines += ['## Example', '', '```' + lang, ex, '```', '']
        lines += ['## What Veneer does', '', c['does'], '']
        work = list(c['work'] or [])
        keys = DOCKEYS.get(c['code'], [c['key']] if c['key'] else [])
        for k in keys:
            work += W[k]
        lines += ['## Workaround', '']
        if work:
            lines += ['- ' + w for w in work]
            if keys:
                lines += ['', 'Workaround key%s: %s (diag/workarounds.dado).' % ('s' if len(keys) > 1 else '', ', '.join('`%s`' % k for k in keys))]
        else:
            lines += ['The help lines depend on what was not accepted; they come from the workaround catalogue (diag/workarounds.dado).']
        lines += ['']
        open(os.path.join(d, c['code'] + '.md'), 'w', encoding='utf-8').write('\n'.join(lines))
    print('docs written')
