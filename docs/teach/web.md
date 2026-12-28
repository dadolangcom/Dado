# Web
Read this before you build for a browser.

`dado build <dir> --target=web` compiles the same program to WebAssembly and a page. Code for one side goes under `when #OS == #WEB:`.

- `dado check` checks your machine's target. Check the web one with `dado check <dir> --target=web`.
- `dado test <dir> --target=web` runs under UBSan only.
- There is no C library: a `foreign` C header may not exist. JavaScript is reached with `foreign "file.js":` from scripts.
- Threads need `--web-threads`.

`dado build --help` lists the rest.
