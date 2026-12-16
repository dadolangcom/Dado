# 004-selectors.html — expected diagnostics

Positions are `line:col` in the HTML file (1-based), at the offending
selector component (the rule starts 1–3 columns earlier). Per rule 6, a
selector list that contains an out selector is invalid **as a whole**, and
the whole rule is dropped; the message must say when that drops in-subset
selectors too (#5, #8).

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 4:4 | warning | `::first-line` | selector family out for now (pseudo-elements other than ::before/::after/::marker) | wrap the text in a `<span>` and style that |
| 2 | 5:4 | warning | `::first-letter` | as #1 | as #1 |
| 3 | 6:3 | warning | `::selection` | as #1 (no selection in a static render) | delete the rule |
| 4 | 7:8 | warning | `::placeholder` | as #1 (form controls are not rendered either) | delete the rule |
| 5 | 8:8 | warning | `p::first-line` in `h1, p::first-line` | as #1; the **whole rule is dropped, including `h1`** (Selectors 4: an invalid selector invalidates the list) | split it: `h1 { color: red; }` as a rule of its own |
| 6 | 9:9 | warning | `\|\|` column combinator | family out for now (table columns; table layout is out) | none |
| 7 | 10:5 | warning | `:nth-col(2)` | family out for now | `td:nth-child(2)` (same result when no cell spans columns) |
| 8 | 11:12 | **none** | `p::before` in `p:hover, p::before` | both are in: `:hover` (host state, by default none) and `::before`. Nothing to report | — |
| 9 | 12:4 | error | `:unknown-pseudo` | invalid selector: unknown pseudo-class (every browser drops the rule) | none; if it is close to a real one (edit distance), suggest it |
| 10 | 13:4 | error | `::-webkit-scrollbar` | invalid here: unknown vendor-prefixed pseudo-element (browsers other than Blink/WebKit drop it too). Severity error, but the message should say it is vendor-specific | delete the rule (scrollbars are overlay and hidden here) |

Row 8 is a guard against false positives.
