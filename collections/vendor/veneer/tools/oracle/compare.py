"""Compare Veneer's element boxes with Chrome's (the layout oracle).

usage: python3 -I compare.py <ours.jsonl> <chrome.json> [--tol 1.0] [--verbose|-v]

ours.jsonl:  one {"tag","rect"} per element that has fragments, document order
             (written by `snap page.html out.png W H boxes.jsonl`).
chrome.json: written by oracle.mjs.

Elements are matched by walking both lists in document order and pairing equal
tags (Chrome's display:none elements and the contents of <select>s are skipped:
see load_chrome). Prints one summary line, and
with --verbose every box whose edges differ by more than the tolerance.
Exit status: 0 when every matched box is within tolerance, 1 otherwise.
"""
import json
import sys


def load_ours(path):
    out = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def load_chrome(path):
    with open(path) as f:
        boxes = json.load(f)
    # Drop display:none elements and everything inside them (their own computed
    # display may still say "block"), and display:contents elements (no box).
    # Also drop everything inside a <select>: its <option>/<optgroup>/<hr>
    # children are laid out by the select's control island (FORMS.md, "Text
    # inside controls" and "List box"), never as element boxes. Chrome reports
    # them as 0x0 boxes in a drop-down and as rows in a list box; the rows are
    # checked by the pixel comparison, not here.
    out, hidden_depth = [], None
    for b in boxes:
        if hidden_depth is not None and b["depth"] > hidden_depth:
            continue
        hidden_depth = None
        if b["display"] == "none":
            hidden_depth = b["depth"]
            continue
        if b["tag"] == "select":
            hidden_depth = b["depth"]
        if b["display"] == "contents":
            continue
        out.append(b)
    return out


def match(ours, chrome):
    pairs, i, j, skipped_o, skipped_c = [], 0, 0, [], []
    while i < len(ours) and j < len(chrome):
        if ours[i]["tag"] == chrome[j]["tag"]:
            pairs.append((ours[i], chrome[j]))
            i += 1
            j += 1
            continue
        # look ahead a little on each side for the next agreement
        ahead_c = next((k for k in range(j, min(j + 8, len(chrome))) if chrome[k]["tag"] == ours[i]["tag"]), None)
        ahead_o = next((k for k in range(i, min(i + 8, len(ours))) if ours[k]["tag"] == chrome[j]["tag"]), None)
        if ahead_c is not None and (ahead_o is None or ahead_c - j <= ahead_o - i):
            skipped_c.extend(chrome[j:ahead_c])
            j = ahead_c
        elif ahead_o is not None:
            skipped_o.extend(ours[i:ahead_o])
            i = ahead_o
        else:
            skipped_o.append(ours[i])
            skipped_c.append(chrome[j])
            i += 1
            j += 1
    skipped_o.extend(ours[i:])
    skipped_c.extend(chrome[j:])
    return pairs, skipped_o, skipped_c


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    tol = 1.0
    if "--tol" in sys.argv:
        tol = float(sys.argv[sys.argv.index("--tol") + 1])
        args = [a for a in args if a != str(sys.argv[sys.argv.index("--tol") + 1])]
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    ours, chrome = load_ours(args[0]), load_chrome(args[1])
    pairs, so, sc = match(ours, chrome)
    worst, bad = 0.0, []
    for o, c in pairs:
        d = max(abs(a - b) for a, b in zip(o["rect"], c["rect"]))
        worst = max(worst, d)
        if d > tol:
            bad.append((d, o, c))
    status = "ok" if not bad and not so and not sc else "DIFF"
    print(f"{status}: {len(pairs)} matched, {len(bad)} off by > {tol}px (worst {worst:.1f}px), "
          f"unmatched ours {len(so)} chrome {len(sc)}")
    if verbose:
        for d, o, c in sorted(bad, key=lambda t: -t[0])[:25]:
            r1 = ",".join(f"{v:.1f}" for v in o["rect"])
            r2 = ",".join(f"{v:.1f}" for v in c["rect"])
            print(f"  {o['tag']:<10} ours [{r1}]  chrome [{r2}]  Δ{d:.1f}")
        for o in so[:10]:
            print(f"  only ours:   {o['tag']}")
        for c in sc[:10]:
            print(f"  only chrome: {c['tag']} ({c['display']})")
    sys.exit(0 if status == "ok" else 1)


main()
