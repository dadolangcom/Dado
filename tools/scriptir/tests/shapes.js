// The twin of shapes.dado.
const out = (...a) => console.log(a.join(""));
const make = (val) => ({ val });
const small = (v) => { out("small ", v); return v < 3; };

async function switches(k) {
    let total = 0;
    for (let i = 0; i <= k; i++) {
        const b = make(i);
        switch (i) {
            case 0: { const t = await 5; total += t; break; }
            case 1: total += b.val; break;
            default: { const v = await b.val; total += v * 10; }
        }
    }
    out("switch ", total);
    return total;
}
async function conditions() {
    const n = make(0);
    while (small(await n.val)) n.val += 1;
    const both = n.val > 0 && small(await 1);
    const either = both || small(await 9);
    const c = either ? await 1 : await 2;
    out("conditions ", both, " ", either, " ", c);
    return c;
}
async function walks() {
    const all = [make(1), make(2), make(3)];
    // A Dado walk of a fixed array reads each element as it comes to it.
    for (let i = 0; i < 3; i++) {
        const b = all[i];
        all[2] = make(b.val * 100);
        out("walk ", b.val);
    }
    const first = await all[0].val;
    return first + all[2].val;
}
async function stores(k) {
    const acc = make(k);
    const two = [acc, make(1)];
    const v = await 4;
    two[v - 4].val += v;
    two[1] = two[0];
    await 0;
    out("stores ", acc.val, " ", two[1].val);
    return acc.val;
}

const all = [switches(4), conditions(), walks(), stores(2)];
Promise.all(all).then((r) => out("results ", r.join(" ")));
