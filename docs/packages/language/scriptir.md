<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# language:scriptir

Async: a function with awaits becomes a ramp, a resume function and a drop function.

## Declarations

147 declarations, 67 public.

* `bool is_await(^check.World w, ^ir.Fn f, u32 r)`
* `bool is_async(^check.World w, ^ir.Fn f, u32 counted)` — Whether `f` awaits, or answers a promise it makes.
* `const u8 I_COPY = 0` — What ends a state, or runs inside it.
* `const u8 I_JUMP = 1`
* `const u8 I_BRANCH = 2`
* `const u8 I_AWAIT = 3`
* `const u8 I_TAKE = 4`
* `type Item`
* `type Scope` — Where `break` and `continue` go from inside a body that was cut into states.
* `type Asy`
* `void Asy.free(^self)`
* `[]const char8 split(^check.World w, u32 fi, u32 counted, []u32 owned, ^Stats stats)` — Splits function `fi`, already counted, `owned` its slots that hold a reference.
* `[]const char8 split_hosted(^check.World w, u32 fi, u32 ri, u32 counted, u32 body_of, u32 suspend, []const u32 owned, ^ref []u32 held, ^ref []u32 fields, ^ref []u32 at, ^Stats stats)` — Splits compiled DadoScript's function `fi`, already counted, into `ri`: `(vm, frame)`, which…
* `type Code` — A function's ops, taken out of it so a pass can write it anew; slots and places stay.
* `void Code.free(^self)`
* `Code take(^ir.Fn f)`
* `bool is_head(u8 op)`
* `bool is_call(u8 op)`
* `u32 span(^const Code o, u32 i)` — The whole length of op `i`'s body.
* `[]const u32 operands(^const Code o, u32 i)`
* `u32 copy_op(^ir.Fn f, ^const Code o, u32 i)` — Op `i` again, at `f`'s end, `IF` lengths left open for `ir.close`.
* `bool whole(^ir.Fn f, u32 p)`
* `bool through_pointer(^ir.Fn f, u32 p)`
* `u32 temp(^ir.Fn f, u32 ty, u32 node)`
* `[]const char8 source_name(^check.World w, u32 i)`
* `u32 find_top(^check.World w, []const char8 name)` — The index in `w` of the top-level function the source calls `name`, or NONE: a method may…
* `u32 callee(^check.World w, ^ir.Fn f, u32 r)` — The index in `w` of the function `f` calls by reference `r`, or NONE.
* `u32 find_fn(^check.World w, []const char8 name)` — The function of `w` the source calls `name`, or NONE.
* `u32 call_ref(^check.World w, ^ir.Fn f, u32 callee, u8 flags = 0)`
* `u32 int_const(^check.World w, i64 v)`
* `type Runtime` — The runtime as the program declares it.
* `type Kinds` — The counted types.
* `type Stats`
* `type Slot` — What the analysis knows of a slot.
* `const u8 SKIP_COPY = 1` — An update in place: the copy made of `p` for the call is not made, and the store of the answer…
* `const u8 RAW_STORE = 2`
* `type Count`
* `void Count.free(^self)`
* `bool has_counted(^check.World w, Kinds k, u32 ty, i64 depth = 0)`
* `void leaves(^check.World w, ^ir.Fn f, Kinds k, u32 p, u32 ty, ^ref []u32 out)` — The counted leaves of place `p`.
* `[]const char8 count(^check.World w, u32 fi, Runtime rt, bool naive, ^Stats stats, ^ref []u32 owned)` — Inserts the counting into function `fi`, `owned` taking the slots that hold a reference;…
* `const u8 RT = 0` — Packages.
* `const u8 HEAP = 1`
* `const u8 TOY = 2`
* `const u8 NONE = 0` — What a call answers. OWNED is the caller's to release; BORROWED is kept alive by an argument.
* `const u8 OWNED = 1`
* `const u8 BORROWED = 2`
* `const u8 OWNED_ANY = 3`
* `const u8 BORROWED_ANY = 4`
* `const u8 OWNED_WORD = 5`
* `const u8 BORROWED_WORD = 6`
* `const u8 FAILS = 1` — Flags.
* `const u8 UNIQUE = 2`
* `const u8 USER = 4`
* `const u8 COUNT = 8`
* `const u8 LISTS = 16` — Stores the consumed reference into an object by move and tells the collector itself…
* `type Row`
* `const u8 TAKES_0 = 255` — Parameter 0 of a `heap` function and of most runtime ones is the heap. `any_ref(r)` alone takes…
* `const [178]Row TABLE = [ Row(RT, "f64_of_bits", 1, 0, 0, 0, NONE, 0), Row(RT, "bits_of_f64", 1, 0, 0, 0, NONE, 0), Row(RT, "any_number", 1, 0, 0, 0, NONE, 0), Row(RT, "any_bool", 1, 0, 0, 0, NONE, 0), Row(RT, "any_ref", 1, 1, 0, TAKES_0, OWNED_ANY, 0), Row(RT, "any_is_ref", 1, 0, 1, 0, NONE, 0), Row(RT, "any_kind", 2, 0, 2, 0, NONE, 0), Row(RT, "any_retain", 2, 0, 2, 0, NONE, COUNT), Row(RT, "any_release", 2, 0, 2, 1, NONE, COUNT), Row(RT, "any_to_number", 2, 0, 2, 0, NONE, FAILS), Row(RT, "any_to_bool", 2, 0, 2, 0, NONE, FAILS), Row(RT, "any_to_str", 2, 0, 2, 0, BORROWED, FAILS), Row(RT, "arr_new", 3, 0, 0, 0, OWNED, FAILS), Row(RT, "arr_new_refs", 3, 0, 0, 0, OWNED, FAILS), Row(RT, "arr_len", 2, 2, 0, 0, NONE, 0), Row(RT, "arr_kind", 2, 2, 0, 0, NONE, 0), Row(RT, "arr_spelt", 2, 2, 0, 0, NONE, 0), Row(RT, "arr_spell", 3, 2, 0, 0, NONE, 0), Row(RT, "map_spelt", 2, 2, 0, 0, NONE, 0), Row(RT, "map_spell", 3, 2, 0, 0, NONE, 0), Row(RT, "str_utf8_chunk", 3, 0, 0, 0, NONE, 0), Row(RT, "arr_push_move", 3, 6, 0, 2, NONE, FAILS | LISTS), Row(RT, "arr_push_ref", 3, 6, 0, 0, NONE, FAILS), Row(RT, "arr_store_boxed", 4, 2, 8, 0, NONE, FAILS), Row(RT, "arr_push_boxed", 3, 2, 4, 0, NONE, FAILS), Row(RT, "arr_ref", 3, 2, 0, 0, BORROWED, FAILS), Row(RT, "arr_set_ref", 4, 10, 0, 0, NONE, FAILS), Row(RT, "arr_push_int", 3, 2, 0, 0, NONE, FAILS), Row(RT, "arr_int", 3, 2, 0, 0, NONE, FAILS), Row(RT, "arr_set_int", 4, 2, 0, 0, NONE, FAILS), Row(RT, "arr_push_float", 3, 2, 0, 0, NONE, FAILS), Row(RT, "arr_float", 3, 2, 0, 0, NONE, FAILS), Row(RT, "arr_set_float", 4, 2, 0, 0, NONE, FAILS), Row(RT, "arr_push_any_move", 3, 2, 4, 2, NONE, FAILS | LISTS), Row(RT, "arr_any", 3, 2, 0, 0, BORROWED_ANY, FAILS), Row(RT, "arr_set_any", 4, 2, 8, 0, NONE, FAILS), Row(RT, "arr_boxed", 3, 2, 0, 0, BORROWED_ANY, FAILS), Row(RT, "arr_pop", 2, 2, 0, 0, OWNED_WORD, FAILS), Row(RT, "str_to_upper", 2, 2, 0, 0, OWNED, FAILS), Row(RT, "str_to_lower", 2, 2, 0, 0, OWNED, FAILS), Row(RT, "error_new", 3, 6, 0, 0, OWNED, FAILS), Row(RT, "error_name", 2, 2, 0, 0, BORROWED, 0), Row(RT, "error_message", 2, 2, 0, 0, BORROWED, 0), Row(RT, "error_code", 2, 2, 0, 0, NONE, 0), Row(RT, "error_sites", 2, 2, 0, 0, NONE, 0), Row(RT, "error_site", 3, 2, 0, 0, NONE, 0), Row(RT, "throw_value", 2, 0, 2, 0, NONE, FAILS), Row(RT, "raise_fail", 3, 4, 0, 0, NONE, FAILS), Row(RT, "catch_value", 2, 0, 0, 0, OWNED_ANY, FAILS), Row(RT, "task_done", 3, 2, 4, 0, NONE, 0), Row(RT, "task_reject", 3, 2, 0, 0, NONE, FAILS), Row(RT, "task_value", 2, 2, 0, 0, BORROWED_ANY, FAILS), Row(RT, "json_parse", 2, 2, 0, 0, OWNED_ANY, FAILS), Row(RT, "json_stringify", 2, 0, 2, 0, OWNED, FAILS), Row(RT, "map_new", 3, 0, 0, 0, OWNED, FAILS), Row(RT, "map_reserve", 3, 2, 0, 0, NONE, FAILS), Row(RT, "map_size", 2, 2, 0, 0, NONE, 0), Row(RT, "map_find_str", 3, 6, 0, 0, NONE, 0), Row(RT, "map_find_int", 3, 2, 0, 0, NONE, 0), Row(RT, "map_find_any", 3, 2, 4, 0, NONE, 0), Row(RT, "map_value", 3, 2, 0, 0, BORROWED_WORD, 0), Row(RT, "map_key", 3, 2, 0, 0, BORROWED_WORD, 0), Row(RT, "map_put_at", 4, 2, 8, 0, NONE, 0), Row(RT, "map_set_str", 4, 6, 8, 0, NONE, FAILS), Row(RT, "map_set_int", 4, 2, 8, 0, NONE, FAILS), Row(RT, "map_set_any", 4, 2, 12, 0, NONE, FAILS), Row(RT, "map_delete_str", 3, 6, 0, 0, NONE, 0), Row(RT, "map_delete_int", 3, 2, 0, 0, NONE, 0), Row(RT, "map_clear", 2, 2, 0, 0, NONE, 0), Row(RT, "map_delete_any", 3, 2, 4, 0, NONE, 0), Row(RT, "map_walk_begin", 2, 2, 0, 0, NONE, 0), Row(RT, "map_walk_end", 2, 2, 0, 0, NONE, 0), Row(RT, "map_next", 3, 2, 0, 0, NONE, 0), Row(RT, "str_from_int", 2, 0, 0, 0, OWNED, FAILS), Row(RT, "str_from_float", 2, 0, 0, 0, OWNED, FAILS), Row(RT, "str_to_number", 2, 2, 0, 0, NONE, 0), Row(RT, "str_parse_float", 2, 2, 0, 0, NONE, 0), Row(RT, "str_parse_int", 3, 2, 0, 0, NONE, 0), Row(RT, "init", 1, 0, 0, 0, NONE, FAILS), Row(RT, "shutdown", 1, 0, 0, 0, NONE, 0), Row(RT, "str_index_of", 4, 6, 0, 0, NONE, 0), Row(RT, "str_includes", 3, 6, 0, 0, NONE, 0), Row(RT, "str_last_index_of", 3, 6, 0, 0, NONE, 0), Row(RT, "str_starts_with", 3, 6, 0, 0, NONE, 0), Row(RT, "str_ends_with", 3, 6, 0, 0, NONE, 0), Row(RT, "str_eq", 3, 6, 0, 0, NONE, 0), Row(RT, "str_compare", 3, 6, 0, 0, NONE, 0), Row(RT, "str_hash", 2, 2, 0, 0, NONE, 0), Row(RT, "hash_units", 3, 0, 0, 0, NONE, 0), Row(RT, "arr_sort_int", 2, 2, 0, 0, NONE, FAILS), Row(RT, "arr_sort_float", 2, 2, 0, 0, NONE, FAILS), Row(RT, "arr_sort_by", 4, 6, 0, 0, NONE, FAILS | USER), Row(RT, "arr_sort_str", 2, 2, 0, 0, NONE, FAILS), Row(RT, "str_split", 3, 6, 0, 0, OWNED, FAILS), Row(RT, "str_join", 3, 6, 0, 0, OWNED, FAILS), Row(RT, "str_replace", 4, 14, 0, 0, OWNED, FAILS), Row(RT, "str_replace_all", 4, 14, 0, 0, OWNED, FAILS), Row(RT, "str_units", 2, 2, 0, 0, NONE, 0), Row(RT, "str_len", 2, 2, 0, 0, NONE, 0), Row(RT, "str_view", 2, 2, 0, 0, NONE, 0), Row(RT, "str_unit", 3, 2, 0, 0, NONE, FAILS), Row(RT, "str_empty", 1, 0, 0, 0, OWNED, 0), Row(RT, "str_from_unit", 2, 0, 0, 0, OWNED, FAILS), Row(RT, "str_from_units", 2, 0, 0, 0, OWNED, FAILS), Row(RT, "str_utf8", 2, 0, 0, 0, OWNED, FAILS), Row(RT, "str_to_utf8", 3, 2, 0, 0, NONE, 0), Row(RT, "str_print", 2, 2, 0, 0, NONE, 0), Row(RT, "str_code", 3, 2, 0, 0, NONE, FAILS), Row(RT, "str_char_at", 3, 2, 0, 0, OWNED, FAILS), Row(RT, "str_concat", 3, 6, 0, 0, OWNED, FAILS), Row(RT, "str_append", 3, 6, 0, 1, OWNED, FAILS | UNIQUE), Row(RT, "str_slice", 4, 2, 0, 0, OWNED, FAILS), Row(RT, "str_substring", 4, 2, 0, 0, OWNED, FAILS), Row(RT, "str_trim", 2, 2, 0, 0, OWNED, FAILS), Row(RT, "str_repeat", 3, 2, 0, 0, OWNED, FAILS), Row(RT, "str_pad", 5, 10, 0, 0, OWNED, FAILS), Row(HEAP, "header", 2, 2, 0, 0, NONE, 0), Row(HEAP, "type_of", 2, 2, 0, 0, NONE, 0), Row(HEAP, "body", 2, 2, 0, 0, NONE, 0), Row(HEAP, "load32", 2, 0, 0, 0, NONE, 0), Row(HEAP, "store32", 3, 0, 0, 0, NONE, 0), Row(HEAP, "create", 2, 0, 0, 0, NONE, FAILS), Row(HEAP, "destroy", 1, 0, 0, 0, NONE, 0), Row(HEAP, "register", 2, 0, 0, 0, NONE, FAILS), Row(HEAP, "register_slots", 3, 0, 0, 0, NONE, FAILS), Row(HEAP, "within", 2, 0, 0, 0, NONE, FAILS), Row(HEAP, "push", 2, 0, 0, 0, NONE, 0), Row(HEAP, "pop", 1, 0, 0, 0, NONE, 0), Row(HEAP, "class_of", 1, 0, 0, 0, NONE, 0), Row(HEAP, "class_size", 1, 0, 0, 0, NONE, 0), Row(HEAP, "good_size", 1, 0, 0, 0, NONE, 0), Row(HEAP, "raw_alloc", 2, 0, 0, 0, NONE, FAILS), Row(HEAP, "raw_free", 3, 0, 0, 0, NONE, 0), Row(HEAP, "tag_of", 2, 0, 0, 0, NONE, 0), Row(HEAP, "tag_for", 2, 0, 0, 0, NONE, 0), Row(HEAP, "alloc_class", 3, 0, 0, 0, OWNED, FAILS), Row(HEAP, "alloc_partial", 4, 0, 0, 0, OWNED, FAILS), Row(HEAP, "alloc", 3, 0, 0, 0, OWNED, FAILS), Row(HEAP, "capacity", 2, 2, 0, 0, NONE, 0), Row(HEAP, "free_object", 2, 2, 0, 0, NONE, 0), Row(HEAP, "copy_bytes", 4, 0, 0, 0, NONE, 0), Row(HEAP, "register_own", 1, 0, 0, 0, NONE, FAILS), Row(HEAP, "resumable", 2, 0, 0, 0, NONE, 0), Row(HEAP, "task_at", 2, 2, 0, 0, NONE, 0), Row(HEAP, "task_new", 3, 4, 0, 0, OWNED, FAILS), Row(HEAP, "enqueue", 2, 2, 0, 0, NONE, 0), Row(HEAP, "task_await", 3, 6, 0, 0, NONE, FAILS), Row(HEAP, "task_settle", 5, 18, 0, 0, NONE, 0), Row(HEAP, "drop_queue", 1, 0, 0, 0, NONE, 0), Row(HEAP, "run", 1, 0, 0, 0, NONE, USER), Row(HEAP, "retain", 2, 2, 0, 0, NONE, COUNT), Row(HEAP, "release", 2, 2, 0, 1, NONE, COUNT), Row(HEAP, "child", 2, 2, 0, 0, NONE, 0), Row(HEAP, "children", 2, 2, 0, 0, NONE, 0), Row(HEAP, "possible_root", 2, 2, 0, 0, NONE, 0), Row(HEAP, "collect", 2, 0, 0, 0, NONE, 0), Row(HEAP, "collect_all", 1, 0, 0, 0, NONE, 0), Row(HEAP, "enter", 2, 0, 0, 0, NONE, FAILS), Row(HEAP, "leave", 1, 0, 0, 0, NONE, 0), Row(HEAP, "raise_at", 2, 0, 0, 0, NONE, 0), Row(RT, "str_to_int", 2, 2, 0, 0, NONE, FAILS), Row(RT, "str_to_float", 2, 2, 0, 0, NONE, FAILS), Row(RT, "str_show_float", 2, 0, 0, 0, OWNED, FAILS), Row(RT, "str_show", 2, 0, 2, 0, OWNED, FAILS), Row(RT, "str_replace_literal", 4, 14, 0, 0, OWNED, FAILS), Row(RT, "str_next_point", 3, 2, 0, 0, NONE, 0), Row(RT, "str_count", 2, 2, 0, 0, NONE, 0), Row(RT, "str_code_point_at", 3, 2, 0, 0, NONE, FAILS), Row(RT, "str_window", 4, 2, 0, 0, OWNED, FAILS), Row(HEAP, "moved", 2, 2, 0, 0, NONE, 0), Row(HEAP, "held_back", 2, 2, 0, 0, NONE, 0), Row(HEAP, "suspect", 2, 2, 0, 0, NONE, 0), Row(HEAP, "verify_begin", 1, 0, 0, 0, NONE, FAILS), Row(HEAP, "verify_end", 1, 0, 0, 0, NONE, 0), Row(HEAP, "verify_slice", 4, 0, 0, 0, NONE, 0), Row(HEAP, "inject", 3, 0, 0, 0, NONE, 0), Row(TOY, "rt_append", 2, 1, 0, TAKES_0, OWNED, UNIQUE), Row(TOY, "rt_append_or", 2, 1, 0, TAKES_0, OWNED, UNIQUE | FAILS), ]`
* `const i32 NOT_RUNTIME = -1` — Not a runtime function, or one the table does not list.
* `const i32 UNLISTED = -2`
* `u8 package_of(^check.World w, u32 i)` — The table's package of function `i` of `w`, or 255.
* `i32 row_of(^check.World w, u32 i)` — The row of function `i` of `w`.
* `i32 call_row(^check.World w, ^ir.Fn f, u32 r)` — The row of the function `f` calls by reference `r`.
* `i64 taken(i32 k)` — The index of the argument row `k` takes over, or -1.
* `bool gives_owned(i32 k)`
* `bool gives_borrowed(i32 k)`
