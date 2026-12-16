#!/bin/sh
# Render every tests/pages/*.html with snap and compare boxes with Chrome's.
# usage: tools/oracle/run_all.sh [filter]   (run from the project root, after `dado build tools/snap`)
out=build/golden; mkdir -p "$out"
pass=0; fail=0; crash=0
for p in tests/pages/*${1}*.html; do
    n=$(basename "$p" .html)
    if ! timeout 60 ${SNAP:-./build/tools/snap} "$p" "$out/$n.png" 800 600 "$out/$n.jsonl" > "$out/$n.diag" 2>&1; then
        echo "CRASH $n: $(grep -v '^INFO' "$out/$n.diag" | tail -2 | tr '\n' ' ')"; crash=$((crash+1)); continue
    fi
    r=$(python3 -I tools/oracle/compare.py "$out/$n.jsonl" "tests/expected/$n.json" --tol 1.0)
    case "$r" in ok*) pass=$((pass+1));; *) fail=$((fail+1));; esac
    echo "$n: $r"
done
echo "== $pass ok, $fail differ, $crash crashed"
