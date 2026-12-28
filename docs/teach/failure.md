# Failure
Read this before you write a function that can fail, or call one.

No exceptions, no result type. `!T` marks a function that answers a `T` or fails with a code, an integer that is never 0.

```dado
!i32 half(i32 n):
    if n % 2 != 0:
        fail 3
    return n / 2

!i32 quarter(i32 n):
    try i32 h = half(n)        // no else: pass the failure on
    return half(h)

i32 handle():
    try i32 q = quarter(6) else code:
        return code            // here, 3
    return q
```

Rules the messages will hold you to: a failing call needs `try` (or `return f()` from a failable function); when `try` declares a name, the `else` must leave (`return`, `fail`, `break`, `continue`, `quit`).

To carry on with a fallback, declare first:

```dado
!i32 parse_it():
    fail 1

i32 fallback():
    i32 v = 0
    try v = parse_it() else:
        v = 7
    return v
```

**Name your codes** with an enum. `E!T` says which; `fail E.Member`:

```dado
enum Bad:
    Odd = 1
    Small

Bad!i32 half(i32 n):
    if n % 2 != 0:
        fail Bad.Odd
    return n / 2

i32 pick():
    try i32 q = half(3) else e:
        switch e:
            case Bad.Odd:
                return 1
            case Bad.Small:
                return 2
            else:
                return 3
    return q
```

A `switch` over an enum names every member and still writes `else:`.

**Cleanup.** `defer` runs at the end of its scope, last written first, on every way out, failures included. Inside a loop it runs each pass.

`#assert(cond, "why")` is for bugs, not for failures, and a build may strip it: put no needed call inside it. `quit n` ends the program.
