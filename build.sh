#!/bin/sh
# Builds ./platelet and ./platelet-bench. Needs blood, clang, lld and SDL2 (the library, no headers).
# The program is linked from a static library, so that the linker can leave out all of Blood's runtime that
# isn't used: that alone is 80 KB.
set -e
PATH="$PATH:$HOME/.blood/bin"
cd "$(dirname "$0")"
mkdir -p out
blood build platelet --release --opt "${OPT:-s}" --emit staticlib -o out/libplatelet.a
sdl=$(for d in /usr/lib /usr/lib64 /usr/lib/*-linux-gnu; do ls "$d"/libSDL2-2.0.so.0 2>/dev/null; done | head -n 1)
link() {
    clang -fuse-ld=lld -o "$1" "-Wl,--defsym=main=$2" out/libplatelet.a "$sdl" $3 \
        -Wl,--gc-sections,--icf=all,-O2,--build-id=none,--hash-style=gnu,-z,norelro,-z,noseparate-code
}
link platelet platelet_main -s
link platelet-bench bench_main "$BENCH_FLAGS"
ls -l platelet platelet-bench
