# Scripts
Read this before you write a `.dados` file or a `class`.

Reach for this when the code is behaviour or glue: game rules, entities with state and methods, tool, UI and page logic. Stay in Dado for hot loops over large data (one array loop ran hundreds of times slower as script) and wherever you must control allocation.

DadoScript is Dado without memory management: no `ref`, `^`, `&`, `#` words, widths or `!`. Numbers are `int` and `float`, text is `string` and joins with `+`. A `.dados` file is one class; `class Name:` also works inside a `.dado` file.

## A whole program

Two files in one directory, run with `dado run <dir>`. `.dados` files alone are refused: a Dado `main` hosts them.

`Hero.dados`:

```dados hosted
class Hero

string name = ""

void init(string who):
    name = who

int total(int n):
    int sum = 0
    for x in squares(n):
        sum += x
    return sum

string greet():
    return "hi " + name

int ready():
    println("ready: ", name)
    return 0
```

`main.dado`:

```dado run
import "core:script"

ref []int squares(int n):
    ref []int out = #make([]int, n)
    for i in 0..<n:
        out[i] = i * i
    return out

!void host():
    try VM vm = #script_vm()
    defer #delete(vm)
    try Hero h = #script_new(vm, Hero, "Ada")
    defer #delete(h)
    try i64 sum = h.total(4)
    try ref []char8 hi = h.greet()
    defer #delete(hi)
    fmt.println("sum ", sum, " / ", hi)
    i64 status = #script_run(h)
    if status != 0:
        fail 1

i32 main():
    try host() else:
        return 1
    return 0
```

It prints `sum 14 / hi Ada`, then `ready: Ada`.

- `init` takes the constructor's arguments. `#script_run` calls `ready` and answers its status. It never fails: `try #script_run(h)` compiles, drops a failure and exits 0.

## What crosses

A script calls a Dado function of its package by name, or `geo.area(2, 3)` after `import "./geo"`.

- **Crosses:** numbers, `bool`, `string`, `type` tuples, `[]int`. A `ref []T` answered to a script is copied and freed, so answer `#copy` of a block you keep. A string back in Dado is a `ref []char8` you delete.
- **Refused (ERR1206):** generic functions, including `strings.trim` and `to_upper` (use `s.trim()`, `s.to_upper()`); `^T` and `ref []T` parameters; a list of `ref` strings; `E!T` results such as `fs.read_file` (wrap in a `!T` function).

## Mistakes you will make

- `a.append(x)`, not `push`. Length is `a.len()`, not `len(a)` or `a.length`.
- `"n=" + string(5)`: a number does not join by itself.
- Fields are `hp` or `self.hp`, not `this.hp`.
- `m[k] += 1` on a missing key fails at run time (Dado starts at zero). Set it first.
- A map **field** in a class, hosted under `@ownership(full)`, reports a false LNT0832 in Dado. Arrays are fine; so is a map local to a method.

`example/dados_hello` is a full tour.
