#!/bin/sh
# Text bytes of each program's own functions at gcc -O2, without inlining: passes off, on, naive.
#   tools/scriptir/run.sh && tools/scriptir/size.sh [NAME...]
set -u
here=$(cd "$(dirname "$0")" && pwd -P)
root=$(cd "$here/../.." && pwd -P)
work=${DADO_BUILD_DIR:-$root/build/scriptir}
[ $# -gt 0 ] || set -- counting turns shapes
for name in "$@"; do
    line="$name"
    for mode in off on naive; do
        "$work/scriptir" "$root/collections" "$work/$name/pkg" "$work/$name/$mode.c" $mode 2>/dev/null || exit 1
        gcc -O2 -w -fno-inline -c "$work/$name/$mode.c" -o "$work/$name/$mode.o" || exit 1
        bytes=$(nm -S -t d "$work/$name/$mode.o" | awk '$3 ~ /^[tT]$/ && $4 ~ /^dado_main_/ && $4 !~ /^dado_main_rt__/ && $4 !~ /dispose/ {s += $2} END {print s}')
        line="$line  $mode=$bytes"
    done
    echo "$line"
done
