# C beside Dado
Read this before you write `foreign` or add a `.c` file.

Declare what you call, under the header that declares it:

```dado
foreign "math.h" link "-lm":
    f64 sqrt(f64 x)

i32 root():
    return i32(sqrt(f64(16)))
```

**Text to C** is an owned run with a 0 after its length, or a literal. A view is refused. `#format` makes such a run; so does `strings.clone_to_cstring(s)`; after `#append`, call `strings.terminated(&r)`.

```dado
foreign "stdio.h":
    i32 puts(cstring s)

void say(i32 n):
    _ = puts("a literal")
    ref []char8 s = #format("made ", n)
    defer #delete(s)
    _ = puts(s)
```

A C `bool` is `#c.bool`, not `bool`: convert with `bool(x)` and `#c.bool(true)`.

Traps the compiler does not catch for you:

- A header is included in **every** generated file. One that defines functions fails to link; for a single-header library write `define "X_IMPLEMENTATION"` on the block.
- Every `.c` file in the package directory is compiled and linked, named or not.
- Relative `-L` and `-I` paths are read from the package that wrote them.
- `dado check` skips `when #OS` arms for other systems. Name one: `DADO_TARGET=aarch64-apple-darwin dado check <dir>`.
- What C keeps or frees, the ownership check cannot see.
