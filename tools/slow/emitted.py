#!/usr/bin/env python3
"""Holds the emitted C to a case's `emitted` file: `emitted.py FILE OUT.c`. Each line names a
method, `has` or `lacks`, and a text its definition must or must not hold."""
import re
import sys


def definition(c, name):
    mangled = name.replace("_", "__")
    m = re.search(rf"^[^\n;]*\bdado_main_[A-Za-z0-9]+_{mangled}\([^;]*?\) \{{\n.*?^\}}", c, re.M | re.S)
    return m.group(0) if m else None


def main():
    c = open(sys.argv[2]).read()
    bad = 0
    for line in open(sys.argv[1]):
        if not line.strip() or line.startswith("#"):
            continue
        name, want, text = line.split(None, 2)
        body = definition(c, name)
        if body is None:
            print(f"no definition of {name}")
            bad = 1
        elif (text.strip() in body) != (want == "has"):
            print(f"{name}: not `{want} {text.strip()}`")
            bad = 1
    sys.exit(bad)


main()
