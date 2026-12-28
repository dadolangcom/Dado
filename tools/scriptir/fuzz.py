#!/usr/bin/env python3
"""Random programs for the counting and async passes, each with a JavaScript twin.

    tools/scriptir/run.sh first             # builds the driver
    python3 tools/scriptir/fuzz.py FIRST COUNT [naive]

A program passes when ASan and UBSan are silent, its live count is 0 after the whole run and
after its tasks are dropped at several points, and its output is node's. Object graphs are
kept acyclic (a link goes to an older object), as counting alone collects no cycle."""
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORK = os.environ.get("DADO_BUILD_DIR", os.path.join(ROOT, "build", "scriptir"))


class Fn:
    def __init__(self, name, kind):
        self.name = name
        self.kind = kind  # "plain", "fails" or "task"


class Gen:
    """Writes Dado (self.d) and JavaScript (self.j) side by side."""

    def __init__(self, seed):
        self.r = random.Random(seed)
        self.d, self.j = [], []
        self.fns = []
        self.n = 0

    def line(self, depth, d, j=None):
        if d is not None:
            self.d.append("    " * depth + d)
        if j is not None:
            self.j.append("    " * depth + j)

    def fresh(self, stem):
        self.n += 1
        return "%s%d" % (stem, self.n)

    def var(self, scope):
        return self.r.choice(scope["rc"])

    def two(self, scope):
        a = self.var(scope)
        others = [v for v in scope["rc"] if v != a]
        return a, self.r.choice(others) if others else a

    def cond(self, scope):
        x = self.var(scope)
        k = self.r.randrange(2, 5)
        pick = self.r.randrange(3)
        if pick == 0 and scope["ints"]:
            i = self.r.choice(scope["ints"])
            return "%s %% %d == 0" % (i, k), "%s %% %d === 0" % (i, k)
        if pick == 1:
            return "u32(node(%s)^.left) != 0" % x, "%s.left !== null" % x
        return "node(%s)^.val %% %d == 0" % (x, k), "%s.val %% %d === 0" % (x, k)

    def new_local(self, depth, scope, d, j):
        v = self.fresh("v")
        self.line(depth, "Rc %s = %s" % (v, d), "let %s = %s;" % (v, j))
        self.line(depth, "_ = %s" % v)
        scope["rc"].append(v)
        return v

    def stmt(self, depth, scope, level, ctx):
        r = self.r
        fn = ctx["fn"]
        x, y = self.two(scope)
        k = r.randrange(1, 9)
        weights = {
            "new": 6, "copy": 5, "down": 4, "link": 6, "cut": 2, "val": 4, "pair": 6, "arr": 5,
            "glob": 3, "call": 6, "try": 4, "if": 5 if level < 3 else 0, "for": 4 if level < 2 else 0,
            "local": 4, "arg": 4, "method": 3, "show": 4, "ternary": 3, "drop": 2,
            "defer": 2 if level < 3 else 0, "leave": 5 if level > 0 else 0, "shift": 4,
            "await": 12 if fn.kind == "task" else 0, "spawn": 4, "text": 16,
        }
        what = r.choices(list(weights), list(weights.values()))[0]
        if what == "text":
            self.text(depth, scope)
        elif what == "shift":
            # A name copied, then given a new object: the copy must keep the old one alive.
            z = r.choice(["a", "b", x])
            w = self.fresh("w")
            self.line(depth, "Rc %s = %s" % (w, z), "const %s = %s;" % (w, z))
            self.line(depth, "%s = make(%d, Rc(0), Rc(0))" % (z, k), "%s = make(%d, null, null);" % (z, k))
            self.line(depth, 'fmt.println("shift ", hash(%s, 2))' % w, 'out("shift ", hash(%s, 2));' % w)
        elif what == "new":
            z = self.var(scope)
            self.line(depth, "%s = make(%d, %s, %s)" % (x, k, y, z), "%s = make(%d, %s, %s);" % (x, k, y, z))
        elif what == "copy" and x != y:
            self.line(depth, "%s = %s" % (x, y), "%s = %s;" % (x, y))
        elif what == "down":
            side = r.choice(["left", "right"])
            self.line(depth, "if u32(node(%s)^.%s) != 0:" % (y, side), "if (%s.%s !== null) {" % (y, side))
            self.line(depth + 1, "%s = node(%s)^.%s" % (x, y, side), "%s = %s.%s;" % (x, y, side))
            self.line(depth, None, "}")
        elif what == "link":
            side = r.choice(["left", "right"])
            self.line(depth, "if node(%s)^.id < node(%s)^.id:" % (y, x), "if (%s.id < %s.id) {" % (y, x))
            self.line(depth + 1, "node(%s)^.%s = %s" % (x, side, y), "%s.%s = %s;" % (x, side, y))
            self.line(depth, None, "}")
        elif what == "cut":
            side = r.choice(["left", "right"])
            self.line(depth, "node(%s)^.%s = Rc(0)" % (x, side), "%s.%s = null;" % (x, side))
        elif what == "val":
            self.line(depth, "node(%s)^.val = (node(%s)^.val + %d) %% 1000" % (x, y, k),
                      "%s.val = (%s.val + %d) %% 1000;" % (x, y, k))
        elif what == "pair":
            if not scope["pair"] or r.random() < 0.25:
                p = self.fresh("p")
                self.line(depth, "Pair %s = (%s, %d, %s)" % (p, x, k, y), "let %s = {a: %s, n: %d, b: %s};" % (p, x, k, y))
                self.line(depth, "_ = %s" % p)
                scope["pair"].append(p)
                return
            p = r.choice(scope["pair"])
            q = r.choice(scope["pair"])
            form = r.randrange(5)
            if form == 0:
                self.line(depth, "%s.a = %s" % (p, x), "%s.a = %s;" % (p, x))
            elif form == 1:
                self.line(depth, "%s = %s.b" % (x, p), "%s = %s.b;" % (x, p))
            elif form == 2 and p != q:
                self.line(depth, "%s = %s" % (p, q), "%s = {...%s};" % (p, q))
            elif form == 3:
                self.line(depth, "%s = (%s.b, %s.n, %s.a)" % (p, q, q, q), "%s = {a: %s.b, n: %s.n, b: %s.a};" % (p, q, q, q))
            else:
                self.line(depth, "%s.b = %s.a" % (p, q), "%s.b = %s.a;" % (p, q))
        elif what == "arr":
            if not scope["arr"] or r.random() < 0.2:
                a = self.fresh("a")
                self.line(depth, "[3]Rc %s = [%s, %s, %s]" % (a, x, y, x), "let %s = [%s, %s, %s];" % (a, x, y, x))
                self.line(depth, "_ = %s" % a)
                scope["arr"].append(a)
                return
            a = r.choice(scope["arr"])
            b = r.choice(scope["arr"])
            i = r.choice(scope["ints"] + [str(k)])
            form = r.randrange(4)
            if form == 0:
                self.line(depth, "%s[%s %% 3] = %s" % (a, i, x), "%s[%s %% 3] = %s;" % (a, i, x))
            elif form == 1:
                self.line(depth, "%s = %s[%s %% 3]" % (x, a, i), "%s = %s[%s %% 3];" % (x, a, i))
            elif form == 2 and a != b:
                self.line(depth, "%s = %s" % (a, b), "%s = [...%s];" % (a, b))
            else:
                self.line(depth, "%s[%d] = %s[%s %% 3]" % (a, k % 3, b, i), "%s[%d] = %s[%s %% 3];" % (a, k % 3, b, i))
        elif what == "glob":
            if r.random() < 0.5:
                self.line(depth, "g%d = %s" % (k % 2, x), "g%d = %s;" % (k % 2, x))
            else:
                self.line(depth, "if u32(g%d) != 0:" % (k % 2), "if (g%d !== null) {" % (k % 2))
                self.line(depth + 1, "%s = g%d" % (x, k % 2), "%s = g%d;" % (x, k % 2))
                self.line(depth, None, "}")
        elif what == "call":
            options = [f for f in self.fns if f.kind == "plain"]
            if options and ctx["calls"] < 3 and level < 2:
                ctx["calls"] += 1
                f = r.choice(options)
                self.line(depth, "%s = %s(%s, %s)" % (x, f.name, y, x), "%s = %s(%s, %s);" % (x, f.name, y, x))
        elif what == "try":
            options = [f for f in self.fns if f.kind == "fails"]
            if options and ctx["calls"] < 3 and level < 2:
                ctx["calls"] += 1
                f = r.choice(options)
                c = self.fresh("c")
                self.line(depth, "try %s = %s(%s, %s) else %s:" % (x, f.name, y, x, c),
                          "try { %s = %s(%s, %s); } catch (%s) {" % (x, f.name, y, x, c))
                self.line(depth + 1, 'fmt.println("caught ", %s, " ", node(%s)^.val)' % (c, x),
                          'out("caught ", code(%s), " ", %s.val);' % (c, x))
                self.line(depth, None, "}")
        elif what == "if":
            d, j = self.cond(scope)
            self.line(depth, "if %s:" % d, "if (%s) {" % j)
            self.block(depth + 1, scope, level + 1, ctx)
            if r.random() < 0.5:
                self.line(depth, "else:", "} else {")
                self.block(depth + 1, scope, level + 1, ctx)
            self.line(depth, None, "}")
        elif what == "for":
            i = self.fresh("i")
            n = r.randrange(1, 4)
            self.line(depth, "for %s in 0..<%d:" % (i, n), "for (let %s = 0; %s < %d; %s++) {" % (i, i, n, i))
            self.line(depth + 1, "_ = %s" % i)
            self.block(depth + 1, scope, level + 1, dict(ctx, loop=True), ints=[i])
            self.line(depth, None, "}")
        elif what == "local":
            pick = r.randrange(3)
            if pick == 0:
                self.new_local(depth, scope, y, y)
            elif pick == 1:
                self.new_local(depth, scope, "make(%d, %s, %s)" % (k, x, y), "make(%d, %s, %s)" % (k, x, y))
            else:
                self.new_local(depth, scope, "older(%s, %s)" % (x, y), "older(%s, %s)" % (x, y))
        elif what == "arg":
            side = r.choice(["left", "right"])
            self.line(depth, "if u32(node(%s)^.%s) != 0:" % (x, side), "if (%s.%s !== null) {" % (x, side))
            self.line(depth + 1, 'fmt.println("stole ", steal(%s, node(%s)^.%s))' % (x, x, side),
                      'out("stole ", steal(%s, %s.%s));' % (x, x, side))
            self.line(depth, None, "}")
        elif what == "method":
            self.line(depth, "node(%s)^.absorb(%s)" % (x, y), "absorb(%s, %s);" % (x, y))
        elif what == "show":
            self.line(depth, 'fmt.println("%s ", hash(%s, 3))' % (fn.name, x), 'out("%s ", hash(%s, 3));' % (fn.name, x))
        elif what == "ternary":
            d, j = self.cond(scope)
            z = self.var(scope)
            if x not in (y, z):
                self.line(depth, "%s = %s if %s else %s" % (x, y, d, z), "%s = %s ? %s : %s;" % (x, j, y, z))
        elif what == "drop":
            if r.random() < 0.5:
                self.line(depth, "_ = make(%d, %s, %s)" % (k, x, y), "make(%d, %s, %s);" % (k, x, y))
            else:
                self.line(depth, "_ = older(%s, make(%d, %s, %s))" % (x, k, y, y), "older(%s, make(%d, %s, %s));" % (x, k, y, y))
        elif what == "defer":
            tag = self.fresh("d")
            self.line(depth, 'defer fmt.println("%s ", node(%s)^.val)' % (tag, x), "try {")
            ctx["defers"].append('} finally { out("%s ", %s.val); }' % (tag, x))
        elif what == "leave":
            self.leave(depth, scope, ctx)
        elif what == "await":
            self.await_(depth, scope, ctx)
        elif what == "spawn":
            options = [f for f in self.fns if f.kind == "task"]
            if options and ctx["calls"] < 2 and level < 1:
                ctx["calls"] += 1
                f = r.choice(options)
                if fn.kind == "task" and r.random() < 0.6:
                    q = self.fresh("q")
                    self.line(depth, "Rc %s = %s(%s, %s)" % (q, f.name, y, x), "let %s = %s(%s, %s);" % (q, f.name, y, x))
                    self.line(depth, "_ = %s" % q)
                    scope["prom"].append(q)
                else:
                    self.line(depth, "_ = %s(%s, %s)" % (f.name, y, x), "%s(%s, %s);" % (f.name, y, x))

    def text(self, depth, scope):
        """A text is changed in place when its count is 1; the twin's is a number."""
        r = self.r
        t = r.choice(scope["tx"])
        u = r.choice(scope["tx"])
        x = self.var(scope)
        k = r.randrange(1, 9)
        form = r.randrange(15)
        if form >= 13:
            # A consuming call that can fail: a failure leaves the text as it was.
            n = -k if form == 14 else k
            c = self.fresh("c")
            self.line(depth, "try %s = rt_append_or(%s, %d) else %s:" % (t, t, n, c), None if n > 0 else 'out("nofit ", 1);')
            self.line(depth + 1, 'fmt.println("nofit ", %s)' % c, "%s = app(%s, %d);" % (t, t, n) if n > 0 else None)
        elif form == 0:
            s = self.fresh("s")
            self.line(depth, "Rc %s = %s" % (s, t), "let %s = %s;" % (s, t))
            self.line(depth, "_ = %s" % s)
            scope["tx"].append(s)
        elif form == 1:
            self.line(depth, "%s = %s" % (t, u), "%s = %s;" % (t, u))
        elif form == 2:
            self.line(depth, "%s = rt_append(%s, %d)" % (t, t, k), "%s = app(%s, %d);" % (t, t, k))
        elif form == 3:
            self.line(depth, "%s = rt_append(%s, %d)" % (t, u, k), "%s = app(%s, %d);" % (t, u, k))
        elif form == 4:
            self.line(depth, "%s = rt_append(%s, rt_value(%s))" % (t, t, u), "%s = app(%s, %s);" % (t, t, u))
        elif form == 5:
            self.line(depth, "node(%s)^.note = %s" % (x, t), "%s.note = %s;" % (x, t))
        elif form == 6:
            self.line(depth, "%s = node(%s)^.note" % (t, x), "%s = %s.note;" % (t, x))
        elif form == 7:
            p = self.fresh("n")
            self.line(depth, "^Node %s = node(%s)" % (p, x), None)
            self.line(depth, "%s^.note = rt_append(%s^.note, %d)" % (p, p, k), "%s.note = app(%s.note, %d);" % (x, x, k))
        elif form == 8:
            f = r.choice(["borrow_append", "own_append"])
            self.line(depth, 'fmt.println("app ", %s(%s))' % (f, t), 'out("app ", %s(%s));' % ("borrowAppend" if f == "borrow_append" else "ownAppend", t))
        elif form == 9:
            # One argument is a second view of the text the callee appends to.
            seen = r.choice([t, "node(%s)^.note" % x])
            js = t if seen == t else "%s.note" % x
            self.line(depth, 'fmt.println("peek ", peek_append(%s, node(%s), %d))' % (seen, x, k),
                      'out("peek ", peekAppend(%s, %s, %d));' % (js, x, k))
        elif form == 10:
            if r.random() < 0.5:
                self.line(depth, "gs = %s" % t, "gs = %s;" % t)
                self.line(depth, "gs = rt_append(gs, %d)" % k, "gs = app(gs, %d);" % k)
            else:
                self.line(depth, "%s = gs" % t, "%s = gs;" % t)
        else:
            self.line(depth, 'fmt.println("text ", rt_value(%s), " ", rt_value(node(%s)^.note))' % (t, x),
                      'out("text ", %s, " ", %s.note);' % (t, x))

    def texts(self, depth, scope):
        for _ in range(2):
            s = self.fresh("s")
            k = self.r.randrange(100)
            self.line(depth, "Rc %s = rt_text(%d)" % (s, k), "let %s = %d;" % (s, k))
            self.line(depth, "_ = %s" % s)
            scope["tx"].append(s)

    def leave(self, depth, scope, ctx):
        r = self.r
        d, j = self.cond(scope)
        fn = ctx["fn"]
        x = self.var(scope)
        choices = ["return"]
        if ctx["loop"]:
            choices += ["break", "continue", "break", "continue"]
        if fn.kind == "fails":
            choices += ["fail", "fail"]
        if fn.kind == "task":
            choices += ["reject"] if r.random() < 0.3 else []
        how = r.choice(choices)
        self.line(depth, "if %s:" % d, "if (%s) {" % j)
        if how == "return":
            if fn.kind == "task":
                self.line(depth + 1, "return rt_ret_obj(%s)" % x, "return %s;" % x)
            elif r.random() < 0.5:
                z = self.var(scope)
                self.line(depth + 1, "return older(%s, %s)" % (x, z), "return older(%s, %s);" % (x, z))
            else:
                self.line(depth + 1, "return %s" % x, "return %s;" % x)
        elif how == "fail":
            n = r.randrange(1, 9)
            self.line(depth + 1, "fail %d" % n, "throw new Fail(%d);" % n)
        elif how == "reject":
            n = r.randrange(1, 9)
            self.line(depth + 1, "return rt_reject(%d)" % n, "throw new Fail(%d);" % n)
        else:
            self.line(depth + 1, how, how + ";")
        self.line(depth, None, "}")

    def await_(self, depth, scope, ctx):
        r = self.r
        x, y = self.two(scope)
        options = [f for f in self.fns if f.kind == "task"]
        kind = r.randrange(5)
        if kind == 0 or not options and kind in (1, 2):
            k = r.randrange(9)
            t = self.fresh("t")
            self.line(depth, "i64 %s = rt_await(rt_ret(%d))" % (t, k), "let %s = await %d;" % (t, k))
            self.line(depth, "node(%s)^.val = (node(%s)^.val + %s) %% 1000" % (x, x, t),
                      "%s.val = (%s.val + %s) %% 1000;" % (x, x, t))
        elif kind == 1 and ctx["calls"] < 2:
            # Every awaited task in here may reject: take it with a `try`.
            ctx["calls"] += 1
            f = r.choice(options)
            c = self.fresh("c")
            self.line(depth, "try %s = rt_try_await_obj(%s(%s, %s)) else %s:" % (x, f.name, y, x, c),
                      "try { %s = await %s(%s, %s); } catch (%s) {" % (x, f.name, y, x, c))
            self.line(depth + 1, 'fmt.println("rejected ", %s, " ", node(%s)^.val)' % (c, x),
                      'out("rejected ", code(%s), " ", %s.val);' % (c, x))
            self.line(depth, None, "}")
        elif kind == 2 and scope["prom"]:
            q = r.choice(scope["prom"])
            c = self.fresh("c")
            self.line(depth, "try %s = rt_try_await_obj(%s) else %s:" % (x, q, c),
                      "try { %s = await %s; } catch (%s) {" % (x, q, c))
            self.line(depth + 1, 'fmt.println("late ", %s)' % c, 'out("late ", code(%s));' % c)
            self.line(depth, None, "}")
        elif kind == 3:
            # An await in an argument list, between arguments that read the heap.
            t = self.fresh("t")
            self.line(depth, "i64 %s = three(hash(%s, 2), rt_await(rt_ret(7)), hash(%s, 2))" % (t, x, y),
                      "let %s = three(hash(%s, 2), await 7, hash(%s, 2));" % (t, x, y))
            self.line(depth, 'fmt.println("args ", %s)' % t, 'out("args ", %s);' % t)
        else:
            t = self.fresh("t")
            self.line(depth, "i64 %s = rt_await(rt_ret(hash(%s, 2)))" % (t, x), "let %s = await hash(%s, 2);" % (t, x))
            self.line(depth, 'fmt.println("got ", %s)' % t, 'out("got ", %s);' % t)

    def block(self, depth, scope, level, ctx, ints=()):
        inner = {k: list(v) for k, v in scope.items()}
        inner["ints"] += list(ints)
        mine = dict(ctx, defers=[])
        before = len(self.d)
        for _ in range(self.r.randrange(1, 6)):
            self.stmt(depth, inner, level, mine)
        if len(self.d) == before:
            self.line(depth, "pass")
        self.close_defers(depth, mine)
        ctx["calls"] = mine["calls"]

    def close_defers(self, depth, ctx):
        # JavaScript has no `defer`: each opened a `try` that the block's end closes.
        for tail in reversed(ctx["defers"]):
            self.line(depth, None, tail)

    def function(self, fn):
        r = self.r
        head = {"plain": "Rc %s(Rc a, Rc b):", "fails": "!Rc %s(Rc a, Rc b):", "task": "Rc %s(Rc a, Rc b):"}[fn.kind]
        self.line(0, head % fn.name, "%sfunction %s(a, b) {" % ("async " if fn.kind == "task" else "", fn.name))
        scope = {"rc": ["a", "b"], "pair": [], "arr": [], "ints": [], "prom": [], "tx": []}
        k = r.randrange(9)
        # Half the functions name their params only where a statement happens to: often only
        # inside a loop or an `if`, where a scope computed from uses would be wrong.
        if r.random() < 0.5:
            self.new_local(1, scope, "make(%d, a, b)" % k, "make(%d, a, b)" % k)
            self.new_local(1, scope, "older(a, b)", "older(a, b)")
        else:
            self.new_local(1, scope, "make(%d, Rc(0), Rc(0))" % k, "make(%d, null, null)" % k)
            self.new_local(1, scope, "make(%d, Rc(0), Rc(0))" % k, "make(%d, null, null)" % k)
        self.texts(1, scope)
        ctx = {"fn": fn, "loop": False, "calls": 0, "defers": []}
        for _ in range(r.randrange(3, 14)):
            self.stmt(1, scope, 0, ctx)
        x = self.var(scope)
        self.line(1, "return rt_ret_obj(%s)" % x if fn.kind == "task" else "return %s" % x, "return %s;" % x)
        self.close_defers(1, ctx)
        self.line(0, "", "}")
        self.fns.append(fn)

    def program(self):
        r = self.r
        kinds = ["plain", "plain", "fails", "task", "task", "plain", "task"]
        for i, kind in enumerate(kinds[: r.randrange(4, 8)] + ["task"]):
            self.function(Fn("f%d" % i, kind))
        tasks = [f for f in self.fns if f.kind == "task"]
        self.line(0, "void run():", "function run() {")
        self.line(1, "Rc x = make(1, Rc(0), Rc(0))", "let x = make(1, null, null);")
        self.line(1, "Rc y = make(2, x, Rc(0))", "let y = make(2, x, null);")
        self.line(1, "gs = rt_text(7)", "gs = 7;")
        for f in self.fns:
            if f.kind == "plain":
                self.line(1, "x = %s(y, x)" % f.name, "x = %s(y, x);" % f.name)
                self.line(1, 'fmt.println("= ", hash(x, 4))', 'out("= ", hash(x, 4));')
            elif f.kind == "fails":
                self.line(1, "try x = %s(y, x) else c:" % f.name, "try { x = %s(y, x); } catch (c) {" % f.name)
                self.line(2, 'fmt.println("main caught ", c)', 'out("main caught ", code(c));')
                self.line(1, None, "}")
                self.line(1, 'fmt.println("= ", hash(x, 4))', 'out("= ", hash(x, 4));')
        for f in tasks:
            self.line(1, "Rc p_%s = %s(y, x)" % (f.name, f.name), "const p_%s = %s(y, x);" % (f.name, f.name))
        self.line(1, "rt_drain()", None)
        self.line(1, None, "setTimeout(() => {")
        for f in tasks:
            self.line(1, "try x = rt_try_take_obj(p_%s) else c_%s:" % (f.name, f.name),
                      "p_%s.then((v) => {" % f.name)
            self.line(2, 'fmt.println("task failed ", c_%s)' % f.name, None)
            self.line(1, 'fmt.println("= ", hash(x, 4), " ", hash(y, 4))', 'x = v; out("= ", hash(x, 4), " ", hash(y, 4));')
            self.line(1, None, '}, (e) => { out("task failed ", code(e)); out("= ", hash(x, 4), " ", hash(y, 4)); });')
        self.line(1, None, "}, 0);")
        self.line(0, "", "}")
        # Spawn again, run a few turns, drop the rest: nothing may stay live.
        self.line(0, "void part(i64 turns):")
        self.line(1, "Rc x = make(1, Rc(0), Rc(0))")
        self.line(1, "Rc y = make(2, x, Rc(0))")
        self.line(1, "gs = rt_text(7)")
        for f in tasks:
            self.line(1, "_ = %s(y, x)" % f.name)
        self.line(1, "rt_drain(turns)")
        self.line(1, "rt_abandon()")
        self.line(0, "")
        self.line(0, "i32 main():", "run();")
        self.line(1, "run()")
        self.line(1, "g0 = Rc(0)")
        self.line(1, "g1 = Rc(0)")
        self.line(1, "gs = Rc(0)")
        self.line(1, 'fmt.println("--- live ", rt_live())')
        self.line(1, "for k in 0..<12:")
        self.line(2, "part(i64(k))")
        self.line(2, "g0 = Rc(0)")
        self.line(2, "g1 = Rc(0)")
        self.line(2, "gs = Rc(0)")
        self.line(2, "if rt_live() != 0:")
        self.line(3, 'fmt.println("LEAK at turn ", k, ": ", rt_live())')
        self.line(1, "rt_done()")
        self.line(1, "return 0")


DADO_HEAD = """@ownership(full)
package main

import "core:fmt"

type Node:
    i64 id
    i64 val
    Rc left
    Rc right
    Rc note

    void absorb(^self, Rc other):
        self^.val = (self^.val + hash(other, 2)) % 1000

type Pair:
    Rc a
    i64 n
    Rc b

const i32 NODE = 1

Rc g0
Rc g1
Rc gs
i64 next_id

void rt_dispose(i32 cls, rawptr p):
    ^Node n = ^Node(p)
    rt_release(n^.left)
    rt_release(n^.right)
    rt_release(n^.note)

^Node node(Rc r):
    return ^Node(rt_ptr(r))

Rc make(i64 v, Rc left, Rc right):
    ^Node n = ^Node(rt_alloc(i64(#size(Node))))
    next_id += 1
    n^.id = next_id
    n^.val = v
    Rc r = rt_new(NODE, rawptr(n))
    node(r)^.left = left
    node(r)^.right = right
    node(r)^.note = rt_text(v)
    return r

i64 hash(Rc r, i64 depth):
    if u32(r) == 0: return 1
    ^Node n = node(r)
    if depth == 0: return n^.val
    return (n^.val * 31 + hash(n^.left, depth - 1) * 7 + hash(n^.right, depth - 1)) % 10007

Rc older(Rc a, Rc b):
    return a if node(a)^.id < node(b)^.id else b

i64 steal(Rc owner, Rc child):
    node(owner)^.left = Rc(0)
    node(owner)^.right = Rc(0)
    return hash(child, 2)

i64 three(i64 a, i64 b, i64 c):
    return (a * 3 + b * 5 + c) % 10007

i64 borrow_append(Rc a):
    Rc b = rt_append(a, 5)
    return (rt_value(a) * 3 + rt_value(b)) % 10007

i64 own_append(Rc a):
    Rc before = a
    a = rt_append(a, 6)
    return (rt_value(before) * 3 + rt_value(a)) % 10007

i64 peek_append(Rc seen, ^Node p, i64 k):
    p^.note = rt_append(p^.note, k)
    return (rt_value(seen) * 3 + rt_value(p^.note)) % 10007
"""

JS_HEAD = """process.on("unhandledRejection", () => {});
const out = (...a) => console.log(a.join(""));
let g0 = null, g1 = null, gs = 7, nextId = 0;
const app = (s, x) => (s * 31 + x) % 1000003;
const borrowAppend = (a) => (a * 3 + app(a, 5)) % 10007;
const ownAppend = (a) => (a * 3 + app(a, 6)) % 10007;
const peekAppend = (seen, p, k) => { p.note = app(p.note, k); return (seen * 3 + p.note) % 10007; };
class Fail { constructor(c) { this.c = c; } }
const code = (e) => { if (!(e instanceof Fail)) throw e; return e.c; };
const make = (val, left, right) => ({id: ++nextId, val, left, right, note: val});
const hash = (n, d) => n === null ? 1 : d === 0 ? n.val : (n.val * 31 + hash(n.left, d - 1) * 7 + hash(n.right, d - 1)) % 10007;
const older = (a, b) => a.id < b.id ? a : b;
const steal = (o, c) => { o.left = null; o.right = null; return hash(c, 2); };
const three = (a, b, c) => (a * 3 + b * 5 + c) % 10007;
const absorb = (s, o) => { s.val = (s.val + hash(o, 2)) % 1000; };
"""


def run(cmd, out):
    with open(out, "w") as f:
        return subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=300).returncode


def one(seed, naive):
    g = Gen(seed)
    g.program()
    d = os.path.join(WORK, "fuzz", str(seed))
    pkg = os.path.join(d, "pkg")
    os.makedirs(pkg, exist_ok=True)
    shutil.copy(os.path.join(HERE, "rt", "rt.dado"), pkg)
    with open(os.path.join(pkg, "gen.dado"), "w") as f:
        f.write(DADO_HEAD + "\n" + "\n".join(g.d) + "\n")
    with open(os.path.join(d, "twin.js"), "w") as f:
        f.write(JS_HEAD + "\n".join(g.j) + "\n")
    cmd = [os.path.join(WORK, "scriptir"), os.path.join(ROOT, "collections"), pkg, os.path.join(d, "out.c")]
    if run(cmd + (["naive"] if naive else []), os.path.join(d, "pass.log")):
        return "passes", d
    cc = ["gcc", "-g", "-O1", "-w", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
          os.path.join(d, "out.c"), "-o", os.path.join(d, "prog"), "-lm"]
    if run(cc, os.path.join(d, "cc.log")):
        return "cc", d
    if run([os.path.join(d, "prog")], os.path.join(d, "got")):
        return "crash", d
    if run(["node", "--no-warnings", os.path.join(d, "twin.js")], os.path.join(d, "node")):
        return "node", d
    with open(os.path.join(d, "got")) as f:
        got = [x for x in f.read().splitlines() if not x.startswith("appends:")]
    with open(os.path.join(d, "node")) as f:
        want = f.read().splitlines()
    if any(x.startswith("LEAK") for x in got) or "live=0" not in got:
        return "leak", d
    cut = next(i for i, x in enumerate(got) if x.startswith("--- live "))
    if got[cut] != "--- live 0":
        return "leak", d
    if got[:cut] != want:
        return "output", d
    return "", d


def main():
    first, count = int(sys.argv[1]), int(sys.argv[2])
    naive = len(sys.argv) > 3 and sys.argv[3] == "naive"
    bad = {}
    lines = 0
    for seed in range(first, first + count):
        why, d = one(seed, naive)
        if why:
            bad.setdefault(why, []).append(seed)
            print("seed", seed, why, d, flush=True)
        else:
            with open(os.path.join(d, "got")) as f:
                lines += sum(1 for _ in f)
            shutil.rmtree(d)
    print("seeds %d..%d%s: %d failed %s, %d output lines checked in the rest" % (
        first, first + count - 1, " naive" if naive else "", sum(map(len, bad.values())), bad, lines))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
