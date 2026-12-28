#!/usr/bin/env python3
"""Random DadoScript over records, arrays and maps of records, walks, closures and operands that
change what a neighbouring operand reads, run on QuickJS and compiled and held to one output,
error text and status (tools/slow/run.sh does the comparing).

    fuzz_values.py COUNT [SEED]     seeds SEED..SEED+COUNT-1
"""
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
ROOT = os.path.realpath(os.path.join(HERE, "..", ".."))
WORK = os.environ.get("DADO_BUILD_DIR") or os.path.join(ROOT, "build", "slow")

HEAD = """class T

enum Suit: (Hearts, Spades, Clubs)

type E:
    Suit suit
    int n

type V:
    int a
    string b

type W:
    V at
    []int items

int n = 1
string s = "s"
V v = (1, "v")
W w = ((2, "w"), [1])
[]V xs = [(3, "x")]
[]W ws = [((4, "y"), [2])]
{string: V} m = {"k": (5, "m")}
Suit u = Suit.Spades
[]Suit us = [Suit.Hearts]
{Suit: int} um = {Suit.Clubs: 1}
[]E es = [(Suit.Hearts, 1)]

class Beast:
    int legs = 4
    string name = "ox"
    []int marks = [1]
    any tag
    any friend

Beast pet = Beast()

any box = 1
[]any bag = [2]
{string: any} am = {"k": "s"}

any same(any x): return x

void pair_any(any a, any b): println(a, "~", b)

Suit turn():
    switch u:
        case Suit.Hearts: u = Suit.Spades
        case Suit.Spades: u = Suit.Clubs
        case Suit.Clubs: u = Suit.Hearts
    us.append(u)
    return u

$T echo($T x):
    n += 1
    return x

T first([]$T items): return items[0]

void pair($A a, $B b): println(a, "|", b)

int g():
    n += 1
    v.a += 10
    w.at.a += 100
    w.items.append(n)
    if xs.len() > 0:
        xs[0].a += 1000
    xs.append((n, "g"))
    if m.has("k"):
        m["k"].b += "!"
    s += "."
    return n

int h():
    v.b += "?"
    if xs.len() > 1:
        xs.remove_at(0)
    m["k"] = (n, "h")
    return xs.len()

void take(V a, int b, V c):
    println(a, " ", b, " ", c)

"""


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.k = 0

    def pick(self, xs):
        return self.r.choice(xs)

    def num(self):
        return self.pick(["1", "2", "7", "n", "g()", "h()", "v.a", "w.at.a", "n + g()", "g() * 2", "xs.len()"])

    def text(self):
        return self.pick(['"q"', "s", "v.b", "string(n)", "string(g())", "s + string(h())", "w.at.b"])

    def rec(self):
        base = self.pick(["v", "w.at", "(N, T)", "V(N, T)", "V(b: T, a: N)", "xs[I]", "ws[J].at", 'm["k"]',
                          'm.get("z", v)'])
        return base.replace("N", self.num()).replace("T", self.text()).replace("I", "i0").replace("J", "j0")

    def place(self):
        return self.pick(["v", "w.at", "xs[i0]", "ws[j0].at", 'm["k"]'])

    def statement(self):
        self.k += 1
        k = self.k
        kind = self.r.randrange(38)
        x = self.pick(["box", self.num(), self.text(), self.rec(), "u", "1.5", "2.0", "n > 3", "xs.len() == 0",
                       "(n, s)", "us", "same(box)", "first(bag)", "am", "m"])
        if kind == 30:
            return [f"box = {x}", "println(box, \" \", string(same(box)))"]
        if kind == 31:
            return [f"bag.append({x})", "if bag.len() > 5:", "    bag.remove_at(0)", "println(bag)"]
        if kind == 32:
            t, z = self.pick([("int", "0"), ("float", "0.5"), ("string", '"z"'), ("bool", "false")])
            return [f"box = {x}", f"{t} z{k} = {z}", f"try z{k} = box else e:", "    println(e)", f"println(z{k})"]
        if kind == 33:
            return [f"am[\"{self.pick('kab')}\"] = {x}", "println(am, \" \", am.values())"]
        if kind == 34:
            return [f"pair_any({x}, {self.num()})", f"pair_any({self.rec()}, {self.rec()})",
                    f"[]any l{k} = [{x}, {self.num()}, {x}]", f"println(l{k})"]
        if kind == 35:
            return ["for e in bag:", '    print(e, " ")', "println()", f"bag[0] = {x}"]
        if kind == 36:
            return [f"any q{k} = {self.rec()}", f"println(q{k}.a, \" \", q{k}.b, \" \", q{k}[\"a\"], \" \", q{k}[1], \" \", q{k}.nope)",
                    f"box = q{k}.{self.pick('ab')}", "println(box, \" \", q" + str(k) + ")"]
        if kind == 37:
            y = self.pick(["pet", "box", "bag", "Beast()", self.num(), "xs"])
            return [f"pet.tag = {x}", f"pet.friend = {y}", "pet.legs += 1", f"any p{k} = pet",
                    f"println(p{k}.legs, \" \", p{k}.tag, \" \", p{k}[\"name\"], \" \", p{k}.marks.length, \" \", p{k})",
                    "println(pet, \" \", [p" + str(k) + ".friend])", "pet = Beast()" if self.r.random() < 0.3 else "pet.marks.append(n)"]
        e = self.pick(["u", "Suit.Clubs", "turn()", "us[0]", "es[0].suit", "echo(u)", "first(us)", "echo(turn())"])
        if kind == 22:
            return [f"println({e}, \" \", {e} == {e}, \" \", string({e}), \" \", {e} != u)"]
        if kind == 23:
            return [f"us.append({e})" if self.r.random() < 0.5 else f"us.insert(0, {e})",
                    f"println(us, \" \", us.contains({e}), \" \", us.join(\"+\"))"]
        if kind == 24:
            return [f"um[{e}] = um.get({e}, 0) + {self.num()}", "println(um, \" \", um.keys())"]
        if kind == 25:
            return [f"es.append(({e}, {self.num()}))", f"es[0].suit = {e}", "println(es)",
                    f"switch {e}:", '    case Suit.Hearts: println("h", turn())', '    else: println("o")']
        if kind == 26:
            return [f"V c{k} = echo({self.rec()})", f"c{k}.a += 1",
                    f"println(c{k}, \" \", echo({self.num()}), echo({self.text()}), \" \", first(xs).b)"]
        if kind == 27:
            return [f"pair({self.rec()}, {e})", f"pair({self.text()}, {self.num()})", f"pair(echo(xs), first(ws))"]
        if kind == 28:
            return [f"first(xs).a += {self.num()}", f"echo(w).items.append({self.num()})", "println(first(xs), w)"]
        if kind == 29:
            return [f"E r{k} = ({e}, {self.num()})", f"println(r{k}, \" \", r{k}.suit == {e}, us)"]
        if kind == 0:
            return [f"{self.place()}.a = {self.num()}"]
        if kind == 1:
            return [f"{self.place()}.a += {self.num()}"]
        if kind == 2:
            return [f"{self.place()}.b += {self.text()}"]
        if kind == 3:
            return [f"V c{k} = {self.rec()}", f"c{k}.a += 1", f"println(c{k})"]
        if kind == 4:
            return [f"println({self.rec()}, \" \", {self.num()}, \" \", {self.rec()})"]
        if kind == 5:
            return [f"take({self.rec()}, {self.num()}, {self.rec()})"]
        if kind == 6:
            return [f"xs.append({self.rec()})"]
        if kind == 7:
            return [f"xs.insert(0, {self.rec()})"]
        if kind == 8:
            return ["if xs.len() > 1:", f"    V p{k} = xs.pop()", f"    println(p{k})"]
        if kind == 9:
            return [f"xs.fill({self.rec()})"]
        if kind == 10:
            make = self.pick(["xs.copy()", "xs[0..<xs.len()]"])
            return [f"[]V y{k} = {make}", f"y{k}[0].a += 1", f"y{k}.reverse()", f"println(y{k})"]
        if kind == 11:
            return ["for e in xs:", f"    e.a += {self.pick(['1', 'n'])}", '    print(e.a, " ")', "println()"]
        if kind == 12:
            return ["for e, at in xs:", "    e.b += string(at)", "    if at == 0 && xs.len() < 6:",
                    "        xs.append(e)", "println(xs.len())"]
        if kind == 13:
            return ["for key, e in m:", "    e.a += 1", "    println(key, e)"]
        if kind == 14:
            return [f"m[\"{self.pick('kab')}\"] = {self.rec()}"]
        if kind == 15:
            return [f"[]V z{k} = [{self.rec()}, {self.rec()}]", f"println(z{k}, \" \", {self.num()}, \" \", z{k})"]
        if kind == 16:
            return [f"(int, int, int) t{k} = ({self.num()}, {self.num()}, {self.num()})", f"println(t{k})"]
        if kind == 17:
            return ["ws.append((v, []))" if self.r.random() < 0.5 else "ws.append(ws[j0])",
                    "ws[ws.len() - 1].items.append(n)", "println(ws)"]
        if kind == 18:
            return [f"W q{k} = ws[j0]", f"q{k}.at.a += 1", f"q{k}.items.append(9)",
                    f"println(q{k}, \" \", ws[j0])"]
        if kind == 19:
            return [f"V c{k} = {self.rec()}", f"void() f{k} = void():", f"    c{k}.a += {self.num()}",
                    f"    println(c{k})", f"println(c{k}, \" \", {self.num()}, \" \", c{k})", f"f{k}()", f"f{k}()",
                    f"println(c{k})"]
        if kind == 20:
            return [f"[]int() l{k} = []", "for e in xs:", f"    l{k}.append(int():", "        e.a += 1",
                    "        return e.a)", f"for f in l{k}:", '    print(f(), " ")', "println()"]
        return ['println(v, w, xs, " ", m, " ", s, " ", n)']

    def program(self):
        out = [HEAD]
        methods = self.r.randint(3, 6)
        for k in range(methods):
            out.append(f"void t{k}():\n")
            out.append("    int i0 = 0\n    int j0 = 0\n")
            for _ in range(self.r.randint(4, 10)):
                # An index is taken again: `h` shortens the array.
                out.append("    if xs.len() == 0:\n        xs.append(v)\n    i0 = 0\n")
                out += ["    " + line + "\n" for line in self.statement()]
            out.append('    println(v, w, xs, " ", ws, " ", m)\n    println(u, us, um, es)\n    println(box, am)\n\n')
        out.append("void main():\n")
        out += [f"    t{k}()\n" for k in range(methods)]
        return "".join(out)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    binary = os.environ.get("SLOW_BIN") or os.path.join(WORK, "slow")
    cases = os.path.join(WORK, "fuzz_values")
    shutil.rmtree(cases, ignore_errors=True)
    env = dict(os.environ, SLOW_BIN=binary, DADO_BUILD_DIR=WORK)
    failed = []
    for seed in range(first, first + count):
        d = os.path.join(cases, f"seed{seed}")
        os.makedirs(d)
        with open(os.path.join(d, "T.dados"), "w") as f:
            f.write(Gen(seed).program())
        shutil.copy(os.path.join(HERE, "tests", "records", "main.dado"), d)
        done = subprocess.run([os.path.join(HERE, "run.sh"), d], env=env, capture_output=True, text=True)
        print(done.stdout.strip()[:1500], flush=True)
        if done.returncode:
            failed.append(seed)
        else:
            shutil.rmtree(d)
    print(f"{count - len(failed)}/{count} seeds agree; failed: {failed}")
    sys.exit(1 if failed else 0)


main()
