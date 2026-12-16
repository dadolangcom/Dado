<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/backend

package backend — what Veneer needs from whatever draws.

Paint hands a backend a short list of primitives. Everything is in CSS px;
a backend that draws at another scale (a HiDPI window) scales itself.

Text is not measured here: layout shapes it through a `text.TextSystem`
(text/text.dado) and paint hands the backend the glyphs layout produced,
already positioned. A backend that rasterises glyphs itself does it through
the TextSystem it was created with (`TextSystem.rasterize`), which must be
the one layout used: glyph ids and font handles are that system's.

A backend implements `Backend` with `type MyBackend using backend.Backend:`.
`backends/raylib` (package `raylib_backend`) is the default one.

## Declarations

1 declarations, 1 public.

* `trait Backend`
