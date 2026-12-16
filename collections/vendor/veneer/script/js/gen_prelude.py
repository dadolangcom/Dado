#!/usr/bin/env python3
"""Embeds prelude.js in prelude.dado as a triple-quoted literal (run after editing prelude.js)."""
import os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'prelude.js')).read()
assert '\\' not in src, 'prelude.js must not contain a backslash'
assert '"""' not in src
out = ['// Generated from prelude.js by gen_prelude.py: edit prelude.js, then run it.',
       'package js_runtime', '',
       "// The page runtime's JavaScript half (see prelude.js).",
       'const string8 PRELUDE_JS = """']
for line in src.rstrip('\n').split('\n'):
    out.append('    ' + line)
out.append('    """')
open(os.path.join(here, 'prelude.dado'), 'w').write('\n'.join(out) + '\n')
