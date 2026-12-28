// ns per hash: C before, C after (clang and gcc) and the Rust crate's rapidhash_v3; independent and chained calls
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
typedef uint64_t (*F)(const void *, size_t); typedef uint64_t (*G)(const void *, size_t, uint64_t);
#define X(n) uint64_t h_##n(const void *, size_t), s_##n(const void *, size_t, uint64_t);
X(old_gcc) X(new_gcc) X(old_clang) X(new_clang) X(rust)
static F f[] = {h_old_gcc, h_new_gcc, h_old_clang, h_new_clang, h_rust}; static G g[] = {s_old_gcc, s_new_gcc, s_old_clang, s_new_clang, s_rust};
static uint8_t buf[1 << 17]; static uint64_t sink; static uint16_t mix[3][8192];
static double now(void) { struct timespec t; timespec_get(&t, TIME_UTC); return t.tv_sec * 1e9 + t.tv_nsec; }
static double run(F h, int n, int chain) {
  int N = n <= 400 ? 6000 : 300000 / (n / 8 + 1) + 200; uint64_t a = 0, s = 0; volatile size_t v = n; size_t len = v; const uint16_t *m = n < 0 ? mix[-n] : 0; double t = now();
  if (m) { if (chain) for (int i = 0; i < N; i++) a = h(buf + (a & 63), m[i]); else for (int i = 0; i < N; i++) s += h(buf + (i & 63), m[i]); }
  else if (chain) for (int i = 0; i < N; i++) a = h(buf + (a & 63), len);
  else for (int i = 0; i < N; i++) s += h(buf + (i & 63), len);
  double d = (now() - t) / N; sink += a + s; return d;
}
int main(void) {
  static int S[400]; static double B[400][10]; int m = 0; S[m++] = -1; S[m++] = -2;
  for (int n = 1; n <= 128; n++) S[m++] = n;
  static const int L[] = {160, 192, 256, 384, 512, 768, 1024, 2048, 4096, 8192, 16384}; for (int i = 0; i < 11; i++) S[m++] = L[i];
  srand(7); for (int i = 0; i < 1 << 17; i++) buf[i] = rand() >> 7;
  long eq = 0; for (int q = 0; q < 40; q++) for (int n = 0; n <= 4096; n++) { uint64_t sd = q ? ((uint64_t)rand() << 33) ^ rand() : 0; const uint8_t *p = buf + rand() % 60000; for (int k = 1; k < 5; k++) { if (f[k](p, n) != f[0](p, n) || g[k](p, n, sd) != g[0](p, n, sd)) return printf("DIFFERENT %d %d\n", k, n), 1; eq += 2; } }
  fprintf(stderr, "equal %ld\n", eq);
  for (int i = 0; i < 8192; i++) mix[1][i] = 1 + rand() / 64 % 16, mix[2][i] = 4 + rand() / 64 % 21;
  for (int j = 0; j < m; j++) for (int k = 0; k < 10; k++) B[j][k] = 1e9;
  for (int q = 0; q < 100; q++) for (int j = 0; j < m; j++) for (int k = 0; k < 10; k++) { double d = run(f[k % 5], S[j], k / 5); if (d < B[j][k]) B[j][k] = d; }
  for (int j = 0; j < m; j++) { printf("%d", S[j]); for (int k = 0; k < 10; k++) printf(" %.3f", B[j][k]); puts(""); }
  return sink == 1;
}
