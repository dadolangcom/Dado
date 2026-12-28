//@ toys/dialect 30
//@ ### `any`, the untyped value
//@
//@ `any` holds a value whose type is known only when the script runs: a
//@ host object, a JavaScript library's answer, or a script's own value put
//@ where any type will do — `[]any` and `{string: any}` are ordinary
//@ containers. **A value goes into an `any` freely**: `any a = 5`, or
//@ appending a `string` to a `[]any`, writes no conversion. **A value comes
//@ out of one checked**: `int n = a`, returning `a` from a method that
//@ answers an `int`, passing it where a `string` is taken, or writing
//@ `int(a)`, `float(a)` or `bool(a)`, checks what it holds when the line runs and
//@ raises a fault — an `Error` of code 70, `any is not an int: "abc"` —
//@ when it is something else. An array or a map is checked element by
//@ element as it comes out, and an instance of a script's class, an
//@ `Error` or a `Location` by what it is an instance of (`Goblin g = a`
//@ takes a `Goblin` or an instance of a class that extends it). JavaScript
//@ has one kind of number, so an `any` holding a whole number comes out as
//@ an `int` or a `float` alike.
//@
//@ What an `any` holds is reached the way JavaScript reaches it: a member,
//@ `a.name`; a call through one, `a.name(x)`; a call of the value itself,
//@ `f(x)`; an index by an `int` or a `string`, `a[k]`; and a store through
//@ a member or an index. Each answers another `any`. Nothing computes with
//@ one directly — no operator, no condition, no `for` over it, no map keyed
//@ by it — so the conversion is written first, and that is the one place
//@ its type is checked: `int(a) + 1`, not `a + 1`, and `if bool(a):`, not
//@ `if a:`. `bool(x)` takes only an `any` (or a `bool`): DadoScript has no
//@ truthiness, so `bool(n)` of an `int` is refused, naming `n != 0`. `string(a)` and `print`
//@ write whatever it holds.
//@
//@ **A record in an `any` keeps its field names**, alone or in a record, an
//@ array, a map or an instance: after `any a = p`, `a.name` reads the slot
//@ `p.name` does, and writes it in `a`'s own copy. A name it has no field of
//@ reads as a missing member of any object, `undefined`. `P q = a` takes it
//@ back, each slot checked. It prints as before, and to JavaScript it is the
//@ list of its slots. A field named `length`, `constructor` or `slice` is not
//@ reached by name through an `any`. A record a Dado function answers to a
//@ script has the Dado type's names, `r.name`.
//@
//@ **An `any` cannot break a type.** An array, a map or a tuple that typed
//@ code holds — one taken out of an `any` as `[]int`, or a `[]int` put into
//@ one — keeps its types while an `any` or a `[]any` holds it too: a store,
//@ an append, an insert, a `fill`, a `resize` or a JavaScript `push`,
//@ `splice` or `set` through them that would give it something else raises a
//@ fault where it is written, `a []int cannot hold "text", which is not an
//@ int`. A `[]any` nothing typed holds takes anything.
//@
//@ **An instance in an `any` keeps its fields' types**: `a.count = "text"`
//@ raises `S.Box.count cannot hold "text", which is not an int`. What is read
//@ through an `any` — an index, a field, `get`, `at`, `pop`, `shift`, or what a
//@ method of an instance answers — keeps the type its holder gives it, so
//@ `a.items.push(1)` raises where `items` is a `[]string`. Two writes are not
//@ checked: into a container that typed code added to an outer one and that is
//@ then read from a `[]any` itself (`outer[1].push("text")`), not through an
//@ `any`; and a tuple written into a `[]P` through an `any` is checked but
//@ takes no field names.
//@
//@ **`globalThis` is an `any`**: the engine's global object, the door to
//@ what the host provides — `globalThis.Math.sqrt(2.0)`, converted where it
//@ is used, `float r = globalThis.Math.sqrt(2.0)`.
