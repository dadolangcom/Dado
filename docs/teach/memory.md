# Memory: allocators, `using`, frames, arenas
Read this before you write `#make`, `#format`, `#append` or `strings.*`.

Allocation takes from the **current allocator** (`#default`): C's heap, unless a `using` above you says otherwise, however far up. Most functions name no allocator. The caller chooses:

```dado
ref []i32 squares(i32 n):
    ref []i32 xs = #make([]i32, n)    // the caller's allocator
    for i in 0..<n:
        xs[i] = i * i
    return xs

void caller():
    arena.Arena a = arena.over(#default)
    defer arena.destroy(&a)
    // not squares(4, a): no allocator parameters
    ref []i32 xs = squares(4) using arena.allocator(&a)
    fmt.println(xs[3])
```

`using` takes a suite (`using x:`) or follows one statement. `#delete`, `#append` and `#resize` take no allocator: a `ref` remembers its own.

## Name the moment the data dies, then choose

| It dies | Use |
|---|---|
| before this function returns | `runtime.enter_temp()` + `defer runtime.close_temp()` |
| when a loop turns | one arena, `arena.reset` each turn |
| on its own | plain allocation, one `#delete` |
| with the block, size constant | `#make([]T, N, #stack)` |
| when the program ends | plain allocation, or a long-lived arena holding ONLY such data |

An arena is right when you can point at the line that resets it and that line runs again and again. An arena over the whole run frees nothing. The trap: temporaries landing in it because it was current. Open a scratch frame inside.

```dado
import "core:runtime"    // enter_temp, close_temp

// poor: each line stays until the program ends
void log_all(i32 n):
    arena.Arena keep = arena.over(#default)
    defer arena.destroy(&keep)
    using arena.allocator(&keep):
        for i in 0..<n:
            ref []char8 line = #format("a line of ordinary length, number ", i)
            fmt.println(line)

// good: each line dies with its turn
void log_each(i32 n):
    for i in 0..<n:
        using runtime.enter_temp():
            defer runtime.close_temp()
            ref []char8 line = #format("a line of ordinary length, number ", i)
            fmt.println(line)
```

Live bytes in the arena after `log_all`'s loop: 983,264 at 10,000 turns, 8,323,464 at 100,000. With `arena.reset` each turn: 65,592 at both.

## Poor and good, measured

Real allocations counted by `core:mem/track` (allocations + resizes):

| Work | Poor | Good |
|---|---|---|
| 100 temporary strings | `#format`, `#delete` each: 100 | scratch frame each: 2, once |
| a list of 100 names, dropped together | each on the heap: 101 + 8 | one arena: 2 |
| 60 frames building 100 items | new list per frame: 60 + 480 | one list, `#truncate(xs, 0)`: 1 + 8 |
| 16 floats used locally | `#make`: 1 | `#stack`: 0 |

## Getting a result out of a frame

Everything made inside a frame dies when it closes, **your result too**. This compiles, passes the ownership check, and answers garbage:

```dado
ref []char8 poor(i32 n):
    using runtime.enter_temp():
        defer runtime.close_temp()
        return #format("n", n)

ref []char8 good(i32 n):
    using runtime.enter_temp():
        defer runtime.close_temp()
        return #format("n", n, #return)    // the allocator you were called with
```

Or make the result before the frame opens and only fill it inside. Growing a caller's list inside a frame has the same trap when the caller is itself in scratch: grow it outside.

`#heap` names C's heap, for what must outlive every arena of the caller. Say so in the function's comment.

## Smells

- `#copy` added to quieten a finding: you wanted a view, or a longer-lived allocator.
- An allocator in a parameter list.
- `using` around a whole program.

## The one exception to "arenas need a loop"

A big tree built once and dropped whole (a parsed document): one arena, one `arena.destroy`. Keep its temporaries in scratch.

```dado
i32 once():
    arena.Arena tree = arena.over(#default)
    defer arena.destroy(&tree)
    using arena.allocator(&tree):
        ref []i32 nodes = #make([]i32, 1000)
        nodes[0] = 1
    return 0
```

Signatures: `dado api core:runtime`, `dado api core:mem/arena`.
