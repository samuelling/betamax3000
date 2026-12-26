// Cloth that hangs on a body that moves. Threads that hardly stretch, bend a little unwillingly, lie on the skin and on each other, and are held where there is a belt, a cuff or a strap.
// The body is only known standing straight (a grid of distances); every bit of cloth looks itself up there through the bones it hangs on.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC hang.c -o hang.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
typedef float f;
static f *G; static int gx, gy, gz; static f g0[3], gh;
void grid(f *d, int nx, int ny, int nz, f ox, f oy, f oz, f h) { G = d; gx = nx; gy = ny; gz = nz; g0[0] = ox; g0[1] = oy; g0[2] = oz; gh = h; }
static inline f dist(const f *p, f *n) {                                   // distance to the skin, and which way out
  f u = (p[0]-g0[0])/gh, v = (p[1]-g0[1])/gh, w = (p[2]-g0[2])/gh; if (u < 0) u = 0; if (v < 0) v = 0; if (w < 0) w = 0; if (u > gx-1.01f) u = gx-1.01f; if (v > gy-1.01f) v = gy-1.01f; if (w > gz-1.01f) w = gz-1.01f;
  int i = u, j = v, k = w; f a = u-i, b = v-j, c = w-k; f *q = G + ((size_t)i*gy + j)*gz + k; int X = gy*gz, Y = gz; f c000 = q[0], c001 = q[1], c010 = q[Y], c011 = q[Y+1], c100 = q[X], c101 = q[X+1], c110 = q[X+Y], c111 = q[X+Y+1];
  f x00 = c000+(c100-c000)*a, x01 = c001+(c101-c001)*a, x10 = c010+(c110-c010)*a, x11 = c011+(c111-c011)*a, y0 = x00+(x10-x00)*b, y1 = x01+(x11-x01)*b;
  n[0] = ((c100-c000)*(1-b)+(c110-c010)*b)*(1-c)+((c101-c001)*(1-b)+(c111-c011)*b)*c; n[1] = (x10-x00)*(1-c)+(x11-x01)*c; n[2] = y1-y0; f l = sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-9f; n[0] /= l; n[1] /= l; n[2] /= l; return y0+(y1-y0)*c; }
static inline void inv3(const f *m, f *o) { f a=m[0],b=m[1],c=m[2],d=m[4],e=m[5],g=m[6],h=m[8],i=m[9],j=m[10]; f A=e*j-g*i,B=g*h-d*j,C=d*i-e*h,D=1.f/(a*A+b*B+c*C); o[0]=A*D;o[1]=(c*i-b*j)*D;o[2]=(b*g-c*e)*D;o[3]=B*D;o[4]=(a*j-c*h)*D;o[5]=(c*d-a*g)*D;o[6]=C*D;o[7]=(b*h-a*i)*D;o[8]=(a*e-b*d)*D; }
/* x: n points. E: ne pairs, L their lengths, C how soft (0 not at all) and Cc when pushed together. M: per frame and bone 12 numbers (rows). wi, wv: four bones a point. pin: how firmly held (0..1) to tgt (standing straight). dmin, dmax: how near and how far from the skin it may be. th: thickness between layers */
void hang(int n, f *x, int ne, int *E, f *L, f *C, f *Cc, int frames, int nb, f *Mb, int *wi, f *wv, f *pin, f *tgt, f *tgt2, int slide, f *dmin, f *dmax, f th, int ns, f grav, f damp, f mu, int every, int *skip, int nskip, f *im) {
  f *v = calloc(n*3, 4), *p = malloc(n*12), *M = malloc((size_t)n*48), *I = malloc((size_t)n*36), *t3 = malloc(n*12), *N = malloc(n*12); const f dt = 1.f/60, h = dt/ns, ih2 = 1/(h*h); int cnt = 0;
  int HS = 1; while (HS < n*2) HS <<= 1; int *head = malloc(HS*4), *next = malloc(n*4), *key = malloc(n*12);
  for (int fr = 0; fr < frames; fr++) {
    f sl = slide > 0 ? (f)fr/slide : 1; if (sl > 1) sl = 1; sl = sl*sl*(3-2*sl);
    #pragma omp parallel for
    for (int i = 0; i < n; i++) { f *m = M+i*12; memset(m, 0, 48); for (int k = 0; k < 4; k++) { f w = wv[i*4+k]; if (w < 1e-4f) continue; f *b = Mb+((size_t)fr*nb+wi[i*4+k])*12; for (int c = 0; c < 12; c++) m[c] += w*b[c]; } inv3(m, I+i*9); f q[3]; for (int c = 0; c < 3; c++) q[c] = tgt2[i*3+c]*(1-sl)+tgt[i*3+c]*sl; for (int r = 0; r < 3; r++) t3[i*3+r] = m[r*4]*q[0]+m[r*4+1]*q[1]+m[r*4+2]*q[2]+m[r*4+3]; }
    if (!fr) for (int i = 0; i < n; i++) if (pin[i] >= .999f) for (int c = 0; c < 3; c++) x[i*3+c] = t3[i*3+c];
    for (int s = 0; s < ns; s++, cnt++) {
      memcpy(p, x, n*12);
      #pragma omp parallel for
      for (int i = 0; i < n; i++) if (pin[i] < .999f) { v[i*3+1] -= grav*h; for (int c = 0; c < 3; c++) x[i*3+c] += v[i*3+c]*h; } else for (int c = 0; c < 3; c++) x[i*3+c] += (t3[i*3+c]-x[i*3+c])/(ns-s);
      for (int e = 0; e < ne; e++) { int a = E[e*2], b = E[e*2+1]; f wa = pin[a] >= .999f ? 0 : im[a], wb = pin[b] >= .999f ? 0 : im[b]; if (wa+wb <= 0) continue; f d0 = x[a*3]-x[b*3], d1 = x[a*3+1]-x[b*3+1], d2 = x[a*3+2]-x[b*3+2], l = sqrtf(d0*d0+d1*d1+d2*d2)+1e-9f, q = l-L[e], co = q > 0 ? C[e] : Cc[e]; if (co < 0) continue; f k = -q/(wa+wb+co*ih2)/l; x[a*3] += wa*k*d0; x[a*3+1] += wa*k*d1; x[a*3+2] += wa*k*d2; x[b*3] -= wb*k*d0; x[b*3+1] -= wb*k*d1; x[b*3+2] -= wb*k*d2; }
      if (th > 0 && cnt % every == 0) {                                     // layer on layer
        f ih = 1/th; memset(head, 255, HS*4);
        #pragma omp parallel for
        for (int i = 0; i < n; i++) for (int c = 0; c < 3; c++) key[i*3+c] = (int)floorf(x[i*3+c]*ih);
        for (int i = 0; i < n; i++) { unsigned k = (unsigned)(key[i*3]*73856093) ^ (unsigned)(key[i*3+1]*19349663) ^ (unsigned)(key[i*3+2]*83492791); k &= HS-1; next[i] = head[k]; head[k] = i; }
        for (int i = 0; i < n; i++) for (int A = -1; A <= 1; A++) for (int B = -1; B <= 1; B++) for (int D = -1; D <= 1; D++) { int kx = key[i*3]+A, ky = key[i*3+1]+B, kz = key[i*3+2]+D; unsigned k = ((unsigned)(kx*73856093) ^ (unsigned)(ky*19349663) ^ (unsigned)(kz*83492791)) & (HS-1);
          for (int j = head[k]; j >= 0; j = next[j]) { if (j <= i) continue; f d0 = x[i*3]-x[j*3], d1 = x[i*3+1]-x[j*3+1], d2 = x[i*3+2]-x[j*3+2], l2 = d0*d0+d1*d1+d2*d2; if (l2 >= th*th || l2 < 1e-14f) continue; int no = 0; for (int z = 0; z < nskip; z++) if (skip[i*nskip+z] == j) { no = 1; break; } if (no) continue; f wa = pin[i] >= .999f ? 0 : 1, wb = pin[j] >= .999f ? 0 : 1; if (wa+wb <= 0) continue; f l = sqrtf(l2), q = (th-l)/l/(wa+wb)*.6f; for (int c = 0; c < 3; c++) { f d = (c ? c == 1 ? d1 : d2 : d0)*q; x[i*3+c] += wa*d; x[j*3+c] -= wb*d; f va = (x[i*3+c]-p[i*3+c]), vb = (x[j*3+c]-p[j*3+c]), av = (va-vb)*.12f; x[i*3+c] -= wa*av; x[j*3+c] += wb*av; } } }
      }
      #pragma omp parallel for
      for (int i = 0; i < n; i++) if (pin[i] < .999f) {
        if (pin[i] > .01f) { f k = pin[i]*pin[i]*.25f; for (int c = 0; c < 3; c++) x[i*3+c] += (t3[i*3+c]-x[i*3+c])*k; }
        f *m = M+i*12, *q = I+i*9, a[3], r[3], nn[3], w[3]; for (int c = 0; c < 3; c++) a[c] = x[i*3+c]-m[c*4+3]; for (int c = 0; c < 3; c++) r[c] = q[c*3]*a[0]+q[c*3+1]*a[1]+q[c*3+2]*a[2]; f d = dist(r, nn), go = 0; if (d < dmin[i]) go = dmin[i]-d; else if (d > dmax[i]) go = (dmax[i]-d)*.35f; if (go == 0) continue;
        for (int c = 0; c < 3; c++) r[c] = nn[c]*go; for (int c = 0; c < 3; c++) w[c] = m[c*4]*r[0]+m[c*4+1]*r[1]+m[c*4+2]*r[2]; f nl = sqrtf(w[0]*w[0]+w[1]*w[1]+w[2]*w[2])+1e-9f; for (int c = 0; c < 3; c++) x[i*3+c] += w[c];
        // it does not slide freely on the skin, or under a strap
        f dx[3], dn = 0; for (int c = 0; c < 3; c++) { dx[c] = x[i*3+c]-p[i*3+c]; dn += dx[c]*w[c]/nl; } f tl = 0, tt[3]; for (int c = 0; c < 3; c++) { tt[c] = dx[c]-dn*w[c]/nl; tl += tt[c]*tt[c]; } tl = sqrtf(tl)+1e-9f; f mx = mu*nl, k = mx >= tl ? 1 : mx/tl; for (int c = 0; c < 3; c++) x[i*3+c] -= tt[c]*k;
      }
      f dm = damp;
      #pragma omp parallel for
      for (int i = 0; i < n*3; i++) { v[i] = (x[i]-p[i])/h*dm; if (v[i] > 3) v[i] = 3; if (v[i] < -3) v[i] = -3; }
    }
    if (fr % 40 == 39) { f e = 0; for (int i = 0; i < n*3; i++) e += v[i]*v[i]; printf("frame %d  %.4f m/s\n", fr+1, sqrt(e/n)); fflush(stdout); }
  }
  free(v); free(p); free(M); free(I); free(t3); free(N); free(head); free(next); free(key);
}
