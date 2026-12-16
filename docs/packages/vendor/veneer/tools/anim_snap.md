<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/tools/anim_snap

anim_snap: a live page (JavaScript on) rendered at fixed virtual times,
for CSS animations and transitions against Chrome
(tools/oracle/anim_frames.mjs runs the same clock there).

    anim_snap page.html out_dir t1 [t2 …] [--size WxH] [--full]

Time is simulated: the page opens at 0 and `live.frame` runs every 16 ms
of it (as examples/dashboard's --session does); each frame is repainted
as a host would — only the damage, over the kept frame
(`raylib_live.repaint`), unless --full paints everything every frame —
and at each requested time (rounded up to a frame) the frame is written
to out_dir/<page>-<t>.png. Prints, per frame, whether it painted and
the damage rect, and at the end how many frames painted.

## Declarations

3 declarations, 1 public.

* `i32 main(i32 argc, ^rawptr argv)`
