//@ build/c 10
//@ ### A header goes into every unit, and a `.c` file beside the package is its own
//@
//@ A `foreign "x.h":` block names a header, and the generated C includes
//@ it at the top of **every** unit the program is cut into, not only the
//@ one that calls it. That is right for a header that declares and wrong for
//@ one that also defines: a function or an object a header holds outside
//@ static is then defined once per unit, and the link refuses it
//@ (`duplicate symbol`). A single-header library whose implementation is
//@ unguarded, such as a generated amalgamation, cannot be named in a
//@ `foreign` block; name the library's ordinary headers, and compile the
//@ amalgamation as a `.c` file (below).
//@
//@ **A define clause whose name ends `_IMPL` or `_IMPLEMENTATION` is an
//@ implementation switch.** The usual single-header library defines its
//@ functions only where the program asks, a define of its implementation
//@ macro before the include, and the clause asks it for the program once:
//@
//@     foreign "stb_truetype.h" define "STB_TRUETYPE_IMPLEMENTATION" link "-lm":
//@
//@ The switch, the program's other defines and the headers go into a unit
//@ of their own, compiled once while nothing of theirs moves; every other
//@ unit includes the header without the switch, so it sees the declarations
//@ and none of the bodies. Any other define clause is written above the
//@ includes of every unit, as a feature macro must be, since one read
//@ after `<stdint.h>` is read by nothing.
//@
//@ **A `.c` file in a package's directory is compiled and linked with the
//@ program**, found by directory and not by a `foreign` block, so one that
//@ merely sits beside the `.dado` files is in the build. It sees the
//@ package's directory as an include path, so the header beside it is found
//@ by its bare name. That is the other way to run a header's implementation:
//@ a sidecar of two lines, the implementation macro defined and the header
//@ included, beside a `foreign "x.h":` block that has no define clause,
//@ defines everything once. A `.c` file that is not meant to be part of the
//@ package has to move out of its directory, and a sidecar that defines
//@ `main`, or a name the generated program defines, is a link error naming
//@ both files.
//@
//@ **A sidecar is compiled with the program's warning flags, but a warning
//@ in it does not fail the build.** It gets `-Wall -Wextra -pedantic` and
//@ no general `-Werror`, so a third party's warnings print, and only a call
//@ of an undeclared function or an integer and a pointer converted without
//@ a cast are errors. The other words of a flags clause, a `-D` or an `-I`,
//@ reach a sidecar's compile; its `-Wno-` words do not, since they quiet the
//@ header's own include in the generated C and nothing else. To quiet a
//@ sidecar, write the pragma in it, before the include
//@ that warns:
//@
//@     #pragma GCC diagnostic ignored "-Wunused-parameter"
//@     #include "lexbor_single.h"
//@
//@ **C's `_Bool` is `#c.bool`, and it is not `bool`.** The two are one type
//@ in the emitted C and two in Dado, so a `#c.bool` is not a condition
//@ (`ERR0702`), does not mix with a `bool` under `&&` or `||`, and takes no
//@ `true` or `false` where it is declared, assigned or answered (`ERR0504`, `ERR0701`). The conversion
//@ is written in each direction, `bool(ok)` and `#c.bool(true)`:
//@
//@ ```dado
//@ package doc_sample
//@
//@ public bool both(#c.bool a, bool b):
//@     return bool(a) && b
//@
//@ public #c.bool flag(bool b):
//@     return #c.bool(b)
//@ ```

//@ build/c 11
//@ ### Paths, macros, names and memory where C meets Dado
//@
//@ **A relative `-L` in a `link` clause, and a relative `-I` in a `flags`
//@ clause, name a directory of the package that wrote the block**, from
//@ wherever `dado` runs: `link "-Lvendor -lpf"` finds `<package>/vendor`,
//@ written `-Lvendor` or `-L vendor`. An absolute path is taken as
//@ written, and `DADO_LDFLAGS` and `DADO_CFLAGS` add flags to every build.
//@
//@ **A header's macros are in force in every package's C.** Every unit
//@ includes every `foreign` block's header, so a macro one defines applies
//@ to the C of every package in the program, not only the package that
//@ named the header: a header that defines `total` (as zlib's `Z_PREFIX`
//@ renames its functions) renames a local `total` of another package too.
//@ A macro that stands for a name renames the declaration and each use
//@ alike, and the program builds.
//@
//@ **A sentinel macro is a foreign `const`.** A header that spells a value
//@ as a macro, as SQLite's `SQLITE_TRANSIENT` is `((sqlite3_destructor_type)-1)`,
//@ is bound by declaring the macro's name as a constant of the type it is
//@ passed as, and the C names the macro:
//@
//@     type Destructor: void(rawptr)
//@
//@     foreign "sqlite3.h":
//@         const Destructor SQLITE_TRANSIENT
//@
//@ A function value is never made from an address, so
//@ `Destructor(rawptr(i64(-1)))` is refused (`ERR0504`).
//@
//@ **The C names `dado_<package>_<function>` are the compiler's.** A
//@ `foreign` function whose C name has that form, one single underscore between
//@ two identifiers after `dado_`, is refused (`ERR1029`), as is one named
//@ as a function this program emits. Any other name is free: `dado__x`
//@ (a doubled underscore is the mangling's escaped one), `dado_sys_sbx_peek`, or
//@ a name without the prefix.
//@
//@ **A (pointer, length) pair from C is a window: `p[0..<n]`.** A range
//@ over a `^T` makes a `[]T` over C's memory (`[]const T` over a
//@ `^const T`), nothing copied. Nothing checks `n` against what C
//@ allocated: the length is the program's claim, as `cstring(p)`'s NUL is,
//@ and the window is checked against `n` from then on.
