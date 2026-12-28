#!/bin/sh
# Each case built twice, on QuickJS and compiled, and held to one output, error text and status.
# SLOW_CC and SLOW_SAN name another C compiler and its sanitizers ("" for none, as `zig cc` needs).
#   tools/slow/run.sh [CASE...]          default: tools/slow/{tests,refuse}/* and five tests/cases
# A compiled program is built with ASan and UBSan and must end its VMs with no live object.
# KEEP=1 keeps the work directories of cases that pass.
set -u
here=$(cd "$(dirname "$0")" && pwd -P)
root=$(cd "$here/../.." && pwd -P)
work=${DADO_BUILD_DIR:-$root/build/slow}
# The compiler flags dadoc builds with: without `-ffp-contract=off` arm64 fuses `a*b+c`.
cflags=$(sed -n 's/^CFLAGS_BASE="\(.*\)"$/\1/p' "$root/tools/dado/defaults")
[ -n "$cflags" ] || { echo "no CFLAGS_BASE in tools/dado/defaults"; exit 2; }
mkdir -p "$work"
export DADO_BUILD_DIR="$work/cache"
if [ -z "${SLOW_BIN:-}" ]; then
    "$root/dado" build "$here" -o "$work/slow" >"$work/driver.log" 2>&1 || { cat "$work/driver.log"; exit 2; }
    SLOW_BIN=$work/slow
fi
[ $# -gt 0 ] || set -- "$here"/tests/* "$here"/refuse/* "$root"/tests/cases/dados_scalar.dados "$root"/tests/cases/dados_raise.dados "$root"/tests/cases/dados_int_tiers.dados "$root"/tests/cases/dados_float_conversions.dados "$root"/tests/cases/dados_float_render.dados
bad=0
for c in "$@"; do
    name=$(basename "$(basename "$c" .dados)" .dado)
    host=
    d="$work/case/$name"
    rm -rf "$d"
    mkdir -p "$d/q/$name" "$d/s/$name"
    # A directory is a program; `X.dados` is a `tests/cases` class with its host written from `X.run`.
    # A directory holds a program, or classes alone, whose host is then written from `DIR.run`; a
    # `.dados` file is one class with its `.run`; a `.dado` file is a program by itself.
    case "$c" in
    *.dado) cp "$c" "$d/q/$name/" ;;
    *.dados) cp "$c" "$d/q/$name/"; host="${c%.dados}.run" ;;
    *) cp -r "$c"/. "$d/q/$name/"
       ls "$c"/*.dado >/dev/null 2>&1 && host= || host="${c%/}.run" ;;
    esac
    case "$c" in *.dado) host= ;; esac
    if [ -n "$host" ] && ! python3 "$here/host.py" "$host" "$d/q/$name/main.dado" 2>"$d/host.log"; then echo "FAIL $name: no host: $(tail -1 "$d/host.log")"; bad=1; continue; fi
    cp -r "$d/q/$name"/. "$d/s/$name/"
    # `expected.stdout`: where QuickJS prints otherwise, it is the reference for the output only.
    want=
    [ -d "$c" ] && [ -f "$c/expected.stdout" ] && want=$(cd "$c" && pwd -P)/expected.stdout
    # `refused`: the case is outside what is compiled, and the text is in the refusal.
    if [ -d "$c" ] && [ -f "$c/refused" ]; then
        (cd "$d/s" && "$SLOW_BIN" "$root/collections" "$name" "$d/out.c") >"$d/slow.log" 2>&1
        s=$?
        if [ $s -eq 3 ] && grep -qF -- "$(cat "$c/refused")" "$d/slow.log" && [ ! -e "$d/out.c" ]; then
            echo "ok $name  refused"; [ -n "${KEEP:-}" ] || rm -rf "$d"
        else
            echo "FAIL $name: expected a refusal, got status $s"; head -5 "$d/slow.log"; bad=1
        fi
        continue
    fi
    if ! (cd "$d/q" && "$root/dado" build "$name" --lenient -o "$d/ref") >"$d/ref.log" 2>&1; then echo "FAIL $name: QuickJS build"; grep -A6 '^error' "$d/ref.log" | head -20; bad=1; continue; fi
    (cd "$d/s" && "$SLOW_BIN" "$root/collections" "$name" "$d/out.c") >"$d/slow.log" 2>&1
    s=$?
    if [ $s -eq 3 ]; then echo "REFUSED $name: $(sed -n 's/^slow: scripts are not compiled: //p' "$d/slow.log")"; bad=1; continue; fi
    if [ $s -ne 0 ]; then echo "FAIL $name: lowering ($s)"; head -20 "$d/slow.log"; bad=1; continue; fi
    if [ -d "$c" ] && [ -f "$c/emitted" ] && ! python3 "$here/emitted.py" "$(cd "$c" && pwd -P)/emitted" "$d/out.c" >"$d/diff"; then echo "FAIL $name: the emitted C"; head "$d/diff"; bad=1; continue; fi
    if ! ${SLOW_CC:-gcc} $cflags -Werror -Wno-unused-function -g "${SLOW_OPT:--O1}" ${SLOW_SAN--fsanitize=address,undefined -fno-sanitize-recover=all} "$d/out.c" -o "$d/prog" -lm >"$d/cc.log" 2>&1; then echo "FAIL $name: cc"; grep -m8 error "$d/cc.log"; bad=1; continue; fi
    (cd "$d/q" && "$d/ref" >"$d/ref.out" 2>"$d/ref.err"); rs=$?
    [ -z "$want" ] || cp "$want" "$d/ref.out"
    # `depth`: how deep a script recurses may differ between the engines: stdout only.
    deep=
    if [ -d "$c" ] && [ -f "$c/depth" ]; then deep=1; rs=0; fi
    # `hostleaks` names the cases whose own host loses a block, on every engine.
    leaks=1 unchecked=
    if grep -qx "$name" "$here/hostleaks"; then leaks=0; unchecked=", the host's leaks not checked"; fi
    (cd "$d/s" && ASAN_OPTIONS=detect_leaks=$leaks "$d/prog" >"$d/got.out" 2>"$d/got.raw"); gs=$?
    grep -v '^slow: live=' "$d/got.raw" >"$d/got.err"
    live=$(grep '^slow: live=' "$d/got.raw" | grep -v '=0$' | head -1)
    ends=$(grep -c '^slow: live=0$' "$d/got.raw")
    if [ $rs -ne $gs ]; then echo "FAIL $name: status $gs, QuickJS $rs"; head -30 "$d/got.err"; bad=1; continue; fi
    if ! diff "$d/ref.out" "$d/got.out" >"$d/diff"; then echo "FAIL $name: output"; head -20 "$d/diff"; bad=1; continue; fi
    if [ -z "$deep" ] && ! diff "$d/ref.err" "$d/got.err" >"$d/diff"; then echo "FAIL $name: error text"; head -30 "$d/diff"; bad=1; continue; fi
    if [ ! -d "$c" ] && [ -f "${c%.dados}.stdout" ] && ! sed "s|$name/$name\.dados|$name.dados|g" "$d/got.out" | diff "${c%.dados}.stdout" - >"$d/diff"; then echo "FAIL $name: the case's .stdout"; head -20 "$d/diff"; bad=1; continue; fi
    if [ -n "$live" ]; then echo "FAIL $name: $live"; bad=1; continue; fi
    if [ "$ends" -eq 0 ]; then echo "FAIL $name: no VM was counted at its end"; bad=1; continue; fi
    echo "ok $name  status $gs, $(wc -l <"$d/got.out") lines, $(wc -l <"$d/got.err") of errors, live=0 x$ends$unchecked"
    [ -n "${KEEP:-}" ] || rm -rf "$d"
done
exit $bad
