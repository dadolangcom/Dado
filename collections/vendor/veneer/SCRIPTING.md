# Veneer scripting — contract (DRAFT for review)

Status: **accepted** (decisions recorded below, 2026-11-13). Scripting is out of the subset today (SUBSET.md, HTML table)
and scheduled on ROADMAP.md. This document is what will be built.

## The rules

1. **Two languages.** *JavaScript* (`<script>`, `<script type="module">`) runs
   in quickjs-ng with the complete ECMAScript standard library (ES2023+), bound
   directly from Veneer. *DadoScript* (`<script type="text/dados">`) runs in
   Dado's own script engine and is compiled with the host application by dadoc.
   Both share one DOM.
2. **The host APIs are a listed subset.** Veneer supplies what a browser
   supplies to its engine — DOM, events, timers, console. Each in-subset
   interface lists its members below; **a member that is not listed is out**.
   There is no "partly": a listed member behaves as its spec says.
3. **Out reads as absent.** An out member or global evaluates to `undefined`
   (so feature detection works as in a browser that lacks the API), is reported
   once per page as JS0301 at the line that touched it, and calling it is an
   ordinary `TypeError`.
4. **Nothing is loaded from a network.** Scripts come from the page's own
   directory (or the host's resolver), never from `http(s):` or any other
   scheme. Network and storage APIs are out by design.
5. **A script never takes the host down.** Every failure — syntax error,
   uncaught exception, unhandled rejection, a DadoScript `fail` — becomes a
   diagnostic at its source position; the page keeps running. Each task runs
   under an interrupt budget and the runtime under memory and stack limits.
6. **Everything is a diagnostic**, in the same format as CSS diagnostics, with
   spans into the HTML file or the script file.

## Tags and attributes

| Markup | Here |
|---|---|
| `<script>…</script>` | classic script, runs (see processing model) |
| `<script src="app.js">` | classic script loaded from the page's directory |
| `async`, `defer` on `src` scripts | as HTML specifies (below) |
| `<script type="module">` (inline or `src`) | module script; `import` resolves to files in the page's directory; dynamic `import()` the same |
| `nomodule` | never runs (modules are supported) |
| `<script type="importmap">` | not supported: JS0204 (note) |
| `<script type="text/dados" src="Name.dados">` | DadoScript class compiled into the host application; `src` is resolved at **build** time |
| `<script type="text/dados">` with an inline body | not run: SCR0102 (nothing is compiled at run time) |
| other `type` values (`application/json`, `text/template`, …) | data blocks: not run, no diagnostic (as browsers) |
| `src` with a scheme (`https:`, `data:`, …), or escaping the page directory | refused: JS0201 / JS0202 |
| `integrity`, `crossorigin`, `referrerpolicy`, `fetchpriority`, `blocking` | ignored silently (they only concern network loading, which never happens) |
| `<noscript>` | does **not** render when scripting is on (as browsers) |

## Processing model

1. The document is parsed incrementally (lexbor's chunk parser), with
   `document.readyState` `"loading"`. The input is cut after the end tag of
   each `<script>` (outside `<template>`); at each cut the DOM holds exactly
   what precedes it, the script element included with its text.
2. A parser-blocking classic script (no `defer`/`async` on a `src` script,
   not `nomodule`; inline or `src`) runs at its cut, then the parse goes on.
   It sees only what precedes it (`document.body` is `null` in a `<head>`
   script; a body script has no next sibling yet), and the parser keeps
   what it changed: an element it appends to `<body>` comes before the
   content parsed after it. Layout queries in such a script force a
   style and layout of the partial document.
3. `"interactive"`; `async` scripts (classic and module) in document order.
4. `defer` classic scripts and non-async module scripts, interleaved in
   document order. DadoScript tags run here too, in document order (each: `init`,
   then `ready`).
5. `DOMContentLoaded` (bubbles to `window`), `"complete"`, `load` on `window`.

Each script is a task followed by a microtask checkpoint. Which element a
cut belongs to is decided by element identity: the page remembers every
`<script>` element it has seen, so the ones found new after a piece of input
are the parser's, and a script element runs at most once (moving or
re-inserting it, or removing an earlier one, runs nothing). A script cannot
reach a script element the parser has not finished: input is only fed up to
a cut. `document.write` is out.

**Script-inserted scripts** (an element a script created and connected:
`createElement('script')` + `appendChild`) run, as HTML's "prepare the
script element" does for an element that is not parser-inserted: classic
scripts (inline or `src`, not `nomodule`) and modules (an import map gets
its JS0204 note). Each runs at the end of the task that inserted it — after
the inserting script, event listener, timer or frame callback, in tree
order, before the parser goes on — whatever its `async`/`defer`, and
readyState is whatever it is then (one inserted during the parse sees
`"loading"`). Deviation: browsers run an inserted *inline* classic script
synchronously inside `appendChild`; here it runs when the inserting task
ends. An inserted `<script>` with neither `src` nor text waits and runs
once it gets one (setting `textContent` or `src` while connected), as in
HTML. Inserted `text/dados` tags and data blocks never run.

## The event loop

The host owns the loop. Each host frame calls `frame(now)`: due timers in (due
time, sequence) order with a microtask checkpoint after each, then
`requestAnimationFrame` callbacks, then a checkpoint; then, if the DOM changed
since the last frame, **one** restyle → relayout → repaint. Input events from
the host (pointer, keyboard) are dispatched before timers. No script reads a
real clock: `performance.now()` is the host's frame time. Nested timers are
clamped to 4 ms after 5 levels (as HTML specifies).

## JavaScript: the DOM subset

**v1:**

| Interface | Members |
|---|---|
| `EventTarget` | `addEventListener` (with `once`, handleEvent objects), `removeEventListener`, `dispatchEvent` (target and bubble phases) |
| `Event` | `type`, `bubbles`, `cancelable`, `defaultPrevented`, `target`, `currentTarget`, `timeStamp`, `preventDefault()`, `stopPropagation()`, `stopImmediatePropagation()` |
| `Node` | `nodeType`, `nodeName`, `parentNode`, `parentElement`, `textContent`, `appendChild()`, `remove()` |
| `Element` | `tagName`, `localName`, `id`, `className`, `getAttribute`, `setAttribute`, `removeAttribute`, `hasAttribute`, `toggleAttribute`, `classList`, `style`, `hidden`, `click()` |
| `DOMTokenList` | `add`, `remove`, `toggle(force)`, `contains`, `replace`, `value`, `length`, `item` |
| `CSSStyleDeclaration` (inline style) | properties in camelCase and kebab-case, `setProperty`, `getPropertyValue`, `removeProperty`, `cssText` |
| `Text` | `data` |
| `Document` | `readyState`, `documentElement`, `body`, `getElementById`, `getElementsByTagName`, `createElement`, `createTextNode` |
| globals | `window`, `self`, `document`, `console` (`log`, `info`, `debug`, `warn`, `error`, `assert`), `setTimeout`, `setInterval`, `clearTimeout`, `clearInterval`, `queueMicrotask`, `requestAnimationFrame`, `cancelAnimationFrame`, `performance.now`, `reportError` |

**Built ahead of v2 (in the JavaScript runtime now):** `querySelector`,
`querySelectorAll`, `matches`, `closest`, `childNodes`, `firstChild`/`lastChild`,
`nextSibling`/`previousSibling`, `children` and the element-sibling getters,
`insertBefore`, `append`/`prepend`, `replaceWith`, the capture phase; and
`eventPhase`, `isTrusted`, `hasChildNodes`, `contains`, `isConnected`,
`removeChild`, `childElementCount`, `Element.getElementsByTagName`,
`document.head`, `DOMException`. The member lists live in one table in
`script/js/prelude.js`, checked against the prototypes at start-up.

Implementation choices: node lists (`childNodes`, `children`,
`querySelectorAll`, `getElementsByTagName`) are array snapshots, not live
collections; `location.href` includes the hash; a `src` or import starting with
`/` resolves from the page's directory and `?query`/`#hash` are dropped; nested
timers clamp to 4 ms above nesting level 5 (HTML); a stopped script's JS0401
points at its `<script>` tag (quickjs reports interrupts one instruction early),
a stopped callback's at the callback's definition.

**v2 (live document phase):** `querySelector`/`querySelectorAll`/`matches`/
`closest` (over css/selectors — the same Selectors 4 subset as CSS), child and
sibling navigation (`children`, `firstChild`, `nextSibling`, …),
`insertBefore`, `replaceWith`, `append`/`prepend`, `dataset`; input events
(`click`, `pointer*`, `key*`, `input`, `change`, `focus`/`blur`) from host
hit-testing; `focus()`, `document.activeElement`; `matchMedia` (against the
same Environment as `@media`); event capture phase.

**v3 (layout queries) — built:** `Element.getBoundingClientRect()` and
`getClientRects()` (`DOMRect`: `x`, `y`, `width`, `height`, `top`, `right`,
`bottom`, `left`, `toJSON`; one rect per box fragment, viewport
coordinates: where the box is painted, i.e. moved by the viewport's and
every enclosing scroll container's offset, not by the viewport's for a
fixed box, plus a sticky box's shift),
`offsetParent`, `offsetWidth/Height/Top/Left`, `clientWidth/Height/Top/Left`,
`scrollWidth/Height`, `scrollTop/Left`, `window.innerWidth/innerHeight`,
`scrollX/scrollY` (and `pageXOffset/pageYOffset`), and
`getComputedStyle(el)` (a read-only `CSSStyleDeclaration`; writes throw
`NoModificationAllowedError`). Each forces a synchronous style/layout when the
DOM changed, as browsers do. DadoScript: `dom.rect(Node)` → `[4]float`
(x, y, w, h), `dom.computed(Node, string)` → `string`; Dado hosts also have
`dom.client_rects`, `dom.box_metrics`, `dom.viewport`.

**Scrolling (v3) — built:** `Element.scrollTop`/`scrollLeft` (get and set),
`scrollTo()`/`scroll()`/`scrollBy()` (`(x, y)` or `{left, top}`),
`scrollIntoView()` (`true`/`false` or `{block, inline}`: `start`, `center`,
`end`, `nearest`), `onscroll`; `window.scrollTo()`/`scroll()`/`scrollBy()`,
`window.onscroll`, `document.onscroll`, `document.scrollingElement` (the
root element, whose scroll members are the viewport's). Offsets are clamped
to the scroll range and kept in whole CSS px; a non-finite coordinate is 0;
setting the offset of an element that is not a scroll container does
nothing. `behavior: 'smooth'` scrolls at once (nothing animates). A
`scroll` event is fired at most once per frame per container that moved —
by the user (wheel, keys, thumb drag) or by script — before the frame's
animation callbacks: at the element (not bubbling), and for the viewport at
the document (bubbling to `window`). `wheel` stays passive: the default
scroll happens after its listeners, whatever they do. DadoScript:
`dom.scroll_top(Node)`, `dom.scroll_left(Node)` → `float`,
`dom.scroll_to(Node, float, float)`, `dom.scroll_by(Node, float, float)`,
`dom.scroll_into_view(Node, string block, string inline)`,
`dom.window_scroll_to(float, float)`, `dom.window_scroll_by(float, float)`,
and `dom.add_listener(n, "scroll", …)`. The provider's `LayoutQueries`
gained `scroll_element`, `scroll_viewport`, `scroll_into_view`.

Design: dom/ has a
`LayoutQueries` trait and one provider per document (`dom.set_layout_provider`);
live registers a package-level provider that finds the open `Page`, and the
page relays the host's text system for the duration of `open`/`frame`
(live/queries.dado explains why no text system is stored).

v3 deviations: `getComputedStyle` serializes display, position,
box-sizing, visibility, width/height (used px for a non-inline box),
min/max sizes, margin-\*/padding-\* (used px when rendered), the insets
(computed: px, %, auto — not resolved), z-index, overflow-x/-y,
border-\*-width/-style/-color, color, background-color (rgb()/rgba()),
opacity, font-size, font-family, font-weight, font-style, line-height (used
px), text-align, white-space, the flex and alignment longhands and the gaps;
every other in-subset property, and every shorthand, reads `""` (no JS0301).
An element that is (or is inside) `display: none` is not styled here, so
only `display` answers (`"none"`). Pseudo-element computed styles read `""`
(JS0301 for the `pseudoElement` argument). `elementFromPoint`, `screen`,
`devicePixelRatio` and the observers stay out (JS0301). `offsetTop/Left` measure from the document
origin when the offsetParent is a static `<body>`, as browsers do. A query
made by host code outside `live.open`/`live.frame` answers from the layout on
screen without forcing one.

**Form controls (FORMS.md) — built:** element wrappers take their interface
by local name (`HTMLInputElement`, `HTMLTextAreaElement`, `HTMLSelectElement`,
`HTMLOptionElement`, `HTMLOptGroupElement`, `HTMLButtonElement`,
`HTMLFormElement`, `HTMLLabelElement`, `HTMLFieldSetElement`,
`HTMLLegendElement`, `HTMLOutputElement`, `HTMLProgressElement`,
`HTMLMeterElement`; every other HTML element is an `HTMLElement`), so
`instanceof` works. The members are FORMS.md's table ("Scripting: DOM
additions"); the list lives in `script/js/prelude.js` (rows marked `forms`).

| Interface | Members |
|---|---|
| `Element` (additions) | `focus({preventScroll})`, `blur()`, `tabIndex`; `click()` now runs activation behaviour (an untrusted MouseEvent: a checkbox toggles, a submit button submits; a plain `new Event('click')` does not) |
| `Document` (additions) | `activeElement`, `hasFocus()` (always true), `forms`; contenteditable (FORMS.md): `getSelection()`, `execCommand()`, `queryCommandState()`, `queryCommandEnabled()`, `queryCommandSupported()`, `createRange()` |
| `Element` (contenteditable, FORMS.md) | `isContentEditable`, `contentEditable` (get/set), `innerText` (get/set), `innerHTML` (get: HTML §13.3 serialization; setting it is out, JS0301) |
| `Selection` (`getSelection()`) | `anchorNode`, `anchorOffset`, `focusNode`, `focusOffset`, `isCollapsed`, `rangeCount`, `type`, `getRangeAt()`, `collapse()`, `collapseToStart()`, `collapseToEnd()`, `extend()`, `setBaseAndExtent()`, `selectAllChildren()`, `removeAllRanges()`, `addRange()`, `containsNode()`, `toString()`; `selectionchange` fires at the document |
| `Range` (`new Range()`, `createRange()`) | `startContainer`, `startOffset`, `endContainer`, `endOffset`, `collapsed`, `commonAncestorContainer`, `setStart`/`End`, `setStart`/`EndBefore`/`After`, `collapse()`, `selectNode()`, `selectNodeContents()`, `cloneRange()`, `toString()` (a static snapshot, UTF-16 offsets) |
| `HTMLInputElement` | `type`, `name`, `value`, `defaultValue`, `checked`, `defaultChecked`, `indeterminate`, `disabled`, `readOnly`, `required`, `placeholder`, `maxLength`, `minLength`, `min`, `max`, `step`, `size`, `pattern`, `multiple`, `autofocus`, `alt`, `form`, `labels`, `valueAsNumber`, `stepUp()`, `stepDown()`, `select()`, `selectionStart`/`End`/`Direction`, `setSelectionRange()`, `setRangeText()`, validation members, `formAction`…`formNoValidate` |
| `HTMLTextAreaElement` | `type`, `name`, `value`, `defaultValue`, `textLength`, `rows`, `cols`, `wrap`, `disabled`, `readOnly`, `required`, `placeholder`, `maxLength`, `minLength`, `autofocus`, `form`, `labels`, selection members, validation members |
| `HTMLSelectElement` | `type`, `name`, `value`, `multiple`, `size`, `disabled`, `required`, `autofocus`, `form`, `labels`, `options`, `selectedOptions`, `selectedIndex`, `length`, `item()`, `namedItem()`, `add(option, before)`, `remove(index)`, validation members |
| `HTMLOptionElement` (+ `new Option(text, value, defaultSelected, selected)`) | `value`, `text`, `label`, `selected`, `defaultSelected`, `disabled`, `index`, `form` |
| `HTMLOptGroupElement` | `label`, `disabled` |
| `HTMLButtonElement` | `type`, `name`, `value`, `disabled`, `autofocus`, `form`, `labels`, `formAction`…`formNoValidate`, validation members |
| `HTMLFormElement` | `elements`, `length`, `name`, `action` (as written), `method`, `enctype`, `target`, `noValidate`, `submit()`, `requestSubmit(submitter)`, `reset()`, `checkValidity()`, `reportValidity()` |
| `HTMLLabelElement` / `HTMLFieldSetElement` / `HTMLLegendElement` | `htmlFor`, `control`, `form` / `disabled`, `name`, `form`, `elements`, `type`, validation members / `form` |
| `HTMLOutputElement` / `HTMLProgressElement` / `HTMLMeterElement` | `value`, `defaultValue`, `htmlFor` (DOMTokenList), `name`, `form`, `labels`, `type`, validation members / `value`, `max`, `position`, `labels` / `value`, `min`, `max`, `low`, `high`, `optimum`, `labels` |
| `HTMLCollection`, `HTMLFormControlsCollection`, `HTMLOptionsCollection`, `RadioNodeList` | array snapshots: `length`, index access, iteration, `item()`, `namedItem()`, named access by `id`/`name` (several controls of one name in `form.elements`: a `RadioNodeList` with `value` get/set); `options.selectedIndex` |
| `ValidityState` | `valueMissing`, `typeMismatch`, `patternMismatch`, `tooLong`, `tooShort`, `rangeUnderflow`, `rangeOverflow`, `stepMismatch`, `badInput`, `customError`, `valid` (live) |
| validation members | `willValidate`, `validity`, `validationMessage` (Chrome's English texts), `checkValidity()`, `reportValidity()`, `setCustomValidity()` |
| `FormData` | `new FormData(form?, submitter?)`, `append`, `delete`, `get`, `getAll`, `has`, `set`, `entries`, `keys`, `values`, `forEach`, iteration (string values) |
| events | `UIEvent` (`view`), `KeyboardEvent` (`key`, `code`, `ctrlKey`, `shiftKey`, `altKey`, `metaKey`, `repeat`, `location`, `isComposing`, `getModifierState()`), `MouseEvent` (the modifier keys, `getModifierState()`), `PointerEvent` (`pointerId`, `pointerType`, `isPrimary`), `FocusEvent`, `InputEvent` (`inputType`, `data`, `isComposing`), `SubmitEvent` (`submitter`); constructible, and a constructed one's fields reach DadoScript listeners. Host events get their interface from their type: key events, pointer/click events, focus events, `input`/`beforeinput`, `submit` |

Offsets (`selectionStart`, `setSelectionRange`, `setRangeText`) are UTF-16
code units; `selectionStart` reads `null` and `setSelectionRange` throws
`InvalidStateError` on types without a selection. `pattern` is matched with
quickjs-ng's `RegExp` (`v` flag) in every host, whether or not the page runs
JavaScript (`js_runtime.install_pattern_matcher()`). Out (JS0301):
pen/touch/coalesced pointer data, `wheelDelta*`, `initMouseEvent`, `layerX/Y`, drag and drop,
`Range.createContextualFragment`, `KeyboardEvent.keyCode`/`charCode`/`which`, `FocusEvent.relatedTarget`,
`HTMLInputElement.files`/`valueAsDate`/`showPicker()`/`list`/`accept`,
`HTMLSelectElement.showPicker()`, `options.add`/`remove` (use the select's),
`ClipboardEvent`, `CompositionEvent`, `designMode`,
Range geometry and mutation members, form `acceptCharset`/
`autocomplete`; `on*` handler attributes other than `onscroll` stay out.
DadoScript: package `dom`'s form functions (FORMS.md, "DadoScript";
`dom.element_click(Node)` for `click()` with activation).

**Out by design:** `fetch`, `XMLHttpRequest`, `WebSocket`, `EventSource`,
`localStorage`, `sessionStorage`, `indexedDB`, `document.cookie`, `caches`,
workers (`Worker`, `SharedWorker`, `ServiceWorker`), `alert`/`confirm`/
`prompt`, `open`/`print`, `document.write`/`writeln`, `navigator.sendBeacon`,
`history`, and every `location` setter or navigation method (`assign`,
`replace`, `reload`). `location` itself is **in, read-only**: `href` and
`pathname` give the page's file path, `hash` the host's `:target` fragment
("" when none), `search` and `host` are "".

**Out for now:** everything else (Canvas, Web Animations, Shadow DOM, custom
elements, MutationObserver, IntersectionObserver, ResizeObserver, …), each
reported as JS0301 when touched.

## DadoScript

- **Tag:** `<script type="text/dados" src="Name.dados"></script>`. A page can
  only *select* among the classes the application compiled; the application
  registers them with the page loader (a mapping a build step can generate from
  its `.dados` files). An unregistered name is SCR0101.
- **Lifecycle:** step 4 of the processing model (a `text/dados` tag inserted
  by a script never runs); `init`, then `ready`; events
  afterwards from the host frame loop.
- **DOM API** (package `dom`; `Node` is a `distinct i64`, 0 = none; failures
  601 no document, 602 bad handle, 603 not an element, 604 DOM failure, raised
  in the script as catchable `Error`s): `get_by_id`, `exists`, `parent`, `tag`,
  `text`, `set_text`, `get_attr`, `has_attr`, `set_attr`, `remove_attr`,
  `has_class`, `add_class`, `remove_class`, `toggle_class`, `create_element`,
  `create_text`, `append_child`, `remove`, `on_click`, `add_listener`. The seam
  is checked by dadoc in both directions (a wrong type is a compile error with
  the repair).
- v2 mirrors the JavaScript v2 list (`query`, `query_all`, `insert_before`,
  inline style properties, timers).

## Diagnostics

| Code | Severity | Meaning |
|---|---|---|
| JS0001 | error | uncaught exception (script, listener or timer), at the throwing line |
| JS0002 | error | unhandled promise rejection |
| JS0101 | note | `console.log` / `info` / `debug` |
| JS0102 | warning | `console.warn` |
| JS0103 | error | `console.error`, failed `console.assert` |
| JS0201 | error | a network URL in `src` or `import` |
| JS0202 | error | a bare specifier, another scheme, or a path outside the page's directory |
| JS0203 | error | script file not found |
| JS0204 | note | `importmap` not supported |
| JS0301 | warning | a member or global out of the DOM subset was touched |
| JS0401 | error | a task exceeded its interrupt budget (stopped) **(new)** |
| SCR0101 | error | `src` names no registered DadoScript class |
| SCR0102 | error | inline DadoScript body |
| SCR0103 | error | a DadoScript failed in `init`/`ready` (with its error text and stack line) |

HTM0109 ("script not run") is not reported when the host runs scripts.

## What the implementation needs first

1. `style.style_dom` / `veneer.load_dom`: style an already-parsed, mutated
   lexbor document.
2. The lexbor binding gains DOM mutation and serialisation (text content,
   attributes, create, insert, remove, serialise) and, for v2, the chunk parser.
3. `source_map` locates `<script>` tags and content; diag gains
   `SourceKind.Script` and the codes above.
4. Host hit-testing over fragments, and host input → DOM events.

## Decisions (2026-11-13)

1. Network-only attributes (`integrity`, `crossorigin`, …) are ignored
   silently: they can never matter here, so a note would only be noise.
2. `location` is in, read-only (above): pages commonly read `location.hash`;
   navigation is out by design.
3. Limits, all host-configurable: 50 ms of script time per task (then the task
   is interrupted: JS0401), 64 MB of engine memory per page, 1 MB of engine
   stack. A DadoScript VM gets the same per-call budget.
4. One page may mix JavaScript and DadoScript. Both work on the same DOM and
   run in one document-order queue (step 4 of the processing model for
   DadoScript, the HTML order for JavaScript); they see each other's work only
   through the DOM, and DOM events reach listeners from both.

## Pointer input and parsing HTML (built)

`MouseEvent` (`clientX/Y`, `x/y`, `pageX/Y`, `screenX/Y`, `offsetX/Y` from the target's padding edge,
`movementX/Y`, `button`, `buttons`, `relatedTarget`, `getModifierState`), `UIEvent.detail` (click count),
`PointerEvent` (`pointerId` 1, `pointerType` "mouse", `width`/`height` 1, `pressure` 0.5 while down,
`isPrimary`), `WheelEvent` (`deltaX/Y/Z`, `deltaMode`, `DOM_DELTA_*`); constructors for all three.
Chrome 158's values: `pointer*` events keep fractional coordinates, the other mouse events read whole px.
Host sequence: boundary events pointer-first, then mouse, with relatedTarget and the document; chorded
buttons; `contextmenu` at the right-button press; `dblclick` at click count 2 (500 ms / 4 px); `wheel` is
cancelable, and JS wheel listeners on window/document/root/body are passive by default.
`Element.setPointerCapture`/`releasePointerCapture`/`hasPointerCapture` (pointer 1, only while a button is
down), `gotpointercapture`/`lostpointercapture`, retargeting outside the element and the window, implicit
release after `pointerup`. `innerHTML` (get: serialization; set: fragment parsing), `outerHTML` (get/set),
`insertAdjacentHTML` via lexbor's fragment parser through dom's mutation API; scripts inserted this way
never run. `HTMLImageElement`: `naturalWidth/Height`, `complete`, `width`, `height`, `src`, `srcset`,
`sizes`, `alt`. DadoScript: `dom.event_client_x` … `event_delta_mode`, `event_interface`,
`event_modifier_state`, `event_init_mouse`/`_pointer`/`_wheel`, `event_set_detail`,
`set_pointer_capture`/`release_pointer_capture`/`has_pointer_capture`, `set_inner_html`,
`set_outer_html`, `insert_adjacent_html`, `image_info`.

## Canvas (built)

`HTMLCanvasElement` (`width`, `height`, `getContext('2d')` — the same object each time —, `toDataURL`,
`toBlob` with a Blob-like object since `Blob` is out), `CanvasRenderingContext2D` (state, transforms,
paths, fill/stroke/clip with nonzero/evenodd, rect fast paths, line styles and dashes, colour styles read
back as Chrome writes them, gradients incl. two-circle radial and conic, patterns, `globalAlpha`,
`globalCompositeOperation`, `drawImage` 3/5/9-arg from img/canvas, `imageSmoothingEnabled`,
get/put/createImageData, fillText/strokeText/measureText with `font`/`textAlign`/`textBaseline`,
`isPointInPath`/`isPointInStroke`, shadows), `CanvasGradient`, `CanvasPattern`, `Path2D` (incl. SVG path
strings), `ImageData`, `TextMetrics`, a 2D `DOMMatrix` (`getTransform`), `devicePixelRatio`.
The JS context mirrors the drawing state so getters never call the host and re-setting a style to its
current value is free; gradients/patterns/paths are freed via FinalizationRegistry. DadoScript uses
`canvas2d.*` (`canvas/api`), incl. `canvas2d.device_pixel_ratio()`. Out (JS0301): `filter`,
`letterSpacing`, `wordSpacing`, `fontKerning`, `fontStretch`, `fontVariantCaps`, `textRendering`,
`isContextLost`, DOMMatrix rotate/skew. strokeText approximates outlines by dilating glyph coverage.
