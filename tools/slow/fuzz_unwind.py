#!/usr/bin/env python3
"""Random `try`, `defer`, `defer fail` and `fail` in one class, run on QuickJS and compiled and
held to one output, error text and status (tools/slow/run.sh does the comparing). `log` is cut
where it is shown, so that the output stays in step with the program.

    fuzz_unwind.py COUNT [SEED]     seeds SEED..SEED+COUNT-1
"""
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
ROOT = os.path.realpath(os.path.join(HERE, "..", ".."))
WORK = os.environ.get("DADO_BUILD_DIR") or os.path.join(ROOT, "build", "slow")
METHODS = 24
TESTS = 30


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.n = 0

    def name(self):
        self.n += 1
        return f"v{self.n}"

    def cond(self):
        r = self.r
        return f"x % {r.randint(2, 5)} == {r.randint(0, 1)}"

    def failure(self):
        r = self.r
        t = f"t{self.name()}"
        return r.choice([
            f'fail "{t} " + string(x)',
            f"fail {r.choice([1, 3, 16, -2, 2000000000])}",
            f'fail Error("{t}", {r.choice([0, 7, 9])})',
            f'fail Error("{t}")',
            f'assert x % 3 != {r.randint(0, 2)}, "{t}"',
            f"assert x % 2 == {r.randint(0, 1)}",
            "x = x / (x % 2)",
        ])

    def call(self, k):
        r = self.r
        if k + 1 >= METHODS:
            return None
        j = r.randint(k + 1, min(METHODS - 1, k + 4))
        return f"m{j}(x + {r.randint(0, 3)})"

    def stmt(self, k, depth, ind, loop, leaving):
        """Lines of one statement; `leaving` false inside a cleanup."""
        r = self.r
        pad = "    " * ind
        inner = lambda lp=loop, lv=leaving: self.block(k, depth - 1, ind + 1, lp, lv)
        kinds = ["log", "log", "add", "fail", "show"]
        if self.call(k):
            kinds += ["call", "try", "trylog", "retry", "bare"]
        if depth > 0:
            kinds += ["if", "defer", "defer", "deferfail", "for", "if"]
        if loop and leaving:
            kinds += ["jump", "jump"]
        if leaving:
            kinds += ["ret"]
        kind = r.choice(kinds)
        t = self.name()
        if kind == "log":
            return [f'{pad}log += "{t} "']
        if kind == "add":
            return [f"{pad}x = x + {r.randint(1, 3)}"]
        if kind == "show":
            return [f'{pad}println("{t} ", x, " ", log)', f'{pad}log = ""']
        if kind == "fail":
            return [f"{pad}if {self.cond()}:", f"{pad}    {self.failure()}"]
        if kind == "call":
            return [f"{pad}x = {self.call(k)}"]
        if kind == "bare":
            return [f"{pad}try x = {self.call(k)}"]
        if kind == "try":
            e = f"e{t}"
            out = [f"{pad}try x = {self.call(k)} else {e}:"]
            out.append(f'{pad}    log += "{t} " + string({e}.code) + " " + {e}.message + " "')
            out.append(f'{pad}    println({e}, " @ ", {e}.location, " ", {e}.location.line, " ", {e}.location.column, " ", {e}.location.function, " ", {e}.trace)')
            if depth > 0:
                out += inner()
            if leaving and r.random() < 0.25:
                out.append(f"{pad}    fail {e}")
            return out
        if kind == "trylog":
            return [f"{pad}try {self.call(k)} else:", f'{pad}    log += "{t} "']
        if kind == "retry":
            e = f"e{t}"
            if not leaving:
                return [f"{pad}try {self.call(k)} else {e}: log += {e}.message"]
            return [f"{pad}try {self.call(k)} else {e}:", f'{pad}    println("{t} ", {e})', f"{pad}    fail {e}"]
        if kind == "if":
            out = [f"{pad}if {self.cond()}:"] + inner()
            if r.random() < 0.5:
                out += [f"{pad}else:"] + inner()
            return out
        if kind in ("defer", "deferfail"):
            if kind == "deferfail":
                what = r.choice([f'log += "{t} " + string(x) + " "', f'println("{t} ", x)', f"x = x + {r.randint(1, 3)}"])
                return [f"{pad}defer fail {what}"]
            head = "defer"
            body = self.block(k, depth - 1, ind + 1, False, False)
            return [f"{pad}{head}:"] + [f'{pad}    log += "{t} "'] + body
        if kind == "for":
            i = f"i{t}"
            out = [f"{pad}for {i} in 0..<{r.randint(1, 3)}:", f'{pad}    log += "{t}." + string({i}) + " "']
            return out + self.block(k, depth - 1, ind + 1, True, leaving)
        if kind == "jump":
            return [f"{pad}if {self.cond()}:", f"{pad}    {r.choice(['break', 'continue'])}"]
        return [f"{pad}if {self.cond()}:", f"{pad}    return x + {r.randint(0, 9)}"]

    def block(self, k, depth, ind, loop, leaving):
        out = []
        for _ in range(self.r.randint(1, 4 if depth > 1 else 2)):
            out += self.stmt(k, depth, ind, loop, leaving)
        return out

    def write(self, d):
        os.makedirs(d, exist_ok=True)
        src = ["class C", "", "string log = \"\"", ""]
        for k in range(METHODS):
            src.append(f"int m{k}(int x):")
            src += self.block(k, 3, 1, False, True)
            src += ["    return x", ""]
        src.append("void main():")
        for t in range(TESTS):
            k = self.r.randint(0, METHODS // 2)
            src.append(f"    log = \"\"")
            src.append(f"    int r{t} = -1")
            src.append(f"    try r{t} = m{k}({t}) else e{t}:")
            src.append(f'        println(e{t}, " | ", e{t}.location, " | ", e{t}.location.function, " | ", e{t}.trace)')
            src.append(f'    println({t}, ": ", r{t}, " ", log)')
        src += ["", "void last():"]
        for t in range(TESTS):
            src.append('    log = ""')
            src.append(f"    int q{t} = m{self.r.randint(0, METHODS - 1)}({t})")
            src.append(f"    println(q{t})")
        with open(os.path.join(d, "C.dados"), "w") as f:
            f.write("\n".join(src) + "\n")
        shutil.copy(os.path.join(HERE, "tests", "unwind", "main.dado"), d)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    binary = os.path.join(WORK, "slow")
    cases = os.path.join(WORK, "fuzz_unwind")
    shutil.rmtree(cases, ignore_errors=True)
    # A cleanup is compiled again at every way out, so these files are large: unoptimized, the
    # sanitized C build takes a tenth of the time, and it checks the same things.
    env = dict(os.environ, SLOW_BIN=binary, DADO_BUILD_DIR=WORK, SLOW_OPT="-O0")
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
