<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/dom

package dom — the live document shared by Veneer's two script runtimes
(SCRIPTING.md). It is at once:

- the Dado-side DOM layer the JavaScript runtime (script/js) builds its
  DOM subset on, and the DadoScript runtime runs pages against; and
- the API a DadoScript page script calls directly (`dom.get_by_id("x")`).

So every public function a script may call takes and answers only what
crosses the DadoScript seam: `string8`, integers, `bool`, `f64`, the
distinct type `Node`, `ref []char8` / `ref []Node` answers, and the kept
handler pair `(!void(rawptr, i64) proc, rawptr data)`. Functions that take
or answer lexbor types (`attach`, `node_of`, `lexbor_of`) are host-only.

A node is a `Node`: a 1-based index into the selected document's node
table (0 = none), stable for the document's life (lexbor never frees a node
while its document lives; see vendor:lexbor's mutate.dado). Both
runtimes see the same handles, so a node a JavaScript listener created is
the same `Node` a DadoScript listener receives.

Several documents may be attached; `select(id)` makes one current (the
frame loop is single-threaded; a host selects a page's document before it
calls into that page's scripts).

## Declarations

448 declarations, 322 public.

* `const i32 PHASE_NONE = 0` — Event phases (DOM Event.eventPhase).
* `const i32 PHASE_CAPTURING = 1`
* `const i32 PHASE_AT_TARGET = 2`
* `const i32 PHASE_BUBBLING = 3`
* `type EventInit` — How `dispatch` makes its event: Event's `bubbles` and `cancelable`.
* `!i64 add_listener(Node target, []const char8 kind, (!void(rawptr, i64) proc, rawptr data) handler, bool once)` — Registers `handler` for `kind` events on `target` (a node or WINDOW),…
* `!i64 add_capture_listener(Node target, []const char8 kind, (!void(rawptr, i64) proc, rawptr data) handler, bool once)` — As `add_listener`, for the capture phase (addEventListener with…
* `!i64 on_click(Node n, (!void(rawptr, i64) proc, rawptr data) handler)` — `add_listener(n, "click", handler, false)`.
* `bool remove_listener(i64 id)` — Removes listener `id`; answers whether it was registered. Safe during a…
* `i64 listener_count()` — How many listeners are registered (removed ones excluded).
* `void clear_listeners()` — Removes every listener of the current document (before the VM or the…
* `!i64 event_new([]const char8 kind, bool bubbles, bool cancelable)` — A new event (DOM `new Event(kind, {bubbles, cancelable})`), not yet…
* `void event_free(i64 ev)` — Ends event `ev` (its id names nothing afterwards).
* `!ref []char8 event_type(i64 ev)` — The event's type ("click").
* `!Node event_target(i64 ev)` — The node the event is dispatched to (Node(0) before dispatch).
* `!Node event_current_target(i64 ev)` — The node whose listeners are running (Node(0) outside dispatch).
* `!i32 event_phase(i64 ev)` — The event's phase (PHASE_*).
* `!bool event_bubbles(i64 ev)` — Whether the event bubbles.
* `!bool event_cancelable(i64 ev)` — Whether the event can be canceled.
* `!bool event_default_prevented(i64 ev)` — Whether `event_prevent_default` canceled it.
* `!bool event_is_trusted(i64 ev)` — Whether the host made it (input events), not a script.
* `!f64 event_time_stamp(i64 ev)` — The host time (`set_now`) when it was made, in milliseconds.
* `!i32 event_failures(i64 ev)` — How many of its handlers failed during dispatch.
* `!bool event_dispatching(i64 ev)` — Whether a dispatch of it is in progress.
* `!void event_prevent_default(i64 ev)` — Event.preventDefault(): cancels the event when it is cancelable.
* `!void event_stop(i64 ev)` — Event.stopPropagation(): no node after the current one is visited.
* `!void event_stop_immediate(i64 ev)` — Event.stopImmediatePropagation(): no further listener is called, not even…
* `!void event_set_trusted(i64 ev, bool trusted)` — Marks the event as made by the host (isTrusted), before dispatch.
* `!bool dispatch_event(Node target, i64 ev)` — Dispatches event `ev` (from `event_new`) to `target` (DOM dispatchEvent):
* `!bool dispatch(Node target, []const char8 kind, EventInit init)` — Makes an event of `kind` with `init`, dispatches it to `target` and frees…
* `!bool click(Node target)` — Host input: a trusted `click` (bubbles, cancelable) at `target`; answers…
* `const i32 INVALID_STATE = 608` — HTML InvalidStateError (also `Failure.INVALID_STATE`).
* `trait FormHost` — What the page host does for forms (registered per document, like…
* `type NoFormHost using FormHost` — The host when none is registered: nothing is focused and nothing happens.
* `void NoFormHost.focus_element(^self, Node n, bool visible)`
* `void NoFormHost.blur_element(^self, Node n)`
* `Node NoFormHost.focused_element(^self)`
* `void NoFormHost.control_changed(^self, Node n, u32 what)`
* `void NoFormHost.submitted(^self, Node form, Node submitter)`
* `void NoFormHost.report_invalid(^self, Node n, []const char8 message)`
* `void set_form_host(^FormHost h)` — Registers the current document's form host: pass a pointer to the…
* `void clear_form_host()` — Forgets the current document's form host.
* `^forms.Store form_store()` — The document's form state (host-only: lexbor/forms types); nil when no…
* `!ref []char8 value(Node n)` — The IDL `value` (input, textarea, select, option, button, output): ""…
* `!void set_value(Node n, []const char8 v)` — Setting `value`: the stored value for text kinds, number, range and…
* `!ref []char8 default_value(Node n)` — `defaultValue`: the value attribute, a textarea's (or output's) text.
* `!void set_default_value(Node n, []const char8 v)` — Setting `defaultValue` (a DOM change: bumps the generation).
* `!bool checked(Node n)` — Checkedness (checkbox, radio; false for anything else).
* `!void set_checked(Node n, bool on)` — Setting `checked`: dirty checkedness; a radio unchecks its group. No events.
* `!bool indeterminate(Node n)`
* `!void set_indeterminate(Node n, bool on)`
* `!i64 selected_index(Node n)` — `selectedIndex` of a select (-1: none); of an option, its `index`.
* `!void set_selected_index(Node n, i64 i)`
* `!bool option_selected(Node n)` — An option's selectedness.
* `!void set_option_selected(Node n, bool on)` — Setting `option.selected` (the selectedness setting algorithm runs on its select).
* `!ref []Node select_options(Node n)` — A select's list of options (§4.10.7), in tree order (a snapshot).
* `!ref []Node selected_options(Node n)` — The selected options of a select (`selectedOptions`, a snapshot).
* `!ref []char8 input_type(Node n)` — The `type` IDL value: an input's canonical type ("text" for an out or…
* `!f64 value_as_number(Node n)` — `valueAsNumber`: NaN when none (or the type has none).
* `!void set_value_as_number(Node n, f64 v)` — Setting `valueAsNumber` (INVALID_STATE where the type has none).
* `!void step_up(Node n, i64 count)` — stepUp(count); a negative count is stepDown (INVALID_STATE: not number/range, no step).
* `![3]i64 selection_range(Node n)` — Selection in UTF-16 code units: (start, end, direction 0 none / 1 forward / 2 backward).
* `!void set_selection_range(Node n, i64 start, i64 end, []const char8 direction)` — setSelectionRange(start, end, direction) (UTF-16 code units; "forward",…
* `!void select_text(Node n)` — select(): selects the whole value (nothing where it does not apply).
* `!void set_range_text(Node n, []const char8 text, i64 start, i64 end, []const char8 mode)` — setRangeText(text, start, end, mode) (UTF-16 code units; `start` < 0:
* `void flush_form_events()` — Host side: fires the queued `select` events (bubbling; HTML queues them…
* `!Node form_of(Node n)` — The form owner (Node(0): none).
* `!ref []Node form_elements(Node form)` — `elements` of a form (listed elements whose owner it is, image buttons…
* `!ref []Node labels(Node n)` — A labelable element's labels (tree order; a snapshot).
* `!Node label_control(Node label)` — A label's labeled control (Node(0): none).
* `!ref []Node document_forms()` — document.forms (a snapshot, tree order).
* `!bool will_validate(Node n)`
* `!i64 validity(Node n)` — forms.V_* bits (0: valid).
* `!ref []char8 validation_message(Node n)` — Chrome's English message ("" when valid or not a candidate).
* `!void set_custom_validity(Node n, []const char8 msg)`
* `!bool check_validity(Node n)` — checkValidity(): fires `invalid` at each invalid candidate (a form: every…
* `!bool report_validity(Node n)` — reportValidity(): as check_validity, and the first invalid control whose…
* `!void submit(Node form)` — form.submit(): no validation, no submit event.
* `!void request_submit(Node form, Node submitter)` — form.requestSubmit(submitter) (Node(0): none): validation, `submit`
* `!void reset_form(Node form)` — form.reset().
* `!ref []char8 form_data(Node form, Node submitter)` — The form data set of `form` with `submitter` (Node(0): none) as…
* `!bool implicit_submit(Node field)` — Implicit submission (§4.10.21.2): Enter in `field`. Clicks the form's…
* `!void focus(Node n, bool prevent_scroll)` — Element.focus({preventScroll}): the host's focusing steps (nothing for an…
* `!void blur(Node n)` — Element.blur(): unfocuses `n` when it is focused.
* `Node active_element()` — document.activeElement: the focused element, else `<body>` (Node(0)
* `!void fire_input(Node n, []const char8 input_type, []const char8 data)` — Fires a trusted `input` InputEvent (bubbles, not cancelable) at `n`.
* `!void fire_change(Node n)` — Fires a trusted `change` (bubbles, not cancelable) at `n`.
* `!bool fire_beforeinput(Node n, []const char8 input_type, []const char8 data)` — Fires a trusted `beforeinput` InputEvent (bubbles, cancelable) at `n`;…
* `!void element_click(Node n)` — HTMLElement.click() (HTML §6.4.1): an untrusted synthetic `click`
* `type FrameCallback`
* `i64 request_animation_frame((!void(rawptr, f64) proc, rawptr data) cb)` — Asks for `cb` to run at the next frame of the current document; answers…
* `bool cancel_animation_frame(i64 id)` — Forgets a requested callback; false when it is not pending.
* `bool animation_frames_pending()` — Whether the current document has callbacks waiting for a frame.
* `i32 run_animation_frames(f64 now)` — Runs the current document's callbacks requested before this call, each…
* `void drop_animation_frames(i64 doc)` — Drops every callback of document `doc` (it closed).
* `f64 now()` — The host's frame time (`performance.now()` ms) of the current document.
* `bool is_fragment_script(lexbor.Node el)` — Whether `el` is a `<script>` element made by fragment parsing (host side:
* `!void set_inner_html(Node n, []const char8 html)` — Element.innerHTML = html: `n`'s children are replaced by `html` parsed…
* `!void set_outer_html(Node n, []const char8 html)` — Element.outerHTML = html: `n` is replaced by `html` parsed in its…
* `!void insert_adjacent_html(Node n, []const char8 position, []const char8 html)` — Element.insertAdjacentHTML(position, html): `position` is (any case)
* `type Rect` — A rectangle in CSS px: x, y, width, height. (DadoScript sees `[4]float`.)
* `type BoxMetrics` — One element's box metrics (CSSOM View §7 `offset*`, §6 `client*`,…
* `type Viewport` — The viewport (window.innerWidth/innerHeight, scrollX/scrollY), CSS px.
* `type ImageInfo` — An `<img>`'s image (HTML §4.8.4.4): its natural size (CSS px; 0 while it…
* `trait LayoutQueries` — What a page host answers about one document's layout. Each method first…
* `type NoLayout using LayoutQueries` — The provider when none is registered: no element has a box.
* `ref []Rect NoLayout.client_rects(^self, Node n)`
* `BoxMetrics NoLayout.box_metrics(^self, Node n)`
* `ref []char8 NoLayout.computed_value(^self, Node n, []const char8 property)`
* `Viewport NoLayout.viewport_info(^self)`
* `void NoLayout.scroll_element(^self, Node n, f64 left, f64 top)`
* `void NoLayout.scroll_viewport(^self, f64 x, f64 y)`
* `void NoLayout.scroll_into_view(^self, Node n, i32 block, i32 inline)`
* `ImageInfo NoLayout.image_info(^self, Node n)`
* `void set_layout_provider(^LayoutQueries q)` — Registers the layout provider of the current document (host side; the…
* `void clear_layout_provider()` — Forgets the current document's layout provider.
* `bool has_layout_provider()` — Whether the current document has a layout provider.
* `void host_begin()` — Host work for a script begins (a forced layout).
* `void host_end()` — The host work `host_begin` began ends.
* `i64 host_time()` — The host work done for scripts so far, the section in progress included…
* `!ref []Rect client_rects(Node n)` — Element.getClientRects(): the border box of each of `n`'s box fragments…
* `!Rect rect(Node n)` — Element.getBoundingClientRect() (CSSOM View §6.1): the union of the…
* `!BoxMetrics box_metrics(Node n)` — The element's offset*/client*/scroll* metrics (CSSOM View).
* `!ImageInfo image_info(Node n)` — HTMLImageElement naturalWidth/naturalHeight/complete of element `n`.
* `!ref []char8 computed(Node n, []const char8 property)` — getComputedStyle(n).getPropertyValue(property): the resolved value of a…
* `Viewport viewport()` — The viewport's size and scroll position (zero without a provider).
* `const i32 SCROLL_START = 0` — ScrollIntoViewOptions' `block`/`inline` (ScrollLogicalPosition).
* `const i32 SCROLL_CENTER = 1`
* `const i32 SCROLL_END = 2`
* `const i32 SCROLL_NEAREST = 3`
* `!f64 scroll_top(Node n)` — Element.scrollTop (the root element: the viewport's scrollY).
* `!f64 scroll_left(Node n)` — Element.scrollLeft.
* `!void scroll_to(Node n, f64 left, f64 top)` — Element.scrollTo(left, top) / setting scrollLeft and scrollTop: scrolls…
* `!void scroll_by(Node n, f64 dx, f64 dy)` — Element.scrollBy(dx, dy).
* `!void scroll_into_view(Node n, []const char8 block, []const char8 inline)` — Element.scrollIntoView: `block` and `inline` are "start", "center",…
* `void window_scroll_to(f64 x, f64 y)` — window.scrollTo(x, y): the viewport, clamped.
* `void window_scroll_by(f64 dx, f64 dy)` — window.scrollBy(dx, dy).
* `const i64 IFACE_EVENT = 0` — Which interface an event's payload is (`event_interface`): a plain…
* `const i64 IFACE_MOUSE = 1`
* `const i64 IFACE_POINTER = 2`
* `const i64 IFACE_WHEEL = 3`
* `const i64 DOM_DELTA_PIXEL = 0` — WheelEvent.deltaMode.
* `const i64 DOM_DELTA_LINE = 1`
* `const i64 DOM_DELTA_PAGE = 2`
* `const i64 MOUSE_POINTER_ID = 1` — The mouse's pointerId (Chrome's: 1).
* `const i64 BUTTONS_PRIMARY = 1` — MouseEvent.buttons bits.
* `const i64 BUTTONS_SECONDARY = 2`
* `const i64 BUTTONS_AUXILIARY = 4`
* `type MouseData` — A host input event's MouseEvent / PointerEvent / WheelEvent fields (host…
* `void event_set_mouse_data(i64 ev, MouseData d, []const char8 pointer_type)` — Host input: the MouseEvent/PointerEvent/WheelEvent fields of `ev` before…
* `!void event_init_mouse(i64 ev, i64 iface, f64 client_x, f64 client_y, f64 screen_x, f64 screen_y, f64 movement_x, f64 movement_y, i64 button, i64 buttons, Node related)` — A script's `new MouseEvent(type, init)` (`iface` IFACE_MOUSE, or…
* `!void event_set_detail(i64 ev, i64 detail)` — UIEvent.detail of `ev` (a constructed event's `detail`).
* `!void event_init_pointer(i64 ev, i64 pointer_id, []const char8 pointer_type, f64 width, f64 height, f64 pressure, bool is_primary)` — A script's `new PointerEvent(type, init)`: its PointerEvent fields…
* `!void event_init_wheel(i64 ev, f64 delta_x, f64 delta_y, f64 delta_z, i64 delta_mode)` — A script's `new WheelEvent(type, init)`: its deltas and deltaMode (after…
* `!i64 event_interface(i64 ev)` — Which interface `ev` is: IFACE_MOUSE, IFACE_POINTER, IFACE_WHEEL, or…
* `!f64 event_client_x(i64 ev)` — MouseEvent.clientX: viewport coordinates, CSS px (0 for an event that is…
* `!f64 event_client_y(i64 ev)` — MouseEvent.clientY.
* `!f64 event_screen_x(i64 ev)` — MouseEvent.screenX.
* `!f64 event_screen_y(i64 ev)` — MouseEvent.screenY.
* `!f64 event_page_x(i64 ev)` — MouseEvent.pageX: document coordinates (client + the viewport's scroll).
* `!f64 event_page_y(i64 ev)` — MouseEvent.pageY.
* `!f64 event_movement_x(i64 ev)` — MouseEvent.movementX: how far the pointer moved since the previous…
* `!f64 event_movement_y(i64 ev)` — MouseEvent.movementY.
* `!f64 event_offset_x(i64 ev)` — MouseEvent.offsetX: relative to the target's padding edge (see the top).
* `!f64 event_offset_y(i64 ev)` — MouseEvent.offsetY.
* `!i64 event_button(i64 ev)` — MouseEvent.button: 0 primary, 1 auxiliary (middle), 2 secondary; -1 for…
* `!i64 event_buttons(i64 ev)` — MouseEvent.buttons: the buttons down (BUTTONS_* bits).
* `!i64 event_detail(i64 ev)` — UIEvent.detail: the click count for mousedown, mouseup, click, auxclick…
* `!Node event_related_target(i64 ev)` — MouseEvent.relatedTarget: for mouseover/pointerover and the enter…
* `!i64 event_pointer_id(i64 ev)` — PointerEvent.pointerId (MOUSE_POINTER_ID for the mouse).
* `!ref []char8 event_pointer_type(i64 ev)` — PointerEvent.pointerType ("mouse"; "" for a constructed one without it).
* `!f64 event_width(i64 ev)` — PointerEvent.width (1 for the mouse).
* `!f64 event_height(i64 ev)` — PointerEvent.height (1 for the mouse).
* `!f64 event_pressure(i64 ev)` — PointerEvent.pressure: 0.5 while a button is down, else 0.
* `!bool event_is_primary(i64 ev)` — PointerEvent.isPrimary (the mouse is primary; `click` is not, in Chrome).
* `!f64 event_delta_x(i64 ev)` — WheelEvent.deltaX (CSS px when deltaMode is DOM_DELTA_PIXEL).
* `!f64 event_delta_y(i64 ev)` — WheelEvent.deltaY.
* `!f64 event_delta_z(i64 ev)` — WheelEvent.deltaZ.
* `!i64 event_delta_mode(i64 ev)` — WheelEvent.deltaMode (DOM_DELTA_*).
* `!bool event_modifier_state(i64 ev, []const char8 key)` — MouseEvent.getModifierState(key): "Shift", "Control", "Alt", "Meta" from…
* `!void set_pointer_capture(Node n, i64 pointer_id)` — Element.setPointerCapture(pointerId): pointer and mouse events of the…
* `!void release_pointer_capture(Node n, i64 pointer_id)` — Element.releasePointerCapture(pointerId): ends `n`'s capture of the…
* `!bool has_pointer_capture(Node n, i64 pointer_id)` — Element.hasPointerCapture(pointerId): whether `n` is the pointer's…
* `void set_pointer_buttons(i64 buttons)` — Host side: the mouse buttons down now (BUTTONS_* bits); setting 0 ends…
* `Node pointer_capture_pending()` — Host side: the pending capture target (Node(0): none).
* `Node pointer_capture()` — Host side: the capture target the host last processed (Node(0): none).
* `void set_pointer_capture_active(Node n)` — Host side: the pending capture becomes the active one (the host fires…
* `void clear_pending_capture()` — Host side: drops the pending capture (implicit release after `pointerup`,…
* `!ref []char8 text(Node n)` — DOM `textContent`: the text of every text descendant of an element (or the…
* `!void set_text(Node n, []const char8 text)` — DOM `textContent = text`: an element's children are replaced by one text…
* `!ref []char8 get_attr(Node n, []const char8 name)` — The attribute's value, "" when absent (see has_attr).
* `!bool has_attr(Node n, []const char8 name)` — Whether the element has the attribute.
* `!void set_attr(Node n, []const char8 name, []const char8 value)` — Sets (or adds) an attribute; the name is lowercased on HTML elements. An…
* `!bool remove_attr(Node n, []const char8 name)` — Removes an attribute; answers whether there was one.
* `!i64 attr_count(Node n)` — How many attributes the element has.
* `!ref []char8 attr_name_at(Node n, i64 index)` — The name of the attribute at `index` (source order), "" past the end.
* `!ref []char8 id(Node n)` — The element's `id` attribute ("" when absent).
* `!ref []char8 class_name(Node n)` — The element's `class` attribute ("" when absent; DOM className).
* `!bool has_class(Node n, []const char8 token)` — Whether the element's class list holds `token` (DOMTokenList.contains;…
* `!void add_class(Node n, []const char8 token)` — Adds `token` to the class list (DOMTokenList.add).
* `!void remove_class(Node n, []const char8 token)` — Removes `token` from the class list (DOMTokenList.remove).
* `!bool toggle_class(Node n, []const char8 token)` — Toggles `token`; answers whether it is now present (DOMTokenList.toggle).
* `!bool set_class(Node n, []const char8 token, bool force)` — DOMTokenList.toggle(token, force): adds when `force`, removes otherwise;…
* `!bool replace_class(Node n, []const char8 old, []const char8 new)` — DOMTokenList.replace: replaces `old` by `new` in place (dropping `new`'s…
* `!i64 class_count(Node n)` — How many distinct tokens the class list holds (DOMTokenList.length).
* `!ref []char8 class_at(Node n, i64 index)` — The class token at `index` (DOMTokenList.item), "" past the end.
* `!Node create_element([]const char8 tag_name)` — A new element (HTML namespace, name lowercased), not yet in the tree.
* `!Node create_text([]const char8 data)` — A new text node, not yet in the tree.
* `!void append_child(Node parent, Node child)` — Appends `child` as the last child of `parent` (moving it when it is in a…
* `!void insert_before(Node parent, Node child, Node reference)` — Inserts `child` before `reference` among `parent`'s children (DOM…
* `!void remove(Node n)` — Takes `n` out of the tree (DOM remove()); its handle stays valid and it…
* `!ref []char8 outer_html(Node n)` — `n` and its subtree as HTML (DOM outerHTML).
* `!ref []char8 inner_html(Node n)` — The children of `n` as HTML (DOM innerHTML, read only here).
* `const i64 MOD_SHIFT = 1` — Modifier bits (KeyboardEvent/MouseEvent shiftKey, ctrlKey, altKey,…
* `const i64 MOD_CTRL = 2`
* `const i64 MOD_ALT = 4`
* `const i64 MOD_META = 8`
* `void event_set_ui(i64 ev, []const char8 key, []const char8 code, i64 mods, bool repeat)` — Host input (live/input.dado): KeyboardEvent `key`, `code` ("" when the host…
* `!void event_set_mouse(i64 ev, bool mouse)` — Marks `ev` as a MouseEvent (a script's `new MouseEvent(…)`, HTMLElement…
* `!void event_set_input(i64 ev, []const char8 input_type, []const char8 data)` — InputEvent `inputType` and `data` of `ev` (a script's `new InputEvent`).
* `!void event_set_animation(i64 ev, []const char8 name, f64 elapsed, []const char8 pseudo)` — AnimationEvent / TransitionEvent fields of `ev`: the animation's name (or…
* `!ref []char8 event_animation_name(i64 ev)` — AnimationEvent.animationName / TransitionEvent.propertyName ("" when not one).
* `!f64 event_elapsed_time(i64 ev)` — AnimationEvent / TransitionEvent .elapsedTime (seconds).
* `!ref []char8 event_pseudo_element(i64 ev)` — AnimationEvent / TransitionEvent .pseudoElement.
* `!void event_set_submitter(i64 ev, Node submitter)` — SubmitEvent `submitter` of `ev` (Node(0): null).
* `!ref []char8 event_key(i64 ev)` — KeyboardEvent.key ("" when the event is not a key event).
* `!ref []char8 event_code(i64 ev)` — KeyboardEvent.code ("" when unknown or not a key event).
* `!bool event_repeat(i64 ev)` — KeyboardEvent.repeat.
* `!i64 event_modifiers(i64 ev)` — The modifier bits (MOD_*) of a keyboard or mouse event.
* `!bool event_ctrl_key(i64 ev)` — KeyboardEvent/MouseEvent.ctrlKey.
* `!bool event_shift_key(i64 ev)` — .shiftKey.
* `!bool event_alt_key(i64 ev)` — .altKey.
* `!bool event_meta_key(i64 ev)` — .metaKey.
* `!bool event_is_mouse(i64 ev)` — Whether `ev` is a MouseEvent (see `event_set_mouse`).
* `!ref []char8 event_input_type(i64 ev)` — InputEvent.inputType ("" when not an InputEvent or none).
* `!ref []char8 event_data(i64 ev)` — InputEvent.data ("" when none: a script sees null for "").
* `!Node event_submitter(i64 ev)` — SubmitEvent.submitter (Node(0): null).
* `!Node get_by_id([]const char8 id)` — The first element (tree order) in the document whose id is `id`, or Node(0).
* `!ref []Node elements_by_tag_in(Node root, []const char8 tag_name)` — Every element under `root` (descendants, tree order) whose tag is…
* `!ref []Node elements_by_tag([]const char8 tag_name)` — Every element of the document whose tag is `tag_name` (DOM…
* `!Node query_selector(Node root, []const char8 selector)` — The first element under `root` (an element, the document or a fragment)
* `!ref []Node query_selector_all(Node root, []const char8 selector)` — Every element under `root` that matches `selector`, in tree order (DOM…
* `!Node query([]const char8 selector)` — `query_selector` over the whole document.
* `!ref []Node query_all([]const char8 selector)` — `query_selector_all` over the whole document.
* `!bool matches(Node n, []const char8 selector)` — Whether element `n` matches `selector` (DOM Element.matches).
* `!Node closest(Node n, []const char8 selector)` — The nearest inclusive ancestor of element `n` that matches `selector`
* `distinct type Node: i64` — A node of the current document, as a script holds it: 1-based index into…
* `const Node WINDOW = Node(-1)` — The window, as an event target: events whose path reaches the document…
* `distinct enum i32 Failure` — What a DOM function fails with (a script sees an `Error` with the code;…
* `enum i32 ReadyState: (Loading, Interactive, Complete)` — document.readyState (HTML §3.1.3), as the host drives it.
* `ref []char8 last_error()` — The message of the last failure a DOM function reported ("" before any).
* `i32 last_error_code()` — The code of the last failure a DOM function reported (0 before any).
* `i64 attach(^lexbor.Document d)` — Attaches `d` (owned by the host, which must keep it alive until `detach`)
* `bool select(i64 id)` — Selects the attached document `id` as the current one; answers whether it…
* `i64 current()` — The current document's id (0 when none was ever attached).
* `void detach()` — Detaches the current document: its handles, listeners and events are…
* `bool attached()` — Whether a document is attached and selected.
* `i64 generation()` — How many mutations went through this package since `attach` (any change of…
* `enum i32 MutKind: (ChildList, Text, Attribute)` — What a mutation record is about.
* `const i64 MUTATION_CAP = 8192` — How many records the log keeps before it overflows.
* `i64 mutation_count()` — How many records the current document's mutation log holds.
* `bool mutations_overflowed()` — Whether the log overflowed since it was last cleared (records were dropped:
* `MutKind mutation_kind(i64 i)` — The kind of record `i`.
* `lexbor.Node mutation_target(i64 i)` — The node record `i` is about: the parent (ChildList), the text node…
* `lexbor.Node mutation_child(i64 i)` — ChildList: the child inserted or removed (else nil).
* `bool mutation_inserted(i64 i)` — ChildList: whether the child was inserted (false: removed).
* `[]const char8 mutation_name(i64 i)` — Attribute: the attribute's name, lowercased (a view, valid until `clear_mutations`).
* `[]const char8 mutation_old_value(i64 i)` — Attribute: the value before the change ("" when it was absent).
* `bool mutation_had_old(i64 i)` — Attribute: whether the attribute was present before the change.
* `void clear_mutations()` — Empties the mutation log (the host drained it).
* `void set_now(f64 now)` — The host's clock for `timeStamp` (`performance.now()` milliseconds).
* `void set_ready_state(ReadyState s)` — Sets the current document's readyState (host side). The host sets it at…
* `ReadyState ready_state_value()` — The current document's readyState as a host enum ("complete" when no…
* `[]const char8 ready_state()` — document.readyState of the current document: "loading", "interactive" or…
* `Node node_of(lexbor.Node n)` — The handle of a lexbor node of the current document (registered on first…
* `lexbor.Node lexbor_of(Node n)` — The lexbor node behind a handle, or nil (WINDOW, 0, stale or unknown).
* `bool exists(Node n)` — Whether `n` names a node of the current document.
* `bool same(Node a, Node b)` — Whether `a` and `b` are the same node (both 0 counts as the same).
* `ref []char8 serialize()` — The current document serialized back to HTML (from the current allocator);…
* `lexbor.Document document()` — The lexbor document of the current document (host side: restyle after a…
* `!ref []char8 get_style_property(Node n, []const char8 name)` — The value of inline style property `name` (CSSOM getPropertyValue), ""…
* `!ref []char8 get_style_priority(Node n, []const char8 name)` — "important" when inline style property `name` is `!important`, else ""…
* `!bool set_style_property(Node n, []const char8 name, []const char8 value, []const char8 priority)` — Sets inline style property `name` (CSSOM setProperty): an existing…
* `!ref []char8 remove_style_property(Node n, []const char8 name)` — Removes inline style property `name` (CSSOM removeProperty); answers its…
* `!i64 style_count(Node n)` — How many declarations the inline style holds (CSSOM length).
* `!ref []char8 style_name_at(Node n, i64 index)` — The property name of declaration `index` (CSSOM item), "" past the end.
* `!ref []char8 style_text(Node n)` — The inline style serialised as CSSOM does (cssText): `a: v; b: w !important;`.
* `const i32 ELEMENT_NODE = 1` — DOM nodeType numbers.
* `const i32 TEXT_NODE = 3`
* `const i32 CDATA_SECTION_NODE = 4`
* `const i32 PROCESSING_INSTRUCTION_NODE = 7`
* `const i32 COMMENT_NODE = 8`
* `const i32 DOCUMENT_NODE = 9`
* `const i32 DOCUMENT_TYPE_NODE = 10`
* `const i32 DOCUMENT_FRAGMENT_NODE = 11`
* `!i32 node_type(Node n)` — The DOM nodeType of `n` (ELEMENT_NODE, TEXT_NODE, …); 0 for WINDOW and…
* `bool is_element(Node n)` — Whether `n` is an element (false for 0 and unknown handles).
* `bool is_connected(Node n)` — Whether `n` is in the document (its root is the document node).
* `!ref []char8 tag(Node n)` — The element's local name, lowercase for HTML ("div"); JavaScript's…
* `!ref []char8 qualified_name(Node n)` — The element's qualified name, as written for SVG/MathML (`foreignObject`).
* `!bool is_html(Node n)` — Whether the element is in the HTML namespace.
* `!Node document_node()` — The document node itself.
* `!Node document_element()` — The document element (`<html>`), or Node(0).
* `!Node body()` — The `<body>` element, or Node(0).
* `!Node head()` — The `<head>` element, or Node(0).
* `!Node parent(Node n)` — The parent node, or Node(0) (the document has none).
* `!Node parent_element(Node n)` — The parent if it is an element, else Node(0) (DOM parentElement).
* `!Node first_child(Node n)` — The first child, or Node(0).
* `!Node last_child(Node n)` — The last child, or Node(0).
* `!Node next_sibling(Node n)` — The next sibling, or Node(0).
* `!Node previous_sibling(Node n)` — The previous sibling, or Node(0).
* `!i64 child_count(Node n)` — How many children `n` has (every kind: DOM childNodes.length).
* `!Node child_at(Node n, i64 index)` — The child at `index` (every kind: DOM childNodes[index]), or Node(0).
* `!ref []Node child_nodes(Node n)` — Every child of `n`, in order (DOM childNodes, as a snapshot).
* `!Node first_element_child(Node n)` — The first element child, or Node(0).
* `!Node last_element_child(Node n)` — The last element child, or Node(0).
* `!Node next_element_sibling(Node n)` — The next sibling that is an element, or Node(0).
* `!Node previous_element_sibling(Node n)` — The previous sibling that is an element, or Node(0).
* `!i64 element_count(Node n)` — How many element children `n` has (DOM children.length).
* `!Node element_at(Node n, i64 index)` — The element child at `index` (DOM children[index]), or Node(0).
* `!ref []Node children(Node n)` — Every element child of `n`, in order (DOM children, as a snapshot).
* `!bool contains(Node a, Node b)` — Whether `a` is `b` or one of its ancestors (DOM `a.contains(b)`).
