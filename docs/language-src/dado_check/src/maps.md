//@ types/views 33
//@ ### Bytes and text are views of each other
//@
//@ A `[]char8`, a `[]const char8` and a `[]u8` are the same two words —
//@ a pointer to 8-bit units and a count — and a conversion between them is
//@ a **view**: the same bytes under the other type, no copy, nothing read.
//@ A window is reached through its name, since `[]char8(b)` written in
//@ place reads as a function type: `Chars(b)` for `type Chars: []char8`,
//@ `Bytes(s)` for `type Bytes: []u8`, either way. `const` elements are
//@ kept and never dropped, so a `[]const u8` becomes a `[]const char8`, and
//@ a `[]char8` from it is refused (`ERR0504`). A `ref []u8` converts
//@ through the window it lends and still owns its block, and the result is
//@ a view of that block like any other: read after the block moves or is
//@ freed, it is warned of (`WRN0803`), and of storage on the frame it does
//@ not outlive the frame (`ERR0826`).
//@
//@ ```dado
//@ package doc_sample
//@
//@ type Chars: []char8
//@ type Text: []const char8
//@
//@ public []const char8 as_text([]u8 b):
//@     return Text(b)
//@
//@ public []char8 as_chars([]u8 b):
//@     return Chars(b)
//@ ```
//@
//@ **A view conversion never checks that the bytes are UTF-8**: it is
//@ O(1) and never fails, so it cannot read them. A `char8` run is UTF-8 by
//@ convention, and nothing relies on it for safety: `#len` counts bytes,
//@ `for` walks units, `==` and a map key compare bytes, and printing
//@ writes them as they are. `core:chars`' decoders answer U+FFFD for a
//@ malformed sequence and move on. Bytes from outside the program that
//@ must be text are asked first, with `chars.valid(s)`.
//@
//@ **A `cstring` is C's string: a pointer and a terminator, no length.**
//@ A string literal becomes one where one is wanted, NUL-terminated in
//@ read-only storage with nothing copied, and then it holds no NUL: C reads
//@ a `cstring` to its first NUL, so `cstring s = "a\0b"` would hand C `"a"`
//@ and lose the rest, and it is refused (`ERR0540`). A `const` or
//@ `@const` whose value is a string literal is that literal there.
//@
//@ **An owned `ref []char8` passes where a `cstring` is wanted**, and
//@ nothing is copied or allocated: the program checks that the unit just
//@ past the run's length, read inside its allocation, is 0, and passes the
//@ run's own pointer. Where it is not, the program stops, naming
//@ `strings.terminated` and `strings.clone_to_cstring`; a dev or sanitized
//@ build also stops at a NUL inside the run, the run-time half of
//@ `ERR0540`. `#format` and the text `core:strings` makes end in that 0;
//@ the memory verbs add no NUL for C: `#append`, `#resize` and
//@ `#copy_into` neither write it nor keep it, and `#truncate` zeroes the
//@ units it drops because that is what it does to them, not for C. `#cap`
//@ reports the truth.
//@ `strings.terminated(&r)` puts the 0 back, growing the run when it has
//@ no room, and `strings.clone_to_cstring(s)` copies a view into such a
//@ run, failing when the text holds a NUL.
//@
//@ **A view, a fixed array, a pointer and a run of `char16` or `char32`
//@ are refused where a `cstring` is wanted** (`ERR0504`), because nothing
//@ says a 0 follows their last unit. `cstring(p)` over a `rawptr` or a
//@ `^char8` is the written, unchecked claim that one does; no conversion
//@ makes a `cstring` of a run. A wide run is transcoded with
//@ `strings.to_utf8` first. **A `cstring` becomes text through
//@ `strings.from_cstring(c)`**, a view of C's bytes up to the NUL, or
//@ `strings.clone_from_cstring(c)`, a copy; no conversion makes text of
//@ one. On the C side of an `export` or an emitted header, a run of text
//@ is a pointer and a length, `{ void *ptr; int64_t len; }`, as every slice is.
//@
//@ **`==` and `!=` on a `cstring` compare addresses, not text.** A
//@ `cstring` is C's `char *`, and the two operators ask what C's do:
//@ whether both sides are one pointer, or `nil`. Two `cstring`s spelling
//@ the same text in different buffers are not `==`, and whether two equal
//@ literals share an address is the C compiler's choice. To compare the
//@ text, read both first with `strings.from_cstring`. A `cstring` has no order
//@ (`<` is `ERR0607`), and it is not compared with a run or a `rawptr`
//@ (`ERR0504`).
