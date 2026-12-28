#!/bin/sh
# Runs the passes' programs on the real runtime.   tools/scriptir/real.sh [NAME...]   NAIVE=1
# The runtime is a copy with `heap.SEPARATE` on, so the address sanitizer sees every block, and,
# (tools/scriptir/inject.py).
set -u
here=$(cd "$(dirname "$0")" && pwd -P)
root=$(cd "$here/../.." && pwd -P)
work=${DADO_BUILD_DIR:-$root/build/scriptir}
mkdir -p "$work"
export DADO_BUILD_DIR="$work/driver"
"$root/dado" build "$here" -o "$work/scriptir" >"$work/driver.log" 2>&1 || { cat "$work/driver.log"; exit 2; }
python3 -I "$here/inject.py" "$root/collections" "$work/collections" || exit 2
[ $# -gt 0 ] || set -- $(cd "$here/real" && ls *.dado | sed 's/\.dado$//')
mode=
[ -n "${NAIVE:-}" ] && mode=naive
bad=0
for name in "$@"; do
    d="$work/real-$name"
    mkdir -p "$d/pkg"
    cp "$here/real/$name.dado" "$d/pkg/"
    if ! "$root/dado" check "$d/pkg" >"$d/check.log" 2>&1; then echo "FAIL $name: dado check"; grep -v WRN0803 "$d/check.log" | head -20; bad=1; continue; fi
    if ! "$work/scriptir" "$work/collections" "$d/pkg" "$d/out.c" $mode 2>"$d/pass.log"; then echo "FAIL $name: passes"; head -20 "$d/pass.log"; bad=1; continue; fi
    if ! gcc -g -O1 -w -fsanitize=address,undefined -fno-sanitize-recover=all "$d/out.c" -o "$d/prog" -lm >"$d/cc.log" 2>&1; then echo "FAIL $name: cc"; head -20 "$d/cc.log"; bad=1; continue; fi
    "$d/prog" >"$d/got" 2>"$d/err"
    code=$?
    if [ $code -ne 0 ]; then echo "FAIL $name: exit $code"; tail -5 "$d/got"; head -30 "$d/err"; bad=1; continue; fi
    want="$here/real/$name.out"
    # Without elision nothing is updated in place, which `name.naive.out` says.
    [ -n "$mode" ] && [ -f "$here/real/$name.naive.out" ] && want="$here/real/$name.naive.out"
    if ! diff "$want" "$d/got" >"$d/diff"; then echo "FAIL $name: output"; head -20 "$d/diff"; bad=1; continue; fi
    echo "ok $name  $(sed -n 's/^scriptir: //p' "$d/pass.log")"
done
exit $bad
