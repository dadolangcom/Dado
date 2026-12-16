//@ types/views 31
//@ ### Text is a run of code units
//@
//@ Dado has no string type of its own. Text is a run of `char8`, `char16`
//@ or `char32` code units: a view, `[]char8` or `[]const char8` (and the
//@ same at each width); owned, `ref []char8`; fixed, `[N]char8`. Whether a
//@ value is text is decided by its element type alone, `const` or not: a
//@ run of `charN` prints, formats and serializes as text, and
//@ `#is_text(T)` asks it (`#is_string` still answers, and is deprecated).
//@ `#len` counts units and `for c in s` walks units, as over any run.
//@ Code points are the library's: `core:chars` is the one decoder, at
//@ every width, and reads ill-formed text as `TextDecoder` does, one
//@ U+FFFD for each maximal subpart and an unpaired surrogate as U+FFFD;
//@ `strings.next(&it, &c)` and `strings.codepoints_of(s)` walk and
//@ collect code points as `char32` from a run of any width, and
//@ `strings.to_utf8`, `strings.to_utf16` and `strings.to_utf32` convert between widths.
//@
//@ **A string literal takes its type from where it is placed**, and the
//@ compiler encodes it at that width when the program is compiled. Placed
//@ in a `[]const charN` it is a view of read-only storage, and nothing is
//@ copied. Placed in a writable `[]charN` it is copied into the frame each
//@ time the statement runs, as C's `char s[] = "abc"` is, so a write
//@ through one run of a loop is not seen by the next; the view does not
//@ outlive the frame (`ERR0826`). It also fills a `[N]charN` of exactly
//@ `N` units at that width, and becomes a `cstring` (below). With nothing to take a type from, it is a
//@ `[]const char8`. A character literal its type cannot hold is refused
//@ (`ERR0510`; `char8(…)` wraps on purpose), and so is an escape that
//@ leaves no code point at a wide width (`ERR0541`); at `char8`, `"\xff"`
//@ is one byte. The escapes are `\n`, `\r`, `\t`, `\f`, `\0`, `\\`, `\"`
//@ and `\'`, `\xHH` for one byte of the UTF-8 text, and `\u{H…}` for a
//@ code point by one to six hex digits, encoded at the literal's width: `"\u{1F600}"` is four
//@ `char8`, two `char16` or one `char32`. Any other is `ERR0107`.
//@
//@ **There is no string8, string16 or string32.** A program that
//@ names one is refused (`ERR0401`) with the run to write instead,
//@ `[]const char8`, `[]const char16` or `[]const char32`; `dado fix
//@ strings` rewrites a package's types to them.
//@
//@ **Runs compare and key by their elements.** `==` and `!=` compare unit
//@ by unit, and `<`, `<=`, `>` and `>=` order two runs lexicographically
//@ wherever the element type is ordered: code-point order at `char8` and
//@ `char32`, unit order at `char16`. A `[]T` beside a `[]const T` compares
//@ as the `[]const T` it lends, and so does owned text: a `ref []charN`
//@ beside a view, a literal or another `ref []charN` of its width compares
//@ by contents, with no copy. A `ref []T` of any other element type
//@ compares by contents under `==` and `!=` too, beside another `ref []T`
//@ or a view of the same element type; it has no order, so `<`, `<=`, `>`
//@ and `>=` are refused. Text of two widths does not compare
//@ (`ERR0504`); convert one first. A `[]const T` is a map key when `T`
//@ is one: the map copies each new key into its own allocator, and a lookup
//@ copies nothing; a writable `[]T` key is refused, with the read-only
//@ type as the repair. `const` in front of an element type is on that
//@ element, so `[]const []const char8` is a read-only window of read-only
//@ text; only a `const []T` standing alone is refused.
//@
//@ **A nil `ref` prints as `nil`.** Printing or `#format` writes a
//@ `ref []char8` that holds no block as the three letters `nil`, so "no
//@ allocation" reads apart from "an allocation of nothing"; the window it
//@ lends prints empty. Format the window (`[]const char8 v = r`) where an
//@ empty run should print as nothing.
//@
//@ ```dado
//@ package doc_sample
//@
//@ public bool before([]const char8 a, []const char8 b):
//@     return a < b
//@
//@ public i64 wide_units():
//@     []const char16 w = "hé"
//@     return #len(w)
//@
//@ public char8 first_of_copy():
//@     []char8 k = "loop"
//@     k[0] = 'L'
//@     return k[0]
//@ ```
