# Mock macOS SDK (compile check only)

`CoreText/CoreText.h` restates, with Apple's own typedefs and signatures,
exactly the CoreFoundation/CoreGraphics/CoreText subset `textsys/coretext`
binds — including MacTypes' `#define nil` and the `const` in every `…Ref`.
It lets Linux catch macOS C errors:

    DADO_TARGET=aarch64-macos DADO_CFLAGS="-I tools/mocksdk -I <raylib include>" \
        dado build examples/todo

A clean run fails only at the link (no frameworks, no macOS raylib). Keep it
in step with `textsys/coretext/bindings.dado`; a real Mac build is still the
final word.
