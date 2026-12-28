#!/usr/bin/env python3
"""Random `async` DadoScript, run on QuickJS and compiled, and held to one order of output,
error text and status (tools/slow/run.sh does the comparing).

    fuzz_async.py COUNT [SEED]     seeds SEED..SEED+COUNT-1; $DADO_BUILD_DIR/slow is the driver
"""
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
ROOT = os.path.realpath(os.path.join(HERE, "..", ".."))
WORK = os.environ.get("DADO_BUILD_DIR") or os.path.join(ROOT, "build", "slow")

HOST = """@ownership(full)
package main

import "core:fmt"

i32 main():
    try VM vm = #script_vm() else:
        return 1
    defer #delete(vm)
    try A a = #script_new(vm, A) else _:
        return 1
    defer #delete(a)
"""


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.n = self.r.randint(3, 6)
        self.names = 0

    def fresh(self, p):
        self.names += 1
        return f"{p}{self.names}"

    # A scope is (ints, pending, strings, lists, boxes, funs).
    def body(self, fi, depth, scope, loop, pad):
        out = []
        r = self.r
        ints, pend, texts, lists, boxes, funs = [list(x) for x in scope]
        for _ in range(r.randint(1, 5 if depth < 2 else 2)):
            val = r.choice(ints) if ints else "n"
            later = fi + 1 < self.n
            callee = f"f{r.randrange(fi + 1, self.n)}" if later else "leaf"
            k = r.randrange(16)
            if k == 0:
                tag = self.fresh("p")
                extra = r.choice(ints + texts) if ints + texts else "n"
                out.append(f'println("{fi} {tag} ", {val}, " ", {extra})')
            elif k == 1:
                v = self.fresh("v")
                out.append(f"await int {v} = {callee}(({val} + {r.randint(0, 5)}) % 97)")
                ints.append(v)
            elif k == 2:
                p = self.fresh("q")
                out.append(f"async int {p} = {callee}({val})")
                pend.append(p)
            elif k == 3 and pend:
                v = self.fresh("v")
                out.append(f"await int {v} = {r.choice(pend)}")
                ints.append(v)
            elif k == 4:
                v, e = self.fresh("v"), self.fresh("e")
                what = r.choice(pend) if pend and r.random() < 0.5 else f"{callee}({val})"
                out.append(f"try await int {v} = {what} else {e}:")
                out.append(f'    println("{fi} caught ", {e})')
                if r.random() < 0.4:
                    out.append(f"    for at in {e}.trace:")
                    out.append("        println(at)")
                out.append("    return 1")
                ints.append(v)
            elif k == 5 and depth < 3:
                out.append(f"if {val} % {r.randint(2, 3)} == 0:")
                out += self.body(fi, depth + 1, (ints, pend, texts, lists, boxes, funs), loop, "    ")
                if r.random() < 0.5:
                    out.append("else:")
                    out += self.body(fi, depth + 1, (ints, pend, texts, lists, boxes, funs), loop, "    ")
            elif k == 6 and depth < 2:
                i = self.fresh("i")
                kind = r.randrange(3)
                head = f"for {i} in 0..<{r.randint(1, 3)}:"
                if kind == 1 and lists:
                    head = f"for {i} in {r.choice(lists)}.copy():"
                out.append(head)
                out += self.body(fi, depth + 1, (ints + [i], pend, texts, lists, boxes, funs), True, "    ")
            elif k == 7:
                tag = self.fresh("d")
                word = "defer fail" if r.random() < 0.3 else "defer"
                out.append(f'{word} println("{fi} {tag} ", {val})')
            elif k == 8 and r.random() < 0.5:
                out.append(f"if {val} % {r.randint(3, 7)} == 1:")
                how = r.choice([f'fail "f{fi} " + string({val})', f"fail {r.randint(1, 9)}",
                                f'assert false, "a{fi}"'])
                out.append("    " + how)
            elif k == 9 and loop:
                out.append(f"if {val} % 2 == 0:")
                out.append("    " + r.choice(["break", "continue"]))
            elif k == 10:
                s = self.fresh("s")
                base = r.choice(texts) if texts else f'"t{fi}"'
                out.append(f"string {s} = {base} + string({val})")
                texts.append(s)
            elif k == 11:
                if lists and r.random() < 0.7:
                    out.append(f"{r.choice(lists)}.append({val})")
                else:
                    x = self.fresh("l")
                    out.append(f"[]int {x} = [{val}]")
                    lists.append(x)
            elif k == 12:
                if boxes and r.random() < 0.7:
                    b = r.choice(boxes)
                    v = self.fresh("v")
                    out.append(f"await int {v} = {b}.bump({val})")
                    ints.append(v)
                else:
                    b = self.fresh("b")
                    out.append(f"Box {b} = Box()")
                    boxes.append(b)
            elif k == 13:
                if funs and r.random() < 0.6:
                    v = self.fresh("v")
                    out.append(f"await int {v} = {r.choice(funs)}({val})")
                    ints.append(v)
                else:
                    g, x, c, w = (self.fresh(p) for p in "gxcw")
                    out.append(f"int {c} = {val}")
                    out.append(f"async int(int) {g} = async int(int {x}):")
                    out.append(f"    await int {w} = {callee}({x} % 11)")
                    out.append(f"    {c} += 1")
                    out.append(f"    return ({w} + {c}) % 89")
                    funs.append(g)
                    ints.append(c)
            elif k == 14:
                out.append(f"kept.append({callee}({val}))")
            elif k == 15 and r.random() < 0.3:
                out.append(f"return ({val} + 1) % 97")
                break
        if not out:
            out.append(f'println("{fi} -")')
        return [pad + line for line in out]

    def write(self, d):
        src = ["class A", "", "class Box:", "    int total = 0", "",
               "    async int bump(int v):", "        await int w = self.same(v)",
               "        total = (total + w) % 101", "        return total", "",
               "    async int same(int v):", "        return v", "",
               "[]async int kept = []", "", "async int leaf(int v):",
               '    println("leaf ", v)', "    return (v + 1) % 97", ""]
        for fi in range(self.n):
            src.append(f"async int f{fi}(int n):")
            src += self.body(fi, 0, ([], [], [], [], [], []), False, "    ")
            src.append(f"    return (n + {fi}) % 97")
            src.append("")
        host = HOST
        for h in range(self.r.randint(1, 3)):
            src.append(f"void start{h}():")
            for _ in range(self.r.randint(1, 3)):
                src.append(f"    kept.append(f0({self.r.randint(0, 40)}))")
            if self.r.random() < 0.2:
                src.append(f"    fail {h + 1}")
            src.append(f'    println("started {h}")')
            src.append("")
            host += f"    try a.start{h}() else code:\n"
            host += f'        fmt.println("code ", code, " ", #script_error())\n'
            host += f'    fmt.println("host {h}")\n'
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "A.dados"), "w") as f:
            f.write("\n".join(src))
        with open(os.path.join(d, "main.dado"), "w") as f:
            f.write(host + "    return 0\n")


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    cases = os.path.join(WORK, "fuzz_async")
    shutil.rmtree(cases, ignore_errors=True)
    env = dict(os.environ, SLOW_BIN=os.path.join(WORK, "slow"), DADO_BUILD_DIR=WORK)
    failed = []
    for seed in range(first, first + count):
        d = os.path.join(cases, f"seed{seed}")
        Gen(seed).write(d)
        done = subprocess.run([os.path.join(HERE, "run.sh"), d], env=env, capture_output=True, text=True)
        if done.returncode:
            failed.append(seed)
            print(done.stdout.strip()[:1500], flush=True)
        else:
            print(done.stdout.strip(), flush=True)
            shutil.rmtree(d)
    print(f"{count - len(failed)}/{count} seeds agree; failed: {failed}")
    sys.exit(1 if failed else 0)


main()
