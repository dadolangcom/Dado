//@ types/views 32
//@ ### Arrays and slices: a read-only window is `[]const T`
//@
//@ A window nothing is written through is `[]const T`, the word on its
//@ elements. It reads, indexes, walks with `for`, measures with `#len`
//@ and cuts sub-windows as a `[]T` does, and an element write through
//@ it is `ERR0606`. A `[]T`, a fixed array's `a[:]`, a `ref []T` and a
//@ run written in place (`[a, 2, 3]`) all stand where one is wanted,
//@ so a function that only reads asks for `[]const T` and every caller
//@ reaches it; the other direction, handing one to a `[]T` that could
//@ write, is refused (`ERR0504`). A window over a `const` array is one.
//@
//@ **Const is a property of the access path.** A window taken over a place
//@ reached through a `const` value or a `^const` pointer is a `[]const T`
//@ whatever the slot was declared as: `r^.bones[:]` of a `^const Rig` is
//@ one, and so is the window of a `[]T` slot or a `ref []T` slot read
//@ the same way, where through a `^Rig` each is a `[]T`. A type that
//@ receives it is spelled `[]const T` too, a parameter, a declared local, a
//@ slot of a tuple that is returned; a `[]T` there is refused (`ERR0504`,
//@ and `ERR0701` for a tuple's slot). The slot read as a value, `r^.win`
//@ unsliced, is not a window of the path and keeps its declared type, and a
//@ write through the path, `r^.bones[0] = 1`, is `ERR0606`. To write, take
//@ the record by `^T`; to read, ask for `[]const T`.
//@
//@ ```dado
//@ package doc_sample
//@
//@ public type Rig:
//@     [4]i32 bones
//@     ref []i32 dyn
//@     i32 n
//@
//@ private i32 total([]const i32 xs):
//@     i32 sum = 0
//@     for x in xs:
//@         sum += x
//@     return sum
//@
//@ // Through a `^const Rig` both windows are `[]const i32`, so the
//@ // reader that asks for one takes them.
//@ public (i32, []const i32) read(^const Rig r):
//@     return (total(r^.bones[:]) + total(r^.dyn[:]), r^.bones[:])
//@ ```
//@
//@ **The word is a promise about the place, never part of a value read
//@ from it.** An element of a `[]const u32` indexes, `f64(x)` of a
//@ `const f32` widens, and a `$T` bound from one binds the type under
//@ the word, so `T` is `u32`. A template that only reads writes
//@ `[]const $T`, as `core:slices`' readers do; one written `[]$T` may
//@ write, so a read-only window does not reach it. `#copy` of one is a
//@ new block nobody else holds, a `ref []T` its caller writes, unless
//@ the position names `ref []const T`.
//@
//@ ```dado
//@ package doc_sample
//@
//@ private i64 total([]const i32 xs):
//@     i64 sum = 0
//@     for x in xs:
//@         sum += i64(x)
//@     return sum
//@
//@ public i64 counted():
//@     [3]i32 store = [1, 2, 3]
//@     []const i32 ro = store[:]
//@     return total(ro) + total(store[1..<3]) + total([4, 5])
//@ ```
//@
//@ **`const []T` is not a type** (`ERR0401`, naming `[]const T`). In
//@ front of the brackets the word would sit on the window's two-word
//@ header, which promises its elements nothing, so it would read as
//@ the promise it is not; `[]const T` is the one spelling.
