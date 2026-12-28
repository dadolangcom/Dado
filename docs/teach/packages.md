# Packages and tests
Read this before you add a file, a package or a test.

A directory is a package; every `.dado` file in it shares one namespace.

```
hello/
  main.dado          package main, with i32 main()
  words.dado         more of package main
  words_test.dado    a test
  util/              another package: package util
```

Import by path: `import "core:strings"` (also `app:`, `vendor:`), or `import "../util"` relative to the file. Use it qualified: `strings.trim(s)`. There is no `import "os"`.

Declarations are public unless `private`, which is per **package**, not per file: two files each with a private `helper` collide. A package not named `main` is a library and needs no `main`; `dado check util` checks it.

Command line:

```dado
i32 main(i32 argc, ^rawptr argv):
    [][]const char8 args = os.args(argc, argv)   // args[0] is the program
    return i32(#len(args)) - 1
```

A test is a file whose first line is `@test` (above `@ownership` and any comment), with `i32 test()` answering 0 for a pass:

```dado
@test
package main

i32 test():
    bool ok = #expect(1 + 1 == 2, "sum is ", 1 + 1)
    return 0 if ok else 1
```

`dado check` skips test files unless you pass `--tests`. `dado test <dir>` (with the flags `build` needs, such as `--experimental-shader`) runs each in its own process under the sanitizers it has. `#expect` reports and goes on. A test file cannot see another test file's helpers: put shared code in an ordinary file. `DADO_TEST_DIR` is the package's directory, for fixture files.

`dado new hello` makes a program with a test, `dado new library Geo` a library; with no terminal pass `--git` or `--no-git`. Every library: `dado doc packages`. What one offers: `dado api <package>`.
