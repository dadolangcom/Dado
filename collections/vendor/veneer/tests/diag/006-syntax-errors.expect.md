# 006-syntax-errors.css — expected diagnostics

A standalone stylesheet. Positions are `line:col` in the file (1-based).
"Applies" says what a conforming CSS parser (and so every browser) keeps.
Lines 1 and 2 are valid and must produce nothing.

| # | where | severity | what | why | workaround | applies |
|---|---|---|---|---|---|---|
| 1 | 3:13 (blame 3:18) | error | `color: blue margin: 0` | `;` missing before `margin`: the value of `color` runs into the next declaration, so `color` is invalid and both declarations are lost | `color: blue; margin: 0;` | nothing in `.b` |
| 2 | 4:15 | error | `"unclosed string;` | unclosed string: the newline ends it as a bad-string token. The declaration then runs to the next `;`, so `color: red` on 5:3 is swallowed into the invalid `content` value; the message must say so | close the string: `content: "unclosed string";` | nothing in `.c` |
| 3 | 6:6 | error | `colr` | unknown property | did you mean `color`? | — |
| 4 | 7:13 | error | `10qq` | unknown unit `qq` | `10Q` or `10px` | — |
| 5 | 8:17 | error | `!importnt` | not the `!important` flag (a misspelling), so the value `red !importnt` is invalid and the declaration is dropped — **not** applied without importance | `!important` | — |
| 6 | 9:6 | warning | `-webkit-box-shadow` | vendor-prefixed property: not in the subset (Blink/WebKit would apply it as `box-shadow`, which is itself out for now) | `border`/`outline`, or nothing | — |
| 7 | 9:39 | warning | `-moz-border-radius` | vendor-prefixed (no current browser supports it; its standard form `border-radius` is out for now) | none: corners render square | — |
| 8 | 9:64 | warning | `-webkit-text-size-adjust` | vendor-prefixed; no effect in a static desktop render | delete it | — |
| 9 | 10:6 | error | `margin: 10px 20px 30px 40px 50px` | `margin` takes 1 to 4 values; 5 given (blame the fifth, 10:34) | drop one value | nothing |
| 10 | 11:6 | error | `color: ;` | empty value | give a value, or delete the declaration | — |
| 11 | 12:15 | error | `flexbox` | not a `display` value | did you mean `flex`? | — |
| 12 | 13:19 | error | `bolder bold` | `font-weight` takes one value | `bold` (or `bolder`) | — |
| 13 | 14:4 | error | stray `}` in the prelude of `.l } { … }` | CSS Syntax 3: at top level a `}` in a prelude is a parse error and is kept in the prelude, so the selector `.l }` is invalid and the rule is dropped | delete the `}` | nothing |
| 14 | 15:13 | error | `10 px` | a number and a separate `px` ident: a non-zero length needs its unit attached | `10px` | — |
| 15 | 16:1 (blame 16:3) | error | `.n,` | empty selector after the comma: the selector list is invalid and the rule is dropped | `.n` | nothing |
| 16 | 18:24 | error | `#ggg` | not a hex colour (`g` is not a hex digit) | e.g. `#666` | — |
| 17 | 19:6 | error | `top: 10` | unitless length (allowed only for 0 in standards mode) | `top: 10px` | — |
| 18 | 20:1 | note | `.r { color: red` then end of file | parse error per CSS Syntax 3 (unclosed block at EOF), but nothing is dropped: EOF closes the block and `color: red` applies. Note, not error, because no browser drops it (see the SUBSET.md severity ambiguity in the report) | add `; }` | `.r { color: red }` |

Must NOT be reported: line 17, `.o { color: red;; padding: 1px }` — an empty
declaration between `;;` is not a parse error in CSS Syntax 3; both
declarations apply.
