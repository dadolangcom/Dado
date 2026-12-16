//@ types/views 34
//@ ### `#len`, `#size` and `#alignof` measure a place and never run it
//@
//@ The operand of `#len`, `#size` and `#alignof` is an inert place: a
//@ name, a slot of one, an index, or what a named pointer points at. It is
//@ measured, never evaluated, so a call written there would be typed and
//@ its effects dropped, and the call is refused (`ERR0542`), even where the
//@ length is a fact of the type, because the rule is one rule. Bind the
//@ value to a local first, as the diagnostic says:
//@
//@ ```dado
//@ package doc_sample
//@
//@ public type Frame:
//@     []i32 slot
//@     i32 n
//@
//@ public Frame frame(^Frame f):
//@     return f^
//@
//@ // `#len(frame(f).slot)` is refused; the named local is a place.
//@ public i64 slot_len(^Frame f):
//@     Frame fr = frame(f)
//@     return #len(fr.slot)
//@ ```
