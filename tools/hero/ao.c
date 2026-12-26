// How much of the sky each point sees, up to a distance. A plain bounding-box tree and rays, on two cores.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC ao.c -o ao.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f; typedef struct { f lo[3], hi[3]; int a, n; } Nd;
static Nd *T; static int nt; static f *tri; static int *ord;
static f *cen;
static void build(int k, int a, int n) {
  Nd *q = T+k; f clo[3] = {1e9,1e9,1e9}, chi[3] = {-1e9,-1e9,-1e9}; for (int c = 0; c < 3; c++) q->lo[c] = 1e9, q->hi[c] = -1e9;
  for (int i = a; i < a+n; i++) { f *t = tri+ord[i]*9; for (int v = 0; v < 3; v++) for (int c = 0; c < 3; c++) { f x = t[v*3+c]; if (x < q->lo[c]) q->lo[c] = x; if (x > q->hi[c]) q->hi[c] = x; } for (int c = 0; c < 3; c++) { f x = cen[ord[i]*3+c]; if (x < clo[c]) clo[c] = x; if (x > chi[c]) chi[c] = x; } }
  if (n <= 4) { q->a = a; q->n = n; return; } int ax = 0; for (int c = 1; c < 3; c++) if (chi[c]-clo[c] > chi[ax]-clo[ax]) ax = c; if (chi[ax]-clo[ax] < 1e-9f) { q->a = a; q->n = n; return; }
  // binned: where the two halves have the least surface between them
  enum { B = 16 }; int cnt[B] = {0}; f bl[B][3], bh[B][3]; for (int b = 0; b < B; b++) for (int c = 0; c < 3; c++) bl[b][c] = 1e9, bh[b][c] = -1e9; f sc = B*.9999f/(chi[ax]-clo[ax]);
  for (int i = a; i < a+n; i++) { int b = (cen[ord[i]*3+ax]-clo[ax])*sc; cnt[b]++; f *t = tri+ord[i]*9; for (int v = 0; v < 3; v++) for (int c = 0; c < 3; c++) { f x = t[v*3+c]; if (x < bl[b][c]) bl[b][c] = x; if (x > bh[b][c]) bh[b][c] = x; } }
  f best = 1e30; int cut = -1; for (int s = 1; s < B; s++) { f l0[3] = {1e9,1e9,1e9}, h0[3] = {-1e9,-1e9,-1e9}, l1[3] = {1e9,1e9,1e9}, h1[3] = {-1e9,-1e9,-1e9}; int n0 = 0, n1 = 0; for (int b = 0; b < B; b++) { f *l = b < s ? l0 : l1, *h = b < s ? h0 : h1; if (b < s) n0 += cnt[b]; else n1 += cnt[b]; for (int c = 0; c < 3; c++) { if (bl[b][c] < l[c]) l[c] = bl[b][c]; if (bh[b][c] > h[c]) h[c] = bh[b][c]; } } if (!n0 || !n1) continue; f a0 = (h0[0]-l0[0])*(h0[1]-l0[1])+(h0[1]-l0[1])*(h0[2]-l0[2])+(h0[2]-l0[2])*(h0[0]-l0[0]), a1 = (h1[0]-l1[0])*(h1[1]-l1[1])+(h1[1]-l1[1])*(h1[2]-l1[2])+(h1[2]-l1[2])*(h1[0]-l1[0]), co = a0*n0+a1*n1; if (co < best) best = co, cut = s; }
  int m = a; if (cut < 0) m = a+n/2; else for (int i = a; i < a+n; i++) { int b = (cen[ord[i]*3+ax]-clo[ax])*sc; if (b < cut) { int t = ord[i]; ord[i] = ord[m]; ord[m++] = t; } } if (m == a || m == a+n) m = a+n/2;
  int l = nt; nt += 2; q->a = l; q->n = 0; build(l, a, m-a); build(l+1, m, a+n-m);
}
static f shoot(const f *o, const f *d, f mx) {                              // nearest hit within mx, or mx
  f id[3] = {1/(fabsf(d[0])<1e-9f?1e-9f:d[0]), 1/(fabsf(d[1])<1e-9f?1e-9f:d[1]), 1/(fabsf(d[2])<1e-9f?1e-9f:d[2])}; int st[64], sp = 0; st[sp++] = 0;
  while (sp) { Nd *q = T+st[--sp]; f t0 = 0, t1 = mx; for (int c = 0; c < 3; c++) { f a = (q->lo[c]-o[c])*id[c], b = (q->hi[c]-o[c])*id[c]; if (a > b) { f z = a; a = b; b = z; } if (a > t0) t0 = a; if (b < t1) t1 = b; } if (t0 > t1) continue; if (!q->n) { st[sp++] = q->a; st[sp++] = q->a+1; continue; }
    for (int i = q->a; i < q->a+q->n; i++) { f *t = tri+ord[i]*9, e1[3], e2[3], p[3], s[3], u[3]; for (int c = 0; c < 3; c++) e1[c] = t[3+c]-t[c], e2[c] = t[6+c]-t[c], s[c] = o[c]-t[c]; p[0] = d[1]*e2[2]-d[2]*e2[1]; p[1] = d[2]*e2[0]-d[0]*e2[2]; p[2] = d[0]*e2[1]-d[1]*e2[0]; f D = e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2]; if (fabsf(D) < 1e-14f) continue; D = 1/D; f a = (s[0]*p[0]+s[1]*p[1]+s[2]*p[2])*D; if (a < 0 || a > 1) continue; u[0] = s[1]*e1[2]-s[2]*e1[1]; u[1] = s[2]*e1[0]-s[0]*e1[2]; u[2] = s[0]*e1[1]-s[1]*e1[0]; f b = (d[0]*u[0]+d[1]*u[1]+d[2]*u[2])*D; if (b < 0 || a+b > 1) continue; f h = (e2[0]*u[0]+e2[1]*u[1]+e2[2]*u[2])*D; if (h > 1e-5f && h < mx) mx = h; } }
  return mx; }
void ao(int n, const f *P, const f *N, int m, const f *tr, int rays, f far, f lift, f *out) {
  tri = (f*)tr; T = malloc((size_t)(2*m+2)*sizeof(Nd)); ord = malloc(m*4); cen = malloc(m*12); for (int i = 0; i < m; i++) { ord[i] = i; for (int c = 0; c < 3; c++) cen[i*3+c] = (tr[i*9+c]+tr[i*9+3+c]+tr[i*9+6+c])/3; } nt = 1; build(0, 0, m);
  #pragma omp parallel for schedule(dynamic, 256)
  for (int i = 0; i < n; i++) { const f *p = P+i*3, *q = N+i*3; f a[3], b[3]; f s = q[2] >= 0 ? 1 : -1, u = -1/(s+q[2]), v = q[0]*q[1]*u; a[0] = 1+s*q[0]*q[0]*u; a[1] = s*v; a[2] = -s*q[0]; b[0] = v; b[1] = s+q[1]*q[1]*u; b[2] = -q[1]; f o[3]; for (int c = 0; c < 3; c++) o[c] = p[c]+q[c]*lift; f sum = 0, r0 = (i*.7548776662f)-floorf(i*.7548776662f);
    for (int k = 0; k < rays; k++) { f z = (k+.5f)/rays, r = sqrtf(z), h = 6.2831853f*(k*.61803399f+r0), x = r*cosf(h), y = r*sinf(h), w = sqrtf(1-z), d[3]; for (int c = 0; c < 3; c++) d[c] = a[c]*x+b[c]*y+q[c]*w; f t = shoot(o, d, far)/far; sum += far > 2 ? t > .999f : sqrtf(t); } out[i] = sum/rays; }
  free(T); free(ord); free(cen); }
