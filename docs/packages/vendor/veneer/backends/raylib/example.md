<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/backends/raylib/example

The raylib backend's test card: draws every primitive the Backend trait has
into an 800×600 frame, prints font metrics and the calibration it measured,
and writes testcard.png. Text is shaped by the platform's text system
(textsys/linux, textsys/coretext or textsys/directwrite) and drawn as glyphs,
so kerning, ligatures and fallback (CJK, colour emoji) are the system's.

## Declarations

8 declarations, 1 public.

* `i32 main(i32 argc, ^rawptr argv)` — Switches: --no-calibrate, --flip, --swap-rb, --no-layer-flip, --scissor,…
