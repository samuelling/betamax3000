// Blurred reflections of the sky for five roughnesses, and 9 irradiance coefficients. in: W x H x 3 floats equirect (north at u=.5). out: 5 strips + 27 floats
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define W 256
#define H 128
static float e[H][W][3],D[H][W][3],A[H];
int main(int c,char**v){FILE*f=fopen(v[1],"rb");fread(e,4,W*H*3,f);fclose(f);
 for(int j=0;j<H;j++){float t=M_PI*(j+.5f)/H;A[j]=sinf(t)*(M_PI/H)*(2*M_PI/W);for(int i=0;i<W;i++){float p=2*M_PI*((i+.5f)/W-.5f);D[j][i][0]=sinf(t)*sinf(p);D[j][i][1]=cosf(t);D[j][i][2]=-sinf(t)*cosf(p);}}
 float R[5]={.16f,.32f,.5f,.72f,1.f};f=fopen(v[2],"wb");
 for(int l=0;l<5;l++){static float o[H][W][3];float a=R[l]*R[l],a2=a*a;
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*n=D[y][x];float s[3]={0},w=0;for(int j=0;j<H;j++)for(int i=0;i<W;i++){float*d=D[j][i],q=n[0]*d[0]+n[1]*d[1]+n[2]*d[2];if(q<=0)continue;
    float nh2=(1+q)*.5f,k=nh2*(a2-1)+1;float g=a2/(k*k)*q*A[j];w+=g;s[0]+=g*e[j][i][0];s[1]+=g*e[j][i][1];s[2]+=g*e[j][i][2];}for(int k=0;k<3;k++)o[y][x][k]=s[k]/w;}
  fwrite(o,4,W*H*3,f);}
 float sh[9][3]={{0}};for(int j=0;j<H;j++)for(int i=0;i<W;i++){float*d=D[j][i],x=d[0],y=d[1],z=d[2],b[9]={.282095f,.488603f*y,.488603f*z,.488603f*x,1.092548f*x*y,1.092548f*y*z,.315392f*(3*z*z-1),1.092548f*x*z,.546274f*(x*x-y*y)};for(int k=0;k<9;k++)for(int q=0;q<3;q++)sh[k][q]+=b[k]*e[j][i][q]*A[j];}
 fwrite(sh,4,27,f);fclose(f);return 0;}
