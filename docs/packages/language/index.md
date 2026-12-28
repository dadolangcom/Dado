<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# language:index

Loading a compilation: the main package, the packages its imports reach, each file parsed once.

## Declarations

65 declarations, 37 public.

* `const u32 NONE = 0xFFFFFFFF`
* `type Import`
* `type Source`
* `type Package`
* `type Program`
* `[]const char8 Program.text(^self, u32 sym)`
* `[]const char8 Program.spell(^self, u32 f, u32 n)`
* `u32 Program.sym(^self, u32 f, u32 n)`
* `ref [](ref []char8) g_keep`
* `[]const char8 hold(ref []char8 s)`
* `ref [](ref []char8) g_blocks` — The blocks `keep` and `keep_copy` copy texts into; how much of the last is taken.
* `i64 g_block_used`
* `[]const char8 keep(ref []char8 s)` — `hold` for a text made for it alone: copied into a block of texts, then freed.
* `[]const char8 keep_copy([]const char8 v)` — A held copy of `v` in a block of texts; a short text already held is answered again.
* `bool collection_key([]const char8 key)` — A key naming a collection's package (`core:os`), not a directory or a Windows drive (`D:\a`).
* `[]const char8 clean([]const char8 path)` — `a/b/../c` as `a/c`, `./` dropped: one key per directory.
* `[]const char8 clean_host([]const char8 path)` — `clean` under the host's rule: `D:\a\core` and `D:/a/core` are one directory.
* `type Lookups` — The driver's lookups per run: `imports:`, `project:`, `<coll>:` (overlay first); first wins.
* `Lookups g_look`
* `bool g_stdin_on` — `--stdin`: the input file's text; `--package`: a file argument loads its directory.
* `[]const char8 g_stdin`
* `[]const char8 g_stdin_path`
* `bool g_package`
* `ref [][]const char8 g_made_paths` — Files a build makes itself (path and text), each joining the package of its directory.
* `ref [][]const char8 g_made_srcs`
* `void(^ref [][]const char8, ^ref [][]const char8, []const char8, bool) g_unit_files` — Set by a build of one unit among a directory's: it adds the files that unit is compiled with.
* `void(^Program) g_after_load` — Run over a loaded program, where shader files are read.
* `[]const char8 coll_dir([]const char8 root, []const char8 coll, []const char8 rest)`
* `bool g_compiled` — Set where DadoScript is compiled to C: the runtime that takes is loaded with `core:script`.
* `[]const char8 compiled_dir([]const char8 root)` — The directory of that runtime, which is its package's key.
* `Program load([]const char8 path, []const char8 root)` — `path` (a `.dado` file or a directory) and every package it imports, under `root`.
* `ref [][]const char8 g_tests`
* `ref [][]const char8 g_test_ids`
* `[]const char8 g_load_err`
* `bool test_header([]const char8 src)` — Rust's `test_header`: `@test` on the first line, a word.
* `bool same_dir([]const char8 a, []const char8 b)`
* `ref [][]const char8 packages_named(^Program p, []const char8 name)` — Import paths (`<collection>:<path>`) of packages under the root whose last element is `name`.
