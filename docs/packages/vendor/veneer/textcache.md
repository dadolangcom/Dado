<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/textcache

package textcache — shaped runs remembered across layouts.

Layout measures text by shaping it (text.TextSystem.shape: HarfBuzz,
CoreText or DirectWrite), and a relayout used to shape every text item of
the document again. A `Cache` sits in front of the text system: the answer
of `shape(font, text, options)` depends on nothing else (the font handle
names a face at a size, with its synthesis, for the text system's
lifetime), so it is remembered, keyed by the handle, the options
(small_caps, no_ligatures, language) and the exact text bytes.

Storage is on the heap (it outlives the document's generation arenas) and
bounded: entries go into the *current* generation; when that holds more
than half the byte budget, the older generation is dropped and the current
one becomes the older. A hit in the older generation is copied into the
current one, so what every layout uses stays (LRU-ish, two generations).

A Cache belongs to one text system (handles are that system's): veneer
keeps one per Document, which is always laid out with the same one.

Not a `text.TextSystem` itself: layout keeps the text system it was given and asks the cache through `shape`,
passing the text system along.

## Declarations

21 declarations, 7 public.

* `const i64 DEFAULT_BUDGET = 8388608` — The default byte budget (both generations together): ~8 MB.
* `type Cache` — A shaped-run cache (zero value: empty, enabled, default budget).
* `void shape(^Cache c, ^text.TextSystem ts, i32 font, []const char8 s, text.ShapeOptions o, ^text.GlyphRun out)` — `ts.shape(font, s, o, out)`, answered from the cache when the same…
* `i32 count(^Cache c)` — How many runs are remembered (both generations).
* `void clear(^Cache c)` — Forgets everything (keeps the storage).
* `void reset_stats(^Cache c)` — Zeroes the hit/miss counters.
* `void destroy(^Cache c)` — Gives the storage back (the cache is empty and usable afterwards).
