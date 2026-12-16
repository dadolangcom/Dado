# 010-forms.html — expected diagnostics

Form controls are rendered (FORMS.md): HTM0102 is reported for nothing.
What is still out has its own code. Positions are `line:col` in the HTML
file (1-based), at the start tag or the declaration.

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 5:24 | error | `appearance: base-select` | CSS0102: `base-select` is not a valid `appearance` value here (customizable select is out) | `appearance: none` or `auto` |
| 2 | 8:1 | note | `<form action="/search">` | HTM0113: the submission is handed to the host; nothing is fetched | — |
| 3 | 10:3 | warning | `<input type="date">` | HTM0111: out for now, behaves as `type=text` | — |
| 4 | 11:3 | warning | `<input type="color">` | HTM0111, as #3 | — |
| 5 | 12:3 | warning | `<input type="file">` | HTM0111, as #3 | — |
| 6 | 13:3 | note | `<input type="image">` | HTM0115: renders as a submit button labelled "Go"; the image is not loaded | — |
| 7 | 14:3 | note | `<input list="fruits">` | HTM0112: no suggestions are shown | — |
| 8 | 15:3 | note | `<datalist>` | HTM0112: not rendered, its suggestions are not shown | — |
| 9 | 20:1 | note | `<form target="_blank">` | HTM0113, as #2 | — |

Must NOT be reported: HTM0102 for the input, select, textarea and button
(9:3, 16:3, 17:3, 18:3); HTM0113 for the form without action/target
(21:1); HTM0114 for either `contenteditable` element (22:1, 23:1: editing
hosts are in, FORMS.md); anything for
`appearance: none` (6:9). HTM0116 (invalid `pattern`) is reported where the
pattern is compiled (forms/, with the page's pattern matcher), not by style.
