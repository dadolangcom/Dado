"""Compare a native render of a page with canvases against Chrome's, pixel by pixel.

usage: python3 -I canvas_compare.py <native.png> <chrome.png> [--json expected.json]
                                    [--rect x,y,w,h ...] [--out diff.png] [--max-mean M] [--max-bad P]

For each region — every --rect given, else every <canvas> element box in the
Chrome oracle's JSON (--json, tests/expected/NNN-*.json; its "tag" is
"canvas"), else the whole image — prints:

  mean  mean absolute difference over R, G, B (0..255);
  bad%  % of pixels whose largest channel difference is over 40 even after
        allowing for anti-aliasing: a pixel only counts when no pixel of the
        other image within 1 px (a 3x3 neighbourhood) is within 40 of it, so
        edges placed a fraction of a pixel apart do not count;
  raw%  the same without the neighbourhood (strict).

With --out, writes a diff image (Chrome dimmed to 25% grey, bad pixels red,
pixels over 10 orange). Exits 1 when a region's mean is over --max-mean
(default 6) or its bad% over --max-bad (default 2), else 0.
"""
import json
import sys

import numpy as np
from PIL import Image


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.int16)


def neighbourhood_min_diff(a, b):
    """For each pixel of a, the smallest max-channel difference to b's 3x3 neighbours."""
    h, w, _ = a.shape
    best = np.full((h, w), 255, dtype=np.int16)
    pb = np.pad(b, ((1, 1), (1, 1), (0, 0)), mode='edge')
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            d = np.abs(a - pb[dy:dy + h, dx:dx + w]).max(axis=2)
            best = np.minimum(best, d)
    return best


def compare(nat, chrome):
    d = np.abs(nat - chrome)
    mean = float(d.mean())
    raw = d.max(axis=2) > 40
    # a pixel is bad when it has no close match in the other image's 3x3
    # neighbourhood, in both directions
    bad = (neighbourhood_min_diff(nat, chrome) > 40) | (neighbourhood_min_diff(chrome, nat) > 40)
    n = raw.size
    return mean, 100.0 * bad.sum() / n, 100.0 * raw.sum() / n, bad, d.max(axis=2)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    nat_path, chrome_path = argv[1], argv[2]
    rects = []
    json_path = None
    out = None
    max_mean = 6.0
    max_bad = 2.0
    i = 3
    while i < len(argv):
        a = argv[i]
        if a == '--json':
            json_path = argv[i + 1]
            i += 2
        elif a == '--rect':
            rects.append([int(round(float(v))) for v in argv[i + 1].split(',')])
            i += 2
        elif a == '--out':
            out = argv[i + 1]
            i += 2
        elif a == '--max-mean':
            max_mean = float(argv[i + 1])
            i += 2
        elif a == '--max-bad':
            max_bad = float(argv[i + 1])
            i += 2
        else:
            print(__doc__)
            return 2
    nat = load(nat_path)
    chrome = load(chrome_path)
    h = min(nat.shape[0], chrome.shape[0])
    w = min(nat.shape[1], chrome.shape[1])
    nat = nat[:h, :w]
    chrome = chrome[:h, :w]
    if not rects and json_path:
        with open(json_path) as f:
            boxes = json.load(f)
        for b in boxes:
            if b.get('tag') == 'canvas':
                x, y, bw, bh = b['rect']
                if bw > 0 and bh > 0:
                    rects.append([int(round(x)), int(round(y)), int(round(bw)), int(round(bh))])
    if not rects:
        rects = [[0, 0, w, h]]
    status = 0
    diff_img = None
    if out:
        grey = chrome.mean(axis=2, keepdims=True) * 0.25 + 191
        diff_img = np.repeat(grey, 3, axis=2).astype(np.uint8)
    for (x, y, rw, rh) in rects:
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + rw, w), min(y + rh, h)
        if x1 <= x0 or y1 <= y0:
            continue
        mean, bad, raw, badmask, dmax = compare(nat[y0:y1, x0:x1], chrome[y0:y1, x0:x1])
        verdict = 'ok' if mean <= max_mean and bad <= max_bad else 'DIFFER'
        if verdict != 'ok':
            status = 1
        print(f'rect {x0},{y0},{x1 - x0},{y1 - y0}: mean {mean:.2f}  bad% {bad:.2f}  raw% {raw:.2f}  {verdict}')
        if diff_img is not None:
            region = diff_img[y0:y1, x0:x1]
            region[dmax > 10] = (255, 160, 0)
            region[badmask] = (255, 0, 0)
    if diff_img is not None:
        Image.fromarray(diff_img).save(out)
        print('wrote', out)
    return status


if __name__ == '__main__':
    sys.exit(main(sys.argv))
