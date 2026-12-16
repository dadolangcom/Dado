# 002-paint-effects.html — expected diagnostics

Positions are `line:col` in the HTML file (1-based), at the start of the
declaration.

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 5:5 | warning | `border-radius: 8px` | property out for now (Backgrounds and Borders) | none: corners render square. Wrap it in `@supports (border-radius: 1px)` to keep it for browsers |
| 2 | 6:5 | warning | `box-shadow: 0 2px 4px rgba(0,0,0,.3)` | property out for now | `border` or `outline`, or nothing |
| 3 | 7:5 (value 7:17) | warning | `background: url(bg.png) red` | value type out: `<url>`/`<image>` (rule 2). The **whole** declaration is dropped, so the `red` is lost too. The message must say so | split it: `background-color: red;` |
| 4 | 8:5 | warning | `background-image: linear-gradient(red, blue)` | value type out: gradients are `<image>` (out for now) | `background-color` with the gradient's dominant stop (`red`) |
| 5 | 9:5 | warning | `text-shadow: 1px 1px black` | property out for now | none |
| 7 | 11:5 | warning | `filter: blur(2px)` | property out | none |
| 8 | 12:5 | warning | `border-image: url(b.png) 30 round` | property out for now (and its value uses `<url>`); one diagnostic, naming the property, is enough | `border` |
| 9 | 13:5 | warning | `cursor: pointer` | property out (not listed in SUBSET.md). See the ambiguity note in the report: `cursor` has no static effect | delete it, or keep it: dropping it changes nothing visible |
| 10 | 16:3 | note | `@supports (border-radius: 1px)` | the condition names an out property, so it is always false here; the rule inside (16:44) is NOT reported | none needed: this is the recommended pattern |

Must NOT be reported: `.ok { background: red; }` (line 15).

`transform: rotate(5deg)` (10:5) is in the subset since the animation work (docs/anim-plan.md): not reported.
