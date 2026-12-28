<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# core:script/runtime

The upper layer of the script runtime: the values a lowered DadoScript program holds, with
JavaScript's rules. Strings, arrays, maps, numbers, JSON, errors and `any`, over the objects
of `heap`.

**Convention.** Every function takes the heap first. A reference argument is borrowed and a
reference answered is the caller's to release. A container keeps its own count of what is
stored in it.

**Consuming functions** (`str_append`'s first argument, `arr_push_move`, `arr_push_any_move`)
take over the caller's reference only on success. One that fails leaves it the caller's, with
the count it had, to release. `full_test.dado` fails every allocation in turn to hold them to
it, and every other function to leaving nothing behind.

Call `init` once on a new heap, and `shutdown` before `heap.destroy` to check for leaks.

## Declarations

357 declarations, 162 public.

* `const u64 ANY_UNDEFINED = 0xfff9000000000000`
* `const u64 ANY_NULL = 0xfffa000000000000`
* `const u64 ANY_FALSE = 0xfffb000000000000`
* `const u64 ANY_TRUE = 0xfffb000000000001`
* `const u32 K_UNDEFINED = 0` — What `typeof` and the runtime's own dispatch ask.
* `const u32 K_NULL = 1`
* `const u32 K_BOOL = 2`
* `const u32 K_NUMBER = 3`
* `const u32 K_STRING = 4`
* `const u32 K_ARRAY = 5`
* `const u32 K_MAP = 6`
* `const u32 K_ERROR = 7`
* `const u32 K_OBJECT = 8`
* `f64 f64_of_bits(u64 u)`
* `u64 bits_of_f64(f64 f)`
* `u64 any_number(f64 f)`
* `u64 any_bool(bool b)`
* `u64 any_ref(u32 r)` — The word takes over the caller's reference.
* `bool any_is_ref(u64 v)`
* `u32 any_kind(^heap.Heap h, u64 v)`
* `void any_retain(^heap.Heap h, u64 v)`
* `void any_release(^heap.Heap h, u64 v)`
* `!f64 any_to_number(^heap.Heap h, u64 v)` — `int(x)`, `x as number`: the value of the kind asked for, or a THROWN failure.
* `!bool any_to_bool(^heap.Heap h, u64 v)`
* `!u32 any_to_str(^heap.Heap h, u64 v)` — The string, borrowed.
* `const u32 ELEM_REF = 0`
* `const u32 ELEM_ANY = 1`
* `const u32 ELEM_INT = 2`
* `const u32 ELEM_FLOAT = 3`
* `const u32 ELEM_BOOL = 4` — 0 or 1 in a word.
* `!u32 arr_new(^heap.Heap h, u32 kind, i64 cap)` — An empty array with room for `cap` elements.
* `!u32 arr_new_refs(^heap.Heap h, u32 element, i64 cap)` — An empty array of references to objects of type `element`, which `any` can then be checked…
* `u32 arr_kind(^heap.Heap h, u32 a)`
* `u32 arr_spelt(^heap.Heap h, u32 a)`
* `void arr_spell(^heap.Heap h, u32 a, u32 k)`
* `i64 arr_len(^heap.Heap h, u32 a)`
* `!void arr_push_move(^heap.Heap h, u32 a, u32 v)` — Appends `v`, consuming the caller's reference.
* `!void arr_push_ref(^heap.Heap h, u32 a, u32 v)`
* `!u32 arr_ref(^heap.Heap h, u32 a, i64 i)` — `a[i]`, borrowed.
* `!void arr_set_ref(^heap.Heap h, u32 a, i64 i, u32 v)` — `a[i] = v`, `v` borrowed.
* `!void arr_push_int(^heap.Heap h, u32 a, i64 v)`
* `!i64 arr_int(^heap.Heap h, u32 a, i64 i)`
* `!void arr_set_int(^heap.Heap h, u32 a, i64 i, i64 v)`
* `!void arr_push_float(^heap.Heap h, u32 a, f64 v)`
* `!f64 arr_float(^heap.Heap h, u32 a, i64 i)`
* `!void arr_set_float(^heap.Heap h, u32 a, i64 i, f64 v)`
* `!void arr_push_any_move(^heap.Heap h, u32 a, u64 v)` — Appends `v`, consuming its reference if it holds one.
* `!u64 arr_any(^heap.Heap h, u32 a, i64 i)` — `a[i]`, borrowed.
* `!void arr_set_any(^heap.Heap h, u32 a, i64 i, u64 v)` — `a[i] = v`, `v` borrowed.
* `!u64 arr_boxed(^heap.Heap h, u32 a, i64 i)` — `a[i]` of any kind of array as an `any` word, borrowed. A null reference is `null`.
* `!void arr_store_boxed(^heap.Heap h, u32 a, i64 i, u64 v)` — `a[i] = v` through an `any` that holds `a`, `v` borrowed.
* `!void arr_push_boxed(^heap.Heap h, u32 a, u64 v)` — `a.push(v)` through an `any`, `v` borrowed.
* `!u64 arr_pop(^heap.Heap h, u32 a)` — Takes the last element off and hands it to the caller, reference and all, as the 8-byte word…
* `!u32 str_to_upper(^heap.Heap h, u32 s)`
* `!u32 str_to_lower(^heap.Heap h, u32 s)`
* `const i32 ERROR_CODE = 70` — The code of an error that no `fail` gave one.
* `!u32 error_new(^heap.Heap h, u32 name, u32 message)` — `new Error(message)` under `name`; both borrowed.
* `u32 error_name(^heap.Heap h, u32 e)`
* `u32 error_message(^heap.Heap h, u32 e)`
* `i32 error_code(^heap.Heap h, u32 e)`
* `u32 error_sites(^heap.Heap h, u32 e)` — How many sites the error keeps, the one that raised it first.
* `u32 error_site(^heap.Heap h, u32 e, u32 i)`
* `!void throw_value(^heap.Heap h, u64 v)` — `throw v`, borrowed: always fails, THROWN. It allocates nothing. An error that was never…
* `!void raise_fail(^heap.Heap h, i32 code, u32 message)` — `fail code, message`, the message borrowed: always fails, THROWN. The `Error` is made only…
* `!u64 catch_value(^heap.Heap h, i32 code)` — What a `catch` of failure `code` binds, the caller's to release. It cannot fail for MEMORY,…
* `void task_done(^heap.Heap h, u32 task, u64 v)` — Settles `task` with `v`, borrowed.
* `!void task_reject(^heap.Heap h, u32 task, i32 code)` — Settles `task` as rejected with what failure `code` threw.
* `!u64 task_value(^heap.Heap h, u32 task)` — What `await` of a settled task answers, borrowed; a rejected one throws it again.
* `!u64 json_parse(^heap.Heap h, u32 s)` — `JSON.parse(s)`, the caller's to release. Fails SYNTAX on anything JSON does not allow.
* `!u32 json_stringify(^heap.Heap h, u64 v)` — `JSON.stringify(v)` without a replacer or indent. `undefined` answers 0, no string.
* `const u32 KEY_STR = 0`
* `const u32 KEY_INT = 1`
* `const u32 KEY_ANY = 2` — SameValueZero, as a JavaScript `Map`: strings by their units, other references by identity,…
* `const u32 VAL_ANY = 0`
* `const u32 VAL_WORD = 1`
* `const u32 VAL_REF = 2`
* `!u32 map_new(^heap.Heap h, u32 keys, u32 vals)` — An empty map, which takes no block until its first entry.
* `!void map_reserve(^heap.Heap h, u32 m, i64 n)` — Room for `n` entries at once, for a map whose size is known.
* `u32 map_spelt(^heap.Heap h, u32 m)`
* `void map_spell(^heap.Heap h, u32 m, u32 k)`
* `i64 map_size(^heap.Heap h, u32 m)`
* `i64 map_find_str(^heap.Heap h, u32 m, u32 k)` — The entry of a key, or -1. An entry's number holds until the map is next added to.
* `i64 map_find_int(^heap.Heap h, u32 m, i64 k)` — The inline path: an indexed map whose first slot holds the key.
* `i64 map_find_any(^heap.Heap h, u32 m, u64 k)` — The entry of an `any` key, or -1.
* `u64 map_value(^heap.Heap h, u32 m, i64 e)` — The value of entry `e`, borrowed.
* `u64 map_key(^heap.Heap h, u32 m, i64 e)` — The key of entry `e`: a borrowed string, or an integer.
* `void map_put_at(^heap.Heap h, u32 m, i64 e, u64 v)` — Stores `v`, borrowed, in entry `e`.
* `!void map_set_str(^heap.Heap h, u32 m, u32 k, u64 v)` — `m[k] = v`, both borrowed.
* `!void map_set_int(^heap.Heap h, u32 m, i64 k, u64 v)`
* `!void map_set_any(^heap.Heap h, u32 m, u64 k, u64 v)`
* `bool map_delete_str(^heap.Heap h, u32 m, u32 k)` — `m.delete(k)`: whether there was such an entry.
* `bool map_delete_int(^heap.Heap h, u32 m, i64 k)`
* `bool map_delete_any(^heap.Heap h, u32 m, u64 k)`
* `void map_clear(^heap.Heap h, u32 m)` — `m.clear()`. A walk in progress goes on to what is added afterwards.
* `void map_walk_begin(^heap.Heap h, u32 m)` — A walk is bracketed by these two, so entries keep their numbers while it runs.
* `void map_walk_end(^heap.Heap h, u32 m)`
* `i64 map_next(^heap.Heap h, u32 m, i64 from)` — The next live entry at or after `from`, or -1. Entries added during a walk are reached.
* `!u32 str_from_int(^heap.Heap h, i64 v)`
* `!u32 str_from_float(^heap.Heap h, f64 f)` — `String(f)`.
* `!i64 str_to_int(^heap.Heap h, u32 s)` — DadoScript's `s.to_int()`: a sign and digits, nothing else. SYNTAX when it is not that, RANGE…
* `!f64 str_to_float(^heap.Heap h, u32 s)` — DadoScript's `s.to_float()`: digits with an optional point and exponent, or `inf`,…
* `f64 str_to_number(^heap.Heap h, u32 s)`
* `f64 str_parse_float(^heap.Heap h, u32 s)` — `parseFloat(s)`.
* `f64 str_parse_int(^heap.Heap h, u32 s, i32 radix)` — `parseInt(s, radix)`; radix 0 is 10, or 16 after `0x`. Past 2^53, a radix that is neither 10…
* `const i32 THROWN = 2` — Failure codes. MEMORY is `heap.MEMORY`.
* `const i32 RANGE = 3`
* `const i32 UNSUPPORTED = 4`
* `const i32 SYNTAX = 5`
* `const u32 T_STR = heap.FIRST_USER`
* `const u32 T_ARR = heap.FIRST_USER + 1`
* `const u32 T_MAP = heap.FIRST_USER + 2`
* `const u32 T_ERROR = heap.FIRST_USER + 3`
* `const u32 FIRST_TYPE = heap.FIRST_USER + 4` — A program numbers its own types from here.
* `!void init(^heap.Heap h)`
* `void shutdown(^heap.Heap h)` — Drops the queued tasks, releases what the runtime holds and collects every cycle. After it, `stats.live`
* `@macro rawptr memcpy(rawptr dst, rawptr src, #c.size_t n)`
* `@macro #c.int memcmp(rawptr a, rawptr b, #c.size_t n)`
* `i64 str_index_of(^heap.Heap h, u32 s, u32 t, i64 from)` — `s.indexOf(t, from)`.
* `bool str_includes(^heap.Heap h, u32 s, u32 t)`
* `i64 str_last_index_of(^heap.Heap h, u32 s, u32 t)` — `s.lastIndexOf(t)`.
* `bool str_starts_with(^heap.Heap h, u32 s, u32 t)`
* `bool str_ends_with(^heap.Heap h, u32 s, u32 t)`
* `bool str_eq(^heap.Heap h, u32 a, u32 b)`
* `i32 str_compare(^heap.Heap h, u32 a, u32 b)` — Code-unit order, as `<` and the default sort have it: -1, 0 or 1.
* `u32 str_hash(^heap.Heap h, u32 s)` — Never 0, which a string's head uses for "not computed".
* `u32 hash_units(^heap.Heap h, rawptr p, i64 n)`
* `!u32 str_show_float(^heap.Heap h, f64 f)` — `string(f)` of a float.
* `!u32 str_show(^heap.Heap h, u64 v)` — What `print` and `string(x)` write for an `any`, the caller's to release. A compiler writes…
* `!void arr_sort_int(^heap.Heap h, u32 a)` — `a.sort()` of an int array.
* `!void arr_sort_float(^heap.Heap h, u32 a)` — `a.sort()` of a float array: in number order, every NaN last.
* `!void arr_sort_by(^heap.Heap h, u32 a, u32 env, !bool(^heap.Heap, u32, u64, u64) before)` — `a.sort(less)`: `before` is the compiled comparator and `env` its closure.
* `!void arr_sort_str(^heap.Heap h, u32 a)` — `a.sort()` of a string array: code-unit order.
* `!u32 str_split(^heap.Heap h, u32 s, u32 sep)` — `s.split(sep)`.
* `!u32 str_join(^heap.Heap h, u32 a, u32 sep)` — `a.join(sep)`, the elements written as JavaScript writes them.
* `!u32 str_replace(^heap.Heap h, u32 s, u32 from, u32 to)` — `s.replace(from, to)` with a string pattern: the first occurrence.
* `!u32 str_replace_all(^heap.Heap h, u32 s, u32 from, u32 to)` — `s.replaceAll(from, to)`.
* `!u32 str_replace_literal(^heap.Heap h, u32 s, u32 from, u32 to)` — DadoScript's `replace_all`: every `from`, and `to` as it stands.
* `const i64 STR_MAX = 0x3fff0000`
* `rawptr str_units(^heap.Heap h, u32 s)` — The address of unit 0. Valid while the string is held.
* `i64 str_len(^heap.Heap h, u32 s)`
* `[]u16 str_view(^heap.Heap h, u32 s)`
* `!u16 str_unit(^heap.Heap h, u32 s, i64 i)` — `s[i]`.
* `u32 str_empty(^heap.Heap h)`
* `!u32 str_from_unit(^heap.Heap h, u16 c)` — The one-unit string.
* `!u32 str_from_units(^heap.Heap h, []const u16 units)` — A new string holding `units`, which must not lie in the heap's own memory that could move.
* `!u32 str_utf8(^heap.Heap h, []const char8 text)` — From UTF-8 text, as WHATWG's decoder reads it: each invalid or cut-short sequence is one…
* `i64 str_utf8_chunk([]const u16 u, ^i64 at, []char8 to)` — UTF-8 of `u` from unit `at^` on, as far as whole code points fit in `to`, which holds at…
* `void str_to_utf8(^heap.Heap h, u32 s, ^ref []char8 out)` — The whole of string `s` in UTF-8, after what `out` holds.
* `void str_print(^heap.Heap h, u32 s)`
* `!i64 str_code(^heap.Heap h, u32 s, i64 i)` — `s.charCodeAt(i)` for an index the program says is inside.
* `!u32 str_char_at(^heap.Heap h, u32 s, i64 i)` — `s[i]`.
* `i32 str_next_point(^heap.Heap h, u32 s, ^i64 at)` — `for c in s`: the code point at `at^`, which moves past it, or -1 at the end.
* `i64 str_count(^heap.Heap h, u32 s)` — The number of code points.
* `!i64 str_code_point_at(^heap.Heap h, u32 s, i64 i)` — The code point at unit `i`: a pair's when `i` is its first, else the unit's own.
* `!u32 str_concat(^heap.Heap h, u32 a, u32 b)` — `a + b`, both borrowed.
* `!u32 str_append(^heap.Heap h, u32 a, u32 b)` — `a += b`: consumes `a`, borrows `b`, and writes into `a` when this is its one reference. A…
* `!u32 str_window(^heap.Heap h, u32 s, i64 lo, i64 hi)` — DadoScript's `s[lo..<hi]`: both ends inside the string and in order, else RANGE.
* `!u32 str_slice(^heap.Heap h, u32 s, i64 lo, i64 hi)` — `s.slice(lo, hi)`: a negative index counts from the end.
* `!u32 str_substring(^heap.Heap h, u32 s, i64 lo, i64 hi)` — `s.substring(lo, hi)`: negatives are 0 and the ends are swapped into order.
* `!u32 str_trim(^heap.Heap h, u32 s)`
* `!u32 str_repeat(^heap.Heap h, u32 s, i64 count)`
* `!u32 str_pad(^heap.Heap h, u32 s, i64 width, u32 fill, bool end)` — `s.padStart(width, fill)`, or `padEnd` with `end`.
