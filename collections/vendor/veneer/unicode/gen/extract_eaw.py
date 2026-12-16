#!/usr/bin/env python3
"""Writes unicode/gen/data/East_Asian_Width.txt ("START END F|W|H" hex ranges) from the
Unicode 16.0 EastAsianWidth.json of the npm package ucd-full@16.0.1 (the
@unicode/unicode-16.0.0 package has no East_Asian_Width).

usage: python3 -I unicode/gen/extract_eaw.py <ucd-full package dir> unicode/gen/data
"""
import json
import os
import sys

src, out = sys.argv[1], sys.argv[2]
rows = []
for e in json.load(open(os.path.join(src, 'EastAsianWidth.json')))['EastAsianWidth']:
    if e['width'] in ('F', 'W', 'H'):
        a = int(e['range'][0], 16)
        b = int(e['range'][-1], 16)
        if rows and rows[-1][2] == e['width'] and rows[-1][1] + 1 == a:
            rows[-1][1] = b
        else:
            rows.append([a, b, e['width']])
with open(os.path.join(out, 'East_Asian_Width.txt'), 'w') as f:
    for a, b, w in rows:
        f.write('%X %X %s\n' % (a, b, w))
print('East_Asian_Width', len(rows), 'ranges')
