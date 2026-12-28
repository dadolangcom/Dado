# Tuples: records, arrays, multiple returns
Read this before you declare a `type` or return more than one value.

Records, arrays, argument lists and multiple returns are one thing: a tuple. A `type` names its slots. An array `[N]T` is a tuple whose slots share a type.

**Names are not identity.** Two types with the same slot types are one type:

```dado
type Pos:
    i32 x
    i32 y
type Size:
    i32 w
    i32 h

i32 area(Size s):
    return s.w * s.h

i32 mixed():
    Pos p = Pos(2, 3)
    return area(p)         // accepted: a Pos is a Size
```

`distinct type` makes them differ:

```dado fails=ERR0504
type Pos:
    i32 x
    i32 y
distinct type Size: (i32 w, i32 h)

i32 area(Size s):
    return s.w * s.h

i32 mixed():
    return area(Pos(2, 3))
```

**Building:** `Pos(1, 2)`, `Pos(x: 1, y: 2)`, or `(1, 2)` where a `Pos` is wanted.

**Several results bind by position**, not by the names in the signature. Writing `(i32 hi, i32 lo) = span()` here swaps them silently:

```dado
(i32 lo, i32 hi) span():
    return (1, 2)

i32 width():
    (i32 lo, i32 hi) = span()
    auto s = span()          // keeps the slot names
    return hi - lo + s.hi - s.lo
```

`_` drops a slot: `(i32 lo, _) = span()`. The count must match (ERR0503). The parentheses matter: `(a, b) = f()`.

**Slots of one type make an array.** `(i32, i32)` is `[2]i32`: it is indexed `t[0]`, has no `t.0`, and prints as `[1, 2]`. Operators work slot by slot: `a * a + b` on two `(f32 x, f32 y)` values.

**A map read is a tuple too**, `(value, found)`:

```dado
i32 lookup():
    {i32: i32} m = {}
    defer #delete(m)
    m[1] = 5
    i32 a = 0
    try a = m[1] else:       // runs when the key is missing
        a = -1
    (i32 b, bool found) = m[2]
    m[3] += 1                // a missing key starts at zero
    if !found && 3 in m:
        return a + b
    return 0
```
