//@ build/driver 10
//@ ### Checks, builds, runs and tests are strict, and the target is a variable
//@
//@ **The driver passes `--strict` to the compiler** on every dado check,
//@ build, run and test, so a lint that is a warning while the compiler
//@ is run by hand — `LNT0412` for a name never read, `LNT0731` for a
//@ `switch` over an `enum` that does not name every member — is an error
//@ here. `--lenient` drops the flag and makes them warnings again. A
//@ lint's note says so: "a lint, an error here because `dado`
//@ check/build/run/test pass `--strict`; `--lenient` makes it a warning".
//@
//@ **`DADO_TARGET` is the target a check reads.** `#OS` and `#ARCH` are
//@ those of the C compiler's own target unless the environment names a
//@ triple, and a `when` arm the target does not select is not checked: a
//@ package whose code all sits under `when #OS == #DARWIN:` checks as
//@ empty on Linux and says ok. To check the arms another system takes,
//@ name it:
//@
//@     DADO_TARGET=aarch64-apple-darwin dado check game
//@     DADO_TARGET=x86_64-pc-windows-gnu dado check game
//@
//@ A dado build with it set is a cross-compile, and needs a C compiler
//@ that builds for the triple, which `--cc` names.

//@ build/driver 11
//@ ### An install keeps its caches inside its own folder
//@
//@ An installed toolchain puts everything it makes under its own folder, so
//@ that uninstalling it, which deletes the folder, leaves the home directory
//@ as it found it: zig's two caches and the script engine's archives go
//@ under the install's `cache/` (`cache/zig-global`, `cache/zig-local`,
//@ `cache/quickjs`). A checkout of the repository sets none of this and
//@ uses zig's own defaults.
//@
//@ Three variables move them, and one already set is left alone:
//@ `ZIG_GLOBAL_CACHE_DIR`, `ZIG_LOCAL_CACHE_DIR` and `DADO_QJS_CACHE`.
//@ `XDG_CACHE_HOME` and `DADO_BUILD_DIR` do not move the zig caches, nor
//@ does anything else: a build asks zig for the folders above and zig says
//@ so when it cannot open one. **An install the user cannot write to**, a
//@ read-only mount or a system folder, cannot make its `cache/`, so a
//@ build there needs all three set to a folder that can be written:
//@
//@     ZIG_GLOBAL_CACHE_DIR=/tmp/z/g ZIG_LOCAL_CACHE_DIR=/tmp/z/l \
//@     DADO_QJS_CACHE=/tmp/z/q dado build game
//@
//@ Without them the build stops with "zig's cache is not writable", beneath
//@ zig's own line naming the folder, and prints the three variables as the
//@ build resolved them, so the folder to change is the one named there.
//@ `dado where` prints the same three, empty when the environment does not
//@ set them.

//@ build/driver 12
//@ ### The update check asks the network, and can be switched off
//@
//@ Before a command an installed toolchain may ask the repository whether
//@ its collections or the release moved, at most once an interval, and say
//@ so in a line; a checkout of the repository is moved with git and is
//@ never asked about. The answer is remembered in the install's state
//@ file. `DADO_NO_UPDATE_CHECK=1`, the option `--no-update-check`, and a
//@ run under `CI` or `DADO_GATE` turn off all of it: the network question,
//@ the lines it prints, and the writes to the state file. On an install
//@ whose folder cannot be written the state cannot be saved, so the
//@ network question is skipped for the run, and one warning a run says that
//@ the update check's state could not be saved, that nothing is wrong with
//@ the program, and names the switch that silences it.

//@ build/driver 13
//@ ### An unchanged build does not link, so the output's time stays
//@
//@ A build whose objects are all unchanged does not link. A link's key is
//@ every word of the link command, the compiler's identity and the size and
//@ time of each file the command reads, and the driver records the key with
//@ the output's own size and time once a link is made; when the key is the
//@ same and nothing has written the output since, the program is left as it
//@ is. That saves the link's 0.1 to 0.3 seconds of a build with nothing to
//@ do, and one link per test of a test run. The consequence is visible: a
//@ source edited without changing the C it makes, a comment or a touched
//@ file, leaves the output with its old modification time, so a script that
//@ rebuilds when the source is newer than the output sees it newer on every
//@ run and runs the build each time. The build is not wrong, only a
//@ no-op. Touch the output after the build, or compare content instead of
//@ times; a touched output is written over as far as the record is
//@ concerned, so the next build links once more and the times settle.

//@ build/driver 14
//@ ### A compiler whose name starts with zig is treated as zig
//@
//@ `--cc PROG` runs the program as one word, as written, with one
//@ exception: `--cc zig` is the pinned zig, run as zig cc, which is also
//@ the default. A zig named by path is run as that one word. The driver then
//@ reads the program's file name to decide which compiler it is. A name that
//@ starts with zig (zig, zig.exe, a wrapper called zigcc) is taken to be
//@ zig; a name that starts with tcc is tcc, which dev builds only support;
//@ anything else is run once with `--version` and is gcc or clang by what it
//@ says. A wrapper around zig that is named otherwise is therefore read as
//@ clang, since zig cc --version says so, and gets what clang gets:
//@
//@ * the link of a many-file build has no `-flto` under zig, and its `-O0`
//@   becomes `-O2` there; any other name keeps both, so a release build is
//@   linked with `-flto=thin`;
//@ * zig has no AddressSanitizer runtime, so a debug or test build with
//@   it is sanitized by UBSan alone and says so; any other name is asked for
//@   `-fsanitize=address,undefined`, and a zig behind a wrapper that is not
//@   named for it builds that without a runtime to back it;
//@ * a command line too long for the system goes to a response file, quoted
//@   as zig reads it for a name starting with zig, which refuses a word
//@   holding a quote, and as GCC does for the rest;
//@ * an `export` is made visible in a native program with `-rdynamic`
//@   under zig or tcc, where another compiler gets one
//@   `--export-dynamic-symbol` per symbol.
//@
//@ A wrapper that is meant to be zig keeps a name starting with zig.

//@ build/driver 15
//@ ### What `dado where` prints
//@
//@ `dado where` prints one `key=value` line per part of the toolchain, and
//@ `--format=json` the same keys and values, which is the form for a
//@ script. Its help lists every key; they are, in order:
//@
//@     root=             the toolchain's root
//@     compiler=         the compiler dadoc
//@     lsp=              the language server
//@     collections=      where import "core:x" resolves
//@     imports_project=  where the project's imports resolve
//@     imports_install=  where the install's imports resolve
//@     project=          where project: resolves
//@     overlay=          the project's collections overlay
//@     overlay_replaces= the standard packages the overlay replaces
//@     layout=           monorepo (a checkout) or install
//@     build=            the project's build folder
//@     cc=               the C compiler a build would use
//@     cc_sanitized=     the one a build with C's sanitizers would
//@     zig_global_cache= ZIG_GLOBAL_CACHE_DIR as the environment sets it
//@     zig_local_cache=  ZIG_LOCAL_CACHE_DIR as the environment sets it
//@     qjs_cache=        DADO_QJS_CACHE as the environment sets it
//@
//@ Every key is always printed and an empty value is one that is not there,
//@ so `cc=` with nothing after it says there is no C compiler to be found,
//@ and a script may rely on the line. In an install the three cache keys
//@ are its own folders unless the environment names others.

//@ build/driver 16
//@ ### Where a program goes, what a test is told, and what a dev build costs
//@
//@ **A program goes into the project's `build/`**, under the package's
//@ path: `dado build tools/hub` writes `build/tools/hub` (and its C beside
//@ it). The project is the nearest directory up from the package holding
//@ a `dado.json`, else the top of the git work tree the package is in, so
//@ a package in a larger repository builds into that repository's `build/`
//@ unless a `dado.json` (`{}` is enough) marks its own root. `-o` names
//@ the program's path, and `DADO_BUILD_DIR` the whole build directory.
//@ `dado where` prints the directory as `build`. The compiled objects kept
//@ there are held to 512 MB, least recently used removed first;
//@ `DADO_CACHE_LIMIT_MB` sets another limit (0: none), and `dado clean`
//@ removes the whole directory.
//@
//@ **`dado test` tells each test where its package is.** It sets
//@ `DADO_TEST_DIR` to the absolute directory of the test's package, so a
//@ test opens a file beside it wherever `dado test` ran:
//@ `path.join(os.get_env("DADO_TEST_DIR"), "fixture.txt")`. The working
//@ directory is the one `dado test` ran in, and `#location()` names its
//@ file by a short relative path for reading, not one to open.
//@
//@ **Dado's checks cost 10–20x in a tight loop over runs.** A dev build
//@ (`dado build`, `dado run`) compiles the C at `-O0` with Dado's
//@ run-time checks (`--dado-checks`), and `dado test` and `--debug` add
//@ C's sanitizers; a loop that does little per element pays for them on
//@ every step. Time a program with `--release`: the C at `-O2`, optimised
//@ together at the link, with none of the checks.

//@ build/driver 17
//@ ### A package by its address
//@
//@ **`dado build`, `dado run`, `dado check`, `dado warnings`, `dado emit`,
//@ `dado test` and `dado doc` take a package as an import names it**, as
//@ well as by its directory:
//@
//@     dado test core:strings
//@     dado check vendor:enet
//@     dado build vendor:sokol/sokol_time
//@
//@ The address is looked up as `import "vendor:enet"` written in a package
//@ of the working directory is: in the project's collections overlay
//@ first, then in the collections `dado where` prints; `imports:` in the
//@ project's `imports/` and then the install's, and `project:` under the
//@ project. A package that is not there is refused naming each directory
//@ looked in, and a name before the colon that no collection has is
//@ refused listing the collections there are.
//@
//@ **The text before the first colon is a collection** when no `/` or `\`
//@ comes before it, it is two or more lower-case letters, digits or underscores
//@ starting with a letter, and a collection of that name is there.
//@ Anything else is a path, so a Windows path (`C:\game\tools`, `c:game`)
//@ is never an address, and a directory whose name does start with a
//@ collection's name and a colon is written `./vendor:old`.
//@
//@ **Its program goes into the working directory's project**, not beside
//@ the collections: the project's `build/` (or `./build` where there is no
//@ project), at `build/collections/<collection>/<path>`, so
//@ `dado build vendor:veneer/tools/snap` writes
//@ `build/collections/vendor/veneer/tools/snap`; a package of the
//@ project's own overlay keeps its path in the project. `-o` names the
//@ program, as for any package.
