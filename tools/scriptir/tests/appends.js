// The twin of appends.dado: a text is a number, which nobody can change under another holder.
const out = (...a) => console.log(a.join(""));
const app = (s, x) => (s * 31 + x) % 1000003;
const show = (what, a, b) => out(what, ": ", a, " ", b);
let shared = null;

function copyThenAppend() {
    let s = 1;
    const t = s;
    s = app(s, 2);
    show(1, t, s);
    let u = s;
    const w = u;
    u = app(u, 3);
    show(2, s, u);
    show(2, w, u);
    show(3, s, app(s, 4));
}
function borrowed(a) { show(4, a, app(a, 5)); }
function appended(a) { const before = a; a = app(a, 6); show(5, before, a); }
function parameters() {
    const s = 10;
    borrowed(s);
    appended(s);
    show(6, s, s);
    shared = 11;
    appended(shared);
    show(7, shared, shared);
}
function twice(a, b) { a = app(a, b); show(8, a, b); }
const grow = (c) => { c.text = app(c.text, 7); };
function captured() {
    const s = 20;
    const c = { text: s };
    const seen = c.text;
    grow(c);
    show(9, s, c.text);
    show(9, seen, seen);
    const again = c.text;
    grow(c);
    show(10, again, c.text);
}
function fields() {
    const c = { text: 30 };
    for (let i = 0; i < 4; i++) grow(c);
    const d = { text: c.text };
    d.text = app(c.text, 8);
    show(11, c.text, d.text);
}
function loops() {
    let s = 40;
    for (let i = 0; i < 100; i++) s = app(s, i);
    show(12, s, s);
    for (let i = 0; i < 5; i++) { const keep = s; s = app(s, i); show(13, keep, s); }
}
function failing() {
    let s = 45;
    const before = s;
    for (let i = 0; i < 3; i++) s = app(s, i);
    out("failed ", 1);
    show(20, before, s);
}
async function across(a, k) {
    let local = k;
    const held = local;
    const mine = a;
    await 1;
    local = app(local, 2);
    const b = app(a, 3);
    show(14, held, local);
    show(15, mine, b);
    await 2;
    a = app(a, 4);
    local = app(local, 9);
    show(16, mine, a);
    show(17, held, local);
    return a;
}
function awaits() {
    let s = 50;
    const p = across(s, 51);
    s = app(s, 60);
    const t = s;
    s = app(s, 61);
    show(18, t, s);
    p.then((v) => out("result ", v));
}

copyThenAppend();
parameters();
twice(70, 70);
show(19, 70, 70);
captured();
fields();
loops();
failing();
awaits();
