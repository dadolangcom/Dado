# Ownership: who frees what
Read this when you turn on the check, or see LNT083x.

A `ref` (from `#make`, `#new`, `#copy`, `#format`, or a call answering one) and a map own a block. A slice or pointer never does.

**Nothing is checked unless asked.** Put `@ownership(full)` above `package` (one level per package), or pass `--ownership=full`. Levels: `off` (the default), `check` (only a local `ref` that leaks, LNT0831), `closure` (more for locals and parameters, and any use after a move), `full` (every owner, including fields, lists, maps and arenas).

Write it in every package you create; leave a person's existing package alone unless asked.

**It covers your package, not its imports.** An imported package is checked only if it declares a level itself, so its leaks are not reported to you. Passing it a `ref` by value counts as handing it over, even if that code only reads it and drops it: the check is satisfied and the block leaks. The signature does not show which; where it matters, read its source. What it answers you as a `ref`, or inside a record, you must close.

**At `full`: one owner, closed on every way out**, an early `return`, `fail` or `try` included. Closing: `#delete`, returning it, storing it in something that outlives you, or handing it to a function that takes it. `defer` right after making it covers every way out.

```dado
type Bag:
    ref []i32 items
    void destroy(^self):
        #delete(self^.items)

Bag bag():
    Bag b
    b.items = #append(b.items, 1)
    return b                      // moved to the caller

i64 use_bag():
    Bag b = bag()
    defer b.destroy()             // your own closer counts
    return #len(b.items)
```

**Lists and maps of owners:** close the elements first.

```dado
void names():
    ref []ref []char8 list = #make([]ref []char8, 0)
    list = #append(list, #format("a"))
    for &e in list:               // not `for e in`: that is a lent copy
        #delete(e^)
    #delete(list)

    {i32: ref []char8} m = {}
    m[1] = #format("b")
    for k, _ in m:
        (ref []char8 v, _) = m[k]
        #delete(v)
    #delete(m)
```

**Moving.** `ref` assigned, or passed by value, moves: the source is dead until rebound. At `full`, a record passed by value moves too. A reader takes `[]const T`, or `const Bag b` (a large record by pointer, `^const Bag`, else LNT0613).

```dado fails=LNT0832
i64 eat(ref []i32 v):
    i64 n = #len(v)
    #delete(v)
    return n

i64 twice():
    ref []i32 xs = #make([]i32, 3)
    return eat(xs) + eat(xs)
```

**Removing an owner from a list:** swap it to the end, close it there, cut.

```dado
type Item:
    ref []i32 data

private ref []Item items    // a global

void remove(i64 i):
    i64 last = #len(items) - 1
    (items[i], items[last]) = (items[last], items[i])
    #delete(items[last].data)
    #truncate(items, last)

void reload():
    for &e in items:
        #delete(e^.data)
    #delete(items)          // before the first store too: empty or not, a global or field "owns"
    items = #make([]Item, 0)
```

Without that `#delete`, the store is LNT0836. On `nil` it does nothing.

## The codes, and the honest repair

| Code | Means | Do |
|---|---|---|
| LNT0831 | a block is lost on some way out, unnamed temporaries too | `defer #delete`, or return it |
| LNT0832 | used after it moved | make the callee take `[]const T` or `const`; `#copy` only if two owners are meant |
| LNT0833 | freeing or moving what was only lent | free it where it is owned; loop with `for &e` and `e^` |
| LNT0834 | a by-value `ref` parameter the callee drops | read only: take a view. Keeping: store or return it |
| LNT0835 | moved out through a pointer, place left dead | set it to `nil` or refill it |
| LNT0836 | overwritten while still owning | `#delete` first, or `x = #append(x, v)` |
| LNT0837 | a field or element still owns | close it first |
| LNT0838 | used after its arena was released, or arena never released | `defer arena.destroy`; do not let the block leave |

## What passing does not mean

A clean check says each block has one end. It says nothing about **when**, so do not trust it for that. These wrong programs pass at `full`, with no warning, and read wrong data:

- a function returns, without `#return`, a result it made inside its own scratch frame;
- a `ref` or view set inside a frame is read after the frame closed.

A long-lived arena that grows for ever passes too. See `dado agent memory`.
