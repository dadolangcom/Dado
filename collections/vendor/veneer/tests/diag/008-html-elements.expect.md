# 008-html-elements.html — expected diagnostics

Positions are `line:col` in the HTML file (1-based), at the start tag or the
attribute/declaration. Element diagnostics come from the HTML side (SUBSET.md,
HTML table); CSS ones from the stylesheet.

| # | where | severity | what | why | workaround |
|---|---|---|---|---|---|
| 1 | 2:7 | warning | `dir="rtl"` on `<html>` | the `dir` attribute is out (bidi is out); the page renders left to right | none in this version |
| 2 | 3:1 | warning | `<link rel="stylesheet" href="site.css">` | not loaded: no resource loading | pass the stylesheet to the API |
| 3 | 4:1 | note | `<script>` | scripts are not run (`noscript` content renders, as with scripting off) | none |
| 4 | 6:7 | warning | `direction: rtl` | property out for now (bidi) | none in this version |
| 5 | 6:23 | warning | `unicode-bidi: bidi-override` | property out for now | none |
| 6 | 6:52 | warning | `writing-mode: vertical-rl` | property out for now (vertical layout) | none |
| 7 | 9:3 | — | `<input>` | form controls are rendered now (FORMS.md): no diagnostic (HTM0102 is no longer reported) | — |
| 8 | 10:3 | — | `<select>` | as #7 | — |
| 9 | 11:3 | — | `<textarea>` | as #7 | — |
| 10 | 12:3 | — | `<button>` | as #7 | — |
| 11 | 14:1 | warning | `<video>` | replaced element out for now: empty inline box; fallback content not rendered | — |
| 12 | 15:1 | warning | `<iframe>` | as #11 (also no resource loading) | — |
| 13 | 16:1 | warning | `<canvas>` | as #11. See the report's ambiguity note: with scripting off, HTML says canvas renders its fallback content, while SUBSET.md says empty box | — |
| 14 | 17:1 | warning | `<svg>` | as #11; the SVG subtree is not rendered | — |
| 15 | 18:1 | note | `<img src="a.png" alt="alt text">` | images are never loaded; the alt text renders inline (HTML: an image that is not available represents its alt text) | — |
| 16 | 19:4 | warning | `dir="ltr"` on `<p>` | as #1. It happens to match the only direction rendered; a note would also be acceptable | delete it |
| 17 | 19:18 | warning | `<bdo dir="rtl">` | bidi out: the text is not reversed | none |
| 18 | 20:1 | warning | `<ruby>` | ruby layout out: the annotation renders inline after the base, with the `<rp>` parentheses shown: "漢(kan)" | none |

Must NOT be reported: `<noscript>` (21:1) — its content renders, which is
correct for scripting-off.

One diagnostic per element **kind** per document would also be acceptable
(e.g. "3 form controls rendered as empty boxes, first at 9:3"), as long as
every position is listed.
