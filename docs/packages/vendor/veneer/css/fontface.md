<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/css/fontface

package fontface — `@font-face` rules (CSS Fonts 4 §4): from a parsed
stylesheet's at-rule to a `FaceRule` (family, sources, descriptors).

Descriptors: `font-family` (a <family-name>: a string or identifiers),
`src` (`url()` / `src()` with optional `format()` and `tech()`, and
`local()`), `font-weight` (auto | 1–2 numbers or normal/bold),
`font-style` (auto | normal | italic | oblique [<angle>{1,2}]),
`font-stretch` / `font-width` (auto | 1–2 percentages or keywords),
`unicode-range`, and `font-display` (accepted; loads are synchronous).

Diagnostics: CSS0623 when the rule defines no face (no `font-family`, no
usable `src`, a prelude); CSS0105 an unknown descriptor; CSS0106 a value
that does not match its descriptor's grammar (the descriptor is dropped);
CSS0104 `!important`; CSS0624 (note) a `src` entry skipped because its
format or technology is not loaded here (WOFF2, EOT, SVG; `local()`);
CSS0626 a descriptor Fonts 4/5 defines that is out for now.

## Declarations

25 declarations, 8 public.

* `enum i32 Style: (Normal, Italic, Oblique)` — font-style of a face.
* `enum i32 Format` — What a source's format() says about loading it here.
* `type Source` — One entry of `src`.
* `type FaceRule` — One parsed `@font-face` rule.
* `const [8][]const char8 DESCRIPTORS = [ "font-family", "src", "font-weight", "font-style", "font-stretch", "font-width", "unicode-range", "font-display", ]` — The descriptors `@font-face` takes here, for "did you mean".
* `void free_rule(^FaceRule f)` — Frees what `f` owns (not needed under a document arena).
* `!FaceRule parse(^syntax.Stylesheet s, i32 rule, ^diag.Sources src, ^diag.List diags)` — Parses `@font-face` rule `rule` of `s` (whose sources are `src`). Fails 1…
* `bool parse_ranges([]const char8 text, ^ref []u32 out)` — Parses `unicode-range`'s value from its source text (CSS Syntax 3 §7.1:
