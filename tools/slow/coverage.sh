#!/bin/sh
# One line per case of tests/cases that has scripts and no JavaScript: equal, refused (the first
# reason) or wrong. `tools/slow/coverage.sh [REPORT]`, the report `build/slow/coverage.txt` by
# default; run it under `flock /tmp/vm-build.lock`. SLOW_BIN names a built driver.
set -u
here=$(cd "$(dirname "$0")" && pwd -P)
root=$(cd "$here/../.." && pwd -P)
work=${DADO_BUILD_DIR:-$root/build/slow}
report=${1:-$work/coverage.txt}
mkdir -p "$work"
export DADO_BUILD_DIR="$work"
if [ -z "${SLOW_BIN:-}" ]; then
    DADO_BUILD_DIR="$work/driver" "$root/dado" build "$here" -o "$work/slow" >"$work/driver.log" 2>&1 || { cat "$work/driver.log"; exit 2; }
    SLOW_BIN=$work/slow
fi
export SLOW_BIN
rows="$work/coverage.rows"
: >"$rows"
cd "$root/tests/cases" || exit 2
for c in *.dados *.dado */; do
    c=${c%/}
    case "$c" in neg_* | *javascript* | *_js_*) continue ;; esac
    if [ -d "$c" ]; then
        files=$(find "$c" -type f)
        ls "$c"/*.dados "$c"/*/*.dados >/dev/null 2>&1 || grep -qs 'script_vm\|script_new\|script_load' $files || continue
    else
        files=$c
        case "$c" in *.dado) grep -q '#script_vm\|#script_new\|#script_load' "$c" || continue ;; esac
    fi
    grep -qs 'globalThis\|foreign *"[^"]*\.m\?js"' $files && continue
    out=$(timeout 300 "$here/run.sh" "$root/tests/cases/$c" 2>&1)
    s=$?
    first=$(printf '%s\n' "$out" | head -1)
    case "$first" in
    ok\ *) echo "equal|$c|" ;;
    REFUSED\ *) echo "refused|$c|${first#*: }" ;;
    *"QuickJS build"*) echo "no reference|$c|QuickJS does not build it here: $(printf '%s\n' "$out" | grep -m1 '^error')" ;;
    "") echo "wrong|$c|no answer, status $s" ;;
    *) echo "wrong|$c|$(printf '%s\n' "$out" | head -3 | tr '\n|' '  ' | cut -c1-200)" ;;
    esac | tee -a "$rows"
done
{
    echo "# Coverage: tests/cases with scripts and no JavaScript"
    echo
    echo "Written by tools/slow/coverage.sh at $(git -C "$root" log -1 --format=%h)."
    echo
    for k in equal refused wrong "no reference"; do echo "- $k: $(grep -c "^$k|" "$rows")"; done
    echo
    sort -t'|' -k2 "$rows" | while IFS='|' read -r k c why; do echo "- \`$c\`: $k${why:+: $why}"; done
} >"$report"
sed -n 5,9p "$report"
