<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# core:script/runtime/heap

The lower layer of the script runtime: a heap of reference-counted objects addressed by
32-bit offsets, a two-generation cycle collector, closure cells and the task queue. It knows
no script language.

**The handle.** Every function takes `^Heap` first; the package holds no state. A reference
is a `u32` offset from `base` (0 is null), so no native address is ever stored in script
memory; a deref is `base + offset`, which C reloads after any store it cannot see through.

**`base` never changes while the heap lives.** `create` writes it once and only `destroy`,
which ends the heap, clears it. Nothing else writes it or takes its address, and code that
keeps it in a register relies on that.

**Layout.** An object is `rc: u32`, `gc: u32`, then its payload, 8-byte aligned. `gc` holds
colour (bits 0-1), buffered (2), acyclic (3), size class (4-9), birth epoch (10-15) and type
(16-31).
`retain` and `release` (rc.dado) are the only counting a program writes. **A move is not free:**
a program that stores a reference it held into an object, and so drops both the `retain` and
the `release`, calls `moved` on it, or a cycle entered only that way is never found. A store
into another local or a return needs nothing.

Blocks up to 64 KiB come from size-class free lists; larger ones are page spans, coalesced
when freed. Small blocks are never given back to the span list.

One heap belongs to one thread.

## Declarations

146 declarations, 96 public.

* `@const u32 DEPTH_MAX = 4000` — How deep calls may go.
* `const i32 DEPTH = 7` — The failure code of a call past DEPTH_MAX.
* `const u32 TRACE = 12` — How many sites a raise keeps: its own and the innermost callers'.
* `!void enter(^Heap h, u32 site)` — Enters a call made at `site`. A call that fails has not entered. Every return of an entered…
* `void leave(^Heap h)`
* `void raise_at(^Heap h, u32 site)` — Keeps where a failure is first raised: `site`, then the callers', innermost first.
* `@const i64 TRIGGER = 5000`
* `@const i64 TRIGGER_BYTES = 8388608`
* `@const i64 MAJOR_FLOOR = 200000`
* `void possible_root(^Heap h, u32 o)`
* `void collect(^Heap h, bool full)` — Collects the young generation, or with `full` everything.
* `void collect_all(^Heap h)` — Every cycle there is, and the lists emptied of the dead.
* `@macro rawptr memcpy(rawptr dst, rawptr src, #c.size_t n)`
* `@macro rawptr memmove(rawptr dst, rawptr src, #c.size_t n)`
* `@macro rawptr memset(rawptr dst, #c.int byte, #c.size_t n)`
* `@macro void ASAN_POISON_MEMORY_REGION(rawptr at, #c.size_t n)`
* `@macro void ASAN_UNPOISON_MEMORY_REGION(rawptr at, #c.size_t n)`
* `@const bool SEPARATE = false` — Every block on its own, between poisoned gaps and never reused: the address sanitizer sees…
* `@const bool STRESS = false` — Collect at almost every allocation. `-D heap.STRESS=true`.
* `const i32 MEMORY = 1`
* `const i32 TYPES = 6` — More object types than a header can name.
* `const u32 HEADER = 8`
* `const u32 SMALL_MAX = 65536`
* `type Head`
* `const u32 COLOR = 3`
* `const u32 BUFFERED = 4`
* `const u32 CLASS_SHIFT = 4`
* `const u32 CLASS_MASK = 63`
* `const u32 EPOCH_SHIFT = 10`
* `const u32 EPOCH_MASK = 63`
* `const u32 TYPE_SHIFT = 16`
* `const u32 TYPE_MAX = 65535`
* `const u32 LEAF = 0` — How a type's references are found.
* `const u32 SLOTS = 1`
* `const u32 CUSTOM = 2`
* `const u32 ANY_SLOT = 0x80000000` — A SLOTS offset with this bit is of an 8-byte `any` word, a reference only when tagged as one.
* `type TypeInfo` — One object type. A SLOTS type's references are at the `nslots` payload byte offsets from…
* `type Span: (u32 off, u32 size)`
* `type Stack` — A growable stack of references in host memory, not counted against the heap's limit.
* `type Stats`
* `type Heap`
* `^Head header(^Heap h, u32 o)`
* `u32 type_of(^Heap h, u32 o)`
* `rawptr body(^Heap h, u32 o)` — The payload's address. It is valid until `o` is freed: blocks never move.
* `u32 load32(^Heap h, u32 at)`
* `void store32(^Heap h, u32 at, u32 v)`
* `!void create(^Heap h, u64 limit)` — Makes `h` a heap of at most `limit` bytes (rounded to pages, below 4 GB). The first page is…
* `void destroy(^Heap h)` — Ends the heap, whatever is still in it, and leaves `h` zero.
* `!u32 register(^Heap h, TypeInfo t)` — Adds a type and answers its number, 1 up to 65535, in the order of the calls.
* `!u32 register_slots(^Heap h, bool acyclic, []const u32 at)` — A type whose references are `u32` words at the payload offsets `at`.
* `!void within(^Heap h, i64 bytes)` — Fails when a host buffer of `bytes` would be larger than the whole heap may be: text built…
* `void push(^Stack s, u32 o)`
* `u32 pop(^Stack s)`
* `u32 class_of(u32 n)` — The size class of a block of `n` bytes, header included, up to SMALL_MAX. A compiler's…
* `u32 class_size(u32 c)`
* `u32 good_size(u32 n)` — The bytes a block asked for with `n` really holds.
* `!u32 raw_alloc(^Heap h, u32 n)` — Bytes with no header, which the caller frees with the same `n`. Uninitialised. A full heap…
* `void inject(^Heap h, i64 k, bool stays)` — For tests: the `k`th allocation from now fails MEMORY, and with `stays` every later one too.
* `void raw_free(^Heap h, u32 off, u32 n)`
* `u32 tag_of(^Heap h, u32 t)` — The type and colour bits of a new object of type `t`. A compiler knows both.
* `u32 tag_for(u32 t, bool acyclic)` — The same from what the type was registered with, so that it folds to a constant.
* `!u32 alloc_class(^Heap h, u32 cls, u32 tag)` — The inline path of allocation, for a size class and tag the caller has as constants: pop a…
* `!u32 alloc_partial(^Heap h, u32 t, u32 payload, u32 zeroed)` — An object of type `t` with `payload` bytes of which the first `zeroed` are cleared, holding…
* `!u32 alloc(^Heap h, u32 t, u32 payload)` — An object of type `t` with `payload` zeroed bytes. A safe point.
* `u32 capacity(^Heap h, u32 o)` — The payload bytes `o` can hold.
* `void free_object(^Heap h, u32 o)` — Returns the object's own block; its raw blocks are `dispose`'s.
* `void copy_bytes(^Heap h, u32 to, u32 from, u32 n)`
* `const u32 BLACK = 0` — Colours. PURPLE is a candidate root; `retain` clears its bit, which changes no other colour.
* `const u32 PURPLE = 1`
* `const u32 GRAY = 2`
* `const u32 GREEN = 8` — Set for life on an object of an acyclic type, which is never traced.
* `void retain(^Heap h, u32 o)` — No branch past the null test: the count, and a candidate is black again.
* `void moved(^Heap h, u32 o)` — A reference that came to be stored in an object with no count changed: a move. Whoever held it…
* `void release(^Heap h, u32 o)` — The count; a call only at zero, or for a black survivor, which may be a cycle's root. An…
* `void child(^Heap h, u32 c)` — Called by a CUSTOM type's `trace` for each reference it holds.
* `void children(^Heap h, u32 o)` — Appends the references `o` holds to `h^.kids`.
* `const u32 T_TASK = 1` — The task type, registered by `create`; a program's types follow it.
* `const u32 FIRST_USER = 2`
* `const u32 PENDING = 0`
* `const u32 DONE = 1`
* `const u32 FAILED = 2`
* `type Task` — The payload of a task object. `frame` and `result_ref` are counted references; `result` is…
* `^Task task_at(^Heap h, u32 t)`
* `!void register_own(^Heap h)`
* `u32 resumable(^Heap h, void(^Heap, u32) resume)` — Registers a resume function and answers its number.
* `!u32 task_new(^Heap h, u32 resume, u32 frame)` — A task over `frame` (borrowed). The caller holds the answer and runs it to its first…
* `void enqueue(^Heap h, u32 t)` — Puts a task at the end of the queue, which takes its own count.
* `!void task_await(^Heap h, u32 self, u32 other)` — `await other` in `self`: always suspends, as a promise does.
* `void task_settle(^Heap h, u32 task, u32 state, u64 result, u32 result_ref)` — Settles a task with a plain word and a reference (borrowed, or 0) and queues its waiters.
* `void drop_queue(^Heap h)` — Forgets every queued task, unrun: for a VM being stopped or torn down.
* `void run(^Heap h)` — Runs until the queue is empty.
* `bool held_back(^Heap h, u32 o)` — True while a verify holds `o`, which was freed and must keep its block until the end.
* `!void verify_begin(^Heap h)`
* `void verify_end(^Heap h)` — Ends it, freeing what was held back.
* `void suspect(^Heap h, u32 o)` — Puts `o` in the set. An acyclic object is never part of it.
* `i64 verify_slice(^Heap h, []const u32 set, i64 from, i64 budget)` — One slice: closures of `set[from..]` until `budget` objects are taken, then judged together.
