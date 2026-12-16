#!/usr/bin/env python3
"""A line-by-line Python mirror of unicode/*.dado, run against the generated tables.dado
and Unicode 16.0's LineBreakTest and GraphemeBreakTest (from the npm package
ucd-full@16.0.1). It checks the tables and the algorithms without building Dado code;
keep it in step with linebreak.dado, grapheme.dado and props.dado.

usage: python3 -I unicode/gen/mirror_check.py <ucd-full package dir> [--cases]
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = os.path.join(os.path.dirname(HERE), 'tables.dado')

src = open(TABLES).read()
C = {}
for m in re.finditer(r'^(?:private )?const (?:i32|u32) (\w+) = (\w+)$', src, re.M):
    C[m.group(1)] = int(m.group(2), 0)


def array(name):
    m = re.search(r' ' + name + r' = \[\n(.*?)\n\]', src, re.S)
    body = m.group(1)
    if '[' in body:
        return [[int(x, 0) for x in row.split(',')] for row in re.findall(r'\[([^\]]*)\]', body)]
    return [int(x, 0) for x in body.replace('\n', ' ').split(',') if x.strip()]


RANGES = array('PROP_RANGES')
PALETTE = array('PROP_PALETTE')
BLOCK = array('PROP_BLOCK')
CASE = {k: array('CASE_' + k) for k in ('UPPER', 'LOWER', 'TITLE')}
SPECIAL = {k: array('SPECIAL_' + k) for k in ('UPPER', 'LOWER', 'TITLE')}
G = lambda n: C[n]
LBN = {k[3:]: v for k, v in C.items() if k.startswith('LB_') and k != 'LB_COUNT'}
GCBN = {k[4:]: v for k, v in C.items() if k.startswith('GCB_')}


def props(cp):
    c = cp
    if c < 0 or c > 0x10FFFF:
        c = 0xFFFD
    b = c >> C['PROP_BLOCK_SHIFT']
    lo, hi = BLOCK[b], BLOCK[b + 1]
    key = (c << 11) | 0x7FF
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if RANGES[mid] <= key:
            lo = mid
        else:
            hi = mid - 1
    return PALETTE[RANGES[lo] & 0x7FF]


def bit(c):
    return 1 << c


def in_set(c, s):
    return (bit(c) & s) != 0


L = LBN


class U:
    pass


def lb_units(cps, opt):
    word_break, line_break = opt
    u = []
    letters = bit(L['AL']) | bit(L['HL']) | bit(L['NU']) | bit(L['AK']) | bit(L['AP']) | bit(L['AS'])
    hard = bit(L['BK']) | bit(L['CR']) | bit(L['LF']) | bit(L['NL']) | bit(L['SP']) | bit(L['ZW'])
    for cp in cps:
        pr = props(cp)
        c = pr & C['PROP_LB_MASK']
        if c == L['CJ']:
            c = L['NS'] if line_break == 'strict' else L['ID']
        if word_break == 'break-all' and in_set(c, letters):
            g = (pr >> C['PROP_GROUP_SHIFT']) & 3
            if g in (1, 3):
                c = L['ID']
        x = U()
        x.cp, x.props, x.cls, x.eff, x.absorbed = cp, pr, c, c, False
        if c == L['CM'] or c == L['ZWJ']:
            k = len(u)
            if k > 0 and not in_set(u[k - 1].eff, hard):
                x.eff = u[k - 1].eff
                x.absorbed = True
            else:
                x.eff = L['AL']
        u.append(x)
    return u


def lb_prev(u, k):
    j = k - 1
    while j >= 0 and u[j].absorbed:
        j -= 1
    return j


def lb_next(u, k):
    j = k + 1
    while j < len(u) and u[j].absorbed:
        j += 1
    return j if j < len(u) else -1


def skip_sp(u, j):
    q = j
    while q >= 0 and u[q].eff == L['SP']:
        q = lb_prev(u, q)
    return q


ea = lambda x: (x.props & C['PROP_EAST_ASIAN']) != 0
pi = lambda x: ((x.props >> C['PROP_QUOTE_SHIFT']) & 3) == 1
pf = lambda x: ((x.props >> C['PROP_QUOTE_SHIFT']) & 3) == 2
dotted = lambda x: x.cp == 0x25CC
aksara = lambda x: x.eff in (L['AK'], L['AS']) or dotted(x)


def cjk(x):
    return ea(x) or x.eff in (L['ID'], L['H2'], L['H3'], L['JL'], L['JV'], L['JT'])


def css_allows(u, p, k, opt):
    lb = opt[1]
    if lb == 'strict':
        return False
    a, b = u[p], u[k]
    if b.cp in (0x2010, 0x2013, 0x301C, 0x30A0) and cjk(a):
        return True
    if lb != 'loose':
        return False
    if a.eff == L['ID']:
        if b.cp in (0x3005, 0x303B, 0x309D, 0x309E, 0x30FD, 0x30FE):
            return True
        if b.eff == L['IN']:
            return True
    if cjk(a):
        if b.cp in (0x30FB, 0xFF1A, 0xFF1B, 0xFF65, 0x203C, 0x2047, 0x2048, 0x2049, 0xFF01, 0xFF1F):
            return True
        if b.eff == L['PO'] and ea(b):
            return True
    if a.eff == L['PR'] and ea(a) and cjk(b):
        return True
    return False


NONE, ALLOWED, MANDATORY = 0, 1, 2


def S(*names):
    v = 0
    for n in names:
        v |= bit(L[n])
    return v


def decide(u, k, opt):
    a0, b0 = u[k - 1].cls, u[k].cls
    if a0 == L['BK']:
        return MANDATORY
    if a0 == L['CR'] and b0 == L['LF']:
        return NONE
    if a0 in (L['CR'], L['LF'], L['NL']):
        return MANDATORY
    if in_set(b0, S('BK', 'CR', 'LF', 'NL')):
        return NONE
    if b0 in (L['SP'], L['ZW']):
        return NONE
    j = k - 1
    while j >= 0 and u[j].cls == L['SP']:
        j -= 1
    if j >= 0 and u[j].cls == L['ZW']:
        return ALLOWED
    if a0 == L['ZWJ']:
        return NONE
    if u[k].absorbed:
        return NONE
    p = lb_prev(u, k)
    A, B = u[p].eff, u[k].eff
    if A == L['WJ'] or B == L['WJ']:
        return NONE
    if A == L['GL']:
        return NONE
    if B == L['GL'] and not in_set(A, S('SP', 'BA', 'HY')):
        return NONE
    if css_allows(u, p, k, opt):
        return ALLOWED
    if in_set(B, S('CL', 'CP', 'EX', 'SY')):
        return NONE
    q = skip_sp(u, p)
    if q >= 0 and u[q].eff == L['OP']:
        return NONE
    if q >= 0 and u[q].eff == L['QU'] and pi(u[q]):
        r = lb_prev(u, q)
        if r < 0 or in_set(u[r].eff, S('BK', 'CR', 'LF', 'NL', 'OP', 'QU', 'GL', 'SP', 'ZW')):
            return NONE
    nx = lb_next(u, k)
    if B == L['QU'] and pf(u[k]):
        if nx < 0 or in_set(u[nx].eff, S('SP', 'GL', 'WJ', 'CL', 'QU', 'CP', 'EX', 'IS', 'SY', 'BK', 'CR', 'LF', 'NL', 'ZW')):
            return NONE
    if A == L['SP'] and B == L['IS'] and nx >= 0 and u[nx].eff == L['NU']:
        return ALLOWED
    if B == L['IS']:
        return NONE
    if B == L['NS'] and q >= 0 and u[q].eff in (L['CL'], L['CP']):
        return NONE
    if B == L['B2'] and q >= 0 and u[q].eff == L['B2']:
        return NONE
    if A == L['SP']:
        return ALLOWED
    if B == L['QU'] and not pi(u[k]):
        return NONE
    if A == L['QU'] and not pf(u[p]):
        return NONE
    if B == L['QU']:
        if not ea(u[p]):
            return NONE
        if nx < 0 or not ea(u[nx]):
            return NONE
    if A == L['QU']:
        if not ea(u[k]):
            return NONE
        r = lb_prev(u, p)
        if r < 0 or not ea(u[r]):
            return NONE
    if A == L['CB'] or B == L['CB']:
        return ALLOWED
    if (A == L['HY'] or u[p].cp == 0x2010) and B == L['AL']:
        r = lb_prev(u, p)
        if r < 0 or in_set(u[r].eff, S('BK', 'CR', 'LF', 'NL', 'SP', 'ZW', 'CB', 'GL')):
            return NONE
    if B in (L['BA'], L['HY'], L['NS']) or A == L['BB']:
        return NONE
    if (A == L['HY'] or (A == L['BA'] and not ea(u[p]))) and B != L['HL']:
        r = lb_prev(u, p)
        if r >= 0 and u[r].eff == L['HL']:
            return NONE
    if A == L['SY'] and B == L['HL']:
        return NONE
    if B == L['IN']:
        return NONE
    alhl = S('AL', 'HL')
    if (in_set(A, alhl) and B == L['NU']) or (A == L['NU'] and in_set(B, alhl)):
        return NONE
    ideo = S('ID', 'EB', 'EM')
    if (A == L['PR'] and in_set(B, ideo)) or (in_set(A, ideo) and B == L['PO']):
        return NONE
    prpo = S('PR', 'PO')
    if (in_set(A, prpo) and in_set(B, alhl)) or (in_set(A, alhl) and in_set(B, prpo)):
        return NONE
    syis = S('SY', 'IS')
    if in_set(B, prpo):
        r = p
        if u[r].eff in (L['CL'], L['CP']):
            r = lb_prev(u, r)
        while r >= 0 and in_set(u[r].eff, syis):
            r = lb_prev(u, r)
        if r >= 0 and u[r].eff == L['NU']:
            return NONE
    if in_set(A, prpo):
        if B == L['NU']:
            return NONE
        if B == L['OP'] and nx >= 0:
            if u[nx].eff == L['NU']:
                return NONE
            if u[nx].eff == L['IS']:
                nx2 = lb_next(u, nx)
                if nx2 >= 0 and u[nx2].eff == L['NU']:
                    return NONE
    if B == L['NU']:
        if A == L['HY'] or A == L['IS']:
            return NONE
        r = p
        while r >= 0 and in_set(u[r].eff, syis):
            r = lb_prev(u, r)
        if r >= 0 and u[r].eff == L['NU']:
            return NONE
    if A == L['JL'] and in_set(B, S('JL', 'JV', 'H2', 'H3')):
        return NONE
    if A in (L['JV'], L['H2']) and B in (L['JV'], L['JT']):
        return NONE
    if A in (L['JT'], L['H3']) and B == L['JT']:
        return NONE
    korean = S('JL', 'JV', 'JT', 'H2', 'H3')
    if (in_set(A, korean) and B == L['PO']) or (A == L['PR'] and in_set(B, korean)):
        return NONE
    if in_set(A, alhl) and in_set(B, alhl):
        return NONE
    if A == L['AP'] and aksara(u[k]):
        return NONE
    if aksara(u[p]) and B in (L['VF'], L['VI']):
        return NONE
    if A == L['VI'] and (B == L['AK'] or dotted(u[k])):
        r = lb_prev(u, p)
        if r >= 0 and aksara(u[r]):
            return NONE
    if aksara(u[p]) and aksara(u[k]) and nx >= 0 and u[nx].eff == L['VF']:
        return NONE
    if A == L['IS'] and in_set(B, alhl):
        return NONE
    alnu = alhl | bit(L['NU'])
    if in_set(A, alnu) and B == L['OP'] and not ea(u[k]):
        return NONE
    if A == L['CP'] and not ea(u[p]) and in_set(B, alnu):
        return NONE
    if A == L['RI'] and B == L['RI']:
        count = 0
        r = p
        while r >= 0 and u[r].eff == L['RI']:
            count += 1
            r = lb_prev(u, r)
        if count % 2 == 1:
            return NONE
    if B == L['EM']:
        if A == L['EB']:
            return NONE
        if (u[p].props & C['PROP_EXT_PICT']) and (u[p].props & C['PROP_UNASSIGNED']):
            return NONE
    return ALLOWED


def keep_all_unit(x):
    if in_set(x.eff, S('NU', 'AL', 'ID', 'HL')):
        return True
    return ((x.props >> C['PROP_GROUP_SHIFT']) & 3) in (1, 3)


def line_breaks(text, opt=('normal', 'normal')):
    """Answers {byte offset: Break} like line_breaks, for every offset 0..len."""
    data = text.encode('utf-8')
    offs = []
    cps = []
    at = 0
    for ch in text:
        offs.append(at)
        cps.append(ord(ch))
        at += len(ch.encode('utf-8'))
    n = len(data)
    out = [NONE] * (n + 1)
    if n == 0:
        return out
    u = lb_units(cps, opt)
    for k in range(1, len(u)):
        out[offs[k]] = decide(u, k, opt)
    out[n] = MANDATORY
    if opt[1] == 'anywhere':
        for b in grapheme_boundaries(cps, offs, n)[1:-1]:
            if out[b] != MANDATORY:
                out[b] = ALLOWED
    elif opt[0] == 'keep-all':
        for k in range(1, len(u)):
            if u[k].absorbed or out[offs[k]] != ALLOWED:
                continue
            p = lb_prev(u, k)
            if keep_all_unit(u[p]) and keep_all_unit(u[k]):
                out[offs[k]] = NONE
    return out


GC = GCBN


def gcb(pr):
    return (pr >> C['PROP_GCB_SHIFT']) & C['PROP_GCB_MASK']


def incb_step(state, pr):
    v = (pr >> C['PROP_INCB_SHIFT']) & 3
    if v == 1:
        return 1
    if state != 0 and v == 3:
        return 2
    if state != 0 and v == 2:
        return state
    return 0


def emoji_step(state, pr, g):
    if pr & C['PROP_EXT_PICT']:
        return 1
    if state == 1 and g == GC['EXTEND']:
        return 1
    if state == 1 and g == GC['ZWJ']:
        return 2
    return 0


def gboundary(prev, cur, cp, incb, emoji, ri):
    if prev == GC['CR'] and cur == GC['LF']:
        return False
    if prev in (GC['CONTROL'], GC['CR'], GC['LF']):
        return True
    if cur in (GC['CONTROL'], GC['CR'], GC['LF']):
        return True
    if prev == GC['L'] and cur in (GC['L'], GC['V'], GC['LV'], GC['LVT']):
        return False
    if prev in (GC['LV'], GC['V']) and cur in (GC['V'], GC['T']):
        return False
    if prev in (GC['LVT'], GC['T']) and cur == GC['T']:
        return False
    if cur in (GC['EXTEND'], GC['ZWJ'], GC['SPACING_MARK']):
        return False
    if prev == GC['PREPEND']:
        return False
    if incb == 2 and ((cp >> C['PROP_INCB_SHIFT']) & 3) == 1:
        return False
    if prev == GC['ZWJ'] and emoji == 2 and (cp & C['PROP_EXT_PICT']):
        return False
    if prev == GC['RI'] and cur == GC['RI'] and ri % 2 == 1:
        return False
    return True


def next_boundary(cps, i):
    """Index of the next boundary after code point index i."""
    n = len(cps)
    pp = props(cps[i])
    prev = gcb(pp)
    pos = i + 1
    incb = incb_step(0, pp)
    emoji = emoji_step(0, pp, prev)
    ri = 1 if prev == GC['RI'] else 0
    while pos < n:
        cp = props(cps[pos])
        cur = gcb(cp)
        if gboundary(prev, cur, cp, incb, emoji, ri):
            return pos
        incb = incb_step(incb, cp)
        emoji = emoji_step(emoji, cp, cur)
        ri = ri + 1 if cur == GC['RI'] else 0
        prev = cur
        pos += 1
    return n


def grapheme_boundaries(cps, offs, nbytes):
    out = [0]
    i = 0
    while i < len(cps):
        i = next_boundary(cps, i)
        out.append(offs[i] if i < len(cps) else nbytes)
    return out


def parse_test(line):
    toks = line.split()
    cps = []
    brk = []
    for t in toks:
        if t in ('×', '÷'):
            brk.append(t == '÷')
        else:
            cps.append(int(t, 16))
    return cps, brk


def run_official(ucd):
    t = json.load(open(os.path.join(ucd, 'auxiliary', 'LineBreakTest.json')))['LineBreakTest']
    bad = 0
    for line in t:
        cps, brk = parse_test(line)
        text = ''.join(chr(c) for c in cps)
        if any(0xD800 <= c <= 0xDFFF for c in cps):
            continue
        out = line_breaks(text, ('normal', 'strict'))  # strict = untailored UAX #14
        offs = [0]
        for c in cps:
            offs.append(offs[-1] + len(chr(c).encode('utf-8')))
        got = [out[o] != NONE for o in offs[1:]]
        if got != brk[1:]:
            bad += 1
            if bad <= 15:
                print('LB FAIL', line, 'got', ''.join('÷' if g else '×' for g in got))
    print('LineBreakTest', len(t), 'failures', bad)
    t = json.load(open(os.path.join(ucd, 'auxiliary', 'GraphemeBreakTest.json')))['GraphemeBreakTest']
    bad = 0
    for line in t:
        cps, brk = parse_test(line)
        want = [i for i, b in enumerate(brk) if b]
        got = [0]
        i = 0
        while i < len(cps):
            i = next_boundary(cps, i)
            got.append(i)
        if got != want:
            bad += 1
            if bad <= 15:
                print('GB FAIL', line, 'got', got)
    print('GraphemeBreakTest', len(t), 'failures', bad)


if __name__ == '__main__':
    run_official(sys.argv[1])
