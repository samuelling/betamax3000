// How much of the sky each corner of a thing sees, when nothing further off than `far` counts. in: corners, their normals, triangles. out: one number a corner. A tree of boxes, rays over the half sphere.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float lo[3],hi[3];int l,n;}Nd; static float*P,*N; static unsigned*I; static int nv,nt; static Nd*T; static int*O,nn=0; static float(*C)[3];
static int cmpa; static int cmp(const void*a,const void*b){float x=C[*(int*)a][cmpa],y=C[*(int*)b][cmpa];return x<y?-1:x>y;}
static void fit(Nd*d,int a,int n){for(int k=0;k<3;k++){d->lo[k]=1e9;d->hi[k]=-1e9;}for(int i=a;i<a+n;i++)for(int c=0;c<3;c++)for(int k=0;k<3;k++){float v=P[I[O[i]*3+c]*3+k];if(v<d->lo[k])d->lo[k]=v;if(v>d->hi[k])d->hi[k]=v;}}
static void build(int id,int a,int n){Nd*d=&T[id];fit(d,a,n);if(n<=4){d->l=a;d->n=n;return;}int ax=0;float b=0;float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};for(int i=a;i<a+n;i++)for(int k=0;k<3;k++){float v=C[O[i]][k];if(v<lo[k])lo[k]=v;if(v>hi[k])hi[k]=v;}for(int k=0;k<3;k++)if(hi[k]-lo[k]>b){b=hi[k]-lo[k];ax=k;}
 int m=n/2;cmpa=ax;qsort(O+a,n,4,cmp);d->l=nn;d->n=0;nn+=2;int c=d->l;build(c,a,m);build(c+1,a+m,n-m);}
static float hit(const float*o,const float*d,float far){float iv[3]={1/d[0],1/d[1],1/d[2]};int st[64],sp=0;st[sp++]=0;float best=far;while(sp){Nd*q=&T[st[--sp]];float a=1e-4f,b=best;for(int k=0;k<3;k++){float t0=(q->lo[k]-o[k])*iv[k],t1=(q->hi[k]-o[k])*iv[k];if(t0>t1){float s=t0;t0=t1;t1=s;}if(t0>a)a=t0;if(t1<b)b=t1;}if(a>b)continue;
  if(!q->n){st[sp++]=q->l;st[sp++]=q->l+1;continue;}for(int i=q->l;i<q->l+q->n;i++){unsigned*t=I+O[i]*3;float*A=P+t[0]*3,*B=P+t[1]*3,*D=P+t[2]*3,e1[3],e2[3],p[3],s[3],r[3];for(int k=0;k<3;k++){e1[k]=B[k]-A[k];e2[k]=D[k]-A[k];s[k]=o[k]-A[k];}p[0]=d[1]*e2[2]-d[2]*e2[1];p[1]=d[2]*e2[0]-d[0]*e2[2];p[2]=d[0]*e2[1]-d[1]*e2[0];float de=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2];if(fabsf(de)<1e-12f)continue;float in=1/de,u=(s[0]*p[0]+s[1]*p[1]+s[2]*p[2])*in;if(u<0||u>1)continue;r[0]=s[1]*e1[2]-s[2]*e1[1];r[1]=s[2]*e1[0]-s[0]*e1[2];r[2]=s[0]*e1[1]-s[1]*e1[0];float v=(d[0]*r[0]+d[1]*r[1]+d[2]*r[2])*in;if(v<0||u+v>1)continue;float w=(e2[0]*r[0]+e2[1]*r[1]+e2[2]*r[2])*in;if(w>1e-4f&&w<best)best=w;}}return best;}
int main(int c,char**v){nv=atoi(v[1]);nt=atoi(v[2]);float far=atof(v[3]),fl=atof(v[4]);int K=atoi(v[5]);P=malloc(nv*12);N=malloc(nv*12);I=malloc(nt*12);if(fread(P,12,nv,stdin)!=nv||fread(N,12,nv,stdin)!=nv||fread(I,12,nt,stdin)!=nt)return 1;T=malloc(sizeof(Nd)*(nt*2+8));O=malloc(nt*4);C=malloc(nt*12);for(int i=0;i<nt;i++){O[i]=i;for(int k=0;k<3;k++)C[i][k]=(P[I[i*3]*3+k]+P[I[i*3+1]*3+k]+P[I[i*3+2]*3+k])/3;}nn=1;build(0,0,nt);
 float*R=malloc(nv*4);
 #pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<nv;i++){float*n=N+i*3,t[3],b[3],o[3];float a[3]={fabsf(n[0])<.9f,0,0};if(a[0]==0)a[1]=1;t[0]=n[1]*a[2]-n[2]*a[1];t[1]=n[2]*a[0]-n[0]*a[2];t[2]=n[0]*a[1]-n[1]*a[0];float l=1/sqrtf(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]);for(int k=0;k<3;k++)t[k]*=l;b[0]=n[1]*t[2]-n[2]*t[1];b[1]=n[2]*t[0]-n[0]*t[2];b[2]=n[0]*t[1]-n[1]*t[0];for(int k=0;k<3;k++)o[k]=P[i*3+k]+n[k]*.006f;
  unsigned h=i*2654435761u;float s=0;for(int j=0;j<K;j++){float u=(j+.5f)/K,p=j*2.39996323f+(h&1023)*.006136f,r=sqrtf(u),z=sqrtf(1-u),d[3];for(int k=0;k<3;k++)d[k]=t[k]*r*cosf(p)+b[k]*r*sinf(p)+n[k]*z;float e=hit(o,d,far);if(d[1]<-1e-3f){float g=(fl-o[1])/d[1];if(g>0&&g<e)e=g;}s+=e>=far?1:sqrtf(e/far)*.85f;}R[i]=s/K;}
 fwrite(R,4,nv,stdout);return 0;}
