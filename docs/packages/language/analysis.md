<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# language:analysis

LNT0825: a package-level channel walked from two thread roots (the entry
point, and each function handed to `threads.spawn`), unless released.

## Declarations

862 declarations, 34 public.

* `void consumers(^check.World w)`
* `[]const char8 closing_words(^check.World w, u32 file, u32 ty, []const char8 at, i32 depth = 0)` — How help spells closing the value of `ty` written `at`: its `destroy()`, else a `#delete` of…
* `type Fails`
* `void fail_codes(^check.World w)`
* `type Flow`
* `Flow flow(^ir.Fn f, i64 bits, rawptr ctx, void(rawptr, ^Flow, u32, ^ref []u64) step)`
* `void done(^Flow fl)`
* `bool has(^ref []u64 s, i64 i)` — Bit `i` of a state (fact bits start at 1).
* `void set(^ref []u64 s, i64 i, bool on)`
* `void must_bit(^Flow fl, i64 i)`
* `bool reached(^ref []u64 s)`
* `ref []u64 entry(^Flow fl)`
* `void join(^Flow fl, ^ref []u64 into, ^ref []u64 s)`
* `bool walk(^Flow fl, ^ref []u64 s)` — The whole body from `s`; answers whether its end is reached.
* `type ListProof`
* `void ListProof.name_bodies(^self, ^check.World w)`
* `void ListProof.free(^self)`
* `bool may_write(^check.World w, ^ListProof p, u32 fi, u32 param)` — Whether body `fi` may write through its parameter `param`. A question still being answered…
* `type Own`
* `type Sum` — `fi` moves the block at `j^` + `sfx[lo..<hi]`; with `i` set, it then uses parameter `i`.
* `type GSum` — Body `fi`'s global summary entry; `G_*` is its kind (move, answer, into, holds).
* `void own(^check.World w)`
* `const u32 ALL_FIELDS = 0xFFFFFFFE`
* `void raises(^check.World w)`
* `void prune(^check.World w)`
* `bool falls(^ir.Fn f)` — Whether control reaches the end of `f`'s body.
* `type Settle`
* `Settle settler(^check.World w)`
* `u32 next(^Settle q)` — The next body to visit, or NONE when every summary has settled.
* `void settled(^Settle q)`
* `void changed(^Settle q, u32 fi)`
* `void hosted_headers(^check.World w)`
* `void no_arm_for_target(^check.World w)` — WRN0923 (Rust's `no_arm_for_target`): on `#WINDOWS`, each live package with a…
* `void web_spawns(^check.World w)` — ERR1033 on each `threads.spawn` a live body writes, or one outside every…
