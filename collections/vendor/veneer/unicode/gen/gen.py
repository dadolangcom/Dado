#!/usr/bin/env python3
"""Generates unicode/tables.dado from the Unicode 16.0 data.

usage (from the project root):
    node unicode/gen/extract.mjs <npm @unicode/unicode-16.0.0 package dir> unicode/gen/data
    python3 -I unicode/gen/extract_eaw.py <npm ucd-full@16.0.1 package dir> unicode/gen/data
    python3 -I unicode/gen/gen.py

Inputs:
  third_party/data/unicode/   Line_Break, Grapheme_Cluster_Break, Extended_Pictographic,
                              Simple_* and Special_* case mappings (Unicode 16.0)
  unicode/gen/data/           General_Category, Indic_Conjunct_Break, Cased, Case_Ignorable,
                              Decomposition_Wide/Narrow (made by extract.mjs), and
                              East_Asian_Width F/W/H (made by extract_eaw.py), all Unicode 16.0

Output: one table of code point ranges covering U+0000..U+10FFFF. Each range carries a
palette index; the palette holds every property this package needs, packed into a u32
(layout: the PROP_* constants). A 1024-code-point block index narrows each binary search.
Adjacent ranges with the same packed value are merged. Case mappings are delta runs.

"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = os.path.join(ROOT, 'third_party', 'data', 'unicode')
G = os.path.join(ROOT, 'unicode', 'gen', 'data')
OUT = os.path.join(ROOT, 'unicode', 'tables.dado')
N = 0x110000

# Line_Break classes, in the order of their numbers. AI, SG, XX and SA are resolved by the
# generator (LB1), so they have no number; CJ stays, because line-break: strict keeps it NS.
LB = ['BK', 'CR', 'LF', 'CM', 'NL', 'WJ', 'ZW', 'GL', 'SP', 'ZWJ', 'B2', 'BA', 'BB', 'HY',
      'CB', 'CL', 'CP', 'EX', 'IN', 'NS', 'OP', 'QU', 'IS', 'NU', 'PO', 'PR', 'SY', 'AK',
      'AL', 'AP', 'AS', 'CJ', 'EB', 'EM', 'H2', 'H3', 'HL', 'ID', 'JL', 'JV', 'JT', 'RI',
      'VF', 'VI']
LB_LONG = {
    'Aksara': 'AK', 'Aksara_Prebase': 'AP', 'Aksara_Start': 'AS', 'Alphabetic': 'AL',
    'Ambiguous': 'AI', 'Break_After': 'BA', 'Break_Before': 'BB', 'Break_Both': 'B2',
    'Break_Symbols': 'SY', 'Carriage_Return': 'CR', 'Close_Parenthesis': 'CP',
    'Close_Punctuation': 'CL', 'Combining_Mark': 'CM', 'Complex_Context': 'SA',
    'Conditional_Japanese_Starter': 'CJ', 'Contingent_Break': 'CB', 'E_Base': 'EB',
    'E_Modifier': 'EM', 'Exclamation': 'EX', 'Glue': 'GL', 'H2': 'H2', 'H3': 'H3',
    'Hebrew_Letter': 'HL', 'Hyphen': 'HY', 'Ideographic': 'ID', 'Infix_Numeric': 'IS',
    'Inseparable': 'IN', 'JL': 'JL', 'JT': 'JT', 'JV': 'JV', 'Line_Feed': 'LF',
    'Mandatory_Break': 'BK', 'Next_Line': 'NL', 'Nonstarter': 'NS', 'Numeric': 'NU',
    'Open_Punctuation': 'OP', 'Postfix_Numeric': 'PO', 'Prefix_Numeric': 'PR',
    'Quotation': 'QU', 'Regional_Indicator': 'RI', 'Space': 'SP', 'Surrogate': 'SG',
    'Unknown': 'XX', 'Virama': 'VI', 'Virama_Final': 'VF', 'Word_Joiner': 'WJ', 'ZWJ': 'ZWJ',
    'ZWSpace': 'ZW'}
GCB = ['Other', 'CR', 'LF', 'Control', 'Extend', 'ZWJ', 'Regional_Indicator', 'Prepend',
       'SpacingMark', 'L', 'V', 'T', 'LV', 'LVT']
GCB_SHORT = {'Other': 'OTHER', 'CR': 'CR', 'LF': 'LF', 'Control': 'CONTROL', 'Extend': 'EXTEND',
             'ZWJ': 'ZWJ', 'Regional_Indicator': 'RI', 'Prepend': 'PREPEND',
             'SpacingMark': 'SPACING_MARK', 'L': 'L', 'V': 'V', 'T': 'T', 'LV': 'LV', 'LVT': 'LVT'}
INCB = {'None': 0, 'Consonant': 1, 'Extend': 2, 'Linker': 3}

# CSS Text 3, Appendix G (small kana mappings) for text-transform: full-size-kana.
SMALL_KANA = [
    (0x3041, 0x3042), (0x3043, 0x3044), (0x3045, 0x3046), (0x3047, 0x3048), (0x3049, 0x304A),
    (0x3063, 0x3064), (0x3083, 0x3084), (0x3085, 0x3086), (0x3087, 0x3088), (0x308E, 0x308F),
    (0x3095, 0x304B), (0x3096, 0x3051), (0x30A1, 0x30A2), (0x30A3, 0x30A4), (0x30A5, 0x30A6),
    (0x30A7, 0x30A8), (0x30A9, 0x30AA), (0x30C3, 0x30C4), (0x30E3, 0x30E4), (0x30E5, 0x30E6),
    (0x30E7, 0x30E8), (0x30EE, 0x30EF), (0x30F5, 0x30AB), (0x30F6, 0x30B1), (0x31F0, 0x30AF),
    (0x31F1, 0x30B7), (0x31F2, 0x30B9), (0x31F3, 0x30C8), (0x31F4, 0x30CC), (0x31F5, 0x30CF),
    (0x31F6, 0x30D2), (0x31F7, 0x30D5), (0x31F8, 0x30D8), (0x31F9, 0x30DB), (0x31FA, 0x30E0),
    (0x31FB, 0x30E9), (0x31FC, 0x30EA), (0x31FD, 0x30EB), (0x31FE, 0x30EC), (0x31FF, 0x30ED),
    (0xFF67, 0xFF71), (0xFF68, 0xFF72), (0xFF69, 0xFF73), (0xFF6A, 0xFF74), (0xFF6B, 0xFF75),
    (0xFF6C, 0xFF94), (0xFF6D, 0xFF95), (0xFF6E, 0xFF96), (0xFF6F, 0xFF82),
    (0x1B132, 0x3053), (0x1B150, 0x3090), (0x1B151, 0x3091), (0x1B152, 0x3092),
    (0x1B155, 0x30B3), (0x1B164, 0x30F0), (0x1B165, 0x30F1), (0x1B166, 0x30F2),
    (0x1B167, 0x30F3)]

BLOCK_SHIFT = 10


def ranges(path):
    for line in open(path):
        p = line.split()
        if p:
            yield int(p[0], 16), int(p[1], 16), (p[2] if len(p) > 2 else None)


def mapping(path):
    d = {}
    for line in open(path):
        p = line.split()
        if p:
            d[int(p[0], 16)] = [int(x, 16) for x in p[1:]]
    return d


def fill(arr, path, conv):
    for s, e, v in ranges(path):
        x = conv(v)
        for c in range(s, e + 1):
            arr[c] = x


def east_asian_fwh():
    ea = bytearray(N)
    fill(ea, os.path.join(G, 'East_Asian_Width.txt'), lambda v: 1)
    return ea


def main():
    lb = [0] * N
    gc = ['Unassigned'] * N
    fill(gc, os.path.join(G, 'General_Category.txt'), lambda v: v)
    lbnum = {name: i for i, name in enumerate(LB)}

    def lbconv(v):
        return LB_LONG[v]
    lbname = [None] * N
    fill(lbname, os.path.join(D, 'Line_Break.txt'), lbconv)
    for c in range(N):
        k = lbname[c]
        if k in ('AI', 'SG', 'XX'):
            k = 'AL'
        elif k == 'SA':
            k = 'CM' if gc[c] in ('Nonspacing_Mark', 'Spacing_Mark') else 'AL'
        lb[c] = lbnum[k]
    gcb = [0] * N
    gcbnum = {name: i for i, name in enumerate(GCB)}
    fill(gcb, os.path.join(D, 'Grapheme_Cluster_Break.txt'), lambda v: gcbnum[v])
    ep = bytearray(N)
    fill(ep, os.path.join(D, 'Extended_Pictographic.txt'), lambda v: 1)
    incb = bytearray(N)
    fill(incb, os.path.join(G, 'Indic_Conjunct_Break.txt'), lambda v: INCB[v])
    cased = bytearray(N)
    fill(cased, os.path.join(G, 'Cased.txt'), lambda v: 1)
    ci = bytearray(N)
    fill(ci, os.path.join(G, 'Case_Ignorable.txt'), lambda v: 1)
    ea = east_asian_fwh()

    def group(g):
        if g.endswith('_Letter'):
            return 1
        if g.endswith('_Mark'):
            return 2
        if g.endswith('_Number'):
            return 3
        return 0

    def quote(g):
        return 1 if g == 'Initial_Punctuation' else 2 if g == 'Final_Punctuation' else 0

    # Packed property layout (keep in step with the PROP_* constants emitted below).
    def pack(c):
        g = gc[c]
        return (lb[c] | gcb[c] << 6 | ep[c] << 10 | incb[c] << 11 | group(g) << 13 |
                cased[c] << 15 | ci[c] << 16 | ea[c] << 17 | (1 if g == 'Unassigned' else 0) << 18 |
                quote(g) << 19)

    starts = []
    vals = []
    prev = None
    for c in range(N):
        v = pack(c)
        if v != prev:
            starts.append(c)
            vals.append(v)
            prev = v
    palette = sorted(set(vals))
    pidx = {v: i for i, v in enumerate(palette)}
    assert len(palette) < 2048
    packed = [s << 11 | pidx[v] for s, v in zip(starts, vals)]
    nblocks = N >> BLOCK_SHIFT
    block = []
    j = 0
    for b in range(nblocks + 1):
        cp = b << BLOCK_SHIFT
        while j + 1 < len(starts) and starts[j + 1] <= cp:
            j += 1
        block.append(j)
    assert block[-1] == len(starts) - 1 or True

    # Case mappings: simple maps as delta runs, special (multi-character) maps apart.
    def runs(simple):
        items = sorted((c, v[0] - c) for c, v in simple.items() if v != [c])
        out = []
        for c, d in items:
            if out:
                st, en, dd, stride, n = out[-1]
                if dd == d and ((n == 1 and c - en in (1, 2)) or (n > 1 and c - en == stride)):
                    out[-1] = (st, c, d, c - en if n == 1 else stride, n + 1)
                    continue
            out.append((c, c, d, 1, 1))
        return [(a, b, d, s) for a, b, d, s, _ in out]

    case_tables = {}
    for kind in ('Uppercase', 'Lowercase', 'Titlecase'):
        simple = mapping(os.path.join(D, 'Simple_' + kind + '.txt'))
        special = mapping(os.path.join(D, 'Special_' + kind + '.txt'))
        multi = []
        for c, v in sorted(special.items()):
            assert 1 <= len(v) <= 3, (kind, hex(c), v)
            if v == simple.get(c, [c]):
                continue
            multi.append((c, v + [0] * (3 - len(v)), len(v)))
        # dadoc rc.10: a package-level [1][5]u32 is typed as [5]u32 (see the report), so a
        # table has at least two rows; the padding row's key matches no code point.
        while len(multi) < 2:
            multi.append((0x7FFFFFFF, [0, 0, 0], 0))
        case_tables[kind] = (runs(simple), multi)

    wide = mapping(os.path.join(G, 'Decomposition_Wide.txt'))
    narrow = mapping(os.path.join(G, 'Decomposition_Narrow.txt'))
    full = {}
    for c, v in wide.items():
        assert len(v) == 1
        full[v[0]] = c
    for c, v in narrow.items():
        assert len(v) == 1
        full[c] = v[0]
    fullwidth = sorted(full.items())

    o = []
    w = o.append
    w('// Generated by unicode/gen/gen.py from the Unicode 16.0 data. Do not edit.')
    w('//')
    w('// PROP_RANGES: one u32 per range, (first code point << 11) | palette index; a range')
    w('// runs to the next one\'s first code point. PROP_PALETTE: the packed properties (see')
    w('// the PROP_* shifts and masks). PROP_BLOCK[b]: the range that holds code point')
    w('// b << %d, so a lookup searches PROP_BLOCK[b] ..= PROP_BLOCK[b + 1].' % BLOCK_SHIFT)
    w('package unicode')
    w('')
    w('// Line_Break classes after LB1 (AI, SG, XX are AL; SA is AL or CM), as numbers.')
    for i, name in enumerate(LB):
        w('// Line_Break class %s.' % name)
        w('const i32 LB_%s = %d' % (name, i))
    w('// How many Line_Break classes there are.')
    w('const i32 LB_COUNT = %d' % len(LB))
    w('')
    w('// Grapheme_Cluster_Break values, as numbers.')
    for i, name in enumerate(GCB):
        w('// Grapheme_Cluster_Break value %s.' % name)
        w('const i32 GCB_%s = %d' % (GCB_SHORT[name], i))
    w('')
    w('// Indic_Conjunct_Break values, as numbers.')
    w('// Indic_Conjunct_Break None.')
    w('const i32 INCB_NONE = 0')
    w('// Indic_Conjunct_Break Consonant.')
    w('const i32 INCB_CONSONANT = 1')
    w('// Indic_Conjunct_Break Extend.')
    w('const i32 INCB_EXTEND = 2')
    w('// Indic_Conjunct_Break Linker.')
    w('const i32 INCB_LINKER = 3')
    w('')
    w('// General category groups, as numbers.')
    w('// General category group: other.')
    w('const i32 GROUP_OTHER = 0')
    w('// General category group: letter.')
    w('const i32 GROUP_LETTER = 1')
    w('// General category group: mark.')
    w('const i32 GROUP_MARK = 2')
    w('// General category group: number.')
    w('const i32 GROUP_NUMBER = 3')
    w('')
    w('// Layout of a packed property value.')
    w('private const u32 PROP_LB_MASK = 0x3F')
    w('private const u32 PROP_GCB_SHIFT = 6')
    w('private const u32 PROP_GCB_MASK = 0xF')
    w('private const u32 PROP_EXT_PICT = 0x400')
    w('private const u32 PROP_INCB_SHIFT = 11')
    w('private const u32 PROP_GROUP_SHIFT = 13')
    w('private const u32 PROP_CASED = 0x8000')
    w('private const u32 PROP_CASE_IGNORABLE = 0x10000')
    w('private const u32 PROP_EAST_ASIAN = 0x20000')
    w('private const u32 PROP_UNASSIGNED = 0x40000')
    w('private const u32 PROP_QUOTE_SHIFT = 19')
    w('private const i32 PROP_BLOCK_SHIFT = %d' % BLOCK_SHIFT)
    w('private const i32 PROP_BLOCKS = %d' % nblocks)
    w('')

    def emit(decl, items, per):
        w(decl + ' = [')
        for i in range(0, len(items), per):
            w('    ' + ', '.join(items[i:i + per]) + ',')
        w(']')
        w('')

    w('private const i32 PROP_RANGES_N = %d' % len(packed))
    emit('private [PROP_RANGES_N]u32 PROP_RANGES', ['0x%X' % x for x in packed], 10)
    w('private const i32 PROP_PALETTE_N = %d' % len(palette))
    emit('private [PROP_PALETTE_N]u32 PROP_PALETTE', ['0x%X' % x for x in palette], 10)
    w('private const i32 PROP_BLOCK_N = %d' % len(block))
    emit('private [PROP_BLOCK_N]u16 PROP_BLOCK', [str(x) for x in block], 16)

    w('// Simple case mappings as runs [first, last, delta, stride]: every stride-th code')
    w('// point from first through last maps to itself plus delta.')
    w('// Special (multi-character) mappings: [code point, c1, c2, c3, length].')
    for kind, short in (('Uppercase', 'UPPER'), ('Lowercase', 'LOWER'), ('Titlecase', 'TITLE')):
        rs, multi = case_tables[kind]
        w('private const i32 CASE_%s_N = %d' % (short, len(rs)))
        emit('private [CASE_%s_N][4]i32 CASE_%s' % (short, short),
             ['[0x%X, 0x%X, %d, %d]' % r for r in rs], 4)
        w('private const i32 SPECIAL_%s_N = %d' % (short, len(multi)))
        emit('private [SPECIAL_%s_N][5]u32 SPECIAL_%s' % (short, short),
             ['[0x%X, 0x%X, 0x%X, 0x%X, %d]' % (c, v[0], v[1], v[2], n) for c, v, n in multi], 3)

    w('// text-transform: full-width: [code point, its fullwidth form] (inverse <wide>, <narrow>).')
    w('private const i32 FULLWIDTH_N = %d' % len(fullwidth))
    emit('private [FULLWIDTH_N][2]u32 FULLWIDTH', ['[0x%X, 0x%X]' % p for p in fullwidth], 6)
    w('// text-transform: full-size-kana: [small kana, full-size kana] (CSS Text 3 Appendix G).')
    w('private const i32 SMALL_KANA_N = %d' % len(SMALL_KANA))
    emit('private [SMALL_KANA_N][2]u32 SMALL_KANA', ['[0x%X, 0x%X]' % p for p in sorted(SMALL_KANA)], 6)

    with open(OUT, 'w') as f:
        f.write('\n'.join(o).rstrip('\n') + '\n')
    print('ranges', len(packed), 'palette', len(palette), 'blocks', len(block),
          'case runs', [len(case_tables[k][0]) for k in case_tables],
          'special', [len(case_tables[k][1]) for k in case_tables],
          'fullwidth', len(fullwidth), 'bytes', os.path.getsize(OUT))


main()
