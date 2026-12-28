// The twin of values.dado: a record is copied where Dado copies it, a `&` is a get and set.
const out = (...a) => console.log(a.join(""));
const make = (val) => ({ val });
const both = (p) => p.a.val * 100 + p.b.val;
const pair = (x, y) => ({ a: make(x), n: x + y, b: make(y) });
const swapped = (p) => ({ a: p.b, n: p.n, b: p.a });
class Fail { constructor(c) { this.c = c; } }
let kept = null;
function maybe(p, k) {
    const mine = swapped(p);
    if (k === 1) throw new Fail(4);
    if (k === 2) return { ...p };
    return mine;
}
const ref = (o, k) => ({ get: () => o[k], set: (v) => { o[k] = v; } });
const put = (r, v) => r.set(make(v));
const exchange = (x, y) => { const t = x.get(); x.set(y.get()); y.set(t); };
const afterOverwrite = (slot, seen) => { slot.set(make(-1)); return seen.val; };

function records() {
    let p = pair(1, 2);
    out("pair ", both(p), " ", both(swapped(p)), " ", both(p));
    p = swapped(p);
    p = swapped(swapped(p));
    out("again ", both(p));
    for (let k = 0; k < 3; k++) {
        let q;
        try { q = maybe(p, k); } catch (e) { out("maybe failed ", e.c, " ", both(p)); continue; }
        out("maybe ", both(q));
    }
    let q = { ...p };
    try { q = maybe(q, 1); } catch (e) { out("kept ", both(q)); }
    try { q = maybe(q, 0); } catch (e) { return; }
    out("moved ", both(q));
    kept = { ...q };
    kept = swapped(kept);
    out("global ", both(kept));
    kept.a = kept.b;
    out("global ", both(kept));
}

function outs() {
    const l = { x: make(10), y: make(20) };
    const x = ref(l, "x"), y = ref(l, "y");
    put(x, 11);
    exchange(x, y);
    exchange(x, x);
    out("out ", l.x.val, " ", l.y.val);
    const p = pair(3, 4);
    put(ref(p, "a"), 5);
    exchange(ref(p, "a"), ref(p, "b"));
    out("field out ", both(p));
    out("seen ", afterOverwrite(x, l.x), " ", l.x.val);
    out("seen ", afterOverwrite(ref(p, "a"), p.a), " ", both(p));
}

async function task(k) {
    const p = pair(k, k + 1);
    const l = { x: make(k) };
    let v = await 1;
    put(ref(l, "x"), v + l.x.val);
    const q = swapped(p);
    v = await 2;
    exchange(ref(l, "x"), ref(q, "a"));
    kept = { ...q };
    v = await 3;
    out("task ", both(p), " ", both(q), " ", l.x.val, " ", both(kept));
    return both(q) + v;
}

records();
outs();
Promise.all([task(1), task(6)]).then((r) => out("results ", r.join(" ")));
