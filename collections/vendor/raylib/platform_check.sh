#!/bin/sh
# Checks the link clause `RAYLIB_PLATFORM` selects, for each platform and target, from
# the build manifest of a program that uses vendor:raylib. It compiles to C and
# links nothing, so it needs `dadoc` and this tree's headers and does not need
# a libraylib, a window system or a GPU.
#
#     DADO_DADOC=build/dadoc/dadoc sh collections/vendor/raylib/platform_check.sh
#
# Exits 0 when every case holds. It says what it checked, so a run that checked
# nothing cannot pass for one that did.
set -u
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
collections=$(CDPATH= cd -- "$here/../.." && pwd)
root=$(CDPATH= cd -- "$collections/.." && pwd)
dadoc=${DADO_DADOC:-$root/build/dadoc/dadoc}
[ -x "$dadoc" ] || { echo "platform_check: no dadoc at $dadoc (set DADO_DADOC)" >&2; exit 2; }
work=$(mktemp -d "${TMPDIR:-/tmp}/raylib-platform.XXXXXX") || exit 2
trap 'rm -rf "$work"' EXIT
mkdir "$work/app"
cat > "$work/app/main.dado" <<'DADO'
package main

import "vendor:raylib"

i32 main():
    raylib.InitWindow(800, 450, "demo")
    raylib.CloseWindow()
    return 0
DADO

failed=0
checked=0
# links TARGET [-D RAYLIB_PLATFORM=x]: the manifest's `link` words, one per line.
links() {
    target=$1; shift
    "$dadoc" --collections="$collections" --project="$root" --target="$target" "$@" \
        --emit=c --build-manifest="$work/m.txt" -o "$work/o.c" "$work/app" >"$work/err.txt" 2>&1 \
        || { echo "FAIL: dadoc refused $target $*"; cat "$work/err.txt"; return 1; }
    sed -n 's/^link //p' "$work/m.txt"
}
# expect NAME TARGET PLATFORMFLAG REQUIRED FORBIDDEN: the words that must and must not be linked.
expect() {
    name=$1; target=$2; flag=$3; need=$4; deny=$5
    if [ -n "$flag" ]; then got=$(links "$target" -D "RAYLIB_PLATFORM=$flag") || { failed=1; return; }
    else got=$(links "$target") || { failed=1; return; }; fi
    checked=$((checked + 1))
    for w in -lraylib $need; do
        printf '%s\n' "$got" | grep -qx -- "$w" || { echo "FAIL: $name: $w is not linked"; failed=1; }
    done
    for w in $deny; do
        printf '%s\n' "$got" | grep -qx -- "$w" && { echo "FAIL: $name: $w is linked"; failed=1; }
    done
    echo "  ok  $name"
}

linux=x86_64-unknown-linux-gnu
darwin=aarch64-apple-darwin
desk_linux="-lGL -lm -lpthread -ldl -lrt -lX11"
desk_darwin="-framework Cocoa IOKit CoreVideo"
drm="-lGLESv2 -lEGL -ldrm -lgbm -lm -lpthread -ldl -lrt"
mem="-lm -lpthread -ldl"

# The default is "desktop", and is what linked before RAYLIB_PLATFORM existed.
expect "linux, default"          $linux ""        "$desk_linux"  "-lGLESv2 -lEGL -ldrm -lgbm"
expect "linux, desktop"          $linux desktop   "$desk_linux"  "-lGLESv2 -lEGL -ldrm -lgbm"
expect "darwin, default"         $darwin ""       "$desk_darwin" "-lGL -lX11 -lGLESv2 -ldrm"
expect "darwin, desktop"         $darwin desktop  "$desk_darwin" "-lGL -lX11 -lGLESv2 -ldrm"
expect "linux, drm"              $linux drm       "$drm"         "-lGL -lX11"
expect "linux, memory"           $linux memory    "$mem"         "-lGL -lX11 -lEGL -lGLESv2 -ldrm -lgbm -lrt"
# A value no arm knows selects none: the failure is the linker's, not a quiet desktop.
expect "linux, an unknown value" $linux bogus     ""             "-lGL -lX11 -lGLESv2 -ldrm"

echo "platform_check: $checked case(s) checked"
[ "$checked" -eq 7 ] || { echo "FAIL: expected 7 cases"; failed=1; }
exit $failed
