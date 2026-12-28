# The `dado` command
Read this when a build lands somewhere odd, or a tool is missing.

- `dado run <dir>`, `build`, `check`, `test`, `warnings`, `doc`. Each takes a directory or an address such as `core:strings`.
- A build goes to `build/<package path>` under the nearest folder holding `dado.json`, else the top of the git tree. `{}` in a `dado.json` beside a package makes it its own root. `-o` names the program.
- Lints are errors; `--lenient` makes them warnings.
- Only 12 errors are printed; `--log FILE` writes all.
- Dev builds carry checks and can be 10 to 20 times slower in tight loops. Time with `--release`.
- `--debug` adds a call stack and C's sanitizers.
- An unchanged build does not relink, so the output keeps its old time.
- `dado where` prints every path in use; `dado doctor` checks the toolchain.
- `--cc PROG` takes one word; a name starting with `zig` is treated as zig.
- `dado apply <file>` replaces whole declarations and refuses text that does not parse or resolve; get them with `dado inspect <name> -o <file>`.
- Printed lines missing from a program you killed (or ran under `timeout`)? Output to a pipe or file is buffered: `_ = io.flush(nil)` (`core:io`) after what must be seen.

`--format=json` gives a stable answer from the query commands.
