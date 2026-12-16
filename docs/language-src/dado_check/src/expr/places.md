//@ types/tuples 11
//@ **A written `[1]T` is an array of one, and does not collapse.** A type
//@ spelled `[1]u32` is one `u32` slot held as an array, so it is
//@ subscripted `one[0]`, windowed `one[:]`, walked and passed where a
//@ `[1]u32` is wanted, as `[2]u32` is, and it is not a `u32`: a `u32` is
//@ not a `[1]u32`, nor the reverse. It is so for every `T`, so `[1][]const char8
//@ s` is an array holding one string. The one-slot collapse stays for what
//@ is *made* a one-slot tuple: a declaration of one position, a literal of
//@ one element — `["a"]` is the string — and a name whose type is inferred
//@ from either, which are still their element.
//@
//@ ```dado
//@ package doc_sample
//@
//@ private i64 count([]const u32 xs):
//@     return #len(xs)
//@
//@ public i64 counted():
//@     [1]u32 one
//@     return count(one[:])
//@ ```
