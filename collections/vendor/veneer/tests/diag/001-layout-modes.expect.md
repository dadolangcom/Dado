# 001-layout-modes.html — expected diagnostics

Positions are `line:col` in the HTML file (1-based, in code points), at the
start of the declaration; a good implementation also underlines the value.
Each diagnostic should name the rule from SUBSET.md that applied.

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 5:11 | warning | `display: grid` | layout mode out (Grid, "out for now"); declaration dropped, `display` falls back to `block` | `display: flex; flex-wrap: wrap` with a `flex-basis` per item; or keep grid behind `@supports (display: grid)` with a flex fallback declared first |
| 2 | 5:26 | warning | `grid-template-columns: 1fr 1fr` | property out (Grid) | as #1 |
| 3 | 6:12 | warning | `display: inline-grid` | layout mode out (Grid) | `display: inline-flex; flex-wrap: wrap` |
| 4 | 7:12 | warning | `float: left` | layout mode out (Floats) | a flex row on the parent; `margin-left: auto` pushes an item right |
| 5 | 8:12 | warning | `clear: both` | property out (Floats) | none needed once floats become a flex row |
| 6 | 9:11 | warning | `columns: 3` | layout mode out (Multi-column) | none in this version; a flex row of N blocks if the content can be split |
| 7 | 10:10 | warning | `display: table` | layout mode out (Table) | flex rows with a fixed `flex-basis` per column |
| 8 | 11:11 | warning | `display: table-cell` | layout mode out (Table) | as #7 |
| 9 | 12:11 | warning | `display: ruby` | layout mode out (Ruby) | none; ruby text renders inline after its base |
| 10 | 13:26 | warning | `display: grid` (second declaration in `.safe`) | layout mode out; dropped, so the earlier `display: flex` applies. The message should say that the fallback was used (this is the recommended pattern) | none needed |
| 11 | 18:1 | note (or warning) | `<table>` | the UA stylesheet renders tables as blocks with flex rows (SUBSET.md, HTML); columns only line up when rows have equal cell counts | flex rows with fixed `flex-basis` per column |

Must NOT be reported: `gap: 8px` (5:58) and `column-gap: 10px` (9:23) are
in the subset (Box Alignment); they are valid and simply have no grid or
multicol container to act on.
