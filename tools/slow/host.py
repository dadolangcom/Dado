#!/usr/bin/env python3
"""Writes the Dado host of a `tests/cases` script case from its `.run`: `host.py CASE.run OUT`."""
import os
import re
import shlex
import sys


def main():
    if os.path.exists(sys.argv[1]):
        lines = [l.strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
    else:
        # A class with no `.run` has its `main` called once.
        head = next(l for l in open(sys.argv[1][: -len(".run")] + ".dados") if l.startswith("class "))
        lines = [f"new {head.split()[1]}", "call main"]
    new = None
    calls = []
    for line in lines:
        words = line.split()
        if words[0] == "new" and new is None:
            new = (words[1], shlex.split(line, posix=False)[2:])
        elif words[0] == "call":
            answer = words[words.index("->") + 1] if "->" in words else None
            rest = words[2 : words.index("->") if answer else len(words)]
            calls.append((words[1], rest, answer))
        else:
            sys.exit(f"host.py: a line this does not write: {line}")
    cls, args = new
    out = [
        "// Written by tools/slow/host.py from the case's `.run`.",
        "package main",
        "",
        'import "core:fmt"',
        "",
        "[]const char8 first_line([]const char8 s):",
        "    for i in 0..<#len(s):",
        "        if s[i] == '\\n':",
        "            return s[0..<i]",
        "    return s",
        "",
    ]
    source = sys.argv[1][: -len(".run")]
    source = source + ".dados" if os.path.exists(source + ".dados") else os.path.join(source, cls + ".dados")
    source = open(source).read()
    for i, (name, rest, answer) in enumerate(calls):
        # The method's own type where the `.run` asks for none, so that no answer is dropped.
        found = re.search(rf"^(\S[^\n(]*?) {name}\(", source, re.M)
        kind = answer or (found.group(1) if found else "void")
        kind = {"int": "i64", "float": "f64", "string": "ref []char8", "void": None}.get(kind, kind)
        if kind:
            kind = re.sub(r"\bint$", "i64", re.sub(r"\bfloat$", "f64", kind))
            if kind.startswith("[]"):
                kind = "ref " + kind
        bound = f"try {kind} r = " if kind else "try "
        out += [
            f"void call_{i}({cls} p):",
            f"    {bound}p.{name}({', '.join(rest)}) else _:",
            f'        fmt.println("{name} threw ", first_line(#script_error()))',
            "        return",
        ]
        if answer:
            out.append(f'    fmt.println("{name} returned ", r)')
        elif kind:
            out.append("    _ = r")
        if kind and kind.startswith("ref "):
            out.append("    #delete(r)")
        out.append("")
    out += [
        "i32 main():",
        "    try VM vm = #script_vm() else:",
        "        return 1",
        "    defer #delete(vm)",
        f"    try {cls} p = #script_new(vm, {', '.join([cls] + args)}) else _:",
        '        fmt.println("new threw ", first_line(#script_error()))',
        "        return 1",
        "    defer #delete(p)",
    ]
    out += [f"    call_{i}(p)" for i in range(len(calls))]
    out.append("    return 0")
    open(sys.argv[2], "w").write("\n".join(out) + "\n")


main()
