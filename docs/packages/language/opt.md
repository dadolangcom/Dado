<!-- dadoc 1.0.0-rc.11.2 -->
<!-- self-hosted (tools/dadoc) -->
# language:opt

The optimizer: IR in, IR out, the same meaning. It sees `ir` and `types` only, never the
checker or the trees. A safety check goes only when it is proved not needed.

## Declarations

2 declarations, 2 public.

* `type Want` — The passes asked for.
* `void run(^ref []ir.Fn fns, []const bool live, ^types.Types t, ^types.Consts k, const Want want)` — Rewrites the live functions of a checked and analysed program in place; `live` is by function.
