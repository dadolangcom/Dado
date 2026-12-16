<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/forms

Form control state (FORMS.md).

The control state store, value modes and sanitization, radio groups,
selectedness, form owner, labels, constraint validation, the form data set,
reset, number stepping, the editing engine, display text and change
tracking. `forms` sits directly above lexbor: it imports only lexbor,
unicode and core, and every stage that needs control state imports it.

This file holds the package's types and constants; the functions are in
  kinds.dado     element kinds, input types, DOM helpers
  store.dado     the Store: entries, dirty tracking, invalidation
  index.dado     the per-document index (ids, form owners, radio groups,
                 listed elements, options): one tree walk per DOM change,
                 so nothing here walks the whole document per query
  values.dado    value modes, sanitization, checkedness, selectedness
  assoc.dado     form owner, listed elements, labels, disabled
  numbers.dado   floating-point parsing and serialization, stepping,
                 range / progress / meter positions
  validate.dado  constraint validation and Chrome's messages
  submit.dado    the form data set, submission parameters, reset,
                 implicit submission
  edit.dado      the editing engine (commands, undo), boundaries,
                 UTF-16 and password (display) offset mapping

A nil ^Store everywhere means "no live state": every answer comes from the
attributes (static renders), and writes do nothing.

## Declarations

250 declarations, 134 public.

* `enum u8 Kind` — What a form-associated element is (HTML §4.10.2, §4.10.5 type states).
* `enum u8 Direction: (None, Forward, Backward)` — Selection direction (HTML §4.10.18.8).
* `const u32 CHG_VALUE = 1` — Change kinds (bit set), recorded per dirty control.
* `const u32 CHG_CHECKED = 2`
* `const u32 CHG_SELECTION = 4` — caret/selection only…
* `const u32 CHG_OPEN = 8` — select popup open/close/highlight/scroll…
* `const u32 CHG_VALIDITY = 16` — custom validity, user validity flag…
* `const u32 CHG_SCROLL = 32` — internal scroll offset…
* `type Entry` — One control's state (heap-owned strings). Created on first write.
* `type UndoStep` — One undo step: the value and selection before and after.
* `type Store` — The form state of one document. A nil ^Store everywhere means "no live…
* `const u16 V_VALUE_MISSING = 1`
* `const u16 V_TYPE_MISMATCH = 2`
* `const u16 V_PATTERN_MISMATCH = 4`
* `const u16 V_TOO_LONG = 8`
* `const u16 V_TOO_SHORT = 16`
* `const u16 V_RANGE_UNDERFLOW = 32`
* `const u16 V_RANGE_OVERFLOW = 64`
* `const u16 V_STEP_MISMATCH = 128`
* `const u16 V_BAD_INPUT = 256`
* `const u16 V_CUSTOM_ERROR = 512`
* `const i32 INVALID_STATE = 608` — HTML's InvalidStateError (dom.INVALID_STATE).
* `trait PatternMatcher` — Pattern matching (FORMS.md Open question 1): registered once per process.
* `type NoPatternMatcher using PatternMatcher` — The matcher when none is registered: every pattern is invalid (so ignored).
* `bool NoPatternMatcher.full_match(^self, []const char8 pattern, []const char8 value, ^bool ok)`
* `type NumberRead: (bool ok, f64 value)` — A number read from text.
* `type FormEntry` — One entry of a form data set.
* `type Submission` — What a submission hands to the host.
* `enum u8 Edit` — Editing commands.
* `type EditResult`
* `lexbor.Node form_owner(lexbor.Node el, ^Store s = nil)` — The form owner: the element named by `form=""` if it is a form, else…
* `ref []lexbor.Node listed_elements(lexbor.Node form, ^Store s = nil)` — form.elements order: the listed elements whose owner is `form`, minus…
* `lexbor.Node labeled_control(lexbor.Node label, ^Store s = nil)` — The labeled control (§4.10.4): the element named by `for` if labelable,…
* `ref []lexbor.Node labels_of(lexbor.Node control, ^Store s = nil)` — The labels whose labeled control is `control`, tree order. Caller owns.
* `bool actually_disabled(lexbor.Node el)` — HTML §4.16.3 "actually disabled" with §4.10.18.5: its own `disabled`, or…
* `bool is_readonly(lexbor.Node el)` — Whether `readonly` makes the control immutable (it applies and is set).
* `bool mutable_text(^Store s, lexbor.Node el)` — Editable now: a text control that is neither disabled nor readonly.
* `const i32 INDEX_SIZE = 609` — HTML IndexSizeError (setRangeText with start > end).
* `(i32 start, i32 end, Direction dir) selection(^Store s, lexbor.Node el)` — Selection (bytes into the editor text).
* `void set_selection(^Store s, lexbor.Node el, i32 start, i32 end, Direction dir)` — Sets the selection (clamped; start > end makes start = end, §4.10.18.8).
* `ref []char8 selected_text(^Store s, lexbor.Node el)` — The selected text. Caller owns.
* `EditResult edit(^Store s, lexbor.Node el, Edit cmd, []const char8 text = "", i32 offset = 0, bool extend = false, i32 line_start = -1, i32 line_end = -1)` — Applies `cmd` to the control's value and selection. `text`: the inserted…
* `bool would_edit(^Store s, lexbor.Node el, Edit cmd, []const char8 text = "")` — Whether a `beforeinput` for `cmd` would change anything (so it is worth firing).
* `!void set_range_text(^Store s, lexbor.Node el, []const char8 text, i32 start, i32 end, []const char8 select_mode)` — setRangeText (§4.10.18.8), offsets in bytes: INVALID_STATE where the…
* `i32 to_utf16(^Store s, lexbor.Node el, i32 byte_offset)` — The UTF-16 offset of byte offset `byte_offset` of the editor text.
* `i32 from_utf16(^Store s, lexbor.Node el, i32 unit_offset)` — The byte offset of UTF-16 offset `unit_offset` (clamped; inside a…
* `ref []char8 display_text(^Store s, lexbor.Node el)` — What the control's editor shows: the editor text, masked for password…
* `i32 display_offset(^Store s, lexbor.Node el, i32 value_offset)` — The display offset of editor offset `value_offset` (password: 3 bytes per cluster).
* `i32 value_offset(^Store s, lexbor.Node el, i32 display_offset)` — The editor offset of display offset `display_offset`.
* `bool placeholder_shown(^Store s, lexbor.Node el)` — Whether the placeholder shows (§4.10.5.3.10: a `placeholder` on a kind it…
* `type RadioGroup` — A radio button group (§4.10.5.1.16): same tree, same form owner, same non-empty name.
* `type FormInfo` — One form's listed elements in tree order, and its default button.
* `type DocIndex`
* `lexbor.Node default_button(^Store s, lexbor.Node form)` — The form's default button (its first submit button in tree order), or nil.
* `Kind kind_of(lexbor.Node el)` — The kind of `el` (None for anything else). Out input types answer Text (FORMS.md rule 2).
* `[]const char8 input_type(lexbor.Node el)` — The `type` IDL value: the canonical keyword; "text" for an out or invalid type.
* `[]const char8 out_type(lexbor.Node el)` — The written type when it is an out type ("date", "color", "file", …), else "": for HTM0111.
* `bool is_text_field(Kind k)` — Single-line text fields (the editor kinds of `<input>`), number included.
* `bool is_editable_kind(Kind k)` — Controls with an editor: text fields and textarea.
* `bool is_input_kind(Kind k)` — The kinds of `<input>`.
* `bool selection_applies(Kind k)` — Kinds the selection APIs apply to (§4.10.5.2: text, search, url, tel, password; and textarea).
* `bool is_submit_button(lexbor.Node el)` — Submit buttons (§4.10.21: button type=submit, input submit and image).
* `[]const char8 button_type(lexbor.Node el)` — A `<button>`'s type state: "submit", "reset" or "button".
* `bool is_listed(lexbor.Node el)` — Listed elements (§4.10.2): button, fieldset, input, object, output, select, textarea.
* `bool is_labelable(lexbor.Node el)` — Labelable elements (§4.10.2): button, input (not hidden), meter, output, progress, select, textarea.
* `NumberRead parse_float([]const char8 s)` — HTML §2.3.4.3 "valid floating-point number": `-`? (digits | digits? . digits) ([eE] [+-]? digits)?
* `ref []char8 format_number(f64 v)` — HTML "best representation of the number as a floating-point number": the…
* `type StepInfo` — The stepping parameters of a number or range input.
* `StepInfo step_info(lexbor.Node el)` — The stepping parameters of `el` (number or range; others answer step 0).
* `NumberRead value_as_number(^Store s, lexbor.Node el)` — valueAsNumber for number and range (ok false: NaN, or not a numeric kind).
* `!void set_value_as_number(^Store s, lexbor.Node el, f64 v)` — The valueAsNumber setter: INVALID_STATE unless number or range; NaN empties.
* `!void step_up(^Store s, lexbor.Node el, i32 n)` — stepUp(n) / stepDown(-n) (§4.10.5.4): INVALID_STATE unless number or…
* `f32 range_position(^Store s, lexbor.Node el)` — Range: the value's position 0..1 between min and max.
* `f32 progress_position(lexbor.Node el)` — Progress (§4.10.13): value / max in 0..1; -1 indeterminate (no valid `value`).
* `(f32 position, u8 level) meter_state(lexbor.Node el)` — Meter (§4.10.14): (position 0..1, level 0 optimum, 1 suboptimum, 2 even less good).
* `i32 range_state(^Store s, lexbor.Node el)` — 0 n/a, 1 in, 2 out (§4.16.3 `:in-range` / `:out-of-range`): a candidate…
* `Store new_store()` — A new, empty store (heap-owned).
* `void free_store(^Store s)` — Frees every entry, the index and the maps.
* `ref [](lexbor.Node, u32) take_dirty(^Store s)` — The dirty controls and their bits; clears them. Caller owns.
* `void dom_changed(^Store s)` — The DOM changed (nodes inserted or removed, attributes `id`, `name`,…
* `void attribute_changed(^Store s, lexbor.Node el, []const char8 name)` — Attribute `name` of `el` was set or removed (HTML's attribute change…
* `void set_custom_validity(^Store s, lexbor.Node el, []const char8 msg)`
* `[]const char8 custom_validity(^Store s, lexbor.Node el)` — The custom validity message ("" when none).
* `void set_user_validity(^Store s, lexbor.Node el, bool on)`
* `bool user_validity(^Store s, lexbor.Node el)` — The user validity flag (§4.10.18.2; drives :user-valid / :user-invalid).
* `void set_open(^Store s, lexbor.Node sel, bool open)`
* `bool is_open(^Store s, lexbor.Node sel)`
* `void set_highlighted(^Store s, lexbor.Node sel, i32 option_index)`
* `i32 highlighted(^Store s, lexbor.Node sel)` — The highlighted row (option index) of a popup / list box, -1.
* `void set_scroll(^Store s, lexbor.Node el, f32 x, f32 y)`
* `(f32 x, f32 y) scroll(^Store s, lexbor.Node el)` — The internal scroll offset (text field x; popup y).
* `f32 goal_x(^Store s, lexbor.Node el)` — The remembered x of vertical caret moves (-1: none). `edit` forgets it;…
* `void set_goal_x(^Store s, lexbor.Node el, f32 x)`
* `void note_focus(^Store s, lexbor.Node el)` — Focus bookkeeping for `change`: remember the value.
* `bool changed_since_focus(^Store s, lexbor.Node el)` — Whether the value changed since `note_focus`.
* `ref []FormEntry form_data(^Store s, lexbor.Node form, lexbor.Node submitter)` — The form data set of `form` for `submitter` (nil: none), tree order. Caller owns.
* `Submission submission(^Store s, lexbor.Node form, lexbor.Node submitter)` — The submission `form` makes for `submitter`: action (the attribute as…
* `void free_submission(^Submission r)` — Frees what a Submission owns.
* `void free_entries(^ref []FormEntry es)` — Frees a form data set.
* `void reset_control(^Store s, lexbor.Node el)` — The reset algorithm of one control (§4.10.22): value, checkedness and…
* `void reset_form(^Store s, lexbor.Node form)` — Resets every listed element of `form`.
* `(lexbor.Node, bool) implicit_submission(^Store s, lexbor.Node field)` — Whether Enter in `field` submits (§4.10.21.2): (the default button to…
* `void set_pattern_matcher(^PatternMatcher m)` — Registers the process's pattern matcher: pass a pointer to the…
* `void clear_pattern_matcher()` — Forgets the registered matcher (patterns are ignored again).
* `bool has_pattern_matcher()` — Whether a matcher is registered.
* `bool will_validate(lexbor.Node el)` — A candidate for constraint validation (§4.10.20.1): submittable and not barred.
* `i32 utf16_length([]const char8 s)` — UTF-16 code units in `s`.
* `u16 validity(^Store s, lexbor.Node el)` — The validity flags (V_*) of `el`; 0 = valid (also for non-candidates).
* `bool valid_email([]const char8 s)` — HTML "valid email address" (non-ASCII domain labels accepted, as Chrome's IDNA step does).
* `ref []char8 validation_message(^Store s, lexbor.Node el)` — Chrome's English validation message ("" when valid or not a candidate). Caller owns.
* `i32 valid_state(^Store s, lexbor.Node el)` — :valid / :invalid answer (§4.16.3): 1 valid, 2 invalid, 0 neither — a…
* `ref []char8 default_value(lexbor.Node el)` — The `value` content attribute / textarea child text (the default value).
* `ref []char8 value(^Store s, lexbor.Node el)` — The IDL value, sanitized.
* `!void set_value(^Store s, lexbor.Node el, []const char8 v)` — Script sets the value (`.value = v`): sanitize, dirty, caret to the end…
* `bool dirty_value(^Store s, lexbor.Node el)` — The dirty value flag.
* `ref []char8 sanitize(Kind k, lexbor.Node el, []const char8 v)` — The value sanitization algorithm of kind `k` (§4.10.5.1.*). Caller owns.
* `bool checked(^Store s, lexbor.Node el)`
* `void set_checked(^Store s, lexbor.Node el, bool on)` — Script or the user sets checkedness (dirty); a radio set on unchecks its group.
* `bool dirty_checked(^Store s, lexbor.Node el)` — The dirty checkedness flag.
* `bool indeterminate(^Store s, lexbor.Node el)` — A checkbox's indeterminate IDL flag (a radio is never; :indeterminate is computed elsewhere).
* `void set_indeterminate(^Store s, lexbor.Node el, bool on)`
* `bool radio_group_checked(^Store s, lexbor.Node el)` — Whether any radio of `el`'s group (`el` included) is checked.
* `ref []lexbor.Node radio_group_of(^Store s, lexbor.Node radio)` — The members of `radio`'s group, tree order (just itself without a name). Caller owns.
* `lexbor.Node option_select(lexbor.Node opt)` — The `select` an option belongs to (parent, or grandparent through an optgroup), or nil.
* `ref []lexbor.Node options_of(lexbor.Node sel)` — The list of options (§4.10.7). Caller owns.
* `i32 display_size(lexbor.Node sel)` — A select's display size (§4.10.7): `size`, else 4 with `multiple` and 1 without.
* `bool is_list_box(lexbor.Node sel)` — A list box: `multiple`, or a display size above 1.
* `bool option_selected(^Store s, lexbor.Node opt)` — The option's selectedness (the selectedness setting algorithm applied:
* `void set_option_selected(^Store s, lexbor.Node opt, bool on)` — The IDL `selected` setter: sets the option's selectedness (dirty) and runs…
* `i32 selected_index(^Store s, lexbor.Node sel)` — The selected index: the first selected option, -1.
* `void set_selected_index(^Store s, lexbor.Node sel, i32 i)` — The IDL `selectedIndex` setter: option `i` selected, every other not (-1: none).
* `ref []char8 option_value(lexbor.Node opt)` — An option's value: its `value` attribute, else its text (strip and collapse). Caller owns.
* `ref []char8 option_text(lexbor.Node opt)` — An option's text (§4.10.10: descendant text, stripped and collapsed). Caller owns.
* `ref []char8 option_label(lexbor.Node opt)` — An option's label: its `label` attribute when not empty, else its text. Caller owns.
