#!/bin/sh
# Runs the counting/async experiment on its test programs.
#   tools/scriptir/run.sh [NAME...]     NAIVE=1 keeps every retain/release pair
# Each program: ownership-checked, lowered through the passes, built with ASan and UBSan,
# its output compared with tests/NAME.out, and with node where tests/NAME.js exists.
set -u
here=$(cd "$(dirname "$0")" && pwd -P)
root=$(cd "$here/../.." && pwd -P)
work=${DADO_BUILD_DIR:-$root/build/scriptir}
mkdir -p "$work"
export DADO_BUILD_DIR="$work/driver"
"$root/dado" build "$here" -o "$work/scriptir" >"$work/driver.log" 2>&1 || { cat "$work/driver.log"; exit 2; }
[ $# -gt 0 ] || set -- $(cd "$here/tests" && ls *.dado | sed 's/\.dado$//')
mode=
[ -n "${NAIVE:-}" ] && mode=naive
bad=0
for name in "$@"; do
    d="$work/$name"
    mkdir -p "$d/pkg"
    cp "$here/rt/rt.dado" "$here/tests/$name.dado" "$d/pkg/"
    if ! "$root/dado" check "$d/pkg" >"$d/check.log" 2>&1; then echo "FAIL $name: dado check"; cat "$d/check.log"; bad=1; continue; fi
    if ! "$work/scriptir" "$root/collections" "$d/pkg" "$d/out.c" $mode 2>"$d/pass.log"; then echo "FAIL $name: passes"; head -20 "$d/pass.log"; bad=1; continue; fi
    if ! gcc -g -O1 -w -fsanitize=address,undefined -fno-sanitize-recover=all "$d/out.c" -o "$d/prog" -lm >"$d/cc.log" 2>&1; then echo "FAIL $name: cc"; head -20 "$d/cc.log"; bad=1; continue; fi
    "$d/prog" >"$d/got" 2>"$d/err"
    code=$?
    if [ $code -ne 0 ]; then echo "FAIL $name: exit $code"; head -30 "$d/err"; bad=1; continue; fi
    if ! diff "$here/tests/$name.out" "$d/got" >"$d/diff"; then echo "FAIL $name: output"; head -20 "$d/diff"; bad=1; continue; fi
    note=
    if [ -f "$here/tests/$name.js" ]; then
        if ! node "$here/tests/$name.js" >"$d/node" 2>&1; then echo "FAIL $name: node"; head "$d/node"; bad=1; continue; fi
        # node has no heap counts: its output is ours without the `live=` lines.
        grep -v '^live=' "$d/got" >"$d/got.js"
        if ! diff "$d/node" "$d/got.js" >"$d/diff"; then echo "FAIL $name: node differs"; head -20 "$d/diff"; bad=1; continue; fi
        note=" =node"
    fi
    echo "ok $name$note  $(sed -n 's/^scriptir: //p' "$d/pass.log") $(grep '^appends' "$d/err")"
done
exit $bad
