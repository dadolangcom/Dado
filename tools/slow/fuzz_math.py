#!/usr/bin/env python3
"""Script math: the 29 globals on edge and random values, QuickJS and compiled held to one output.
    tools/slow/fuzz_math.py [COUNT [FIRST_SEED]]      (builds nothing: run.sh does)
--write DIR writes seed 0's program to DIR and runs nothing."""
import math
import os
import random
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
WORK = os.environ.get("DADO_BUILD_DIR") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "build/slow")
ONE = "sin cos tan asin acos atan sinh cosh tanh asinh acosh atanh sqrt cbrt exp exp2 log log2 log10 floor ceil round trunc abs".split()
TWO = "atan2 pow min max".split()
# Not 710.0: exp2 of it meets `quickjs_digit` below, and the committed case has no skip.
EDGES = ["0.0", "-0.0", "1.0", "-1.0", "0.5", "-0.5", "1.5", "-1.5", "2.5", "-2.5", "0.49999999999999994",
         "-0.49999999999999994", "4503599627370495.5", "-4503599627370495.5", "4503599627370497.0",
         "9007199254740993.0", "1e300", "-1e300", "1.7976931348623157e308", "5e-324", "-5e-324",
         "2.2250738585072014e-308", "1024.0", "-1075.0", "2.0", "3.0", "-3.0", "710.5", "-746.0",
         "inf", "-inf", "nan"]


def value(r):
    k = r.randrange(5)
    if k == 0:
        return r.choice(EDGES)
    if k == 1:
        return repr(r.randrange(-40, 40) / 2.0)
    if k == 2:
        return repr(r.uniform(-4.0, 4.0))
    if k == 3:
        return repr(r.uniform(-800.0, 800.0))
    while True:
        x = struct.unpack("<d", struct.pack("<Q", r.getrandbits(64)))[0]
        if x == x and abs(x) != float("inf"):
            return repr(x)


def program(seed):
    r = random.Random(seed)
    n = 160
    xs = EDGES[:] if seed % 4 == 0 else []
    xs += [value(r) for _ in range(n - len(xs))]
    ys = [value(r) for _ in range(n)]
    zs = [value(r) for _ in range(n)]

    def lit(v):
        return {"inf": "big * big", "-inf": "-(big * big)", "nan": "big * big - big * big"}.get(v, v)

    src = ["class T", "",
           "// A zero's sign shows in what it divides.",
           "string s(float v):",
           '    if v == 0.0: return "0/" + string(1.0 / v)',
           "    return string(v)", "",
           "void main():",
           "    float big = 1e300"]
    for name, vs in (("xs", xs), ("ys", ys), ("zs", zs)):
        src.append(f"    []float {name} = [{', '.join(lit(v) for v in vs)}]")
    src.append(f"    for i in 0..<{n}:")
    src.append("        float x = xs[i]")
    src.append("        float y = ys[i]")
    src.append("        float z = zs[i]")
    for f in ONE:
        src.append(f'        println("{f} ", i, " ", s({f}(x)), " ", s({f}(y)))')
    for f in TWO:
        src.append(f'        println("{f} ", i, " ", s({f}(x, y)), " ", s({f}(y, x)), " ", s({f}(x, x)), " ", s({f}(x, -x)))')
    src.append('        println("fma ", i, " ", s(fma(x, y, z)), " ", s(fma(y, z, x)), " ", s(fma(x, y, -(x * y))))')
    ints = ["0", "1", "-1", "7", "-7", "3", "-3", "9007199254740993", "-9007199254740993",
            "9223372036854775807", "low"]
    src.append("    int low = -9223372036854775807 - 1")
    src.append(f"    []int ns = [{', '.join(ints)}]")
    src.append("    for a in ns:")
    src.append("        for b in ns:")
    src.append('            println("int ", a, " ", b, " ", abs(a), " ", min(a, b), " ", max(a, b))')
    src.append('            if b != 0: println("mod ", a % b)')
    return "\n".join(src) + "\n"


# Rule 17 (difference 4): QuickJS prints some powers of two with a digit more than needed.
def quickjs_digit(q, c):
    try:
        x, y = float(q), float(c)
    except ValueError:
        return False
    digits = [len(t.lstrip("-").split("e")[0].replace(".", "").strip("0")) for t in (q, c)]
    return x == y and abs(math.frexp(x)[0]) == 0.5 and digits[0] == digits[1] + 1


# Whether a failed case in `d` differs only as rule 17 allows; its errors and live count hold.
def only_rule_17(d):
    def read(name):
        with open(os.path.join(d, name)) as f:
            return f.read()
    try:
        ref, got = read("ref.out").split("\n"), read("got.out").split("\n")
        raw = read("got.raw").split("\n")
        errs = read("ref.err") == read("got.err")
    except OSError:
        return False
    live = [x for x in raw if x.startswith("slow: live=")]
    if not errs or not live or any(x != "slow: live=0" for x in live) or len(ref) != len(got):
        return False
    for a, b in zip(ref, got):
        u, v = a.split(" "), b.split(" ")
        if len(u) != len(v) or any(p != q and not quickjs_digit(p, q) for p, q in zip(u, v)):
            return False
    return True


def write(seed, d):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    with open(os.path.join(d, "T.dados"), "w") as f:
        f.write(program(seed))
    shutil.copy(os.path.join(HERE, "tests", "any", "main.dado"), d)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--write":
        write(0, sys.argv[2])
        return
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    env = dict(os.environ, SLOW_BIN=os.path.join(WORK, "slow"), DADO_BUILD_DIR=WORK)
    failed = []
    for seed in range(first, first + count):
        d = os.path.join(WORK, "fuzz_math", f"seed{seed}")
        write(seed, d)
        done = subprocess.run([os.path.join(HERE, "run.sh"), d], env=env, capture_output=True, text=True)
        case = os.path.join(WORK, "case", f"seed{seed}")
        if done.returncode and done.stdout.startswith(f"FAIL seed{seed}: output") and only_rule_17(case):
            print(f"ok seed{seed}  but for rule 17", flush=True)
            shutil.rmtree(d)
            continue
        print(done.stdout.strip()[:1500], flush=True)
        if done.returncode:
            failed.append(seed)
        else:
            shutil.rmtree(d)
    print(f"{count - len(failed)}/{count} seeds agree; failed: {failed}")
    sys.exit(1 if failed else 0)


main()
