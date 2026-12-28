# Dado, for agents

A package is a directory; blocks indent under `:`, a declaration leads with its type, builtins start with `#`.

**In every package you create, write `@ownership(full)` above `package`.** Leave existing ones unless asked.

## Three dialects

One program mixes them, a file at a time: scripts and shaders call Dado, Dado hosts and loads them.

| File | Reach for it when | Not for |
|---|---|---|
| `.dado` Dado | libraries, bindings, data layout, hot loops, managing memory | |
| `.dados` DadoScript | behaviour and glue: game rules, entities with methods, tool, UI and page logic; no memory to manage | hot loops over large data, controlling allocation |
| `.dadogl` DadoGL | anything per vertex or pixel, INSTEAD OF GLSL text: checked, uniforms declared once, shared CPU functions | experimental: `--experimental-shader` |

About to write GLSL in a string? `.dadogl`. About to build a tree of `ref` objects for game logic? `.dados`. A script still needs a `.dado` with `main` to host it.

```dados
class Door

int hp = 3

void hit():
    hp -= 1
```

```dadogl
package main

[4,4]f32 mvp    // raylib sets it
[4]f32 tint     // Dado sets it
type In: ([3]f32 vertexPosition)
type Out: (@position [4]f32 pos)
@vertex []In corners

Out vertex(In c):
    return Out(#clip_from_gl(mvp * (c.vertexPosition ++ 1.0)))

[4]f32 fragment(Out o):
    return tint
```

## Work in large steps

1. Read the lessons you need in ONE command: `for t in dadogl memory; do dado agent $t; done`.
2. Write the whole package, every file and feature, before compiling.
3. `dado build <dir> -o <dir>/app` (plus `--experimental-shader` for shaders). It checks first, errors and lints together.
4. Fix that whole round (`help:` is the repair, `dado explain <CODE>` the rule), then build again. If it counts warnings, `dado warnings <dir>`. `build` skips test files; `dado test <dir>` checks them.

## Allocation: say when the data dies, then choose

Mistakes here often pass every check. Ask: does memory stay level if this runs 10,000 times?

- Temporaries inside a function: a scratch frame.
- A loop that turns (frame, request, many files): one arena, reset each turn.
- Otherwise (data that lives on its own): plain allocation, one owner, one `#delete`. A loop's temporaries are scratch, not hand-deleted. Not in a loop? Perhaps no arena.

```dado
ref []char8 shout([]const char8 s):
    using runtime.enter_temp():
        defer runtime.close_temp()
        ref []char8 up = strings.to_upper(s)
        // Poor: #format(up, "!") dies with the frame. Compiles.
        return #format(up, "!", #return)

void serve(i32 turns):
    arena.Arena a = arena.over(#default)
    defer arena.destroy(&a)
    for i in 0..<turns:
        arena.reset(&a)    // poor: no reset, it only grows
        using arena.allocator(&a):
            ref []char8 line = #format("turn ", i)
            fmt.println(line)
```

- Never pass an allocator as a parameter: `f(n) using x`, not `f(n, x)`. Write none inside `f`.
- A result for the caller takes `#return`, or is made outside the frame.
- Temporaries must not land in a long-lived arena just because it is the current one.
- Hot loop: allocate nothing. Keep a buffer and `#truncate(xs, 0)` it.
- Size is a constant: `#make([]f32, 16, #stack)`.
- `#copy` to quieten a finding is nearly always wrong.

## Views, tuples, text, ownership

- **View** (`[]T`, `^T`): owns nothing. After anything that may grow or free the run, take it again. `[]i32 v = xs[:]`, grow `xs`, read `v`: stale, ERR0803, often only warning WRN0803.
- **Tuple**: a `type` is a tuple with named slots, and names are not identity: `type Pos:` and `type Size:`, two `i32` each, are ONE type (`distinct type` separates). `(a, b) = f()` binds by position.
- **Text**: `[]const char8` views bytes, `ref []char8` owns them; `#len("é")` is 2. No `string`, no `+`: `#format(a, b)` makes new text.
- **Ownership** (under `@ownership(full)`): close each `ref` and map on every way out (`defer #delete(x)`). Passing a `ref` by value gives it away, and a later use is LNT0832; a function that only reads takes `[]const T`, `const {K: V}`.

## Guesses that fail

| Not | Dado |
|---|---|
| `fn`, `func`, `def`, `let`, `var`, `:=` | `i32 f(i32 a):`, `i32 x = 1` |
| `struct P {..}`, `P{1, 2}` | `type P:` + indented `i32 x`; `P(1, 2)` |
| `void P.f()` outside `P` | inside `type P:`: `void f(^self):`, `^const self` |
| naming `view`, `type`, `in` | keywords everywhere |
| `while`, `elif`, `and`, `not`, `i++` | `for c:`, `else if`, `&&`, `!`, `i += 1` |
| `a ^ b` (xor), `ok &= b`, `0..n` | `a ~ b`, `ok = b && ok`, `0..<n` |
| `null`, `*p`, `p->x` | `nil`, `p^`, `p^.x` |
| `map[K]V`, `m.delete(k)` | `{K: V} m = {}`, `#delete(m, k)` |
| exceptions, `Result` | `!i32 f():`, `fail 1`, `try i32 x = f() else code:` |
| an empty block | `pass` |
| `x = m[k]` | a `(value, found)` pair: `try i32 x = m[k] else:` |
| `println("%d", n)` | `import "core:fmt"`, `fmt.println("n=", n)` |
| `i32 n = big_i64`, `i * 1.5` | `i32(big)`, `f64(i) * 1.5` |

## A whole program

```dado
@ownership(full)
package main

import "core:fmt"

type Bag:
    ref []i32 items

!i64 total([]const i32 xs):
    if #len(xs) == 0:
        fail 1
    i64 n = 0
    for x in xs:
        n += x
    return n

i32 main():
    Bag b
    defer #delete(b.items)
    b.items = #append(b.items, 7)
    try i64 n = total(b.items) else code:
        fmt.println("failed: ", code)
        return 1
    fmt.println(n)
    return 0
```

## Lessons: `dado agent <topic>`

`memory` · `ownership` · `views` (slices) · `tuples` · `strings` · `failure` (`try`) · `packages` (tests) · `c` · `scripts` · `web` · `driver` · `dadogl` (raylib) · `dadogl-sokol`

## Ask the toolchain

`dado doc packages` (libraries), `dado api core:strings` (signatures), `dado doc reference` (builtins), `dado search "words"`, `dado explain ERR0504`, `dado where` (libraries are under its `collections`). No random package: `raylib.GetRandomValue`, or a xorshift.
