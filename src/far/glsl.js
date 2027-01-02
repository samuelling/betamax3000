import { lo, hi, F } from './map.js';
/* a lake that is half in the place and half out of it: the real one is a flat sheet on the map, and gets a bottom */ const LK = () => { const l = F.p?.lake; return l ? `if(q.x>${(l[0] - F.p.e).toFixed(1)}&&q.x<${(l[1] - F.p.e).toFixed(1)}&&q.y>${(l[2] - F.p.s).toFixed(1)}&&q.y<${(l[3] - F.p.s).toFixed(1)}) h-=2.6*(1.-smoothstep(.02,.11,abs(h)));` : '' };
// The country round about, as the graphics chip sees it. Everything that asks for the ground (terrain.js, hext) gets it from here once somebody can get past the edge of the map.
/** n: how many cells the near map is wide, c: how many metres one of them is; both are known before anything is compiled */
export const FARH = (n, c) => /* glsl */`
uniform highp sampler2DArray uCh; uniform vec4 uCa,uCb,uCc,uCe;
/* from the place's own metres to metres east and south of it */
vec2 cq(vec2 p){ return vec2(p.x*uCa.x+p.y*uCa.y,p.y*uCa.x-p.x*uCa.y); }
vec2 cback(vec2 q){ return vec2(q.x*uCa.x-q.y*uCa.y,q.x*uCa.y+q.y*uCa.x); }
/* heights between the cells, without a crease: four reads do the work of sixteen */
float bh(vec2 u,float l){ vec2 t=u*${n}.-.5,i=floor(t),f=t-i,a=f*f,b=a*f,w0=(1.-f)*(1.-f)*(1.-f)/6.,w1=(4.-6.*a+3.*b)/6.,w3=b/6.,w2=1.-w0-w1-w3,g0=w0+w1,g1=w2+w3,h0=(w1/g0-.5+i)/${n}.,h1=(w3/g1+1.5+i)/${n}.;
 return (textureLod(uCh,vec3(h0,l),0.).r*g0.x+textureLod(uCh,vec3(h1.x,h0.y,l),0.).r*g1.x)*g0.y+(textureLod(uCh,vec3(h0.x,h1.y,l),0.).r*g0.x+textureLod(uCh,vec3(h1,l),0.).r*g1.x)*g1.y; }
/* 0 where the squares round him have come, 1 where there is only the coarse map */
float cedge(vec2 q){ vec2 d=abs(q-uCe.xy); return smoothstep(uCe.z,uCe.w,max(d.x,d.y)); }
vec2 cwide(vec2 q){ return clamp(q*uCc.z+uCc.xy,vec2(.002),vec2(uCc.w)); }
float landQ(vec2 q){ float w=cedge(q),h=0.; if(w<1.) h=bh(q*uCb.z+uCb.xy,0.); if(w>0.) h=mix(h,bh(cwide(q),1.),w); h+=uCa.w; ${LK()} return h; }
/* the flats lie in bars and pools (map.js has the same sum) */
float landH(vec2 p){ float h=landQ(cq(p)),w=${F.p?.tide ? '0.' : 'smoothstep(-2.6,-1.2,h)*(1.-smoothstep(.55,1.25,h))'}; if(w>0.) h+=w*(.13*sin(p.y*.052+2.3*sin(p.x*.0083+p.y*.0041)+1.1*sin(p.x*.023-p.y*.013))+.07*sin(p.x*.041+p.y*.067+1.9*sin(p.y*.017+p.x*.006))+.035*sin(p.y*.131+p.x*.022+1.5*sin(p.x*.037))); return h; }
/* the same, quickly: good enough for a slope */
float landL(vec2 q,float w){ float h=0.; if(w<1.) h=textureLod(uCh,vec3(q*uCb.z+uCb.xy,0.),0.).r; if(w>0.) h=mix(h,textureLod(uCh,vec3(cwide(q),1.),0.).r,w); return h; }
#define CCELL ${c}.
`;
/** and what covers it: colour from the air, woods, sand, marsh, ponds, streets. For the ground only */
export const FARM = n => /* glsl */`
uniform sampler2DArray uCm; uniform vec4 uCq,uCs;
const float HW[16]=float[16](.7,.8,1.45,1.5,1.6,1.7,2.0,2.7,2.8,3.0,3.1,3.4,3.9,4.3,4.9,5.4);
Surf both(Surf a,Surf b,float k){ a.alb=mix(a.alb,b.alb,k); a.n=normalize(mix(a.n,b.n,k)); a.rough=mix(a.rough,b.rough,k); a.ao=mix(a.ao,b.ao,k); a.spec=mix(a.spec,b.spec,k); a.wet=mix(a.wet,b.wet,k); return a; }
/* tree tops from above: the nearest one's middle, how far that is, and a number of its own */
vec4 crown(vec2 p){ vec2 i=floor(p),f=p-i,o=vec2(0.); float m=9.,k=0.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=vec2(x,y),h=hash22(i+g),r=g+h*.86+.07-f; float d=dot(r,r); if(d<m){ m=d; o=r; k=h.x; } } return vec4(o,sqrt(m),k); }
/* one kind of ground in its own colours, evened out round 1 */
vec3 dl(vec4 t,float l){ return t.rgb/max(textureLod(gA,vec3(.5,.5,l),10.).rgb,vec3(.004)); }
float st_=0.; /* how much of it is street */
void country(inout Surf s,vec2 uv,float dist,float y,out vec3 No){ y-=(${(F.p?.sea || 0).toFixed(2)});
 vec2 q=cq(uv),qx=cq(gX),qy=cq(gY); float ew=cedge(q),px=length(gX)+length(gY); vec2 un=q*uCb.z+uCb.xy; vec4 D=ew<1.?textureGrad(uCm,vec3(un,0.),qx*uCb.z,qy*uCb.z):vec4(0.); if(ew>0.) D=mix(D,textureGrad(uCm,vec3(cwide(q),2.),qx*uCc.z,qy*uCc.z),ew); vec4 K=ew<1.?textureGrad(uCm,vec3(un,1.),qx*uCb.z,qy*uCb.z)*(1.-ew):vec4(0.);
 float e=ew>.5?64.:CCELL; vec2 gr=cback(vec2(landL(q-vec2(e,0.),ew)-landL(q+vec2(e,0.),ew),landL(q-vec2(0.,e),ew)-landL(q+vec2(0.,e),ew))/(2.*e)); vec3 gn=normalize(vec3(gr.x,1.,gr.y));
 float n1=vnoise(uv*.021+3.),n2=vnoise(uv*.11+7.)*.6+vnoise(uv*.31)*.4,n3a=vnoise(uv*.9)*.6+vnoise(uv*2.3+4.)*.4,far=smoothstep(6.,45.,dist); bool nr=dist<60.; vec2 ub=MB*uv,ur=MR*uv+n1*9.; float pick=smoothstep(.38,.62,n2);
 float cn=smoothstep(.18,.62,D.a+(n3a-.5)*.16*(1.-far)),sd=smoothstep(.25,.70,K.g+(n2-.5)*.25),ms=smoothstep(.25,.65,K.a+(n2-.5)*.2)*(1.-sd),lit=1.-smoothstep(420.,900.,dist);
 vec3 al=D.rgb*D.rgb; { float l_=dot(al,vec3(.3,.59,.11)); al=mix(vec3(l_),al,1.12)*mix(mix(1.85,1.45,cn),1.,smoothstep(.05,.20,l_)); }
 /* what is mown, and what the tide mows: from the air both are only dark */ { float l_=dot(al,vec3(.3,.59,.11)),gn_=(1.-cn)*(1.-sd)*(1.-ms)*(1.-smoothstep(.13,.21,l_))*(1.-smoothstep(.012,.035,al.r-al.g*1.12))*smoothstep(1.0,1.9,y); vec3 tu=mix(vec3(.088,.104,.036),vec3(.178,.152,.070),smoothstep(.30,.72,n1*.45+n2*.35+n3a*.2)); /* next to the dunes nobody mows */ tu=mix(vec3(.232,.188,.104)*mix(.75,1.15,n2),tu,smoothstep(8.,170.,length(uv-clamp(uv,${lo()},${hi()}))+(n1-.5)*90.)); al=mix(al,mix(tu*(.55+.45*clamp(l_/.09,.4,1.7)),al,.30),gn_*.86); 
  /* salt hay in the last week of October: gold where it lies in swirls, olive along the creeks, russet higher up. How light it is as a whole the camera saw */ if(ms>.01){ float f1=1.-smoothstep(1.5,5.,px),f2=1.-smoothstep(.4,1.6,px),a=vnoise(uv*.047+1.7),b=vnoise(uv*.17+a*4.),c=vnoise(uv*.62+b*2.),p_=a*.52+mix(.5,b,f1)*.31+mix(.5,c,f2)*.17; vec3 mc=mix(vec3(.118,.100,.044),vec3(.262,.196,.088),smoothstep(.34,.62,p_)); mc=mix(mc,vec3(.190,.100,.052),smoothstep(.50,.72,vnoise(uv*.019+9.))*${(F.p?.hay?.[1] ?? .8).toFixed(2)}); mc*=${(F.p?.hay?.[0] ?? 1).toFixed(2)}*(.50+.50*clamp(l_/.085,${F.p?.hay ? '.75' : '.35'},1.9))*mix(1.,.78+.44*c,f2); /* runnels */ float rn=abs(vnoise(uv*.043+vec2(b*.35,a*.2)+21.)-.5); mc*=1.-.55*f1*smoothstep(.030,.006,rn)*smoothstep(.35,.6,a); al=mix(al,mc,ms*.82); } }
 float yt_=y+${(F.p?.tide || 0).toFixed(2)},wt=1.-smoothstep(.36,1.22,yt_+(n2-.5)*.55); wt*=1.-cn; float bare=max(sd,wt*(1.-ms)),df=1.-smoothstep(90.,320.,dist);
 vec2 nx=vec2(0.); float ro=.93,ao=1.;
 if(df>0.){ vec3 m=vec3(1.); vec2 k=vec2(0.); float a_=1.,r_=.93;
  float wg=clamp((1.-bare)*(1.-cn*lit),0.,1.),wl=cn*lit*(1.-bare);
  vec3 S_=vec3(0.); float W=0.;
  if(bare>.02){ float l=wt>.5?1.:0.; vec4 t=grA(uv,ub,ur,.42,.33,.047,l,pick,far*.85,nr),n=grN(uv,ur,.42,.047,l,far*.6,nr); S_+=dl(t,l)*bare; k+=(n.xy*2.-1.)*bare; a_+=(n.w-1.)*bare; W+=bare; }
  if(wg>.02){ vec4 t=grA(uv,ub,ur,.42,.35,.055,4.,pick,far*.6,nr),n=grN(uv,ur,.42,0.,4.,0.,nr); S_+=mix(vec3(1.),dl(t,4.),.8)*wg; k+=(n.xy*2.-1.)*wg*.8; a_+=(n.w-1.)*wg; W+=wg; }
  if(wl>.02){ vec4 t=grA(uv,ub,ur,.55,.47,.09,7.,pick,far*.55,nr),n=grN(uv,ur,.55,0.,7.,0.,nr); vec3 fl=t.rgb*vec3(.86,.70,.52)*mix(.62,1.10,n2); al=mix(al,fl,wl); S_+=wl; k+=(n.xy*2.-1.)*wl; a_+=(n.w-1.)*wl; W+=wl; }
  if(W>0.){ m=S_/W; k/=W; } al*=mix(vec3(1.),clamp(m,.25,2.4),df); nx=k*df*mix(1.,.55,far); ao=mix(1.,a_,df); }
 al*=mix(.86,1.13,n1)*mix(.90,1.09,n2);
 /* woods from further off: no tree stands there, only their tops */
 float cw=cn*(1.-lit)*(1.-smoothstep(3.,9.,px)); if(cw>.01){ vec4 c=crown(uv/7.4+n1*.7); float d=min(c.z*1.35,1.),up=sqrt(max(0.,1.-d*d)); vec2 g=c.xy*1.35; al*=mix(1.,mix(.42,1.34,up)*mix(.78,1.24,c.w),cw); al=mix(al,al*mix(vec3(1.18,.94,.70),vec3(.86,1.04,.92),step(.5,fract(c.w*7.3))),cw*.55); nx+=-g*cw*.95; ao=mix(ao,mix(.45,1.,up),cw); }
 else if(cn>0.&&lit<1.) al*=mix(1.,.90,cn*(1.-lit));
 /* where the tide has been: dark, then shining */
 ro=mix(ro,.55,wt*bare); al*=mix(1.,.74,wt*bare*smoothstep(1.4,.5,yt_)); float sheen=(1.-smoothstep(.02,.20,y+(n3a-.5)*.09+(n2-.5)*.10))*(1.-cn)*(1.-ms*${F.p?.tide ? '.85' : '0.'}),und=1.-smoothstep(-.28,.0,y),pud=sheen*(1.-smoothstep(.045,.15,length(gr)+(n3a-.5)*.03)); al*=mix(1.,.50,max(pud,und)); al=mix(al,al*vec3(.60,.70,.68),und); ro=mix(ro,.055,pud*.96); nx*=1.-pud*.92;
 float spc=mix(.28,.5,wt*bare),wtr=0.;
 /* streets: near by from the line itself, further off from a map of how far the next one is */
 vec2 r1=q*uCs.z+uCs.xy; vec2 c1=abs(r1-.5); if(max(c1.x,c1.y)<.495){ vec4 R=textureLod(uCm,vec3(r1,4.),0.); float aa=clamp(px*.7,.05,6.),pv=(R.r-.5)*48.,du=(R.g-.5)*48.; float ht=(1.-smoothstep(-.4,2.6,(R.a-.5)*48.))*.55; al*=1.-ht*(1.-smoothstep(900.,2200.,dist)); ao*=1.-ht*.5;
  vec2 r0=q*uCq.z+uCq.xy,c0=abs(r0-.5); float kd=-1.,dc=0.,hw=3.1; if(max(c0.x,c0.y)<.495&&dist<700.){ vec2 t=r0*${n}.; ivec2 i=ivec2(floor(t)); vec4 k=texelFetch(uCm,ivec3(i,3),0); if(k.r<.995){ float a=k.g*6.2831853; dc=abs(k.r*8.+dot((t-vec2(i)-.5)/(${n}.*uCq.z),vec2(cos(a),sin(a)))); float b=floor(k.b*255.+.5); kd=mod(b,16.); hw=HW[int(floor(b/16.))]; if(kd<6.5||kd>8.5) pv=dc-hw; else du=dc-hw; } }
  float gz=(n3a-.5)*.34,as=1.-smoothstep(-aa,aa,pv+gz*(kd>5.5||kd<0.?1.:.35)); ${F.p?.walk ? `{ /* flags along the kerb, and in town up to the walls of the houses */ float sw=kd<5.7?(1.-smoothstep(${F.p.walk.toFixed(1)}-aa,${F.p.walk.toFixed(1)}+aa,pv)):0.; ${F.p.yard ? `sw=max(sw,(1.-smoothstep(${(F.p.yard - 1).toFixed(1)},${(F.p.yard + 1).toFixed(1)},(R.a-.5)*48.+(n2-.5)*3.)));` : ''} sw*=(1.-as)*(1.-smoothstep(500.,1400.,dist)*.4); if(sw>0.){ vec2 fg=abs(fract(uv/1.53)-.5); float j_=1.-smoothstep(.0,.02+px*1.2,min(.5-fg.x,.5-fg.y)); vec3 sc=vec3(.225,.220,.208)*mix(.80,1.12,n2)*(1.-.35*j_*(1.-smoothstep(.1,.5,px))); ${F.p.yard ? 'sc=mix(sc,vec3(.175,.098,.078)*mix(.8,1.15,n3a),smoothstep(.42,.56,vnoise(uv*.0045+5.)*.75+n1*.25)*.8*(1.-smoothstep(3.5,6.,pv))); sc=mix(sc,vec3(.115,.112,.108),smoothstep(3.5,7.,pv)*.75);' : ''} sc=mix(sc,vec3(.30,.295,.28),(1.-smoothstep(.16,.20+aa,pv))*.8); al=mix(al,sc,sw); nx*=1.-sw*.7; ro=mix(ro,.88,sw); } } ` : ''}if(as>0.){ vec4 h=grA(uv,ub,ur,.24,0.,.061,5.,0.,far*.5,nr),hn=grN(uv,ur,.24,0.,5.,0.,nr); vec3 c=mix(vec3(.088,.087,.085),h.rgb*.92,.55)*mix(.80,1.14,n1)*(1.-.16*smoothstep(.55,.8,n3a)); if(kd>9.5) c=vec3(.150,.138,.122)*mix(.7,1.2,n3a); else /* the street that leads out of the place is the one that leads into it */ c=mix(c,vec3(${(F.p?.road || [.046, .047, .050]).map(v => v.toFixed(3)).join()})*mix(.78,1.24,n3a),.80*smoothstep(210.,24.,length(uv-clamp(uv,${lo()},${hi()}))));
   if(kd>=0.){ float l=smoothstep(.055+aa*.5,.055-aa*.2,abs(dc-.13)); float w=1.-smoothstep(160.,420.,dist); if(kd>1.5&&kd<4.5) c=mix(c,vec3(.52,.36,.05)*(.75+.4*n3a),l*w*.85); if(kd<3.5) c=mix(c,vec3(.55)*(.75+.4*n3a),smoothstep(.06+aa*.5,.06-aa*.2,abs(dc-hw+.42))*w*.8); float tr=exp(-pow((abs(dc-hw*.48)-.72)/.30,2.)); c*=1.-.13*tr*w; }
   st_=as; al=mix(al,c,as); nx=mix(nx,(hn.xy*2.-1.)*df,as); ro=mix(ro,.86,as); ao=mix(ao,1.,as); }
  float dt_=(1.-smoothstep(-aa,aa,du+gz*2.))*(1.-as)*.85; if(dt_>0.){ al=mix(al,mix(vec3(.30,.245,.175),al*1.25,.25)*mix(.8,1.12,n3a),dt_); ro=mix(ro,.95,dt_); } }
 /* water that lies higher than the sea */
 { float pd_=(K.r-.502)*31.8,bx_=length(uv-clamp(uv,${lo()},${hi()})); ${F.p?.bank ? 'pd_=min(pd_,bx_-(3.+10.*vnoise(uv*.06+3.)));' : ''} wtr=smoothstep(-.7,.7,pd_+(n3a-.5)*.8)*step(.01,bx_); } if(ew>=1.) wtr=0.; ${F.p?.lake ? 'if(vW.y<-.35) wtr=0.;' : ''} if(wtr>0.){ float tm=uTime; vec2 rp=vec2(vnoise(uv*.55+tm*vec2(.35,.22))-vnoise(uv*.55+vec2(.6,0.)+tm*vec2(.35,.22)),vnoise(uv*.55+tm*vec2(.35,.22))-vnoise(uv*.55+vec2(0.,.6)+tm*vec2(.35,.22)))*.10+vec2(vnoise(uv*2.1-tm*.5)-.5,vnoise(uv.yx*2.1+tm*.5)-.5)*.03; float sh=smoothstep(9.,.5,(K.r-.5)*32.); al=mix(al,mix(vec3(.012,.017,.014),vec3(.060,.052,.032),sh*.7),wtr); nx=mix(nx,rp/(1.+dist*.004),wtr); ro=mix(ro,.045,wtr); ao=mix(ao,1.,wtr); spc=mix(spc,.5,wtr); gn=normalize(mix(gn,vec3(0.,1.,0.),wtr)); }
 vec3 tn=normalize(vec3(nx.x,1.,-nx.y)); s.n=normalize(vec3(gn.x+tn.x*gn.y,gn.y,gn.z+tn.z*gn.y)); s.alb=al; s.rough=clamp(ro,.045,1.); s.ao=mix(1.,ao,.75); s.spec=spc; s.wet=max(smoothstep(.62,.25,s.rough)*wt,wtr); s.em=vec3(0.); s.metal=0.; No=gn;
}
`;
