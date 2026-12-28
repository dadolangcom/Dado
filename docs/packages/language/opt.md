<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# language:opt

The optimizer: IR in, IR out, the same meaning. It sees `ir` and `types` only, never the
checker or the trees. A safety check goes only when it is proved not needed.

## Declarations

133 declarations, 55 public.

* `const u8 T_CHECK = 1` — Where a fact came from, for the counts.
* `const u8 T_BRANCH = 2`
* `const u8 T_LOOP = 4`
* `const u8 T_VALUE = 8`
* `type Term` — A value: node `n` plus `off`.
* `const u8 D_NONE = 0`
* `const u8 D_CMP = 1`
* `const u8 D_NOT = 2`
* `const u8 D_AND = 3`
* `const u8 D_OR = 4`
* `const u8 D_MASK = 5`
* `type Def`
* `type Mark`
* `type Graph`
* `void Graph.free(^self)`
* `u32 fresh(^Graph g, u8 bits, bool sgn)`
* `void start(^Graph g)` — An empty graph holds node 0, which is zero.
* `bool small_const(i64 v)`
* `void define_(^Graph g, u32 n, Def d)`
* `Def def_of(^Graph g, u32 n)`
* `Mark mark(^Graph g)`
* `void forget(^Graph g, Mark m)` — Forgets every fact added after `m`.
* `void add(^Graph g, Term a, Term b, i64 c, u8 tag)` — Adds the fact `a - b <= c`.
* `bool le(^Graph g, Term a, Term b, i64 c, ^u8 tag)` — Whether `a - b <= c` is proved; `tag` gains the sources of the facts used.
* `bool fits_above(^Graph g, Term x, i64 k, u8 bits, ^u8 tag)` — Whether `x + k` (k >= 0) is no more than the greatest value of a type of `bits` value bits.
* `bool fits_below(^Graph g, Term x, i64 k, u8 bits, bool sgn, ^u8 tag)` — Whether `x - k` (k >= 0) is no less than the least value of a type of `bits` value bits.
* `type Row` — One check asked about: where, what kind, and whether it is proved.
* `type Proof`
* `void Proof.free(^self)`
* `void Proof.reset(^self)` — Empty, keeping the room it has.
* `i64 prove(^ir.Fn f, ^types.Types t, ^types.Consts k, u32 func, bool audit, ^ref []Row rows, bool memory = true, ^Scratch sc = nil)` — Removes the proved checks of one function, or with `audit` only reports them in `rows`.
* `const u8 B_LEN = 4` — The `language:check` intrinsic number of a length.
* `type Work` — One function being looked at. Arrays by slot and by op.
* `void Work.free(^self)`
* `void Work.reset(^self)` — Empty, keeping the room it has.
* `type Scratch` — What one run keeps from one function to the next.
* `void Scratch.free(^self)`
* `u8 scalar_of(^types.Types t, ^Scratch s, u32 ty)` — `scalar`, asked once a type; `s` may be nil.
* `u32 shape_of(^types.Types t, u32 ty)` — `ty` through names, qualifiers and `distinct`, or NONE.
* `bool same_type(^types.Types t, u32 a, u32 b)`
* `u32 slot_of(^ir.Fn f, u32 x)` — The slot operand `x` is, whole and local, or NONE.
* `bool by_value(u8 s)` — The intrinsics whose C reads every argument by value; any other may take an address.
* `bool only_computes(u8 s)` — The intrinsics that only compute their answer.
* `bool through_pointer(^ir.Fn f, ^types.Types t, u32 p)` — Whether a path from `p`'s root goes through a pointer, so the root slot itself is not written.
* `void find_off(^ir.Fn f, ^types.Types t, ^Work w)`
* `u32 unwrapped(^types.Types t, u32 ty)` — `ty` without its wrappers, or NONE where a qualifier lets it change unwritten.
* `bool pure_conv(u8 s)` — Whether a conversion only computes its answer.
* `bool writes_memory(^ir.Fn f, []const bool off, u32 i)` — Whether op `i` may write memory a pointer reaches; what is not listed here does.
* `u8 scalar(^types.Types t, u32 ty)` — The prim of a bool, integer, character or float type, or `types.PRIMS`.
* `u64 cut(u64 v, u8 p)` — The low bits of `v` as a value of prim `p`, extended to 64 by its sign.
* `bool const_of(^types.Consts k, u32 x, u8 p, ^u64 v)` — Whether `x` is a constant of prim `p`, its bits in `v`.
* `void compact(^ir.Fn f, ^Work w)` — Drops the ops not kept, and gives every head its new length.
* `type Want` — The passes asked for.
* `void run(^ref []ir.Fn fns, []const bool live, ^types.Types t, ^types.Consts k, const Want want)` — Rewrites the live functions of a checked and analysed program in place; `live` is by function.
* `void audit([]ir.Fn fns, []const bool live, ^types.Types t, ^types.Consts k, ^ref []Row rows)` — Changes nothing: every check `run` would ask about, each with whether it would go.
