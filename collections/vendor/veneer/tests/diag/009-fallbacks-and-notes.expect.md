# 009-fallbacks-and-notes.html — expected diagnostics

The workaround patterns SUBSET.md recommends. A good implementation reports
them quietly: the dropped declaration still gets a diagnostic (nothing is
silently ignored), but the message recognises the pattern. Positions are
`line:col` in the HTML file (1-based).

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 4:23 | warning | `display: grid` after `display: flex` in `.a` | layout mode out; dropped, so the earlier `display: flex` applies. Message: "fallback `display: flex` (4:8) is used" | none needed |
| 2 | 5:3 | note | `@supports (display: grid)` | condition names an out feature: always false here. The rule inside is not reported | none needed |
| 3 | 6:3 | — | `@supports not (display: grid)` | always **true** here; no diagnostic needed (a note pairing it with #2 is acceptable) | — |
| 4 | 7:3 | note | `@supports (border-radius: 1px)` | as #2 | none needed |
| 5 | 8:3 | note | `@supports selector(::first-line)` | as #2: the selector family is out, so `selector()` is false | none needed |
| 6 | 9:31 | warning | `background: linear-gradient(red, blue)` | value type out (gradient). Because the shorthand is dropped whole, the earlier `background-color: red` (9:8) applies. Message: "fallback `background-color: red` is used" | none needed |
| 7 | 10:3 | note | `@media (scripting: enabled)` | `scripting` is a Media Queries 5 feature; the subset's level is MQ4, where an unknown feature makes the query false. (It would be false anyway: scripts never run.) | none |

Must NOT be reported: `@media (prefers-color-scheme: dark)` (11:3), which is
in and evaluates against the host environment.

Rendering: `.a` and `.b` are flex containers; `.c` has square corners; `.d`
is red.
