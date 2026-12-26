// Triangles laid flat into a square: for every pixel the triangle that covers it and where in it. gcc -O3 -march=native -ffast-math -shared -fPIC raster.c -o raster.so -lm
#include <math.h>
#include <stdint.h>
/* uv: 6 a triangle, already in pixels (centres at .5). id: n*n (-1 nothing), b: 2 a pixel */
void raster(int nt, const float *uv, int n, int32_t *id, float *b, float slack) {
  for (int t = 0; t < nt; t++) { const float *q = uv+t*6; float x0 = q[0], y0 = q[1], x1 = q[2], y1 = q[3], x2 = q[4], y2 = q[5], D = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if (fabsf(D) < 1e-9f) continue; float iD = 1/D;
    int ax = floorf(fminf(x0,fminf(x1,x2))-1), bx = ceilf(fmaxf(x0,fmaxf(x1,x2))+1), ay = floorf(fminf(y0,fminf(y1,y2))-1), by = ceilf(fmaxf(y0,fmaxf(y1,y2))+1); if (ax < 0) ax = 0; if (ay < 0) ay = 0; if (bx > n) bx = n; if (by > n) by = n;
    float s0 = slack*hypotf(x2-x1,y2-y1)*fabsf(iD), s1 = slack*hypotf(x2-x0,y2-y0)*fabsf(iD), s2 = slack*hypotf(x1-x0,y1-y0)*fabsf(iD);
    for (int y = ay; y < by; y++) for (int x = ax; x < bx; x++) { float px = x+.5f-x0, py = y+.5f-y0, u = (px*(y2-y0)-(x2-x0)*py)*iD, v = ((x1-x0)*py-px*(y1-y0))*iD, w = 1-u-v; int in = u >= 0 && v >= 0 && w >= 0; if (!in && (u < -s1 || v < -s2 || w < -s0)) continue; long k = (long)y*n+x; if (id[k] >= 0 && !in) continue; if (!in && id[k] == -1) id[k] = -2-t; else if (in) id[k] = t; else continue; b[k*2] = u; b[k*2+1] = v; } }
  for (long k = 0; k < (long)n*n; k++) if (id[k] < -1) id[k] = -2-id[k]; }
