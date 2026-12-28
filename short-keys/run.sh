#!/bin/sh
# Time rapidhash before and after the change, x86-64 Linux. Writes build/data; takes about two minutes.
#   GCC=gcc CLANG=clang ./run.sh     then     python3 draw.py . build/data
# With cargo installed it also times the Rust crate against the same clang (use a clang with rustc's LLVM version).
set -e
cd "$(dirname "$0")"
GCC=${GCC:-gcc}; CLANG=${CLANG:-clang}
AFTER=$(git rev-parse short-keys-out-of-line 2>/dev/null || git rev-parse origin/short-keys-out-of-line)
mkdir -p build/data/rust
git show "$AFTER~1:rapidhash.h" > build/old.h
git show "$AFTER:rapidhash.h" > build/new.h
for k in 0 16 32 48; do # moves the code that follows by k bytes
  printf '.text\n.p2align 6\n.fill %d,1,0x90\n.section .note.GNU-stack\n' $k > build/pad.s
  for i in 1 2 3 4 5; do $GCC -c build/pad.s -o build/pad$k.$i.o; done
done
obj() { "$1" -O3 -Ibuild "-DHDR=\"$2.h\"" "-DFN=h_$3" "-DFNS=s_$3" -c h.c -o "build/$4.o"; }
$GCC -O2 -c place.c -o build/place.o
$GCC -O2 -c three.c -o build/three.o
for c in gcc clang; do
  if [ $c = gcc ]; then CC=$GCC; else CC=$CLANG; fi
  obj "$CC" old old old.$c; obj "$CC" new new new.$c
  for k in 0 16 32 48; do
    $GCC build/place.o build/pad$k.1.o build/old.$c.o build/pad$k.2.o build/new.$c.o -o build/place
    build/place > build/data/pl_$c$k.txt
  done
done
command -v cargo > /dev/null || exit 0
(cd rust && CARGO_TARGET_DIR=../build/target cargo build -q --release)
# three.c takes two pairs of C versions: gcc and clang for random/, clang twice for rust/ (draw.py uses the first pair)
for v in old new; do obj "$GCC" $v ${v}_gcc $v.g; obj "$CLANG" $v ${v}_gcc $v.a; obj "$CLANG" $v ${v}_clang $v.b; done
mkdir -p build/data/random
for k in 0 16 32 48; do
  for d in random:g rust:a; do
    x=${d#*:}
    $GCC build/three.o build/pad$k.1.o build/old.$x.o build/pad$k.2.o build/new.$x.o build/pad$k.3.o build/old.b.o build/pad$k.4.o build/new.b.o build/pad$k.5.o build/target/release/libhrust.a -o build/three
    build/three > build/data/${d%:*}/u$k.txt
  done
done
