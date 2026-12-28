#!/usr/bin/env python3
"""What compiled scripts' logs say: tools/slow/log.py FILE... [--top N]"""
import argparse
import collections
import json
import sys


def records(paths):
    bad = 0
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    if r["v"] != 1:
                        raise ValueError
                except (ValueError, KeyError, TypeError):
                    bad += 1
                    continue
                yield r
    if bad:
        print(f"({bad} lines are not records of version 1)", file=sys.stderr)


def table(title, rows, top):
    print(f"\n{title}")
    if not rows:
        print("  none")
    for row in rows[:top]:
        print("  " + row)
    if len(rows) > top:
        print(f"  ... and {len(rows) - top} more")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()
    builds, runs, compares = {}, [], {}
    for r in records(args.files):
        kind = r.get("kind")
        if kind == "build":
            # A program counts as its latest build left it.
            builds[r["package"]] = r
        elif kind == "run":
            runs.append(r)
        elif kind == "compare":
            compares[(r["package"], tuple(r.get("args", [])))] = r

    compiled = sum(b["engine"] == "compiled" for b in builds.values())
    print(f"{len(builds)} programs built: {compiled} compiled, {len(builds) - compiled} on QuickJS; "
          f"{len(runs)} runs of a VM")

    blocked = collections.defaultdict(set)
    example = {}
    for name, b in builds.items():
        for x in b.get("refusals", []):
            blocked[x["construct"]].add(name)
            example.setdefault(x["construct"], x["place"])
    alone = collections.Counter(b["refusals"][0]["construct"] for b in builds.values()
                                if len({x["construct"] for x in b.get("refusals", [])}) == 1)
    order = sorted(blocked, key=lambda c: (-len(blocked[c]), -alone[c], c))
    table("Refusals, by programs blocked (the only reason for so many):",
          [f"{len(blocked[c]):4} ({alone[c]})  {c}" + (f"   e.g. {example[c]}" if example[c] else "")
           for c in order], args.top)

    ends = collections.Counter()
    for r in runs:
        if r["end"] == "signal":
            ends[(r["program"], r["status"], r.get("running", ""), r.get("method", ""))] += 1
    table("Crashes:", [f"{n:4}x  signal {s} in {p or '?'} {c + '.' + m if m else ''}"
                       for (p, s, c, m), n in ends.most_common()], args.top)

    wrong = [c for c in compares.values() if c.get("quickjs_ms") is not None and c["result"] != "same"]
    table("Comparisons that differ:", [f"{c['result']}: {c['package']}" for c in wrong], args.top)
    none = [c for c in compares.values() if c["result"] in ("build failed", "not repeatable", "timeout")]
    table("Comparisons not made:", [f"{c['result']}: {c['package']}" for c in none], args.top)

    leaks = collections.Counter()
    for r in runs:
        for x in r.get("left_by_class", []):
            leaks[(r["program"], x["class"])] = max(leaks[(r["program"], x["class"])], x["n"])
    table("Objects left at a VM's end (0 expected):",
          [f"{n:8}  {c} in {p or '?'}" for (p, c), n in leaks.most_common()], args.top)

    errors = collections.Counter()
    for r in runs:
        for x in r.get("errors", []):
            errors[(x["code"], x["at"], r["program"])] += x["n"]
    table("Failures raised, caught or not:",
          [f"{n:8}  code {c} at {at or '?'}  ({p or '?'})" for (c, at, p), n in errors.most_common()],
          args.top)

    def by_program(key):
        most = {}
        for r in runs:
            if r["program"] not in most or r.get(key, 0) > most[r["program"]].get(key, 0):
                most[r["program"]] = r
        return sorted(most.values(), key=lambda r: -r.get(key, 0))

    table("Longest collection pauses:",
          [f"{r['longest_pause_us'] / 1000:8.2f} ms  (total {r['pause_us'] / 1000:.1f} ms, "
           f"{r['minors'] + r['majors']} collections)  {r['program'] or '?'}"
           for r in by_program("longest_pause_us") if r.get("longest_pause_us", 0)], args.top)
    table("Most time in scripts (one VM's run):",
          [f"{r['script_us'] / 1000:8.1f} ms  {r['calls_in']} calls, peak {r['peak_bytes'] // 1024} KB,"
           f" deepest {r['deepest']}  {r['program'] or '?'}" for r in by_program("script_us")], args.top)
    slower = [c for c in compares.values() if c["result"] == "same" and c.get("compiled_ms")]
    slower.sort(key=lambda c: c["quickjs_ms"] / c["compiled_ms"])
    table("Against QuickJS, whole program, worst first:",
          [f"{c['quickjs_ms'] / c['compiled_ms']:6.2f}x  {c['compiled_ms']:8.1f} ms (QuickJS "
           f"{c['quickjs_ms']:.1f})  {c['package']}" for c in slower], args.top)


main()
