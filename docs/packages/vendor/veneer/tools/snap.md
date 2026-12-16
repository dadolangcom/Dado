<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/snap

snap: render an HTML file to a PNG with the raylib backend, headless or not.
Text goes through the platform's text system: textsys/linux (fontconfig +
FreeType + HarfBuzz), textsys/coretext on macOS, textsys/directwrite on
Windows.

    snap page.html out.png [width] [height] [boxes.json]

With a fourth argument, also writes every element's border box (the union
of its fragments) as JSON lines in document order, for tools/oracle/compare.py.

Prints the diagnostics to stderr-ish stdout and exits 0 when a PNG was written.

## Declarations

3 declarations, 1 public.

* `i32 main(i32 argc, ^rawptr argv)`
