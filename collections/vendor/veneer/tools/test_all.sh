#!/bin/sh
# Every test suite, the demo sessions, and the Chrome golden comparison.
# usage: tools/test_all.sh   (from collections/vendor/veneer)
# CCOPT: the C compiler option passed to dado (empty: dado's own; `--cc gcc` for gcc).
# DADO_CFLAGS / DADO_LDFLAGS: where raylib, FreeType, HarfBuzz and fontconfig are, when not
# on the system paths. The sokol programs link the real libGL: SOKOL_LDFLAGS is their
# DADO_LDFLAGS, and must not put a stub libGL of a headless raylib build on the library path.
SOKOL_LDFLAGS="${SOKOL_LDFLAGS:-$DADO_LDFLAGS}"
CCOPT="${CCOPT-}"
fail=0

# run_tests <package> [DADO_LDFLAGS for it]
run_tests() {
    if [ -n "$2" ]; then
        r=$(DADO_LDFLAGS="$2" dado test "$1" $CCOPT --no-update-check 2>&1 | grep -E '^[0-9]+ passed|no test files' | tail -1)
    else
        r=$(dado test "$1" $CCOPT --no-update-check 2>&1 | grep -E '^[0-9]+ passed|no test files' | tail -1)
    fi
    case "$r" in
        *" 0 failed"*|*"no test"*|"") printf '%-28s %s\n' "$1" "${r:-no tests}";;
        *) printf '%-28s %s  <-- FAIL\n' "$1" "$r"; fail=1;;
    esac
}

# build <program> [DADO_LDFLAGS for it]
build() {
    if [ -n "$2" ]; then
        DADO_LDFLAGS="$2" dado build "$1" $CCOPT --no-update-check >/dev/null 2>&1 || { echo "build $1 FAILED"; fail=1; }
    else
        dado build "$1" $CCOPT --no-update-check >/dev/null 2>&1 || { echo "build $1 FAILED"; fail=1; }
    fi
}

for p in base diag resources images fonts raster svg canvas anim css/fontface css/syntax css/props css/values css/color css/selectors css/computed css/counters \
         unicode styletree style layout paint text textsys/linux masks textcache \
         backends/raylib backends/raylib/live_input forms editing dom script/js script/dados live .; do
    run_tests "$p"
done
for p in backends/sokol backends/sokol/live_input; do
    run_tests "$p" "$SOKOL_LDFLAGS"
done

for t in tools/snap tools/anim_snap tools/view tools/bench tools/bench_canvas canvas/api/seamcheck examples/todo examples/dashboard; do
    build "$t"
done
for t in tools/snap_sokol examples/dashboard_sokol; do
    build "$t" "$SOKOL_LDFLAGS"
done

rm -rf build/session && mkdir -p build/session
./build/examples/todo --session build/session 2>&1 | grep -E 'failure' || { echo "todo session FAILED"; fail=1; }

# The dashboard's 26-step session and its final checks: the last line reads
# "dashboard: R restyles, L layouts, N failure(s)"; anything but 0 fails.
rm -rf build/dash && mkdir -p build/dash
r=$(./build/examples/dashboard --session build/dash 2>&1 | grep -E 'failure\(s\)' | tail -1)
case "$r" in
    *" 0 failure(s)"*) echo "dashboard session: $r";;
    *) echo "dashboard session FAILED: ${r:-no summary line}"; fail=1;;
esac

tools/oracle/run_all.sh 2>&1 | tail -1
exit $fail
