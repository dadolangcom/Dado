# 007-unclosed-paren.css — expected diagnostics

The classic catastrophic error, kept in its own file because it swallows
everything after it.

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 1:13 | error | `calc(` opened at 1:13 is never closed | CSS Syntax 3 consumes a function until its `)`; there is none, so the function — and with it the `width` declaration and `.a`'s block — runs to the end of the file. `height: 10px` (1:31) and the rules `.b` (2:1) and `.c` (3:1) are swallowed and **not applied**. The message must say "unclosed `(` opened here" and list (or count) the swallowed rules | `width: calc(100% - 10px);` — insert `)` before the first `;` at 1:30 (the fix is unambiguous: the first `;` inside an unclosed function in a declaration value) |

Exactly one diagnostic: nothing is reported for the swallowed text (it was
never parsed as declarations or rules). Rendering: no rule in this sheet
applies.
