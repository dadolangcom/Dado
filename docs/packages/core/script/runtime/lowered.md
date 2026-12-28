<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# core:script/runtime/lowered

`any` is the runtime's 8-byte word (any.dado): a number is its own double, an `int` past 2^53 a
box of its own, and everything else a tag or a reference. What an object is comes from its
heap type: a container or a record cell names the program's type by number.

## Declarations

632 declarations, 455 public.

* `distinct type SlowAny: u64`
* `void rt_any_retain(SlowAny v)` — The counting pass's two verbs, rewritten to the VM's.
* `void rt_any_release(SlowAny v)`
* `void slow_any_retain(^SlowVm vm, SlowAny v)`
* `void slow_any_release(^SlowVm vm, SlowAny v)`
* `void slow_spell(^SlowVm vm, []const char8 text)` — The next type spelled, numbered from 1 in the order told.
* `void slow_spell_cell(^SlowVm vm, i32 cls, i32 k, []const char8 names)` — The objects of class `cls` are of type `k`, their fields named by `names`, comma apart.
* `SlowAny slow_any_undefined()`
* `SlowAny slow_any_of_bool(bool b)`
* `SlowAny slow_any_of_float(f64 f)`
* `SlowAny slow_any_of_int(^SlowVm vm, i64 v)`
* `SlowAny slow_any_of_ref(^SlowVm vm, SlowR r)` — A string, an instance, `null` when there is none, or a record's cell.
* `SlowAny slow_any_of_array(^SlowVm vm, SlowR a, i32 k)` — The array or map itself, told its type.
* `SlowAny slow_any_of_map(^SlowVm vm, SlowR m, i32 k)`
* `i64 slow_any_bits(SlowAny v)` — A word an array or map holds, its bits; `take` counts it for one more holder, `own` moves it.
* `SlowAny slow_any_take(^SlowVm vm, i64 w)`
* `SlowAny slow_any_own(i64 w)`
* `bool slow_any_is(^SlowVm vm, SlowAny v, []const char8 want)` — Whether the word comes out as `want`: a whole number is an `int` and a `float` alike.
* `i64 slow_any_int(^SlowVm vm, SlowAny v)`
* `f64 slow_any_float(SlowAny v)`
* `bool slow_any_bool(SlowAny v)`
* `SlowR slow_any_ref(^SlowVm vm, SlowAny v)` — The string, array or map itself, counted for its new holder.
* `bool slow_any_failed(^SlowVm vm, i32 unused)` — Set by the read just made, for the script to leave by.
* `i32 slow_any_code(^SlowVm vm, i32 unused)`
* `SlowAny slow_any_member(^SlowVm vm, i32 d, SlowAny held, []const char8 name, cstring here)` — `a.name`.
* `SlowAny slow_any_at(^SlowVm vm, i32 d, SlowAny held, i64 i, cstring here)` — `a[i]`: an element of an array, a slot of a record.
* `void slow_any_put(^SlowVm vm, SlowAny held, []const char8 name, SlowAny v)` — `a.name = v` where `a` holds an instance with a field of the value's type.
* `void slow_any_put_at(^SlowVm vm, SlowAny held, i64 i, SlowAny v)` — `a[i] = v` where `a` holds an array that reaches `i` and takes the value's type.
* `SlowR slow_any_text(^SlowVm vm, SlowAny v)` — `string(a)` and `print` of an `any`.
* `i32 slow_raise_any(^SlowVm vm, i32 d, SlowAny held, []const char8 what, []const char8 want, bool raising, cstring here)` — `any is not an int: "abc"`, `what` the type wanted as it is written.
* `i64 slow_bits(f64 f)`
* `f64 slow_real(i64 w)`
* `i64 slow_flag(bool b)`
* `bool slow_truth(i64 w)`
* `SlowR slow_arr_new(^SlowVm vm, i32 kind, i64 cap)`
* `i64 slow_arr_len(^SlowVm vm, SlowR a)`
* `bool slow_arr_has(^SlowVm vm, SlowR a, i64 i)`
* `i64 slow_arr_get(^SlowVm vm, SlowR a, i64 i)`
* `SlowR slow_arr_get_r(^SlowVm vm, SlowR a, i64 i)`
* `void slow_arr_set(^SlowVm vm, SlowR a, i64 i, i64 w)`
* `void slow_arr_set_r(^SlowVm vm, SlowR a, i64 i, SlowR v)`
* `void slow_arr_push(^SlowVm vm, SlowR a, i64 w)`
* `void slow_arr_push_r(^SlowVm vm, SlowR a, SlowR v)`
* `i64 slow_arr_pop(^SlowVm vm, SlowR a)` — The last element's word, for an array the caller knows to hold one.
* `SlowR slow_arr_pop_r(^SlowVm vm, SlowR a)`
* `void slow_arr_insert(^SlowVm vm, SlowR a, i64 i, i64 w)`
* `void slow_arr_insert_r(^SlowVm vm, SlowR a, i64 i, SlowR v)`
* `i64 slow_arr_remove(^SlowVm vm, SlowR a, i64 i)` — `remove_at(i)` of an index inside the array.
* `SlowR slow_arr_remove_r(^SlowVm vm, SlowR a, i64 i)`
* `void slow_arr_clear(^SlowVm vm, SlowR a, bool refs)`
* `void slow_arr_cut(^SlowVm vm, SlowR a, i64 n, bool refs)` — Drops the elements past `n`.
* `void slow_arr_fill(^SlowVm vm, SlowR a, i64 w)`
* `void slow_arr_fill_r(^SlowVm vm, SlowR a, SlowR v)`
* `void slow_arr_reverse(^SlowVm vm, SlowR a, bool refs)`
* `void slow_arr_extend(^SlowVm vm, SlowR a, SlowR b, bool refs)` — Appends `b`'s elements as they are now, `b` perhaps `a` itself.
* `SlowR slow_arr_slice(^SlowVm vm, SlowR a, i32 kind, i64 lo, i64 hi)` — A new array of `a[lo..<hi]`, both inside it.
* `SlowR slow_arr_copy(^SlowVm vm, SlowR a, i32 kind)`
* `i64 slow_arr_find(^SlowVm vm, SlowR a, i64 w, bool float, bool back)` — Where the first equal element is, or the last with `back`; -1 none. A float compares as one.
* `i64 slow_arr_find_r(^SlowVm vm, SlowR a, SlowR v, bool text, bool back)`
* `void slow_arr_sort(^SlowVm vm, SlowR a, i32 kind)` — `sort()`: kind 2 ints, 3 floats, 0 strings.
* `SlowR slow_arr_join(^SlowVm vm, SlowR a, SlowR sep)`
* `SlowR slow_sort_new(^SlowVm vm, SlowR a)`
* `bool slow_sort_more(^SlowVm vm, SlowR s)` — Merges up to the next pair to compare; false once sorted.
* `i64 slow_sort_right(^SlowVm vm, SlowR s)` — The positions to compare: is the right run's next one less than the left's?
* `i64 slow_sort_left(^SlowVm vm, SlowR s)`
* `void slow_sort_answer(^SlowVm vm, SlowR s, bool right)`
* `void slow_sort_done(^SlowVm vm, SlowR a, SlowR s, bool refs)` — Puts `a` in the order found.
* `SlowR slow_map_new(^SlowVm vm, i32 keys, i32 vals)`
* `i64 slow_map_len(^SlowVm vm, SlowR m)`
* `i64 slow_map_find_s(^SlowVm vm, SlowR m, SlowR k)` — The entry of a key, or -1.
* `i64 slow_map_find_i(^SlowVm vm, SlowR m, i64 k)`
* `i64 slow_map_word(^SlowVm vm, SlowR m, i64 e)`
* `SlowR slow_map_ref(^SlowVm vm, SlowR m, i64 e)`
* `i64 slow_map_key_i(^SlowVm vm, SlowR m, i64 e)`
* `SlowR slow_map_key_s(^SlowVm vm, SlowR m, i64 e)`
* `void slow_map_set_sw(^SlowVm vm, SlowR m, SlowR k, i64 w)`
* `void slow_map_set_sr(^SlowVm vm, SlowR m, SlowR k, SlowR v)`
* `void slow_map_set_iw(^SlowVm vm, SlowR m, i64 k, i64 w)`
* `void slow_map_set_ir(^SlowVm vm, SlowR m, i64 k, SlowR v)`
* `bool slow_map_delete_s(^SlowVm vm, SlowR m, SlowR k)`
* `bool slow_map_delete_i(^SlowVm vm, SlowR m, i64 k)`
* `void slow_map_clear(^SlowVm vm, SlowR m)`
* `void slow_walk_begin(^SlowVm vm, SlowR m)`
* `void slow_walk_end(^SlowVm vm, SlowR m)`
* `i64 slow_map_next(^SlowVm vm, SlowR m, i64 from)`
* `SlowR slow_map_list(^SlowVm vm, SlowR m, i32 kind, bool keys)` — `keys()` or `values()`: a new array of `kind`, taken from the map in its order.
* `SlowR slow_map_copy(^SlowVm vm, SlowR m, i32 keys, i32 vals, bool text)`
* `i64 slow_str_len(^SlowVm vm, SlowR s)`
* `bool slow_str_has(^SlowVm vm, SlowR s, i64 i)`
* `SlowR slow_str_at(^SlowVm vm, SlowR s, i64 i)`
* `SlowR slow_str_window(^SlowVm vm, SlowR s, i64 lo, i64 hi)`
* `bool slow_str_contains(^SlowVm vm, SlowR s, SlowR t)`
* `bool slow_str_starts(^SlowVm vm, SlowR s, SlowR t)`
* `bool slow_str_ends(^SlowVm vm, SlowR s, SlowR t)`
* `i64 slow_str_index(^SlowVm vm, SlowR s, SlowR t)`
* `i64 slow_str_last(^SlowVm vm, SlowR s, SlowR t)`
* `SlowR slow_str_split(^SlowVm vm, SlowR s, SlowR sep)`
* `SlowR slow_str_trim(^SlowVm vm, SlowR s, bool left, bool right)` — `trim_left`, `trim_right` or both.
* `SlowR slow_str_case(^SlowVm vm, SlowR s, bool up)`
* `SlowR slow_str_repeat(^SlowVm vm, SlowR s, i64 count)`
* `SlowR slow_str_replace(^SlowVm vm, SlowR s, SlowR from, SlowR to)`
* `i64 slow_str_count(^SlowVm vm, SlowR s)`
* `i64 slow_str_point(^SlowVm vm, SlowR s, i64 i)`
* `SlowR slow_str_chars(^SlowVm vm, SlowR s)` — The code points, one string each: what `for c in s` walks.
* `i32 slow_str_int_bad(^SlowVm vm, SlowR s)` — 0 an int, 1 not one, 2 past `int`'s range.
* `i64 slow_str_int(^SlowVm vm, SlowR s)`
* `bool slow_str_float_bad(^SlowVm vm, SlowR s)`
* `f64 slow_str_float(^SlowVm vm, SlowR s)`
* `SlowR slow_walk_items(^SlowVm vm, SlowR x)` — What a walk without an index goes over: the array, or a string's code points.
* `SlowR slow_show(^SlowVm vm, SlowR v, []const char8 as)`
* `i32 slow_raise_run(^SlowVm vm, i32 d, i32 which, i64 x, i64 y, i64 n, bool raising, cstring here)` — A container's failure, `which` naming its words.
* `i32 slow_raise_str(^SlowVm vm, i32 d, i32 which, SlowR s, bool raising, cstring here)` — A failure that names the string `s`.
* `i64 slow_mark(^SlowVm vm)` — The blocks and the runs of text held now, in one word.
* `void slow_drop_temps(^SlowVm vm, i64 mark)`
* `[]const char8 slow_text8(^SlowVm vm, SlowR s)` — The UTF-8 of `s`, with a 0 after it.
* `cstring slow_ctext(^SlowVm vm, SlowR s)`
* `[]const char16 slow_text16(^SlowVm vm, SlowR s)`
* `[]const char32 slow_text32(^SlowVm vm, SlowR s)`
* `SlowR slow_give8(^SlowVm vm, []const char8 t)`
* `SlowR slow_givec(^SlowVm vm, cstring t)`
* `SlowR slow_take8(^SlowVm vm, ref []char8 t)`
* `SlowR slow_give16(^SlowVm vm, []const char16 t)`
* `SlowR slow_give32(^SlowVm vm, []const char32 t)`
* `i32 slow_dado_failed(^SlowVm vm, i32 d, []const char8 name, i32 code, cstring here)` — A failable Dado function's code, as a script's failure.
* `#c.int atexit(void() f)`
* `i64 slow_narrow(^SlowVm vm, i64 v, i32 bits, bool signed, i32 site, cstring where)` — `v` as an integer of `bits`, reported when that changes it.
* `f64 slow_narrow_f32(^SlowVm vm, f64 v, i32 site, cstring where)`
* `[]i8 slow_in_i8(^SlowVm vm, SlowR a)`
* `void slow_back_i8(^SlowVm vm, SlowR a, []const i8 x)`
* `SlowR slow_of_i8(^SlowVm vm, []const i8 x)`
* `SlowR slow_own_i8(^SlowVm vm, ref []i8 x)`
* `[]u8 slow_in_u8(^SlowVm vm, SlowR a)`
* `void slow_back_u8(^SlowVm vm, SlowR a, []const u8 x)`
* `SlowR slow_of_u8(^SlowVm vm, []const u8 x)`
* `SlowR slow_own_u8(^SlowVm vm, ref []u8 x)`
* `[]i16 slow_in_i16(^SlowVm vm, SlowR a)`
* `void slow_back_i16(^SlowVm vm, SlowR a, []const i16 x)`
* `SlowR slow_of_i16(^SlowVm vm, []const i16 x)`
* `SlowR slow_own_i16(^SlowVm vm, ref []i16 x)`
* `[]u16 slow_in_u16(^SlowVm vm, SlowR a)`
* `void slow_back_u16(^SlowVm vm, SlowR a, []const u16 x)`
* `SlowR slow_of_u16(^SlowVm vm, []const u16 x)`
* `SlowR slow_own_u16(^SlowVm vm, ref []u16 x)`
* `[]i32 slow_in_i32(^SlowVm vm, SlowR a)`
* `void slow_back_i32(^SlowVm vm, SlowR a, []const i32 x)`
* `SlowR slow_of_i32(^SlowVm vm, []const i32 x)`
* `SlowR slow_own_i32(^SlowVm vm, ref []i32 x)`
* `[]u32 slow_in_u32(^SlowVm vm, SlowR a)`
* `void slow_back_u32(^SlowVm vm, SlowR a, []const u32 x)`
* `SlowR slow_of_u32(^SlowVm vm, []const u32 x)`
* `SlowR slow_own_u32(^SlowVm vm, ref []u32 x)`
* `[]i64 slow_in_i64(^SlowVm vm, SlowR a)`
* `void slow_back_i64(^SlowVm vm, SlowR a, []const i64 x)`
* `SlowR slow_of_i64(^SlowVm vm, []const i64 x)`
* `SlowR slow_own_i64(^SlowVm vm, ref []i64 x)`
* `[]u64 slow_in_u64(^SlowVm vm, SlowR a)`
* `void slow_back_u64(^SlowVm vm, SlowR a, []const u64 x)`
* `SlowR slow_of_u64(^SlowVm vm, []const u64 x)`
* `SlowR slow_own_u64(^SlowVm vm, ref []u64 x)`
* `[]int slow_in_int(^SlowVm vm, SlowR a)`
* `void slow_back_int(^SlowVm vm, SlowR a, []const int x)`
* `SlowR slow_of_int(^SlowVm vm, []const int x)`
* `SlowR slow_own_int(^SlowVm vm, ref []int x)`
* `[]f32 slow_in_f32(^SlowVm vm, SlowR a)`
* `void slow_back_f32(^SlowVm vm, SlowR a, []const f32 x)`
* `SlowR slow_of_f32(^SlowVm vm, []const f32 x)`
* `SlowR slow_own_f32(^SlowVm vm, ref []f32 x)`
* `[]f64 slow_in_f64(^SlowVm vm, SlowR a)`
* `void slow_back_f64(^SlowVm vm, SlowR a, []const f64 x)`
* `SlowR slow_of_f64(^SlowVm vm, []const f64 x)`
* `SlowR slow_own_f64(^SlowVm vm, ref []f64 x)`
* `[]float slow_in_float(^SlowVm vm, SlowR a)`
* `void slow_back_float(^SlowVm vm, SlowR a, []const float x)`
* `SlowR slow_of_float(^SlowVm vm, []const float x)`
* `SlowR slow_own_float(^SlowVm vm, ref []float x)`
* `[]bool slow_in_bool(^SlowVm vm, SlowR a)`
* `void slow_back_bool(^SlowVm vm, SlowR a, []const bool x)`
* `SlowR slow_of_bool(^SlowVm vm, []const bool x)`
* `SlowR slow_own_bool(^SlowVm vm, ref []bool x)`
* `[][]const char8 slow_in_str(^SlowVm vm, SlowR a)`
* `void slow_back_str(^SlowVm vm, SlowR a, []const []const char8 x)`
* `SlowR slow_of_str(^SlowVm vm, []const []const char8 x)`
* `type SlowHandle`
* `^SlowVm slow_live(rawptr s)` — The VM of a live handle, or nil.
* `bool slow_is_live(rawptr s)`
* `void slow_push_ref(rawptr s, SlowR r)`
* `SlowR slow_arg_ref(^SlowVm vm, i32 i)` — The pushed reference `i`, the caller's.
* `i32 slow_invoke(rawptr s, cstring entry)`
* `i32 slow_construct(rawptr v, cstring module, cstring class, ^rawptr out)`
* `void slow_hrun_quit(rawptr s, cstring entry, i32 code)` — An untried call that failed ends the program.
* `i64 slow_hrun_status(i32 code)`
* `void slow_ret_ref(^SlowVm vm, SlowR r)`
* `SlowR slow_ret_take(rawptr s)` — The reference answered, the caller's.
* `i64 slow_answered_int(rawptr s)`
* `f64 slow_answered_float(rawptr s)`
* `bool slow_answered_bool(rawptr s)`
* `ref []char8 slow_run_string_of(rawptr s)`
* `SlowR slow_of_bool_2(^SlowVm vm, []const []const bool x)`
* `bool slow_same_bool([]const bool x, []const bool y)`
* `bool slow_same_bool_2([]const []const bool x, []const []const bool y)`
* `i32 slow_out_bool(^SlowVm vm, SlowR a, []bool x, cstring label, cstring arg, bool say)`
* `i32 slow_out_bool_2(^SlowVm vm, SlowR a, []const []bool x, cstring label, cstring arg, bool say)`
* `ref []bool slow_ans_bool(rawptr s)`
* `ref []ref []bool slow_ans_bool_2(rawptr s)`
* `SlowR slow_of_i8_2(^SlowVm vm, []const []const i8 x)`
* `bool slow_same_i8([]const i8 x, []const i8 y)`
* `bool slow_same_i8_2([]const []const i8 x, []const []const i8 y)`
* `i32 slow_out_i8(^SlowVm vm, SlowR a, []i8 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_i8_2(^SlowVm vm, SlowR a, []const []i8 x, cstring label, cstring arg, bool say)`
* `ref []i8 slow_ans_i8(rawptr s)`
* `ref []ref []i8 slow_ans_i8_2(rawptr s)`
* `SlowR slow_of_i16_2(^SlowVm vm, []const []const i16 x)`
* `bool slow_same_i16([]const i16 x, []const i16 y)`
* `bool slow_same_i16_2([]const []const i16 x, []const []const i16 y)`
* `i32 slow_out_i16(^SlowVm vm, SlowR a, []i16 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_i16_2(^SlowVm vm, SlowR a, []const []i16 x, cstring label, cstring arg, bool say)`
* `ref []i16 slow_ans_i16(rawptr s)`
* `ref []ref []i16 slow_ans_i16_2(rawptr s)`
* `SlowR slow_of_i32_2(^SlowVm vm, []const []const i32 x)`
* `bool slow_same_i32([]const i32 x, []const i32 y)`
* `bool slow_same_i32_2([]const []const i32 x, []const []const i32 y)`
* `i32 slow_out_i32(^SlowVm vm, SlowR a, []i32 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_i32_2(^SlowVm vm, SlowR a, []const []i32 x, cstring label, cstring arg, bool say)`
* `ref []i32 slow_ans_i32(rawptr s)`
* `ref []ref []i32 slow_ans_i32_2(rawptr s)`
* `SlowR slow_of_i64_2(^SlowVm vm, []const []const i64 x)`
* `bool slow_same_i64([]const i64 x, []const i64 y)`
* `bool slow_same_i64_2([]const []const i64 x, []const []const i64 y)`
* `i32 slow_out_i64(^SlowVm vm, SlowR a, []i64 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_i64_2(^SlowVm vm, SlowR a, []const []i64 x, cstring label, cstring arg, bool say)`
* `ref []i64 slow_ans_i64(rawptr s)`
* `ref []ref []i64 slow_ans_i64_2(rawptr s)`
* `SlowR slow_of_u8_2(^SlowVm vm, []const []const u8 x)`
* `bool slow_same_u8([]const u8 x, []const u8 y)`
* `bool slow_same_u8_2([]const []const u8 x, []const []const u8 y)`
* `i32 slow_out_u8(^SlowVm vm, SlowR a, []u8 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_u8_2(^SlowVm vm, SlowR a, []const []u8 x, cstring label, cstring arg, bool say)`
* `ref []u8 slow_ans_u8(rawptr s)`
* `ref []ref []u8 slow_ans_u8_2(rawptr s)`
* `SlowR slow_of_u16_2(^SlowVm vm, []const []const u16 x)`
* `bool slow_same_u16([]const u16 x, []const u16 y)`
* `bool slow_same_u16_2([]const []const u16 x, []const []const u16 y)`
* `i32 slow_out_u16(^SlowVm vm, SlowR a, []u16 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_u16_2(^SlowVm vm, SlowR a, []const []u16 x, cstring label, cstring arg, bool say)`
* `ref []u16 slow_ans_u16(rawptr s)`
* `ref []ref []u16 slow_ans_u16_2(rawptr s)`
* `SlowR slow_of_u32_2(^SlowVm vm, []const []const u32 x)`
* `bool slow_same_u32([]const u32 x, []const u32 y)`
* `bool slow_same_u32_2([]const []const u32 x, []const []const u32 y)`
* `i32 slow_out_u32(^SlowVm vm, SlowR a, []u32 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_u32_2(^SlowVm vm, SlowR a, []const []u32 x, cstring label, cstring arg, bool say)`
* `ref []u32 slow_ans_u32(rawptr s)`
* `ref []ref []u32 slow_ans_u32_2(rawptr s)`
* `SlowR slow_of_u64_2(^SlowVm vm, []const []const u64 x)`
* `bool slow_same_u64([]const u64 x, []const u64 y)`
* `bool slow_same_u64_2([]const []const u64 x, []const []const u64 y)`
* `i32 slow_out_u64(^SlowVm vm, SlowR a, []u64 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_u64_2(^SlowVm vm, SlowR a, []const []u64 x, cstring label, cstring arg, bool say)`
* `ref []u64 slow_ans_u64(rawptr s)`
* `ref []ref []u64 slow_ans_u64_2(rawptr s)`
* `SlowR slow_of_int_2(^SlowVm vm, []const []const int x)`
* `bool slow_same_int([]const int x, []const int y)`
* `bool slow_same_int_2([]const []const int x, []const []const int y)`
* `i32 slow_out_int(^SlowVm vm, SlowR a, []int x, cstring label, cstring arg, bool say)`
* `i32 slow_out_int_2(^SlowVm vm, SlowR a, []const []int x, cstring label, cstring arg, bool say)`
* `ref []int slow_ans_int(rawptr s)`
* `ref []ref []int slow_ans_int_2(rawptr s)`
* `SlowR slow_of_f32_2(^SlowVm vm, []const []const f32 x)`
* `bool slow_same_f32([]const f32 x, []const f32 y)`
* `bool slow_same_f32_2([]const []const f32 x, []const []const f32 y)`
* `i32 slow_out_f32(^SlowVm vm, SlowR a, []f32 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_f32_2(^SlowVm vm, SlowR a, []const []f32 x, cstring label, cstring arg, bool say)`
* `ref []f32 slow_ans_f32(rawptr s)`
* `ref []ref []f32 slow_ans_f32_2(rawptr s)`
* `SlowR slow_of_f64_2(^SlowVm vm, []const []const f64 x)`
* `bool slow_same_f64([]const f64 x, []const f64 y)`
* `bool slow_same_f64_2([]const []const f64 x, []const []const f64 y)`
* `i32 slow_out_f64(^SlowVm vm, SlowR a, []f64 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_f64_2(^SlowVm vm, SlowR a, []const []f64 x, cstring label, cstring arg, bool say)`
* `ref []f64 slow_ans_f64(rawptr s)`
* `ref []ref []f64 slow_ans_f64_2(rawptr s)`
* `SlowR slow_of_float_2(^SlowVm vm, []const []const float x)`
* `bool slow_same_float([]const float x, []const float y)`
* `bool slow_same_float_2([]const []const float x, []const []const float y)`
* `i32 slow_out_float(^SlowVm vm, SlowR a, []float x, cstring label, cstring arg, bool say)`
* `i32 slow_out_float_2(^SlowVm vm, SlowR a, []const []float x, cstring label, cstring arg, bool say)`
* `ref []float slow_ans_float(rawptr s)`
* `ref []ref []float slow_ans_float_2(rawptr s)`
* `SlowR slow_of_str_2(^SlowVm vm, []const []const []const char8 x)`
* `bool slow_same_str([]const []const char8 x, []const []const char8 y)`
* `bool slow_same_str_2([]const []const []const char8 x, []const []const []const char8 y)`
* `i32 slow_out_str(^SlowVm vm, SlowR a, []const []const char8 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_str_2(^SlowVm vm, SlowR a, []const []const []const char8 x, cstring label, cstring arg, bool say)`
* `SlowR slow_of_str16(^SlowVm vm, []const []const char16 x)`
* `SlowR slow_of_str16_2(^SlowVm vm, []const []const []const char16 x)`
* `bool slow_same_str16([]const []const char16 x, []const []const char16 y)`
* `bool slow_same_str16_2([]const []const []const char16 x, []const []const []const char16 y)`
* `i32 slow_out_str16(^SlowVm vm, SlowR a, []const []const char16 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_str16_2(^SlowVm vm, SlowR a, []const []const []const char16 x, cstring label, cstring arg, bool say)`
* `SlowR slow_of_str32(^SlowVm vm, []const []const char32 x)`
* `SlowR slow_of_str32_2(^SlowVm vm, []const []const []const char32 x)`
* `bool slow_same_str32([]const []const char32 x, []const []const char32 y)`
* `bool slow_same_str32_2([]const []const []const char32 x, []const []const []const char32 y)`
* `i32 slow_out_str32(^SlowVm vm, SlowR a, []const []const char32 x, cstring label, cstring arg, bool say)`
* `i32 slow_out_str32_2(^SlowVm vm, SlowR a, []const []const []const char32 x, cstring label, cstring arg, bool say)`
* `SlowR slow_of_cstr(^SlowVm vm, []const cstring x)`
* `SlowR slow_of_cstr_2(^SlowVm vm, []const []const cstring x)`
* `bool slow_same_cstr([]const cstring x, []const cstring y)`
* `bool slow_same_cstr_2([]const []const cstring x, []const []const cstring y)`
* `i32 slow_out_cstr(^SlowVm vm, SlowR a, []const cstring x, cstring label, cstring arg, bool say)`
* `i32 slow_out_cstr_2(^SlowVm vm, SlowR a, []const []const cstring x, cstring label, cstring arg, bool say)`
* `ref []ref []char8 slow_ans_str(rawptr s)`
* `ref []ref []ref []char8 slow_ans_str_2(rawptr s)`
* `ref []ref []char16 slow_ans_str16(rawptr s)`
* `ref []ref []char32 slow_ans_str32(rawptr s)`
* `@const []const char8 SLOW_LOG = ""` — The build's log file, "" for none, and the program's name. Set by `dadoc`.
* `@const []const char8 SLOW_PROGRAM = ""` — The build's log file, "" for none, and the program's name. Set by `dadoc`.
* `@const []const char8 SLOW_OS = ""` — What it was built for, as the record says it.
* `@const []const char8 SLOW_ARCH = ""` — What it was built for, as the record says it.
* `type SlowSeen` — Raises at one place with one code.
* `type SlowCounts` — What one VM counts for its record.
* `void slow_log_open(^SlowVm vm)`
* `void slow_type_name(^SlowVm vm, []const char8 name)`
* `void slow_log_entered(^SlowVm vm, cstring class, cstring method)` — A call from the host begins; `slow_log_left` ends it.
* `void slow_log_left(^SlowVm vm)`
* `void slow_log_raised(^SlowVm vm, i32 d, i32 code, cstring at, bool raising, cstring here)` — A failure raised, caught or not, in the frame at depth `d`.
* `void slow_log_held(^SlowVm vm)` — The VM is about to give up what it holds.
* `void slow_log_end(^SlowVm vm)` — After the runtime gave up all it held.
* `f64 slow_pow(f64 x, f64 y)` — A NaN power of 1 or -1, or an infinite one, is NaN.
* `@symbol(noinline) f64 slow_opaque(f64 x)` — `x`, unknown to the C compiler: it folds libm of a constant by its own rounding, and writes…
* `f64 slow_exp2(f64 x)` — JavaScript's `2 ** x`.
* `f64 slow_fma(f64 x, f64 y, f64 z)` — Two roundings: the C is built with `-ffp-contract=off`.
* `f64 slow_min(f64 x, f64 y)` — A NaN goes through, and -0.0 is below 0.0.
* `f64 slow_max(f64 x, f64 y)`
* `rawptr calloc(#c.size_t n, #c.size_t size)`
* `void free(rawptr p)`
* `distinct type SlowR: u32` — The one counted type: an offset in the VM's heap, 0 is nil.
* `const i32 SLOW_DEPTH = 4000`
* `const i32 SLOW_FRAMES = 10` — Engine frames a trace holds: the location and nine callers.
* `const u32 SLOW_FIRST_CLASS = runtime.FIRST_TYPE`
* `type SlowPending`
* `type SlowVm`
* `ref []char8 slow_last` — The text of this program's last failure, as `#script_error()` reads it.
* `void rt_retain(SlowR r)`
* `void rt_release(SlowR r)`
* `void slow_retain(^SlowVm vm, SlowR r)`
* `void slow_release(^SlowVm vm, SlowR r)` — A release runs no script or Dado code: a failure's report is built after the releases on its…
* `void slow_moved(^SlowVm vm, SlowR r, u32 at)` — Lists what the field at `at` of `r` now holds, should it have come there by a move.
* `rawptr slow_body(^SlowVm vm, SlowR r)`
* `i32 slow_class(^SlowVm vm, SlowR r)`
* `void slow_no_function()` — A call of a function value whose class is none the lowering wrote: its bug, never silent.
* `bool slow_same_object(SlowR a, SlowR b)`
* `SlowR slow_new(^SlowVm vm, i32 cls, i32 size)`
* `void slow_offset(^SlowVm vm, u32 at)` — The payload offset of a reference in the next class registered.
* `void slow_type(^SlowVm vm, bool acyclic)`
* `SlowR slow_lit(^SlowVm vm, []const char8 text)`
* `void slow_literal(^SlowVm vm, []const u16 units)` — The next literal, made once.
* `SlowR slow_const(^SlowVm vm, i32 n)`
* `bool slow_str_eq(^SlowVm vm, SlowR a, SlowR b)`
* `SlowR slow_concat(^SlowVm vm, SlowR a, SlowR b)`
* `SlowR slow_concat_int(^SlowVm vm, SlowR s, i64 v)`
* `SlowR slow_int_concat(^SlowVm vm, SlowR s, i64 v)`
* `i32 slow_str_order(^SlowVm vm, SlowR a, SlowR b)` — -1, 0 or 1, by UTF-16 units.
* `SlowR slow_int_str(^SlowVm vm, i64 v)`
* `SlowR slow_float_str(^SlowVm vm, f64 f)`
* `SlowR slow_bool_str(^SlowVm vm, bool v)`
* `void slow_put_str(^SlowVm vm, SlowR s)` — A piece at a time from the stack: a long string is never held twice.
* `void slow_put_text([]const char8 text)`
* `void slow_put_int(i64 v)`
* `void slow_put_float(f64 v)`
* `void slow_put_bool(bool v)`
* `i64 slow_div(i64 a, i64 b)` — `b` is not 0.
* `i64 slow_rem(i64 a, i64 b)`
* `i64 slow_shl(i64 a, i64 n)`
* `i64 slow_shr(i64 a, i64 n)`
* `i64 slow_float_int(f64 f)`
* `void slow_site(^SlowVm vm, i32 d, cstring at)`
* `bool slow_deep(^SlowVm vm, i32 d)` — Whether a frame at depth `d` on a cycle of calls is one too many.
* `bool slow_same_name([]const char8 a, []const char8 b)`
* `void slow_say(^ref []char8 out, []const char8 text)`
* `void slow_fail(^SlowVm vm, i32 d, i32 code, []const char8 message, cstring at, bool raising, cstring here)` — Keeps a failure raised in the frame at depth `d`. `at` is the location the script gave, or…
* `type SlowError` — An `Error`'s record. `trace` is nil until it is raised, then a line a frame.
* `SlowR slow_error(^SlowVm vm, SlowR message, i64 number, SlowR location)` — `Error(message, number, location)`.
* `i32 slow_raise_error(^SlowVm vm, i32 d, SlowR err, cstring here)` — `fail e`: its trace is that of its first raise.
* `SlowR slow_caught(^SlowVm vm, i32 d)` — The failure at hand as an `Error`, the caller's to keep.
* `i32 slow_rethrow(^SlowVm vm, SlowR e)` — Sends `e` on its way again; answers its status.
* `i64 slow_err_code(^SlowVm vm, SlowR e)` — An `Error` never set reads as code 70 with no message, nowhere.
* `SlowR slow_err_message(^SlowVm vm, SlowR e)`
* `SlowR slow_err_trace(^SlowVm vm, SlowR e)` — `e.trace`: a new array of `Location`s, one a line.
* `SlowR slow_err_location(^SlowVm vm, SlowR e)`
* `void slow_err_text(^SlowVm vm, SlowR e, ^ref []char8 out)`
* `SlowR slow_err_str(^SlowVm vm, SlowR e)`
* `void slow_put_error(^SlowVm vm, SlowR e)`
* `void slow_loc_text(^SlowVm vm, SlowR at, ^ref []char8 out)`
* `SlowR slow_loc_str(^SlowVm vm, SlowR at)`
* `void slow_put_location(^SlowVm vm, SlowR at)`
* `SlowR slow_loc_file(^SlowVm vm, SlowR at)`
* `SlowR slow_loc_function(^SlowVm vm, SlowR at)`
* `i64 slow_loc_line(^SlowVm vm, SlowR at)`
* `i64 slow_loc_column(^SlowVm vm, SlowR at)`
* `i32 slow_raise_text(^SlowVm vm, i32 d, SlowR message, i32 code, cstring at, bool raising, cstring here)`
* `i32 slow_raise_code(^SlowVm vm, i32 d, i64 number, cstring at, bool raising, cstring here)`
* `i32 slow_code_of(i64 number)` — `Error(message, number, …)`: the code it keeps.
* `i32 slow_raise_assert(^SlowVm vm, i32 d, SlowR message, bool said, SlowR location, cstring here)`
* `i32 slow_fault(^SlowVm vm, i32 d, []const char8 message, bool raising, cstring here)`
* `i32 slow_overflow(^SlowVm vm, i32 d)` — Entering a cycle one call too deep: the frame asked for never exists.
* `void slow_register(^SlowVm vm)` — Written by the driver: registers the program's classes, in class-number order.
* `i32 slow_dispatch_new(^SlowVm vm, []const char8 module, ^SlowR made, ^i32 cls)` — Written by the driver: constructs the class `module` names from the pushed arguments.
* `i32 slow_dispatch_run(^SlowVm vm, SlowR self, i32 cls, []const char8 entry)` — Written by the driver: runs method `entry` of `self`, whose class is `cls`.
* `i64 slow_arg_int(^SlowVm vm, i32 i)` — The pushed argument `i`.
* `f64 slow_arg_float(^SlowVm vm, i32 i)`
* `bool slow_arg_bool(^SlowVm vm, i32 i)`
* `SlowR slow_arg_str(^SlowVm vm, i32 i)`
* `void slow_ret_int(^SlowVm vm, i64 v)`
* `void slow_ret_float(^SlowVm vm, f64 v)`
* `void slow_ret_bool(^SlowVm vm, bool v)`
* `void slow_ret_str(^SlowVm vm, SlowR s)`
* `!rawptr slow_vm_create_on_heap(const rawptr table, const rawptr bound, const rawptr channels)`
* `@const bool SLOW_COUNT = true` — Prints the live count at every VM's end, for the harness. `-D SLOW_COUNT=true`.
* `void slow_close(rawptr s)`
* `!rawptr slow_new_instance(rawptr v, cstring module, cstring class)`
* `void slow_push_int(rawptr s, i64 v)`
* `void slow_push_float(rawptr s, f64 v)`
* `void slow_push_bool(rawptr s, bool v)`
* `void slow_push_string(rawptr s, []const char8 v)`
* `!void slow_run(rawptr s, cstring entry)`
* `!i64 slow_run_int(rawptr s, cstring entry)`
* `!f64 slow_run_float(rawptr s, cstring entry)`
* `!bool slow_run_bool(rawptr s, cstring entry)`
* `!ref([]char8) slow_run_string(rawptr s, cstring entry)`
* `void slow_ended(^ref []char8 t)` — A 0 past the end, with room for it: an answered text serves as a `cstring`.
* `void slow_run_or_quit(rawptr s, cstring entry)`
* `i64 slow_run_int_or_quit(rawptr s, cstring entry)`
* `f64 slow_run_float_or_quit(rawptr s, cstring entry)`
* `bool slow_run_bool_or_quit(rawptr s, cstring entry)`
* `ref([]char8) slow_run_string_or_quit(rawptr s, cstring entry)`
* `i64 slow_run_ready(rawptr s, bool answers)`
* `[]const char8 slow_failure_text()`
* `void slow_dispatch_resume(^SlowVm vm, SlowR frame)` — Written by the driver: runs the frame of an `async` function from where it stopped.
* `SlowR slow_spawn(^SlowVm vm, SlowR frame, i32 depth)` — A task over `frame`, run to its first `await` before the caller goes on.
* `void slow_async(^SlowVm vm)` — Marks a body as an `async` one, for the counting pass.
* `void slow_await(^SlowVm vm, SlowR p)` — Where an `async` body stops until `p` settles; the split pass writes `slow_suspend` here.
* `void slow_suspend(^SlowVm vm, SlowR p)`
* `i32 slow_depth_now(^SlowVm vm)`
* `i32 slow_settled(^SlowVm vm, SlowR p)` — After an `await`: 0, or the status of the failure `p` ended with, now on its way again.
* `i64 slow_value_int(^SlowVm vm, SlowR p)`
* `f64 slow_value_float(^SlowVm vm, SlowR p)`
* `bool slow_value_bool(^SlowVm vm, SlowR p)`
* `SlowR slow_value_ref(^SlowVm vm, SlowR p)`
* `void slow_done_void(^SlowVm vm)`
* `void slow_done_int(^SlowVm vm, i64 v)`
* `void slow_done_float(^SlowVm vm, f64 v)`
* `void slow_done_bool(^SlowVm vm, bool v)`
* `void slow_done_ref(^SlowVm vm, SlowR r)`
* `void slow_reject(^SlowVm vm, i32 code)` — A failure that leaves an `async` function is its task's answer; unawaited, it says nothing.
