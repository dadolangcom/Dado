> 2026-12-10: 44 steps, 0 failed checks in Chrome and natively, mean of means 0.33.

# Dashboard parity: native vs Chrome, step by step

The scripted session of `examples/dashboard` (`main.dado --session`, 26 steps)
replayed in headless Chrome by `tools/oracle/dash_session.mjs` and compared
frame by frame with the native PNGs by `tools/oracle/dash_compare.py`.

```
node tools/oracle/dash_session.mjs /tmp/dash_chrome --native /tmp/dash_native
# or separately:
python3 -I tools/oracle/dash_compare.py /tmp/dash_chrome /tmp/dash_native   # diff masks in /tmp/dash_chrome/diff/
```

`dash_session.mjs` uses main.dado's semantics: a virtual clock that replaces
`setTimeout`/`setInterval`/`requestAnimationFrame`/`performance.now`/`Date.now`
and moves in 16 ms frames (so the toast timers expire at the same simulated
time as natively, whatever the screenshots cost), clicks aimed at the centre of
the first match's border box (move, frame, press, frame, release, frame),
hover with no frame, typing one character per frame after a click on the field,
Ctrl held for Ctrl+Enter, then `after` ms (100, 4500 for the last step). The
11 final checks pass in Chrome with the same values as natively. Each step
also writes a JSON with every element box and text line box, the focused
element (with its value and selection) and the pointer.

Box comparison: the native session does not dump boxes, so boxes are compared
from pixels. For every Chrome box (and every Chrome text line box) the compare
searches the (dx, dy) in -6..6 that best aligns Chrome's crop with the native
frame. Every shift found is vertical; no text line or box differs
horizontally by a whole pixel. (A box dump in the native session, i.e.
`live.border_box` per element as JSON lines, would allow exact comparison.)

The numbers below are for the dashboard before its UX changes, against
native frames of Dec 10 01:46.

## Per step

| Step | mean abs | % px > 40 | What differs (category, see below) |
|---|---|---|---|
| 01 overview | 1.35 | 1.17 | T1 text +1 px (58 of 104 lines), C1 glyph AA |
| 02 chart-hover | 1.76 | 1.51 | as 01; E1 native overlay scrollbar at x=1432 (8x704); P3 bar bottom row blended with the base gridline |
| 03 task-added | 1.74 | 1.47 | as 02; I1 task input |
| 04 task-done | 1.80 | 1.47 | as 02 |
| 05 mail | 6.54 | 5.19 | L1 bulk bar 44 px natively vs 32 in Chrome: the whole list 12 px lower (realigning the list alone brings the mean from 6.51 to 1.71); T1; I1 search |
| 06 open-message | 7.26 | 5.91 | L1, T1 (reader body and reply foot +1) |
| 07 j-next | 7.13 | 5.87 | L1, T1 |
| 08 s-star | 7.14 | 5.88 | L1, T1 |
| 09 two-selected | 7.33 | 6.00 | L1, T1, E1 overlay scrollbar on the list |
| 10 archived | 9.24 | 6.77 | **B1 no toast natively** ("2 conversations archived · Undo"), L1, T1 (list realigned: 4.55) |
| 11 search | 7.67 | 5.75 | B1, L1, I1 (value and caret 1 px higher) |
| 12 search-cleared | 9.24 | 6.76 | B1, L1, I1 (placeholder) |
| 13 move-menu | 9.30 | 6.76 | B1, L1; the menu itself matches (size, shadow, radius, dots) |
| 14 menu-closed | 9.27 | 6.80 | B1, L1, **P1 no focus ring on "Move to" natively** |
| 15 compose | 2.77 | 1.57 | B1 (toast still up in Chrome: 12 518 px), T1 |
| 16 compose-errors | 0.93 | 0.81 | T1 only; errors, red borders, caret, toast all match |
| 17 compose-filled | 0.81 | 0.71 | I1 (To, Subject values 1 px higher), **P2 caret drawn at the end of the "bold text" selection natively** |
| 18 sent | 7.27 | 5.86 | L1, T1 |
| 19 contact | 2.23 | 1.99 | T1, I1 (all six text inputs), E1 scrollbar on the contact list |
| 20 settings | 1.11 | 0.93 | T1, I1 |
| 21 prefs-compact | 0.82 | 0.70 | T1, I1 (number input) |
| 22 saved | 0.73 | 0.61 | T1 |
| 23 inbox-compact | 7.88 | 6.41 | L1 (realigned: 2.89), T1 |
| 24 discard-dialog | 1.04 | 0.57 | T1; backdrop, dialog radius and shadow match |
| 25 discarded | 7.90 | 6.40 | L1, T1 |
| 26 toast-gone | 7.88 | 6.39 | L1, T1 |

## Triage

### (a) Layout / boxes

| Id | Difference | Evidence | Owner | Hypothesis |
|---|---|---|---|---|
| L1 | `.bulk` is 44 px natively, 32 px in Chrome; everything below it in the list pane is 12 px lower natively | Chrome `div#bulk` [240,108,455,32]; native checkbox at y 122 vs 116, list from 152 vs 140 | `layout/flex.dado` `min_main_of` / `column_content` | `.bulk` has `height: 44px` and flex-shrink 1 in a column flex whose last item (`.msg-list`, basis = 50 rows) overflows, so it shrinks to its automatic minimum size, min(content size suggestion, specified size suggestion) = min(32, 44) = 32. `column_content` measures with `measure()`, which applies the item's own `height`, so the content suggestion comes out as 44 instead of the content height (30 px pager + 2 px borders). The content suggestion must ignore the preferred `height`. (The dashboard now sets `.bulk { flex: none }`, so both give 44; the bug remains for other pages.) |
| T1 | Text drawn 1 px lower natively whenever the line's leading is odd: 14px/20, 12px/16, 12px/20, 15px/20, 24px/32 (58 of 104 lines in step 01); 13px/18, 11px/16, 28px/36 (even leading) match | per-line alignment: every shift is (0, +1) or (0, 0), never horizontal; e.g. `h1.page-title` 24/32: content 29, leading 3 | `layout/inline_lines.dado:716` (and the list marker, `:748`) | `ah = ascent + (lh - ascent - descent) / 2` keeps the half pixel (1.5 → baseline at x.5, drawn one row lower). Blink floors the ascent-side half-leading; `layout/controls.dado` `half_leading()` already does: use it here too. |
| I1 | Text in single-line text inputs (value, placeholder, caret) 1 px higher natively; selects and textareas match | all `input.input` in steps 01, 05, 11, 12, 17, 19, 20, 21: shift (0, -1); a test page in Chrome: in an input (content 20 px, line-height 20) the cap top is 1 px lower than in a div with the same line box, and the same with `line-height: normal` | `layout/controls.dado` `lay_text` (single) and `control_baselines` | Chrome centres the font's content area (ascent + descent = 17 px for Inter 14) in the inner editor and rounds the 1.5 px up, ignoring line-height; native puts the 20 px line box at the centre and adds the floored half-leading (1). For single-line text controls, use baseline = top + round((h - (asc + desc)) / 2) + asc. |

### (b) Paint

| Id | Difference | Evidence | Owner | Hypothesis |
|---|---|---|---|---|
| P1 | No `:focus-visible` ring on `#move-btn` after Escape closes the menu (Chrome: 2 px #5b7ef0 outline, offset 2) | step 14 crop; Chrome `activeElement` is `#move-btn`, the same as natively (the button is hovered in both) | `live` focus-visible heuristic | the app calls `moveBtn.focus()` inside a `keydown` handler. Chrome matches `:focus-visible` for script focus when the last user interaction was a key press; native seems to keep the modality of the last focus change (the menu item was focused after a click). Set the "keyboard modality" flag on every key down, not only on Tab focus moves. |
| P2 | A caret is drawn at the end of a non-empty selection | step 17: a 1 px dark bar after "bold text" natively; none in Chrome | `layout/controls.dado:796` (`has_caret`) or `paint/controls.dado:488` | Chrome paints no caret while the selection is a range; set `has_caret` only when selection start == end. |
| P3 | Fractional bottom edges: the chart bar's last row is a 50/50 blend with the base gridline natively, solid in Chrome | step 02, x 474: row 611 (58,92,204) in Chrome, (132,151,211) natively; bar rect [452.42, 490.44, 44, 121.56] | `paint` rect snapping (or `backends/raylib` `fill_rect`) | the top is snapped (490) and the unsnapped height added (bottom 611.56, partial coverage). Chrome snaps each edge: bottom = round(y + h). Low impact. |

### (c) Text rendering

| Id | Difference | Evidence | Owner | Hypothesis |
|---|---|---|---|---|
| C1 | Glyph anti-aliasing / sub-pixel x position | after realigning T1, residual 1.2 to 1.7 grey levels on text; ink (sum of darkness) equal within 1% (title 0.996, KPI 0.996, nav 0.990, paragraph 1.005): weights match | `textsys/linux`, `backends/raylib` glyph cache | glyph origins are quantised differently (Chrome positions at 1/4 px in x with `--font-render-hinting=none`); known, not a layout difference. |

### (d) Behaviour

| Id | Difference | Evidence | Owner | Hypothesis |
|---|---|---|---|---|
| B1 | No toast after the bulk Archive (step 10); Chrome shows "2 conversations archived · Undo" until step 15 (4 s). The archive itself happened natively (rows gone, "1–50 of 138", next message open, 28 unread) | dark pixels in the toast band: Chrome 56%, native 0% in steps 10–15; toasts in steps 16, 18, 22, 25 match exactly | `live` (style/layout invalidation) or the JS runtime | step 10 is the only toast whose `toast()` call changes nothing on `#toast` but the `hidden` attribute and child text (`is-error` stays off, so `classList.toggle` is not called); in step 16 the class toggles too. Either un-hiding a `position: fixed` element by `el.hidden = false` alone does not restyle/re-lay it out, or a script error is thrown in `moveMsgs` between `openMsg()` and `toast()`. First check the session log at step 10 for a JS error; then a repro: a hidden fixed div shown by `d.hidden = false` from a click handler. |
| E1 | Overlay scrollbar thumbs natively (overview page after the hover, the message list from step 09, the contact list in step 19); Chrome runs with `--hide-scrollbars` | x 1432–1440, 6 px grey thumb | backend / paint scroll | expected: list it as a Chrome-side setting. For parity frames, either let the session hide the thumbs or accept them. |

### (e) Chrome-side, ignore

- `--hide-scrollbars` (E1 above).
- The caret blink phase in Chrome follows the real clock, not the virtual one; the caret was visible in every Chrome frame here, but it may vary between runs.
- Sub-pixel text positioning with `--font-render-hinting=none --disable-lcd-text` (C1).

## Top differences by visual impact

1. L1 bulk bar height (layout/flex): about 55k px per mail step.
2. B1 missing toast after Archive (live/JS): about 13k px in each of steps 10–15.
3. T1 odd half-leading not floored (layout/inline_lines): about half of all text lines, every step.
4. I1 text input text 1 px high (layout/controls): every text field.
5. P1 no focus-visible ring after keyboard-triggered `focus()` (live).
6. P2 caret drawn with a range selection (layout/paint controls).
7. E1 overlay scrollbars (native only, by design).
8. P3 fractional bottom edge blending (paint).
9. C1 glyph AA (textsys/backend).

## UX changes (examples/dashboard)

- `.bulk { flex: none }`: the bulk bar keeps its designed 44 px in Chrome too (it was squeezed to 32 px).
- The list pane is 472 px (was 456) and the bulk buttons are tighter: with messages selected, "Delete" was clipped by the pane's edge.
- The toast is centred over the main area (left: 240px) instead of the whole window.
- Chart scale: nice maxima 1/2/3/4/5/6/8/10 × 10ⁿ (was 1/2/2.5/5/10), so a week peaking at 260 gets a 0–300 scale instead of 0–500 and the bars use the plot height; gridline labels stay whole numbers.
- "Warehouse capacity" said "optimum below 80%" while the meters turn amber at 60%: now "optimum below 60%".
- "My tasks" and "Recent activity" titles sit on one line (both heads 30 px).
- Character counters under the Notes and About-you textareas are right-aligned with a 6 px gap.

Suggested, not made: a visible label on the icon-only sidebar glyphs (↓ for Mail is unclear), a denser compact mode (hide the snippet line), a y-axis unit on the chart, and keyboard-shortcut hints in the reader buttons' visible text rather than only `title`.
