// The twin of turns.dado.
const out = (...a) => console.log(a.join(""));
const make = (val) => ({ val });
const ret = (v) => Promise.resolve(v);
const tick = (v) => { out("tick ", v); return ret(v); };
class Fail { constructor(c) { this.c = c; } }

async function twoTurns(v) {
    const a = await v;
    const b = await (a + 1);
    out("two_turns ", b);
    return b;
}
async function inLoop(n) {
    const acc = make(0);
    for (let i = 0; i < n; i++) {
        const step = make(i);
        if (i === 1) continue;
        const v = await tick(step.val);
        acc.val += v;
        if (i === 3) break;
    }
    out("loop ", acc.val);
    return acc.val;
}
async function inIf(k) {
    let x = make(10);
    if (k > 0) {
        const y = make(k);
        const v = await ret(1);
        x.val += y.val + v;
    } else x = make(-1);
    out("if ", x.val);
    return x.val;
}
async function fails(k) {
    const v = await tick(k);
    if (v > 1) throw new Fail(v);
    return v;
}
async function inTry(k) {
    const kept = make(100 + k);
    let v;
    try {
        v = await fails(k);
    } catch (e) {
        out("try caught ", e.c, " with ", kept.val);
        const again = await tick(50);
        return again + kept.val;
    }
    out("try got ", v, " with ", kept.val);
    return v;
}
async function withDefer(k) {
    const held = make(k);
    try {
        for (let i = 0; i < 3; i++) {
            try {
                const v = await tick(i);
                if (v === k) return v;
            } finally { out("turn done ", i); }
        }
        out("fell out");
        return -1;
    } finally { out("deferred ", held.val); }
}
async function twoLive(p, q) {
    let a = make(p.val);
    const b = make(q.val);
    await tick(7);
    out("two live ", a.val, " ", b.val, " ", p.val);
    a = b;
    p = a;
    await tick(8);
    out("after ", a.val, " ", p.val);
    return a.val + b.val;
}
const add3 = (a, b, c) => a * 100 + b * 10 + c;
const side = (v) => { out("side ", v); return v; };
async function inArgs(k) {
    const r = add3(side(k), await tick(2), await tick(3));
    out("args ", r);
    return r;
}
async function object(v) {
    await tick(v);
    return make(v * 2);
}
async function usesObject() {
    let got = await object(4);
    out("object ", got.val);
    got = await object(got.val);
    out("object ", got.val);
    return got.val;
}
async function waiter(on, id) {
    const v = await on;
    out("waiter ", id, " saw ", v);
    return v;
}
async function sharedWait() {
    const slow = twoTurns(20);
    const a = waiter(slow, 1);
    const b = waiter(slow, 2);
    const x = await b;
    const y = await a;
    out("both ", x + y);
    return x + y;
}
async function nestedLoops(n) {
    let total = 0;
    const outer = make(n);
    for (let i = 0; i < n; i++) {
        const row = make(i);
        for (let j = 0; j < n; j++) {
            if (j > i) break;
            const t = await ret(row.val + j);
            total += t;
            if (j === 1) continue;
            total += 1000;
        }
        total += outer.val;
    }
    out("nested ", total);
    return total;
}

const s = make(5);
const all = [twoTurns(1), inLoop(5), inIf(2), inIf(0), inTry(1), inTry(2), withDefer(1), twoLive(s, make(6)), inArgs(1), usesObject(), sharedWait(), nestedLoops(3)];
out("started");
Promise.all(all).then(() => {}).then(() => {
    const r = [];
    all.forEach((p, i) => p.then((v) => { r[i] = v; }));
    setTimeout(() => {
        out("results ", r.slice(0, 6).join(" "));
        out("results ", r.slice(6).join(" "));
    }, 0);
});
