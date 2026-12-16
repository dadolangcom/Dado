# Dado, for agents

Dado is a systems language that transpiles to portable C11. A program is a directory of `.dado`
files (a package); `dado` builds it with a C compiler (the pinned `zig cc` by default) into a
native program, or into WebAssembly for a page. Blocks are indented under a `:`, a declaration
leads with its type, and every builtin is spelled with a `#`. Memory is explicit: values live
on the stack unless an allocator made them, and a failure is a code, never an exception.

This file is the whole primer, and it is short because the compiler's diagnostics carry the
rest: each one names the rule that was broken and what to write instead.

## The loop

1. Write or edit code.
2. Run `dado check <package>` (it type-checks without building; seconds, not minutes).
3. Read the first diagnostic. Its `help:` line is the repair. `dado explain <CODE>` gives the rule
   behind it and an example.
4. Fix it and go back to 2. Then `dado run <package>` or `dado test <package>`.

Fix the first diagnostic first: later ones are often the same mistake seen again.

Warnings are counted, not printed: `check`, `build`, `run` and `test` end with one line such as
`12 warnings not shown (WRN0803 12): dado warnings lists them`. A warning never stops a build. Run
`dado warnings <package>` to read each one, with its place and its `help:`.

Errors are capped at 12: the first twelve are printed in full, in the order they were found, then
one line such as `40 more errors not shown (ERR0829 31, ERR0504 9): --log=FILE writes them all`.
Add `--log FILE` to any of these verbs to write every diagnostic, errors and warnings, in full to
FILE; the terminal stays the same.

## Where you will guess wrong

Dado looks like several languages and is none of them. These are the guesses that fail first,
with the diagnostic you will see:

| You might write | Dado takes | You will see |
|---|---|---|
| `fn add(a: i32) -> i32 {` or `func`, `def` | `i32 add(i32 a):` and an indented body | ERR0201 `expected ':'` |
| `let x = 1`, `var x`, `x := 1` | `i32 x = 1` (`auto x = f()` takes a call's type) | ERR0401 / ERR0201 |
| `struct P { x: i32 }` | `type P:` with one `i32 x` per indented line | ERR0201 |
| `P{3, 4}`, `P(x = 3, y = 4)` | `P(3, 4)` or `P(x: 3, y: 4)`: one value per slot (or `(3, 4)` where a `P` is wanted) | ERR0201, ERR0604 |
| `len(xs)`, `xs = append(xs, v)`, `make(...)` | `#len(xs)`, `xs = #append(xs, v)`, `#make([]T, n)` | ERR0805 / ERR0405 |
| `_ = #append(xs, v)`, `if !#append(xs, v):` (Dado before rc.9) | `xs = #append(xs, v)`: growth answers the run's handle, and stops the program when memory runs out | ERR0829, ERR0504 |
| `println("hi")` with no import | `import "core:fmt"` then `fmt.println("hi")` | ERR0405 |
| `fmt.println("n=%d", n)` | `fmt.println("n=", n)`: arguments are printed in order, there are no format verbs | (it prints `n=%d3`) |
| `if n:`, `if p:` | `if n != 0:`, `if p != nil:`; a condition is a `bool` | ERR0702 |
| `while c:` | `for c:` (and `for i in 0..<n:`, `for x in xs:`) | ERR0201 |
| `elif` | `else if` | ERR0201 |
| `and`, `or`, `not` | `&&`, `\|\|`, `!` | ERR0201, ERR0408 |
| `i++`, `i--` | `i += 1` | ERR0201 |
| `for i in 0..n:` | `0..<n` (up to n) or `0..=n` (through n); a bare `..` spreads an argument list | ERR0607, ERR0408 |
| `null`, `NULL`, `None` | `nil` | ERR0408 |
| `a + b` on strings | `strings.concat(a, b)` or `#format(a, b)` | ERR0607 |
| `i64 n = x` where `x` is `i32`, `x * 1.5` | widening is implicit; narrowing between written widths, and mixing integers with floats, are `i32(n)`, `f64(x) * 1.5` | ERR0504 |
| `f(a = 2)` | `f(a: 2)` for a named argument | ERR0604 |
| `[]` for an empty slice | `[]f64 xs` with no value is empty, as is `nil` where a slice is wanted (`= nil`, a default, an argument); `[1, 2]` is a fixed `[2]` | ERR0504 |
| `map[string]int`, `HashMap` | maps are built in: `{[]const char8: i32} m = {}`, `m[k] = v`, `m[k] += 1`, `k in m`, `for k, v in m:` | ERR0201, ERR0401 |
| `x = m[k]` for a key that may be missing | a read is failable: `try c = m[k] else:` | ERR0611 |
| `try i32 c = f() else: c = 0` | the `else` of a declaring `try` must leave; declare `c` first and write `try c = f() else:` | ERR0716 |
| `import "os"`, `import "strings"` | `import "core:os"`; collections are `core:`, `app:`, `vendor:` | ERR0303 |
| `string`, `string8` | `[]const char8` (text is a run of `char8`; `ref []char8` owns one) | ERR0401 |
| `main()` reading `argv` | `i32 main(i32 argc, ^rawptr argv):` and `[][]const char8 args = os.args(argc, argv)` (`core:os`; `args[0]` is the program) | ERR0306 |
| a conversion to text of a `ref []char8` | `[]const char8 s = buf`: binding lends the bytes as a view | ERR0401 |
| a run of text passed where C wants a `cstring` | an owned `ref []char8` with a 0 after its length: `#format`'s, or `strings.clone_to_cstring(s)`'s; `strings.terminated(&r)` after `#append` | ERR0504 |
| `switch` over an enum with some members | name every member and write `else:` (an enum value need not be a member) | ERR0705, LNT0731 |
| a `Result` or an exception for errors | `!T` on the return type, `fail <code>`, and `try … else code:` at the call | ERR0611 |
| `*p`, `p->x` | `p^`, `p^.x`; `&x` takes an address; `^T` is a pointer type | ERR0201 |
| an unused variable | delete it, or bind `_` | LNT0412 (an error: `check`, `build`, `run` and `test` pass `--strict`, so lints are errors; `--lenient` makes them warnings) |
| an empty block, or `x = x` to fill an `else:` | `pass` is the statement that does nothing | ERR0202, LNT0606 |
| `m.delete(k)`, `#delete(m[k])` to remove a map key | `#delete(m, k)` | ERR0410, ERR0504 |
| `^Source s = nil` (a trait-typed parameter with a default) | no default is possible: a trait as a parameter's whole type is a binder, and a call that leaves it out says nothing to bind. Hold it in a record slot, `Opts o = Opts()` | ERR0504 |
| a `#c.bool` from C used as a `bool`, or `true` where one is wanted | `bool(ok)`, `#c.bool(true)`: they do not convert by themselves | ERR0504, ERR0701, ERR0702 |

The numbers are `i8`…`i64`, `u8`…`u64`, `f32` and `f64`, plus `int` and `float`: `int` is `i64`
and `float` is `f64`, but a value typed `int` or `float` adapts to whatever width of its own kind
it meets (`i32 n = count` narrows an `int count`, wrapping as `i32(count)` does, and a dev build
warns once at that place when the value changes; `i32 + int` is `i32` arithmetic). An integer never becomes a float by itself: write `float(n)`. Systems code
usually writes the width. The rest: `bool`, `char8`, `[]const char8` (UTF-8 bytes; `s[i]` is a
`char8`, `s[a..<b]` a view), `rawptr`, `cstring`.

## A complete program

```dado
package main

import "core:fmt"
import "core:strings"

// A point: a tuple whose slots have names.
type Point:
    i32 x
    i32 y

// Fails with a code when the text is empty.
!i32 word_count([]const char8 text):
    if #len(text) == 0:
        fail 1
    i32 n = 1
    for i in 0..<#len(text):
        if text[i] == ' ':
            n += 1
    return n

i32 area(Point p):
    return p.x * p.y

i32 main():
    Point p = (3, 4)
    fmt.println("area: ", area(p))
    try i32 n = word_count("the quick brown fox") else code:
        fmt.println("failed with ", code)
        return 1
    ref []char8 shout = strings.concat("hello", "!")
    []const char8 said = shout
    fmt.println(said, " ", n)
    ref []i32 xs = #make([]i32, 0)
    xs = #append(xs, 7)
    #delete(xs)
    ^Point q = &p
    q^.x = 10
    return 0
```

`dado run hello` prints `area: 12` and `hello! 4`, and exits 0. `main` returns the exit status;
`quit n` exits from anywhere.

Allocation: `#make` takes from the current allocator (C's heap unless a scope says
otherwise); `ref` marks a value that owns what it points at, and `#delete` gives it back. A
`ref []T` grows by answering its handle, `xs = #append(xs, v)`: a zero one (a slot of a
zero-valued record, or one after `#delete`) is `nil` and grows from the current allocator, and
a growth the allocator declines stops the program. A zero map is usable too. A
`using arena.allocator(&a):` block (`core:mem/arena`) makes every allocation in it come from an
arena freed at once. `defer` runs a statement at the end of its scope.

## A package, and its tests

```
hello/
  main.dado          package main, with i32 main()
  words.dado         more of package main: every file in the directory is one package
  words_test.dado    a test: first line @test, and i32 test() returning 0 for a pass
```

Another package is a directory too, imported by path (`import "core:strings"`, or
`import "../util"` beside yours) and used qualified (`strings.trim(s)`). Declarations are
public unless marked `private`, which is per package and not per file: a `private` helper
in one file of a package and another of the same name in a second file collide (ERR0406),
and a test file's helper collides with a package declaration of its name. A package that names itself anything but `main` (`package util`)
is a library: it needs no `main`, and `dado check util` checks it as one. A test file:

```dado
@test
package main

i32 test():
    bool ok = #expect(area((2, 3)) == 6, "area((2, 3)) is ", area((2, 3)))
    return 0 if ok else 1
```

`dado test hello` builds the test files into one program (two files that declare one helper go
into two) and runs each test as its own process under ASan and UBSan, with `DADO_TEST_DIR` set to
the test's package directory, absolute: `path.join(os.get_env("DADO_TEST_DIR"), "fixture.txt")`
opens a file beside the test wherever `dado test` ran. A test file does not see
another test file's helpers: put what two tests share in a file that is not a test.
Builds come in three tiers, each a preset of switches written at any tier: a dev build (`build`,
`run`) carries Dado's own checks (`--dado-checks`); `--debug` (which also compiles `-g -O0`), and
`dado test`, adds the call stack (`--full-trace`) and C's sanitizers (`--c-sanitize`); `--release`
has none of them. Dado's checks cost 10–20x in tight loops over runs; time with `--release`. `--sanitize` is Dado's checks plus C's sanitizers, `--no-sanitize` neither; a
feature's own `--no-…` switch beats both. Dado's checks trap a read the compiler could only warn
of (`WRN0803`; one it proves is `ERR0803` and does not build) if the block it reads really was
freed, naming the read and the free. The stack makes every trap (a bounds check, `#assert`, that
stale read) print `  at file:line:col in main.f` for each call outward, and `#trace()` answers
them as a `ref []Location` (the caller `#delete`s it; without the stack it answers just the place
it is written, which is `#location()`: one `Location` by value, a constant in every build,
nothing to free; as a default, `Location at = #location()`, it is each caller's place). The
pinned `zig cc` has no AddressSanitizer, so a build with C's sanitizers and no
`--cc` uses the first compiler found that has one here (`CC`, then gcc and clang on `PATH`, then
the usual places; `dado doctor` lists them all) and says which; with none, or on Windows, or under
`--cc zig`, it is UBSan alone. The summary line names the ones that ran: `(sanitized: asan,
ubsan)` or `(sanitized: ubsan)`.
`dado test --target=web` is UBSan alone, there being no runtime for wasm: a check in C reports
its place through the console and traps. On `#NONE`, `--sanitize` calls a weak
`undefined_behavior(check, file, line, column)` the program may define, then traps.

## C beside Dado, and other targets

A `foreign "x.h":` block's header is included in **every** generated unit, so a header that
defines functions outside `static` fails the link with a duplicate symbol. A single-header
library takes `define "X_IMPLEMENTATION"` on the block (a `define` ending `_IMPL` or
`_IMPLEMENTATION` is built once, in a unit of its own), or a two-line `.c` file beside the package
that defines the macro and includes the header. Every `.c` file in a package's directory is
compiled and linked with the program, whether or not a `foreign` block names it, with
`-Wall -Wextra -pedantic` and without `-Werror`; a `flags` clause's `-D` and `-I` words reach it
but its `-Wno-…` words do not, so quiet one with `#pragma GCC diagnostic ignored "-W…"` at the
top of that file. A relative `-L` in a `link` clause, or `-I` in a `flags` clause, names a directory
of the package that wrote the block, wherever `dado` runs (`link "-Lvendor -lpf"` finds
`<package>/vendor`).

`dado check` reads `#OS` and `#ARCH` from the C compiler's target, so it does not check the
`when #OS == #DARWIN:` arms on Linux and says `ok` of a package that holds only those. Name the
system: `DADO_TARGET=aarch64-apple-darwin dado check pkg` (`x86_64-pc-windows-gnu` for Windows).
A script (`.dados`) calls a Dado function of `!T`; one declared `E!T` is refused (ERR1206), so
wrap it in a `!T` function that fails with the code's number.

## The driver's own behaviour

* **Where build outputs go.** `dado build pkg` writes the program to `build/<package's path>`
  under the project root: the nearest directory up holding a `dado.json`, else the top of the git
  work tree. A package inside a larger repository therefore builds into that repository's
  `build/`; a `dado.json` (`{}` is enough) beside the package makes it its own root. `-o` names the
  program, `DADO_BUILD_DIR` the whole build directory, and `dado where` prints it as `build`.
* **A package by its address.** `build`, `run`, `check`, `warnings`, `emit`, `test` and `doc` take
  `core:strings` or `vendor:sokol/sokol_time` as well as a directory, found where the import
  would be (the project's collections overlay, then the collections `dado where` prints). It
  builds into the working directory's project `build/` (`./build` outside one), at
  `build/collections/<collection>/<path>`. A path whose text before a colon names a collection
  is written `./a:b`; a drive letter (`C:\game`) is always a path.
* **Caches.** An install keeps zig's caches and the script engine's archives under its own
  `cache/` folder, so uninstalling leaves the home directory as it was; a checkout uses zig's
  defaults. `ZIG_GLOBAL_CACHE_DIR`, `ZIG_LOCAL_CACHE_DIR` and `DADO_QJS_CACHE` move them
  (`XDG_CACHE_HOME` and `DADO_BUILD_DIR` do not move zig's). A read-only install needs all
  three set to a writable folder; without them the build ends "zig's cache is not writable" and
  prints the three as resolved. `dado where` prints them (`zig_global_cache`, `zig_local_cache`,
  `qjs_cache`).
* **The update check** (an install only) asks the network at most once an interval and writes
  the install's `state` file; `DADO_NO_UPDATE_CHECK=1` or `--no-update-check` switches it off,
  with its lines and writes. Where the state cannot be saved (a read-only install) the check is
  skipped for the run and one warning says so.
* **An unchanged build does not link**, so the output keeps its old modification time even
  though the source is newer. A script that rebuilds when the source is newer than the output
  rebuilds every run: `touch` the output after the build, or compare content.
* **`--cc PROG` runs PROG as one word** (only `--cc zig` is `zig cc`), and reads its file name:
  a name starting with `zig` is taken to be zig (no AddressSanitizer, no `-flto` at the link,
  zig's response-file quoting), one starting with `tcc` is tcc (dev builds only), any other is
  gcc or clang by `--version`; a zig wrapper under another name is read as clang. Keep a
  wrapper's name starting with `zig`.
* **`dado where`** prints `root`, `compiler`, `lsp`, `collections`, `imports_project`,
  `imports_install`, `project`, `overlay`, `overlay_replaces`, `layout`, `build`, `cc`,
  `cc_sanitized`, `zig_global_cache`, `zig_local_cache` and `qjs_cache`, always all of them (its
  `--help` lists them); an empty value is "not there", so `cc=` empty is no compiler found.
  `--format=json` is the form for scripts.

Three rules of the language that surprise: `#len`, `#size` and `#alignof` never run their
operand, so a call there is refused (ERR0542): bind it to a local first. A window taken through
a `^const` or a `const` is `[]const T`, so a parameter or tuple slot that receives it is spelled
`[]const T`. A record read from a map (or a list element, or any whole-record copy) shares the
original's `ref` buffers: `#delete` of a field of the copy frees the original's block and the
checker does not follow it, so treat the copy as read-only and `#copy` a slot to own it.

## The collections

Packages that come with the toolchain, imported as `"<collection>:<path>"`. `dado api <package>`
lists a package's signatures; `dado doc <package>` prints its page.

* core (portable, no graphics): `fmt` (printing), `strings` (search, split, trim, build),
  `strings/parse` (text to numbers), `chars`, `slices` (sort, search), `math`, `linalg`,
  `hash` (SHA-256), `io` (files and standard streams), `os` (arguments, environment, errors),
  `os/fs` (files and directories), `os/proc` (run a program, read its output), `path`,
  `flags` (command lines), `time`, `log`, `cfg` (INI), `threads`, `jobs`, `mem` (the allocator
  interface) with `mem/arena`, `mem/bump`, `mem/slab`, `mem/libc`, `mem/gc`,
  `runtime`, `net`, `http`, `http/server`, `geom/*`, `script` (DadoScript's runtime), `shader`.
* app (games and tools with a window): `app` and `graphical`/`headless` (the runtime),
  `display`, `draw`, `text`, `font`, `sprite`, `graph` (scene graph), `body2d`, `input`,
  `events`, `log`, `net`, `config`, `ui` (cell-grid UI).
* vendor (C libraries, bound): `raylib`, `sokol/*`, `stb/stb_truetype`, `enet`, `lexbor`
  (HTML parsing, the DOM and CSS selectors); and in Dado, `clipper2` (polygon clipping and
  offsetting) and `tui` (terminal UIs).

## How to ask for more

Everything below answers from the toolchain you have installed, and takes `--format=json` for a
stable machine-readable answer.

| Ask | Command |
|---|---|
| what a diagnostic means | `dado explain ERR0504` |
| what a package offers | `dado api core:strings` |
| a package's page, or the language reference | `dado doc core:os/fs`, `dado doc reference` |
| search the docs and diagnostics | `dado search "named argument"` |
| one declaration, its doc comment, and every name it uses | `dado inspect core:strings.trim` |
| what a name means inside a declaration | `dado peek mypkg.main count` |
| everything that uses a declaration | `dado refs mypkg.area` |
| change whole declarations, checked before anything is written | `dado inspect mypkg.area -o area.dado`, edit the file, `dado apply area.dado` |
| where the toolchain is, and whether it is healthy | `dado where`, `dado doctor` |
| a new project | `dado new hello` (a program), `dado new library Geo`; `dado init <library\|program>` sets up the folder you are in |
| this guide | `dado agent` |

`dado apply` refuses (and writes nothing) when the new text does not parse or a name in it does
not resolve, and writes the change with its type errors listed otherwise; `--dry-run` checks
without writing, and `--strict` refuses on any error. For a small edit inside one declaration an
ordinary text edit and `dado check` is just as good.

Contributing to Dado itself (the compiler, the tools, the collections): read `AGENT/AGENT.md` in the Dado repository.
