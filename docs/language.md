<!-- The hand-written half of the language documentation.
     This file is the arc. The sections it declares as slots are filled from
     the `//@` blocks in docs/language-src (written beside the first compiler's
     code until the port moved them), by
     `dado doc docs/language-src --ext .md --spine docs/spine.md -o docs/language.md`.
     A slot declared here that nothing fills, or a block addressed to a slot
     this file does not declare, is a refusal: nothing is written. -->

# Dado, and why it is shaped this way

This is the arc. It explains **why** the language is as it is, in an order a
person can read from the top, and it is hand-written because no code implements
an argument.

Everything under a heading below that describes a *feature* is gathered out of
the compiler — from a comment block sitting beside the code that implements it.
So the narrative and the details are maintained in different places, on purpose:
an argument is edited when somebody changes their mind, and a detail is edited
when somebody changes the code, and those are almost never the same day.

**The compiler is still the specification.** Where this document and `dadoc`
disagree, `dadoc` is right, and the disagreement is a defect in this document.

## There is no specification here, and that is deliberate

Several existed. A specification, a guide, a surface map, four design analyses
and a milestone board. Each described the compiler accurately at some past
moment. Each drifted. And in at least one case a reader trusted one and changed
the code to match the prose instead of the other way round — which is the
failure this whole arrangement exists to prevent.

So the three places the language is written down are all derived from the
compiler and all gated: `dadoc --explain ERR0504` for the rule behind any
diagnostic, `dadoc --emit=lexicon` for the rosters, and the worked examples under
`tests/cases/` and `corpus/`, every one of which is compiled and run.

This document is a fourth, and it is the one that could drift. Two things hold
it: the feature prose lives beside the code, four lines from the thing it
describes rather than in another directory; and a gate step refuses a block that
names a word, a compiler name or a diagnostic code the compiler does not have,
and compiles every sample in one.

That is not the same as being derived. It is what is available for prose, and
the difference is stated here rather than papered over.

## Names carry sigils so that nothing collides

Three closed namespaces, and each exists so that a program and the compiler can
never be reaching for the same word.

The first is the compiler's own, and it splits by case in a way worth
understanding before any of the rest.

### The `#` sigil splits by case, and the split is one-way

One sigil, two populations, told apart by the first ASCII letter after
the `#` and by nothing else at all.

An upper-case name — `#OS`, `#ARCH`, `#TRIPLE`, `#X86_64` — is
compile-time-known, and that guarantee has two visible edges. It is
eligible in a `when`, and it is refused as a `switch` scrutinee
(`ERR0708`), because a `switch` compares at run time whatever it selects
on, and selecting on something the compiler already knew is a mistake
worth naming rather than code worth emitting. The promise is about
*when* an answer is known, not about which construct may ask for it:
`#LEN` is upper-case, and a `when` folds before any type exists, so
`#LEN` has nothing to answer a `when` with. What it answers everywhere
else is a number with no type of its own, which takes the type its
position wants exactly as an integer literal does.

A lower-case name — `#default`, `#soa`, `#no_bounds` — says only that
the compiler owns the spelling. It promises nothing about compile time,
which is exactly why a lower-case name in a `when` condition is
`ERR0917`.

**The promise runs one way.** Upper case carries it; lower case carries
none, and nothing is carved out for a layout tag, an allocation verb or
a run-time name. An exception admitted on day one is an exception
forever, and what refusing one buys is a rule a reader holds in one go.

The **first** letter decides, so `#UNKNOWN_OS` and `#X86_64` are not
questions about underscores and digits, and a name carrying no letter
falls to the lower half — the upper half is the half that makes a claim.

Neither half is overridable by a build define. `-D` replaces the
initializer of a declaration a program wrote, and no program writes a
`#` name. The override is `--target=`, and it changes the *answer* the
toolchain gave rather than the name: cross-compiling moves what `#OS`
says without moving what `#OS` is.

### A name the compiler owns is read in one place

The lower half of the sigil is not a namespace a program can reach into.
Every such name is registered with the one grammatical position it may
be written in, and a position is a claim about **where the parser reads
the name**, not about what the name means.

So `#default` is written where a value goes; `#len` is written with its
arguments; `#soa` is written in front of the type it qualifies;
`#no_bounds` is written in front of the operand whose check it drops;
`#any` is written after a parameter's `..`, where the element type goes.
Each of those is a different production, and a name registered for one
is refused by name in the others. `#soa` where a value goes resolves to
nothing whatever — and that is the position's meaning rather than a gap
in it.

The cost is stated: two shapes a reader would call "the same kind of
name" need two registrations, and a name written somewhere no `#` name
could be written before costs a grammar production as well as a row.
What is bought is that no name can be accepted in a place nobody agreed
to, which is what an open position plus a lookup that decides afterwards
gives away.

**There is no second resolution path.** The `where` predicate words —
`#has_eq`, `#is_key`, `#is_declared` and the rest — are ordinary rows of
the same roster with a position of their own, not a separate vocabulary
some second lookup would have to know about.

### One roster, keyed by spelling

Every name the compiler owns resolves through a single table, and that
table is keyed by spelling and says nothing about case. `#LEN` sits on
it beside `#len`; whoever wants one population asks the case rule
separately. The count is the table's length and is written in no
sentence anywhere, here included, because a sentence with a number in it
is a thing that goes stale quietly.

Adding a name is three steps and there is no fourth: say what it means,
add the row carrying its spelling and its position, then wire the arm
the compiler now refuses to build without. The middle step is what makes
the third unskippable — a row that introduces a name stops the build
until something says what the name does — so there is no way to register
a spelling and forget to implement it.

**A sigil is a promise that a name stays the compiler's**, which is why
names on their way *out* of the compiler must never be sigilled on the
way. The two printing verbs are absent from this table for that reason:
`core:fmt` declares them, and a row here would have claimed them for the
compiler permanently. A positional statement word is absent for the
other reason — no name ever reaches the lookup.


The second is the set of attributes, and the thing to notice is that it is
**registered** rather than open. An open attribute namespace is the shape that
grows into a macro system, one convenience at a time, and each addition is
individually reasonable.

### `@` is a registered set, not an open one

There are ten `@` attributes — `@const`, `@test`, `@c`, `@incomplete`,
`@align`, `@symbol`, `@macro`, `@c_body`, `@freestanding` and
`@thread_local` — and a program has no way to write an eleventh. An
unknown `@name` is not an extension point: it is `ERR0418`, refused by
name, with the ten listed back at whoever wrote it.

**An open namespace was available and was not wanted.** A mechanism a
program may extend has to decide what an unrecognised attribute means,
and both answers are bad. Ignore it and a misspelling is silent, so a
program that asked for something and got nothing looks exactly like one
that asked for nothing. Honour it and the compiler has agreed to
something nobody implemented, which is worse, because it will be found
by the C compiler or by nobody.

The second reason is narrower and sharper: an open `@` is the door
arbitrary C walks in through. That is why `@symbol` — the one member
that is itself a mechanism — takes a *registered word* and not text. It
is a second registry one level in rather than a hole in this one, so a
further symbol property is still a deliberate act, just a cheaper one.

The cost is real and is the one chosen: a new attribute is an edit to
the compiler, so nobody can add one from a library. In exchange the set
is enumerated in exactly one place — the table this arm reads — which
is what lets the refusal name the whole family, and an editor describe
each member, with no second list to fall out of step with it.

### A `@c` position is not a family member

`@c("…")` is one member of the set, and it is written in four places: a
`foreign` slot's, between its type and its name; a `foreign` `type`'s
own, after the keyword; a `foreign` enumerator's, before its name; and a
`foreign` function's, between its return type and its name.

Those four are **positions**, and positions are not members. The family
is listed once, where the refusal is raised, and each acceptor reads the
one spelling out of that list. The separation is what lets a fifth place
be opened without opening the set: adding a position is an acceptor,
adding a member is a registration, and only the second widens what a
program may write. The count in the refusal stays ten either way.

Every `@` an acceptor does not claim is handed **back**, unconsumed, to
the arm that owns the list. So `@foo` in a slot, and a `@c` written in a
native `type` body where no C name belongs, both arrive at the one
message that names the ten. One `@` is answered once, and no position
grows a second opinion about the family.

What each position *admits* still differs, because C spells a member and
a type differently: an enumerator or a slot takes a plain C identifier,
where a type may also take a tag word and a name. A spelling C could not
have given is `ERR1014`, reported at the string itself, since the
alternative is a C error on a line nobody typed.

### What earns a place in the set

A member is added when a property of the emitted C cannot be stated in
Dado's own types and the C compiler has to be told it directly — and when
its absence is a **defect** rather than a missed optimisation. That is
the bar `@symbol` was admitted under: a function reporting its own frame
address is wrong if it is inlined, and no Dado type says so.

A convenience, a hint, or a switch a program could have written as
ordinary code earns nothing. `@align` is a member because C11's
alignment specifier stands on declarations Dado has no other way to
describe. `@incomplete` is one because Dado never reads the header, so it
cannot derive whether a bodiless `foreign` `type` is one C can size; the
fact has to be declared, and a declared fact needs a spelling.

**None of these words is reserved.** The `@` makes the position
unambiguous by itself, so a declaration spelled `i32 align = 8` and a
call spelled `align(x)` both stay ordinary code, and the whole set costs
the language not one identifier. That is what the sigil is for, and it
is why growing the set by one is cheap for every program and expensive
for the compiler — which is the direction this trade was deliberately
taken in.


The third, `$`, binds a generic parameter. It can only ever *bind* — it never
begins a name — which is what lets the parser tell a binder from a literal
without lookahead.

## Everything is a tuple

This is the axiom, and almost every other decision in the type system is a
consequence of it rather than a separate choice. Read it before reading about
any particular type, because otherwise each one looks like a special case and
none of them are.

### Everything is a tuple

Function arguments, structs, arrays, unions, enums and multiple returns
are one construct, and that is the axiom the rest of the model is
derived from. A language carrying six of them owes six answers to
equality, to layout, to destructuring and to what a generic binding may
stand for, and gets them out of step — which is where most of a type
system's special cases come from. There is one answer here because
there is one thing to answer about.

**A one-slot tuple is strictly its element**, collapsed at construction
rather than seen through by every reader afterwards. So no one-slot
wrapper exists to be compared, dumped or mangled two ways, and a
declaration of one named position over an `i32` *is* `i32`. Keeping the
wrapper and teaching each consumer to erase it writes one rule into
dozens of places and gets it wrong in one of them. The collapse is of
what is *made* a one-slot tuple: a declaration of one position, a
one-element literal such as `["a"]`, and a name whose type is inferred
from either. A type **written** `[1]T` is not made that way, and is an
array of one (below).

**The one name a one-slot declaration gives names the whole element**,
there being nothing else for it to name. With `type Outer: (Inner r)`,
`o.r` is the `Outer` seen as its `Inner`: `o.r.a` is the element's
slot `a`, `o.r = v` stores the whole value, and `o.a` reads the same
slot, since `Outer` is `Inner`. A slot holding a `ref T` or a `^T`
names the reference, and reached through a pointer it still does:
with `type W: (^Stream s)`, a `^W` is a pointer to a pointer, and
`p.s` (a `^self` method's `self.s` among them) dereferences once, to
the `W`, where `p.n` goes on to the `Stream`'s own slot `n`.

```dado
type Cfg: ([4]f64 thickness)

// thickness is the whole [4]f64, so a computed subscript reaches
// every element.
public f64 at(Cfg c, i64 e):
    return c.thickness[e]
```

**An array is a tuple whose slots share a type.** `TypeArena::array` is
`TypeArena::tuple` over N copies of one id and nothing else, so `[N]T`
is not a second kind of type with rules of its own: `[0]T` is the
empty tuple, and a written `[1]T` is a tuple of one slot that the
collapse above leaves alone, since it was written as an array.

Being subscriptable is then a consequence and not a grant. Every slot
is the same width, so slot k sits k widths from the front and a
computed subscript is arithmetic the layout has already licensed. A
declaration whose slots differ has no such spacing, which is the whole
of why it is not subscriptable — the refusal falls out of the model
instead of sitting beside it as a rule.

```dado
type Rgb: (f32 r, f32 g, f32 b)

// One declaration, both reads: Rgb is [3]f32, so a written name and a
// computed subscript reach the same three slots.
public f32 channel(Rgb c, i32 i):
    return c.r + c[i]
```

**Under `#soa` a position is a lane.** `#soa` over `[N]E` holds one run
per slot of `E`, so where `E` is itself a run, position k of element i
is lane k at i: `c[i][k] = v`, `c[i][k] += v` and `&c[i][k]` reach
that lane exactly as `c[i].x` does, at a written position or a computed
one. What the layout does not have is the element in one piece, so
`&c[i]`, a window `c[i][a..<b]` and `for &x in c[i]` are refused
(`ERR0522`), and `c[i]` as a value is a copy gathered out of the lanes.

**The cost is paid in the emitted name.** A mangled name spells every
slot, so twenty of a six-slot declaration mangles to 612 characters and
has to be cut back to the 63 C guarantees, with a hash on the end to
keep two long names from becoming one.

**A written `[1]T` is an array of one, and does not collapse.** A type
spelled `[1]u32` is one `u32` slot held as an array, so it is
subscripted `one[0]`, windowed `one[:]`, walked and passed where a
`[1]u32` is wanted, as `[2]u32` is, and it is not a `u32`: a `u32` is
not a `[1]u32`, nor the reverse. It is so for every `T`, so `[1][]const char8
s` is an array holding one string. The one-slot collapse stays for what
is *made* a one-slot tuple: a declaration of one position, a literal of
one element — `["a"]` is the string — and a name whose type is inferred
from either, which are still their element.

```dado
package doc_sample

private i64 count([]const u32 xs):
    return #len(xs)

public i64 counted():
    [1]u32 one
    return count(one[:])
```


The immediate consequence is about **names**, and it is the one that surprises
people: a slot's name is a view over a shape rather than part of the shape's
identity.

### A name is a view, not identity

Slot names take no part in type identity. A declaration that gives its
positions letters and an anonymous one of the same slots are **one type**,
one arena entry and one emitted C struct: nothing about the name was ever
stored in the shape, so `TypeArena::equal` has nothing to compare. A dump
under `--emit=types` prints both as the bare shape, which is the honest
rendering rather than a lossy one.

**This is the tuple axiom paying out, not a second decision.** Were naming
a position to make a new type, a declaration of three `f32` positions would
stop being the array of three and stop being subscriptable, and the one
construct would have quietly become two. Names are therefore held beside
the shape and handed to a rendering when one asks — which is what
`SlotNames` is: a borrowed function from a declared name to one string per
slot, owned by the crate that knows which declaration is in hand rather
than copied into the arena, where it would be a second copy to go stale.

**The cost is that Dado → C → Dado is not an identity, and the loss is
real.** A declaration whose slots differ survives: `(i32 id, f32 w, u8 t)`
emits a struct of three named members and comes back spelled as written.
One whose slots share a type does not. `(f32 x, f32 y)` emits
`struct { float s[2]; }` and returns as `([2]f32 s)` — because that shape
*is* the array of two, and a struct of two named members has nothing a
computed subscript could reach.

Two repairs were measured and both fail: an overlay through an anonymous
union compiles and the binding generator cannot read it, and taking the
address of the first member and walking is undefined behaviour. So the
loss is stated instead of patched. **Signatures are an identity** — name,
count, order, widths and parameter spellings all return unchanged — and a
declaration is exactly where the round trip stops being one.

### Writing several axes

`x y z w` and `r g b a` are the axes of a shape, its positions 0 to 3,
whatever its slots are called; `v.zx` reads a new tuple of two of them.
Wherever one axis can be assigned, several can: `c.rgb = v` stores one
value per axis in the order written, so `c.zx = (a, b)` puts `a` in `z`.

```dado
package doc_sample

public [4]f32 brighten([4]f32 colour):
    [4]f32 c = colour
    c.rgb *= 1.5        // a single number on the right works
    c.xy = c.yx         // a swap
    return c
```

The place is worked out first, its index checked once, then the whole
right side, then the stores: `n[f()].xyz = g()` runs `f` then `g`, an
index fault or a failed `try` changes nothing, and `c.xy = c.yx` swaps.
The rules of reading hold (one vocabulary, `ERR0516`; a view that
contradicts the axes, `ERR0517`). Refused besides: an axis named twice
(`c.xx = …`), a right side with another number of slots (`c.rgb = 0.5`),
a constant or a value made where it is written, `&c.xy`, several axes as
one place of `(c.xy, n) = …`, and an axis that owns what it holds (a
`ref` or a map), which is assigned on its own. DadoScript writes several
axes where it reads them, of a tuple with no declaration of its own; a
Dado declaration's slots it reaches by name.

### A type is built from one value per slot

A type of two slots or more is built by calling it with one value per
slot: `Vec2(1, 2)` for `type Vec2: f32 x, f32 y`. It is the literal
`(1, 2)` written where a `Vec2` is wanted, so each value enters its
slot as an assignment would — a literal adapts, an `int` or a `float`
adapts to the slot's width, an explicit width only widens, and a
change of kind is written (`Vec2(f32(n), 0)`). The slots may be named
instead, as a call's parameters are: `Vec2(y: 2, x: 1)`, every slot
named once and none passed by position beside them. A wrong count is
`ERR0601`, naming the slots.

```dado
package doc_sample

type Vec2:
    f32 x
    f32 y

distinct type Metres: Vec2

public Vec2 half(Vec2 v):
    return Vec2(y: v.y / 2, x: v.x / 2)

public Metres origin():
    return Metres(0, 0)
```

A `distinct` type over a shape, a fixed array's name (`type Pair:
[2]f32`, `Pair(1, 2)`), a nested shape and a `foreign` struct are
built the same way, and a constant may be one, its slots passed in
order. **One value is still a conversion:** `Vec2(q)` converts a
`(f32, f32) q`, and a type of one slot is never built from several.
A union is not built from slots either — `Shape(c)` picks the member
by the value's type — and an enum is not a shape of slots.

### What a view may not outlive

A pointer, a window and a trait value are **views**: Dado did not allocate
what they name and does not keep it alive. So a view is refused wherever
it could outlive its storage, and the compiler follows it to find out —
through names, tuple slots, either arm of a conditional, and calls.

**Storage on a frame** — a local, a by-value parameter, a loop or block
binding — is not returned, not stored through a parameter or into a
package variable, not appended into a handle either reaches, not handed
to a function that keeps it, and not read after the block that declared it
ends (ERR0826; `#stack` storage the same, ERR0821). A function that keeps
a copy of what a pointer points at (`kept = f^`) keeps the copy's views
and not the pointer, so handing it `&b` is refused only when what `b`
holds points at this frame, and so is handing it a pointer local bound
to `&b` and neither assigned nor addressed since (`^const F p = &b;
keep(p)`); what `b` holds counts what was stored into it through
another pointer to it, a pointer to that pointer (`^^F qq = &q;
qq^.rows = local[:]`) included, and what the function itself stores
through its pointer before keeping the copy (`f.rows = r` ahead of
`kept = f^`); through any other pointer, what was stored through that
pointer counts too. Where `b` may have come to point at this frame
through a write the compiler cannot follow — `&b` handed beside a view of
the frame to a function value or a `foreign` function, or a view of the
frame stored through a pointer converted from `rawptr` — handing `&b`
(or such a pointer local) to a function that keeps a copy is warned of (WRN0826),
not refused. Storing through a pointer to package
storage, `put(&f, &SLOT)`, is storing in package storage. **A block behind a
`ref` or a map** is not read through a view after anything that may move
or free it — `#append`, `#resize`, `#reserve`, `#delete`, an insert,
rebinding the handle, or a call whose body grows or frees it — and a
growth whose answer goes to another place (`ys = #append(xs, v)`) leaves
the run it was handed stale as well, as below; a
`defer` counts where it runs, at the scope's exit. **A read the compiler
can prove bad is refused** (ERR0803), and only one that meets every one
of these: **the read touches the block** — a subscript of the view,
pointer or second handle, `^` of it, a slot read through it, a `for` over
it or `#copy` of it when it holds an element (constant bounds that select
one, `a[1..<3]`, or the whole of a `#make` of a constant count above zero,
`a[:]`; a window that may hold none reads nothing), a write through it, or
a second `#delete` — and not
handing it to a call, comparing it, measuring it (`#len`, `#cap`) or
copying it into another binding, which read nothing of the block; **the
value was minted from a `ref` this function holds** (a local or a
by-value parameter, or a slot of a record held so), directly or through
copies, **and the function takes the address of none of them anywhere** —
not of the handle, not of the value read, not of a binding it was copied
through, not even to lend it to a call (`&v`, `&h` of a record holding
one, `&e` handed to a function, a `^self` method called on it) — and
assigns none of them but as a plain `name = value`; **on every path to
the read the block was freed after the mint** — by `#delete`, by a
`defer` that ran, or by a call whose body frees the `ref` it is handed by
value on every way out — with nothing between that could have put another
block there; and **the free gave the block back to an allocator that
frees**. `#delete` frees through the allocator the block was minted on,
so that is a block minted on `#heap` (written on the `#make`, or a `using
#heap` around it), or on the default allocator in the program's `main`
outside every `using`, where `main` is not written `public` or `export`
and nothing in the program calls or names it — and in either case only on
a target with a heap: on `#NONE` no allocator frees (`#make` answers an
empty `ref` and `#delete` of it does nothing). In an arena or the scratch
`#delete` frees nothing, and the default allocator of any other function,
or of a library's `main`, is its caller's, who may have opened a `using`
of one around the call. **Every other such read is a warning** (WRN0803),
`--strict` included, because it is possible and not proven: a stale value
handed to a call, compared or measured, a binding whose address is taken
(through which it may have been rebound), a free on some paths only (a
branch, a loop that may not run, the right side of `&&` or `||`, one
arm of `x if c else y`), a free
through an allocator the compiler cannot show frees, a read in a branch
a constant rules out (`if DEBUG:` of `const bool DEBUG = false`), a
growth, which may have stayed in place, a callee that only may free, a
function value, a free through another copy of the handle, a place
handed as `&a` to a call that answers the pointer back (`q = id(&a)`,
through which another block may be put there), a walk, a walk or
`#copy` of a window that may hold no element, a view returned
past a `defer` that frees it (the caller may only measure it), or
anything below the compiler follows only approximately. The order is the
language's: a subscript's brackets run before its element is read, and
an assignment's place before its value, so `v[consume(a)]` and
`b[consume(a)] = v[1]` read after the free, and `b[v[0]] = consume(a)`
before it. The warning
lets the program build, and **a dev build traps on the read if it
happens**: Dado's sanitizer, on in every build but `--release` (which
`--sanitize` keeps it in) and dropped by `--no-sanitize`, keeps a
witness beside each warned view, pointer or handle copy declared in the
body (`[]i32 v = a[:]`, not a parameter) whose address is never taken. A
`#delete`, a growth that moved the block (not one that stayed in place)
or an `arena.reset` or `arena.destroy` of the arena that minted it
records itself there when the block it frees holds the address the
binding points at, and a read through the binding (an element, a field,
a walk) then stops the program with the warning's message, the read's
place and the free's. A view or pointer minted from such a binding after
the free (`w = v[1..<2]`, `p = &v[0]`, `w = v`) carries its record on. A
`#delete` or a growth records only when it gave the block back to C's
heap, which the run checks of the handle's allocator: in an arena or a
bump `#delete` frees nothing and a growth leaves the old block there, so
neither traps, and on `#NONE` no free records. A block still alive never
traps: a free on a path the run did not take, a handover, a `#send` or a
rebinding leaves the read alone, and so does handing the binding on,
measuring it or comparing it, which reads no byte of the block. What it
does not follow — a callee's free, a scratch frame's rollback,
`arena.end` of a mark, a free through an allocator other than C's heap, a
map's growth, a parameter — is left to C's AddressSanitizer (`--sanitize`
with a C compiler that has one).
Everything below that
this section says of a stale view or handle is that warning, or that
error where the free is proven. A view a
call answers is minted at the call: when `items()` answers `store[:]` of a
package-level `ref`, its result is not read after a call that grows
that `ref`, as `store[:]` written in place is not. A copy of a handle
shares its block: when either moves, the other is stale, and rebinding
the place it was copied from hands the block to the copy. A `ref` a
call answers after filling it with views of an argument — `split(b[:])`
appending `b`'s sections, in place or through a `^ref []T` — is a block
of its own: reading through it, a copy of it or a view of it after `b`
moves is warned about, and measuring or freeing it is not. A handle a call
answers may be a copy of a handle its argument reaches — the package
`ref` it hands back, `p^` for `grab(&b)` — and is stale when that one
moves. A pointer or window a call answers out of one handle slot of a
record (`&e.pool[i]`, `e.keys[0..<n]`, `&e.polys[i].pts[j]`, or another
call's such answer handed straight back, `return at(E, i)`) is tied to
that slot, as the same access written in place is, and not to the
record's other slots, while no two of those slots may hold one block.
Once two may — one written from another, here or in a callee, before or
after the answer was taken, or a record a function answers without
building it from distinct blocks (`return (x, x)`; one handle beside
fresh blocks, `return (pool, #make([]i32, 0))`, is distinct) — a move of
any of them reaches the answer; a function that relies on a record handed
in holding its slots apart is warned of at a call that hands it one whose
slots may share, a call through a function value included, which is
checked against every function the program takes as a value. The tie is
made only for a record the function sees every write to: a local held by
value, a parameter, or a pointer local bound from a pointer parameter by
name (`^Eng F = E`) and neither assigned nor addressed after, which names
the parameter. Through any other pointer local (`F = id(E)`, `F = E` on one
branch, `me = self` in a method that does not spell `self`), a subscript
or package storage, the answer is tied to every handle the record holds,
and a callee that may write the record through one may write any record.
One answered from several slots, from a pointer slot,
or from a slot the callee rebinds is tied to every handle the record
holds. A record written from `ref` locals (`Two t = (a, b)`) holds the
handles: a move through its slot (`t.a = #append(t.a, 2)`, `#delete(t.a)`)
leaves the local stale, not the record, unless another slot of the
record views, points into or holds that block (`R t = (a, a[0..<2])`),
or a value stored in the record since, or a call handed it, may, or the
function takes the local's address (`&a`); a move of the local leaves the
record stale. A binding declared in a loop's body is a new block each pass,
so a copy kept from the last pass is not the next pass's. A `ref`
passed by value to a function that frees it is gone after the call, and
one passed by value to a function that grows it is stale after the call
(`zs = push(ys, 1)`; `ys = push(ys, 1)` is not). A growth written into
another place than the run it grows (`ys = #append(xs, v)`, `ref []T ys =
#append(xs, v)`, `return #append(xs, v)`, a growth handed to a call) moves
the run into its answer: the run handed in is stale after it, an error to read on every
path and a warning on some, until it is rebound — a slot, an element or
`p^` as well as a name (`x = #append(s.items, 1)` leaves `s.items` stale
until `s.items` is written); a callee that grows a slot of a record handed
by value, or a function value any function the program takes as a value
may be, leaves the caller's copy stale the same way; `xs = #append(xs, v)`, the
same place on both sides, grows it where it lives. One
handed by value, or as `&x` to a function that leaves `x^` `nil`, and kept
in a container (`b.items = #append(b.items, x)`) is handed over:
the container holds the handle, a later move of a copy the caller still
has leaves it stale, and a callee that keeps the block and moves or frees
it on one path is warned of (WRN0803).
And one call is not handed a view into a block together with the handle
to it, when the callee may grow the block and then use the view (ERR0827).

```
^Vec2 make(f32 a):
    Vec2 v = (a, a)
    return &v                 // ERR0826: v's frame is gone

void touch(ref []Cell r):
    r[0].grow(&r)             // ERR0827: grow may move r, then write self
```

What each call does is read from the called function's body, so nothing is
written in a signature, and a call through a trait value is read through
every implementer's method; a call through a local bound to one function by
name (`auto f = step`) and never assigned is read through that function. What
is not followed is said out loud: a `foreign` function or any other function
value is taken to keep nothing (a handle it answers may be a copy of any of
that type its arguments reach; a pointer or window a function value answers
may point into the block of any handle an argument reaches, and one a
`foreign` function answers is tied only to an argument of its own type), and
a conversion to `rawptr` drops what it pointed at (a frame escape through
either is warned of, WRN0826, as above). A function that reads a
pointer or window it took through one parameter after it moves or frees a
block through another relies on the two reaching distinct blocks, and a
call that hands it two that may reach one — one place twice (`use2(&e,
&e)`, `use2(&x, &x)`), a record and one of its slots (`use3(&e, e.pool)`,
`use4(&e, &e.pool)`), records holding one block (`use2(&e, &f)` with `Eng f
= (e.pool, …)`) — is warned of (WRN0803); an argument the caller
cannot name (a call's answer) is not checked. A pointer local that is no
other name for a parameter but may point at its record (`^Eng F = G`, then
`F = E`) reaches what a move through the parameter moves. A function the
program exports, or one a script calls, may be handed records or pairs of
arguments that share a block from outside Dado, and what it relies on of
them is checked only at the calls Dado sees: a warning at the export
itself would stand at every exported function that reads a pointer across
a move, whatever its callers hand it. A copy of a handle stored
in a block or in package storage (`hs[0] = b`, `KEEP = b`) is not followed
there, and neither are views of a package `ref`'s own block stored in package
storage. Views of a block stored in package storage warn at a later move of
it in the function that stored them, and not once the block has left that
function, returned or stored away. A record a call keeps pointers into its
own blocks in is taken to manage them itself. Two subscripts are one
place, so a `ref` copied out of one element (`k = hs[1]`, or the last one
a walk bound) is stale once any element is freed. A slot handed over under a
subscript (`ws[i].finish()`) is not recognised, so the answer stays a copy
of what the subscripted array holds. A callee that leaves a slot `nil` on every way out
(`take(&c)` answering `c.tris` after `c.tris = nil`, or `defer self.out =
nil` beside `return self.out`) hands that slot's block over, as `b^ = nil` on
every way out hands over the block `b^` held; the answer is still taken for
a copy of any other handle of its type `c` holds, and warned about after one
of those moves. A slot written from a fresh block (`#make`, `nil`), here or
in a callee, holds neither a block handed over before nor another slot's;
two handle types that differ only by a `distinct` tag (`ref []u32` and
`distinct type Owned: ref []u32`) are one type here, since a conversion
between them is no copy. A `return take(&c)` written directly is not checked
against a `defer` that frees what `c` holds. A pointer into a record's slot taken in place
(`&m.pos[1]` of `M m = (pos, nor)`) is not stale when the local the slot
was copied from grows, nor, in a record of a generic type declared with
no value (`Two(u32) t`), when another slot holding the same block is
freed. A record copied whole shares its blocks with the copy only as
far as the copy is followed: one made through a pointer (`f = q^`), out
of a call's answer (`same(e)`), from another copy (`g = f`), or into a
tuple (`(e, 1)`) or another record's slot (`b.e = e`) is not, so freeing
the copy's block leaves what was taken out of the original live; and
records made to share a block by assignment after they are declared (`f = e`,
or `f.pool = e.pool`) and handed to a function that relies on its
parameters reaching distinct blocks (`use2(&e, &f)`) are not warned of.

**A record read from a map is a copy that shares the map's blocks.**
`(Npc d, _) = defs[1]`, an accessor that answers the entry, a list's
element and any other whole-record copy hold the `ref` buffers the
original holds, not buffers of their own, so `#delete(d.anims)` frees
the block the map's entry still points at, and a later read through the
map is a use after free. The paragraph above names the copies it does
not follow; a read out of a map is not among the ones it does, and a
free through such a copy, whether written in place or by a callee that
takes the record, is neither warned of nor refused, so only C's
AddressSanitizer (`--sanitize`) finds it. The bare handle is followed,
`ref []i32 b = a` then `#delete(b)` and a read of `a`, which is why the
same free through a record looks safe and is not. Treat such a copy as
read-only: read it, never free it or grow its `ref` slots. To own a
buffer, `#copy` the slot into a `ref` of its own, and free that:

```dado
package doc_sample

public type Npc:
    ref []i32 anims
    i32 id

// `#copy` makes a block nobody else holds, so freeing it leaves the
// entry's own `anims` alone.
public i32 first_anim({i32: Npc} defs, i32 id):
    (Npc d, _) = defs[id]
    ref []i32 mine = #copy(d.anims)
    i32 v = mine[0]
    #delete(mine)
    return v
```

An answer out of a handle inside a slot's block
(`&e.polys[i].pts[0]`) is not stale when that inner handle is freed or
grown. A `ref` handed into a container is followed as one copy in one
place: a callee that copies `x^` into a container and leaves `x^` holding
it, or stores a handed `ref` in two slots, makes owners the caller does not
see, and a free through one leaves the others live; once a callee has kept
it in a container a local record holds, that container freeing or growing
the block leaves the caller's name, a copy of it or a view of it stale, and
package storage doing so does not; and a callee
that keeps a `ref` and frees it through a local copy leaves what it kept
live. Swapping two
`ref` locals through a temporary (`t = a; a = b; b = t`) warns of a view of
the old block, as any rebinding does; `(a, b) = (b, a)` hands each block to
its new name.

### Text is a run of code units

Dado has no string type of its own. Text is a run of `char8`, `char16`
or `char32` code units: a view, `[]char8` or `[]const char8` (and the
same at each width); owned, `ref []char8`; fixed, `[N]char8`. Whether a
value is text is decided by its element type alone, `const` or not: a
run of `charN` prints, formats and serializes as text, and
`#is_text(T)` asks it (`#is_string` still answers, and is deprecated).
`#len` counts units and `for c in s` walks units, as over any run.
Code points are the library's: `core:chars` is the one decoder, at
every width, and reads ill-formed text as `TextDecoder` does, one
U+FFFD for each maximal subpart and an unpaired surrogate as U+FFFD;
`strings.next(&it, &c)` and `strings.codepoints_of(s)` walk and
collect code points as `char32` from a run of any width, and
`strings.to_utf8`, `strings.to_utf16` and `strings.to_utf32` convert between widths.

**A string literal takes its type from where it is placed**, and the
compiler encodes it at that width when the program is compiled. Placed
in a `[]const charN` it is a view of read-only storage, and nothing is
copied. Placed in a writable `[]charN` it is copied into the frame each
time the statement runs, as C's `char s[] = "abc"` is, so a write
through one run of a loop is not seen by the next; the view does not
outlive the frame (`ERR0826`). It also fills a `[N]charN` of exactly
`N` units at that width, and becomes a `cstring` (below). With nothing to take a type from, it is a
`[]const char8`. A character literal its type cannot hold is refused
(`ERR0510`; `char8(…)` wraps on purpose), and so is an escape that
leaves no code point at a wide width (`ERR0541`); at `char8`, `"\xff"`
is one byte. The escapes are `\n`, `\r`, `\t`, `\f`, `\0`, `\\`, `\"`
and `\'`, `\xHH` for one byte of the UTF-8 text, and `\u{H…}` for a
code point by one to six hex digits, encoded at the literal's width: `"\u{1F600}"` is four
`char8`, two `char16` or one `char32`. Any other is `ERR0107`.

**There is no string8, string16 or string32.** A program that
names one is refused (`ERR0401`) with the run to write instead,
`[]const char8`, `[]const char16` or `[]const char32`; `dado fix
strings` rewrites a package's types to them.

**Runs compare and key by their elements.** `==` and `!=` compare unit
by unit, and `<`, `<=`, `>` and `>=` order two runs lexicographically
wherever the element type is ordered: code-point order at `char8` and
`char32`, unit order at `char16`. A `[]T` beside a `[]const T` compares
as the `[]const T` it lends, and so does owned text: a `ref []charN`
beside a view, a literal or another `ref []charN` of its width compares
by contents, with no copy. A `ref []T` of any other element type
compares by contents under `==` and `!=` too, beside another `ref []T`
or a view of the same element type; it has no order, so `<`, `<=`, `>`
and `>=` are refused. Text of two widths does not compare
(`ERR0504`); convert one first. A `[]const T` is a map key when `T`
is one: the map copies each new key into its own allocator, and a lookup
copies nothing; a writable `[]T` key is refused, with the read-only
type as the repair. `const` in front of an element type is on that
element, so `[]const []const char8` is a read-only window of read-only
text; only a `const []T` standing alone is refused.

**A nil `ref` prints as `nil`.** Printing or `#format` writes a
`ref []char8` that holds no block as the three letters `nil`, so "no
allocation" reads apart from "an allocation of nothing"; the window it
lends prints empty. Format the window (`[]const char8 v = r`) where an
empty run should print as nothing.

```dado
package doc_sample

public bool before([]const char8 a, []const char8 b):
    return a < b

public i64 wide_units():
    []const char16 w = "hé"
    return #len(w)

public char8 first_of_copy():
    []char8 k = "loop"
    k[0] = 'L'
    return k[0]
```

### Arrays and slices: a read-only window is `[]const T`

A window nothing is written through is `[]const T`, the word on its
elements. It reads, indexes, walks with `for`, measures with `#len`
and cuts sub-windows as a `[]T` does, and an element write through
it is `ERR0606`. A `[]T`, a fixed array's `a[:]`, a `ref []T` and a
run written in place (`[a, 2, 3]`) all stand where one is wanted,
so a function that only reads asks for `[]const T` and every caller
reaches it; the other direction, handing one to a `[]T` that could
write, is refused (`ERR0504`). A window over a `const` array is one.

**Const is a property of the access path.** A window taken over a place
reached through a `const` value or a `^const` pointer is a `[]const T`
whatever the slot was declared as: `r^.bones[:]` of a `^const Rig` is
one, and so is the window of a `[]T` slot or a `ref []T` slot read
the same way, where through a `^Rig` each is a `[]T`. A type that
receives it is spelled `[]const T` too, a parameter, a declared local, a
slot of a tuple that is returned; a `[]T` there is refused (`ERR0504`,
and `ERR0701` for a tuple's slot). The slot read as a value, `r^.win`
unsliced, is not a window of the path and keeps its declared type, and a
write through the path, `r^.bones[0] = 1`, is `ERR0606`. To write, take
the record by `^T`; to read, ask for `[]const T`.

```dado
package doc_sample

public type Rig:
    [4]i32 bones
    ref []i32 dyn
    i32 n

private i32 total([]const i32 xs):
    i32 sum = 0
    for x in xs:
        sum += x
    return sum

// Through a `^const Rig` both windows are `[]const i32`, so the
// reader that asks for one takes them.
public (i32, []const i32) read(^const Rig r):
    return (total(r^.bones[:]) + total(r^.dyn[:]), r^.bones[:])
```

**The word is a promise about the place, never part of a value read
from it.** An element of a `[]const u32` indexes, `f64(x)` of a
`const f32` widens, and a `$T` bound from one binds the type under
the word, so `T` is `u32`. A template that only reads writes
`[]const $T`, as `core:slices`' readers do; one written `[]$T` may
write, so a read-only window does not reach it. `#copy` of one is a
new block nobody else holds, a `ref []T` its caller writes, unless
the position names `ref []const T`.

```dado
package doc_sample

private i64 total([]const i32 xs):
    i64 sum = 0
    for x in xs:
        sum += i64(x)
    return sum

public i64 counted():
    [3]i32 store = [1, 2, 3]
    []const i32 ro = store[:]
    return total(ro) + total(store[1..<3]) + total([4, 5])
```

**`const []T` is not a type** (`ERR0401`, naming `[]const T`). In
front of the brackets the word would sit on the window's two-word
header, which promises its elements nothing, so it would read as
the promise it is not; `[]const T` is the one spelling.

### Copying into a run that already exists

Two forms copy elements into storage that is already there; neither
allocates. **A slice assignment copies an exact window:**
`dst[i..<j] = src` writes every element of the window from `src`, and
`dst[:] = src` the whole run. The lengths are the same number: when
both are known before the program runs a mismatch is `ERR0617`, and
otherwise it is a trap that names both lengths, on every target.
**`#copy_into(dst, src)` copies as many as both hold** — the shorter
of the two runs, from the start of each — and answers the count as an
`i64`, as Go's `copy` does; a count both lengths fix is a constant.
`core:slices` has no `copy_into`: it took `(from, into)`, the
reverse of this order, so `slices.copy_into(a, b)` is now
`#copy_into(b, a)`.

Either side is a fixed array, a window or a `ref []T`; the destination
is written through, so it is a place and not `[]const T` (`ERR0606`).
The elements are moved as they are, by memory, so the source's element
type is the destination's (`ERR0618`): a copy converts nothing, and a
conversion is a loop you write. Text is a run like any other, so a
writable `[]char8` takes a copy of text at its width; a map and a
`cstring` are refused (`ERR0619`): a map's entries have no positions,
and a `cstring` has no length. **The two runs may overlap**, as `memmove`'s may, so
`xs[1..<n] = xs[0..<n - 1]` shifts a run up by one.

A copy writes into a block and never moves it, so a view of the
destination taken before the copy still points where it did. A view
that was stale before the copy is as stale as a source or a
destination as anywhere else (`WRN0803`). When the source is a call
that may grow the destination's block, the window is taken after the
call, so the copy lands where the block then is.

```dado
package doc_sample

// Insert `v` at `at`, shifting the tail up by one; the last element falls off.
public void insert_at([]i32 xs, i64 at, i32 v):
    xs[at + 1..<#len(xs)] = xs[at..<#len(xs) - 1]
    xs[at] = v

public i64 head([]i32 into, []const i32 from):
    return #copy_into(into, from)
```

DadoScript has neither form: a script's `xs[i..<j]` answers a new
array rather than a window into storage. The Rust `dadoc` predates both
forms and refuses them (`ERR0606`, `ERR0405`).

### Bytes and text are views of each other

A `[]char8`, a `[]const char8` and a `[]u8` are the same two words —
a pointer to 8-bit units and a count — and a conversion between them is
a **view**: the same bytes under the other type, no copy, nothing read.
A window is reached through its name, since `[]char8(b)` written in
place reads as a function type: `Chars(b)` for `type Chars: []char8`,
`Bytes(s)` for `type Bytes: []u8`, either way. `const` elements are
kept and never dropped, so a `[]const u8` becomes a `[]const char8`, and
a `[]char8` from it is refused (`ERR0504`). A `ref []u8` converts
through the window it lends and still owns its block, and the result is
a view of that block like any other: read after the block moves or is
freed, it is warned of (`WRN0803`), and of storage on the frame it does
not outlive the frame (`ERR0826`).

```dado
package doc_sample

type Chars: []char8
type Text: []const char8

public []const char8 as_text([]u8 b):
    return Text(b)

public []char8 as_chars([]u8 b):
    return Chars(b)
```

**A view conversion never checks that the bytes are UTF-8**: it is
O(1) and never fails, so it cannot read them. A `char8` run is UTF-8 by
convention, and nothing relies on it for safety: `#len` counts bytes,
`for` walks units, `==` and a map key compare bytes, and printing
writes them as they are. `core:chars`' decoders answer U+FFFD for a
malformed sequence and move on. Bytes from outside the program that
must be text are asked first, with `chars.valid(s)`.

**A `cstring` is C's string: a pointer and a terminator, no length.**
A string literal becomes one where one is wanted, NUL-terminated in
read-only storage with nothing copied, and then it holds no NUL: C reads
a `cstring` to its first NUL, so `cstring s = "a\0b"` would hand C `"a"`
and lose the rest, and it is refused (`ERR0540`). A `const` or
`@const` whose value is a string literal is that literal there.

**An owned `ref []char8` passes where a `cstring` is wanted**, and
nothing is copied or allocated: the program checks that the unit just
past the run's length, read inside its allocation, is 0, and passes the
run's own pointer. Where it is not, the program stops, naming
`strings.terminated` and `strings.clone_to_cstring`; a dev or sanitized
build also stops at a NUL inside the run, the run-time half of
`ERR0540`. `#format` and the text `core:strings` makes end in that 0;
the memory verbs add no NUL for C: `#append`, `#resize` and
`#copy_into` neither write it nor keep it, and `#truncate` zeroes the
units it drops because that is what it does to them, not for C. `#cap`
reports the truth.
`strings.terminated(&r)` puts the 0 back, growing the run when it has
no room, and `strings.clone_to_cstring(s)` copies a view into such a
run, failing when the text holds a NUL.

**A view, a fixed array, a pointer and a run of `char16` or `char32`
are refused where a `cstring` is wanted** (`ERR0504`), because nothing
says a 0 follows their last unit. `cstring(p)` over a `rawptr` or a
`^char8` is the written, unchecked claim that one does; no conversion
makes a `cstring` of a run. A wide run is transcoded with
`strings.to_utf8` first. **A `cstring` becomes text through
`strings.from_cstring(c)`**, a view of C's bytes up to the NUL, or
`strings.clone_from_cstring(c)`, a copy; no conversion makes text of
one. On the C side of an `export` or an emitted header, a run of text
is a pointer and a length, `{ void *ptr; int64_t len; }`, as every slice is.

**`==` and `!=` on a `cstring` compare addresses, not text.** A
`cstring` is C's `char *`, and the two operators ask what C's do:
whether both sides are one pointer, or `nil`. Two `cstring`s spelling
the same text in different buffers are not `==`, and whether two equal
literals share an address is the C compiler's choice. To compare the
text, read both first with `strings.from_cstring`. A `cstring` has no order
(`<` is `ERR0607`), and it is not compared with a run or a `rawptr`
(`ERR0504`).

### `#len`, `#size` and `#alignof` measure a place and never run it

The operand of `#len`, `#size` and `#alignof` is an inert place: a
name, a slot of one, an index, or what a named pointer points at. It is
measured, never evaluated, so a call written there would be typed and
its effects dropped, and the call is refused (`ERR0542`), even where the
length is a fact of the type, because the rule is one rule. Bind the
value to a local first, as the diagnostic says:

```dado
package doc_sample

public type Frame:
    []i32 slot
    i32 n

public Frame frame(^Frame f):
    return f^

// `#len(frame(f).slot)` is refused; the named local is a place.
public i64 slot_len(^Frame f):
    Frame fr = frame(f)
    return #len(fr.slot)
```

### What a frame takes back

A block minted from an allocator the compiler can **name** lies in a
region: `core:runtime`'s scratch (`runtime.temp()`, `runtime.enter_temp()`,
or a `using` of either), or a `core:mem/arena` arena
(`arena.allocator(&a)`). It lies above the innermost frame or mark the
function holds open on that region when it is minted — a `runtime.enter_temp`, a
`runtime.temp_open`, an `arena.begin` — and growing it moves it above the innermost
one open when it grows. Only what can point lies in a region: the `i64`
that `(tmp, n) = work()` writes beside an arena's `ref` is a number.
**What ends the region ends the block**: rolling
the frame back (`runtime.close_temp()`, `runtime.temp_close(cp)`,
`runtime.close_temp_hoisting`), ending the mark (`arena.end`, `arena.end_keeping`),
destroying or resetting the arena or the scratch. After that the handle, its
copies and its views are not read, written, walked, grown or handed on
(WRN0803, a warning); `#len`, `#cap`, `#delete` and rebinding stay legal. A frame
closed with `runtime.close_temp_keep()`, or opened escaping
(`runtime.enter_temp(true)`), is not rolled back: what it held belongs to the
enclosing frame.

The same holds through calls. A helper that closes the frame its caller
opened (`close_frame()`) ends that frame's blocks at the call. A function
that grows a handle it was handed inside a scratch frame it rolls back takes
the growth back with the frame, so a caller that hands it a handle **it
knows is in the scratch** — or in an arena over it — may not use that
handle after the call. And a function that mints its result on its
caller's allocator inside a frame it rolls back hands a scratch caller
memory that is already gone.

```
void build(^ref []i64 out):
    using runtime.enter_temp():
        out^ = #append(out^, 1)   // grown above build's frame
    _ = runtime.close_temp()      // ... and rolled back with it

using runtime.enter_temp():
    ref []i64 small = #make([]i64, 0)
    build(&small)
    i64 v = small[0]              // WRN0803: the call took it back
```

**A block returned out of its own frame is mostly not followed.** It is
warned of when a named local is returned while a pending `defer` destroys
its arena, or closes its scratch frame and the mint says `using
runtime.temp()`. It is not when the mint is written in the `return` itself,
when the local was minted on the ambient of `using runtime.enter_temp():`,
or when the frame is closed by a statement before the `return`:

```
ref []char8 shout([]const char8 up):
    using runtime.enter_temp():
        defer runtime.close_temp()
        return #format(up, "!")   // not warned of, and the caller reads memory that is gone
```

Say `using #return` on such a result, and make it before the frame opens.

What is not followed is said out loud. A handle whose allocator the
compiler cannot name — `#default` or `#return` a caller chose, a parameter,
a package variable, `core:app`'s own frames — is not checked, and neither is
its growth inside a callee's frame: the callee cannot see its caller's
allocator, and it hands the result out by reserving before the frame,
hoisting it, or keeping the frame when `runtime.temp_allocs()` moved. A
frame some path closes with `runtime.close_temp_keep()` is taken to decide at its
close. A handle kept in a struct's field, a `rawptr` (the bytes
`runtime.close_temp_hoisting` and `arena.end_keeping` hand back among them), and a frame
opened or closed on only some paths are not followed either, and neither is
a run handed by value and answered back: `small = build(small)`, for a
`ref []i64 build(ref []i64 out)` that grows its parameter inside a frame it rolls
back, is not warned of. Nor is a whole handle handed by value to a call
after its frame ended, or a block whose allocator is `#make`'s last argument
rather than `using`.

### `#truncate` shortens a run where it lives

`#resize` is exact because you named a number: a `#resize` down hands
the capacity back to the allocator, and the block may move. Where the
point is to keep the room — a stack popped and pushed again — the verb
is `#truncate(r, n)`. It writes the length and nothing else: no
allocator is asked, the block does not move, the capacity is what it
was, and a view taken before it still points into the same block.

It only ever shortens. A count the compiler can see is negative is
refused (`ERR0828`); a count past the run's length is a trap at run
time that names both numbers, on every target, and `--no-assert` does
not remove it. `#truncate` of a nil run to `0` does nothing.

**The elements it drops are not destroyed**, because Dado has no
destructors: a `ref` held in one is not freed, and is lost if nothing
else holds it — `#delete` it first. Their storage is zeroed, so the
room past the length reads as zero, as a fresh `#make` does, when a
later `#resize` grows back into it.

```dado
package doc_sample

// Pop the top of a stack: the length drops by one, the capacity stays.
public i32 pop(^ref []i32 stack):
    i64 top = #len(stack^) - 1
    i32 value = stack^[top]
    #truncate(stack^, top)
    return value
```

**Removing an element that owns, and keeping the order.** A shift,
`xs^[k] = xs^[k + 1]`, stores over an owner, so `@ownership(full)`
refuses it (`LNT0835`, `LNT0836`, `LNT0837`) even after the removed
element's blocks were freed. The accepted form swaps that element to
the end one pair at a time, then frees it there and truncates.

```dado
public type Item:
    ref []char8 name

public void remove_at(^ref []Item xs, i64 i):
    i64 last = #len(xs^) - 1
    for k in i..<last:
        Item held = xs^[k]
        xs^[k] = xs^[k + 1]
        xs^[k + 1] = held
    #delete(xs^[last].name)
    #truncate(xs^, last)
```

### A run grows where it is, and answers its handle

A reference carries the allocator that made it, and the verbs that
grow one — `#append`, `#resize`, `#reserve` — ask that allocator and
**answer the grown handle**: `xs = #append(xs, v)`, as Go writes it.
The block may move, so the run handed in is moved into the answer; a
dropped answer is `ERR0829`. When the same place is written on both
sides and holds no call, it is evaluated once, so
`rows[i].cells = #append(rows[i].cells, v)` grows the run where it
lives. A different place on the left moves the run:
after `ys = #append(xs, v)`, the run handed in is stale until it is
rebound.
`#append(xs, ..ys)` appends every element of a run (a `[]T`, a
`ref []T`, a fixed array), growing once by `#len(ys)`; into a
`ref []char8`, the run appended may be text, as Go's `append(b, s...)`:
`b = #append(b, ..name)`.

**Growth cannot fail and be answered.** An allocator that declines —
out of memory, an exhausted arena, a `#stack` rung, which cannot grow —
stops the program, naming the verb, the run and the count, and
`--no-assert` does not remove it. **A run that was never made grows on
its own**: a `nil` `ref []T` (a slot of a zero-valued record, a
declared local, one `#delete` has just nilled) takes its block from the
current allocator, the one `#make([]T, 0)` written there would use.

```dado
package doc_sample

type Bag:
    ref []i32 items

// A bag that was never made grows on its first `put`.
public void put(^Bag b, i32 x):
    b.items = #append(b.items, x)
```

**A helper grows a run it is handed by answering it.** A `ref []T`
parameter is the callee's own copy of the handle, so the callee
answers the grown run and the caller writes it back, `ys = push2(ys,
1, 2)`; a caller that keeps its old copy, `zs = push2(ys, 1, 2)`,
holds a stale one (`WRN0803`). A function that grows a by-value
parameter and neither answers nor keeps it loses the block
(`LNT0830`). Through `^ref []T` the caller's run grows where it lives,
`out^ = #append(out^, v)`. Only `#truncate` through a by-value copy is
refused (`ERR0813`), since it answers nothing. A `ref` made here — by
`#make`, `#new`, `#copy`, `#format`, or a call that answers an owned
`ref` — and neither freed, returned nor handed on before it goes out of
scope is `LNT0831` (off by default; `--lint-leaks` turns it on).

```dado
package doc_sample

public ref []i32 push2(ref []i32 xs, i32 a, i32 b):
    xs = #append(xs, a)
    return #append(xs, b)

public void push_into(^ref []i32 out, i32 v):
    out^ = #append(out^, v)

public ref []char8 greet([]const char8 name):
    ref []char8 b = nil
    b = #append(b, .."hello, ")
    return #append(b, ..name)
```

**A window is not a reference, and its `nil` is the empty one.**
Where a `[]T` is wanted, `nil` is the value a `[]T` declared with
nothing holds, the empty window: `[]i32 q = nil`, `q = nil`, an
argument, a parameter's default. Compared, it is that value too, and
`==` compares windows by their elements, so for a `[]T`, `q == nil`
asks whether the window is empty, an empty window over real storage
included. That is a different question from the one above: for a
`ref []T`, `nil` is a run never made, and a made one is not `nil`
however short.

```dado
package doc_sample

// The first element, or `fallback` when there is none.
private i32 first_or([]const i32 xs, i32 fallback):
    if xs == nil:
        return fallback
    return xs[0]

public i32 firsts():
    [2]i32 store = [7, 8]
    return first_or(store[0..<0], 1) + first_or(nil, 2) + first_or(store[:], 0)
```


That buys a great deal and it costs something specific, which is said out loud
where it is described rather than discovered later.

## Where nominality lives

If names are views and shapes are structural, then two declarations that happen
to agree are the same type — and sometimes that is exactly wrong. Money and
metres are both a number and adding one to the other is a bug.

So there is one construct whose entire job is to add an identity, and one that
deliberately does not.

### Where nominality lives

Two declaration words, and exactly one of them makes a type.

**`type` adds no identity.** It binds a name to a shape and stops
there, so the name is a spelling and the shape is the type. Two
declarations of the same slots are the same type however they were
spelled or wherever they were written; handing one where the other is
required is not a conversion, and there is nothing for a check to ask.

**`distinct` adds one.** The shape is computed exactly as it would be
without the word and a tag goes on afterwards — a modifier, not a
second kind of declaration, so nothing about the shape changes when the
word appears. The tag is the package name joined to the declared name,
so two packages declaring one name are two types and identity does not
depend on the order files were read.

What that buys is the refusal. A temperature and a bare `f32` are the
same float and only the tagged one declines to stand in the other's
position; the diagnostic is `ERR0504`, raised at the argument and
naming both shapes rather than at the declaration.

What it costs is that every crossing is now written out. Nothing
converts on your behalf, so a tagged value reaching a routine that
takes the underlying shape needs a conversion at the call site, and
enough of those is a wrapper nobody wanted to maintain. Spend it where
the mix-up is the bug — two floats measuring different things — and not
on every name.

**The tag sits beside the shape and erases at transpile.** Operators
are inherited within it, the emitted C is the underlying shape's C, and
`TypeArena::underlying` reaches through for everything downstream that
wants bytes rather than a label. A tag that changed the layout would be
a different feature wearing this one's word.

`distinct` over a union is refused with `ERR0515` rather than quietly
ignored: a union is already nominal by its tag set, so the word would
promise a second tag that is not there.

### A C type is not a third kind

A transparent `foreign` type restates a layout a header already
named — `type Vector2: (f32 x, f32 y)` — and it **is** the shape it
restates, as a `type` declaration is: `Vector2`, `(f32, f32)` and
`[2]f32` are one type for checking, for generics, for operators and
for `where`. `v.x + v.y`, `v[i]`, `for a in v` and
`linalg.length(v)` all work on one, and there is no parallel native
type to keep beside it and no conversion to call. A window is the one
exception, for C's reason: `v[0..<2]` is one run of memory, and where
the header named each slot as a member of its own the slots are two
objects, not one run — so the window is refused there and taken where
one member holds every slot (`type Big: ([40]f64 a)`).

What stays two is the **spelling**. The header calls the type
`Vector2` and Dado calls its own `(f32, f32)` something else, and C
never makes two separately declared structs compatible — so wherever a
value moves between the two, the emitted C copies it across member by
member. The layout assertions the emitted C carries for every
restatement are what make that a copy and not a reinterpretation.
One type in the checker, two names in the emitter.

**A value crosses; an address does not.** A `^Vector2` and a
`^(f32, f32)` point at two C struct types, and there is nothing to
copy — `ERR1025` refuses the pointer, the window and the reference
alike. Nor is a restatement that has no Dado shape to be one type with:
a struct laid out in **bits**, and one ending in a flexible array
member, stay types of their own, as a `distinct` does. And a program
that wants a C type kept apart from its shape writes `distinct` over
it, which is the word for that everywhere else.

`type A: B` over a `foreign` type is `B`, as it is over any `type`:
a transparent `B`'s member names are `A`'s, a function taking `B`
takes an `A`, and `distinct type D: B` keeps the names under a tag of
its own. What `B` refuses — an `@incomplete` type by value, a
`cunion`'s `switch`, a flexible tail's length — `A` refuses too.

### A number that does not fit its type

An integer literal takes the type it is written for, and a value that
type does not hold **wraps**, exactly as the conversion does at run
time: `u8 f = 300` holds 44, `i8 c = 200` holds -56, and `u32 x = -1`
holds 4294967295. Because that is rarely what was meant, it is a
lint (`LNT0505`, an error under `dado` check and build) whose repair
is to write the conversion, `u8(300)`, which says the wrap is on
purpose and is accepted. The rule is the same wherever a number meets a
type: a constant's initializer, a value folded from other constants, an
untyped constant at its use, a default argument, an enum member, a
`#LEN`, a slot of an array literal, and a literal meeting no type at
all, which is an `i32`. A character literal that does not fit its
character type is an error instead (`ERR0510`): a character is not a
number written loosely, and `char8('é')` keeps the low bits on purpose.

**The arithmetic over literals is done in the type the literals took.**
A literal written for a float is a float, an integer one included, so
an operator whose operands are literals computes in that float:
`f64 c = 7 / 2` divides two `f64`s and is 3.5, `x + 1 / 2` for an
`f64 x` adds a half, and `f32 h = 1 / 3` is a third computed in `f32`.
The same holds in an argument, a `return`, a default, a package variable
and a `const` (which folds to the value the program computes), and in
both dialects: a script's `float f = 7 / 2` is 3.5 too. Where the
literals are integers the division is the integer one, `i32 n = 7 / 2`
is 3, and so is an operand with no type to adapt to, which is what a
conversion's operand is: `f64(7 / 2)` is 3.0.

What has no value in any type is refused instead: an integer past 64
bits, a constant whose folding overflows the compiler's arithmetic, and
a float that would be infinite or not a number in its type.

### `int` and `float` adapt to the width they meet

`int` is `i64` and `float` is `f64`, on every target and in both
dialects. They are one type with those two for everything that asks
about data: identity, `==` between types, layout, `#size`, the emitted
C (an int64_t and a double) and generic binding, so a `[]int` is a
`[]i64`, `int(int)` is `i64(i64)`, and `typeof` of an `int` value is
`i64`. What the name adds is a **behaviour**: a value whose type is
written `int` or `float` **adapts** to whatever width of its own kind
it meets — any integer width for `int`, `f32` or `f64` for `float` —
widening or narrowing, the way a literal does. Spelling the width is
the opt-in to strictness: `i64` keeps today's rule, under which only a
value-preserving widening is supplied.

```dado
package doc_sample

i32 clamp_to_byte(int n):
    u8 b = n        // adapts: narrows, and wraps as u8(n) would
    return b        // u8 widens to i32, as it always has
```

Two words, kept apart in this document: a change of **width** within
one kind is *adapting*, and a change of **kind** is *coercing*. Nothing
coerces implicitly, `int` and `float` included: an integer becoming a
float is written `float(n)` or `f32(n)`, and so are a number and a
string, a `bool` and a number, an enum and its backing integer.

**The operand of a conversion is its own expression**: it is checked
and computed on its own, its literals taking their own type, and only
then converted. So `f32(7 / 2)` is the integer division, 3, made `3.0`,
and `f32(1 << 23)` the integer shift made an `f32`, never a shift on
floats. A number written alone is the target's literal — `f32(1)` is
`1.0` in single precision, `u8(300)` the 44 the wrap asks for — and an
integer target lets a literal in a longer operand take its width
(`i64(1 << 40)` is a 64-bit shift), since that never changes its kind.
Either way the conversion's result is a value of the target type, and
the operator around it is that type's: `f64(7) / f64(2)` is 3.5.

**Known at compile time**, an adapted value is a literal: a constant
`int` that does not fit the width it meets is linted as `u8 b = 300`
is, and folded to the value the width holds. **Not known**, it narrows
at run time as the written conversion does — an integer keeps its low
bits, a `float` meeting `f32` rounds — and the compiler keeps a list of
every such place: `dadoc --emit=narrowings` prints it, one line a
place, for code that wants to see each place it relies on the
leniency. Nothing lints them.

**A dev build warns when a narrowing changes the value**, and does
nothing else: the value wraps or rounds exactly as it would without
the warning. The first time a place changes a value, a line names the
place, the value and the width (`warning: main.dado:12:12: implicit
narrowing changed the value: the int 300 does not fit in u8, and wraps
to 44`); later ones there are counted, and at exit each place that
changed a value more than once is written again with its count, so a
narrowing in a loop or every frame says so once. *Changes the value*
means an integer the width cannot hold, or a finite `float` too large
for `f32`, which becomes infinity. Rounding to the nearest `f32` is
what an `f32` is, and is not reported; a NaN stays a NaN.

The warning goes to standard error; on the web to the page's
`console.warn`; for a script's value crossing into Dado (see *A script
calls Dado*), to the script engine's error sink. A target with no C
library (`#NONE`) has no stream: there the first warning at a
place is handed to `narrowing_warning` if the program defines one —
`export void narrowing_warning(cstring where, cstring width, i64
value, f64 fvalue)`, `value` an integer's and `fvalue` a float's —
and nothing is written when it does not. Because the check never
changes a result, **`--release` drops it**: a release build narrows
silently. `--narrowing-warnings` keeps it in a release build, and
`--no-narrowing-warnings` drops it from a dev one; neither changes a
value or a diagnostic.

**Where an `int` meets an explicit width in an operator, the explicit
width decides, from whichever side it stands on**: `i32 + int` and
`int + i32` are both `i32` arithmetic, so reordering the operands never
changes what is computed. Two explicit widths keep today's rule (the
wider wins; nothing narrows), and `int` with `int` is `int`. An
assignment, compound ones included, takes the width of its target
(`count += n` narrows `n` into an `i32 count`); a shift takes the
width of the value shifted, and its count adapts; a comparison compares
the two **values**, widened to the larger type and never narrowed, so
`i32 x < int n` cannot wrap `n`. A conditional value's two arms
meet the same way: an explicit width on either arm is the value's type.

**Shapes adapt slot by slot.** A `[2]float`, or a tuple or `type` whose
slots are `float`, adapts to a shape of the same length whose slots are
`f32`, each slot narrowing as a scalar would. A window or a reference
never does: `[]int` is `[]i64`, and a `[]i32` is other storage.

**A number literal beside `++` takes the slot type of the other side**,
as it does beside `+`. `a ++ b` is the slots of `a` then those of `b`,
in one tuple, so over a `[3]f32 n` both `n ++ 1.0` and `0 ++ n` are
`[4]f32`, and `uv ++ 0 ++ 1` over a `[2]f32 uv` is one too. A literal
that does not fit the slots is linted as beside `+`, and a fraction
beside integers is `ERR0504`. Only a literal adapts, with or without a
leading minus: a named constant or an expression keeps its own type, as
do literals beside a side whose slots differ in type and literals on
both sides (`[1, 2, 3] ++ 4`). Write the type to join a slot of another
one: `n ++ f64(1.0)`. DadoScript has no `++`.

A generic binding binds the data: `$T` bound from an `int` argument is
`i64`. After `is` and in a `where`, `int` and `float` still name their
families, so `where T is int` holds for every integer width and
`where T is float` for both floats; everywhere a type is written they
are the type.

### An address reads as a number, and only one way

`u64(p)` and `i64(p)` of a `rawptr`, `const` or not, are the address
as a number. Those two widths hold every address a supported target
has, so the conversion means the same everywhere, and the C reads it
through `#c.uintptr_t`, which widens without a word on a 32-bit target.
A typed pointer forgets its type first, `u64(rawptr(&x))`, which is
the step that says so. A narrower width, `u32(p)`, is refused
(`ERR0504`), since an address need not fit it; its help names
`u32(u64(p))`, which narrows a number on purpose.

**The way back is not opened.** A number becomes an address only
through `#c.uintptr_t`, `rawptr(#c.uintptr_t(n))`, where the program
says in C's own type that the number was one: that type is the one C
promises an address survives the round trip through, and `u64` is
Dado's width, which promises nothing of the kind. `rawptr(n)` of a
`u64` is `ERR0504`.

```dado
package doc_sample

// How far `p` sits past a 64-byte boundary.
public u64 misalignment(const rawptr p):
    return u64(p) & 63

// Back to an address, through the one type C promises the trip for.
public rawptr address(u64 n):
    return rawptr(#c.uintptr_t(n))
```

### A pointer keeps its `const` on the way to `rawptr`

A `^const T` converts implicitly to a `const rawptr`, as a `const T *`
goes to `const void *` in C, so a foreign function that takes a
`const rawptr` is handed a `^const T` as it stands. `rawptr(p)` of a
`^const T` is a `const rawptr`: the conversion forgets the type and
keeps the `const`, and so is `rawptr(s)` of a `[]const T` or of text.
A `^T` converts to either.

**`const` never becomes writable.** No conversion drops it
(`ERR0544`): a `const rawptr` converts to a `^const T` and never to a
`rawptr` or a `^T`, and a view conversion moves bytes between `char8`
and `u8` and keeps a read-only window read-only (`type Ro: []const u8`,
then `Ro(s)`). Where a C header leaves out a `const` its function keeps,
the `foreign` binding may write it (a `const rawptr` parameter), and
the emitter casts for C; that is the one place a declaration is trusted.
`#unconst(p)` answers a `const rawptr` as a `rawptr`, or a `^const T` as
a `^T`: the escape hatch for a promise the program knows to be stale and
no signature can state, reported at every use (`WRN0544`) and kept out of
the standard library and the tools.

### A union is one of its members, and a member converts into it

`union Extent: (Whole, Pending, ToClose)` is exactly one of three types,
with a tag saying which. A member is a **type**, not a name: the
discriminant is the member's type, so members are pairwise distinct
types — two `type` declarations over one shape are one type, and
`distinct` is how two members that hold the same shape are told apart.

**A value of a member's type converts into the union.** `Extent(w)`
writes it; and where the union is the declared type — a `return` from a
function answering it, a local, an assignment, an argument, a slot of a
construction or a literal — the conversion is supplied, as a reference
lends its view there: `return Whole(n)` from an `Error!Extent` function.
It is supplied only where the value's type *is* one member's type, so
the member is the one `Extent(w)` would pick and no other could be. A
value that would only become a member's type by adapting (an `int`, a
narrower width) is not converted, and nor is a member of a member: a
union inside a union is two conversions, and the inner one is written,
`return Outer(Inner(v))` or `return Inner(v)`.

**A member that carries nothing is a `distinct` over a byte**: a shape
with no slots has no value to hold (`ERR0506`), so a case with no data is
written `distinct type Idle: u8`, built as `Idle(0)`, and matched by
`case Idle:`. A union's storage is its largest member's, so the byte
costs nothing.

```dado
package doc_sample

distinct type Idle: u8
distinct type Got: (i32 n)

union Event: (Idle, Got)

public Event poll(i32 n):
    if n == 0:
        return Idle(0)
    return Got(n)

public i32 size(Event e):
    switch e:
        case Idle:
            return 0
        case Got g:
            return g.n
```


## Generics constrain, and never implement

A generic parameter is bound with `$`, and what a function may *require* of one
is written in a predicate before the body. The important word is *require*: the
predicate says what must be true, and never what to do about it.

That line is the whole reason this feature did not become an interface system.
A constraint that could also supply an implementation is a trait, and a trait is
its own construct with its own design, built in a0.12 and described below;
keeping the two apart was a decision rather than an accident of scheduling. A
`where` may ask whether a declaration took a trait on, and the methods then
called are still the declaration's own.

### `where` constrains and never implements

A header `where` is **one** comptime predicate, written on a signature
after the parameter list and before the `:`, stating the domain a
template is for:

```dado
public i32 index_of([]$T xs, T probe) where #has_eq(T):
    i32 i = 0
    for x in xs:
        if x == probe:
            return i
        i += 1
    return 0 - 1
```

It is a gate and nothing more. It selects no body, carries none, names
no implementation and supplies none: a type satisfying the clause is
admitted to the one body the template has, and a type that does not is
refused at the call site (`ERR0919`). There is no spelling of `where`
that means *and here is what to do instead*.

**The selection half was designed and is not built.** A chain of `where`
arms standing in place of a body would want a *list* of predicates
walked by this same evaluator, so it will inherit the one that exists
rather than half of a second one. Until then a signature carries one
predicate and no arms at all, because a field nothing reads cannot be
tested.

One question about a clause needs no call to answer: whether it names
anything the signature binds. A predicate naming no binding is a
constant — true for every call or false for every call — and neither is
a domain, so it is refused once at the declaration (`ERR0920`) instead
of once per call.

### The vocabulary is closed

A predicate is written out of a fixed list, and nothing outside it is
admissible.

**Leaves.** A name the enclosing signature binds, a type spelling, or an
integer literal.

**Operators.** `==`, `!=` and `is` between types; `in` from a type to a
parenthesised list; the six comparisons and the five arithmetic
operators between integers; `&&`, `||` and `!` between the answers.
Nothing else. There is no order on types, so `<` between two of them is
not a false claim but no claim at all, and `is` and `in` both reduce to
the identity `==` already asks.

**`has`.** `T has +, <` holds when every operator listed applies, a
binary one as `T op T`, answered by the same code the operator itself is
decided by — so `has ==` and `#has_eq` cannot give two answers. Written
with a type name in place of an operator, it holds when `T`'s
declaration embeds that type, directly or transitively; it is asked of
the declaration and never of the layout, so a binding that arrived as a
shape written out carries no declaration and is refused rather than
guessed at.

**Predicate words.** One closed roster, spelled with the sigil and
resolved through the same table every other compiler-owned name is. No
second namespace.

The narrowness is the whole design. A wider vocabulary would be a second
constant folder — one walking scopes, raising its own diagnostics and
refusing a binding outright — where this is a walk over about a dozen
node shapes. The cost is paid honestly: a condition the list cannot
express has to arrive as a predicate word or not at all.

### Asked at the instantiation, after the memoisation hit

The predicate is evaluated where the answer is knowable: at the
instantiation, of what a call actually bound. The **call** is what a
refusal underlines, never the template's own line — that line is correct
for every other caller, so blaming it would blame the wrong text.

It is asked at each *new* instantiation, from the point **after** the
memoisation hit. A repeat call binding the same types never re-asks it.
That is not an optimisation: it keeps the number of evaluations
proportional to how many distinct shapes a template is used at and
independent of how often it is called, so no predicate becomes a
compile-time cost by sitting in a hot loop.

The price is the bargain every uncalled template already strikes: a
clause on a template nothing calls is checked only for whether it names
a binding. Nothing evaluates it, exactly as nothing checks the body.

### `#has_eq` is not `#is_key`

`#has_eq`, asked of a binding, is whether `==` applies to it — decided
by the same code that decides the operator, so the word and the
operator give one answer and cannot drift apart.

`#is_key`, asked of the same binding, is whether it may key a map,
which is two further questions: whether `==` is *stable*, and whether
Dado can lay the key out. It is strictly the narrower of the two. `f32`
and `f64` have `==` and are not keys; `#c.int` and its fellow C types
have `==` and are not keys either.

They stay two words because they are two rules, and the narrower one is
asked wherever a type reaches key position anyway — so a binding that a
`where` clause admitted on `#has_eq` is still refused, at that same
instantiation, the moment it is used as a key.


A declaration can take a binder too, and then it is a family of types rather
than one: each argument written after its name is an instantiation, made where
it is written and shared by every later writing of it.

### A generic `type` is instantiated where it is written

A `type` head may bind whole types after its name, and its body writes
them bare. `Pool(i32)` is then a type: the declaration instantiated at
`i32`, made the first time it is written, from the declaration's own
file, and the same type wherever it is written again. A generic
declaration's name alone is not a type, and neither is one written
with the wrong number of arguments; both are refused quoting the head.

```dado
package doc_sample

type Pool($T): ([4]T items, i64 used)

// A recursive container is a pointer away from itself, as any is.
type List($T): (T head, ^List(T) tail)

// `Pool($T)` in a signature reads `T` back out of the argument.
private void put(^Pool($T) p, T v):
    p^.items[p^.used] = v
    p^.used += 1
    return

public i64 filled():
    Pool(i32) ints = ([0, 0, 0, 0], 0)
    put(&ints, 7)
    Pool(f32) reals = ([0.0, 0.0, 0.0, 0.0], 0)
    put(&reals, 0.5)
    List(i32) last = (2, nil)
    List(i32) first = (1, &last)
    return ints.used + reals.used + i64(first.tail^.head)
```

**An instantiation is a declared name, so everything a declared name
does it does.** Its slots are named by the declaration's body, it is
interchangeable with its shape, and its C struct is its shape's, so
`Pool(Vector2)` and `Pool(Size)` over one shape are one struct in the
C. They are still two instantiations — one per argument, each
carrying its argument's declaration exactly as `[]Vector2` and
`[]Size` do — and `--emit=types` lists each as it was spelled,
beside a `generic Pool($T)` row for the declaration itself. A
`distinct` generic is a tag per instantiation.

A `where` on the head is the declaration's **domain**: it is asked of
each instantiation's arguments where the type is written, and an
instantiation outside it is refused there, naming the clause. A body
nobody instantiates is never lowered, which is the bargain a template
has: what is checked is what a program asks for.

A generic body names every slot it has. Embedding splices another
shape's names into this one, which would give each instantiation a
different view, so a member written without a name is refused with
the name to give it; a binder is a whole type and never a count, and a
channel, being one mailbox named after its declaration, belongs in a
declaration that binds nothing.

### Methods and traits on a generic `type`

A method written in a generic body is a template over the
declaration's binders. Each instantiation has its own copy of it,
declared and checked the first time a call or a trait it takes on
reaches it: `Pool(i32)` and `Pool(Vector2)` never share one, and a
method nothing reaches is never checked — so its signature may write
the generic at a bigger argument, made only when it is called. As
with `Vec2.len`, `Pool(i32).push` names one as a function. Inside it,
`T` is the instantiation's argument and `Self` the instantiation;
`self` and `^self` take the value as for any method.

```dado
package doc_sample

trait Sized:
    i64 count(self)

type Stack($T) using Sized:
    [4]T items,
    i64  used,
    void push(^self, T v):
        self.items[self.used] = v
        self.used += 1
    i64 count(self):
        return self.used

public i64 both():
    Stack(i32) ints = ([0, 0, 0, 0], 0)
    ints.push(7)
    Stack(f32) reals = ([0.0, 0.0, 0.0, 0.0], 0)
    reals.push(0.5)
    reals.push(1.5)
    return ints.count() + reals.count()
```

An instantiation is a declaration of its own, named for the generic
and its arguments: its methods, the traits it takes on and its
number as a trait value's implementer are `Stack(i32)`'s, never its
shape's. A `using` on a generic head takes the trait on for **every**
instantiation, and conformance is checked for each at its own
arguments: a method whose signature holds for `Stack(i32)` may not
for `Stack(f32)`, and that one is refused, naming it. There is no
conditional conformance — a trait taken on only where `T` has some
other — so a `using` that needs something of `T` is written with a
`where` that makes it the domain.


## Methods and traits

A trait is that other construct. Behaviour is keyed on a **declaration**, never
on a shape: a method is written in a `type`'s body and called statically, and a
trait prescribes methods and never a shape, taken on by name with `using`. So
two declarations over one shape still share every function written against the
shape, and differ only in what their own bodies say. The grammar comes first —
what a declaration head may say after its name, where a method is written, and
what its first parameter is — and the checking follows it.

### What a declaration head and body may now say

A `type` head reads, after its name and in this order, each part
optional: a binder list `($T, $U)`, the traits it takes on
(`using Drawable, Movable`), a `where` over its binders, and then its
`:`. A `trait` head has the same shape with `extends` where a `type`
has `using`, because a trait builds on traits and a type takes them
on — so each word written on the other head is refused naming the
right one. Nothing else can stand between a declaration's name and
its `:`, so neither word is reserved: `i32 using = 2` and
`i32 extends = 2` stay ordinary declarations.

A method is a line of a `type` body whose name is followed by `(`. A
slot holding a function writes its type first, `R(A) name`, so one
token tells the two apart. Three bodies carry methods: a member list
written one per line, slots and methods mixed; a parenthesized list
on the head line with the methods indented under it; and an alias
with the methods indented under it. Those last two wrote the shape on
the head line, so the block under them holds methods only.

    type Vec2 using Drawable:
        f32 x
        f32 y
        f32 len(self):
            return self.x
        void move(^self, f32 dx):
            self.x += dx

    type Size: (f32 w, f32 h)
        f32 area(self): return self.w * self.h

A method's first parameter is its receiver, written with no type:
`self` for a copy of the value it was called on, `^self` for a pointer
to it, `^const self` for a pointer that only reads: a large value is
read where it is, and a write through it is refused. The word is a receiver only there — `self` is an ordinary name
everywhere else, including a typed parameter called `self`.

A method is promised to raise into a script as a function is:
`#assert_raises` alone on the line above it, in the body, and checked
as the function `Vec2.len` it is checked and emitted as.

A `trait` body is methods only, because a trait prescribes methods
and never a shape: a signature ending its line is one every
implementer writes, and one with a `:` and a suite is a default. A
slot line in a trait is refused naming the `type` it belongs in.

    trait Drawable:
        void draw(self)
        void draw_twice(self):
            self.draw()
            self.draw()

**Methods, traits, a head's `using`, a generic declaration's binder
list and `where`, and a trait written as a value's type are built** —
the last is a trait value, below. A generic trait's binders are read
and refused `ERR0001` where they are written, so a program using one
hears that rather than getting half of it.

### Traits

A `trait` names a set of methods and nothing else — never a slot, since
a trait prescribes methods and never a shape. A signature ending its
line is **required**; one with a body is a **default**, which an
implementer that writes no method of that name gets.

```dado
trait Drawable:
    void draw(self)

trait Shape extends Drawable:
    f32 area(self)

type Square using Shape:
    f32 side
    void draw(self):
        return
    f32 area(self):
        return self.side * self.side
```

A trait is in the type namespace, so a trait and a type of one name in
a package are refused. `extends` names traits and never cycles; a
trait's methods are its own and its ancestors'. A child may give a
parent's *required* method a default, and may not replace a parent's
*default* — only an implementer overrides a default, so each pair of
implementer and method has one body. Two parents asking one name with
one signature ask one method; two defaults or two signatures for one
name are refused at the child, naming both.

**Conformance is declared, at the `using`.** A `type` takes a trait on
by writing `using` it (or a trait that extends it) at its head, and
every required method must then be in its body — or promoted into it
by embedding — with the trait's signature, `Self` read as the
implementer, and the same receiver. A missing or different one is
refused there, naming the line to write. Embedding an implementer
does not make the embedder one.

**A trait written as a parameter's whole type is a binder**: `void
render(Drawable v)` takes any declaration that takes `Drawable` on,
and is instantiated once per implementer, in which `v.draw()` is a
direct call to that implementer's method. `^Drawable v` binds a
pointer the same way. `where T has Drawable` asks the same question
of a template's own binding. A literal or a shape written out
implements nothing — `Drawable` is answered by a declaration's
`using` — and a declaration that does not take the trait on is
refused at the call, naming the `using` to add.

**Taking a trait on publishes the trait's methods through it.** A
binder or a `where T has Drawable` template in the trait's package
calls `v.draw()` on an implementer declared `private` in another
package, as a `Drawable` trait value always could: a method a trait
the declaration takes on prescribes, required or default, is reached
from every file that can name the trait, whatever the declaration's
visibility or the method's. `private` still hides the type's name,
and every method no trait prescribes keeps the visibility it was
declared with.

### Default bodies

A trait method written with a body is a **default**: a template over
`Self`, the implementer. It is instantiated once per implementer that
takes it, when a call reaches it — `v.draw_twice()` on the implementer,
or on a binder's value, or `self.draw_twice()` in another default — and
never by the `using` alone, so a default no call reaches is never
checked. An instance is the implementer's own method as far as any
caller can tell: it is called, and emitted, exactly as a method of that
name written in the implementer's body would be: embedding promotes
it, and `Box.draw_twice` names it as a function value, which
instantiates it as a call would.

```dado
trait Drawable:
    void draw(self)
    void draw_twice(self):
        self.draw()
        self.draw()
```

Inside a default, `self` has **no view**: a trait prescribes methods
and never a shape, so a default reaches `self` only through its
trait's methods, required or default. `self.x` is refused whatever
the implementer's slots are called, and so is a method only one
implementer writes — make it a required method, and each implementer
answers it. A `^self` default writes through the trait's `^self`
methods the same way.

### Trait values

A trait name written anywhere but a parameter's whole type — a slice
or array element, a field, a local, a return, a map value, a function
type's parameter — is a **trait value**: a view of an implementer
stored somewhere else, the pair of its address and its declaration's
number. `#size(Drawable)` is the pair's: two words, 16 bytes where a
pointer is 8.

```dado
trait Drawable:
    void draw(self)

type Scene:
    []Drawable items
    Drawable focus
```

Zero bytes are the empty value, so `Drawable d` with no initialiser
and `[4]Drawable` are empty until assigned. A trait value copies into
another of the same trait, and is passed and returned like any view.
It has no `==`, is no map key and has no rendering — compare or
render the implementers.

**A trait value is made by writing its implementer where one is
asked** — a declaration, an assignment, an argument, a `return`. The
implementer is a place — a name, an element, a field, `p^` — or a `^T`
or `ref T` pointing at one: the pair views it where it is stored, so a
temporary or a constant is refused with *bind it first*. Its type is a
declaration that takes the trait on; a shape written out implements
nothing. A value of a trait that extends the one asked converts as it
stands. `Drawable(b)` is no conversion: there is one spelling. A
`const` implementer is refused, since a `^self` method reached
through the pair would write it.

**A call through a trait value dispatches at run time**: it reaches
the method of whichever implementer the value views, its own or its
default. `self` gets a copy of the implementer, `^self` and
`^const self` the implementer itself, so a write through a pair writes the original.
A call through an empty value stops the program, naming the trait.
A method whose signature mentions `Self` beyond its receiver, or that
binds a type of its own, cannot be called through a value — the pair
does not say which declaration `Self` is — and is called through a
binder or on the implementer instead. A trait value passed to a
binder parameter binds the pair, which dispatches inside.

**Every rule a view obeys, a trait value obeys.** A pair of an
implementer the function's own frame stores does not outlive it —
returned, stored where it outlives the frame, or handed to a function
that keeps it — as a window over a local array does not; a pair made of an element
of a `ref` run is stale after `#append`, `#resize`, `#reserve` or
`#delete` on it; a pair of `#stack` storage stays in its block; and
no trait value rides in a channel's message or crosses to C through an
`export` or a `foreign` signature — C is handed the implementer's own
type.

### The `Allocator` trait

An allocator is two words — a procedure and its state — and
`core:mem`'s `Allocator` is the trait over them: one required method,
`data()`, answering the two words, and a default, `ok()`, asking
whether they carry a procedure. No type names the two words; code that
holds them writes the shape.

```dado
trait Allocator:
    (rawptr(rawptr, AllocatorMode, u64, u64, rawptr, u64) proc, rawptr data) data(self)
    bool ok(self): return self.data().proc != nil
```

**Wherever an allocator is asked, either answers**: the two words — a
rung such as `#default`, a local, a slot, a call that hands them back —
or a value of a declaration that takes `Allocator` on, whose `data()`
is called there, or an `Allocator` trait value, or a `^` of one,
whose `data()` is called through the pair's dispatch — so a
`[]mem.Allocator` of an arena and the heap can each be opened with
`using d:`. That is a verb's last argument, a `using` subject,
`#format`'s last argument, and every parameter, local, slot or return
written as the shape. `Allocator a` as a parameter's whole type is a
binder, instantiated per implementer, and takes implementers only —
so a parameter that must also take a rung is written as the shape.
The two words' slots read as `proc` and `data` wherever they are held.
A trait never crosses to C: an `export` or `foreign` signature takes
the two words.


### Methods

A `type` declaration's body may hold **methods**: functions written
with the declaration, called on a value of it. A member whose name is
followed by `(` is a method; every other member is a slot.

```dado
type Vec2:
    f32 x
    f32 y
    f32 len2(self):
        return self.x * self.x + self.y * self.y
    void move(^self, f32 dx):
        self.x += dx
```

A method is **keyed on the declaration**, never on the shape: `Vector2`
and `Size` over one `(f32, f32)` each have the methods their own body
writes, and `v.describe()` asks the declaration the value was typed with. A
value's declaration travels wherever its type does, and its methods
with it; a `view` renames slots in its own scope and touches no
method. Inside a method, `self` is viewed by the declaration that wrote
the method, whatever the caller's view called its slots.

Every method takes a receiver, `self`, `^self` or `^const self`, written
first with no type; a function of no receiver is a package-level function. `Self`
names the declaration inside its own body. A slot and a method may not
share a name, because `v.name` answers exactly one of them, and a
method is no more visible than its type — an unmarked method is
exactly as visible. A `union`, `cunion`, `enum`, `foreign` or channel
declaration holds no methods: declare a `type` over it and write them
there.

A method is a function in every other way. `Vec2.len2` names it as a
value — `f32(Vec2)`, `void(^Vec2, f32)` for `^self`, or
`f32(^const Vec2)` for `^const self` — and it is
emitted as a direct function, dropped when nothing reaches it.

### Embedding promotes methods

A declaration that embeds another by name takes its methods on for
calls: `type Sprite: (Vec2, i32 id)` makes `s.len2()` call `Vec2.len2`
on a `Vec2` rebuilt from the positions `Vec2`'s slots were spliced
into. Embedding splices slots, so there is no `Vec2` object inside a
`Sprite` for a `^self` or `^const self` method to point at: a promoted
one is refused at the call, naming the member to hold instead. Two embedded
members bringing one method name, or a method and a slot, are refused
at the declaration, as two slots are; a method the embedder writes
itself collides with a promoted one rather than hiding it.

The member is named whole by the name its slots are qualified with:
`s.Vec2` is a `Vec2` read from those positions and `s.Vec2 = v`
stores each of them, but `&s.Vec2` is refused for the same reason.

    Vec2 base(Sprite s): return s.Vec2

Where the embedded type is declared does not matter: one from another
package (`type Desk: (staff.Person, i64 floor)`) or lower in the file
splices the same slots, its methods are promoted, and `d.Person` names
it whole.

A **redeclaration** `type W: V` has `V`'s slots and view and none of
its methods: `W`'s methods are what `W`'s body writes. `V.len(w)`
still calls `V`'s, since a parameter takes any value of its shape.

### Calling a method

`recv.name(args)` calls the method of that name of the declaration the
receiver was typed with, once no slot of that name answers — a direct call, the same C a
call to a function makes. The receiver is passed first, the way the
method takes it:

| receiver written | `self` | `^self` | `^const self` |
|---|---|---|---|
| a place: a name, `s[i]`, `p^` | a copy of it | its address | its address |
| a place reached through `const`, a by-value `self` | a copy of it | refused | its address |
| a temporary `make()`, a constant | a copy of it | refused — bind it first | refused — bind it first |
| a `^T` | a copy of what it points at | passed as is | passed as is |
| a `^const T` | a copy of what it points at | refused | passed as is |
| a `ref T` | a copy of what it holds | the pointer it lends | the pointer it lends |

Through at most one `^` or `ref`: a `^^Vec2` is not a receiver. A
method is called, so `v.len` with no call is refused and names the
function, `Vec2.len`. In a template, calling a method on a value of `$T`
asks `T`'s declaration, so the template is instantiated once per
declaration and each calls its own method.


## A procedure is a tuple in and a tuple out

Nothing in this section is a feature. Everything in it is the axiom arriving
somewhere else — which is the test of an axiom, and the reason this section
comes after the type system rather than beside it.

A parameter list is a tuple. A return is a tuple. So multiple returns are not a
feature that had to be built, named arguments are not a second way to call
something, and *how many values may a function return* is a question that was
already answered.

### A signature is a tuple in and a tuple out

A parameter list is a tuple and so is a return, which is why multiple
returns needed nothing built for them. `(i32 a, f64 b) g()` and a local
written `(i32, f64)` are **one arena entry** — not two shapes that happen
to agree, one interned shape reached by two spellings. A dump under
`--emit=types` shows the single tuple where a reader might expect two.

So *how many values may a function return* is the same question as *how
many slots may a shape have*, and it is answered once.

```dado
package doc_sample

type Pair: (i32, i32)

private (i32 lo, i32 hi) split():
    return (3, 4)

private i32 sum(Pair p):
    return p[0] + p[1]

// `split`'s names are a view over the shape, so its value fills a `Pair`
// with no conversion written anywhere.
public i32 total():
    Pair p = split()
    return sum(p)
```

The names travelling with the view rather than the type is the
consequence people meet first: a caller that does not restate them
reaches the slots by the axes instead, and a name the caller never
declared is not found.

**A function's type is the same two tuples, written return first**:
`i32(i32)`, and a return of several slots spelled whole in front of
the parameters, in a `type` body as anywhere a type is written:
`type Fn: (f32, bool)(i32, rawptr)`. A return that opens with a
prefix (`[]`, `[N]`, `^`, a qualifier) is **bracketed**, because a
prefix takes the whole type after it: `[]i32(i32)` is a run of
`i32(i32)` functions, the same reading that makes `[]Pair(T)` a run of
`Pair(T)`, and the function answering `[]i32` is `([]i32)(i32)`.
Diagnostics, hovers and `#spell` print a function's type that way, so
the refusal of one where the other is wanted (`ERR0504`) shows two
spellings that differ, and its help names the bracketed one.

```dado
package doc_sample

type Fn: (f32, bool)(i32, rawptr)

private (f32, bool) probe(i32 n, rawptr p):
    return (f32(n), p == nil)

private []i32 none(i32 n):
    return nil

private i32 twice(i32 x):
    return x * 2

public i32 calls():
    Fn f = probe
    ([]i32)(i32) mk = none
    []i32(i32) fs = [twice, twice]
    (f32 _, bool at_nil) = f(1, nil)
    []i32 got = mk(3)
    return fs[1](i32(#len(got))) + (1 if at_nil else 0)
```


A procedure that can fail says so in its return type, and what it fails with is
a code rather than a value — which is the one thing about failure that every
other rule follows from.

### A failure is a code, and never a value

A function whose return type carries `!` can fail: `!i32 measure([]const char8 s):`
ends either by `return`, which succeeds, or by `fail` with a nonzero `i32`,
which does not. A failure is never stored — no value's type holds one — so a
failable call is made only by `try`, at the start of a statement. With
nothing after it, `try` passes the failure on to the function it is written
in, which must be failable too, and `return` of the call passes it on whole.
`else:` handles it where it happens, and `else code:` binds its code for the
suite.

**`E!T` says which codes.** With an enum in front of the mark,
`Why!i32 measure([]const char8 s):` fails only with a member of `Why` — an `enum`
or a `distinct enum` backed by `i32`. Every `fail` in it fails with a
`Why`, and every failure it passes on comes from a call failing with the
same enum, so the code a caller binds is a `Why` and one of its members.
That makes it the second thing a `switch` may be exhaustive over: name
every member, and the `else` may be left out. The binding is read-only, so
it stays a member. A member equal to 0 may be declared — an enum that also
names success, `OK = 0` — but is never a failure: no `fail` may use it, no
caller binds it, and a closed `switch` need not name it.

**A constant is judged where it is written; a value is trusted, and
checked.** `fail 7`, `fail Other.A` and `fail Why(9)` are refused: each is
proven not to be a member. A value of `Why` that does not fold — a kept
failure, `fail self.failed`, or a function translating another package's
codes, `fail mine(why)` — is accepted. A `distinct enum` converts from any
`i32`, so such a value need not be a member, but nothing proves it is not,
and the compiler refuses only what it can prove. A code that is 0 at run
time stops the program where it fails, in every build, as any computed
code does; a sanitized build (a dev build, or `--sanitize`) also stops it
where it fails with a code that is no member, rather than letting a
caller's closed `switch` route it into an arm that does not name it.

```dado
package doc_sample

distinct enum i32 Why: (EMPTY = 1, TOO_LONG)

public Why!i32 measure([]const char8 s):
    if #len(s) == 0:
        fail Why.EMPTY
    if #len(s) > 8:
        fail Why.TOO_LONG
    return i32(#len(s))

// Every member is named, so no `else` is written and none is missing.
public i32 size([]const char8 s):
    try i32 n = measure(s) else why:
        switch why:
            case Why.EMPTY:
                return 0
            case Why.TOO_LONG:
                return -1
    return n
```

A plain `!` function passes such a failure on as its `i32` code. An `E!`
function passes on only its own enum's: a failure of another enum, or a plain
one, is handled where it arrives and failed with a member. A `foreign`
function names no enum, because what C answers is not checked here. Across
every boundary the code is the same `i32` either way.

### Where the program is: `#trace()`

`#trace()` answers where the program is, as a `ref []Location`
innermost first: the place it is written, then the place of each call
the run is inside, out to `main` (or a thread's first function). A
`Location` is `([]const char8 file, i32 line, i32 column, []const char8 function)`,
DadoScript's four fields, and the function is named with its package,
`main.update`, a method with its type's, `main.Box.get`. The run is
minted on the ambient allocator and the caller frees it, `#delete(t)`.

What the calls are is known only in a build that keeps the full call
stack: `--debug`, `dado test`, and any build given `--full-trace`
(`--no-full-trace` drops it from those). There each function's entry
pushes a frame on a stack of the thread's own, its every exit pops it,
and each call notes its line and column in the caller's frame first.
Past 4,096 calls deep a call is counted and not kept. Any other build —
a plain `dado build` or `dado run`, `--release` — has no such stack, and
`#trace()` there answers one element, the place it is written: a
constant, and the first element of the full answer, so code that reads
`t[0]` or prints the run means the same in both builds. The same stack
is what a trap prints: a bounds check, an `#assert`, a stale read the
sanitizer caught, or the first report of a narrowing that changed a
value writes the place as `at main.dado:12:5 in main.update`, then one
such line for each call outward, 32 at most and `… N more` past them.
Without the stack the trap writes its own `at main.dado:12:5` line
alone.

### Where it is written: `#location()`

`#location()` answers the place it is written as one `Location`, by
value: `Location here = #location()`. Its file, line and column are
spelled as `#trace()` spells its own first element, and its function
is the one it is written in, `main.update`. It is a constant of static
strings, the same in every build (dev, `--debug`, `--release`,
`--sanitize`, `--full-trace`) and on every target, the web and `#NONE` included:
nothing is allocated, so there is nothing to `#delete`, and it needs no
allocator. It goes wherever a `Location` does — a local, an argument,
a return, a slot. A `#trace()` with no shadow stack to read answers
one element, equal in content to `#location()` written at the same
place; where the stack is kept, that is its first element. DadoScript
writes it `Location()`.

**As a parameter's default it is the caller's place.** A parameter
written `Location at = #location()` is given, by each call that leaves
it out, the place of that call — its file, line and column, and the
function the call is written in — as DadoScript's
`Location at = Location()` is, and as Odin's caller location is. So a
logging function says where it was called from with nothing written at
the call:

```dado
package doc_sample

import "core:fmt"

public void log([]const char8 msg, Location at = #location()):
    fmt.println(at.file, ":", at.line, ": ", msg)

public void start():
    log("starting")
```

A named call that omits it, a method's default and a generic function's
are the same rule, and a call that passes a `Location` passes its own.
Only the direct form is a caller's default: a `#location()` inside a
larger default value is refused, naming it. A call through a function
value applies no default, since a default is not part of the function's
type, and a DadoScript call of a Dado function passes every argument.

**In a `const` or package variable's initializer it folds** to the place
it is written: `const Location here = #location()` is that line wherever
the constant is read, and names no function (a block's `const` names the
one it is in). Every other compile-time position — an array length, a
`when` — takes it as the call it is, and refuses it there, as it
refuses `#trace()` in all of them.

### C's undefined behaviour on the web and on `#NONE`

Dado's own arithmetic has none of the behaviours C leaves undefined: a
`+` wraps, a shift past the width is defined, a zero divisor is Dado's
own check and a `float` narrows to an integer by saturating. C's
undefined-behaviour sanitizer therefore finds C's — a package's `.c`
sources and inline `foreign` C — and natively `dado test`, `--debug`
and `--sanitize` on a build or a run compile it with its runtime. The
web and `#NONE` have no runtime to link, so there a sanitized build
(`dado test --target=web` and `--debug` by default, as natively;
`--sanitize` otherwise) is UBSan alone: signed overflow, shifts,
division by zero and float-to-integer overflow call handlers the
emitted C defines (`dadoc --ubsan-handlers`), and every other check is
a bare trap. On the web the check is reported through the console —
`ubsan: ub.c:2:37: signed integer overflow: 2147483647 + 1 cannot be
represented in type 'int'`, then, where the build keeps the full call
stack (`dado test`, `--debug`, `--full-trace`), the Dado calls it is
under — and the module traps, status 134 from the loader. A
`#NONE` target has nowhere to write: the handler calls
`undefined_behavior` if the program's link defines one, `void
undefined_behavior(const char *check, const char *file, unsigned line,
unsigned column)`, `check` being the check's `-fsanitize=` name
(`signed-integer-overflow`, `unsigned-integer-overflow`,
`integer-divide-by-zero`, `shift-exponent`, `shift-base`,
`float-cast-overflow`), and then traps. `--sanitize` and
`--sanitize=address` there say the build is UBSan alone, and
`--sanitize=thread` is an error. Sanitized or not, a `#NONE` object
asks nothing of the link beyond the hook and the memcpy, memset,
memmove and memcmp every freestanding compiler may call: its compile
turns off the compiler's own default UBSan and stack protector.


Visibility is the one thing here that is **not** downstream of the type system,
and it is worth saying so out loud, because the two look alike and are not.

### Visibility is a name rule, not a type rule

Four spellings and one slot for them: `public`, `private`, file-scoped
`private`, and `export`. Writing none of them means `public`, and writing
`public` says what leaving it out says — so *meant public* and *forgot*
are distinguishable in the source, which is the only reason the redundant
spelling is allowed. Two modifiers in one slot is refused rather than
resolved. The formatter writes back the word that was written and
invents none, and `dadoc --warn-unmarked` asks for a word on every
package-level declaration (`WRN0419`, a warning and never an error).

**`private` hides a name and never a shape.** A `type` declared `private`
is still the tuple it is, and another package that writes the same slots
gets the same type — because the shape was never the package's to own.
That is structural identity holding, not a rule about visibility.
A shape that only `private` types declare is taken, by the compiler's
analyses, to get its values from its own package: they may assume no
other package made or wrote one.
Nor does it hide what a `using` promised: a trait's methods are reached
through the trait wherever the trait is visible, a `private` type's
among them, and the type's other methods stay as private as it is.

**Another package cannot write a `private` type's name**, in a type
position as anywhere: `pkg.Name` of a `private` type is refused
(`ERR0413`), and the shape it stands for is what the other package may
write instead. A `foreign` type is the exception. Its identity is C's,
which is public, so a package that names the C type names the one
everyone does.

The file-scoped form narrows a name to one file of a package and is
otherwise `private`: both emit the same C linkage, and the whole
difference is which Dado file may write the name.

**`private` is per package, not per file.** Two declarations of one
name in one package collide (`ERR0406`) whatever either is marked, the
file-scoped form included, so a `private` helper in one file takes the
name from every other file of its package. A `@test` file sees the
package's other files and not another test file: a helper it declares
collides with a declaration of the package that has its name, and is
unknown to every other test file. Two test files may therefore each
declare a helper of one name.

`export` is `public` plus a promise outside Dado: the symbol is emitted
under the name as written, unmangled, for something that is not this
compiler to call. Inside Dado it reaches exactly as far as `public`
does.

**An `export` is exported on every target**, whether or not anything in
the program calls it: no compiler or linker drops it. In a native
executable it is a visible symbol in the dynamic symbol table, so
`dlsym` and a host that loads plugins reach it; in an object file or a
library it is an ordinary public symbol, and on `#NONE` an external one
the link keeps. On the web target, `#WEB`, it is a **wasm export** under
the same name, listed by `--emit=build` as a `wasm-export` line, so
JavaScript calls it through the instance's exports:

    export i32 add(i32 a, i32 b):
        return a + b

is `instance.exports.add(2, 3)` on a page. The signature crosses by the
target's C ABI, the same on every target: an integer of 32 bits or fewer,
a `bool` and a pointer are `i32`s, an `i64` a JavaScript `BigInt`, `f32`
and `f64` numbers; a `string`, a slice or a tuple is passed by the address
of its bytes in the module's memory (a `string` is its `(ptr, len)` pair),
and one answered is written to an address the caller passes first. **A
failable export keeps the destination word** it has in C: the address its
value is written to comes first, and it answers an `i32` code, 0 when it
succeeded. A program that wants its host to write into its memory exports
its own allocator, `export rawptr alloc(i64 n)`.

The other direction is not an `export`: Dado reaches JavaScript only
through DadoScript, by calling a script's function.

### An import may make its qualifier optional

`import . "core:fmt"` binds the package under its last element, as `import
"core:fmt"` does, and also spells each of its public names bare in that
file: `println("hi")` and `fmt.println("hi")` are the same call. That is
how a Dado program writes a bare `println`: no name is built in. A script
writes the same line, for a Dado package or a package of scripts, and a
class imported this way is named bare (`Goblin`) as well as
qualified (`npc.Goblin`).

A bare name means one thing, and nothing decides between two by
precedence or shadowing. A bare name that two unqualified imports both
supply — or one of them and a declaration of the file's package, or in a
script one of them and a built-in such as `println` — is refused where
it is written (`ERR0309`), naming each spelling it could mean; the
qualified spelling is always there to write. A script's bare `string`,
`int`, `float`, `print` or `println` call that a Dado function of the
script's own package is also named as is refused the same way, and the
repair is the function's name, since a built-in has no other. So two
packages that overlap may both be imported unqualified, and nothing is
refused until an overlapping name is written bare. A declaration in the
importing file that takes a name an unqualified import supplies — a
function, a type, a constant, a class, or a member of a class the file
holds — is refused at the declaration (`ERR0310`). A local or a
parameter is a function's own and shadows a bare import as it shadows
the package's own names. An import belongs to its file, so another file
of the package is not affected.


If the parameter list is a view, then naming an argument is naming a slot —
same operation, no new machinery, and the rules that follow are about
ambiguity rather than about types.

### Named arguments are the parameter list being a view

A parameter list is a view over the argument tuple, so naming an argument
is the same operation as naming a slot — there is no second mechanism and
no extra machinery in the call. Names reorder: `sub(b: 4, a: 30)` is
`sub(30, 4)`.

Three rules hold it together, and each is a refusal rather than a
resolution.

A name must be one the callee declared. A slot may be filled once. And a
call is **all positional or all named**, never a mixture — because in a
mixed call which slot a positional argument fills depends on counting the
names written to the left of it, and that is a rule a reader has to
execute rather than read.

```dado
package doc_sample

private i32 sub(i32 a, i32 b):
    return a - b

public i32 backwards():
    return sub(b: 4, a: 30)
```

A splat fills positions, so it cannot be given a name.

### Operands and arguments are evaluated left to right

A call evaluates its arguments left to right, and an operator evaluates
its operands left to right. A subscript or a window evaluates its base
before what is inside the brackets. An assignment fixes its place
before the value on the right runs, so a store into an element whose
index a call on the right moves lands where the index pointed before
the call; a compound assignment also reads the place there, so it adds
to the value from before the call. A window or a `ref []T` the call
replaces or grows is read where the store happens, and the index is
checked against it again; a map's slot is looked up again, since the
call may have moved the table.

A group assignment evaluates its places, then its right side, and only
then stores, so no store of the group changes where another lands:
`(i, a[i]) = (j, x)` writes the `a[i]` of the old `i`, and
`(p, p^.x) = (q, x)` writes through the old `p`. Where one name is
written as two places, the later one in the list is what stays.

The order is guaranteed for every write, and for every read a write
could change. Where two operands of an operator can each only stop the
program, as two subscripts out of bounds in `a[i] + a[j]` can, which
of them is reported is unspecified.

C leaves these orders unspecified and its compilers disagree, so the
compiler binds an earlier operand to a temporary, or a place's address
to a pointer, wherever one of the two writes something the other could
read. Where no operand writes, nothing is bound. `&&`, `||` and a
conditional value evaluate their right side only when it is needed,
after the left.


A default looks like part of a signature and is not, which is the one thing
about it worth knowing before it surprises somebody.

### A default is call-site sugar and not part of the type

A parameter may carry a default, and the value is folded at the
declaration: it may name a constant and it may not name a call, nor
another parameter — a parameter is not in scope where its neighbour's
default is written, and that is a scope fact rather than an ordering one.
The one default that is not folded there is `Location at = #location()`,
which is the place of each call that leaves it out (see *Where it is
written: `#location()`*).

`nil` is a default for a parameter whose type takes it — a window, a
pointer, a `ref`, a function — and it folds to that type's zero: the
empty window for `[]f64 xs = nil`, the null pointer for
`^Node next = nil`. No address is a constant, but a zero is, and the
zero is what is folded.

```dado
package doc_sample

public i64 total([]const i64 xs = nil):
    i64 sum = 0
    for x in xs:
        sum += x
    return sum

public i64 nothing():
    return total()
```

**A parameter whose whole type is a trait cannot be defaulted.** It is
a binder, instantiated once per implementer, and a call that leaves it
to its default writes nothing that says which implementer to bind, so
that call is refused (`ERR0504`) whatever the default is, `nil` among
them. A parameter that may be absent holds the trait in a record
instead, whose empty value is the default:

```dado
package doc_sample

public trait Source:
    i32 get(^self)

public type Opts:
    Source src
    i32 scale

// `Opts()` is the empty record: no source, and a scale of 0.
public i32 use(i32 a, Opts o = Opts()):
    if o.scale == 0:
        return a
    return a + o.src.get()
```

Defaults are **trailing-only**, and the refusal is at the declaration
rather than at some later call. A positional call fills slots left to
right, so a gap in the middle would be a slot the call could not say it
had skipped. A *named* call may omit any defaulted parameter it likes,
because a named call never had to count.

**A default is not part of the function's type**, which is the part worth
knowing before it surprises somebody: a function declared with two
parameters, one of them defaulted, has a two-parameter type, and binding
it to a one-parameter function reference is refused. The sugar exists at
the call site and nowhere else — the emitted function has no idea.


The last piece is the one that genuinely is a convention rather than a type,
and it is spelled to look like one so that nobody reaches for it in a place a
type is wanted.

### A pack is a calling convention, not a type

A parameter may take the rest of the arguments. Two spellings, and the
difference is what the caller may write.

A homogeneous pack takes any number of one type. `#any` takes whatever
the call writes, each argument keeping its own type — and the function is
instantiated once per *sequence* of argument types, so the body is
compiled knowing exactly what it was handed. Neither one is a runtime
list and neither allocates: the storage is a compound literal in the
caller's own block.

**A pack is not part of a function's type.** It cannot be written in a
function reference, and it cannot cross into a `foreign` signature —
where it would have to mean C's own variadic convention, which is a
different thing that this language does not promise to match.

```dado
package doc_sample

// `#len` over a pack is the count the call wrote, known at compile time.
public i64 count(..#any xs):
    return #len(xs)
```

One parameter may be the pack and it is the last.


## Control flow, and what it refuses to be a concept about

Every construct here could have been an abstraction. A condition could have
been anything coercible to truth; iteration could have been a protocol a type
implements; a `switch` could have been pattern matching. None of them are, and
in each case the same reasoning applies: the construct answers from the shape
in front of it, and there is nothing a program can implement to change the
answer.

That is a real cost and it buys one thing — a reader can tell what a loop does
by looking at what it walks, without finding out what somebody taught the type
to mean.

### A condition is a `bool` and nothing else is read as one

C takes any scalar and calls zero false. This does not, and the reason
is the mistake it prevents: an `if` written over an integer is how a
comparison against zero gets written by accident, and the two read
identically on the page.

One rule, one place: the same check answers for `if` and for the
conditional `for`, so the two can never drift apart.

`if` is a statement and produces no value; a conditional **value** is
`a if c else b`, which is an expression and not a statement `if`.

An `else if` chain is flat rather than nested, and an `else` binds to the
`if` at its own indentation — layout is the block delimiter, so the
dangling `else` the C-family grammars argue about cannot be written.

### The conditional value

`a if c else b` is `a` when `c` holds and `b` when it does not, and only
the one taken is evaluated. It is the loosest expression there is and
right-associative, so `a if c else b if d else e` chains to the right
with no parentheses. A newline ends it, so its `else` is on the same
line — except inside brackets, where a line continues until they
close, as it does for any expression: `(a if c` and `else b)` on the
next line is one value. The condition is a `bool`, as every condition
is.

**The two arms are one type**, and nothing is found in between: no
widening, no common type, no conversion supplied. An untyped literal in
one arm — `#LEN` among them — takes the other arm's type, exactly as it
takes a typed sibling's in an array literal, so `n if n > 0 else 0` is
`n`'s type whatever that is. So does an arm of `int` or `float` beside
an explicit width of its kind: the explicit width is the value's type,
on whichever arm it is written. Two arms of two other types are
refused, and the repair is the conversion written on the arm that
should change.

```dado
package doc_sample

// A folded constant: package-level, outside every `when`, and so
// visible to everything downstream — a `when` included.
const i32 PAGE = 16384 if #OS == #DARWIN else 4096

public i32 limit(i32 base, bool verbose):
    return base if base > 0 else PAGE if verbose else 256
```

It is an expression and not a statement: written on a line of its own it
is a value thrown away, and refused as one. What runs something only
when a condition holds is an `if`.

### An empty block says `pass`

A block is never empty: the `:` that opens one is followed by an
indented line, so an arm, a loop body, a `case` or a function with
nothing to do writes `pass`, the statement that does nothing:

```dado
package doc_sample

public i32 clamp_low(i32 n):
    i32 out = n
    if n < 0:
        out = 0
    else:
        pass
    return out
```

It is the one spelling. Assigning a place to itself, `x = x`, is not
another: it does nothing, so it is linted (`LNT0606`), and the lint's
help names `pass`.


The loop is where the refusal is sharpest, and where the axiom shows up for the
last time in this arc.

### Iteration is stride, not a concept

There is no iterator in this language: no trait to implement, no hook to
provide, nothing a program can make walkable. What may be walked is
decided by one closed question — *does this shape have one element type*
— and the answer comes from the layout.

That is the tuple axiom paying out again. An array is a tuple whose slots
share a type, so every element sits the same distance from the one before
it, and a loop variable has a type to have. A shape whose slots differ
has no single element type, so there is nothing for the loop variable to
be; the refusal is a fact about the shape rather than a feature nobody
wrote yet.

A slice walks, a string walks as its code units, a map walks as key and
value, and a value that is not a tuple at all walks once as itself — that
last one falling out of *a one-slot tuple is its element* rather than
being a case. A channel walks as its parameters, destructured, through
`#peek` or `#drain` — any number of them, and one name binds the whole
message as its tuple.

```dado
package doc_sample

// `Vec2` is two slots of one type, so it is `[2]f32` and it walks.
type Vec2: (f32 x, f32 y)

public f32 total(Vec2 v):
    f32 sum = 0.0
    for a in v:
        sum += a
    return sum
```

A range is the exception and is not a value: it is a thing to count
through, and what it binds is what it counts in.

### A value's slots, walked at compile time

`for name, slot in #slots(a):` walks the slots of the declaration `a`'s
type was written with, in the order it declares them. It is not a loop:
the body is written out once per slot and each copy is checked on its
own, so `slot` has that slot's own type — no box, no tag, no dispatch at
run time — and `name` is that slot's name as a `[]const char8` constant, the
text `#names` gives for the same position.

```dado
package doc_sample

type Point: (i32 x, i32 y)

// Written out twice: once with `name` = "x" and `slot` = `p.x`, once
// with "y" and `p.y`.
public i32 sum_except(Point p, []const char8 skipped):
    i32 total = 0
    for name, slot in #slots(p):
        if name != skipped:
            total += slot
    return total
```

Two bindings are the name and the value, a map's order; one binding is the
value. The value is a copy, as a `for` over an array binds one, and
`for name, &slot in #slots(a)` binds each slot's address instead, which
is how a reader fills a value in. With no loop left in the program there
is nothing for `break` or `continue` to leave, so one aimed at the walk is
refused; guard the rest of the body with an `if`.

The point is generic code. A template walking `#slots(a)` is
instantiated once per declaration, and calling itself on a slot's value
instantiates it at that slot's type. Inside a template a value with no
slots — a number, a string, a slice — walks zero times, so the same body
renders a leaf and walks a declared type, and one function serializes
every declared type there is. Written where the type is fixed, the same
walk is refused, because it could only ever do nothing. So are a pointer
(walk `p^`), a union, whose members are alternatives rather than parts,
and a shape no declaration named, which has no names to give.


`switch` is where a reader's expectations from other languages are most likely
to be wrong, and the surprise is in the *opposite* direction from the usual
one: the construct people expect to be exhaustive is not, and the one they do
not expect to be is.

### Exhaustive over a union or a bound failure, never over an `enum` value

A `switch` compares a scrutinee against arms. The scrutinee is evaluated
once, arm values are constants, and an arm an earlier arm already covers
is refused rather than left unreachable.

The rule worth knowing before it surprises somebody: **a `switch` over an
`enum` always needs an `else`, even when every member is named.** An
enum's members are the values somebody wrote down, not the values the
type can hold — the backing is an integer and a value need not be one of
the members — so promising exhaustiveness there would be promising
something the type does not support.

**A union discriminant is the one thing in this language closed by
construction**, and it is the one place the `else` may be dropped: when
the arms name every member there is nothing left for an `else` to catch.
An arm that binds a name gets that member's type inside its body, which
is narrowing with no flow analysis anywhere — the type comes from the arm
rather than from a deduction about what ran before it.

**The failure an `E!` call answered is the other**, bound by its
`else` as an `E`: every code such a function fails with is a member —
a constant checked to be one where it is written, a value of `E` checked
where it fails in a sanitized build — and the binding is read-only, so a
`switch` over it that names every member needs no `else` either, and one
that leaves a member out is refused naming it.

```dado
package doc_sample

union Shape: (i32, f64)

// Every member is named, so no `else` is written and none is missing.
public i32 size(Shape s):
    switch s:
        case i32 n:
            return n
        case f64 f:
            return i32(f)
```

`fallthrough` hands control to the next arm and is legal only as the last
statement of one, in a value `switch` that has a next arm. It is refused
in a union `switch`, where each arm binds a different narrowed type and
there is no shared body for control to arrive in.

An arm may name several values: `case a, b, c:` is **one** arm. It
matches when the scrutinee is any of them, opens one scope over one
body, and takes part in the first-match rule value by value — a value an
earlier arm, or an earlier place in the same list, already names is
refused as a whole arm would be. A list is written over a value `switch`
and not over a union, where an arm narrows the value to one member's
type and one body cannot see it as two.

**The `else` stays, and it is not where a member goes.** A `switch`
whose arms name members of one `enum` is told about every declared
member no arm names — a lint, an error under `dado` check and build,
as an unread name is — so adding a member shows every
`switch` it reaches instead of routing it silently into the `else`.
The `else` is for a value that is no member at all — so over a failure
bound from an `E!` call, which is always a member, it may be left out
once every member is named, and one left out is then an error that
names it. Where a member
wants what the `else` does, name it in an arm that says so; one that
wants what another arm does goes in that arm's list, `case a, b:`, and
shares its body. Code that tests a
few members and treats every other alike is an `if`, which claims
nothing about the rest.

A `case` arm ends where its body ends, and `fallthrough` is how one
continues — so **`break` is refused inside an arm**, `else` included.
In C, C++, Java, JavaScript, C# and Go a `break` there leaves the
`switch`; here it would leave the loop around it, the same text with a
different meaning. A `break` meant for the loop goes after the `switch`,
or the arm returns. **`continue` inside an arm is allowed**, and means
what it means in C and Go: the next iteration of the enclosing loop.


Two constructs are left, and neither is about choosing between values. One
chooses between *programs*, before the program exists.

### `when` selects, and the arms it does not select barely exist

`when` is the compile-time branch. Exactly one arm is selected; the
others are lexed and parsed and **nothing else** — not resolved, not
checked, not emitted, and the names they declare do not exist. That is
what lets an arm name a header, a symbol or a type that is absent on this
target: the arm for another platform is never asked to make sense here.

Selection happens before checking, and the condition is folded in an
environment fixed before any arm is taken: compiler definitions,
literals, and package-level constants declared outside every `when`. A
condition may not name something a `when` declares, because selection
decides which names exist and a condition that depended on that would
have no answer to start from.

A bare name in a condition is its own package's constant when the
package declares one, as it is on any other line, and otherwise the one
package that does; a name two other packages declare is refused
(`ERR0903`) until it is qualified with an import's binding,
`lib.ROLE`. A build reaches a `@const` the same way: `-D NAME=value`
names the one declaration of `NAME`, and where two packages each declare
one, `-D package.NAME=value` names one of them and leaves the other at
its default. So two libraries may each guard test-only code with a
`@const bool FAULT_HOOKS`, and `-D libtess2.FAULT_HOOKS=true` compiles in
one library's hooks and not the other's.

Only a name known before the program runs may be branched on — `#OS`,
`#ARCH`, `#TRIPLE` and their members. The `#` sigil splits by case and
the split is one-way: the half the compiler owns promises nothing at
compile time, so there is no spelling of it a `when` can select on.

**The admitted cost is that an untaken arm rots.** It parses long after
it has stopped meaning anything, and nothing reports that until somebody
builds for the target it belongs to. Covering the combinations with real
programs is the only thing that finds it.

A `switch` is not an alternative: every arm of a `switch` is checked and
emitted, including the arms a given build can never take.

**A build invariant is written `#static_assert(COND, "message")`**, at
package level. Its condition is folded exactly where and as a `when`
condition is — so it may name `#` definitions and package-level constants
declared outside every `when`, and a `#size` or a function call is
refused with the `when` rule's own reason — and a build in which it folds
to `false` is refused with the message. The refusal says where each
operand's value came from, because the usual culprit is a `-D`:

```dado
package doc_sample

@const i32 RING_CAPACITY = 64

#static_assert(RING_CAPACITY & (RING_CAPACITY - 1) == 0, "RING_CAPACITY must be a power of two")
```

Built with `-D RING_CAPACITY=63`, that is refused, naming the flag. One
inside an arm a `when` did not select is never folded, like everything
else there.


The other is about leaving — and about making the leaving say so at the point
the thing was acquired, rather than at each of the four exits.

### `defer` runs at scope exit, not at function exit

A deferred statement runs when the block it was written in ends — so one
inside a loop body runs at the end of **each** iteration, and every
iteration starts from the same state the caller's did. Within a scope
they run in reverse order of registration, which is the order that makes
a pair of acquisitions unwind correctly without anybody thinking about
it.

There are four exits and all four unwind: the end of the block, a
`return`, a `break` and a `continue`. A `return` unwinds every frame up
to the function; a `break` or `continue` unwinds up to the loop. What a
deferred statement may **not** be is anything that leaves the scope it is
unwinding — a `return`, a `break`, a `continue`, another `defer`.

Several statements are deferred together with `defer:` over an indented
suite. Its lines run in the order they are written, as one deferred
unit that takes its place among the scope's other defers like a single
`defer` does, and each line is held to what a single `defer` takes:

```dado
package doc_sample

public i64 total(i64 n):
    ref []i64 sizes = #make([]i64, 0)
    ref []i64 seen = #make([]i64, 0)
    defer:
        #delete(sizes)
        #delete(seen)
    for i in 0..<n:
        sizes = #append(sizes, i)
        seen = #append(seen, i)
    return #len(sizes) + #len(seen)
```

An exit that leaves several scopes leaves them **one at a time**,
innermost first: each scope's deferred statements, then the allocator
and the script sinks its `using` displaced put back, then the next
scope out. So a deferred statement runs under the allocator and sinks
that were in force where it was written, whichever exit reaches it — a
`defer` at the top of a function is not served by a `using` suite a
`return` happens to leave from.

`quit` is the exception and it is preservation rather than a decision: it
ends the process, and pending deferred statements do not run. Covering
that would be a language change rather than a fix.

A deferred statement may be marked to run only when a **failure** leaves
the scope. That is one stack with the ordinary ones, in the same reverse
order, and every non-failing exit skips it — which is how a release runs
on the way out of a function that gave up, without the success path
paying for a flag.

A cleanup that can itself fail — a flush, a close, a commit — is
deferred with `defer!`: `defer! flush(h)` holds one failable call made
alone, runs at every exit like a plain `defer`, and passes its failure
on. If it fails while the scope is otherwise succeeding, the function
now fails with its code, running the rest of the unwinding as a
failure; if a failure is already leaving, the call still runs and the
first code is the one kept. It sits on the same stack as the others, so
a `defer fail` registered *before* it runs after it and sees its
failure. It stands only in a failable function (`ERR0714`); a plain
`defer` of a failable call is `ERR0611` and a deferred `try` is
`ERR0707`, and both name `defer!` as the repair. The success path pays
one `int32_t` slot in the function's frame, tested where each exit ends.


## Channels: handing a value to another thread

A frame loop, a worker pool, an input backend and a network thread all need the
same thing — hand a value to another thread without a lock and without losing
it — and a program that answers it four times answers it four ways. A channel
answers it once, typed, with what may travel checked, and with one layout the
other side of any boundary can read.

### A channel is a mailbox: many producers, one consumer

`#channel(N) name(params)` declares one, at package level or as a member of
a `type`: a typed, bounded, lock-free mailbox of `N` messages, each one
the parameters' fields. `#channel(latest)` keeps only the newest message
instead. Its storage is static or inline in the value that holds it, and
its zero bytes are the empty channel, so it needs no initializer and
nothing runs before the program starts — which is also why it works on a
target with no operating system at all.

`#send` hands a message to it from any thread and never blocks, its
arguments checked as a call's are. **A queue's `#send` fails when the queue
is full, and the program says what that means**: it is written under
`try`, failing with a code or handling it in a suite, exactly as a map
read that finds nothing is. A `latest` channel's `#send` replaces the value
nobody took and cannot fail, so it takes no `try`.

The consumer walks what is queued with `for`: `#peek` looks and consumes
nothing, `#drain` takes, and `#drain(ch, count)` takes at most that
many. A walk is a snapshot — it sees what was queued when it began and
always ends — and a `#drain` **commits when its loop ends, by any exit**:
running off the end, `break`, `return`, or a failure passing out of the
body. An entry whose body began is consumed. `#drain(ch)` alone on a line
is the discard. `#len` counts, from any thread.

```dado
package doc_sample

const i32 FULL = 1

#channel(32) pressed(i32 id, bool down)
#channel(latest) resized(i32 w, i32 h)

!i32 input(i32 id):
    try #send(pressed, id, true) else FULL
    #send(resized, 800, 600)
    return 0

i32 frame():
    i32 held = 0
    for id, d in #drain(pressed):
        if d && id != 0:
            held += 1
    i32 area = 0
    for w, h in #drain(resized):
        area = w * h
    return held + area
```

**What a message may hold is what can outlive the sender.** Plain data is
copied into the slot. A window, a pointer, a string, a map or another channel
is refused, because each is a view of storage the sender keeps. A `ref`
written as a parameter of its own **moves**: a successful `#send` writes
the sender's place nil and reading it afterwards is refused, while on the
path where the queue was full it is still the sender's. A `#drain` binds it
as the owning `ref` and a `#peek` as the view it lends; a `latest` channel,
which overwrites, takes none.

**A value holding a channel is never copied** — it is one mailbox at one
address, and a copy would be a second — so it is reached through a
pointer. And a channel has one consumer: a debug build traps when a second
thread walks one, naming the channel and both threads, and two thread roots
that both walk one package-level channel are a warning, an error under
`--strict`. A consumer that is done hands the channel on with
`#release(ch)`, a statement of its own: the next thread to walk it
becomes the consumer, and a channel the program releases is not linted.


## Threads on the web

A web build is one thread unless it asks for more, because a thread on the web
is a worker sharing the module's memory, and a page gets a shared memory only
when it is served for one.

### `--web-threads`: a threaded web module

`./dado build --target=web --web-threads` (and the driver's run and test
commands with the same two flags) builds a module whose threads are real. The C is compiled
with wasm's atomics and bulk memory (`-matomics -mbulk-memory`), and the
module imports a **shared** memory of at most 1 GiB, which the loader
creates and hands to every worker it starts. `threads.spawn` becomes a
host call carrying a function-table slot and a pointer; the loader answers
it with a worker — node's worker threads, a `Worker` in a page —
that instantiates the same module on the same memory, points its stack
pointer at a 1 MiB stack the spawner allocated, and runs the thread there.
Each worker gets its own thread-local block before anything runs, so the
ambient allocator and every `@thread_local` variable are per thread, as
they are natively. `#heap` and the console each take a lock.

**`threads.join` waits**, with `memory.atomic.wait32`. Node's main thread may do
that; **a browser's main thread may not** — the engine traps a wait there —
so a join on it is refused: it answers `false` and says why on standard
error. Join from a worker instead, or have the thread set a flag the frame
loop reads. A thread that traps ends the program with status 134, as an
abort on a native thread ends the process.

**A page serving a threaded module must be cross-origin isolated**, or it
has no shared memory at all. The document is served with both headers:

    Cross-Origin-Opener-Policy: same-origin
    Cross-Origin-Embedder-Policy: require-corp

Without `--web-threads` a web build is single-threaded, its atomics are
plain loads and stores, and a `threads.spawn` it reaches is refused at
compile time, naming the flag (`ERR1033`). The flag with any target but
the web is refused too: a native build has its threads already.


## The page

A web build writes the page that runs it in a browser, from a template the
author owns: ordinary HTML with comments the build fills in.

### The page: an HTML template with `dado:` markers

`./dado build --target=web` writes, beside `<package>.wasm`, a page that
runs it in a browser: `<package>.html`, the `loader.js` it loads, and,
for a `--web-threads` build, a headers file named _headers. The page comes from a
template the author owns, given with `--html=<template.html>`; without
one the toolchain's default is used, which holds the markers and a
`<pre id="dado-output">` for the program's output.

A template is ordinary HTML. Where it writes `<!-- dado:NAME -->` — a
comment, so the template opens and validates as a page of its own — the
build writes the marker's output:

* `dado:importmap` — the `<script type="importmap">` mapping the
  JavaScript modules the build writes beside the module to their files,
  with each file's hash: a program that hosts DadoScript scripts has one,
  for the scripts the build writes beside the module.
  Nothing, when the build writes no such module. **Required.**
* `dado:preload` — a `<link rel="modulepreload">` for each of those
  modules.
* `dado:loader` — the `<script type="module" src="loader.js">` that
  fetches the module, instantiates it and runs its entry point. **Required.**
* `dado:title` — a `<title>` naming the package. Write your own `<title>`
  instead to call the page something else.
* `dado:base` — a `<base href>` from `--base=<prefix>` (default `./`), so
  the page works from a subpath or loads its files from another origin.

Every file the page references is a file of its own, never inlined, and
each reference carries `integrity="sha384-…"`, so a page served under a
Content-Security-Policy with no `'unsafe-inline'` runs: such a policy
needs `'wasm-unsafe-eval'` in `script-src` for the module itself, and,
when the import map is not empty, the hash the build prints for it.

A program that hosts DadoScript scripts runs on the page as it runs natively.
The build writes its scripts beside the module, in `<package>.scripts/`,
and names each file in the module's build manifest; the page preloads
every one with its hash, the import map holds every hash, and the
loader's tag names the scripts' `registry.js`, which the loader imports
before the entry point runs — on a threaded page, in the worker that runs it,
and again in each thread's. A script file changed after the build is
refused by the browser, and the program does not start.

A release build (`--release`) writes the scripts as one file: every
module the compiler emitted — each class's, and the runtime's — is
wrapped in a function of `registry.js` itself, which also holds the
registry's table, so the page preloads one file with one hash for them.
The scripts' own JavaScript modules and `dado-exports.js` stay files of
their own, each preloaded with its hash. Nothing in it is evaluated from
a string, so the strict policy above still holds. A dev build keeps one
file per module, for `#script_reload` and a readable stack. `dado build
--release` warns when its page still loads more than ten files — the
module and its manifest, `loader.js` and its modules, and the script
files.

A template is refused at build time (`ERR1034`), naming the marker and
the repair, when a required marker is missing, a marker is written
twice, a `dado:` name is not one of the five, or a marker stands where
its output cannot work: inside a `<script>`, `<style>`, `<template>`,
`<textarea>` or `<title>` body; `dado:importmap` after a module script,
after `dado:preload` or after `dado:loader`; `dado:base` after a marker
that writes a URL.

On the page, standard output and standard error go to the console and
into `<pre id="dado-output">` (made at the end of the body when the
template has none), standard error in a `<span class="dado-stderr">`.
When the program ends, its status — what the entry point returned, 134 for a trap, 2
when the loader could not start it — is written into the element whose id is
dado-status (made when absent), set as `data-dado-status` on the `<html>` element and
on `window.dadoPage.status`, and announced with a `dado-exit` event. A
`?dado-seed=N` in the page's address pins the hash seed, as
`DADO_HASH_SEED` does for `./dado run`.

The module's stack comes first in its memory, below its data, so a
recursion too deep for it runs out of bounds and traps — 134, with
`dado: the module trapped` and the engine's reason on standard error,
after what the program printed before it — instead of growing down into
the program's globals. It is 8 MiB in every build, dev, test and
`--release` alike, so a recursion that fits one fits the others. A
`--web-threads` worker's stack is not guarded: it is 1 MiB from the
heap, and an overflow there writes into the block below it.

A threaded page (`--web-threads`) must be cross-origin isolated, so the
build writes _headers beside it — the static-host convention — with
`Cross-Origin-Opener-Policy: same-origin` and
`Cross-Origin-Embedder-Policy: require-corp`. A page served without
them does not run the program: it says, on the page and on the console,
which of the two headers is missing. A threaded page runs its entry point in a
worker, where `threads.join` may wait, and each thread in a worker of
its own.

`./dado run --target=web` still runs the module under node; the page is a
build artefact, run by a browser.


## The manifest

What a build publishes — Dado's exports, the shapes they reach, what the scripts
export — is one JSON document the compiler writes, and every other format a
caller wants is a separate program that reads it.

### The manifest: the build's public surface, as JSON

`dadoc --emit=manifest` writes one JSON document describing what a
build publishes — **public declarations only**, from both dialects:

    dadoc --emit=manifest --package game
    ./dado build game --manifest=h,dts

* **Dado's `export`s** (`dado.functions`): each one's Dado signature, its C
  symbol and C prototype, the failure convention a failable one keeps —
  an `int32_t` code, and the destination its value is written through —
  and on the web its wasm signature;
* **the shapes those signatures reach** (`dado.types`): tuples, slices,
  strings, maps, unions, enums and `distinct` tags, each with its C name,
  its members and, where the compiler can say, its size, alignment and
  every member's offset — for the target named at the top
  (`target.pointer_bytes`), never another;
* **what the scripts publish** (`dados.classes`, `dados.functions`): each
  exported class with its constructor, fields and methods, each package
  function, every type as the DadoScript spelling and as what a JavaScript
  caller receives;
* **the public channels** (`dado.channels`): name, kind, capacity, the
  message's fields, and an index, its place in name order among all
  the program's channels.

Every entry carries its `dialect`, its `span` (file, line, column and
byte range) and its `doc`: the `//` comment lines directly above the
declaration, with no blank line between. Private declarations and
function bodies are never in it.

The first field, `"schema": "manifest/1"`, names the format: a reader
checks it, and a change that would break a reader changes the number.
The format is `tools/manifest/schema.json`, a JSON Schema the gate
validates every manifest against.

**Other formats are extensions**: separate programs that read the
manifest on standard input and write their one output to standard
output. Two are official — `h`, a C header declaring every Dado export
with the types it needs, and `dts`, the TypeScript declarations of what
the scripts publish (`--emit=js-package`'s `index.d.ts` is written by
it). `./dado build --manifest=h,dts` runs them beside the build; a path
in the list names a third-party one.


## C beside Dado

A program that uses a C library names it where the program is written, and the
compiler writes the C around it; so the places a header, a `.c` file and a
macro meet are the compiler's rules and nothing a C build file would say.

### A header goes into every unit, and a `.c` file beside the package is its own

A `foreign "x.h":` block names a header, and the generated C includes
it at the top of **every** unit the program is cut into, not only the
one that calls it. That is right for a header that declares and wrong for
one that also defines: a function or an object a header holds outside
static is then defined once per unit, and the link refuses it
(`duplicate symbol`). A single-header library whose implementation is
unguarded, such as a generated amalgamation, cannot be named in a
`foreign` block; name the library's ordinary headers, and compile the
amalgamation as a `.c` file (below).

**A define clause whose name ends `_IMPL` or `_IMPLEMENTATION` is an
implementation switch.** The usual single-header library defines its
functions only where the program asks, a define of its implementation
macro before the include, and the clause asks it for the program once:

    foreign "stb_truetype.h" define "STB_TRUETYPE_IMPLEMENTATION" link "-lm":

The switch, the program's other defines and the headers go into a unit
of their own, compiled once while nothing of theirs moves; every other
unit includes the header without the switch, so it sees the declarations
and none of the bodies. Any other define clause is written above the
includes of every unit, as a feature macro must be, since one read
after `<stdint.h>` is read by nothing.

**A `.c` file in a package's directory is compiled and linked with the
program**, found by directory and not by a `foreign` block, so one that
merely sits beside the `.dado` files is in the build. It sees the
package's directory as an include path, so the header beside it is found
by its bare name. That is the other way to run a header's implementation:
a sidecar of two lines, the implementation macro defined and the header
included, beside a `foreign "x.h":` block that has no define clause,
defines everything once. A `.c` file that is not meant to be part of the
package has to move out of its directory, and a sidecar that defines
`main`, or a name the generated program defines, is a link error naming
both files.

**A sidecar is compiled with the program's warning flags, but a warning
in it does not fail the build.** It gets `-Wall -Wextra -pedantic` and
no general `-Werror`, so a third party's warnings print, and only a call
of an undeclared function or an integer and a pointer converted without
a cast are errors. The other words of a flags clause, a `-D` or an `-I`,
reach a sidecar's compile; its `-Wno-` words do not, since they quiet the
header's own include in the generated C and nothing else. To quiet a
sidecar, write the pragma in it, before the include
that warns:

    #pragma GCC diagnostic ignored "-Wunused-parameter"
    #include "lexbor_single.h"

**C's `_Bool` is `#c.bool`, and it is not `bool`.** The two are one type
in the emitted C and two in Dado, so a `#c.bool` is not a condition
(`ERR0702`), does not mix with a `bool` under `&&` or `||`, and takes no
`true` or `false` where it is declared, assigned or answered (`ERR0504`, `ERR0701`). The conversion
is written in each direction, `bool(ok)` and `#c.bool(true)`:

```dado
package doc_sample

public bool both(#c.bool a, bool b):
    return bool(a) && b

public #c.bool flag(bool b):
    return #c.bool(b)
```

### Paths, macros, names and memory where C meets Dado

**A relative `-L` in a `link` clause, and a relative `-I` in a `flags`
clause, name a directory of the package that wrote the block**, from
wherever `dado` runs: `link "-Lvendor -lpf"` finds `<package>/vendor`,
written `-Lvendor` or `-L vendor`. An absolute path is taken as
written, and `DADO_LDFLAGS` and `DADO_CFLAGS` add flags to every build.

**A header's macros are in force in every package's C.** Every unit
includes every `foreign` block's header, so a macro one defines applies
to the C of every package in the program, not only the package that
named the header: a header that defines `total` (as zlib's `Z_PREFIX`
renames its functions) renames a local `total` of another package too.
A macro that stands for a name renames the declaration and each use
alike, and the program builds.

**A sentinel macro is a foreign `const`.** A header that spells a value
as a macro, as SQLite's `SQLITE_TRANSIENT` is `((sqlite3_destructor_type)-1)`,
is bound by declaring the macro's name as a constant of the type it is
passed as, and the C names the macro:

    type Destructor: void(rawptr)

    foreign "sqlite3.h":
        const Destructor SQLITE_TRANSIENT

A function value is never made from an address, so
`Destructor(rawptr(i64(-1)))` is refused (`ERR0504`).

**The C names `dado_<package>_<function>` are the compiler's.** A
`foreign` function whose C name has that form, one single underscore between
two identifiers after `dado_`, is refused (`ERR1029`), as is one named
as a function this program emits. Any other name is free: `dado__x`
(a doubled underscore is the mangling's escaped one), `dado_sys_sbx_peek`, or
a name without the prefix.

**A (pointer, length) pair from C is a window: `p[0..<n]`.** A range
over a `^T` makes a `[]T` over C's memory (`[]const T` over a
`^const T`), nothing copied. Nothing checks `n` against what C
allocated: the length is the program's claim, as `cstring(p)`'s NUL is,
and the window is checked against `n` from then on.


## What `dado` decides before the compiler runs

What the driver defaults, where it keeps its caches and which compiler it
takes a name to be change whether a program builds, and what a check means,
without a word of any of it in the source.

### Checks, builds, runs and tests are strict, and the target is a variable

**The driver passes `--strict` to the compiler** on every dado check,
build, run and test, so a lint that is a warning while the compiler
is run by hand — `LNT0412` for a name never read, `LNT0731` for a
`switch` over an `enum` that does not name every member — is an error
here. `--lenient` drops the flag and makes them warnings again. A
lint's note says so: "a lint, an error here because `dado`
check/build/run/test pass `--strict`; `--lenient` makes it a warning".

**`DADO_TARGET` is the target a check reads.** `#OS` and `#ARCH` are
those of the C compiler's own target unless the environment names a
triple, and a `when` arm the target does not select is not checked: a
package whose code all sits under `when #OS == #DARWIN:` checks as
empty on Linux and says ok. To check the arms another system takes,
name it:

    DADO_TARGET=aarch64-apple-darwin dado check game
    DADO_TARGET=x86_64-pc-windows-gnu dado check game

A dado build with it set is a cross-compile, and needs a C compiler
that builds for the triple, which `--cc` names.

### An install keeps its caches inside its own folder

An installed toolchain puts everything it makes under its own folder, so
that uninstalling it, which deletes the folder, leaves the home directory
as it found it: zig's two caches and the script engine's archives go
under the install's `cache/` (`cache/zig-global`, `cache/zig-local`,
`cache/quickjs`). A checkout of the repository sets none of this and
uses zig's own defaults.

Three variables move them, and one already set is left alone:
`ZIG_GLOBAL_CACHE_DIR`, `ZIG_LOCAL_CACHE_DIR` and `DADO_QJS_CACHE`.
`XDG_CACHE_HOME` and `DADO_BUILD_DIR` do not move the zig caches, nor
does anything else: a build asks zig for the folders above and zig says
so when it cannot open one. **An install the user cannot write to**, a
read-only mount or a system folder, cannot make its `cache/`, so a
build there needs all three set to a folder that can be written:

    ZIG_GLOBAL_CACHE_DIR=/tmp/z/g ZIG_LOCAL_CACHE_DIR=/tmp/z/l \
    DADO_QJS_CACHE=/tmp/z/q dado build game

Without them the build stops with "zig's cache is not writable", beneath
zig's own line naming the folder, and prints the three variables as the
build resolved them, so the folder to change is the one named there.
`dado where` prints the same three, empty when the environment does not
set them.

### The update check asks the network, and can be switched off

Before a command an installed toolchain may ask the repository whether
its collections or the release moved, at most once an interval, and say
so in a line; a checkout of the repository is moved with git and is
never asked about. The answer is remembered in the install's state
file. `DADO_NO_UPDATE_CHECK=1`, the option `--no-update-check`, and a
run under `CI` or `DADO_GATE` turn off all of it: the network question,
the lines it prints, and the writes to the state file. On an install
whose folder cannot be written the state cannot be saved, so the
network question is skipped for the run, and one warning a run says that
the update check's state could not be saved, that nothing is wrong with
the program, and names the switch that silences it.

### An unchanged build does not link, so the output's time stays

A build whose objects are all unchanged does not link. A link's key is
every word of the link command, the compiler's identity and the size and
time of each file the command reads, and the driver records the key with
the output's own size and time once a link is made; when the key is the
same and nothing has written the output since, the program is left as it
is. That saves the link's 0.1 to 0.3 seconds of a build with nothing to
do, and one link per test of a test run. The consequence is visible: a
source edited without changing the C it makes, a comment or a touched
file, leaves the output with its old modification time, so a script that
rebuilds when the source is newer than the output sees it newer on every
run and runs the build each time. The build is not wrong, only a
no-op. Touch the output after the build, or compare content instead of
times; a touched output is written over as far as the record is
concerned, so the next build links once more and the times settle.

### A compiler whose name starts with zig is treated as zig

`--cc PROG` runs the program as one word, as written, with one
exception: `--cc zig` is the pinned zig, run as zig cc, which is also
the default. A zig named by path is run as that one word. The driver then
reads the program's file name to decide which compiler it is. A name that
starts with zig (zig, zig.exe, a wrapper called zigcc) is taken to be
zig; a name that starts with tcc is tcc, which dev builds only support;
anything else is run once with `--version` and is gcc or clang by what it
says. A wrapper around zig that is named otherwise is therefore read as
clang, since zig cc --version says so, and gets what clang gets:

* the link of a many-file build has no `-flto` under zig, and its `-O0`
  becomes `-O2` there; any other name keeps both, so a release build is
  linked with `-flto=thin`;
* zig has no AddressSanitizer runtime, so a debug or test build with
  it is sanitized by UBSan alone and says so; any other name is asked for
  `-fsanitize=address,undefined`, and a zig behind a wrapper that is not
  named for it builds that without a runtime to back it;
* a command line too long for the system goes to a response file, quoted
  as zig reads it for a name starting with zig, which refuses a word
  holding a quote, and as GCC does for the rest;
* an `export` is made visible in a native program with `-rdynamic`
  under zig or tcc, where another compiler gets one
  `--export-dynamic-symbol` per symbol.

A wrapper that is meant to be zig keeps a name starting with zig.

### What `dado where` prints

`dado where` prints one `key=value` line per part of the toolchain, and
`--format=json` the same keys and values, which is the form for a
script. Its help lists every key; they are, in order:

    root=             the toolchain's root
    compiler=         the compiler dadoc
    lsp=              the language server
    collections=      where import "core:x" resolves
    imports_project=  where the project's imports resolve
    imports_install=  where the install's imports resolve
    project=          where project: resolves
    overlay=          the project's collections overlay
    overlay_replaces= the standard packages the overlay replaces
    layout=           monorepo (a checkout) or install
    build=            the project's build folder
    cc=               the C compiler a build would use
    cc_sanitized=     the one a build with C's sanitizers would
    zig_global_cache= ZIG_GLOBAL_CACHE_DIR as the environment sets it
    zig_local_cache=  ZIG_LOCAL_CACHE_DIR as the environment sets it
    qjs_cache=        DADO_QJS_CACHE as the environment sets it

Every key is always printed and an empty value is one that is not there,
so `cc=` with nothing after it says there is no C compiler to be found,
and a script may rely on the line. In an install the three cache keys
are its own folders unless the environment names others.

### Where a program goes, what a test is told, and what a dev build costs

**A program goes into the project's `build/`**, under the package's
path: `dado build tools/hub` writes `build/tools/hub` (and its C beside
it). The project is the nearest directory up from the package holding
a `dado.json`, else the top of the git work tree the package is in, so
a package in a larger repository builds into that repository's `build/`
unless a `dado.json` (`{}` is enough) marks its own root. `-o` names
the program's path, and `DADO_BUILD_DIR` the whole build directory.
`dado where` prints the directory as `build`. The compiled objects kept
there are held to 512 MB, least recently used removed first;
`DADO_CACHE_LIMIT_MB` sets another limit (0: none), and `dado clean`
removes the whole directory.

**`dado test` tells each test where its package is.** It sets
`DADO_TEST_DIR` to the absolute directory of the test's package, so a
test opens a file beside it wherever `dado test` ran:
`path.join(os.get_env("DADO_TEST_DIR"), "fixture.txt")`. The working
directory is the one `dado test` ran in, and `#location()` names its
file by a short relative path for reading, not one to open.

**Dado's checks cost 10–20x in a tight loop over runs.** A dev build
(`dado build`, `dado run`) compiles the C at `-O0` with Dado's
run-time checks (`--dado-checks`), and `dado test` and `--debug` add
C's sanitizers; a loop that does little per element pays for them on
every step. Time a program with `--release`: the C at `-O2`, optimised
together at the link, with none of the checks.

### A package by its address

**`dado build`, `dado run`, `dado check`, `dado warnings`, `dado emit`,
`dado test` and `dado doc` take a package as an import names it**, as
well as by its directory:

    dado test core:strings
    dado check vendor:enet
    dado build vendor:sokol/sokol_time

The address is looked up as `import "vendor:enet"` written in a package
of the working directory is: in the project's collections overlay
first, then in the collections `dado where` prints; `imports:` in the
project's `imports/` and then the install's, and `project:` under the
project. A package that is not there is refused naming each directory
looked in, and a name before the colon that no collection has is
refused listing the collections there are.

**The text before the first colon is a collection** when no `/` or `\`
comes before it, it is two or more lower-case letters, digits or underscores
starting with a letter, and a collection of that name is there.
Anything else is a path, so a Windows path (`C:\game\tools`, `c:game`)
is never an address, and a directory whose name does start with a
collection's name and a colon is written `./vendor:old`.

**Its program goes into the working directory's project**, not beside
the collections: the project's `build/` (or `./build` where there is no
project), at `build/collections/<collection>/<path>`, so
`dado build vendor:veneer/tools/snap` writes
`build/collections/vendor/veneer/tools/snap`; a package of the
project's own overlay keeps its path in the project. `-o` names the
program, as for any package.


## Shaders: DadoGL, experimental

DadoGL is the shader dialect. It is experimental and opt-in, and may change in
any release. The guide is [`dadogl.md`](dadogl.md).

### What a build does with a shader

**A `.dadogl` file is DadoGL.** One with vertex and fragment functions, or a
compute kernel, is one shader; one with no stage function is a library for
others. A build without `--experimental-shader` reads none of them.

**`#shader_load(Lit)` compiles `Lit.dadogl`** in this package, or
`#shader_load(pkg.Lit)` one in an imported package, and answers a `Shader`, the
trait `core:shader` declares. It needs `--experimental-shader` on dado build,
run, test or check; without it the call is refused, `ERR0001`, naming the
flag. The flag alone builds essl300 for the web, glsl410 on macOS and
glsl330 elsewhere; `--experimental-shader=glsl430,wgsl,msl` names profiles.

**A backend reads the `Shader`.** `vendor:raylib/raylib_shader` and
`vendor:sokol/sokol_shader` run the GL text. For WGSL or Metal, take the text
and the reflection and drive the API yourself.

**`--shader=` is not that flag.** It names formats from the closed set
`wgsl,glsl,essl,hlsl,msl,spirv,dxil,metallib` and is still reserved: a name
outside the set is refused, naming the set, and a build naming any is refused
`ERR0001`, with `--experimental-shader` or without.


## DadoScript: one tree, two dialects

DadoScript is the scripting dialect a Dado host loads. It shares Dado's front end, so
the two parse into one tree, and which dialect a piece of code is written in is
decided by the declaration around it, never by a comment or a flag.

### One tree, two dialects: where each construct may be written

A `.dado` file is Dado and a `.dados` file is DadoScript; a `class` block is DadoScript
wherever it stands, so a `.dado` file may hold one, and everything inside it
is DadoScript. Nothing smaller than a declaration changes dialect: a function
body, a statement and an expression are written in the dialect of the file
or class around them.

Most of the grammar is shared, so most code means the same in both. What
only Dado writes — memory management (`ref`, `^`, `&`, allocators), every
`#` spelling, explicit widths (`u8`, `f32`), the C boundary (`@c`,
`foreign "x.h":`, `cunion`, bitfields), the failable mark `!`, `quit`,
`package` and `export` — is refused in DadoScript, `ERR1301`, naming what DadoScript
writes instead: `#len(xs)` is `xs.len()`, a width such as `u8` is the one
integer type DadoScript has, `!T` is `T`, and `ref []T` is `[]T`. What only DadoScript
writes — lambdas, `async` and `await`, the `assert` statement, `super`, a
script's header line, and a `foreign "x.js":` block — is refused in Dado,
`ERR1302`, naming Dado's spelling where it has one: `assert c, "m"` is
`#assert(c, "m")`.

DadoScript's eight bare built-in names — print, println, any, Error, Location,
Script, Platform and globalThis — exist only in DadoScript. In Dado they are
ordinary names a program may declare.

### A script is a class

A `.dados` file declares one class. Its first line may name it,
`class Goblin`; without that line the class is named by the file's
basename — a file `goblin.dados` declares a class named goblin — and a
basename that is not an identifier is refused (`ERR1303`). A `class Name:` block with an
indented body declares a class inside a `.dado` file. Either way the class
is a member of its file's package, and two classes of one name in one
package — or a class and a Dado declaration of that name — are refused
(`ERR0402`).

A class holds **fields** and **methods**. A field is written like a
variable, `int hp = 10`, and without an initializer starts at its type's
zero. Fields are initialised in the order they are written, so an
initializer reads only the fields above it. Every function written in a
class is a method; writing `self` as its first parameter is allowed and
changes nothing. Inside a method a field is reached by its bare name or as
`self.hp`, and a method is called as `bump(1)` or `self.bump(1)`; a local
or parameter of the same name hides the bare field, and `self.hp` still
reaches it.

Two method names belong to the harness that runs a script: **`init`** runs
once per instance and takes the constructor's arguments, so it returns
nothing; **`ready`** is the entry a host runs with `#script_run`, as a
program's main function is run, so it returns an `int` or nothing
(`ERR1304`), and takes the arguments `#script_run` passes after the handle.

A script's types are `int` and `float` — Dado's own, `i64` and `f64`
with the width left to the compiler (see *`int` and `float` adapt to the
width they meet*) — `bool` and `string`, JavaScript's string, which has
no width.
An integer literal with nothing to adapt to is an `int`. Everything else
is Dado's: the operators and what they accept, how a literal adapts and
wraps, linted, where it does not fit, conditions that are `bool`, `for`
loops over a range or on a condition, and every conversion written. So a `float` is never made an
`int` by itself — write `int(x)`, which drops the fraction — nor an `int`
a `float` — write `float(x)`. Strings join with `+` and compare with `==`
and `!=`; a value is made a string only by `string(x)`, so
`"total: " + 5` is refused naming `string(5)`. `print` and `println` take
any number of those four types and write them with no separator. A fixed
array, `[2]float`, is Dado's too: a value, with Dado's operators slot by
slot (see *Fixed arrays*).

Dado's compiler math functions are a script's bare names, `sin(x)` and `min(a, b)`, until a declaration of the same name shadows one. A script's math
is JavaScript's, whether or not its arguments are constants: `min(0.0, -0.0)` is `-0.0` and
`max(-0.0, 0.0)` is `0.0` in either order, a NaN argument makes `min` and `max` answer NaN,
`pow(1.0, x)` of a NaN and `pow(±1.0, ±inf)` are NaN, `round` takes a half away from zero,
and `fma(a, b, c)` is `a * b + c`, rounded twice. `sin`, `pow`, `exp`, `log` and the others
JavaScript leaves to its engine are computed by that engine as the program runs, so their
last bits may differ between engines.

What DadoScript will have and the checker does not check yet is refused
`ERR0001`, naming it. A script may import a Dado package, and calls its
functions and reads its constants as a Dado file does (see *A script
calls Dado* and *A script reads Dado's constants*).

Each class is emitted as a JavaScript module named `<package>/<Class>`,
which `dadoc --emit=js` prints. There an `int` is still exactly `i64` —
past 2⁵³ and wrapping at 2⁶³ — and an integer division or remainder by
zero raises an error, `integer division by zero`, where Dado stops the
program. A `float` is written as the fewest digits that read back as the
same value, `1.0`, `0.1`, `1e+16`, `1e-05`; not-a-number prints nan, the
infinities inf and -inf, and negative zero `-0.0`. A program holding DadoScript builds as its Dado, carrying the
module of every class it loads and no other: a class nothing loads is
checked and left out. A main package of scripts alone has no Dado to host
them, and its build is refused `ERR0001`.

### Classes are types

A class's name is its type and its constructor: `Goblin g = Goblin(3, 4.0)`
declares a local of the class's type and makes an instance, passing the
arguments to the class's init method, as a method call passes them. An
instance is held by reference: a local, a field, an argument and a return
all hand over the same one. `g.hit(2)` calls a method of it, and `g.hp`
reads or writes a field of it. A field or method is public unless written
`private`, which keeps it to the package, or `private "file"`, which keeps
it to the file. A field or local whose type is a class is written with its
value, since a script has no null to start it at. A class has no operators
but its methods, and `==` asks whether two names hold the same instance; a
value that is copied and compared by its slots is a `type` (see *Types
and unions*).

A script may hold an inner class: a `class Loot:` block with an indented
body, named `Goblin.Loot` in the package and `Loot` inside `Goblin`. Inner
classes go one level deep, and one is never loaded on its own.

A class extends one other: `class Boss extends Goblin`. It inherits every
field and method, and a method of the same name overrides the inherited
one, taking the same parameters and answering the same type. In a
subclass, `super.hit(n)` calls the parent's method, and `super(…)`,
written once in the init method, runs the parent's — required when the
parent's init takes arguments, and otherwise run first by itself. A class
that extends nothing extends `Script`. A cycle of `extends` is refused
(`ERR1310`), and so is extending a type Dado declares: a Dado base for scripts
is not built yet.

A package of scripts is imported as any package is: `import "game/npc"`,
then `npc.Goblin` is its class, as a type and as a constructor, and
`import foes "game/npc"` binds the package under that other name. Scripts may import each
other in a cycle. A directory holding only scripts is a package named by
the directory, since a script names no package.

### A script's arrays, maps and strings

`[]int` is an array and `{string: int}` a map, written as Dado writes
them — `[1, 2, 3]`, `{"ada": 36}`, and `[]` or `{}` where the type is
declared — and both are **held by reference**: assigning one to another
name, or passing it, hands over the same array, so a change through one
name is seen through the other. A slice, `xs[1..<3]`, is a new array; so
is `copy`. A map keeps its entries in the order they were first put in,
and is keyed by an `int`, a `float`, a `string` or a `bool` — never by a
container (`ERR0801`), whose `==` is not defined (`ERR0607`): which array
or what it holds is a question TypeScript and GDScript answer
differently. `[]byte` is the byte buffer: an element reads as an `int`,
and storing an `int` keeps it modulo 256.

Reading what is not there **raises**, never answers a stand-in: `xs[i]`
past either end, with Dado's own words (`index out of bounds: 4 is not a
position in a run of 4`); `m[k]` when the key is missing (`m.get(k,
default)` is the form that does not); `pop` of an empty array; and a
search that finds nothing — `index_of`, `last_index_of`, `find_if` — so
`contains` asks first. `for x in xs` walks an array (`for x, i in xs`
adds the position), `for k, v in m` a map in its order, and `for c in s`
a string by code point.

A string is JavaScript's: `s.len()` counts UTF-16 code units, `s[i]` is
one of them as a string, and `s[a..<b]` cuts at them; `code_point_at`
reads a code point's number and `bytes` the UTF-8. Characters are code
points: `s.count()` counts them and `s.chars()` lists them as a new
`[]string`, one code point each, in the order `for c in s` walks them — a
surrogate pair is one, and a lone surrogate one of its own, as JavaScript's
`for…of` reads it. A character past U+FFFF (an emoji, a rarer CJK
ideograph) is two units, so `s[i]` on text that may hold one is
`LNT1310`, a lint, unless the unit is compared against a literal
(`s[i] == "("`) or the text is a literal itself. Grapheme clusters, what a
reader sees as one character, are not there yet: `s.graphemes()` is
refused (`ERR1305`). The methods are the
admitted lists — 26 for an array, 9 for a map, 21 for a string and
`decode_utf8` on a `[]byte` — and another language's name for one is
refused naming DadoScript's (`ERR1305`): `size()` is `len()`, `push(v)` is `append(v)`.
The methods that take a function — `sort`, `filter`, `map`, `reduce`,
`any`, `all`, `find_if` — take a lambda written in place, its types
first, `xs.filter(bool(int v): return v > 2)`, or any function of the
shape, a method's name among them: `xs.filter(is_big)`. `print` and `string(x)`
write a container as Dado does, `[1, 2]` and `{ada: 36}`.

### Fixed arrays

A fixed array is written as Dado writes it, `[2]float`, `[4]int`,
`[3][3]float`, its length a literal or a constant the script sees — one
of its package's Dado files declares, `[STEPS]float`. It is Dado's fixed
array: a **value** of that many slots, so assigning one, passing it and
returning it copy it, where a `[]T` hands over the same array. An array
literal is one where a fixed array is wanted — `[2]float v = [1.0, 2.0]`
— and a `[]T` everywhere else. `v[i]` reads a slot and `v[i] = n` stores
one: a written position past the end is refused, `ERR0519`, and a
computed one raises as an array's index does. `for n in v` walks it,
`for n, i in v` with the position, `n in v` asks whether a slot is `==`
to `n`, `v.len()` is its length, which its type holds, and `v[a..<b]`
cuts a new `[]T` out of it.

Its operators are Dado's, slot by slot, with Dado's rules for which apply:
`+ - * /` over two fixed arrays of one type, or over one and a scalar of
its element type, `v * 2.0`; `%` and the bit operators over an `int` one;
unary `-`; and `==` and `!=`, true when every slot is equal. Two lengths or two
element types do not meet, and `<` is refused on a shape. A slot of
`[4]int` wraps as an `int` does, and a fixed array prints as Dado's does,
`[1.0, 2.0]`. A fixed array crosses between Dado and a script as the
same type, each way (see *Arrays and tuples cross the seam*): a Dado
`[2]f32` or `Vec2` is a script's `[2]float`. A method Dado calls whose
fixed array's length is a constant (`[STEPS]float`) is not reached yet
(`ERR1201`), nor is a field holding one (`ERR1219`).

### Types and unions

A class may declare a `type`, spelled as Dado spells one: named slots,
one per line — `type Vec2:` over `float x` and `float y` — or the shape
after the colon, `type Pair: [2]float`, `type Hp: int`. A class and a
type answer different questions. A class is held by reference:
assigning, passing and returning one hand over the same instance, `==`
asks whether two names hold the same instance, and it has no operators
but its methods. A type is a value: assigning, passing and returning one
copy it, `==` compares its slots, and its operators are Dado's for its
shape — a type whose slots share one type is that fixed array, so `Vec2`
is a `[2]float` with its `+` and its `* 2.0`, and a type of mixed slots
is the tuple of them. A type has no identity and extends nothing. Whether
a value is copied or shared is decided by the word that declares it,
`class` or `type`, never by where the value is kept.

A slot holds what a script holds: an `int`, a `float`, a `bool`, a
`string`, a fixed array, a `[]T`, a map, an enum, a tuple or another
type. A width, `ref` and a pointer are Dado's (`ERR1301`). A slot holding
a `[]T` or a map holds that container by reference, so a copy of the
type shares it, as a Dado type holding a `ref []T` does: after `u = t`,
`u.items.append(3)` is seen through `t.items`, and `u.n = 5` is not seen
through `t.n`.

A type is built as Dado builds one, by the same code: from one value per
slot, `Vec2(1.0, 2.0)` or with the slots named, `Vec2(y: 2.0, x: 1.0)`;
by a tuple or array literal where the type is wanted, `Vec2 v = (1.0,
2.0)` or `Vec2 w = [3.0, 4.0]`; or by the conversion of one value of its
shape, `Vec2(q)`. A slot is read and written by its name, `v.x` and
`v.x = 3.0`, and by its position where the type is a fixed array,
`v[0]`; a store changes the value the name holds and no copy of it. A field or a local written without a value holds each
slot's zero, and `Vec2.names()` lists the slot names.

A `union` is Dado's too: `union Shape: (Circle, Rect, string)` is a value
that is exactly one of its member types, which are distinct types. A
value becomes one by the conversion `Shape(c)`, which picks the member by
the value's type, and is read by Dado's narrowing `switch`: each arm
names a member's type and may bind the value as that type, `case Circle
k:`, and a `switch` naming every member needs no `else`. A field of a
union written without a value holds its first member's zero.

Types, unions, enums and traits are declared in a class or an inner
class. Each is named by its bare name inside the class that declares it
and that class's inner classes, through that class's name in the outer
class — `Board.Cell` — and through its whole path in the package,
`Game.Board.Cell`. A package that imports it writes the import's name
first, `npc.Game.Vec2`; a written type is at most three names, so one an
inner class declares is not reached from another package yet. A
class's inner classes, types, unions, enums and traits share one set of
names. A type, a union or an enum holds no declaration, so nesting ends
there, and a class inside an inner class is still refused. A
declaration of the package or the class answers a name DadoScript also
has built in, `Location` or `Error`, in a written type and in a call
alike.

A type crosses between Dado and a script as the Dado shape it is, each
way: `type Point:` over `float x` and `float y` is Dado's `(f64 x, f64
y)`, which a Dado `Vec2` of two `f32` slots adapts to slot by slot, and a
type of mixed slots crosses as a tuple does. A union of a script's
crosses into a Dado call of its method as the member Dado's value
crosses into, and an enum of a script's, which has no number, into none
(`ERR1201`). A script's type is data: a
method written on one, a trait taken on with `using` and binders are not
built yet (`ERR0001`), since behaviour written in a script lives in
classes.

### Traits

A class takes a trait on with `using`, written on its first line after any
`extends`: `class Boss extends Goblin using Drawable`. A trait is written
in a class, as an inner class is — `trait Drawable:` in `Goblin` is
`Goblin.Drawable` in the package and `Drawable` inside `Goblin` — and its
body is methods only: a signature ending its line is required, one with a
body is a default. A trait may extend other traits.

A class that takes a trait on has every method the trait prescribes, with
the trait's signature, `Self` read as the class — its own or one it
inherits — and a method missing or of another shape is refused at the
`using`, naming the line to write (`ERR0536`). A default the class writes
no method for becomes its method. Inside a default, `self` reaches only
the trait's methods, since a trait prescribes methods and never fields.

A trait is a type: `Drawable d = g` holds any instance of a class that
takes it on, and `[]Drawable` holds several of different classes. A call
through one runs the method of whichever class the value holds. A method
taking a `Self` is called on the class's own type, never through a trait
value, which cannot say which class `Self` is. A trait Dado declares is not
taken on by a script: that is the boundary between classes and Dado's
types, not built yet.

A trait method may be `async` — `async int load()` — and the method a
class writes for it is `async` too; a call through a trait value answers
`async int`, awaited as any other. An `async` method answering `Self` is
not built (`ERR1330`).

### A class embeds a type

A class may embed a `type` by naming it as a member, on a line of its
own, as a `type` body embeds one: `Vec2` in a class body makes each named
slot of `Vec2` a field of the class, so a method reads and writes them as
it does any field, bare or through `self` (`self.x`), and from outside the
class `ship.x` reaches one. The type may be one the class, or the class
around it, declares, or a Dado declaration the script names, `Vec2` of
its package or `entities.Vec2` of an import. The fields start at their
slots' zeros.

The type's name, as a member, is the embedded value whole: `Vec2`, or
`self.Vec2` and `ship.Vec2`, reads a copy of the slots as one `Vec2`,
and `Vec2 = v` writes each of them — a plain `=`, on its own line, as Dado
stores an embedded member. A Dado type's `self` methods are promoted:
`ship.length()` calls `Vec2.length` with a copy of the slots, as Dado
calls a promoted method. A `^self` method writes through a pointer, and
there is no `Vec2` object inside a class to point at, so calling one is
refused at the call; write the change in a method of the class and store
the member whole. A method a trait's default gives the type, which the
type does not write, is not reached from a script yet (`ERR0001`).

A class is never embedded: inherit one with `extends`, or hold it in a
field. A collision is refused, never an override: a slot or a promoted
method named like a field or a method of the class, one it inherits, or
a slot of another type it embeds, is refused, naming both. Embedding
takes on no trait: a class that embeds an implementer of `Drawable` is
not one, and a class's `using` is answered by the methods it writes. A
type whose slots are not all named is not embedded, since a field is
reached by its name; hold it in a field instead. A host reaches a
class's own fields through a handle, and an embedded type's slots not
yet.

### Enums and `switch`

An enum is written in a class, as a trait is — `enum Mood: (Calm, Angry)`
in `Goblin` is `Goblin.Mood` in the package and `Mood` inside `Goblin` —
and its members are names only, with no backing type and no values. It is
its own type, and a value of it is always one of its members, written
`Mood.Calm`. Two compare with `==` and `!=`, an enum may key a map, and a
member prints as its name. A field or local of an enum written without a
value holds the first member.

`switch` takes an enum, an `int`, a `string` or a union — a union read
by Dado's narrowing arms (see *Types and unions*). Each `case` names members
or constants, `case Mood.Calm, Mood.Sleepy:` being one arm over both, and
an arm ends where its body ends, so `break` is refused in one. Over an
`int` or a `string` the `else` arm is required. Over an enum the script
declares it is not, since every value is a member: a `switch` naming
every member covers them all. A Dado enum the script names is open, as
Dado holds it — a value of one need not be a member — so a `switch`
over one needs `else`, as Dado's does (see *Enums, `distinct` types and
unions cross the seam*). A member no arm names is reported as a lint,
an error under `dado` check and build, so a member added later shows every
`switch` it reaches.

### A script's failures

Any method of a script may fail, and nothing in its signature says so: a
call that fails passes the failure on to its caller unless it is handled.
A failure is an `Error` — a `message`, a `code` and a `location`, and a
`trace` the runtime attaches where it is raised, innermost first — made
as `Error("no such item")`, `Error("no such item", 16)` or
`Error("no such item", 16, Location(pick))`. The code is 70 when none is
given, and is never 0 (`ERR0715`). `print` writes one as `error 16: no
such item`.

`fail` takes three forms: `fail "no such item"` is
`Error("no such item")`, `fail 16` is `Error("failed with code 16", 16)`,
and `fail e` raises an `Error` already made. `try` handles a failure as
Dado's `try` does, over one call or one index, and its `else` binds the
`Error`: `try int n = parse(text) else e:`, then the suite, which leaves
the scope when the `try` declares its name. A bare `try` is allowed and
passes the failure on, as an untried call does. `defer` runs its statement
at every exit of its scope, in reverse order, and `defer fail` only when a
failure is leaving it; `defer:` over a suite defers its lines as one,
run in the order written.

Faults are ordinary failures: an index past either end, a missing key, an
integer division by zero and an `assert` that does not hold each raise an
`Error` of code 70 in Dado's words, which a `try` catches. `assert cond,
"why"` raises `assertion failed: why`.

A `Location` is a place in the source: `Location()` is where it is
written, `Location(pick)` where the method it names begins, and
`Location(pick, 2)` two lines into it — the method must be the class's,
and the line inside its body, both checked when the script is compiled.
As a parameter's default, `Location at = Location()` is the caller's line,
because a default is filled where the call is written. Its `file`,
`line`, `column` and `function` are read like fields, and it prints as
`file:line:column`, or `<unknown>` for the zero value.

### A type's names, and an instance's slots

`Hero.names()` answers the slot names of the class `Hero` as a `[]string`:
every field, an inherited one first, each class's in the order it is
written, which is the order an instance is built in and `print` writes
it. Asked of an enum, `Mood.names()` answers its members in order, and
asked of a Dado declaration a script names, `Vec2.names()`, the names its
slots are declared with. It is a question about a type, so the receiver
is a type written by its name; the names are known when the script is
compiled, and each call hands over an array of its own. A method an
instance has, `held.names()`, is the instance's.

`for name, value in slots(v):` walks the slots of an instance, in the
same order, binding each slot's name, a `string`, and what it holds, an
`any`, since one class's slots hold values of many types.
`for value in slots(v):` walks the values alone. What is walked may be
an instance, a trait's value or an `any`, and the slots walked are those
of the class the instance is, so a `Lion` held as a `Beast` walks the
lion's; an `any` that holds no instance raises a fault, an `Error` of
code 70. Nothing but declared fields is walked — no method and nothing
the engine keeps. This is how a script writes code over any of its
objects — a serializer, for one:

```
string text(any v):
    string out = ""
    for name, value in slots(v):
        out += name + "=" + string(value) + " "
    return out
```

`slots` is a built-in function like `print`, and it walks only as the
iterable of a `for` header; written anywhere else, or where the class's
own member or the package's Dado function named `slots` could be meant,
it is refused (`ERR1350`), and so is `Hero.names()` where `Hero` has an
inner class of that name.

### Async

A method marked `async` — `async int load(string path):` — returns its
value later. Its callers get an `async int`, a value of its own type: it
can be held, `async int pending = load("a")`, kept in a field or an
array and passed on, and nothing else is done with it until a statement
headed by `await` waits for it and reads the `int`: `await int size =
load("a")` declares, `await size = pending` assigns, and `await save(size)`
waits for a call whose value is not wanted.

`await` heads a declaration, an assignment or a call, as `try` does, and
only at the start of a statement: `f(await g())` is refused, and the value
is awaited on a line of its own. It is written only inside an `async`
method or lambda (`async int(): …`), so a method that waits is itself
waited for. A call that answers an `async` value is never written alone
on a line, where nothing would wait for it — await it, or hold what it
answers. `init` and a generic method are never `async` (`ERR1330`).

An `async` value is not printed, alone or in a tuple, an array or a map:
await it and print what it answers. An instance renders whatever its
fields hold, and a pending value among them prints as `<async>`.

A failure inside an `async` method raises at the `await` that waits for
it, with its `Error` unchanged, so `try await int size = load("a") else
e:` handles it as `try` handles a call. A host's `#script_run` of an
`async` method runs the engine until the method's value is ready and
answers it, and every `#script_run` runs to the end whatever work its
method started.

### Tuples

A tuple holds a fixed number of values of fixed types: `(int, string)` is
its type and `(3, "ann")` a value of it, so a method may answer two
values at once. A tuple is a value, like Dado's: assigning one copies it.
Its slots are read by destructuring it into locals,
`int n, string name = pair()`, an underscore naming a slot not wanted, or
by a written position, `t[1]`, which also stores one. A tuple of one type
throughout is a fixed array, `(float, float)` being `[2]float`. Its
operators are Dado's, slot by slot: `==` compares every slot, a `string`
by its contents, and an operator applies when it applies to every slot's
type — so a tuple holding an array or a map has no `==`. A tuple prints
as its slots in parentheses, `(3, ann)`.

### `any`, the untyped value

`any` holds a value whose type is known only when the script runs: a
host object, a JavaScript library's answer, or a script's own value put
where any type will do — `[]any` and `{string: any}` are ordinary
containers. **A value goes into an `any` freely**: `any a = 5`, or
appending a `string` to a `[]any`, writes no conversion. **A value comes
out of one checked**: `int n = a`, returning `a` from a method that
answers an `int`, passing it where a `string` is taken, or writing
`int(a)`, `float(a)` or `bool(a)`, checks what it holds when the line runs and
raises a fault — an `Error` of code 70, `any is not an int: "abc"` —
when it is something else. An array or a map is checked element by
element as it comes out, and an instance of a script's class, an
`Error` or a `Location` by what it is an instance of (`Goblin g = a`
takes a `Goblin` or an instance of a class that extends it). JavaScript
has one kind of number, so an `any` holding a whole number comes out as
an `int` or a `float` alike.

What an `any` holds is reached the way JavaScript reaches it: a member,
`a.name`; a call through one, `a.name(x)`; a call of the value itself,
`f(x)`; an index by an `int` or a `string`, `a[k]`; and a store through
a member or an index. Each answers another `any`. Nothing computes with
one directly — no operator, no condition, no `for` over it, no map keyed
by it — so the conversion is written first, and that is the one place
its type is checked: `int(a) + 1`, not `a + 1`, and `if bool(a):`, not
`if a:`. `bool(x)` takes only an `any` (or a `bool`): DadoScript has no
truthiness, so `bool(n)` of an `int` is refused, naming `n != 0`. `string(a)` and `print`
write whatever it holds.

**A record in an `any` keeps its field names**, alone or in a record, an
array, a map or an instance: after `any a = p`, `a.name` reads the slot
`p.name` does, and writes it in `a`'s own copy. A name it has no field of
reads as a missing member of any object, `undefined`. `P q = a` takes it
back, each slot checked. It prints as before, and to JavaScript it is the
list of its slots. A field named `length`, `constructor` or `slice` is not
reached by name through an `any`. A record a Dado function answers to a
script has the Dado type's names, `r.name`.

**An `any` cannot break a type.** An array, a map or a tuple that typed
code holds — one taken out of an `any` as `[]int`, or a `[]int` put into
one — keeps its types while an `any` or a `[]any` holds it too: a store,
an append, an insert, a `fill`, a `resize` or a JavaScript `push`,
`splice` or `set` through them that would give it something else raises a
fault where it is written, `a []int cannot hold "text", which is not an
int`. A `[]any` nothing typed holds takes anything.

**An instance in an `any` keeps its fields' types**: `a.count = "text"`
raises `S.Box.count cannot hold "text", which is not an int`. What is read
through an `any` — an index, a field, `get`, `at`, `pop`, `shift`, or what a
method of an instance answers — keeps the type its holder gives it, so
`a.items.push(1)` raises where `items` is a `[]string`. Two writes are not
checked: into a container that typed code added to an outer one and that is
then read from a `[]any` itself (`outer[1].push("text")`), not through an
`any`; and a tuple written into a `[]P` through an `any` is checked but
takes no field names.

**`globalThis` is an `any`**: the engine's global object, the door to
what the host provides — `globalThis.Math.sqrt(2.0)`, converted where it
is used, `float r = globalThis.Math.sqrt(2.0)`.

### A Dado program runs a script

A Dado program runs scripts in a VM it makes: `try VM vm = #script_vm()`
makes one on `#heap`, and `#script_vm(alloc)` on the allocator written.
A VM is an engine of its own, with its own heap; it belongs to the thread
that made it, and a thread may make several. `#delete(vm)` ends the
engine and everything in it.

`try npc.Goblin g = #script_new(vm, npc.Goblin, 3)` makes an instance of
a class in the VM — `#script_new(vm, Goblin)` for a class of this
package — passing its init method the arguments after the class, and
holds it by a handle of the class's type. The script is never named by a
path: the compiler checked it and carries it in the program, and the VM
loads the class the first time it makes one. Making one can fail, since
init runs, so it is written under `try`. `#delete(g)` lets go of the
instance.

`#script_run(g)` runs the instance's `ready` method, as a program's
main function is run: it waits for it, and answers an `i64` — what `ready`
returns when it returns an `int`, 0 when it returns nothing, and when it
fails, the status a failing main function exits with, its text already on the
error sink. It never fails itself, so it is not written under `try`. The
arguments after the handle are `ready`'s, as `#script_new` passes `init`
the ones after the class: `#script_run(g, 60, "Ann")` runs
`int ready(int frames, string who)`, checked as a method's call is.

Every other method is called through the handle: `g.hit(3)`. The
compiler checks the method against the class, with the count of its
arguments and the type of each: a script's `int` parameter takes any
integer (a `u64` by its bits), its `float` an `f32` or `f64`, its `bool`
a `bool`, and its `string` a copy of text of any width, `[]const char8`,
`[]const char16` or `[]const char32`, the `ref []charN` that owns one, or a
`cstring` (see *Maps, strings of every width, matrices and functions cross
the seam*). A
script's array, `[]int`, takes a Dado slice, a `ref []T` or an array
whose elements cross; its fixed array, `[2]float`, a Dado array or shape
of as many slots, `[2]f32` or `Vec2`; and a tuple a Dado tuple of as many
slots. A Dado enum, `distinct` type or union the method's signature names
takes a value of it, by Dado's own rules, and a union the script declares
takes a value of one of its members' types (see *Enums, `distinct` types
and unions cross the seam*).
One call from Dado carries at most 16 arguments, and a call passing more
is refused (`ERR1221`). It answers what the method returns, as Dado holds it: an int as `i64`, a
float as `f64`, a bool as `bool`, a string as a new run of text at the
width of the run that receives it — `ref []char16 s = g.name()` — and as
a `ref []char8` where nothing gives one, an array
as a `ref []T` of those — each made on the ambient allocator, which the
program ends with `#delete` — a fixed array as a Dado array of those,
`[2]float` as `[2]f64`, a tuple as a Dado tuple of those, and a Dado
enum or union as itself.

What a script prints and what `fmt.println` writes go to the same
standard output, in the order they ran, unless the VM is given sinks of
its own (below). A method that throws, called under `try`, fails that
statement, with its text already on the error sink; one called without
`try` ends the program with the failure's status after the same text. A
build that cannot run a script is refused where it makes a VM: a `#NONE`
target has no C library for the engine. On the web a script runs on the
page's own JavaScript engine, and the few features that engine cannot give a
wasm module (new code at run time, waiting on an `async` method, a pause
with no second thread) are refused where they are written.

### Dado calls a script's function

An `export` method of a script that reaches no `self` — no field, no
other method, no `self` — is a **function of its package**, and Dado
calls it by the package, with no VM and no handle:

    // game/Rules.dados
    class Rules

    export int on_hit(int hp, int damage):
        if damage > hp:
            return 0
        return hp - damage

    // main.dado
    import "./game"

    i64 left = game.on_hit(10, 3)

Its arguments and its answer are a script's scalars — an `int`, a
`float`, a `bool`, a `string` — crossing as a method's do through a
handle; anything else is refused (`ERR1226`). Under `try` a failure is the
script's `Error`'s code, its text already on the error sink; with no
`try`, a failure ends the program as an `abort` does, status 134. The
call runs on an engine of the calling thread's own for package
functions, made the first time, so it sees no instance a VM holds. A
function that reads only its parameters, constants and the JavaScript it
imports is called directly — on the web its JavaScript is the wasm
module's import, with nothing in between; one that does more, such as
`print`, goes through the seam, and `dadoc --emit=strategies` says which,
and why.

### Stopping, pausing and asking after a running script

A script runs until it returns, and a Dado program that runs one on a
thread of its own keeps the right to end it, from any thread.
`#script_stop(vm, 100)` asks the script running in the VM to stop,
waits up to 100
milliseconds for its run to leave the engine, and forces it if it has
not. Asked, the script meets an `Error` at its next loop or call — its
deferred lines run, and a `try` around the work it was doing reaches the
stop. Forced, it runs nothing more, not even a deferred line; a force
waits for any Dado function the script is inside to return. Either way
the engine then ends: every value it holds is released and its memory
is freed at once, and a later call through any handle on it fails, with
`core:script`'s code `script.STOPPED` under `try`. The
timeout is milliseconds, and it is always written: `#script_stop(vm, 0)`
forces at once, and `#script_stop(vm)` is refused naming both. An engine
with no run in progress ends at once. `#delete(vm)` still frees the
VM afterwards.

The run a stop interrupts answers `script.STOPPED` where it was written
under `try`; written without one, a stop is not a failure — the program
decided it — so the run answers its type's zero value and the program
goes on.

`#script_pause(vm)` holds the run in progress at its next loop or call
until `#script_resume(vm)`; while it is paused, the VM is busy, and a
call or a `#script_new` on it fails with `script.BUSY`. A VM's runs come
only from the thread that made it: one from another thread fails with
`script.THREAD`, while its stop, pause, resume and queries come from any
thread. A stop resumes a paused
script into its polite phase. `#script_is_running(vm)` answers whether a
run is in progress on the engine, paused or not, and
`#script_is_paused(vm)` whether it is paused.

`i64 n = #script_pump(vm)` is the host's frame boundary for channels: it
delivers every message waiting for the VM's handlers — the functions its
scripts bound to the program's channels — and answers how many. A VM
it cannot enter answers a negative code, `script.THREAD` from another
thread, `script.STALE` once deleted, `script.STOPPED` once stopped, its
text on the error sink. Messages are delivered as a call into the script
returns, too; the pump is for a frame that calls nothing.

### An instance crosses into Dado

An instance keeps its methods when it crosses into Dado. A method that
answers an instance of a class — `Goblin spawn()` — answers Dado a handle
of that class's type, `npc.Goblin`, which the program holds and passes on
like any other value; a handle passed back as an argument hands the script
the instance itself. One object is one handle, however often it crosses,
so `==` on two handles asks whether they hold the same instance.
`#delete(g)` lets go of Dado's hold on the instance, and every copy of the
handle — in a local, a field, a slice — is stale from then on: using one
fails with `script.STALE`, never reaches freed memory, and never reaches
another instance. The script's own references to the instance are
untouched, and it lives while the script holds it.

Through a handle Dado reads and writes the class's public fields and calls
its methods by name: `g.hp`, `g.hp = 3`, `g.hit(3)`. A field crosses as
an argument does, a field of a class's type as a handle, and one of any
other type is refused, naming the method to write instead. `g.hit(3)` is
failable under `try`, and otherwise its failure goes where its VM's
failure policy says. A field read or
written is never under `try`, and follows the policy. A Dado function may
take or answer a handle, so a script calls it with its own instances: the
function is handed the handle, and its answer is the instance again. An
instance belongs to the VM that made it: handed to a script in another
VM, it is refused with `script.OTHER_VM`.

### A script reaches JavaScript

A script imports a JavaScript module as it imports a package, by its
path, and the extension says it is JavaScript: `import "lib/three.js"`
(or `.mjs`). The path is the file's, relative to the script's directory
or under a collection, `core:` and its path. The module's namespace is
bound under the file's name without its extension, three, or under an
alias, `import THREE "lib/three.js"`; a file whose name is no identifier,
`three.module.js`, needs the alias (`ERR1320`). The namespace is an
`any`: its members are read and called as JavaScript reads and calls
them, and each answer is an `any`.

A `foreign "lib.js":` block, written in a class, declares the module's
functions with a script's types, and the class calls them by name. Each
argument is checked as a method's is, and the answer is checked when it
arrives: a declared `int` that comes back `2.5` raises an `Error` of code
70, as an `any` leaving into an `int` does. An exception thrown in
JavaScript is caught as an `Error` by `try … else e:`. A block declares
functions; their parameters and answers are `int`, `float`, `bool`,
`string`, `any`, arrays and maps of those, and `void` for no answer, and
a last parameter `..any xs` takes the rest. If the file is also imported,
the declared functions are typed through its namespace too, and every
other member stays an `any`.

The JavaScript is part of the program: each file, and every file it
imports by a relative path, is embedded in the binary under the name
`js:` and its path, and the script's module imports it by that name.

### Where a script's output and failures go

A script's `print` and `println` write to its VM's output sink, and the
text of a failure — the script's `Error` and its trace, or the runtime's
sentence — goes to its error sink. Both are `Sink` values, the two-word
shape `#render` writes into, and both are named, after the allocator:
`#script_vm(out: log, err: problems)` sets them for the VM's life. Left
out, they are standard output and standard error, the streams
`fmt.println` writes to, so a script's lines and the program's appear in
the order they ran. `fmt.to_bytes(&cursor)` is a sink that captures into
memory the program owns.

**For one call or one stretch of code, scope them with `using`**, beside
the allocator. After a call into a script — `c.greet(x) using out: log`,
`#script_run(c) using out: log, err: problems`, `#script_new(vm, Goblin)
using err: problems` — they hold for that call. As a suite, `using out:
log:` over indented statements, they hold for every script call inside:
member calls, field reads and writes, `#script_run`, `#script_new`, and a
script call inside a Dado function called from there, on any VM of the
thread. An allocator comes first and the sinks after it by name, `using
arena, out: log:`. Scopes nest, the innermost winning, and every way out
of one — its end, `return`, `fail`, `break`, `continue`, a failure passed
on — puts back the sinks in force before it; outside every scope a VM
writes to its own. A sink scoped after a Dado function's call is refused:
Dado's own output never goes through a script's sinks, and the suite form
is the one that reaches the scripts a Dado function calls.

### When a script fails

A script's failure reaches Dado as a code. Under `try … else code:`, the
code is the script's own when the script failed — `fail 16` is 16, a
fault 70 — and otherwise one of the runtime's reserved codes, which a
program names after `import "core:script"`: `script.STALE` for a handle
that reaches no script (deleted, or its VM deleted), `script.TYPE` for an
answer of another type than the method returns, `script.NO_MEMORY` when
the allocator refused or a table is full, `script.STOPPED` and
`script.BUSY` for a stopped or busy VM, `script.THREAD` for a call from a
thread that did not make the VM, `script.OTHER_VM` for an instance handed
to a script in another VM than its own, and `script.ERROR` for a throw
that carries no code, or an `Error` whose code was 0. The reserved codes
are the band from `INT32_MIN`, so no script's own code can mean one.

In that `else`, `#script_error()` answers the failure's text — what its
error sink was given: the script's `Error` as `error 16: …` with the lines
of its trace, or the runtime's sentence. It is a `[]const char8` borrowed until
the `else` ends; `#format(#script_error())` keeps a copy. Anywhere else `#script_error()` is
refused, since there is no failure for it to mean.

**A caught failure's text still goes to the error sink**, standard
error unless the VM was given another, because the sink is written as
the script fails, before Dado's `else` runs. To keep a failure the
program handles quiet, give the VM a sink that writes nothing,
`#script_vm(err: fmt.discard())`, or scope one over the call:

    Sink quiet = fmt.discard()
    try r = p.boom(2) using err: quiet else code:
        fmt.println("caught ", code, ": ", #script_error())

`#script_error()` still answers the text in the `else`.

A failure that leaves the main function ends the program with the code's status,
whose low eight bits the operating system keeps — and a code whose low
eight bits are 0, like `fail 256` or `script.ERROR`, ends it with 70, so
a failure never reports success.
`#script_run(g)` answers that same status for a failure that leaves the
instance's `ready`, rather than failing itself.

### A JavaScript library reaches Dado's exports

A JavaScript file a script imports may import the program's own `export`s
by the reserved name `dados:exports`:

    import { exports, memory } from "dados:exports";

    export function hit(n) {
        return exports === null ? 0 : exports.damage(n);
    }

On the web, `exports` holds each `export` of the Dado program as a
function of its wasm instance, under its C name, and `memory` the
instance's memory; both are filled before `main` runs, and nothing else
the module exports is in them. A page reaches the same module by that
name, which its import map holds. A native build has no instance, so
both are `null` there.

### When a script fails and no `try` is written

A method called through a handle without `try`, or a field read or
written through one, is not failable: when the script fails, its text
goes to the error sink, and what happens next is the VM's policy, set
when it is made. By default it is `script.QUIT`: the program ends with
the failure's status, as an unhandled failure in Dado does.
`#script_vm(on_error: script.CONTINUE)` makes it the other policy: the
failing call answers its type's zero value and the program goes on, as a
game keeps running past a broken mod. The names are `core:script`'s, so
a program that writes one imports it. `#script_new` is failable and
`#script_run` answers a status, so neither follows the policy.
`try … else code:` still catches a failure under either policy.

### Reloading a script while the program runs

`try #script_reload(vm, Goblin)` swaps new code in under a class the VM
has loaded, without stopping it. The new code is the module `dadoc
--emit=reload` writes for the class's file — `reload/<package>/<Class>.js`
under the working directory, or under the directory written third,
`#script_reload(vm, Goblin, dir)`. Before anything changes it is checked against
what this build bound: every Dado function the new code calls must be one
the build binds, with the same signature; every method the program's Dado
runs through a handle must still be there with its signature; every
field the program's Dado reads or writes through a handle, `g.hp`, must
still be there with its type; and every field the new code keeps must
keep its type. The class may be any the build carries, and the VM must
have made an instance of it, which loads it: a VM that has not is
refused. Any miss fails the reload,
the code running now stays, and `#script_error()` names every miss, one
per line — `entities.shake` has no binding in this build; rebuild to call
it from a script.

A reload that checks replaces every method of the class at once, under
every instance there is. Each instance keeps its fields' values; a field
the new code adds starts at its initializer when the instance first
touches it; a field it drops is no longer named; `init` does not run
again. Then each instance a handle holds runs its `reloaded()` method, if
the class has one. Called while the script is running — from a Dado
function the script called — the new code is checked at once and takes
over when that run returns.

A release build, `--release`, refuses `#script_reload` unless it is
built with `--reload` too.

### Loading a script by its path

A script may load another script that the program was not compiled with
— a mod — by its path, at run time: `any g = Script.load("mods/goblin",
self)` reads `mods/goblin.js` under the working directory, the mod's
JavaScript, which `dadoc --emit=mod` wrote, and constructs its class, its
init method given the arguments after the path. The mod runs in the same
engine as the script that loaded it, and stopping or deleting that
script's engine ends it too. Each load reads the file afresh.

A mod sees only what it is handed. It imports nothing but the runtime
every script imports: a mod that imports Dado — a `dado:` module, or a
package's script — or JavaScript fails at load, and the `Error` names the
import. So the API a mod has is the objects its loader hands its init
method; `dadoc --emit=script-api` writes the classes of a package a mod
is compiled against.

What `Script.load` answers is an `any`. A script calls it as it calls
any untyped value, converting each answer where it is used, or takes it
as a class of its own program — `Enemy e = g` — which checks the mod's
object at that line: every method of `Enemy` but init must be there with
as many parameters, and every field there too. From then on each
method's answer and each field read is checked as it arrives, as any
value leaving an `any` is. A load that fails — no file, a module that
does not compile, an import it may not have, an init method that throws
— raises an `Error` the script may catch.

### `Platform`, and the `when` a script folds

`Platform.os()` is the operating system the script was compiled for — for
a script a Dado program loads, its host's — as a string, and the members
of `Platform` are the strings it can be: `Platform.LINUX`,
`Platform.DARWIN`, `Platform.WINDOWS`, `Platform.FREEBSD`,
`Platform.OPENBSD`, `Platform.NETBSD`, `Platform.WEB` and
`Platform.UNKNOWN_OS`. Compare against a member rather than a string
written out: a misspelt member is refused, a misspelt string is only
unequal.

All of them are known when the script is compiled, so a script's `when`
selects on them as Dado's `when` selects on its compiler definitions:
`when Platform.os() == Platform.WEB:` keeps one arm and the others are
never checked, at the level of a method's statements or of the class's
members. A script's `when` folds literals, `Platform.os()`, the members
and the operators between them; a field, a local or a call is known only
when the script runs, and is refused naming `if`. The CPU architecture
is not asked in DadoScript — that question belongs to Dado.

### Generic methods

A method whose parameters write `$T` is generic, as a Dado function is:
`T first([]$T xs)` takes an array of anything and answers its element
type. Each call binds `T` from what it passes — `first(names)` binds
`string` — and the method is checked for that binding, so a mistake in
its body is reported for the call that made it. `where` limits what a
call may bind: `where T has ==` admits only types with `==`, which is
what `contains` and `index_of` over a `[]T` need, and `where T is int`
or `T is scalar` (an `int` or a `float`) names the types themselves.

Inside a generic method `when T is int:` selects by what `T` is bound
to, so each binding keeps its own arm and the others are never checked.
A generic method whose bindings all come out as the same JavaScript is
emitted once; one whose arms or printing differ by type is emitted once
per binding. A script's numbers are `int` and `float` only, so its
generics are over containers.

### A script calls Dado

A script calls a function of its package's Dado files by its bare name,
as it calls a method of its own class — a method of the class wins over a
Dado function of the same name — and a function of a Dado package it
imports through the import's name, as a Dado file does. It sees what a Dado
file of its package sees. The function takes and answers scalars — a
sized integer, `f32` or `f64`, `bool`, `char8`, `char16`, `char32`, a
string of any width or a `cstring` — and slices, arrays, tuples and maps
of them, and it may answer a new string or array as `ref []charN` or
`ref []T`, or a Dado function as a value. A Dado array, and a shape
whose slots share one type, is the script's fixed array, `[2]f32` its
`[2]float` (see *Arrays and tuples cross the seam*); a matrix and a
`#soa` array are the arrays they are, and a map is the script's map (see
*Maps, strings of every width, matrices and functions cross the seam*).
A Dado enum, `distinct` type or union is the script's own, by the type
the signature names (see *Enums, `distinct` types and unions cross the
seam*). It may take or answer a handle of a script class, `npc.Goblin`,
which the script passes and receives as its own instance. It may be
failable, written `!T`. One that names its failure enum, `Why!i32`, is
refused at the script's call (`ERR1206`): a script's failure carries a
number and a message and not a Dado enum, so the script calls a `!T`
function that calls it and fails with the code's number.

**A script may call a generic function.** The types of the call's
arguments bind it, and the call crosses into that instance as into any
function: `int` binds `i64`, `float` `f64`, `string` a string, an array
and a map the same of what they hold, and a record Dado answered that
record. Where a binder is the element of a slice, as in `[]const $T`, and
the argument is a script's `string`, it binds `char16`: a generic text
function such as `strings.find` counts in the script's own positions,
those of `s.index_of` and `s[i]`, while a function that takes a plain
`[]const char8` counts in bytes. A binder no argument fixes (`ERR0504`),
an `any` argument (`ERR1201`), and a generic over a count, a default, a
pack, a trait or a function (`ERR1206`) are refused. A reload that asks
for an instance the running program does not have is refused naming it,
such as `mine.last$f64`.

A `ref` answered, a new string or array, is the script's once the function
returns: the glue copies it into the script and ends it, as `#delete`
would, so answer a block the program keeps as `#copy` of it.

The script passes its own values and the compiler converts them. A
script's `int` is Dado's, so it adapts to the width it meets as a Dado
`int` does: an int passed to a narrower integer wraps, as Dado's written
conversion and a literal that does not fit do, so 300 passed to a `u8`
arrives as 44;
an int passed to an `i64` is exact and one passed to a `u64` goes by its
bits. A float passed to an
`f32` rounds. A number never changes kind by itself, in either
direction: a float passed to an integer parameter is refused, naming
`int(x)`, and an int passed to an `f32` or `f64` — or as an element of
an array or a slice of them — is refused, naming `float(x)`. A literal
adapts to the float it meets, as in Dado, so `half(2)` is a call. A string crosses as a copy
at the width of the parameter (see *Maps, strings of every width, matrices
and functions cross the seam*), and a `char32` takes a string of exactly
one code point.
A `char8` is a byte, which a script holds as an int: it wraps into one as
a `u8` does. A `char16` takes a string of exactly one UTF-16 code unit —
JavaScript's own character — and any other string raises when the call
is made. What comes back is the script's own type: every integer and a
`char8` an int, `f32` and `f64` a float, a `char32`, a `char16` or a Dado
string of any width a string.

Narrowing is never an error. Under `--strict` it is a warning
(`WRN1207`) wherever the argument is not a constant the parameter holds
exactly. At run time a dev build checks each value the script computes
where it calls, and the first that changes as it crosses at each place
is reported on the engine's error sink, as Dado's own narrowing is (see
*`int` and `float` adapt to the width they meet*). A parameter or a result that cannot cross — a pointer, alone
or as an element, a `ref` other than a new string or array answered, a
map keyed by what a script's map cannot hold, an enum backed by no
integer, a union two of whose members a script holds as one type —
makes the function one a script cannot call (`ERR1206`), and the refusal
names the part and what to write instead.

A failable function's failure is thrown into the script as an error whose
message names the function and the code. Nothing in the script has to
mark it: uncaught, it leaves the method, and the Dado program's
`#script_run` fails.

A Dado function may take a script's function. A parameter of a function
type, `void(i32) f`, takes a script's `void(int)` — a lambda or a
method — which Dado may call while the call runs and not after: one the
Dado function keeps, storing it or handing it to a function that does, is
refused (`ERR1220`). A `(proc, rawptr data)` pair whose procedure takes
its `data` first carries a script's function past the call: a `Sink`
takes a `void(string)`, so `core:fmt` writes into a script, and a pair
of the program's own, `(!void(rawptr, i64) proc, rawptr data)`, takes a
`void(int)`. Dado passes the function scalars as it answers them, and the
function answers a scalar or nothing. Each call enters the script's VM,
so one from another thread fails `script.THREAD`, and one through a
pair whose VM was deleted fails `script.STALE`; a failable procedure
answers the code. A Dado function the script's function calls sees the
`using` allocator in effect when Dado called it. When the script's
function fails during a Dado function the script called, the script's own
error reaches it as that Dado function returns.

### A script reads Dado's constants

A script reads a constant of its package's Dado files by its bare name,
`KIND`, and one of a Dado package it imports through the import's name,
`lib.KIND`, as it calls their functions — a field or a method of the
class wins over a constant of the same name. The constant is
**interned**: the value Dado folds is written into the script's code
where it is read, so nothing crosses when the script runs, the script
runs the same natively and on the web, and no constant is mirrored by
hand. A `-D` definition reaches a script as it reaches Dado.

A constant is held as a Dado function's answer of its type is: every
integer and a `char8` as an `int` (a `u64` by its bits), `f32` and `f64`
as a `float` (an `f32` as the nearest `f32`), a `bool` as itself, a
`char16`, a `char32` or a string of any width as a `string` (a
`cstring` up to its first NUL, as C reads it), and a fixed array or a
tuple of those as the script's own — a new one at each read, so a script
changing the array it read changes no other read. An enum's constant is
the script's enum member it is, or the number no member names, and a
`distinct` type's is its value under the tag. One written without a
type is its literal, as in Dado, and adapts to where it is read:
`float f = MAX`. A constant of a declared shape reads its slots by name,
`lib.ORIGIN.x`, and a method of the script's array or string is called
on one, `SIZES.len()`. A constant has no storage, so a script assigning
one, or a position or slot of one, is refused (`ERR0606`).

A constant whose type does not cross — a slice (`const []i32`, alone or
inside a tuple: write its length, `const [2]i32`), an enum backed by no
integer — one whose value C supplies (a `foreign` constant, whose value
the compiler never learns), and one holding a function or a type are
refused where the script reads them (`ERR1208`), naming why.

### A script binds a handler to a channel

`receive(hits, on_hit)` binds a script's function to the channel it
names, one a Dado file of its package declares at package level — a
channel of an imported package is named through the import, as a Dado
function of one is. From then on the script is
the channel's one consumer: every message sent, from any thread, is
delivered to the function, one call a message, in the order they were
sent, on the thread the script's VM belongs to. The function takes the
message's fields as a Dado function's answer reaches a script — an integer
as an `int`, a float as a `float`, a `bool`, a character as a `string` —
and answers nothing: `#channel(16) hits(i32 n, f64 x)` takes a
`void(int, float)`, a method of that type or a lambda,
`void(int n, float x): …`.

A handler never runs in the middle of script code. Messages wait for a
safe point: a Dado function the script called returning to it, a call
into the script returning to Dado, and `#script_pump(vm)`, which a Dado
program writes where its frame ends. A handler runs to completion
before the next message's begins, and a safe point reached inside a
handler delivers nothing. A handler that fails has its failure written
to the error sink, naming the channel, and the next message goes on.

A channel has one consumer. A second VM's `receive` of it fails with
`script.BUSY`, as does a `receive` of a channel Dado walks with `#peek` or
`#drain`; a `receive` again in the same VM replaces the handler. A VM's
receivers end with it. A channel whose message carries a `ref` is never
bound: a script holds no Dado allocation, so the program drains it in
Dado and hands the script what it needs.

### Functions are values

A function type is written as Dado writes a function reference: the
return type, then the parameter types in brackets — `bool(int)`,
`void()`, `int(int, int)`. It is a type like any other, so a local, a
field, a parameter, an answer or an element of an array may hold a
function. A **lambda** makes one: a function declaration without its
name, `bool(int x): return x > 3`, whose value has the type its head
spells, `bool(int)`. Its body is one statement on the line of its `:`,
or, when the `:` ends the line, an indented block under it — at
statement level and inside brackets alike, where the body ends at the
`,` or the bracket that comes after it:

```text
[]int big = xs.filter(bool(int v):
    int w = v * 10
    return w > 25
)
```

A lambda reads and writes the locals, the parameters and the fields
around it **by reference**: a counter it adds to is the method's
counter, and a value the method changes after the lambda was made is
the value the lambda sees. A loop's variable is a new one each turn, so
lambdas made in three turns hold three different values.

A method is a value too: its bare name or `self.hit`, or `g.hit` for
another instance's, read without calling it, is a function bound to its
instance. A value of function type is called as a method is,
`f(3)`, and a call through one passes every argument — a default is no
part of a function's type. Calling a value that holds no function is
refused, naming its type. Two functions are never compared, since a
method read twice is two functions.

Where a `Location` is written — a local, a field, a parameter or an
answer declared `Location` — a method's name stands for where the method
begins, as `Location(hit)` does, and a lambda for where it is written.
Only there: an `any` holds no function and is given no place, and a
comparison converts nothing.

A script passes a function to a Dado function that takes one, which Dado
calls back (below, *A script calls Dado*), and Dado hands a script its
own functions as values (below, *Maps, strings of every width, matrices
and functions cross the seam*). A script's method answering a function
is not called from Dado.

### Arrays and tuples cross the seam

A script's `[]T` is a JavaScript array, and so is its tuple. Both cross
the seam **as a copy, for the call**, element by element — a slice's
copy lent, its writes copied back (below) — and an element
crosses as it would alone: into a script's `[]int` a Dado program passes a
slice, a `ref []T` or an array of integers, and a Dado function a script
calls with a `[]int` may take it as a `[]i32`, each element wrapping as a
lone `int` would. A **fixed array crosses as the same type**: a Dado
array, `[4]f32`, and a declared shape whose slots share one type, like
`type Vec2: (f32 x, f32 y)`, which is `[2]f32`, are the script's fixed
array of as many slots, `[4]float` and `[2]float`, each slot crossing as
a lone value does — so a `Vec2` keeps its `+` in a script. So is a
`foreign` restatement of a C struct whose fields share one type, such
as `raylib.Vector2`, which is one type with its `[2]f32`. A script's
`[2]float` passed to a Dado `[2]f32` adapts slot by slot, each slot
rounding as a lone `float` passed to an `f32` does, and an `int` slot
passed to an `i32` wrapping as a lone `int` does; a fixed array of
another length is refused (`ERR1201`). A script's `[]float` passed into
one must hold exactly as many elements — any other length raises when the
call is made, naming the function, the parameter and both lengths. Dado
passes its arrays and same-typed shapes to a script method taking a
`[2]float`, and the method's `[2]float` answer arrives as a `[2]f64`. A
tuple whose slots differ crosses as a script's tuple of as many slots. A
map, a matrix and a `#soa` array cross too (see *Maps, strings of every
width, matrices and functions cross the seam*).

The glue reads a script's array by each element's tag and never converts
one kind into another: an element of the wrong kind raises, naming the
function, the parameter and where the element is (`at [2][0]`). A `[]T`
answered to Dado is a create verb's: a `ref []T` on the ambient allocator,
its strings new runs at the width the receiving type gives them
(`ref []ref []char16`), `ref []char8` where nothing does, each Dado's to
end with `#delete`.

A run or a construction that crosses a container is a run like any
other: it enters its engine before it builds a single argument, so on an
engine another thread is running, or one paused, it answers
`script.BUSY`, after `#script_stop` `script.STOPPED`, and through a handle
that holds no script `script.STALE`; its `out:` and `err:` are its own,
`#script_error()` reads its failure's text, and without `try` it follows
the script's `on_error:` policy.

**What is lent is one storage.** A slice crossing either way is lent for
the call: the borrower works on a copy, and what it writes reaches the
lender's storage each time control comes back to the lender — when the
call returns, whether it succeeded or failed, and before any call back
into the lender. A Dado slice a script's method writes, `xs[1] = 20`,
holds 20 when the method returns, and a Dado function the method calls
meanwhile reads the script's writes so far; a script's array a Dado
function writes holds Dado's writes when the function returns, and a
script's method the function calls meanwhile sees them. A slice inside
an array, a tuple or another slice is lent the same way, its elements
written in place. A lent array keeps its length, as a Dado `[]T`
parameter does: a script that grows or shrinks one fails the run with
`script.TYPE`, naming the argument, and nothing of it comes back — grow
a copy. New text comes back where the lender owns it: a `ref []char8`
element takes the script's new string on its own allocator, but a
`[]const char8` is a view and takes none, and a script writing one fails the
run with `script.TYPE`. One storage passed for two parameters is one
array on the other side: `held.f(xs, xs)` hands the script one array,
and a script's `f(a, a)` hands Dado one slice, when both parameters are
of one type. An array, a shape and a tuple are values: each side has its
own, and only the slices inside one are lent. What the borrower keeps
past the call is its own copy, which the lender's later writes do not
reach and whose later writes do not reach the lender.

**A structure lent across is locked for its call.** While it is lent,
its lender does not write it: a Dado function the script calls back into
must not write a slice the run lent the script, and a script's method
Dado calls back into must not write an array the script lent Dado. A
write raises: in Dado, the run fails with the reserved code
`script.LENT`; in the script, an error naming the function and the
parameter. Nothing more is copied back once it has. Nothing is checked
until the call reaches back across the seam, so a call that does not
pays only for the copy back when it returns.

### Enums, `distinct` types and unions cross the seam

A Dado enum, `distinct` type or union crosses as the script's own, by the
type the Dado signature names — a parameter written `i32` takes an `int`,
and one written `Dir` a `Dir`, whatever the value — and the script names
the declaration as it names a Dado function: `Dir` of its package,
`compass.Dir` through an import.

**A Dado enum is a script's enum, open.** Its members are written
`Dir.north`, and a value crosses as the name of the member it is, as a
script's own enum member is the string of its name — or, when no member
names it, as its number, so every value of the enum crosses and comes
back as itself. A value two members name crosses as the one declared
first. A field, slot or local of one written without a value holds its
first member. `Dir(5)` makes one of a number and `int(d)` reads one's number;
two compare with `==`, one keys a map, and one prints as its member's name
or its number. It is open, as Dado holds it, so a script's `switch` over
one needs `else`, as Dado's does. Passing an `int` where the signature
names the enum is refused (`ERR1201`), naming `Dir(n)`. An enum backed
by no integer, and a `foreign` one, whose values are C's, do not cross. A
script's own enum is closed — its members are names with no number behind
them, so it has no `int(x)` — and it crosses into no Dado parameter.

**A `distinct` type is nominal in the script and erased when it runs.**
`distinct type Meters: f32` is the script's `Meters`, over the type its
shape crosses as, and Dado's rules for it hold there: `Meters(1.5)` makes
one, `float(m)` and `int(m)` read it, `Meters` meets `Meters` under an
operator and never a plain `float`, and a `float` passed where a `Meters`
is taken is refused, naming `Meters(x)`. Running, it is the number it is
over, and it crosses as that crosses, with nothing added.

**A Dado union is a script's union**, the pair `[member, payload]`, its
members the types Dado's cross as, in Dado's order: `union Value: (i32,
f64, []const char8)` is the script's union of `int`, `float` and `string`, read
with Dado's narrowing `switch` — `case int n:` — and made with
`Value(x)`, which picks the member by the value's type. A union two of
whose members a script holds as one type, which no `case` could tell
apart, does not cross (`ERR1206`).

Dado passes them to a script's method that names them and takes them
back: an enum or a union answered arrives as Dado's own, and a
`distinct` type's answer as the type its shape answers as, `f64` for
`Meters`. A script's own union takes the Dado value of one of its
members' types, `held.size(3)` for a `Shape` of `(int, string)`; Dado
has no type of it to hold an answer in, so a method answering one is not
called from Dado (`ERR1201`). A constant of an enum or a `distinct` type
reads as its value does, and an enum inside an array crosses as one does
alone. A field of an enum or a union is not reached through a handle yet.

### Maps, strings of every width, matrices and functions cross the seam

**A Dado map is a script's map**, a JavaScript `Map`, copied entry by
entry, each key and each value crossing as it would alone — a
`{[]const char8: i64}` is a script's `{string: int}`, and a value may be an
array or another map. A map crosses keyed by an integer, a `bool`, a
string or, where a Dado function's signature names one, a Dado enum: a
float keys no Dado map, so a script's map keyed by one has none to arrive
as. Dado's map is copied into a new script map — and when the script
wrote it, Dado's map is cleared and rebuilt with the script's entries as
the call returns (or calls back into Dado), on its own allocator; one a
Dado function answers is ended once it is copied, as a `ref []T`
answered is, and a new array answered holds no map — and a script's map
is read into a new Dado map: the one a Dado function takes
is Dado's for the call, and the one a script's method answers is Dado's
own on the ambient allocator, its string keys the map's copies, ended
with `#delete`, its `ref []charN` values each ended by themselves. A
value of the wrong kind raises where it crosses, naming the entry by its
place in the map's order and its key or value: `at [1][1]`. Dado promises
no order: the script's map has its own. The rebuilt map keeps its table
while the script's entries fit in it; when they do not, it moves to a new
one, and the variable passed is given it — another copy of the map's
handle keeps the table it had, as a `ref` grown through one copy leaves
another holding the old block, so pass a map a script may grow as the
variable that owns it. A map inside a tuple or an array passed by value
is rebuilt only in its own table, and a map whose values are views or
own storage — a `[]const char8`, a slice, a map, a `ref` — is not rebuilt: a
script's writes that cannot be taken fail the run with `script.TYPE`. A
Dado map lent to a script is locked for the run, as an array is: a Dado
function the script calls that writes it fails the run with
`script.LENT`.

**Text of every width is a script's `string`**, which is JavaScript's:
UTF-16 units, an unpaired surrogate allowed. Each width crosses by one
rule, as a parameter, an answer and an element, each way, natively and on
the web alike, and `core:chars` decodes wherever one width becomes
another:

| Dado | ↔ a script's `string` |
|---|---|
| `[]const char16`, `ref []char16` | unit for unit, an unpaired surrogate included |
| `[]const char8`, `ref []char8` | transcoded: into Dado an unpaired surrogate is U+FFFD; into the script UTF-8 that is ill-formed is U+FFFD, a piece at a time, as `TextDecoder` reads it |
| `[]const char32`, `ref []char32` | transcoded through code points: into Dado an unpaired surrogate is U+FFFD; into the script a surrogate or a value past U+10FFFF is |
| `cstring` | UTF-8 up to its NUL, as a `[]const char8`; a script's string holding a NUL character raises where it crosses into one |
| `char8`; `char16`; `char32` | an `int`; a string of one UTF-16 unit; a string of one code point |

**A script's answer arrives at the width Dado receives it in.** A
script's method, a field read through a handle and every string inside an
answered array, tuple or map are Dado's own new run, on the ambient
allocator, at the width of the run that receives it: `ref []char16 s =
held.name()` takes the units as they are, `ref []char32` the code points,
and `ref []char8`, or a place that names no width — `auto`, an argument
of `fmt.println` — UTF-8. An answer is never a view: one bound to
`[]const char16` is a new `ref []char16` lent as it. A union's member has
no `ref` to say so, so what a member of an answered union views — text, a
slice, the text a map's values hold — is a new copy on the ambient
allocator, and lasts as long as that allocator keeps it: nothing
`#delete`s a view, so answer such unions under an arena where it matters. A field and a
script's package function take a `[]const char8` only.

An answer that owns memory is bound and then freed: a map, and a tuple's text
and slices, with `#delete`; what a union's member views, and a `cstring`,
with the arena or other allocator it was made on. `_ = s.table()` drops one
unfreed, and `--ownership=closure` does not report that for a map, a tuple
or a union.

**A matrix and a `#soa` array are the arrays they are.** A matrix
`[R,C]T` is the shape it tags, `[C][R]T` — its columns, each of its rows,
as Dado writes one column by column — so a script holds a `[2,3]f32` as a
`[3][2]float`, and a script's answer arrives as the plain array, which a
matrix takes as it takes its shape. A `#soa` array is the array of its
elements it lays out, `[N]P`, each element gathered out of the lanes or
scattered into them; one whose element holds a container does not cross.

**A Dado function is a script's function value.** A Dado function a
script calls may answer one, and Dado may pass one to a script's method
taking a function: `i64(i64, i64)` is the script's `int(int, int)`. Each
call of it crosses as a script's call of that Dado function does — every
argument read by its tag, the answer in the script's type, a failure
thrown with its code. It crosses when each parameter and its answer cross
as values, none a function. A value holds one of the functions the
program names as a value; a nil one raises where it crosses. A script's
function reaches Dado through a parameter that takes one, and is kept
past the call only through a `(proc, rawptr data)` pair; a script's
method answering a function is not called from Dado (`ERR1201`).

### A script names Dado's declarations

A script may write a Dado declaration of its package as a type, by its
bare name, and one of a package it imports through the import's name:
`entities.Vec2 p = entities.pos()`. The declaration is a view over the
type it crosses the seam as — a shape whose slots share a type, like
`type Vec2: (f32 x, f32 y)`, is the script's fixed array `[2]float`,
with its operators, and a shape of mixed slots its tuple — so the two
are interchangeable: `[2]float q = p` checks, as does passing the value
where a `[2]float` is taken, and `p + q` is a `[2]float`. What the
name adds is the slots' names, as Dado's do: `p.x` reads slot 0 and `p.y`
slot 1, exactly as `p[0]` and `p[1]` read them. `entities.Vec2(1.0,
2.0)` makes one, a fixed array or a tuple of its arguments, one per slot
in order or by the slots' names, as Dado's `Vec2(1, 2)` does. A slot
is written as `p[0]` is, `p.x = 3.0`, whether the shape is held as a
fixed array or, of mixed slots, as a tuple. The names travel with what
was written: a local, a parameter or a field declared with the
declaration's name, a Dado function answering one, a construction, a
slot whose own type is a declaration (`r.pos.x`), and an operator over
one, `(p + q).x`, as in Dado. A declaration whose type does not cross
is not named (`ERR1208`).

### DadoScript as a JavaScript library: `export`

A package of scripts can be built as a **JavaScript library** — an ES-module
package that node, a browser page or a bundler imports with no Dado in it:

    dadoc --emit=js-package --package -o dist/ game/Goblin.dados
    ./dado build game --target=js

**`export` says what the package publishes.** `export class Goblin` — a
script's header, or a class block — publishes the class: its constructor
(`init`'s parameters), and every method and field that is not `private`,
inherited ones included. An `export` method that reads no `self` — no
field, no other method — is published as a function of the package too,
whether or not its class is:

    export class Dice

    int sides = 6

    void init(int n):
        sides = n

    int roll(int seed):
        return seed % sides + 1

    export int clamp(int x, int lo, int hi):
        if x < lo:
            return lo
        if x > hi:
            return hi
        return x

A JavaScript caller writes `new Dice(20).roll(7)` and `clamp(9, 0, 5)`.

**What crosses is what a TypeScript declaration can say.** The package
carries `index.d.ts`, written from the checked program: `int` is
`number | bigint`, `float` `number`, `bool` `boolean`, `string`
`string`, `[]T` `T[]`, `{K: V}` `Map<K, V>`, a tuple `readonly [A, B]`, an
enum the union of its members' names, `any` `unknown`, a function type
`(a: A) => R`, an answered `async T` `Promise<T>`, and an exported class
its own declaration. A published signature naming anything else — a trait
value, a class that is not exported — is refused at the type (`ERR1340`),
naming the repair.

**The boundary is checked.** Every argument a JavaScript caller passes is
checked as an `any` leaving into the parameter's type: a wrong one throws.
An `int` takes a `number` holding an integer or a `bigint`, and an `int`
answered past 2⁵³ − 1 arrives as a `bigint`. A failure — a wrong argument,
a `fail`, a fault — reaches JavaScript as a thrown `DadosError`, an `Error`
carrying `code`, `message` and `trace`. Calls between the scripts are not
checked again.

**A library has no Dado host**, so its scripts call no Dado function and load
no script by its path (`ERR1341`); `print` writes to the JavaScript host's
standard output, or its console.


## What is not here yet

This arc is being filled in as the compiler is marked up, feature by feature.
**What is unmarked is simply absent** — there is no placeholder, no stub and no
"to be documented", because a heading with nothing under it is a promise and a
promise in a document is the thing that goes stale first.

The order it is being filled in is roughly the order above: the axioms first,
then the types that follow from them, then procedures, control flow, failure,
memory, compile-time and the C boundary.

A coverage floor records how many of the compiler's own spellings are named by
some block. It may rise and it may not fall.

