# 003-values.html — expected diagnostics

Positions are `line:col` in the HTML file (1-based), at the offending value.

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 4:15 | warning | `color-mix(in srgb, red 50%, blue)` | value type out: Color 5 function (Color 4 is the level) | precompute the colour to a literal; the message can offer the computed value: `rgb(128 0 128)` (srgb mix) |
| 2 | 5:15 | warning | `rgb(from red r g b / 50%)` | value type out: relative colour syntax (Color 5) | precompute: `rgb(255 0 0 / 50%)` |
| 3 | 6:15 | warning | `light-dark(black, white)` | value type out: Color 5 | two `@media (prefers-color-scheme: …)` rules with literal colours |
| 4 | 7:15 | warning | `attr(data-w type(<length>))` | value type out: typed `attr()` (Values 5); only the CSS 2.1 string `attr()` in `content` is in | none (set the width in CSS) |
| 5 | 8:26 | warning | `list-style-image: url(dot.png)` | value type out: `<url>` (by design, no resource loading) | `list-style-type` with a string or a counter style, e.g. `list-style-type: "• "` |
| 6 | 9:17 | warning | `content: url(icon.png)` | value type out: `<image>` in `content` | a string, e.g. `content: "★"` |
| 7 | 10:20 | warning | `image-set("a.png" 1x)` | value type out: `<image>` | `background-color` |
| 9 | 12:15 | error | `10qq` | invalid: unknown unit `qq` (every browser drops it) | the nearest real unit is `Q` (quarter-millimetres): `10Q`; or `10px` |
| 10 | 13:15 | error | `#12345` | invalid: a hex colour has 3, 4, 6 or 8 digits | `#123456` or `#123` |

Line 4's `.a` paragraph renders in the inherited colour (black).

`transition: color 1s` (11:8) is in the subset since the animation work (docs/anim-plan.md): not reported.
