<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/live

package live — the live page host (SCRIPTING.md, ROADMAP.md scripting
phase 1 "a live document").

A `Page` owns one document for as long as it is shown: the lexbor DOM
(through `veneer.Document`, which owns it), its attachment to the shared
DOM layer (`dom`), the script runtimes the host app supplies (a list of
`script.Runtime` trait values: JavaScript, DadoScript, or none), the
`script.PageContext` they share, and the host-side state scripts cannot
see directly: hover/active/focus, the input queue, the hit-testing cache.

    ref live.Page page = #new(live.Page)             // on the heap: live registers it
    defer #delete(page)
    try live.open_file(page, "page.html", &opts, &ts, runtimes[:], viewport)
    for each host frame:
        live.pointer_move(page, mouse)              // queued; delivered by frame
        if live.frame(page, &ts, now_ms) && page.needs_paint:
            veneer.paint_view(&page.doc, &backend)     // scrolled as the page is
            page.needs_paint = false
    live.close(page)

`open` parses the document in pieces and runs the processing model
(scripts.dado: parser-blocking scripts at their place, script-inserted
scripts after the task that inserted them) and lays out once;
`frame` is SCRIPTING.md's event loop turn: input → each runtime's timers
and animation frames → at most one restyle + relayout (when the DOM's
generation or the user-action state changed). Hit-testing is hit.dado,
input and focus input.dado.

Memory: the page's long-lived data (the parse, the first style pass, the
script tags) is in `mem`; each restyle + layout goes into one of two
generation arenas, alternately, the older being reset first — so a page
that restyles on every hover change does not grow. Nothing outside the
current generation points into an older one (style and layout rebuild
their diagnostics and fragments whole). Runtimes allocate on the host's
own allocator.

## Declarations

409 declarations, 161 public.

* `void anim_frame(^Page p, f64 now)` — One frame of the page's animations at `now` (see the file comment).
* `f64 next_wakeup(^Page p)` — The host time (ms) at which the page next needs `frame` (see the file…
* `const f64 NEVER_MS = 1.0e299` — At or past this a wake-up time means "never" (the 1e300 runtimes use).
* `type CanvasHostImpl using canvas.Host` — The canvas package's host: answers for the page of the current document.
* `canvas.ElementImage CanvasHostImpl.element_image(^self, lexbor.Node el)`
* `f64 CanvasHostImpl.device_pixel_ratio(^self)`
* `type EditUi` — The page's contenteditable state (Page.eui).
* `const f64 CARET_BLINK_MS = 500.0` — The caret blink half period (FORMS.md: 500 ms on, 500 ms off).
* `const f64 SPIN_DELAY_MS = 250.0` — Number spin: first repeat after, then every.
* `const f64 SPIN_REPEAT_MS = 50.0`
* `const f64 MULTI_CLICK_MS = 500.0` — Clicks closer than this (ms, px) count as a double/triple click.
* `const f32 MULTI_CLICK_PX = 4.0`
* `const f64 TYPEAHEAD_MS = 1000.0` — Type-ahead in a select forgets the typed prefix after this long.
* `trait Clipboard` — The host's clipboard (plain text), passed to `frame` per call, never stored.
* `type ClipboardRef` — How a Clipboard is passed to `frame`: a pointer to this record, so the…
* `type LocalClipboard using Clipboard` — A page-local clipboard: what the page uses when the host passes none.
* `ref []char8 LocalClipboard.read_text(^self)`
* `void LocalClipboard.write_text(^self, []const char8 t)`
* `enum i32 Drag: (None, Text, Range, Spin, Popup, Grip, List)` — What a pointer drag is doing.
* `type FormUi` — The page's form-control interaction state (Page.fui).
* `type Submission` — A submission the page made (FORMS.md); strings owned by the caller after take.
* `type ValidationReport`
* `type PageFormHost using dom.FormHost` — The form host of every live page's document: it finds the open Page of…
* `void PageFormHost.focus_element(^self, dom.Node n, bool visible)`
* `void PageFormHost.blur_element(^self, dom.Node n)`
* `dom.Node PageFormHost.focused_element(^self)`
* `void PageFormHost.control_changed(^self, dom.Node n, u32 what)`
* `void PageFormHost.submitted(^self, dom.Node form, dom.Node submitter)`
* `void PageFormHost.report_invalid(^self, dom.Node n, []const char8 message)`
* `ref []Submission take_submissions(^Page p)` — The submissions made since the last call (oldest first); the caller owns…
* `ref []ValidationReport take_validation_reports(^Page p)` — The validation problems reported since the last call (interactive…
* `void text_input(^Page p, []const char8 text)` — Text typed by the user (an IME commit or a printable key's text) for the…
* `void set_window_focus(^Page p, bool focused)` — The host window gained or lost focus (caret blink, selection, popup).
* `bool wants_keyboard(^Page p)` — Whether the page wants keys the host would otherwise use itself (a text…
* `bool consumes_wheel(^Page p, base.Point at, f32 dx, f32 dy)` — Whether a wheel event at `at` (viewport coordinates) is taken by the page…
* `ref []char8 cursor_at(^Page p)` — The CSS cursor keyword for the pointer's position ("default", "text",…
* `type HitItem` — One thing paint draws: a BoxFragment (`text` false) or a TextFragment,…
* `type HitCache` — The paint-order list of the layout on screen.
* `^paint.Placement placement_now(^Page p)` — The placement of the layout on screen with the current scroll offsets.
* `dom.Node hit_element(^Page p, base.Point pt)` — The topmost element at viewport point `pt`, or Node(0) when the point…
* `i32 hit_fragment(^Page p, base.Point pt)` — The box fragment of the topmost item at viewport point `pt` (a text's…
* `dom.Node hit_test(^Page p, base.Point pt)` — The topmost element at viewport point `pt`; where no box is hit,…
* `const i32 IMAGES_PER_FRAME = 4` — Images decoded per frame at most.
* `bool load_images_step(^Page p, ^text.TextSystem ts)` — Loads up to IMAGES_PER_FRAME queued images; true while more are queued.
* `const u8 MOD_SHIFT = 1` — Modifier bits for input events.
* `const u8 MOD_CTRL = 2`
* `const u8 MOD_ALT = 4`
* `const u8 MOD_META = 8`
* `const i32 BUTTON_PRIMARY = 0` — Mouse buttons (DOM MouseEvent.button).
* `const i32 BUTTON_AUXILIARY = 1`
* `const i32 BUTTON_SECONDARY = 2`
* `enum i32 InputKind: (Move, Leave, Down, Up, KeyDown, KeyUp, Wheel, Text)` — What a queued input event is.
* `type InputEvent` — One queued host input event (strings on the heap).
* `type InputInfo` — The input payload of an event being dispatched (MouseEvent, PointerEvent,…
* `bool input_info(i64 ev, ^InputInfo out)` — The input payload of event `ev` while it is being dispatched; false (and…
* `void pointer_move(^Page p, base.Point at, u8 mods = 0)` — The pointer moved to `at` (viewport coordinates).
* `void pointer_leave(^Page p)` — The pointer left the window: nothing is hovered.
* `void set_screen_origin(^Page p, base.Point at)` — Where the viewport's top-left corner is on the screen, CSS px (screenX/Y…
* `void pointer_down(^Page p, base.Point at, i32 button, u8 mods = 0)` — A button went down at `at` (BUTTON_*).
* `void pointer_up(^Page p, base.Point at, i32 button, u8 mods = 0)` — A button went up at `at`.
* `void key_down(^Page p, []const char8 key, []const char8 txt, u8 mods = 0)` — A key went down: `key` is its DOM `key` value ("a", "Enter", "Tab",…
* `void key_up(^Page p, []const char8 key, u8 mods = 0)` — A key went up.
* `void wheel(^Page p, base.Point at, f32 dx, f32 dy, u8 mods = 0)` — The wheel turned at `at` by (`dx`, `dy`) CSS px. The `wheel` event is…
* `dom.Node hovered(^Page p)` — The element under the pointer (Node(0) when none or outside the window).
* `dom.Node focused(^Page p)` — The focused element (document.activeElement is `<body>` when Node(0)).
* `void deliver_input(^Page p)` — Delivers and frees every queued event (frame calls it).
* `void drop_disconnected(^Page p)` — Forgets hover/active/focus elements a script removed from the document…
* `bool script_focus_visible(^Page p)` — Whether a script's focus() on a non-text element shows :focus-visible now.
* `void set_focus(^Page p, dom.Node n, bool visible)` — Moves focus to `n` (Node(0): nothing, the body is document.activeElement),…
* `void focus_next(^Page p, bool backwards)` — Sequential focus navigation (HTML §6.6.5): positive tabindex values…
* `type StateNodes` — The nodes of `style.Environment` for the current state (lexbor nodes as…
* `StateNodes state_nodes(^Page p)`
* `void invalidate_text(^Page p, dom.Node el)` — The control's displayed text changed (typing, delete, paste, a value set).
* `void invalidate_paint(^Page p, dom.Node el, base.Rect rect = base.Rect(0.0, 0.0, 0.0, 0.0))` — Only pixels inside `el` changed (caret blink or move, selection): `rect`
* `void invalidate_state(^Page p, dom.Node el, selectors.Pseudo pseudo)` — Form-state pseudo-class `pseudo` may answer differently for `el` now.
* `void invalidate_state_deps(^Page p, dom.Node el, u32 deps)` — `invalidate_state` for each pseudo-class of `deps` (selectors.DEP_* bits).
* `void invalidate_layout(^Page p, dom.Node el)` — The control's intrinsic size changed without its text (rows/cols/size, auto-grow).
* `void request_frame(^Page p)` — Keep calling `frame` soon (an animation the host-side state owns).
* `type NullRuntime using script.Runtime` — A runtime that claims nothing and has no work. `open` appends one to every…
* `bool NullRuntime.claims(^self, ^const script.ScriptTag t)`
* `void NullRuntime.begin(^self, ^script.PageContext page)`
* `void NullRuntime.run(^self, ^const script.ScriptTag t)`
* `bool NullRuntime.frame(^self, f64 now)`
* `f64 NullRuntime.next_due(^self, f64 now)`
* `void NullRuntime.end(^self)`
* `script.Runtime null_runtime()` — The shared NullRuntime, as a trait value.
* `const i32 OPEN_UNREADABLE = 1` — What `open` fails with.
* `const i32 OPEN_PARSE = 2`
* `type Page` — One live page. Make it in place (`live.Page p`), `open` it, and do not…
* `!void open_file(^Page p, []const char8 file_path, ^const veneer.Options o, ^text.TextSystem ts, []script.Runtime runtimes, base.Size viewport)` — Reads `file_path` and opens it (`open`): its directory is the page…
* `!void open(^Page p, []const char8 html, []const char8 page_dir, []const char8 page_file, ^const veneer.Options o, ^text.TextSystem ts, []script.Runtime runtimes, base.Size viewport)` — Opens a page from its HTML text: parses it, attaches it to the DOM layer,…
* `void close(^Page p)` — Ends the page: each runtime's `end`, the DOM detached, the document and…
* `bool frame(^Page p, ^text.TextSystem ts, f64 now, ^ClipboardRef clipboard = nil)` — One host frame at host time `now` (ms; `performance.now()`): the queued…
* `void resize(^Page p, ^text.TextSystem ts, base.Size viewport)` — Lays the page out again for a new viewport (media queries and viewport…
* `void set_scroll(^Page p, base.Point scroll)` — Scrolls the viewport to `scroll` (document coordinates of its top-left…
* `base.Point scroll_position(^Page p)` — The viewport's scroll position.
* `[]const char8 ready_state_text(^Page p)` — document.readyState as text: "loading", "interactive" or "complete"…
* `bool style_pending(^Page p)` — Whether something style depends on may have changed since the last…
* `ref []char8 take_new_diagnostics(^Page p, bool color, diag.Severity least = diag.Severity.Note)` — The script diagnostics reported since the last call, rendered as text…
* `type TextRelay using text.TextSystem` — A TextSystem that forwards to the host's (see the package comment).
* `i32 TextRelay.font(^self, []const []const char8 families, text.FontRequest req)`
* `text.FontMetrics TextRelay.metrics(^self, i32 font)`
* `bool TextRelay.has_small_caps(^self, i32 font)`
* `void TextRelay.shape(^self, i32 font, []const char8 s, text.ShapeOptions o, ^text.GlyphRun out)`
* `text.GlyphImage TextRelay.rasterize(^self, i32 font, u32 glyph, f32 scale, f32 subpixel_x)`
* `text.MaskGamma TextRelay.mask_gamma(^self)`
* `!i32 TextRelay.add_font_data(^self, []u8 data, text.FontFaceDesc desc)`
* `bool TextRelay.has_glyph(^self, i32 font, u32 cp)`
* `type QueryIndex` — Per-layout lookup tables, built on the first query after a layout (in the…
* `type PageQueries using dom.LayoutQueries` — The layout provider of every live page's document.
* `ref []dom.Rect PageQueries.client_rects(^self, dom.Node n)`
* `dom.BoxMetrics PageQueries.box_metrics(^self, dom.Node n)`
* `ref []char8 PageQueries.computed_value(^self, dom.Node n, []const char8 property)`
* `dom.Viewport PageQueries.viewport_info(^self)`
* `void PageQueries.scroll_element(^self, dom.Node n, f64 left, f64 top)`
* `void PageQueries.scroll_viewport(^self, f64 x, f64 y)`
* `void PageQueries.scroll_into_view(^self, dom.Node n, i32 block, i32 inline)`
* `dom.ImageInfo PageQueries.image_info(^self, dom.Node n)`
* `ref []base.Rect border_boxes(^Page p, dom.Node n)` — The border boxes of element `n`'s box fragments in the current layout, in…
* `bool border_box(^Page p, dom.Node n, ^base.Rect out)` — The union of `border_boxes` (document coordinates); false when `n`
* `const i32 SEEN_DONE = 1` — What `Page.script_seen` records for a `<script>` element.
* `const i32 SEEN_PENDING = 2` — Script-inserted with neither `src` nor text yet: HTML's "prepare the…
* `ref []i32 blocking_cuts([]const char8 html)` — Where v2's incremental parse stops to run a parser-blocking script: after…
* `script.ScriptKind classify(bool has_type, []const char8 type_value, bool has_language, []const char8 language)` — The kind of a `<script>` by its `type` and `language` attributes (HTML…
* `void run_inserted(^Page p)` — Script-inserted scripts (HTML "prepare the script element" for an element…
* `i32 step_of(^const script.ScriptTag t)` — The step of the processing model a tag runs in (2, 3 or 4), or 0 when it…
* `void run_processing_model(^Page p, i32 first)` — SCRIPTING.md's processing model, from where `open` stopped the parse…
* `[]const char8 ready_state_of_current()` — document.readyState of the currently selected DOM document ("loading",…
* `const f32 LINE_SCROLL = 40.0` — Scroll steps (Chrome's): an arrow key, and a page as a fraction of the scrollport.
* `const f32 PAGE_FRACTION = 0.875`
* `const f64 BAR_HOLD_MS = 1000.0` — Overlay scrollbar timing (ms): fully shown after a scroll, then fading.
* `const f64 BAR_FADE_MS = 300.0`
* `type BarTimer` — When an element's scrollbar was last scrolled by the user.
* `type ScrollUi` — The page's scrolling UI state (Page.sui).
* `void free_scroll_ui(^Page p)`
* `(dom.Node el, bool viewport) wheel_target(^Page p, base.Point at, f32 dx, f32 dy)` — The element a wheel turn by (dx, dy) at viewport point `at` would…
* `void wheel_scroll(^Page p, base.Point at, f32 dx, f32 dy)` — The wheel's default action (input.dado calls it after dispatching `wheel`).
* `bool key_scroll(^Page p, []const char8 key, u8 mods)` — The keyboard's scrolling default action for `key` (keydown not canceled);…
* `void fire_scroll_events(^Page p)` — Fires the due `scroll` events (frame calls it once per frame).
* `bool update_scrollbars(^Page p)` — Sets every scrollbar's opacity for this frame; answers whether one is…
* `bool scroll_pointer_move(^Page p, base.Point at)` — The pointer moved to `at`: the innermost scrollable container under it…
* `void scroll_pointer_leave(^Page p)` — The pointer left the window.
* `bool scroll_pointer_down(^Page p, base.Point at)` — A primary press at `at`: on a showing thumb it starts a drag (answers…
* `bool scroll_pointer_up(^Page p)` — A release ends a drag (answers whether one was going on).
* `void script_scroll_element(^Page p, dom.Node n, f64 left, f64 top)` — Element.scrollTop/scrollLeft setters, scrollTo, scrollBy: `n`'s scroll…
* `void script_scroll_viewport(^Page p, f64 x, f64 y)` — window.scrollTo/scrollBy/scroll.
* `void script_scroll_into_view(^Page p, dom.Node n, i32 block, i32 inline)` — Element.scrollIntoView: `block`/`inline` are veneer.ScrollAlign values.
* `base.Point scroll_offset(^Page p, dom.Node n)` — The scroll offset of element `n`'s scroll container ((0, 0) when none;…
* `bool set_scroll_offset(^Page p, dom.Node n, base.Point to)` — Scrolls element `n`'s scroll container to `to` (clamped; no relayout).
* `bool scroll_caret_into_view(^Page p, dom.Node n, base.Rect r)` — Keeps rect `r` (layout coordinates of `n`'s content, scroll 0) visible,…
* `type PhaseStats` — Time spent in each phase (nanoseconds) and how many times it ran, since…
* `enum i32 Phase: (Input, Scripts, Style, Layout)` — Which phase a hook measured.
* `void stats_enable(bool on)` — Turns the phase timers on or off (and clears them).
* `bool stats_enabled()` — Whether the phase timers are on.
* `void stats_reset()` — Clears the accumulated phase times.
* `PhaseStats stats_read()` — The phase times accumulated since the last `stats_reset`.
* `i64 stats_mark()` — A hook's start mark: the clock when timers are on, else 0 (no clock read).
* `void stats_add(Phase ph, i64 mark)` — A hook's end: adds the time since `mark` to `ph` (nothing when off).
* `void stats_style(i32 kind, i32 recomputed)` — Counts one restyle's kind (0 none, 1 incremental, 2 full) and how many…
* `void stats_layout_mode(i32 mode, []const char8 why)` — Counts one layout pass by its mode (0 unchanged … 3 full); `why` is…
* `[]const char8 stats_last_fallback()` — The reason of the last full layout counted by `stats_layout_mode` ("" none).
