#!/bin/sh
# Off means off: with no engine asked for, this checkout's dadoc writes what the old one writes.
#   tools/slow/off-same.sh OLD_DADOC NEW_DADOC [INPUT...]
# Every program of tests/cases, corpus, example and tools by default, and every 13th of them also
# with --release and as a --release web build: what each compiler wrote, said and answered, both
# reading this checkout. Run again, it goes on where it stopped.
set -u
[ $# -ge 2 ] || { echo "usage: off-same.sh OLD_DADOC NEW_DADOC [INPUT...]" >&2; exit 2; }
old=$1
new=$2
shift 2
here=$(cd "$(dirname "$0")" && pwd -P)
root=$(cd "$here/../.." && pwd -P)
work=${OFF_SAME_DIR:-$root/build/offsame}
mkdir -p "$work"
unset DADO_ENGINE DADO_ENGINE_STRICT DADOC_PROBE DADO_SCRIPT_LOG
cd "$root" || exit 2
# Inputs named on the command line are built in all three modes.
every=1
if [ $# -eq 0 ]; then
    every=13
    for x in tests/cases/* corpus/* example/* tools/*; do
        case "$x" in
        *.dado | *.dados) set -- "$@" "$x" ;;
        *) [ -d "$x" ] && [ -n "$(find "$x" -maxdepth 1 -name '*.dado' | head -1)" ] && set -- "$@" "$x" ;;
        esac
    done
fi
done_list=$work/done
[ -f "$done_list" ] || : >"$done_list"
# one DADOC INPUT MODE SIDE: everything written, said and answered, into $work/SIDE.
one() {
    rm -rf "$work/out" "$work/$4"
    mkdir -p "$work/out"
    dadoc=$1 input=$2 mode=$3 side=$4
    case "$mode" in
    dev) set -- --target=x86_64-linux-gnu --sanitize -o "$work/out/p.c" ;;
    release) set -- --target=x86_64-linux-gnu --release -o "$work/out/p.c" ;;
    web) set -- --target=wasm32-unknown-web --release --emit=web -o "$work/out/p" ;;
    esac
    timeout 300 "$dadoc" --collections="$root/collections" --project="$root" --warnings=count \
        "$@" "$input" >"$work/said" 2>&1
    echo "exit $?" >>"$work/said"
    mv "$work/said" "$work/out/said"
    mv "$work/out" "$work/$side"
}
# A `tests/cases` class with a `.run` is no program: its host is written beside a copy of it.
hosted() {
    h=$work/host/$(basename "$1" .dados)
    mkdir -p "$h"
    cp "$1" "$h/"
    python3 "$here/host.py" "${1%.dados}.run" "$h/main.dado" >/dev/null 2>&1
}
# check INPUT MODE
check() {
    x=$1 mode=$2
    case "$x" in
    *.dados) [ -f "${x%.dados}.run" ] && hosted "$x" && x=$work/host/$(basename "$x" .dados) ;;
    esac
    grep -qE "^ok(-c|-script)? $mode $x\$" "$done_list" && return
    one "$old" "$x" "$mode" a
    one "$new" "$x" "$mode" b
    if ! diff -r "$work/a" "$work/b" >/dev/null; then echo "DIFF $mode $x" | tee -a "$done_list"
    elif [ "$(tail -n 1 "$work/a/said")" != "exit 0" ]; then echo "ok $mode $x" >>"$done_list"
    elif grep -rq 'dado_js__' "$work/a"; then echo "ok-script $mode $x" >>"$done_list"
    else echo "ok-c $mode $x" >>"$done_list"
    fi
}
n=0
for input in "$@"; do
    check "$input" dev
    if [ "$every" -eq 1 ] || [ $((n % every)) -eq 0 ]; then
        check "$input" release
        check "$input" web
    fi
    n=$((n + 1))
done
for m in dev release web; do
    echo "off-same $m: $(grep -c "^ok[-a-z]* $m \|^DIFF $m " "$done_list") programs: $(grep -c "^ok-c $m " "$done_list") same without scripts," \
        "$(grep -c "^ok-script $m " "$done_list") same with scripts, $(grep -c "^ok $m " "$done_list") same refusal to build," \
        "$(grep -c "^DIFF $m " "$done_list") differ"
done
! grep -q '^DIFF ' "$done_list"
