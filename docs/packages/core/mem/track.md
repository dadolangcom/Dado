<!-- dadoc 1.0.0-rc.11.2 -->
<!-- self-hosted (tools/dadoc) -->
# core:mem/track

core:mem/track — a counting wrapper around another allocator, behind the
allocator interface.

    import "core:mem"
    import "core:mem/libc"
    import "core:mem/track"

    track.Tracker t = track.over(libc.allocator())
    using track.allocator(&t):
        ref []i32 xs = #make([]i32, 100)
        ...
    track.report(&t, 10)
    track.destroy(&t)

The tracker forwards every call to the allocator it wraps, unchanged: what
an allocation returns is what the backing answered. What it adds is the
count — live bytes and blocks, the peak of each, a running total of allocs,
resizes, frees, failures and bad frees, per-site totals, and, through
`mark`, a snapshot of the live totals at named points of a run. It is the
Dado counterpart of Odin's tracking allocator: a library, behind the same
two words every allocator is, that makes a compile say where its memory is
at each phase.

## What it does with each mode

    Alloc     forward; count a live block (bytes, blocks, peak, site)
    Resize    forward; drop the old entry, count the new (the difference
              moves `live_bytes`); a resize of an `old` the tracker never
              saw is a bad free
    Free      forward; drop the entry; a free of an address not in the
              table — a double free, or a block minted by the backing
              directly — is a bad free and still forwarded, never a trap
    FreeAll   forward; clear the table and zero the live totals (the
              backing has taken everything back)

## Sites

A site groups bytes by where they were asked for. With `detail` off (the
default) the site is the **size class** — the bit length of the size — so a
report still shows where bytes cluster. `track.detail(&t, true)` turns on
per-call-site tracking: each allocation hashes its `#trace()` (skipping the
allocator's own frame) into a site id and keeps the first-seen text of that
site. The trace list is minted on the backing and deleted at once, so the
tracker never tracks itself; a guard flag stops re-entry if the trace
allocates. In a build without the full call stack `#trace()` answers one
element and every allocation shares one site — `report` says so.

## Thread-safety

**Single-threaded.** One `Tracker` belongs to one thread at a time. dadoc's
allocating phases are one thread; if that is ever not true, the counters
here race.

## Declarations

37 declarations, 9 public.

* `type Stats` — The counters a tracker keeps. `peak_*` is the high-water mark of the live…
* `type Tracker` — The tracker. Its tables live on the **backing** allocator, never on the…
* `Tracker over((mem.Proc proc, rawptr data) backing)` — Wrap `backing`; start with no blocks. The tables begin empty and are minted…
* `(mem.Proc proc, rawptr data) allocator(^Tracker t)` — The allocator for `t`. The tracker is the allocator's `data`, borrowed by…
* `void detail(^Tracker t, bool on)` — Turn per-call-site tracking on or off. Off (the default) groups by size…
* `Stats stats(^const Tracker t)` — The counters, as the public `Stats`.
* `void mark(^Tracker t, []const char8 label)` — Remember the live totals under `label` (a copy is taken on the backing).
* `void report(^const Tracker t, i64 top)` — The summary line, the `top` sites by live bytes, and every `mark`, to…
* `void destroy(^Tracker t)` — Free the tracker's own tables — the block table, the site texts, the mark…
