// Smoke, fire and dirt for the explosions: a 3D fluid solver (plus ballistic grains), rendered from the side with light arriving
// from each direction stored separately, so the game can light the baked frames from wherever its sun is.
// usage: sim <mode> <outfile> [grid width]      out: 64 frames of S x S x 7 floats: right,left,top,bottom,back,alpha,heat
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef float F;
static int X=128,Y=160,Z=128,N; static F cs;                       // cs: cell size (domain is 2 wide)
#define ID(i,j,k) ((size_t)(k)*X*Y+(size_t)(j)*X+(i))
#define FOR _Pragma("omp parallel for schedule(static)") for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++)
static F*u,*v,*w,*u1,*v1,*w1,*p,*dv,*d,*t,*d1,*t1,*tmp,*tmp2,*cx,*cy,*cz,*cm,*src;
static F*al(){return calloc(N,sizeof(F));}
static inline F cl(F a,F l,F h){return a<l?l:a>h?h:a;}
static F hs(int a,int b,int c){unsigned h=a*374761393u+b*668265263u+c*2147483647u*7u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffffff)/16777215.f;}
static F ns(F x,F y,F z){int a=floorf(x),b=floorf(y),c=floorf(z);F f=x-a,g=y-b,h=z-c;f=f*f*(3-2*f);g=g*g*(3-2*g);h=h*h*(3-2*h);
 #define L(a,b,t) ((a)+((b)-(a))*(t))
 return L(L(L(hs(a,b,c),hs(a+1,b,c),f),L(hs(a,b+1,c),hs(a+1,b+1,c),f),g),L(L(hs(a,b,c+1),hs(a+1,b,c+1),f),L(hs(a,b+1,c+1),hs(a+1,b+1,c+1),f),g),h);}
static F fb(F x,F y,F z){return ns(x,y,z)*.53f+ns(x*2.1f+5,y*2.1f,z*2.1f)*.27f+ns(x*4.3f,y*4.3f+9,z*4.3f)*.14f+ns(x*8.7f,y*8.7f,z*8.7f+3)*.06f;}
static inline F tri(const F*a,F x,F y,F z){x=cl(x,0,X-1.001f);y=cl(y,0,Y-1.001f);z=cl(z,0,Z-1.001f);int i=x,j=y,k=z;F f=x-i,g=y-j,h=z-k;const F*q=a+ID(i,j,k);
 F a0=q[0]+(q[1]-q[0])*f,a1=q[X]+(q[X+1]-q[X])*f;const F*r=q+(size_t)X*Y;F b0=r[0]+(r[1]-r[0])*f,b1=r[X]+(r[X+1]-r[X])*f;a0+=(a1-a0)*g;b0+=(b1-b0)*g;return a0+(b0-a0)*h;}
static void adv(F*o,const F*a,F dt,int mc){F s=dt/cs;
 FOR{size_t q=ID(i,j,k);o[q]=tri(a,i-u[q]*s,j-v[q]*s,k-w[q]*s);}
 if(!mc)return; FOR{size_t q=ID(i,j,k);tmp2[q]=tri(o,i+u[q]*s,j+v[q]*s,k+w[q]*s);}
 memcpy(tmp,o,N*sizeof(F));
 FOR{size_t q=ID(i,j,k);F x=cl(i-u[q]*s,0,X-1.001f),y=cl(j-v[q]*s,0,Y-1.001f),z=cl(k-w[q]*s,0,Z-1.001f);int I=x,J=y,K=z;F lo=1e9,hi=-1e9;for(int c=0;c<8;c++){F e=a[ID(I+(c&1),J+((c>>1)&1),K+(c>>2))];if(e<lo)lo=e;if(e>hi)hi=e;}
  o[q]=cl(tmp[q]+.5f*(a[q]-tmp2[q]),lo,hi);}}
static void project(int it){
 FOR{size_t q=ID(i,j,k);F a=i?u[q-1]:u[q],b=i<X-1?u[q+1]:u[q],c=j?v[q-X]:0,e=j<Y-1?v[q+X]:v[q],f=k?w[q-X*Y]:w[q],g=k<Z-1?w[q+X*Y]:w[q];dv[q]=.5f*(b-a+e-c+g-f)*cs-src[q]*cs*cs;}
 for(int n=0;n<it;n++)for(int c=0;c<2;c++){
  #pragma omp parallel for schedule(static)
  for(int k=1;k<Z-1;k++)for(int j=0;j<Y-1;j++)for(int i=1+((j+k+c)&1);i<X-1;i+=2){size_t q=ID(i,j,k);F b=j?p[q-X]:p[q];F r=(p[q-1]+p[q+1]+b+p[q+X]+p[q-X*Y]+p[q+X*Y]-dv[q])/6;p[q]+=1.75f*(r-p[q]);}}
 F s=.5f/cs; FOR{if(!i||!k||i==X-1||k==Z-1||j==Y-1)continue;size_t q=ID(i,j,k);u[q]-=s*(p[q+1]-p[q-1]);v[q]-=s*(p[q+X]-(j?p[q-X]:p[q]));w[q]-=s*(p[q+X*Y]-p[q-X*Y]);if(j==0){v[q]=v[q]>0?v[q]:0;}}}
static void confine(F eps,F dt){F s=.5f/cs;
 FOR{if(!i||!j||!k||i==X-1||j==Y-1||k==Z-1)continue;size_t q=ID(i,j,k),Q=X*Y;cx[q]=s*(w[q+X]-w[q-X]-v[q+Q]+v[q-Q]);cy[q]=s*(u[q+Q]-u[q-Q]-w[q+1]+w[q-1]);cz[q]=s*(v[q+1]-v[q-1]-u[q+X]+u[q-X]);cm[q]=sqrtf(cx[q]*cx[q]+cy[q]*cy[q]+cz[q]*cz[q]);}
 FOR{if(!i||!j||!k||i==X-1||j==Y-1||k==Z-1)continue;size_t q=ID(i,j,k),Q=X*Y;F a=cm[q+1]-cm[q-1],b=cm[q+X]-cm[q-X],c=cm[q+Q]-cm[q-Q],l=1/(sqrtf(a*a+b*b+c*c)+1e-3f);a*=l;b*=l;c*=l;F e=eps*cs*dt*(d[q]>.01f||t[q]>.01f);
  u[q]+=e*(b*cz[q]-c*cy[q]);v[q]+=e*(c*cx[q]-a*cz[q]);w[q]+=e*(a*cy[q]-b*cx[q]);}}
#define SW(a,b) {F*q_=a;a=b;b=q_;}
static void soft(F*a,F s){                                         // damps the checkerboard mode of a collocated grid
 #pragma omp parallel for
 for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++){size_t q=ID(i,j,k);if(!i||!j||!k||i==X-1||j==Y-1||k==Z-1){tmp[q]=a[q];continue;}size_t Q=X*Y;tmp[q]=a[q]*(1-s)+s*(a[q-1]+a[q+1]+a[q-X]+a[q+X]+a[q-Q]+a[q+Q])/6;}
 memcpy(a,tmp,N*sizeof(F));}
static void step(F dt,F buoy,F wt,F eps,F cool,F fade,F drag,int it){
 FOR{size_t q=ID(i,j,k);v[q]+=dt*(buoy*t[q]-wt*d[q]);F g=1/(1+dt*drag);u[q]*=g;v[q]*=g;w[q]*=g;}
 confine(eps,dt); soft(u,.16f);soft(v,.16f);soft(w,.16f); project(it);
 adv(u1,u,dt,1);adv(v1,v,dt,1);adv(w1,w,dt,1);adv(d1,d,dt,1);adv(t1,t,dt,1);SW(u,u1)SW(v,v1)SW(w,w1)SW(d,d1)SW(t,t1)
 F cd=expf(-fade*dt);FOR{size_t q=ID(i,j,k);d[q]*=cd;F T=t[q];t[q]=T/(1+cool*dt*(.4f+T));}}
// ------------------------------------------------------------------ render
static F*lr,*ll,*lt,*lb,*lk;
static void render(F*o,int S,F sg,F y0,F size){                  // looks along -z; frame shows x in [-size,size], y in [y0,y0+2size]
 F a=sg*cs*64*.045f;
 #pragma omp parallel for
 for(int k=0;k<Z;k++)for(int j=0;j<Y;j++){F s=0;for(int i=0;i<X;i++){size_t q=ID(i,j,k);ll[q]=s;s+=d[q];}s=0;for(int i=X-1;i>=0;i--){size_t q=ID(i,j,k);lr[q]=s;s+=d[q];}}
 #pragma omp parallel for
 for(int k=0;k<Z;k++)for(int i=0;i<X;i++){F s=0;for(int j=0;j<Y;j++){size_t q=ID(i,j,k);lb[q]=s;s+=d[q];}s=0;for(int j=Y-1;j>=0;j--){size_t q=ID(i,j,k);lt[q]=s;s+=d[q];}}
 #pragma omp parallel for
 for(int j=0;j<Y;j++)for(int i=0;i<X;i++){F s=0;for(int k=0;k<Z;k++){size_t q=ID(i,j,k);lk[q]=s;s+=d[q];}}
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<S;y++)for(int x=0;x<S;x++){F px=((x+.5f)/S*2-1)*size,py=y0+(1-(y+.5f)/S)*2*size;F gx=(px+1)/cs-.5f,gy=py/cs-.5f;F*q=o+((size_t)y*S+x)*7;for(int c=0;c<7;c++)q[c]=0;if(gy<0||gy>Y-1||gx<0||gx>X-1)continue;F T=1;
  for(int k=Z-1;k>=0&&T>.003f;k--){F z=k;F D=tri(d,gx,gy,z),H=tri(t,gx,gy,z);if(D<1e-4f&&H<1e-3f)continue;F e=expf(-D*a*1.f),A=1-e;
   #define LT(f) ({F s_=tri(f,gx,gy,z)*a;.62f*expf(-s_*.55f)+.38f*expf(-s_*.13f);})
   q[0]+=T*A*LT(lr);q[1]+=T*A*LT(ll);q[2]+=T*A*LT(lt);q[3]+=T*A*LT(lb);q[4]+=T*A*LT(lk);q[6]+=T*H*sqrtf(H+1e-5f)*cs*26;T*=e;}
  q[5]=1-T;}}
static F edge(F px,F py,F pz){F a=cl((1-fabsf(px))/.12f,0,1),b=cl((1-fabsf(pz))/.12f,0,1);return a*b;}
// ------------------------------------------------------------------ ballistic grains
typedef struct{F x,y,z,u,v,w,k,m;}G;
static F rn(){return rand()/(F)RAND_MAX;} static F gs(){return sqrtf(-2*logf(rn()+1e-7f))*cosf(6.2831853f*rn());}
static void splat(F x,F y,F z,F m){F a=(x+1)/cs-.5f,b=y/cs-.5f,c=(z+1)/cs-.5f;int i=floorf(a),j=floorf(b),k=floorf(c);if(i<0||j<0||k<0||i>=X-1||j>=Y-1||k>=Z-1)return;F f=a-i,g=b-j,h=c-k;for(int n=0;n<8;n++)d[ID(i+(n&1),j+((n>>1)&1),k+(n>>2))]+=m*((n&1)?f:1-f)*((n>>1&1)?g:1-g)*((n>>2)?h:1-h);}
int main(int c,char**v_){char*mode=v_[1];if(c>3){X=Z=atoi(v_[3]);Y=X*5/4;}int S=256,NF=64;cs=2.f/X;N=X*Y*Z;
 F**all[]={&u,&v,&w,&u1,&v1,&w1,&p,&dv,&d,&t,&d1,&t1,&tmp,&tmp2,&cx,&cy,&cz,&cm,&src,&lr,&ll,&lt,&lb,&lk};for(int i=0;i<24;i++)*all[i]=al();
 F*o=malloc(sizeof(F)*S*S*7);FILE*f=fopen(v_[2],"wb");srand(7);
 #define POS F px=(i+.5f)*cs-1,py=(j+.5f)*cs,pz=(k+.5f)*cs-1;size_t q=ID(i,j,k);
 if(!strcmp(mode,"dirt")||!strcmp(mode,"splash")){              // jets of sand (or water) thrown up and falling back
  int wet=mode[0]=='s',n=900000;G*g=malloc(n*sizeof(G));int J=wet?26:46;F jx[64],jz[64],js[64],jw[64];for(int i=0;i<J;i++){F a=6.283f*rn(),s=wet?.05f+.30f*powf(rn(),1.3f):.10f+.75f*powf(rn(),.8f);jx[i]=cosf(a)*s;jz[i]=sinf(a)*s;js[i]=(wet?1.35f:1.12f)*(.30f+.95f*rn())*(1-.35f*s);jw[i]=wet?.02f+.035f*rn():.010f+.035f*rn()*rn();}
  for(int i=0;i<n;i++){int j=rand()%J;F s=js[j]*powf(rn(),.55f)*2.55f;G*q=g+i;F dx=jx[j]+gs()*jw[j],dz=jz[j]+gs()*jw[j],l=1/sqrtf(1+dx*dx+dz*dz);q->u=dx*l*s;q->v=l*s;q->w=dz*l*s;q->x=gs()*.035f;q->z=gs()*.035f;q->y=.01f;F r=rn();q->k=r<.38f?3.2f+3*rn():.30f+1.6f*rn()*rn();q->m=(q->k>3?.45f:1.f);}
  F T=0,TT=wet?1.9f:2.1f,gr=2.35f;for(int fr=0;fr<NF;fr++){F tn=powf((fr+1.f)/NF,1.2f)*TT;while(T<tn-1e-5f){F dt=fminf(.006f,tn-T);T+=dt;
    #pragma omp parallel for
    for(int i=0;i<n;i++){G*q=g+i;if(q->y<0)continue;F e=1/(1+q->k*dt);q->u*=e;q->w*=e;q->v=(q->v-gr*dt)*e;q->x+=(q->u+.05f*(q->k>3))*dt;q->y+=q->v*dt;q->z+=q->w*dt;}}
   memset(d,0,N*sizeof(F));memset(t,0,N*sizeof(F));F age=(fr+1.f)/NF;for(int i=0;i<n;i++)if(g[i].y>=0)splat(g[i].x,g[i].y,g[i].z,g[i].m*(g[i].k>3?1-.55f*age:1));
   F tot=.034f*(X/128.f)*(X/128.f)*(X/128.f)*(wet?.8f:1);FOR{POS (void)py;d[q]*=tot*edge(px,py,pz)*cl(1.6f-age*1.6f,0,1);}
   render(o,S,wet?16:30,0,wet?.86f:.80f);fwrite(o,sizeof(F),S*S*7,f);}
  return fclose(f),0;}
 int fire=!strcmp(mode,"fireball"),puff=!strcmp(mode,"puff"),burst=!strcmp(mode,"burst"),flame=!strcmp(mode,"flame"),plume=!strcmp(mode,"plume");
 F T=0;
 if(fire||burst){FOR{POS F n=fb(px*5+3,py*5,pz*5+1),r=sqrtf(px*px+pz*pz+(py-.10f)*(py-.10f)*1.6f)-(n-.5f)*.34f,m=cl((.23f-r)/.05f,0,1);d[q]=m*(fire?1.1f:1.5f);t[q]=m*(fire?1.15f:.55f)*(.6f+.8f*fb(px*9,py*9,pz*9));
   F a=atan2f(pz,px),jet=powf(ns(a*2.6f+20,py*3+4,7),2)*2.6f,l=sqrtf(px*px+py*py+pz*pz)+.05f;F sp=m*(fire?2.6f:3.0f)*(.35f+jet);u[q]=px/l*sp;w[q]=pz/l*sp;v[q]=(py+.05f)/l*sp*(fire?1.15f:2.3f);}}
 if(puff){FOR{POS F n=fb(px*4.2f+3,py*4.2f,pz*4.2f+1),r=sqrtf(px*px+pz*pz+(py-.85f)*(py-.85f))-(n-.5f)*.55f,m=cl((.34f-r)/.09f,0,1);d[q]=m*(.5f+.9f*fb(px*8,py*8+4,pz*8));t[q]=m*.35f;u[q]=(ns(px*3,py*3,pz*3+9)-.5f)*1.5f+px*.7f*m;v[q]=(ns(px*3+7,py*3,pz*3)-.5f)*1.5f+(py-.85f)*.7f*m;w[q]=(ns(px*3,py*3+7,pz*3)-.5f)*1.5f+pz*.7f*m;}}
 int pre=(flame||plume)?90:0;                                     // steady sources settle first; the last frames cross-fade into the first
 F TT=fire?2.6f:burst?3.4f:puff?2.6f:flame?1.9f:3.4f; F*keep=NULL;int XF=(flame||plume)?16:0;if(XF)keep=malloc(sizeof(F)*S*S*7*XF);
 for(int i=0;i<pre;i++){F dt=.02f;T+=dt;
  FOR{POS F r=sqrtf(px*px+pz*pz)-(ns(px*6,T*3,pz*6)-.5f)*.22f,m=cl((.26f-r)/.08f,0,1)*(py<.07f);if(m>0){F n=.35f+1.1f*fb(px*7+T*1.5f,T*4,pz*7);if(flame){t[q]=fmaxf(t[q],m*n*1.25f);d[q]=fmaxf(d[q],m*.16f);}else{t[q]=fmaxf(t[q],m*n*.6f);d[q]=fmaxf(d[q],m*n);}v[q]=fmaxf(v[q],m*.5f);}}
  step(dt,flame?7.5f:3.2f,0,flame?7:5,flame?3.6f:.8f,flame?1.2f:.35f,.15f,22);}
 for(int fr=0;fr<NF+XF;fr++){F a=(fr+1.f)/NF,b=fr/(F)NF,ex=(fire||burst)?1.55f:1.f;F span=(powf(a,ex)-powf(b,ex))*TT;int sub=(int)ceilf(span/.018f);if(sub<1)sub=1;
  for(int s=0;s<sub;s++){F dt=span/sub;T+=dt;
   if(fire||burst){F k=fire?(T<.17f?15.f:0):(T<.10f?20.f:0);FOR{size_t q=ID(i,j,k);src[q]=0;}if(k>0)FOR{size_t q=ID(i,j,k);src[q]=0;} if(k>0){
      #pragma omp parallel for
      for(int q=0;q<N;q++)src[q]=k*cl(t[q],0,1);}
     step(dt,fire?4.6f:1.5f,fire?.05f:.38f,fire?10:7,fire?1.15f:3.0f,fire?.42f:.55f,fire?.5f:1.1f,26);}
   if(puff)step(dt,.75f,0,5.5f,1.2f,.75f,.3f,22);
   if(flame||plume){FOR{POS F r=sqrtf(px*px+pz*pz)-(ns(px*6,T*3,pz*6)-.5f)*.22f,m=cl((.26f-r)/.08f,0,1)*(py<.07f);if(m>0){F n=.35f+1.1f*fb(px*7+T*1.5f,T*4,pz*7);if(flame){t[q]=fmaxf(t[q],m*n*1.25f);d[q]=fmaxf(d[q],m*.16f);}else{t[q]=fmaxf(t[q],m*n*.6f);d[q]=fmaxf(d[q],m*n);}v[q]=fmaxf(v[q],m*.5f);}}
    step(dt,flame?7.5f:3.2f,0,flame?7:5,flame?3.6f:.8f,flame?1.2f:.35f,.15f,22);}}
  F fo=1;if(fire)fo=cl((1-a)/.30f,0,1);if(burst)fo=cl((1-a)/.42f,0,1);if(puff)fo=cl((1-a)/.40f,0,1)*cl(a/.08f,0,1);
  memcpy(d1,d,N*sizeof(F));memcpy(t1,t,N*sizeof(F));FOR{POS F e=edge(px,py,pz)*fo;if(py>2.2f)e*=cl((2.45f-py)/.25f,0,1);d[q]*=e;t[q]*=e;}
  render(o,S,fire?13:burst?17:puff?11:flame?5:12,puff?.05f:0,fire?.80f:burst?.74f:puff?.80f:flame?.62f:.95f);memcpy(d,d1,N*sizeof(F));memcpy(t,t1,N*sizeof(F));
  if(XF){if(fr<XF)memcpy(keep+(size_t)fr*S*S*7,o,sizeof(F)*S*S*7);
   if(fr>=NF){F k=(fr-NF+.5f)/XF;F*q=keep+(size_t)(fr-NF)*S*S*7;for(int i=0;i<S*S*7;i++)q[i]=o[i]*(1-k)+q[i]*k;}
   if(fr>=XF&&fr<NF)fwrite(o,sizeof(F),S*S*7,f);
   if(fr==NF+XF-1)fwrite(keep,sizeof(F),(size_t)S*S*7*XF,f);}
  else fwrite(o,sizeof(F),S*S*7,f);}
 fclose(f);return 0;}
