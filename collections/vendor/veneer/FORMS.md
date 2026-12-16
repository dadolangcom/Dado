# Veneer form controls — contract (DRAFT for review)

Status: **draft**, 2026-12-10. Today form controls are out (SUBSET.md, *HTML*:
"render as empty inline boxes … with a diagnostic", HTM0102; SUBSET.md *UI 4*:
"no caret and no form controls"). This document is what will be built for the
initial production release.

The finish line it is written for: a corporate dashboard (inbox, forms, an
email composer, every basic control) that runs natively through Veneer and
in Chrome 158 and is judged on UX, function, **how similar the native render
is to Chrome**, and **native performance**. Hence three design rules that run
through the whole document:

- **Look like Chrome 158 (light and dark), measured, not guessed.** Every
  metric below marked *(oracle)* is to be confirmed against Chrome 158 with
  `tools/oracle` before it is frozen; the value given is the starting point
  (Chromium's `html.css` and `ui/native_theme/native_theme_base.cc`).
- **Author CSS wins the way it wins in Chrome.** A dashboard restyles its
  inputs and buttons (border, border-radius, padding, background, font); the
  result must be Chrome's result, including Chrome's rule that an
  author-styled text field or button drops its native frame.
- **An edit costs a control, not a document.** Typing, moving the caret,
  toggling a checkbox or blinking the caret never re-runs the cascade or lays
  out the document, unless the page's own selectors depend on the state that
  changed (see [Invalidation](#invalidation-and-performance)).

## The rules

1. **An element, an input type, an attribute is in or out, whole** (as
   SUBSET.md rule 1 for properties). In means: rendered, interactive, and with
   the behaviour its HTML section gives, cited next to it.
2. **Out behaves like invalid.** An `<input type>` that is out behaves as an
   *invalid* `type` value does in HTML: the input is in the Text state
   (§4.10.5: "the missing value default and the invalid value default are the
   Text state"). `input.type` reads `"text"`, exactly as in a browser that
   lacks the type, so feature detection works. An out attribute is ignored as
   an unknown attribute is. Each gets a diagnostic.
3. **Nothing goes to a network.** Submission never navigates: the form data
   set and the submission parameters are handed to the host
   ([Submission](#form-submission-and-reset)). Network-only attributes are
   ignored silently, as SCRIPTING.md decision 1 does for `<script>`.
4. **Behaviour that has no CSS is NATIVE** and lives in code: the UA
   stylesheet sets what CSS can say; layout lays out a control's inside; paint
   draws its native parts; live edits. Each NATIVE behaviour is named in this
   file with the stage that owns it.
5. **Scripts see the HTML DOM interfaces listed here, member by member**, under
   SCRIPTING.md's rules (a member not listed is out: JS0301).

---

## Elements and input types

| Markup | Here | Spec |
|---|---|---|
| `<form>` | **in**: form owner, `elements`, submission (to the host), reset, implicit submission, `novalidate` | §4.10.3, §4.10.21 |
| `<label>` | **in**: labeled control (`for`, or first labelable descendant), activation forwards the click | §4.10.4 |
| `<input type=text search tel url email password>` | **in**: single-line text field | §4.10.5.1.2–6 |
| `<input type=number>` | **in**: text field + spin box | §4.10.5.1.12 |
| `<input type=range>` | **in**: slider | §4.10.5.1.13 |
| `<input type=checkbox>`, `radio` | **in** | §4.10.5.1.15–16 |
| `<input type=submit reset button>` | **in**: push buttons | §4.10.5.1.19, .21, .22 |
| `<input type=image>` | **in**, as the HTML Standard renders it when the image is not available (none ever is): a submit button labelled with `alt` (else "Submit"); submits `name.x=0`, `name.y=0` (HTM0115 note) | §4.10.5.1.20 |
| `<input type=hidden>` | **in**: `display: none`, value submitted | §4.10.5.1.1 |
| `<input type=date month week time datetime-local>` | **out for now** → Text state (rule 2), HTM0111 | |
| `<input type=color>` | **out for now** → Text state, HTM0111 | |
| `<input type=file>` | **out for now** → Text state, HTM0111 (a host file picker is a later candidate) | |
| `<button>` (`submit`, `reset`, `button`) | **in** | §4.10.6 |
| `<select>` drop-down (no `multiple`, display size 1) | **in**: popup drawn by the page | §4.10.7 |
| `<select>` list box (`multiple` or `size` > 1) | **in** | §4.10.7 |
| `<option>`, `<optgroup>`, `<hr>` in `<select>` | **in** (the hr renders as a separator row) | §4.10.8–10 |
| `<datalist>`, the `list` attribute | **out for now**: no suggestion drop-down; `datalist` stays `display: none` (HTM0112 note) | §4.10.8 |
| `<textarea>` | **in**: multi-line text area, internal scrolling | §4.10.11 |
| `<output>` | **in**: ordinary inline (as today) plus value/defaultValue/reset | §4.10.12 |
| `<progress>` | **in** (indeterminate: Chrome's first animation frame, static — animation is out by design) | §4.10.13 |
| `<meter>` | **in** | §4.10.14 |
| `<fieldset>`, `<legend>` | **in**, now with the rendered legend on the top border as Chrome draws it | §4.10.15–16, §15.3.12 |
| `contenteditable` | **in**, minimal (see [contenteditable](#contenteditable)) | §6.8 |
| `designMode` | **out** (HTM0114 warning) | §6.8 |
| `<selectlist>`, customizable `<select>` (`appearance: base-select`, `::picker()`) | **out for now**: `base-select` is not a valid `appearance` value here (CSS0102 as for any unknown keyword) | HTML 2025+ |

### Attributes

| Attribute | Here |
|---|---|
| `name`, `value`, `checked`, `selected`, `disabled`, `readonly`, `required`, `placeholder`, `maxlength`, `minlength`, `min`, `max`, `step`, `size`, `cols`, `rows`, `wrap` (`soft`/`hard`), `multiple` (select, email), `form`, `for`, `label` (option/optgroup), `autofocus`, `tabindex`, `type`, `formnovalidate`, `novalidate`, `dirname` (always `ltr`: bidi is out) | **in** |
| `pattern` | **in**, matched with the ECMAScript `v`-flag rules of §4.10.5.3.6 by the regular-expression engine of quickjs-ng (see Open question 1). An invalid pattern is ignored, as in browsers, with HTM0116 (error) |
| `action`, `method` (`get`/`post`), `enctype`, `target`, `formaction`, `formmethod`, `formenctype`, `formtarget` | **in as data**: handed to the host with the submission; nothing is fetched (HTM0113 note, once per form with `action` or `target`) |
| `method=dialog` | **out for now** (dialogs are out): submission to the host as `method` "dialog" |
| `accept-charset` | ignored silently (submission is UTF-8 text handed to the host) |
| `autocomplete`, `inputmode`, `enterkeyhint`, `autocapitalize`, `autocorrect`, `spellcheck`, `writingsuggestions` | ignored silently: hints for virtual keyboards, autofill and spellcheck, none of which exists here |
| `list` | out (HTM0112) |
| `accept`, `capture` (file), `alt` (image: in), `src`/`width`/`height` on `type=image` | out with `file`; `src` never loads (HTM0115) |
| `popovertarget`, `popovertargetaction`, `command`, `commandfor` on buttons | out for now (popovers are out): the button does nothing more than a `type=button` |

## The look: user-agent stylesheet and native parts

Chrome renders controls with `appearance: auto` through its native theme;
`html.css` gives the box model. Veneer does the same split: **style/ua.css**
gives Chrome's box model (exact computed values: `getComputedStyle` must
agree with Chrome), and **paint** draws the native frame and parts from the
theme table below. Rounded corners come from the border-radius support being
added in parallel (`border-radius` in the subset; paint helpers named in the
plan).

### `appearance` (CSS UI 4 §8.2) — **in**, whole

Grammar: `none | auto | <compat-auto> | textfield | menulist-button`
(`<compat-auto>` = `searchfield textarea checkbox radio menulist listbox meter
progress-bar button`), computed as UI 4 says (compat values behave as `auto`
on the element they name, `textfield` on `type=search` and `menulist-button`
on a drop-down select keep their meanings). Its effect, per control
(the *effective* appearance, Chrome's `LayoutTheme::AdjustStyle`):

- **`none`**: no native frame and no native part. The control is its CSS box:
  author background, border and radius paint as on any element. A checkbox
  or radio with `appearance: none` is an empty inline-block (the common
  custom-checkbox pattern); `:checked` still matches. A drop-down select has
  no arrow; a number input has no spin box; range, progress and meter draw
  nothing natively (their CSS box only).
- **`auto`**: the native parts are drawn (check mark, radio dot, select arrow,
  spin box, slider, bars). The native **frame** (fill + 1px border + radius,
  drawn instead of the CSS background and border) is drawn for text fields,
  textarea, push buttons, select, unless the control is **author-styled**:
  an author-origin declaration (author or inline style, not UA, not user) of
  any `background-*` longhand (except `background-clip`/`-origin` alone), any
  `border-*-width/-style/-color` longhand, or any `border-*-radius` longhand
  applies to it. Author-styled → the frame is not drawn and the CSS
  background and border paint instead (as Chrome falls back to "primitive
  appearance"); a select keeps its native arrow (Chrome's `menulist-button`).
  Checkbox, radio, range, progress and meter stay native even when
  author-styled (Chrome), with the author's CSS box painted under them.
- **`textfield`** on `type=search`/`number`: as `auto` without the spin box.
  **`menulist-button`** on a select: as author-styled `auto`.
- `-webkit-appearance`, `-moz-appearance`: vendor prefixes, CSS0203 as today
  (pages that write `appearance` unprefixed — every modern one — are served).

The cascade records the author-styled bit (`ComputedStyle.ui.author_frame`):
it is the one piece of origin information that reaches computed style.

### Theme colours (light scheme; dark scheme with `color-scheme`/host dark *(oracle)*)

`color-scheme` stays out, so nothing can opt a page into dark controls:
**v1 uses the light theme always**, which is what Chrome does for a page
without `color-scheme: dark` (Open question 2). Values (Chromium
`native_theme`, controls refresh):

| Token | Light (all *(oracle)* unless taken from native_theme_base: border width 1px, radii 2px / round / pill, checkbox 13px, slider track 8px, thumb 16px) |
|---|---|
| accent (checked fill, slider, progress value) — `accent-color: auto` | `#0075FF`; hovered `#005CC8`; pressed `#3700A6` *(oracle)* |
| `accent-color: <color>` | that colour; hovered/pressed darkened as Chrome does *(oracle)* |
| control border | `#767676`; hovered `#4F4F4F`; pressed `#8D8D8D` |
| field fill (text field, textarea, select, checkbox unchecked) | `#FFFFFF` (`Field`) |
| button fill | `#EFEFEF` (`ButtonFace`); hovered `#E5E5E5`; pressed `#F5F5F5` |
| disabled | border `rgba(118,118,118,0.3)`, fill `rgba(239,239,239,0.3)` (button) / `rgba(255,255,255,0.3)`… text `rgba(16,16,16,0.3)` *(oracle)* |
| slider/progress track | `#EFEFEF` with border `#B2B2B2` *(oracle)* |
| meter: optimum / suboptimum / even-less-good | `#107C10` / `#FFB900` / `#D83B01` *(oracle)* |
| focus ring (`outline-style: auto`) | 2px `#101010` outside the border box, following its radius, inner 1px `#FFFFFF` *(oracle)* |
| selection (focused text control) | `Highlight` (`#3367D6` at 0.8? *(oracle)*) / `HighlightText` |
| placeholder text | `darkgray` (`#757575` *(oracle)*) |
| select popup | fill `Field`, border 1px `#767676`, highlighted row `SelectedItem` |

The values live in one table in paint (`paint/theme.dado`), keyed by part and
state, so calibration is one file.

### Geometry (Chrome 158; native_theme_base and html.css)

| Control | UA box (computed, as Chrome) | Native drawing |
|---|---|---|
| text field (`input` text kinds, number) | `font: 13.333px` system-ui *(oracle: Chrome's `-webkit-small-control`)*, `padding-block: 1px; padding-inline: 2px; border: 2px inset ButtonBorder; background-color: Field; color: FieldText`, `display: inline-block` | frame: fill Field, 1px border `#767676` at the border-box edge, radius 2px |
| textarea | `font-family: monospace; font-size: 13.333px; padding: 2px; border: 1px solid #767676; white-space: pre-wrap; overflow-wrap: break-word; overflow: auto; resize: both` | frame: as text field (radius 2px) |
| checkbox | `margin: 3px 3px 3px 4px; box-sizing: border-box`; used size 13×13px when `width`/`height` are auto (NATIVE intrinsic size, as a replaced element) | 13×13 (scaled to the content box), radius 2px; unchecked: 1px border; checked: accent fill + white check mark (stroke 0.16 × height); indeterminate: accent fill + 8×2 white dash |
| radio | `margin: 3px 3px 0 5px; box-sizing: border-box`; 13×13 | circle, 1px border; checked: accent border + accent dot inset 20 % |
| push button (`button`, input submit/reset/button/image) | `padding-block: 1px; padding-inline: 6px; border: 2px outset ButtonBorder; background-color: ButtonFace; color: ButtonText; text-align: center; box-sizing: border-box; font-size: 13.333px` | frame: fill per state, 1px border, radius 2px *(oracle: Chrome draws 1px inside the 2px computed border)* |
| select (drop-down) | `border: 1px solid #767676; border-radius: 0; background-color: Field; color: FieldText; box-sizing: border-box; white-space: pre; padding: 0` + NATIVE inline padding for the arrow | frame radius 4px *(oracle)*; arrow: chevron, stroke 2px, at the inline end inside the padding box |
| select (list box) | as drop-down, `overflow-y: auto; vertical-align: text-bottom; white-space: nowrap`; options `display: block; padding-inline: 2px 1px; min-block-size: 1.2em`; optgroup label bold; selected rows `SelectedItem`/`SelectedItemText` (focused) or `#CECECE` (not focused) *(oracle)* | frame radius 2px |
| number spin box | 15px wide *(oracle)* at the inline end of the content box, full content height; the editor shrinks by that width | two triangles (up/down), drawn when the input is hovered or focused; pressed half darker |
| range | `inline-size: 129px; block-size: 16px; margin: 2px; box-sizing: border-box` *(oracle)* | track 8px high, radius 40 (pill), left part accent; thumb 16×16 circle, accent, 1px border |
| progress | `inline-size: 10em; block-size: 1em; vertical-align: -0.2em` (as today) | track pill, value bar accent; indeterminate: Chrome's frame-0 bar |
| meter | `inline-size: 5em; block-size: 1em; vertical-align: -0.2em` (as today) | track pill + level colour |
| fieldset | as today (`border: 2px groove ThreeDFace`, …) | rendered legend sits on the top border (below) |

**Intrinsic sizes** (NATIVE, layout; HTML §15.5 and Chrome's
`TextFieldIntrinsicInlineSize`):

- **text field**: content inline size = `ceil(size × avg) + (max − avg)` where
  `size` is the `size` attribute (default 20, §4.10.5.3.4), `avg` the font's
  average character width (OS/2 `xAvgCharWidth`) and `max` its maximum
  advance (hhea `advanceWidthMax`, rounded); a face without a valid
  `xAvgCharWidth` uses the advance of "0" for `avg` and adds nothing. Number:
  plus the spin box width. Block size: the line height (`line-height:
  normal` of the font). Both are the `auto` sizes; author `width`/`height`
  win as usual. These need two new `text.FontMetrics` fields.
- **textarea** (§4.10.11): content inline size = `ceil(cols × avg)` (cols
  default 20); block size = `rows × line-height` (rows default 2). Chrome adds
  a classic scrollbar's width; Veneer uses overlay scrollbars (SUBSET.md,
  *Scrolling*), so nothing is added — a documented 15px difference *(oracle;
  Chrome on Linux with overlay scrollbars adds none)*.
- **push buttons**: shrink-to-fit of the label; `<input>` buttons' label is
  `value`, else "Submit"/"Reset"/"" (§4.10.5.1.19/.21/.22), `image`: `alt`.
  Content is centered in the block axis when the button is taller than it
  (HTML §15.5.2 *button layout*: the anonymous button content box).
- **select drop-down**: inline size = the widest option label + arrow area
  *(oracle: Chrome reserves `padding-inline-end` ≈ 20px for the arrow)*; block
  size = line height. **list box**: widest option; block size = display size ×
  option row height.
- checkbox/radio/range/progress/meter: the fixed sizes above.

### Text inside controls

The control's value (or placeholder, or button label, or selected option's
label) is laid out by layout *inside* the control's content box, in a
**control island**: its own text runs, lines and glyphs, separate from the
document's fragment arrays (see Invalidation). The island's text is styled
by the control's computed style, with these forced (NATIVE): `white-space:
pre` (single-line fields, button labels, select label), the textarea's own
`white-space` (`pre-wrap` by the UA; `wrap=off` → `pre`), `text-transform:
none`, `text-overflow: clip`. Chrome applies `text-transform` to input text;
here it does not (documented difference) — it keeps byte offsets of caret and
selection identical between the value and the laid-out text. Single-line
fields centre their line in the block axis when taller than it (Chrome).
`text-align`, `letter-spacing`, `word-spacing`, fonts and colour apply.

`type=password` shows one U+2022 BULLET per grapheme cluster of the value
(Chrome: per code point *(oracle)*); caret offsets are mapped.

### `::placeholder` — **in** (Pseudo-Elements 4 §4.3; HTML §4.10.5.3.10)

Allowed on `input` and `textarea`; the in-subset properties apply as for
`::first-line` in CSS (font, colour, background, text-decoration, letter- and
word-spacing, `opacity`). UA: `::placeholder { color: darkgray }` *(oracle:
Chrome `#757575`)*. Shown when the value is empty (even while focused, as
Chrome). Line breaks in a placeholder are removed (§4.10.5.3.10). CSS0504 no
longer applies to `::placeholder`.

`::selection`, `::file-selector-button`, the `::-webkit-*` control parts stay
out (CSS0504 / CSS0507); the selection uses `Highlight`/`HighlightText`.

### Rendered legend (§15.3.12) — NATIVE

The first `legend` child of a fieldset that is not floating or absolutely
positioned is the *rendered legend*: layout places it so that its margin box
is centred on the fieldset's top border (block-start), at the inline start
plus the fieldset's padding-inline-start; the fieldset's content starts below
max(legend, border). Paint does not draw the top border under the legend's
border box (plus 0 gap) *(oracle)*. The SUBSET.md "legend is a plain block"
note is withdrawn.

### Properties that change meaning

| Property | Before | Now |
|---|---|---|
| `appearance` | out | **in** (above) |
| `accent-color` | in, no visible effect | colours checkbox, radio, range, progress (Chrome) |
| `caret-color` | in, no effect | the caret's colour (`auto` = `currentcolor`) |
| `cursor` | in, no effect | still not drawn; the host may read it (`live.cursor_at`) |
| `resize` | in, no effect | **in**: textarea (and any scroll container with `resize ≠ none`, CSS UI 4 §5.1) shows Chrome's grip (two diagonal strokes, 1px, `#767676`, bottom-right 13×13 *(oracle)*); dragging it sets the element's inline `width`/`height` (as Chrome does) |
| `user-select` | in, no effect | text controls always select (Chrome ignores `user-select` inside their editor); page text selection stays out for now, so elsewhere still no effect |
| `field-sizing` | out | out (CSS0201) |

## The control state (HTML §4.10.5.4, §4.10.17)

Every control has, in the `forms` package, an entry created on first use
(no entry = the defaults the attributes give, which is what a static render
uses). Entries are keyed by the element (lexbor node address; lexbor frees no
node while the document lives) and survive restyles.

| State | Controls | Rules |
|---|---|---|
| value, **dirty value flag** | text kinds, number, range, hidden (mode *default*), textarea (*raw value*) | §4.10.5.4 value modes: *value* (text, number, range, email…), *default* (hidden, submit, reset, button, image), *default/on* (checkbox, radio). While not dirty, value follows the `value` attribute / textarea child text. Setting `.value` or user editing makes it dirty. Value sanitization per type (§4.10.5.1.*): newlines stripped (text kinds), trimmed (url, email), number/range parsed (invalid → "", range clamped and step-aligned, default the midpoint). |
| checkedness, **dirty checkedness flag** | checkbox, radio | follows `checked` while not dirty; radio groups (§4.10.5.1.16): checking one unchecks the others of its group (same form owner, tree and name). |
| indeterminate | checkbox | IDL only. |
| selectedness, dirtiness | option | §4.10.7 selectedness setting algorithm (display size 1 without `multiple`: exactly one selected unless none is enabled). |
| selection: start, end, direction | text kinds, textarea | byte offsets into the value internally (UTF-8); the IDL exposes UTF-16 code units (§4.10.18.8); always on grapheme boundaries after user edits. |
| user validity | candidates | §4.10.18.2 "user validity": set when the user changes the value and blurs, or on a submission attempt; drives `:user-valid`/`:user-invalid`. |
| custom validity message | candidates | `setCustomValidity`. |
| open | drop-down select | the popup. |
| undo history | text kinds, textarea | per control, coalescing typed runs; cleared when script sets the value. |

## Editing (text fields and textarea)

The user edits the focused, mutable (not disabled, not readonly) control.
Keys arrive through `live.key_down(p, key, text, mods)` (DOM `key` values) and
committed text through `live.text_input(p, text)` (IME commit, dictation).
On macOS hosts (`Options.mac_keys`, default by `#OS`) *Primary* is Meta
(Cmd) and *Word* is Alt; elsewhere both are Ctrl.

| Key | Effect | `inputType` |
|---|---|---|
| printable text (`text` ≠ "") without Ctrl/Meta | replace the selection by the text | `insertText` |
| Backspace / Delete | delete the selection, else the grapheme cluster before/after the caret | `deleteContentBackward` / `Forward` |
| Word+Backspace / Word+Delete | delete to the previous/next word boundary (UAX #29) | `deleteWordBackward` / `Forward` |
| ArrowLeft / ArrowRight | collapse the selection to its start/end, else move one grapheme cluster | |
| Word+Arrow | move to the previous word start / next word end (Chrome: Windows word-end skips trailing space *(oracle)*) | |
| Home / End (mac: Cmd+Left/Right) | line start / end (textarea: the visual line) | |
| Primary+Home / Primary+End (mac: Cmd+Up/Down) | value start / end | |
| ArrowUp / ArrowDown | textarea: the visual line above/below at the remembered x; single-line: start/end (Chrome on mac; on others nothing *(oracle)*); number: step | |
| PageUp / PageDown | textarea: one visible height | |
| Shift + any move | extend the selection (the anchor stays) | |
| Primary+A | select all | |
| Primary+C / X / V | copy / cut / paste through the host clipboard (below); not for `password` (copy/cut do nothing, as Chrome) | `deleteByCut`, `insertFromPaste` |
| Primary+Z / Primary+Shift+Z (and Ctrl+Y off mac) | undo / redo | `historyUndo` / `historyRedo` |
| Enter | textarea: insert U+000A (`insertLineBreak`); single-line: implicit submission | |
| Tab | focus navigation (as today); never inserted |
| Escape | `type=search`: clear the value (`input` event) *(oracle)* |

Pointer: a press in the editor places the caret at the nearest cluster
boundary; drag extends; double click selects a word, triple click the line
(single-line: all); Shift+press extends. Text is never dragged (drag and
drop is out).

Constraints applied while editing: `maxlength` (in UTF-16 code units,
§4.10.18.3) truncates inserted text, never existing text; `readonly`/disabled
reject every edit (selection and copy still work on readonly); number fields
accept only `0-9 . e E + -` keystrokes (Chrome); single-line fields strip
line breaks from pasted text. Scrolling inside the field keeps the caret
visible (horizontal for single-line, the textarea's own scroll for
textarea), with Chrome's margin of 0px *(oracle)*.

**Caret**: 1px wide, the line's height, colour `caret-color`; shown only in the
focused, mutable text control and only while the page's window is focused
(`live.set_window_focus`). It blinks on the host's frame clock: visible
500 ms, hidden 500 ms *(oracle: Chrome uses the platform rate, 500 ms on
Linux/Windows)*, restarting visible after every edit or move. The selection
is painted only while the control is focused.

**Events** (Input Events 2, UI Events, HTML §4.10.5.5): per edit
`keydown` → `beforeinput` (cancelable; canceling stops the edit; not fired
for undo/redo… as Chrome *(oracle)*) → the change → `input` (`InputEvent`:
`inputType`, `data`, `isComposing` false) → `keyup`. `change` fires when the
control loses focus (or Enter in a single-line field) and the value changed
since it gained focus. `select` fires (queued, after the task) when the
selection changes by `select()`/`setSelectionRange()`/select-all.
Composition events (`compositionstart`…) and `ClipboardEvent` (`copy`, `cut`,
`paste`) are **out for now**: not fired (their interfaces read as undefined:
JS0301).

**Clipboard** (host): `live.Clipboard` is a trait the host passes to
`live.frame` (`read_text`, `write_text`; plain text only). Without one, a
page-local clipboard is used. Scripts have no clipboard API
(`navigator.clipboard` out).

## Spin box, slider, checkboxes, radios, buttons

- **number** (§4.10.5.1.12, §4.10.5.4 `stepUp`): ArrowUp/ArrowDown step by
  `step` (default 1, `any` → 1 for the UI), clamped to `min`/`max`, aligned to
  the step base (`min`, else `value` attribute, else 0); pressing the spin
  box's upper/lower half steps once, then repeats every 50 ms after 250 ms
  *(oracle)* while held; the wheel steps while the field is focused and the
  pointer is over it (Chrome). Each step fires `input`; `change` fires when
  the field loses focus (keyboard) or on release (spin button) *(oracle)*.
  Sanitization: a non-number value is "", shown as typed only while the user
  types (Chrome keeps the raw text in the editor and reports `badInput`).
- **range** (§4.10.5.1.13): press on the track moves the thumb there; drag
  follows; ArrowLeft/Down −step, ArrowRight/Up +step, PageUp/PageDown ±10 % of
  the range *(oracle)*, Home/End min/max. `input` on every change, `change` on
  release / per key.
- **checkbox / radio**: activation (§4.10.5.1.15–16): a click (pointer, Space
  key up, `click()`) toggles before dispatch (legacy-pre-activation), restores
  if the click is canceled, else fires `input` then `change`. Radios: Arrow
  keys move to and check the next/previous radio of the group (and focus it);
  only the checked radio of a group is in the Tab order (or the first, when
  none is checked) (§6.6.3, Chrome).
- **buttons** (§4.10.6): activation submits (submit), resets (reset) or does
  nothing (button); Enter (keydown) and Space (keyup) activate (live already
  does this for `button`; now also for input buttons). Disabled controls are
  not focusable, get no `click` from the pointer and no activation.
- **label** (§4.10.4): a click on a label (not on interactive content inside
  it) runs the labeled control's activation (`click` on the control); a
  press on a label focuses the control.

## Select

**Drop-down** (`multiple` absent, display size 1). The select shows the
selected option's label (or the first, or nothing). Opening: a primary press
on it (toggles), Alt+Down / Alt+Up / F4, Space or Enter? *(oracle: Space opens
on Linux/Windows, Enter does not)*. While open, **the page draws the popup**
(top layer, above everything, not clipped by ancestors): a list of the
options (optgroup labels bold and inert, options indented 1em in a group
*(oracle)*, disabled ones `GrayText`, `hr` a separator), at least as wide as
the select, below it (above when there is no room below in the viewport),
at most 20 rows tall, scrolling inside when longer. Option rows use the
option's computed `color`, `background-color`, `font-*` (Chrome on
Linux/Windows). The highlighted row follows the pointer and Up/Down
(Home/End/PageUp/PageDown, type-ahead by label prefix); Enter, Space or a
primary release on a row chooses it; Escape, a press outside, Tab
(chooses *(oracle)*), losing window focus or a scroll close it. Choosing a
different option fires `input` then `change` at the select. While closed and
focused, Up/Down/Home/End/type-ahead change the selection directly (Chrome
on Linux/Windows) with `input`+`change`. `:open` matches the open select.
*Decision:* page-drawn, not host-drawn: every host (raylib, headless snap)
gets the same popup, it can be tested with goldens, and it looks the same as
Chrome's Linux/Windows popup. A host-drawn mode is a later candidate.

**List box** (`multiple` or display size > 1): the options are laid out as
rows inside the select (a scroll container, scrolled by wheel/keys, overlay
scrollbar from the scrolling work). Click selects one; with `multiple`,
Primary+click toggles and Shift+click selects a range; Up/Down move (with
Shift: extend), Space toggles (multiple). `input` + `change` per user change.

## Form submission and reset (§4.10.21, §4.10.22)

- **Submission** runs on: a submit button's activation, implicit submission
  (Enter in a single-line field of a form whose default button is enabled —
  its activation — or, with no submit button, when the form has at most one
  field that blocks implicit submission), `form.requestSubmit(submitter?)`,
  and `form.submit()` (which skips validation and the `submit` event, as
  HTML says). Steps: unless `novalidate`/`formnovalidate`, *interactively
  validate* (below); fire `submit` (`SubmitEvent`, `submitter`, cancelable);
  if not canceled, build the **form data set** (§4.10.21.4: name/value
  pairs of the submittable, non-disabled controls in tree order; checkboxes
  and radios only when checked, value default "on"; selects: each selected
  option; image buttons `x`/`y`; `dirname` pairs; the submitter's own pair)
  and hand a `Submission` to the host: form, submitter, the resolved
  `action`, `method`, `enctype`, `target` (submitter overrides), and the
  entries. The host polls them (`live.take_submissions`). Nothing navigates,
  nothing is encoded (the host may, with the enctype given).
- **Reset**: a reset button's activation or `form.reset()`: fire `reset`
  (cancelable); unless canceled, each control's reset algorithm (value and
  dirty flags back to the attributes, checkedness, selectedness, `output`
  default value).

## Constraint validation (§4.10.20)

Candidates as today (`css/selectors/forms.dado`, moving to `forms/`).
`ValidityState` flags: `valueMissing`, `typeMismatch` (email per §4.10.5.1.5,
url by the URL parser's scheme check as today — documented), `patternMismatch`,
`tooLong`/`tooShort` (only after a user edit, dirty flag, §4.10.18.3),
`rangeUnderflow`/`rangeOverflow`, `stepMismatch` (number and range), `badInput`
(number with non-numeric typed text), `customError`, `valid`. Static renders
keep today's attribute-only answers.

**Interactive validation** (submission): `invalid` events at each invalid
control (cancelable, not bubbling); the first invalid control whose
`invalid` was not canceled is focused and scrolled into view, and its
`validationMessage` is handed to the host (`live.take_validation_reports`);
**no bubble is drawn** (out for now: the host shows its own). Messages are
Chrome's English texts ("Please fill out this field.", "Please include an
'@' in the email address. 'x' is missing an '@'.", …) *(oracle)*.

Pseudo-classes now answer from the live state: `:checked`, `:indeterminate`,
`:default`, `:placeholder-shown`, `:blank`, `:valid`, `:invalid`,
`:in-range`, `:out-of-range`, `:read-only`, `:read-write`, `:enabled`,
`:disabled`, `:required`, `:optional`, `:open`, and now **`:user-valid` /
`:user-invalid`** (Selectors 4; they move from "never" to matched).
`:autofill` still never matches.

## Invalidation and performance

The state a control shows is in three places, each with its own path:

| Change | Examples | Path |
|---|---|---|
| **paint-only** | caret blink, caret move or selection change with no scroll change, hover/press of a native part (spin, thumb, popup row highlight) | no style, no layout: paint again (`needs_paint`) |
| **control relayout** | the value changed (typing, paste, script `.value`), the internal scroll changed, checkedness/selection that changes the rendering, select label, popup open/close/scroll | `layout.relayout_control` rebuilds that control's island (text shaped again, lines, caret/selection rects) inside its **unchanged** border box; then paint. O(size of the control's text). |
| **restyle** | a DOM mutation (attributes, `value` attribute, options added), user-action state (`:hover`/`:focus`), **or** a control state change that a page selector depends on | the existing full restyle + layout (incremental restyle is future work) |

Rules that make it hold:

1. **Form state is not DOM.** Changing a value, checkedness, selection,
   open state never bumps `dom.generation()`; it marks the control dirty in
   the `forms.Store` with a change kind (value, checkedness, selection,
   open, validity).
2. **Selector dependencies.** Style records which state-dependent
   pseudo-classes the document's style rules use (author and user sheets;
   the UA sheet is written to use none of them): `DEP_VALUE` (`:valid
   :invalid :user-valid :user-invalid :placeholder-shown :blank :in-range
   :out-of-range`), `DEP_CHECKED` (`:checked :indeterminate`), `DEP_OPEN`
   (`:open`). A control change restyles only if its kind is in the
   document's dependencies. A dashboard with `input:invalid { … }` therefore
   restyles per keystroke (correctness first); one without, never.
   (Scoped restyle of the control and its ancestors is the next step and is
   out of this plan.)
3. **A control's border box does not depend on its value.** True for every
   in control: text fields and textarea size from `size`/`cols`/`rows`
   (`field-sizing: content` is out); a drop-down select sizes from its
   widest option, not the selected one; buttons label from attributes (DOM
   change). `relayout_control` checks it and answers false if the box would
   change, and the caller then lays the document out (never wrong, only
   slower).
4. **Islands are heap-owned**, replaced in place: a long typing session does
   not grow the generation arena.
5. **Caret blink** is a paint parameter (`paint` takes `caret_on`); `live.frame`
   flips it on the clock and sets `needs_paint` only when it flips.

Budget (to be measured on the dashboard): a keystroke in a field ≤ 1 ms of
Veneer work outside paint on the reference machine, with no restyle.

## Focus

HTML §6.6: focusable areas as today (live/input.dado) plus: `input` types
that are in and not hidden, `select`, `textarea`, `button`, `summary`,
`[tabindex]`; disabled controls are not. Radio-group Tab order (above).
`autofocus`: the first connected element with it is focused when the page
finishes loading (§6.6.6), with `:focus-visible` for text controls only.
Focus ring: the UA `:focus-visible { outline: auto }` now matters; paint's
`outline-style: auto` is Chrome's ring (table above), drawn outside the
border box with `outline-offset` (UA: `0` for controls, Chrome) and following
the border radius.

## Scripting: DOM additions

Added to SCRIPTING.md's subset table (`script/js/prelude.js`); the out list
loses `FORMS`/`INPUT` entries it now covers. Element wrappers get the
interface by local name (`input` → `HTMLInputElement`, …); every element still
has `Element`'s members. `HTMLElement` stays an interface name only for
`instanceof` (it is in GLOBALS so `el instanceof HTMLElement` works).

| Interface | Members (in, whole) |
|---|---|
| `Element` (additions) | `focus()` (options `{preventScroll}`), `blur()`, `tabIndex` |
| `Document` (additions) | `activeElement`, `hasFocus()`, `forms` (snapshot) |
| `HTMLFormElement` | `elements`, `length`, `name`, `action`, `method`, `enctype`, `target`, `noValidate`, `submit()`, `requestSubmit(submitter?)`, `reset()`, `checkValidity()`, `reportValidity()` |
| `HTMLFormControlsCollection` | snapshot (SCRIPTING.md: lists are snapshots): `length`, `item(i)`, `namedItem(name)` (a `RadioNodeList` snapshot for several), index access, named access by `name`/`id` |
| `RadioNodeList` | `value` (get/set), `length`, `item`, index access |
| `HTMLInputElement` | `type`, `name`, `value`, `defaultValue`, `checked`, `defaultChecked`, `indeterminate`, `disabled`, `readOnly`, `required`, `placeholder`, `maxLength`, `minLength`, `min`, `max`, `step`, `size`, `pattern`, `multiple`, `autofocus`, `form`, `labels`, `valueAsNumber`, `stepUp(n)`, `stepDown(n)`, `select()`, `selectionStart`, `selectionEnd`, `selectionDirection`, `setSelectionRange()`, `setRangeText()`, `willValidate`, `validity`, `validationMessage`, `checkValidity()`, `reportValidity()`, `setCustomValidity()`, `formAction`, `formMethod`, `formEnctype`, `formTarget`, `formNoValidate`, `alt` |
| `HTMLTextAreaElement` | `name`, `value`, `defaultValue`, `textLength`, `rows`, `cols`, `wrap`, `disabled`, `readOnly`, `required`, `placeholder`, `maxLength`, `minLength`, `form`, `labels`, `select()`, selection members and `setRangeText()`, validation members, `type` ("textarea") |
| `HTMLSelectElement` | `name`, `value`, `type`, `multiple`, `size`, `disabled`, `required`, `form`, `labels`, `options`, `selectedOptions`, `selectedIndex`, `length`, `item()`, `namedItem()`, `add(option, before?)`, `remove(index?)`, validation members |
| `HTMLOptionsCollection` | snapshot: `length`, `item`, `namedItem`, `selectedIndex`, index access |
| `HTMLOptionElement` (+ `new Option(text, value, defaultSelected, selected)`) | `value`, `text`, `label`, `selected`, `defaultSelected`, `disabled`, `index`, `form` |
| `HTMLOptGroupElement` | `label`, `disabled` |
| `HTMLButtonElement` | `type`, `name`, `value`, `disabled`, `form`, `labels`, `formAction`…`formNoValidate`, validation members |
| `HTMLLabelElement` | `htmlFor`, `control`, `form` |
| `HTMLFieldSetElement` | `disabled`, `name`, `form`, `elements`, `type`, validation members |
| `HTMLLegendElement` | `form` |
| `HTMLOutputElement` | `value`, `defaultValue`, `htmlFor` (DOMTokenList), `name`, `form`, `labels`, `type`, validation members |
| `HTMLProgressElement` | `value`, `max`, `position`, `labels` |
| `HTMLMeterElement` | `value`, `min`, `max`, `low`, `high`, `optimum`, `labels` |
| `ValidityState` | the eleven flags above |
| `FormData` | `new FormData(form?, submitter?)`, `append`, `delete`, `get`, `getAll`, `has`, `set`, `entries`, `keys`, `values`, `forEach`, `[Symbol.iterator]` (string values only; a `Blob` argument is out with `Blob`) |
| `SubmitEvent` | `submitter` |
| `InputEvent` | `data`, `inputType`, `isComposing` (always false) |
| events | `input`, `change`, `beforeinput`, `submit`, `reset`, `invalid`, `select`, and `focus`/`blur`/`focusin`/`focusout` (built) |

Out (JS0301): `form[name]`/`form[index]` named access on the form element
itself (use `form.elements`), `labels` on non-controls, `HTMLInputElement`
`files`/`valueAsDate`/`showPicker()`/`list`/`webkitdirectory`,
`setSelectionRange` on types that do not support it throws `InvalidStateError`
(in, as spec), `HTMLSelectElement.showPicker()`, `ClipboardEvent`,
`CompositionEvent`.

**DadoScript** (package `dom`, seam-safe types, failures 601–607 plus 608
`INVALID_STATE` for HTML's InvalidStateError): `value`, `set_value`,
`default_value`, `checked`, `set_checked`, `indeterminate`,
`set_indeterminate`, `selected_index`, `set_selected_index`,
`option_selected`, `set_option_selected`, `selection_range` (→ `[3]i64`
start, end, direction 0/1/2), `set_selection_range`, `select_text`,
`set_range_text`, `value_as_number`, `set_value_as_number`, `step_up`,
`form_of`, `form_elements`, `select_options`, `labels`, `label_control`,
`validity` (→ `i64` bit set), `validation_message`, `set_custom_validity`,
`check_validity`, `report_validity`, `submit`, `request_submit`,
`reset_form`, `focus`, `blur`, `active_element`, `input_type`. Signatures are
in dom/forms.dado.

## Host API (Dado)

```
live.text_input(^Page, []const char8 text)              // committed text (IME, dictation)
live.set_window_focus(^Page, bool)                      // caret hidden, selection inactive when false
bool live.wants_keyboard(^Page)                         // a text control / select / range has focus: don't scroll on keys
bool live.consumes_wheel(^Page, base.Point at, f32 dx, f32 dy)  // a control under `at` scrolls/steps
ref []char8 live.cursor_at(^Page)                       // computed `cursor` of the hovered element ("text" over fields)
bool live.frame(^Page, ^text.TextSystem, f64 now, ^Clipboard clipboard = nil)
ref []Submission live.take_submissions(^Page)
ref []ValidationReport live.take_validation_reports(^Page)
```

Hosts must also send Ctrl/Meta letter shortcuts as named keys
(`key_down(p, "a", "", MOD_CTRL)`): tools/view sends only typed characters
today.

## contenteditable

**In (minimal).** The dashboard composer is a rich-text editor: an
element with `contenteditable` and a toolbar driving `document.execCommand`.
What is in, and what Chrome behaviour it follows (measured in Chrome 158;
editing/ and live/editing.dado implement it, their tests hold the measured
DOM strings):

| Area | In |
|---|---|
| Editing host | `contenteditable` = `""`, `true` or `plaintext-only` (ASCII case-insensitive) on an HTML element; `false` (or an invalid value: inherit) inside makes a subtree non-editable. The host is the outermost editable element. `element.isContentEditable`, `element.contentEditable` (get/set) |
| Focus | a host is focusable (click, Tab, `focus()`); it matches `:focus` and `:focus-visible` on mouse focus too (it takes keyboard input, as text controls do). Focusing puts the caret at the host's first position unless the selection is already inside it |
| Caret | placed by a press (nearest character boundary of the nearest line), moved by ArrowLeft/Right (grapheme clusters, across inline elements and paragraphs), Ctrl+ArrowLeft/Right (words, the text-control rules of *Editing*), Home/End (the visual line), Ctrl+Home/End (the host), ArrowUp/Down (the visual line above/below at the remembered x); Shift extends; a drag selects; a double press selects a word. `caret-color` (auto: `currentcolor`), blink as text controls; the pointer is the I-beam (`cursor: auto` over a host answers "text") |
| Typing | `insertText` at the caret (the selection deleted first). Spaces in a host whose `white-space` collapses are rebalanced as Chrome does (a run alternates U+00A0 and U+0020, starting with U+00A0; a lone space between characters is U+0020; the last one before the end of a paragraph is U+00A0). After `bold`/`italic`/`underline` with a collapsed selection the typed text is wrapped (Chrome's typing style) |
| Enter | `insertParagraph` (`true`): the paragraph is split as Chrome splits it — text directly in the host becomes `abc<div>def</div>`, a `<div>`/`<p>`/`<li>` is split into two of its kind, an empty new paragraph holds a `<br>`; Enter in an empty `<li>` at the end of a list leaves the list (a `<div>`). `plaintext-only`: `insertLineBreak`, a `\n` in the text (Chrome). Shift+Enter: `insertLineBreak` (`<br>`) |
| Delete | Backspace/Delete (`deleteContentBackward`/`Forward`, Ctrl: `deleteWordBackward`/`Forward`) remove a code point / grapheme cluster (the text-control rules), across inline elements (an inline element left empty is removed), and merge paragraphs at a paragraph edge (`abc<div>def</div>` + Backspace at `d` → `abcdef`); a selection is deleted whole and its paragraphs merged. A host emptied completely holds `<br>` |
| Clipboard | Ctrl+C / Ctrl+X copy (cut) the selection as plain text; Ctrl+V inserts the clipboard's plain text (`insertFromPaste`; line breaks become paragraphs). Ctrl+A selects the host's contents |
| Undo | Ctrl+Z / Ctrl+Shift+Z / Ctrl+Y, `execCommand('undo'/'redo')` (`historyUndo`/`historyRedo`): steps are commands; consecutive typing coalesces as in text controls; the selection is restored |
| Events | `beforeinput` (cancelable; for key edits, not for execCommand, as Chrome) and `input` with `inputType` and `data` at the host; `selectionchange` at the document (once per frame that changed the selection) |
| execCommand | `bold`, `italic`, `underline` (Chrome's `styleWithCSS` false output: `<b>`, `<i>`, `<u>`; toggling removes them, splitting where needed; adjacent ones merge), `insertUnorderedList`, `insertOrderedList` (wrap the selected paragraphs in `<ul>`/`<ol>` of `<li>`s; again: unwrap; switching kinds converts), `insertText`, `delete`, `forwardDelete`, `insertParagraph`, `insertLineBreak`, `selectAll`, `undo`, `redo`, `removeFormat` (unwraps `b strong i em u s strike sub sup font span` in the selection). Answers false (nothing done) outside an editing host and for any other command; `plaintext-only` refuses formatting. `queryCommandState` for `bold`/`italic`/`underline` (every selected text is inside such an element, or the typing style says so) and the list commands (the caret's paragraph is in such a list); `queryCommandEnabled`, `queryCommandSupported` |
| Selection API | `window.getSelection()`/`document.getSelection()`: `anchorNode`, `anchorOffset`, `focusNode`, `focusOffset`, `isCollapsed`, `rangeCount`, `type`, `getRangeAt(0)`, `collapse`, `collapseToStart`, `collapseToEnd`, `extend`, `setBaseAndExtent`, `selectAllChildren`, `removeAllRanges`, `addRange`, `containsNode`, `toString()`. `Range` (`document.createRange()`, `new Range()`): `startContainer`, `startOffset`, `endContainer`, `endOffset`, `collapsed`, `commonAncestorContainer`, `setStart`, `setEnd`, `setStartBefore/After`, `setEndBefore/After`, `collapse`, `selectNode`, `selectNodeContents`, `cloneRange`, `toString()`. Offsets are UTF-16 code units in text nodes. A Range is a static snapshot (not updated by later mutations) |
| innerText | `innerText` get (the text with paragraph breaks as `\n`, `<br>` as `\n`) and set (text and `<br>`s) |

**Out:** drag and drop of the selection, IME composition beyond committed
text (`text_input`), `designMode`, rich paste (HTML on the clipboard), the
other execCommand commands (`createLink`, `fontName`, `justify*`,
`indent`, `formatBlock`, …: they answer false), `styleWithCSS`, spelling,
`::selection` styling (the selection is painted in `Highlight`/
`HighlightText` as in text controls), `Range` boundary points updated by
mutations, `getClientRects`/`getBoundingClientRect` on Range, multiple
ranges, bidi caret movement. `designMode` still reports HTM0114; a
`contenteditable` element no longer does.

**Pipeline.** Editing changes the DOM through dom/'s mutation API, so the
mutation log drives style's incremental restyle and layout's relayout:
typing in a paragraph is a text-node change (style: no selector matching;
layout: the paragraph reshaped under its relayout boundary), Enter and
formatting are child-list changes. Caret and selection are paint-only
(damage rects); the geometry comes from text fragments mapped back to DOM
text offsets (layout/caret.dado).

## Diagnostics

New codes go at the end of the HTM01xx range (diag/gen/codes.py; numbers are
never reused). HTM0102 ("form control not rendered") is **no longer reported**
for anything; its page says so and points here.

| Code | Severity | Meaning | Workaround |
|---|---|---|---|
| HTM0111 | warning | `<input type=date/month/week/time/datetime-local/color/file>` is out for now: it behaves as `type=text` | a text input with `pattern`/`placeholder` (e.g. `YYYY-MM-DD`), or `<select>`s for date parts |
| HTM0112 | note | `<datalist>` / `list`: no suggestions are shown | a `<select>`, or a scripted list under the field |
| HTM0113 | note | form `action`/`target`: submission is handed to the host; nothing is loaded | handle `submit` in script, or read `live.take_submissions` in the host |
| HTM0114 | warning | `designMode` is out: the document is not editable (`contenteditable` is in: no longer reported for it) | `contenteditable` on an element |
| HTM0115 | note | `<input type=image>` renders as a submit button labelled with its `alt` | `<button type=submit>` |
| HTM0116 | error | `pattern` is not a valid regular expression (`v` flag): ignored, as in every browser | fix the expression |
| CSS0504 | (exists) | no longer for `::placeholder` | |
| JS0301 | (exists) | the out members above | |

## Changes to SUBSET.md and SCRIPTING.md (when the code lands)

- *HTML* table: the `<input>`… row splits: form controls are **in** per
  FORMS.md; `<video>`, `<audio>`, `<iframe>`, `<embed>`, frames, `<svg>`,
  `<math>` stay out. `<output>` row: unchanged plus FORMS.md.
- *Interaction* paragraph (SUBSET.md ~175): rewritten from the table
  "Properties that change meaning".
- *Properties*: `appearance` in; out list unchanged otherwise.
- *Selectors*: input pseudo-classes "matched from the control state";
  `:user-valid`/`:user-invalid` in; `::placeholder` in.
- *Scrolling*: control-internal scrolling (text field, textarea, list box,
  popup) is in.
- SCRIPTING.md: the subset table gains the interfaces above.

## Open questions

1. **`pattern` without a JavaScript runtime.** quickjs-ng's regex engine is
   linked by script/js; a page with no runtime (static render, DadoScript
   only) would need it too. Proposal: `forms` defines a `PatternMatcher`
   registration; live installs one backed by quickjs-ng (a bare context, no
   DOM) whether or not the page runs JavaScript; `veneer.load` (static)
   does the same. Cost: quickjs in every host. Alternative: a Dado ECMAScript
   regex subset (not whole → would make `pattern` partly supported).
2. Dark theme: follow the host's `prefers-color-scheme` for controls (Chrome
   does only with `color-scheme`), or bring `color-scheme` into the subset?
3. Password masking per grapheme or per code point (Chrome: per code point?).
4. Host-drawn select popups (native menus) as an option for desktop hosts.
5. All *(oracle)* values: one calibration pass with tools/oracle on a forms
   test page before goldens are frozen.
