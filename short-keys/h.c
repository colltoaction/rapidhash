#include <stddef.h>
#include HDR
uint64_t FN(const void *k, size_t n) { return rapidhash(k, n); }
uint64_t FNS(const void *k, size_t n, uint64_t s) { return rapidhash_withSeed(k, n, s); }
