# 005-at-rules.css — expected diagnostics

A standalone stylesheet (as the host would pass it to the API). Positions are
`line:col` in the file (1-based).

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 1:1 | none | `@charset "utf-8";` | CSS Syntax 3 handles @charset when decoding bytes; as a rule it is ignored by every browser. At most a note ("has no effect: input is already UTF-8"); never a warning | — |
| 2 | 2:1 | warning | `@import url("theme.css")` | at-rule out by design: no resource loading (also `<url>` is out) | pass the stylesheet to the API (`Options` extra sheets) |
| 3 | 3:1 | warning | `@import "print.css" print` | as #2 | as #2 |
| 4 | 4:1 | warning | `@font-face` | out by design: fonts come from the backend | name an installed family in `font-family` |
| 6 | 6:1 | warning | `@page` | out by design (no paging) | delete it |
| 7 | 7:1 | warning | `@container (min-width: 400px)` | out for now | `@media` on the viewport, if the container's width follows it |
| 8 | 8:1 | warning | `@property --x` | out for now. `--x` still works as an untyped custom property; say so | use `--x: 0px` on `:root` for the initial value |
| 9 | 9:1 | warning | `@scope (.card)` | out for now | descendant selectors: `.card p { … }` |
| 10 | 15:3 | warning | `& p { color: gray; }` nested in `.card` | nested style rules out for now (CSS Nesting 1). The nested rule is dropped; `.card { color: black }` (14:3) still applies. The parser must follow current CSS Syntax 3, which recognises the nested rule, so that its error recovery does not eat the following declarations | write it flat: `.card p { color: gray; }` |
| 11 | 16:3 | warning | `.title { font-weight: bold; }` nested in `.card` | as #10 (nesting without `&`) | `.card .title { font-weight: bold; }` |
| 12 | 18:1 | error | `@unknown-rule foo { … }` | unknown at-rule; every browser drops it | none |

Must NOT be reported: `@layer base` (10:1), `@media (min-width: 600px)` (11:1)
and `@counter-style thumbs` (12:1), which are in the subset.

`@keyframes spin` (5:1) is in the subset since the animation work (docs/anim-plan.md): not reported.
