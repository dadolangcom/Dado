<!-- dadoc 1.0.0-rc.11.1 -->
<!-- self-hosted (tools/dadoc) -->
# language:index

Loading a compilation: the main package (a directory, or one file), the
packages its imports reach, each file lexed, interned and parsed once.

## Declarations

53 declarations, 30 public.

* `const u32 NONE = 0xFFFFFFFF`
* `type Import`
* `type Source`
* `type Package`
* `type Program`
* `[]const char8 Program.text(^self, u32 sym)`
* `[]const char8 Program.spell(^self, u32 f, u32 n)` — The token text of node `n`'s main token in file `f`.
* `u32 Program.sym(^self, u32 f, u32 n)`
* `ref [](ref []char8) g_keep` — Texts held for the compilation (the process).
* `[]const char8 hold(ref []char8 s)`
* `ref [](ref []char8) g_blocks` — The blocks `keep` and `keep_copy` copy texts into, and how much of the…
* `i64 g_block_used`
* `[]const char8 keep(ref []char8 s)` — `hold` for a text made for it alone (`keep(#format(…))`): copied into a…
* `[]const char8 keep_copy([]const char8 v)` — A held copy of `v`, made in a block of texts with no allocation of its…
* `bool collection_key([]const char8 key)` — Whether a package's key names a collection's package (`core:os`,…
* `[]const char8 clean([]const char8 path)` — `a/b/../c` as `a/c`, `./` dropped, `/../y` as `/y`: one key per…
* `[]const char8 clean_host([]const char8 path)` — `clean` under the host's rule: on Windows `D:\a\core\strings` and…
* `type Lookups` — The driver's lookups (Rust's `packages::Imports`), per run:
* `Lookups g_look`
* `bool g_stdin_on` — `--stdin`: the input file's text; `--package`: a file argument loads its…
* `[]const char8 g_stdin`
* `[]const char8 g_stdin_path`
* `bool g_package`
* `[]const char8 coll_dir([]const char8 root, []const char8 coll, []const char8 rest)` — The directory `<coll>:<rest>` names, whether or not it exists.
* `Program load([]const char8 path, []const char8 root)` — `path` (a `.dado` file or a package directory) and every package it…
* `ref [][]const char8 g_tests` — `--test=`, in order; each one's identity (canonical); a load refusal.
* `ref [][]const char8 g_test_ids`
* `[]const char8 g_load_err`
* `bool test_header([]const char8 src)` — Rust's `test_header`: `@test` on the first line, a word.
* `ref [][]const char8 packages_named(^Program p, []const char8 name)` — The import paths (`<collection>:<path>`) of every package under the…
