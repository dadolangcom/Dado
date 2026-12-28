# Views: slices and pointers
Read this before you keep a slice or pointer, or pass one around.

`[]T` (a slice), `[]const T` (read only) and `^T` (a pointer) look at storage someone else holds. They own nothing, copy nothing and free nothing. `xs[a..<b]`, `xs[:]` and `&x` make them; `p^` and `p^.x` read through one.

**What copies and what does not:**

```dado
type P:
    i32 x

i32 copies():
    [2]P ps = [P(1), P(2)]
    P one = ps[0]           // a copy
    one.x = 50              // ps unchanged
    for e in ps:
        e.x = 100           // e is a copy too
    for &e in ps:
        e.x += 10           // &e is a pointer: ps changes
    []P window = ps[:]      // a view: same storage
    window[1].x = 7
    return ps[0].x + ps[1].x    // 11 + 7
```

Arrays and records pass by value; a callee writing to them writes its own copy. Hand it `^P` or `[]T` to change yours. An array does not turn into a slice by itself: write `a[:]`.

**The rule: after anything that may grow, shrink or free a run, take the view again.**

```dado fails=ERR0803
i32 stale():
    ref []i32 xs = #make([]i32, 1)
    []i32 v = xs[:]
    #delete(xs)
    return v[0]
```

The compiler proves only some cases. Growth, or a free inside a function you call, gets the **warning** WRN0803: the program builds. A dev build traps on some such reads; `--release` does not. Read `dado warnings <dir>`.

```dado
void more(^ref []i32 xs):
    for i in 0..<1000:
        xs^ = #append(xs^, i)

i32 good():
    ref []i32 xs = #make([]i32, 1)
    defer #delete(xs)
    more(&xs)
    []i32 v = xs[:]        // taken after the growth
    return v[0]
```

**No diagnostic at all:** a view of scratch memory read after its frame closed. This builds, passes `@ownership(full)`, warns of nothing, and prints `other other`:

```dado
void silent():
    []const char8 v
    using runtime.enter_temp():
        defer runtime.close_temp()
        ref []char8 s = #format("first")
        v = s                       // v outlives the frame: wrong
    using runtime.enter_temp():
        defer runtime.close_temp()
        ref []char8 t = #format("other")
        fmt.println(v, " ", t)
```

A view of a local array does not leave its function:

```dado fails=ERR0826
[]i32 lost():
    [3]i32 a = [1, 2, 3]
    return a[0..<2]
```

A `[]T` cannot grow (`#append` wants a `ref []T`). A function that only reads takes `[]const T`: a `ref []T`, an `a[:]` and a `[]T` all pass to it.

A record read out of a map or list is a copy that **shares** its `ref` blocks. Read it; do not free or grow them.

A method that only reads its value takes `^const self`. `const self` is not a form.

```dado
type Tally:
    ref []i32 xs

    i32 count(^const self):
        return i32(#len(self.xs))
```
