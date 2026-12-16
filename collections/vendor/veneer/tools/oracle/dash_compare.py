"""Compare the dashboard session's Chrome frames with the native ones.

usage: python3 -I dash_compare.py <chrome_dir> <native_dir> [--out DIR] [--shifts N]

For every step-NN-*.png present in chrome_dir (written by dash_session.mjs):
  - mean absolute difference (0..255, over R, G and B) and the % of pixels whose
    largest channel difference is over 40;
  - DIR/step-NN-*.diff.png: Chrome dimmed to 25% grey, with pixels over 40 in red
    and pixels over 10 in orange;
  - the diff regions: the bounding boxes of clusters of differing 8x8 cells;
  - box shifts: for each element box in the step's .json (visible, at least
    16x12, with an id or a class), the (dx, dy) in -6..6 that best aligns
    Chrome's crop with the native frame, reported when it is not (0, 0) and
    clearly better than no shift. A shift means the native box sits dx/dy px
    away from Chrome's.
"""
import json
import os
import sys

import numpy as np
from PIL import Image


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.int16)


def regions(mask, cell=8, gap=2):
    h, w = mask.shape
    gh, gw = (h + cell - 1) // cell, (w + cell - 1) // cell
    pad = np.zeros((gh * cell, gw * cell), bool)
    pad[:h, :w] = mask
    g = pad.reshape(gh, cell, gw, cell).sum(axis=(1, 3)) >= 2
    seen = np.zeros_like(g)
    out = []
    for y in range(gh):
        for x in range(gw):
            if not g[y, x] or seen[y, x]:
                continue
            stack = [(y, x)]
            seen[y, x] = True
            y0 = y1 = y
            x0 = x1 = x
            n = 0
            while stack:
                cy, cx = stack.pop()
                n += 1
                y0, y1, x0, x1 = min(y0, cy), max(y1, cy), min(x0, cx), max(x1, cx)
                for ny in range(cy - gap, cy + gap + 1):
                    for nx in range(cx - gap, cx + gap + 1):
                        if 0 <= ny < gh and 0 <= nx < gw and g[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            px = int(mask[y0 * cell:(y1 + 1) * cell, x0 * cell:(x1 + 1) * cell].sum())
            out.append((px, x0 * cell, y0 * cell, (x1 - x0 + 1) * cell, (y1 - y0 + 1) * cell))
    out.sort(reverse=True)
    return out


def label(b):
    s = b['tag']
    if b.get('elid'):
        s += '#' + b['elid']
    if b.get('cls'):
        s += '.' + '.'.join(b['cls'].split()[:2])
    return s


def visible_boxes(info):
    out, hidden = [], None
    for b in info['boxes']:
        if hidden is not None and b['depth'] > hidden:
            continue
        hidden = None
        if b['display'] == 'none':
            hidden = b['depth']
            continue
        out.append(b)
    return out


def shifts(c, n, info, limit):
    H, W = c.shape[:2]
    res, seen = [], set()
    R = 6
    for b in visible_boxes(info):
        if not (b.get('elid') or b.get('cls')) or b.get('visibility') == 'hidden':
            continue
        x, y, w, h = b['rect']
        x0, y0, x1, y1 = int(round(x)), int(round(y)), int(round(x + w)), int(round(y + h))
        x0, y0, x1, y1 = max(x0, R), max(y0, R), min(x1, W - R), min(y1, H - R)
        if x1 - x0 < 16 or y1 - y0 < 12 or (x1 - x0) * (y1 - y0) > 400 * 300:
            continue
        key = (x0, y0, x1, y1)
        if key in seen:
            continue
        seen.add(key)
        cc = c[y0:y1, x0:x1]
        if cc.std() < 8:
            continue
        base = np.abs(n[y0:y1, x0:x1] - cc).mean()
        if base < 1.0:
            continue
        best = (base, 0, 0)
        for dy in range(-R, R + 1):
            for dx in range(-R, R + 1):
                if dx == 0 and dy == 0:
                    continue
                d = np.abs(n[y0 + dy:y1 + dy, x0 + dx:x1 + dx] - cc).mean()
                if d < best[0]:
                    best = (d, dx, dy)
        if (best[1] or best[2]) and best[0] < base * 0.6 and base - best[0] > 1.5:
            res.append((base - best[0], label(b), [x0, y0, x1 - x0, y1 - y0], best[1], best[2], base, best[0]))
    res.sort(reverse=True)
    return res[:limit]


def main():
    args = sys.argv[1:]
    out_dir, nshift = None, 12
    pos = []
    i = 0
    while i < len(args):
        if args[i] == '--out':
            out_dir = args[i + 1]
            i += 2
        elif args[i] == '--shifts':
            nshift = int(args[i + 1])
            i += 2
        else:
            pos.append(args[i])
            i += 1
    if len(pos) != 2:
        print(__doc__)
        sys.exit(2)
    cdir, ndir = pos
    out_dir = out_dir or os.path.join(cdir, 'diff')
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for f in sorted(os.listdir(cdir)):
        if not (f.startswith('step-') and f.endswith('.png')) or f.endswith('.diff.png'):
            continue
        stem = f[:-4]
        npath = os.path.join(ndir, f)
        if not os.path.exists(npath):
            print(f'{stem}: no native frame')
            rows.append((stem, None, None))
            continue
        c, n = load(os.path.join(cdir, f)), load(npath)
        if c.shape != n.shape:
            print(f'{stem}: size differs {c.shape} vs {n.shape}')
            continue
        d = np.abs(c - n)
        mx = d.max(axis=2)
        mean = float(d.mean())
        big = mx > 40
        pct = 100.0 * float(big.mean())
        rows.append((stem, mean, pct))
        vis = (c.mean(axis=2, keepdims=True) * 0.25 + 150).repeat(3, axis=2)
        vis[mx > 10] = (255, 170, 60)
        vis[big] = (230, 0, 0)
        Image.fromarray(vis.clip(0, 255).astype(np.uint8)).save(os.path.join(out_dir, stem + '.diff.png'))
        print(f'{stem}: mean {mean:.2f}, >40 {pct:.2f}%')
        for px, x, y, w, h in regions(big)[:8]:
            print(f'    region {px:6d} px  at {x},{y} {w}x{h}')
        jpath = os.path.join(cdir, stem + '.json')
        if os.path.exists(jpath):
            with open(jpath) as fh:
                info = json.load(fh)
            for gain, lab, r, dx, dy, b0, b1 in shifts(c, n, info, nshift):
                print(f'    shift {lab} {r}: native at dx={dx:+d} dy={dy:+d} (diff {b0:.1f} -> {b1:.1f})')
    good = [r for r in rows if r[1] is not None]
    if good:
        print(f'== {len(good)} steps: mean of means {sum(r[1] for r in good) / len(good):.2f}, '
              f'worst {max(good, key=lambda r: r[1])[0]}')


if __name__ == '__main__':
    main()
