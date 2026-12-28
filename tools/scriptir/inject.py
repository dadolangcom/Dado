#!/usr/bin/env python3
"""Copies the collections for a test run of the runtime with every block on its own, so the
address sanitizer sees each use after free. Allocation failures are the runtime's `heap.inject`."""
import os
import shutil
import sys

src, dst = sys.argv[1], sys.argv[2]
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst)
path = os.path.join(dst, "core", "script", "runtime", "heap", "heap.dado")
text = open(path).read()
old = "@const bool SEPARATE = false"
if text.count(old) != 1:
    sys.exit("inject.py: the runtime changed; not found once: " + old)
open(path, "w").write(text.replace(old, "@const bool SEPARATE = true"))
