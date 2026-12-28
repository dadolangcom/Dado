// The twin of counting.dado.
const make = (val, next) => ({ val, next });
const sum = (l) => { let t = 0; for (let c = l; c; c = c.next) t += c.val; return t; };
const out = (...a) => console.log(a.join(""));
let shared = null;
const cut = (owner, victim) => { owner.next = null; return victim.val; };

function fields() {
    const a = make(1, make(2, make(3, null)));
    out("sum ", sum(a));
    a.next = a.next.next;
    out("skip ", sum(a));
    out("self ", sum(a));
    const c = cut(a, a.next);
    out("cut ", c, " ", sum(a));
}

function records() {
    let p = { a: make(5, null), n: 1, b: make(6, null) };
    let q = { ...p };
    p.a = q.b;
    let held = { ...q };
    q = { ...held };
    out("pair ", q.a.val, " ", q.b.val, " ", p.a.val);
    const arr = [make(1, null), make(2, null), make(3, null)];
    const slot = [...arr];
    for (let i = 0; i < 9; i++) arr[i % 3] = make(i * 10, arr[(i + 1) % 3]);
    slot[1] = arr[2];
    out("array ", sum(arr[0]), " ", sum(arr[1]), " ", sum(slot[1]));
}

function early(k) {
    let kept = make(100, null);
    for (let i = 0; i < 6; i++) {
        const x = make(i, kept);
        if (i === 1) continue;
        if (i === 2) { kept = x; continue; }
        if (i === k) return sum(x);
        if (i === 4) break;
    }
    return sum(kept);
}

class Fail { constructor(c) { this.c = c; } }
function pick(a, k) {
    const spare = make(7, a);
    if (k === 0) throw new Fail(3);
    if (k === 1) return a;
    if (k === 2) return spare.next;
    return spare;
}

function failures() {
    const a = make(1, null);
    let got = make(50, null);
    for (let k = 0; k < 4; k++) {
        try { got = pick(a, k); } catch (e) { out("failed ", e.c, " keeps ", got.val); continue; }
        out("picked ", sum(got));
    }
    let v;
    try { v = pick(got, 0); } catch (e) { out("declared try failed"); return; }
    out(sum(v));
}

function passes(k) {
    let a = make(k, null);
    try {
        let b;
        try { b = pick(a, k); } catch (e) { a = make(99, a); throw e; }
        a = b;
        return a.val + b.val;
    } finally {
        out("defer sees ", a.val);
    }
}

function deferred() {
    for (let k = 0; k < 4; k++) {
        let v;
        try { v = passes(k); } catch (e) { out("code ", e.c); continue; }
        out("value ", v);
    }
}

function reassigned(list) {
    while (list) { if (list.val === 2) break; list = list.next; }
    return list ? list.val : -1;
}

function shifted(cur) {
    let total = 0;
    for (let i = 0; i < 3; i++) {
        const before = cur;
        cur = make(before.val + 1, null);
        total += before.val;
    }
    return total;
}

function borrowed() {
    const a = make(1, make(2, make(3, null)));
    out("shifted ", shifted(a));
    out("alias ", sum(a));
    out("walk ", reassigned(a), " ", sum(a));
    const c = sum(a) > 3 ? a : make(1, null);
    const d = sum(c) < 3 ? make(8, c) : c.next;
    out("cond ", sum(c), " ", sum(d));
    shared = a;
    shared = make(12, shared);
    out("global ", sum(shared));
    shared = null;
}

function captured() {
    const cell = make(0, null);
    const tick = () => { cell.val += 1; };
    tick();
    tick();
    out("cell ", cell.val);
}

function add(self, other) { self.val += sum(other); self.next = other; }
function methods() {
    const a = make(1, make(2, null));
    add(a, a.next);
    add(a, make(5, a));
    out("method ", a.val);
    a.next = null;
}

fields();
records();
out("early ", early(3), " ", early(9));
failures();
deferred();
borrowed();
captured();
methods();
