# `vendor:lexbor`

Dado bindings for [lexbor](https://github.com/lexbor/lexbor) 3.1.0, a C library
that parses HTML as browsers do (HTML5 tree construction), holds the result as a
DOM that can be read, mutated and serialized, and parses and matches CSS
selectors. Apache-2.0; see `LICENSE` and `NOTICE`, upstream's own files unedited.

```dado
import lexbor "vendor:lexbor"

try lexbor.Document doc = lexbor.parse("<p id=a>Hello <b>world</b></p>") else:
    return 1
defer lexbor.destroy(&doc)
lexbor.Node p = lexbor.first_child(lexbor.body(&doc))
([]const char8 id, bool found) = lexbor.get_attr(p, "id")
ref []char8 html = lexbor.serialize_node(p)
```

`dado doc vendor:lexbor` prints the package's page; `example/lexbor` parses a page,
prints its DOM, and parses, walks and matches selectors against it
(`dado run example/lexbor`).

**Native targets only.** A `--target=web` build is refused (`ERR1032`): lexbor
needs a C library, and the web target has none.

## Layout

```
vendor/lexbor/
  LICENSE, NOTICE       upstream's, at the vendored commit
  LEXBOR_COMMIT         the upstream commit the files below come from
  lexbor_single.h       the amalgamation: lexbor's implementation, one file
  lexbor_impl.c         compiles it, once, as this package's sidecar unit
  lexbor/               the headers the binding includes (declarations only)
  glue.h, glue.c        the C half of the binding (below)
  foreign.dado          the raw declarations, checked against the headers
  html.dado             parse (whole or in chunks), walk and read the DOM, node_key
  mutate.dado           change it, serialize it, parse fragments
  selectors.dado        parse, walk and match selector lists
  *_test.dado           dado test vendor:lexbor
```

## What is vendored, and from where

| file | upstream | sha256 |
|---|---|---|
| `lexbor_single.h` | `lexbor/lexbor` at `LEXBOR_COMMIT`, made by its `single.pl` with the modules css, html and selectors and their dependencies (core, dom, ns, tag) | `9aea8f41e0068feebb9eadcbcf5a97074e0c66b537a723068bbd9a70d0fe6fc1` |
| `lexbor/**/*.h` | `source/lexbor/` at `LEXBOR_COMMIT`, unmodified | (each identical to upstream's) |
| `LICENSE` | `LICENSE` at `LEXBOR_COMMIT` | `7321caa1f366dfbebf799b6c6c2604772dbb12ef10ed6a6b7cbb384b3401c4dd` |
| `NOTICE` | `NOTICE` at `LEXBOR_COMMIT` | `b87f965fd2eba846a0a502d633dd7e7a680b93de5c514c404c948ccf1e5c9dc7` |

## How it is built

Two copies of lexbor's declarations travel together, because they do two
different jobs:

* **The amalgamation** (3.4 MB) is the implementation. `lexbor_impl.c` includes
  it, and like every `.c` file in a package's directory it is compiled once and
  linked into each program that reaches the package. It cannot be the header the
  `foreign` blocks name: a `foreign` header is included in every generated unit,
  and the amalgamation defines its functions outside `static`, so every unit
  after the first would define them again.
* **The headers** under `lexbor/` (170 files, 0.57 MB) declare. The `foreign`
  blocks name `lexbor/html/html.h`, `lexbor/css/css.h` and
  `lexbor/selectors/selectors.h`, found through the package's own include path;
  only the headers those three include are vendored. The list is
  `cc -MM -I. glue.c` (`glue.h` includes the same three). The rest of
  upstream's `source/lexbor` (the encoding, unicode, url and style modules, and
  lexbor's private `*_res.h` tables) is not compiled by anything here.

**`glue.c`** holds what the binding would otherwise write with an untyped
pointer: lexbor's interface casts (`lxb_dom_interface_node(x)` and the rest,
C casts between structs that begin with one another), a node's address as
the integer `node_key` answers, a pseudo-class function's argument behind its `void *`, and the two callback APIs, HTML
serialization and selector matching, whose results it collects into a buffer
the binding copies and frees. Each is bound in `foreign.dado` with typed
pointers. `rawptr` appears only in `foreign.dado`: three `void *` slots of
lexbor's transparent structs (`DomEventTarget.events`, `DomNode.user`,
`CssSelectorPseudo.data`), the unused `reserved_for_opt` parameter of
`lxb_dom_document_create_element` (passed `nil`), and the discarded answer of
`lxb_dom_document_destroy_text_noi`.

lexbor is not `-Wextra` clean: `lexbor_impl.c` and `glue.c` quiet
`-Wunused-parameter` with a `#pragma`, and the `foreign` block that includes
`html.h` passes `-Wno-unused-parameter` to the generated C.

## Updating lexbor

1. Run upstream's `single.pl` for the modules css, html and selectors and
   replace `lexbor_single.h`.
2. Copy `source/lexbor/` over `lexbor/`, then keep only the headers
   `cc -MM -I. glue.c` lists.
3. Update `LEXBOR_COMMIT`, `LICENSE`, `NOTICE` and the hashes above.
4. `dado test vendor:lexbor` and run the example. A struct this
   binding restates that changed its layout fails the build at its `foreign`
   declaration.
