// ns per hash for every key length, old and new header; independent and chained calls
#include <stdint.h>
#include <stdio.h>
#include <time.h>
uint64_t h_old(const void *, size_t), h_new(const void *, size_t);
typedef uint64_t (*F)(const void *, size_t);
static uint8_t buf[1 << 17]; static uint64_t sink;
static double now(void) { struct timespec t; timespec_get(&t, TIME_UTC); return t.tv_sec * 1e9 + t.tv_nsec; }
static double run(F f, size_t n, int chain) {
  int N = n <= 400 ? 6000 : 300000 / (int)(n / 8 + 1) + 200; uint64_t h = 0, s = 0; volatile size_t v = n; size_t len = v; double t = now();
  if (chain) for (int i = 0; i < N; i++) h = f(buf + (h & 63), len);
  else for (int i = 0; i < N; i++) s += f(buf + (i & 63), len);
  double d = (now() - t) / N; sink += h + s; return d;
}
int main(void) {
  static size_t S[700]; static double B[700][4]; int m = 0;
  for (size_t n = 1; n <= 320; n += n < 136 ? 1 : 8) S[m++] = n;
  static const int X[] = {384, 448, 512, 640, 768, 1024, 1536, 2048, 3072, 4096, 6144, 8192, 12288, 16384, 32768, 65536};
  for (int i = 0; i < 14; i++) S[m++] = X[i];
  for (int i = 0; i < 1 << 17; i++) buf[i] = (uint8_t)(i * 2654435761u >> 13);
  for (int j = 0; j < m; j++) for (int k = 0; k < 4; k++) B[j][k] = 1e9;
  for (int q = 0; q < 120; q++) for (int j = 0; j < m; j++) for (int k = 0; k < 4; k++) { double d = run(k & 1 ? h_new : h_old, S[j], k >> 1); if (d < B[j][k]) B[j][k] = d; }
  for (int j = 0; j < m; j++) printf("%d %.3f %.3f %.3f %.3f\n", (int)S[j], B[j][0], B[j][1], B[j][2], B[j][3]);
  return sink == 1;
}
