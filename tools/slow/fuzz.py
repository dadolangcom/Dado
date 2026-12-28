#!/usr/bin/env python3
"""Random DadoScript classes inside slice 1, run on QuickJS and compiled, and held to one
output, error text and status (tools/slow/run.sh does the comparing).

    fuzz.py COUNT [SEED]     seeds SEED..SEED+COUNT-1
    fuzz.py --plant N COUNT  the same with fault N planted in the lowering: must fail
"""
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
ROOT = os.path.realpath(os.path.join(HERE, "..", ".."))
WORK = os.environ.get("DADO_BUILD_DIR") or os.path.join(ROOT, "build", "slow")

SCALARS = ["int", "float", "bool", "string"]
TEXTS = ['"a"', '""', '"x y"', '"héllo"', '"☃𝄞"', '"q\\"q"', '"b\\\\s"', '"two\\nlines"', '"%d"']
INTS = ["0", "1", "2", "3", "7", "100", "-1", "-5", "65536", "3037000500",
        "9007199254740993", "9223372036854775807", "-9223372036854775808"]
FLOATS = ["0.0", "1.5", "-2.25", "0.1", "100.0", "1e300", "1e-7", "123456.75"]

# Dado functions of the host's file, which the scripts call.
DADO = """int d_flip(int x):
    return x ~ 1

i32 d_narrow(i32 x):
    return x

f64 d_neg(f64 x):
    return -x

bool d_not(bool x):
    return !x

[]const char8 d_echo([]const char8 s):
    return s

ref []char8 d_upper([]const char8 s):
    ref []char8 out = #make([]char8, #len(s))
    for i in 0..<#len(s):
        char8 c = s[i]
        out[i] = c - 32 if c >= 'a' && c <= 'z' else c
    return out

int d_scramble([]int a):
    int n = 0
    for i in 0..<#len(a):
        n = n ~ a[i]
        a[i] = a[i] ~ 3
    return n

void d_words([][]const char8 a):
    for i in 0..<#len(a):
        a[i] = "nil" if #len(a[i]) == 0 else a[i]

!i32 d_check(i32 x):
    if (x & 7) == 5:
        fail 11
    return x
"""


class Cls:
    def __init__(self, name, parent):
        self.name = name
        self.parent = parent
        self.fields = []   # (name, type), own
        self.methods = []  # Method, own (new and overrides)
        self.arg = parent.arg if parent else False  # whether construction passes an int

    def chain(self):
        c = self
        while c:
            yield c
            c = c.parent

    def all_fields(self):
        return [f for c in reversed(list(self.chain())) for f in c.fields]

    def all_methods(self):
        seen = {}
        for c in self.chain():
            for m in c.methods:
                seen.setdefault(m.name, m)
        return list(seen.values())

    def isa(self, other):
        return other in self.chain()


class Method:
    def __init__(self, name, level, params, ret):
        self.name, self.level, self.params, self.ret = name, level, params, ret


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.classes = []
        self.n = 0

    def fresh(self, stem):
        self.n += 1
        return f"{stem}{self.n}"

    def pick(self, xs):
        return self.r.choice(xs)

    def chance(self, p):
        return self.r.random() < p

    # ── shapes ──────────────────────────────────────────────────────────

    def shapes(self):
        r = self.r
        level = 0
        for i in range(r.randint(2, 6)):
            parent = self.pick(self.classes) if self.classes and self.chance(0.55) else None
            c = Cls(f"K{i}", parent)
            if not parent:
                c.arg = self.chance(0.4)
            for _ in range(r.randint(1, 4)):
                t = self.pick(SCALARS)
                if self.classes and self.chance(0.3):
                    t = self.pick(self.classes)
                c.fields.append((self.fresh("f"), t))
            inherited = parent.all_methods() if parent else []
            for m in inherited:
                if self.chance(0.4):
                    c.methods.append(m)
            for _ in range(r.randint(1, 3)):
                level += 1
                params = [(self.fresh("p"), self.pick(SCALARS)) for _ in range(r.randint(0, 2))]
                ret = self.pick(SCALARS + ["void"])
                c.methods.append(Method(self.fresh("m"), level, params, ret))
            self.classes.append(c)

    # ── expressions ─────────────────────────────────────────────────────

    def places(self, env, t):
        """Names and paths of type `t`; a class type takes any subclass."""
        def fits(u):
            if isinstance(t, Cls):
                return isinstance(u, Cls) and u.isa(t)
            return u == t

        out = [n for n, u in env["vars"] if fits(u)]
        for n, u in env["vars"]:
            if isinstance(u, Cls):
                for f, v in u.all_fields():
                    if fits(v):
                        out.append(f"{n}.{f}")
        for f, v in env["cls"].all_fields():
            if fits(v):
                out.append(f)
        return out

    def receivers(self, env):
        out = [(None, env["cls"])]
        out += [(n, t) for n, t in env["vars"] if isinstance(t, Cls)]
        out += [(n, t) for n, t in env["cls"].all_fields() if isinstance(t, Cls)]
        return out

    def calls(self, env, ret):
        out = []
        for recv, t in self.receivers(env):
            for m in t.all_methods():
                if m.level > env["level"] and (ret is None or m.ret == ret):
                    out.append((recv, m))
        return out

    def call(self, env, ret, depth):
        choices = self.calls(env, ret)
        if not choices or env["calls"] <= 0:
            return None
        env["calls"] -= 1
        recv, m = self.pick(choices)
        args = ", ".join(self.expr(env, t, depth + 1) for _, t in m.params)
        return f"{recv + '.' if recv else ''}{m.name}({args})"

    def expr(self, env, t, depth=0):
        if isinstance(t, Cls):
            have = self.places(env, t)
            if have and self.chance(0.6):
                return self.pick(have)
            sub = self.pick([c for c in self.classes if c.isa(t) and c.index <= env["making"]] or [None])
            if sub is None:
                return self.pick(have or ["self"])
            return f"{sub.name}({self.expr(env, 'int', 2) if sub.arg else ''})"
        deep = depth >= 3
        if not deep and self.chance(0.07):
            return self.dado(env, t, depth)
        if not deep and self.chance(0.08):
            c = self.call(env, t, depth)
            if c:
                return c
        have = self.places(env, t)
        if deep or self.chance(0.4):
            if have and self.chance(0.75):
                return self.pick(have)
            if t == "int":
                return self.pick(INTS[:8] if self.chance(0.8) else INTS)
            if t == "float":
                return self.pick(FLOATS)
            if t == "bool":
                return self.pick(["true", "false"])
            return self.pick(TEXTS)
        d = depth + 1
        var = lambda u: self.pick(self.places(env, u) or [None])
        if t == "int":
            op = self.pick(["+", "-", "*", "/", "%", "&", "|", "~", "<<", ">>", "neg", "conv"])
            a = var("int")
            if a is None:
                return self.pick(INTS[:6])
            if op == "neg":
                return f"(-{a})"
            if op == "conv":
                x = var("float")
                return f"int({x})" if x else a
            if op in ("<<", ">>"):
                return f"({self.expr(env, 'int', d)} {op} {a})"
            if op in ("/", "%") and not self.chance(0.15):
                return f"({self.expr(env, 'int', d)} {op} ({a} | 1))"
            if op in ("/", "%"):
                return f"({self.expr(env, 'int', d)} {op} {a})"
            return f"({a} {op} {self.expr(env, 'int', d)})"
        if t == "float":
            a = var("float")
            if a is None or self.chance(0.2):
                x = var("int")
                return f"float({x})" if x else self.pick(FLOATS)
            return f"({a} {self.pick(['+', '-', '*', '/'])} {self.expr(env, 'float', d)})"
        if t == "bool":
            kind = self.pick(["int", "float", "string", "logic", "not", "obj"])
            if kind in ("int", "float"):
                a = var(kind)
                if a:
                    op = self.pick(["<", "<=", ">", ">=", "==", "!="])
                    return f"({a} {op} {self.expr(env, kind, d)})"
            if kind == "string":
                a = var("string")
                if a:
                    return f"({a} {self.pick(['==', '!='])} {self.expr(env, 'string', d)})"
            if kind == "obj":
                objs = [(n, u) for n, u in env["vars"] + env["cls"].all_fields() if isinstance(u, Cls)]
                if objs:
                    n, u = self.pick(objs)
                    types = dict(env["vars"] + env["cls"].all_fields())
                    same = [p for p in self.places(env, u) if types.get(p) is u] or [n]
                    return f"({n} {self.pick(['==', '!='])} {self.pick(same)})"
            a = var("bool")
            if a is None:
                return self.pick(["true", "false"])
            if kind == "not":
                return f"(!{a})"
            return f"({a} {self.pick(['&&', '||'])} {self.expr(env, 'bool', d)})"
        kind = self.pick(["cat", "int", "float", "bool"])
        if kind == "cat":
            a = var("string")
            if a:
                return f"({a} + {self.pick(TEXTS) if env['loop'] else self.expr(env, 'string', d)})"
            return self.pick(TEXTS)
        a = var(kind)
        return f"string({a})" if a else self.pick(TEXTS)

    def dado(self, env, t, depth):
        d = depth + 1
        a = self.expr(env, t, d)
        if t == "int":
            return f"{self.pick(['d_flip', 'd_narrow', 'd_flip', 'd_check'])}({a})"
        if t == "float":
            return f"d_neg({a})"
        if t == "bool":
            return f"d_not({a})"
        return f"{self.pick(['d_echo', 'd_upper'])}({a})"

    def order(self, env, pad):
        """Operands read before a later one changes what they read: `touch` writes every
        field of the class and its parents."""
        t = "touch()"
        fields = [(n, u) for n, u in env["cls"].all_fields() if u in ("int", "string")]
        if env["touching"] or not fields:
            return [f"{pad}pass"]
        n, u = self.pick(fields)
        ints = [f for f, v in env["cls"].all_fields() if v == "int"]
        i = self.pick(ints) if ints else t
        other = [(f, v) for f, v in env["cls"].all_fields() if isinstance(v, Cls)]
        name = self.fresh("o")
        shape = self.pick(["print", "array", "tuple", "call", "map", "cat", "store", "receiver"])
        if shape == "print":
            return [f"{pad}println({n}, {t}, {n}, {t})"]
        if shape == "array":
            return [f"{pad}[]int {name} = [{i}, {t}, {i}]", f"{pad}println({name})"]
        if shape == "tuple":
            return [f"{pad}(int, int, int) {name} = ({i}, {t}, {i})", f"{pad}println({name})"]
        if shape == "call":
            return [f"{pad}println(d_flip({i}) + {t}, \" \", {i} - {t}, \" \", d_scramble([{i}, {t}]))"]
        if shape == "map":
            return [f"{pad}{{string: int}} {name} = {{\"a\": {i}, \"b\": {t}}}", f"{pad}println({name})"]
        if shape == "cat" and u == "string":
            return [f"{pad}println({n} + string({t}) + {n})"]
        if shape == "store" and ints:
            return [f"{pad}[]int {name} = [0, 0]", f"{pad}{name}[{i} & 1] = {t}", f"{pad}println({name}, {i})",
                    f"{pad}{i} += {t}", f"{pad}println({i})"]
        if other:
            f, v = self.pick(other)
            mine = [g for g, w in v.all_fields() if w == "int"]
            if mine:
                return [f"{pad}println({f}.{self.pick(mine)}, {t}, {f}.{self.pick(mine)})"]
        return [f"{pad}println({i}, {t})"]

    def toucher(self, c):
        out = ["int touch():"]
        for f, t in c.all_fields():
            if t == "int":
                out.append(f"    {f} += 1")
            elif t == "string":
                out.append(f'    {f} = {f} + "."')
            elif t == "float":
                out.append(f"    {f} += 0.5")
            elif t == "bool":
                out.append(f"    {f} = !{f}")
            elif t.index < c.index:
                out.append(f"    {f} = {t.name}({'1' if t.arg else ''})")
        return out + ["    return 1"]

    # ── statements ──────────────────────────────────────────────────────

    def failure(self, env):
        k = self.pick(["text", "code", "error", "assert", "bare"])
        if k == "text":
            text = self.expr(env, "string", 1)
            return f"fail {text[1:-1] if text.startswith('(') else text}"
        if k == "code":
            return f"fail {self.pick(['3', '-7', '256', '70000'])}"
        if k == "error":
            code = self.pick(["", ", 9", ", -2", ", 0", ", 5000000000"])
            return f"fail Error({self.expr(env, 'string', 1)}{code})"
        cond = self.expr(env, "bool", 1)
        if cond.startswith("("):
            cond = cond[1:-1]  # `assert (a), b` parses as a call of `assert`
        if k == "assert":
            return f"assert {cond}, {self.expr(env, 'string', 2)}"
        return f"assert {cond}"

    def stmt(self, env, pad, depth):
        kind = self.pick(["local", "assign", "assign", "compound", "print", "if", "for", "call", "call",
                          "fail", "store", "cycle", "dado", "order", "order"])
        if kind == "order":
            return self.order(env, pad)
        if kind == "dado":
            name = self.fresh("a")
            t = self.pick(["int", "string"])
            items = ", ".join(self.expr(env, t, 2) for _ in range(self.r.randint(1, 4)))
            out = [f"{pad}[]{t} {name} = [{items}]"]
            if t == "int":
                return out + [f"{pad}println(d_scramble({name}), \" \", {name})"]
            return out + [f"{pad}d_words({name})", f"{pad}println({name})"]
        if kind == "local":
            t = self.pick(SCALARS + ([self.pick(self.usable(env))] if self.usable(env) else []))
            name = self.fresh("v")
            value = self.expr(env, t)
            env["vars"].append((name, t))
            tn = t.name if isinstance(t, Cls) else t
            out = [f"{pad}{tn} {name} = {value}"]
            shown = self.shown(name, t)
            return out + [f"{pad}println({shown})"]
        if kind == "assign":
            targets = [(n, t) for n, t in env["vars"] + env["cls"].all_fields() if n not in env["fixed"]]
            if targets:
                n, t = self.pick(targets)
                if env["loop"] and t == "string":
                    return [f"{pad}{n} = {self.pick(TEXTS)}"]
                v = self.expr(env, t)
                if v == n:
                    return []
                return [f"{pad}{n} = {v}"]
        if kind == "compound":
            targets = [(n, t) for n, t in env["vars"] + env["cls"].all_fields()
                       if n not in env["fixed"] and t in ("int", "float")]
            if targets:
                n, t = self.pick(targets)
                ops = ["+=", "-=", "*=", "/="] + (["%="] if t == "int" else [])
                op = self.pick(ops)
                rhs = self.expr(env, t, 1)
                if op in ("/=", "%=") and t == "int" and not self.chance(0.15):
                    d = self.pick(self.places(env, "int") or [None])
                    rhs = f"({d} | 1)" if d else "3"
                if op in ("/=", "%=") and rhs == "0":
                    rhs = "2"
                return [f"{pad}{n} {op} {rhs}"]
        if kind == "print":
            args = [self.expr(env, self.pick(SCALARS), 1) for _ in range(self.r.randint(1, 3))]
            return [f"{pad}{self.pick(['print', 'println'])}({', '.join(args)})"]
        if kind == "if" and depth < 2:
            out = [f"{pad}if {self.expr(env, 'bool')}:"] + self.block(env, pad + "    ", depth + 1)
            if self.chance(0.4):
                out += [f"{pad}else:"] + self.block(env, pad + "    ", depth + 1)
            return out
        if kind == "for" and depth < 2:
            i = self.fresh("i")
            saved = list(env["vars"])
            env["vars"].append((i, "int"))
            env["fixed"].add(i)
            was, env["loop"] = env["loop"], True
            calls, env["calls"] = env["calls"], min(env["calls"], 1)
            body = [f"{pad}    print({i})"] + self.block(env, pad + "    ", depth + 1)
            if self.chance(0.25):
                body += [f"{pad}    if {i} == 2:", f"{pad}        {self.pick(['break', 'continue'])}"]
            env["loop"], env["calls"], env["vars"] = was, calls - 1, saved
            return [f"{pad}for {i} in 0..<{self.r.randint(1, 4)}:"] + body
        if kind == "call":
            c = self.call(env, None, 1)
            if c:
                m = next(m for _, m in self.calls_of(env) if f"{m.name}(" in c)
                return [f"{pad}{c}" if m.ret == "void" else f"{pad}println({c})"]
        if kind == "fail" and self.chance(0.6):
            f = self.failure(env)
            if f.startswith("assert"):
                return [f"{pad}{f}"]
            return [f"{pad}if {self.expr(env, 'bool')}:", f"{pad}    {f}"]
        if kind == "store":
            objs = [(n, t) for n, t in env["vars"] + env["cls"].all_fields() if isinstance(t, Cls)]
            if objs:
                n, t = self.pick(objs)
                f, ft = self.pick(t.all_fields())
                if isinstance(ft, Cls) and ft.index > env["making"]:
                    return []
                v = self.pick(TEXTS) if env["loop"] and ft == "string" else self.expr(env, ft, 1)
                if v == f"{n}.{f}":
                    return []
                return [f"{pad}{n}.{f} = {v}"]
        if kind == "cycle":
            # `a.x.y = a`, where `y` can hold `a`: a cycle the collector must free.
            holders = [(n, t) for n, t in env["vars"] if isinstance(t, Cls)] + [("self", env["cls"])]
            found = []
            for n, t in holders:
                for f, ft in t.all_fields():
                    if isinstance(ft, Cls):
                        for g, gt in ft.all_fields():
                            if isinstance(gt, Cls) and t.isa(gt):
                                found.append(f"{pad}{f if n == 'self' else n + '.' + f}.{g} = {n}")
            if found:
                return [self.pick(found)]
        return [f"{pad}println({self.expr(env, self.pick(SCALARS), 1)})"]

    def calls_of(self, env):
        return [(recv, m) for recv, t in self.receivers(env) for m in t.all_methods()]

    def usable(self, env):
        return [c for c in self.classes if c.index <= env["making"]]

    def shown(self, name, t):
        if not isinstance(t, Cls):
            return name
        f = [f for f, u in t.all_fields() if not isinstance(u, Cls)]
        return f"{name}.{self.pick(f)}" if f else f"{name} == {name}"

    def block(self, env, pad, depth):
        saved = list(env["vars"])
        out = []
        for _ in range(self.r.randint(1, 3 if depth else 6)):
            out += self.stmt(env, pad, depth)
        env["vars"] = saved
        return out or [f"{pad}pass"]

    # ── classes ─────────────────────────────────────────────────────────

    def env(self, c, level, params):
        return {"cls": c, "level": level, "vars": list(params), "fixed": set(), "loop": False,
                "calls": 3, "making": c.index - 1, "touching": False}

    def method(self, c, m, override):
        ps = ", ".join(f"{t} {n}" for n, t in m.params)
        out = [f"{m.ret} {m.name}({ps}):"]
        env = self.env(c, m.level, m.params)
        for n, _ in m.params:
            out.append(f"    println({n})")
        out += self.block(env, "    ", 0)
        if override and self.chance(0.5):
            args = ", ".join(self.expr(env, t, 2) for _, t in m.params)
            call = f"super.{m.name}({args})"
            out.append(f"    {call}" if m.ret == "void" else f"    println({call})")
        if m.ret != "void":
            out.append(f"    return {self.expr(env, m.ret)}")
        return out

    def source(self, c):
        head = f"class {c.name}" + (f" extends {c.parent.name}" if c.parent else "")
        out = [head, ""]
        for f, t in c.fields:
            if isinstance(t, Cls):
                out.append(f"{t.name} {f} = {t.name}({self.pick(INTS[:6]) if t.arg else ''})")
            elif t == "int":
                out.append(f"int {f} = {self.pick(INTS)}")
            elif t == "float":
                out.append(f"float {f} = {self.pick(FLOATS)}")
            elif t == "bool":
                out.append(f"bool {f} = {self.pick(['true', 'false'])}")
            else:
                out.append(f"string {f} = {self.pick(TEXTS)}")
        needs = c.arg and not c.parent
        if needs or self.chance(0.45):
            out.append("")
            k = self.fresh("k")
            out.append(f"void init({'int ' + k if c.arg else ''}):")
            env = self.env(c, 10**9, [(k, "int")] if c.arg else [])
            env["touching"] = True
            if c.arg:
                out.append(f"    println({k})")
                if c.parent:
                    out.insert(len(out) - 1, f"    super({k} + 1)")
            elif c.parent and self.chance(0.4):
                out.append("    super()")
            if self.chance(0.12):
                out.append(f"    if {self.expr(env, 'bool', 2)}:")
                out.append(f"        {self.failure(env)}")
            out += self.block(env, "    ", 1)
        out.append("")
        out += self.toucher(c)
        overrides = {m.name for m in c.parent.all_methods()} if c.parent else set()
        for m in c.methods:
            out.append("")
            out += self.method(c, m, m.name in overrides)
        return "\n".join(out) + "\n"

    def host(self):
        out = ["// Written by tools/slow/fuzz.py.", "@ownership(full)", "package main", "",
               'import "core:fmt"', "", DADO]
        mains = []
        for c in self.classes:
            arg = str(self.r.randint(-3, 5))
            new = f"#script_new(vm, {c.name}{', ' + arg if c.arg else ''})"
            out += [f"void use_{c.name}(VM vm):",
                    f"    try {c.name} o = {new} else code:",
                    '        fmt.println("new ", code, " ", #script_error())',
                    "        return",
                    "    defer #delete(o)"]
            for i, m in enumerate(c.all_methods()):
                args = []
                for _, t in m.params:
                    args.append({"int": lambda: str(self.r.randint(-9, 99)),
                                 "float": lambda: self.pick(["0.5", "-3.0", "1e9"]),
                                 "bool": lambda: self.pick(["true", "false"]),
                                 "string": lambda: self.pick(['"h"', '""', '"☃"'])}[t]())
                out.append(f"    call_{c.name}_{i}(o)")
                call = f"o.{m.name}({', '.join(args)})"
                if m.ret == "void":
                    mains += [f"void call_{c.name}_{i}({c.name} o):",
                              f"    try {call} else code:",
                              '        fmt.println("threw ", code, " ", #script_error())', ""]
                    continue
                hold = "ref []char8" if m.ret == "string" else m.ret
                mains += [f"void call_{c.name}_{i}({c.name} o):",
                          f"    try {hold} r = {call} else code:",
                          '        fmt.println("threw ", code, " ", #script_error())',
                          "        return",
                          '    fmt.println("got ", r)']
                if m.ret == "string":
                    mains.append("    #delete(r)")
                mains.append("")
            out.append("")
        out += mains
        out += ["i32 main():", "    try VM vm = #script_vm() else:", "        return 1", "    defer #delete(vm)"]
        out += [f"    use_{c.name}(vm)" for c in self.classes]
        out.append("    return 0")
        return "\n".join(out) + "\n"

    def write(self, d):
        self.shapes()
        for i, c in enumerate(self.classes):
            c.index = i
        os.makedirs(d)
        for c in self.classes:
            open(os.path.join(d, f"{c.name}.dados"), "w").write(self.source(c))
        open(os.path.join(d, "main.dado"), "w").write(self.host())


# Fault N: a file of the lowering, the text to change and what to change it to.
PLANTS = {
    1: ("calls.dado", "else if one && #len(impls) > 0:", "else if (one || #len(impls) > 0) && #len(impls) > 0:"),
    2: ("host.dado", "else if name == w^.fns[release].name: to = vl",
        "else if name == w^.fns[release].name && i % 3 != 0: to = vl"),
    3: ("objects.dado", "call_script(lw, b, u32(im), base + n, all[:], marks[:])",
        "call_script(lw, b, u32(im), base, all[:], marks[:])"),
}


def driver(plant):
    """Builds the lowering's driver; a planted fault is written into the source for that one
    build and taken out again."""
    out = os.path.join(WORK, f"slow-fault{plant}" if plant else "slow")
    env = dict(os.environ, DADO_BUILD_DIR=os.path.join(WORK, "driver"))
    path, text = None, None
    if plant:
        name, old, new = PLANTS[plant]
        path = os.path.join(ROOT, "collections", "language", "scriptlow", name)
        text = open(path).read()
        assert old in text, f"fault {plant} no longer applies"
    try:
        if plant:
            open(path, "w").write(text.replace(old, new))
        done = subprocess.run([os.path.join(ROOT, "dado"), "build", HERE, "-o", out], env=env,
                              capture_output=True, text=True)
    finally:
        if plant:
            open(path, "w").write(text)
    if done.returncode:
        sys.exit(done.stdout + done.stderr)
    return out


def main():
    args = sys.argv[1:]
    plant = 0
    if args and args[0] == "--plant":
        plant = int(args[1])
        args = args[2:]
    count = int(args[0]) if args else 20
    first = int(args[1]) if len(args) > 1 else 1
    binary = driver(plant)
    cases = os.path.join(WORK, f"fuzz{plant or ''}")
    shutil.rmtree(cases, ignore_errors=True)
    env = dict(os.environ, SLOW_BIN=binary, DADO_BUILD_DIR=WORK)
    failed = []
    for seed in range(first, first + count):
        d = os.path.join(cases, f"seed{seed}")
        Gen(seed).write(d)
        done = subprocess.run([os.path.join(HERE, "run.sh"), d], env=env, capture_output=True, text=True)
        if done.returncode:
            failed.append(seed)
            print(done.stdout.strip()[:1500], flush=True)
        else:
            if os.environ.get("VERBOSE"):
                print(done.stdout.strip(), flush=True)
            shutil.rmtree(d)
    print(f"{count - len(failed)}/{count} seeds agree; failed: {failed}")
    sys.exit(1 if failed else 0)


main()
