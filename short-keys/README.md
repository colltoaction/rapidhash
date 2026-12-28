# Benchmarks for `short-keys-out-of-line`

Times `rapidhash()` before and after the change, on x86-64 Linux. This branch only holds the benchmark and isn't meant to be merged.

```
GCC=gcc CLANG=clang ./run.sh     # about 2 minutes, writes build/data
python3 draw.py . build/data     # needs matplotlib, draws the charts and prints the table
```

- `h.c` wraps one version of the header, so the caller can't inline it.
- `place.c` times key lengths from 1 byte to 16 KB, with independent calls and with calls that wait for the previous hash.
- `three.c` also times random key lengths and the Rust crate, and first checks that all versions give equal hashes.
- `data/` has the results from an Intel Xeon cloud machine: gcc 13.3 and clang 18.1. `data/random/` has the random lengths. `data/rust/` compares clang 23.1 with rustc 1.100.1.

`run.sh` links each pair at four memory offsets (0, 16, 32 and 48 bytes past a 64-byte boundary), because code placement alone moves some results by more than 10%. The charts use the average of the four.

The laptop results are typed into `draw.py`. They come from a separate test program that isn't here, linked at the same four offsets.

Data columns, in ns per hash:

- `pl_*.txt`: key length, then before and after for independent calls, then before and after for dependent calls.
- `random/u*.txt` and `rust/u*.txt`: key length (-1 is random 1 to 16 bytes, -2 is random 4 to 24), then C before and after with one compiler, C before and after with clang 18, and Rust. The first compiler is gcc 13.3 in `random/` and clang 23.1 in `rust/`. Then the same five for dependent calls.
