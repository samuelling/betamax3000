// Shared lighting: every surface in the game goes through mk(), which gives it the sun with cascaded shadows, sky light, blurred sky
// reflections, the moving point lights, and (where asked) reflections of what was on screen a frame ago.
import * as T from 'three'; import { Quick, settle } from './quick.js';
export const G = {                                                   // uniforms shared by every material
  uTime: { value: 0 }, uFz: { value: Array.from({ length: 32 }, () => new T.Vector4()) }, uFn: { value: 0 }, uSunDir: { value: new T.Vector3() }, uSunCol: { value: new T.Color(7.4, 5.0, 2.9) }, uSkyK: { value: 0.60 },
  uCsm: { value: [0, 1, 2, 3].map(() => new T.Matrix4()) }, uCsmFar: { value: new T.Vector4(9, 30, 95, 330) }, uCsmC: { value: [0, 1, 2, 3].map(() => new T.Vector4()) }, uEye: { value: new T.Vector3() }, uLie: { value: new T.Vector4(0, -1, 0, 0) }, uCsmTex: { value: new T.Vector4(1, 1, 1, 1) }, uShadow: { value: null },
  uSH: { value: Array.from({ length: 9 }, () => new T.Vector3()) }, uEnv: { value: null }, uEnvR: { value: 6 }, uSky: { value: null }, uSkyP: { value: new T.Vector4() }, uEnvO: { value: 0 }, uPuffK: { value: 1 }, uFr: { value: 0 },
  uPL: { value: Array.from({ length: 16 }, () => new T.Vector4()) }, uRes: { value: new T.Vector2(1, 1) },
  uPrevC: { value: null }, uPrevD: { value: null }, uPrevVP: { value: new T.Matrix4() }, uPrevV: { value: new T.Matrix4() }, uPrevOn: { value: 0 },
  uHgt: { value: null }, uGrd: { value: null }, uPat: { value: null },
  /* the country round about (far/map.js): its heights, near and wide; its colour and what stands there; its streets; how the place is turned in it, whether it is there and how much higher it lies; where the near map begins, the wide one, how far the near one reaches; and the two pictures of the streets */ uCh: { value: null }, uCm: { value: null }, uCa: { value: new T.Vector4(1, 0, 0, 0) }, uCb: { value: new T.Vector4(0, 0, 1, 1) }, uCc: { value: new T.Vector4(0, 0, 1, 1) }, uCe: { value: new T.Vector4(0, 0, 0, 1) }, uCq: { value: new T.Vector4(9, 9, 1, 0) }, uCs: { value: new T.Vector4(9, 9, 1, 0) },
  uWind: { value: new T.Vector2(0.9, 0.42) }, uGust: { value: new T.Vector4(0, 1, -999, 0) }, /* what somebody looks at from behind (a vehicle he drives), and how far round that line leaves get out of the way; 0: nowhere */ uLfT: { value: new T.Vector4(0, 0, 0, 0) }, uCam: { value: new T.Vector3() }, uShOn: { value: 1 }, uVm: { value: 0 }, uVmM: { value: new T.Matrix4() }, uVmT: { value: null }, uDesk: { value: new T.Vector4() }, uDeskC: { value: new T.Vector3() }, uDeskD: { value: new T.Vector4(0, -1, 0, .3) }, uYd: { value: Array.from({ length: 7 }, () => new T.Vector4(0, 0, 1, 1)) },
  uGI: { value: null }, uGIo: { value: new T.Vector4(0, 0, 0, 0) }, uGIl: { value: new T.Vector3() }, uGIs: { value: new T.Vector3(1, 1, 1) }, uGIn: { value: new T.Vector3(1, 1, 1) }, uGIr: { value: 1 },
  /* a building whose light was worked out beforehand (tools/bake.mjs): the sheet that lies on its walls, the eight kinds of light on it and what each is like now, whether the lamps still light things themselves (0: only their glint), and how much sky there is where there is nothing but sky */
  uLm: { value: null }, uGn: { value: null }, uGo: { value: new T.Vector3() }, uGs: { value: new T.Vector3() }, uLc: { value: Array.from({ length: 8 }, () => new T.Vector3()) }, uLdk: { value: 1 }, uSkO: { value: 1 }, /* what an eye makes out where there is no light at all */ uFil: { value: new T.Vector3() }, /* torches: where and how far, which way and how wide, what colour */ uTo: { value: Array.from({ length: 8 }, () => new T.Vector4()) }, uToc: { value: Array.from({ length: 4 }, () => new T.Vector3()) }, /* what comes back off the spot your own lamp makes: where that is, and how much */ uTob: { value: new T.Vector4() },
  /* one storey of a tower, open to the sky on four sides (lv/boston/upstairs.js): where its floor is and whether it is there, its turn and half its size, the sky at each side and straight up, the ground, the sun from in there, and what lamps still burn */
  uRm: { value: new T.Vector4(0, 0, 0, 0) }, uRn: { value: new T.Vector4(1, 0, 1, 1) }, uRs: { value: Array.from({ length: 5 }, () => new T.Vector3()) }, uRg: { value: new T.Vector3() }, uRl: { value: new T.Vector3() }, uRt: { value: Array.from({ length: 10 }, () => new T.Vector4()) },
  uFogP: { value: new T.Vector4(.0008, .018, .0008, 260) }, uFogC: { value: new T.Vector4(0, 0, 0, 0) }, uFogB: { value: 0 }, uFogH: { value: 0 }, /* standing in a cloud: how much of it is straight overhead */ uFogS: { value: 0 }, uVolP: { value: new T.Vector4(.0029, .10, 2.2, 0) },   // haze: density, how fast it thins with height, extra far away, from where; a colour of its own; its floor; shafts of light
  uTilt: { value: new T.Vector4(0, 0, 0, 0) }, uHull: { value: new T.Vector4(0, 0, 0, 0) }, uWet: { value: 0 }, uAsh: { value: 0 }, uSkyT: { value: new T.Vector3(1, 1, 1) }, uBrk: { value: 0 }, /* the flash: what it saw (a picture of depths from where it came), how to look a spot up in that, which way it was and how far it has burnt in */ uFlT: { value: null }, uFlM: { value: new T.Matrix4() }, uFlD: { value: new T.Vector4(1, 0, 0, 0) }, /* two walls of which there is a much finer picture: where they are in the big one; and how the three share the sheet */ uFlQ: { value: [new T.Vector4(), new T.Vector4()] }, uFlA: { value: new T.Vector4(1, 0, 0, 0) }, uRoof: { value: null }, uRoofP: { value: new T.Vector4(0, 0, 1, 0) }, uFootY: { value: new T.Vector2(-1e4, -1e4) }, uLampD: { value: null }, uLampG: { value: null }, uLampP: { value: new T.Vector4(0, 0, 0, 0) }, uGlow: { value: Array.from({ length: 24 }, () => new T.Vector4()) }, /* the sheet with the shadows of the lamps (shade.js) and one point of it; how bright the ground is under them, where that picture lies, and its points to the metre */ uLsT: { value: null }, uLsP: { value: new T.Vector4(1, 1, 1, 0) }, uBnc: { value: null }, uBnP: { value: new T.Vector4(0, 0, 1, 0) }, uBnQ: { value: new T.Vector4(-1e9, 0, 1, 0) }, uBnR: { value: new T.Vector4(-1e5, 1e5, -1e5, 1e5) }, uBnT: { value: 1 }, uMic: { value: null }, uSeas: { value: new T.Vector4(0, 0, 0, 0) }, uLap: { value: new T.Vector4(0, 0, 0, 0) }, uLapZ: { value: new T.Vector3() }, uLapH: { value: new T.Vector3() }, uLapS: { value: new T.Vector3() }, uBlue: { value: 0 },   // a year going by (home/years.js)
};
/** what this tape's world needs from every surface: lamps (fixed lights on a grid), wet (rain on whatever has no roof) */
/** fell: what is made while this is on hangs on houses, and comes down with them (true: lv/boston/block.js, zones; 2: goes where the building round it has gone, gone.js). gone: there is such a building here, and every surface asks whether the sky is open over it by now */
export const Q = { /* the light in the air: 0 none of its own, 1 in a house, 2 a town's (rooms: and those of a tower), 3 a big building's */ gi: undefined, rooms: false, fell: false, gone: false, dock: false, torch: false, /* seen with the rods of the eye (only where it is night, not wherever somebody carries a light) */ rods: false, ssr: true, taps: 10, lamps: false, /* lamps throw shadows: how often each is asked */ lsh: 0, desk: false, wet: false, ash: false, seas: false, taa: false, mic: 2 };
export const COMMON = /* glsl */`
#define PI 3.14159265
uniform float uTime, uSkyK, uPuffK, uEnvO, uEnvR, uPrevOn, uShOn, uVm, uFr; uniform vec3 uSunDir, uSunCol, uSH[9], uCam, uEye; uniform vec4 uCsmC[4]; uniform mat4 uCsm[4], uPrevVP, uPrevV, uVmM; uniform vec4 uCsmFar, uCsmTex, uSkyP, uPL[16], uLie; uniform vec2 uRes, uWind; uniform vec4 uGust, uLfT;
uniform sampler2DShadow uShadow, uVmT; uniform sampler2D uEnv, uSky, uPrevC, uPrevD; uniform highp sampler3D uGI; uniform vec4 uGIo, uRm, uRn, uRt[10]; uniform vec3 uRs[5], uRg, uRl; uniform vec3 uGIl, uGIs, uGIn; uniform float uGIr; uniform vec3 uLc[8], uFil; uniform float uLdk, uSkO;
uniform vec4 uFogP, uFogC, uVolP, uRoofP, uLampP, uGlow[24]; uniform vec4 uTilt, uHull, uDesk, uDeskD; uniform vec3 uDeskC; uniform float uFogB, uFogH, uWet, uAsh, uBrk; uniform vec3 uSkyT; uniform vec2 uFootY; uniform sampler2D uRoof, uLampD, uLampG; uniform vec4 uSeas, uLap; uniform float uBlue; uniform vec3 uLapZ, uLapH, uLapS;
#ifdef GONE
/* a building of which parts have come down: how much of what was at a place has gone (r), and how far the sky is open there now (g) */
uniform highp sampler3D uGn; uniform vec3 uGo,uGs; vec2 gone_(vec3 p){ vec3 u=(p-uGo)*uGs; return any(greaterThan(abs(u-.5),vec3(.5)))?vec2(0.):texture(uGn,u).rg; }
#endif
#ifdef RUIN
float rFa_=0.;
#endif
/* how far inside the house a point is (0 outdoors, 1 in a room) */
float gin(vec3 e){ float d=min(5.72-abs(e.x),4.24-abs(e.z)), rf=2.62+(4.3-abs(e.z))*.9325, dm=min(abs(e.x),min(abs(e.x-3.6),abs(e.x+3.6))); if(dm<.80&&e.z<0.&&e.z>-3.34) rf=max(rf,4.82); return smoothstep(0.,.06,d)*smoothstep(-.03,.08,rf-e.y)*smoothstep(-.35,-.15,e.y); }
/* the light in the streets of a town: a grid that lies on the ground (how high that is comes in its fourth channel), its floors further apart the higher they are (tools/city_gi.mjs) */
#if !defined(GI) || defined(ROOMS)
vec4 giR(vec3 P,vec3 n){ vec3 d=P-uRm.xyz; if(d.y<-.35||d.y>10.2) return vec4(0.); vec2 q=vec2(d.x*uRn.x-d.z*uRn.y,d.x*uRn.y+d.z*uRn.x), m=vec2(n.x*uRn.x-n.z*uRn.y,n.x*uRn.y+n.z*uRn.x), a=uRn.zw-abs(q); vec3 up=uRs[4], nl=vec3(m.x,n.y,m.y); if(min(a.x,a.y)<.25) return vec4(0.);
 if(d.y>3.96){ vec2 h=vec2(13.,7.)-abs(q-vec2(-5.,-8.5)); vec2 k=vec2(3.2,1.6)-abs(q-vec2(9.75,4.)); bool A=min(h.x,h.y)>0.&&d.y<10.12; if(!A&&(min(k.x,k.y)<0.||d.y>6.75)) return vec4(0.);   /* the lift house, and the hut over the other stair */
  vec3 L=(A?vec3(-6.6,5.3,-1.3):vec3(6.4,5.2,4.))-vec3(q.x,d.y,q.y); float r2=dot(L,L), ar=A?6.5:5.; L/=sqrt(r2); vec3 E=uRs[A?0:3]*1.3*ar*max(dot(nl,L),0.)*max(A?L.z:-L.x,0.)/(3.1416*r2+ar)+up*(.040+.14*exp(-r2*.03)); if(A){ L=vec3(1.5,8.9,-9.)-vec3(q.x,d.y,q.y); r2=dot(L,L); E+=vec3(1.,.72,.40)*uRt[7].w*(max(dot(nl,L)/sqrt(r2),0.)+.14)*22./(r2+1.); } return vec4(E,1.); }
 float w=smoothstep(.25,.55,min(a.x,a.y)), y=d.y, nr=0.; vec3 E=up*.075; bool in_=abs(q.x)<13.&&abs(q.y)<6.5; float A=.8-y, B=3.2-y, hz=max(1.-abs(n.y),0.);
 for(int k=0;k<4;k++){ vec2 o=k==0?vec2(0.,1.):k==1?vec2(1.,0.):k==2?vec2(0.,-1.):vec2(-1.,0.); bool Z=(k&1)==0; float D=(Z?uRn.w:uRn.z)-dot(q,o), no=dot(m,o), Ca=Z?6.5:13., Ct=Z?13.:6.5, p=dot(q,o), t=abs(Z?q.x:q.y); float v=mix(1.,smoothstep(Ct-1.5,Ct+8.,t),1.-smoothstep(-Ca-.5,Ca,p)); if(in_) v=Z?.015:abs(q.y)<1.35?.30*smoothstep(-13.,11.,p):.03; D=max(D,.12);
  float ra=1./sqrt(D*D+A*A), rb=1./sqrt(D*D+B*B), s0=A*ra, s1=B*rb, c0=D*ra, c1=D*rb, fs=B>0.?max(0.,.5*(no*(s1-max(s0,0.))+n.y*((A>0.?c0:1.)-c1))):0., fg=A<0.?max(0.,.5*(no*(min(s1,0.)-s0)+n.y*(c0-(B<0.?c1:1.)))):0., e=exp(-D/5.5)*v;
  E+=v*2.2*(uRs[k]*fs*1.35+uRg*fg)+uRs[k]*e*.12; nr+=e; float su=max(dot(o,uRl.xy),0.); E+=uSunCol*v*su*uRl.z*exp(-D/4.2)*.26*(.62-.38*n.y); }
 E+=up*.11*nr; for(int i=0;i<10;i++){ vec4 L=uRt[i]; if(L.z<=0.) continue; bool em=i>7; vec3 l=vec3(L.x-q.x,(em?2.62:2.93)-y,L.y-q.y); float r2=dot(l,l); if(r2>150.) continue; bool li=abs(L.x)<13.&&abs(L.y)<6.5; if(li!=in_) continue; float f=1.-r2/150.; l/=sqrt(r2+.01); E+=(em?vec3(1.,.80,.52):vec3(.92,1.,.98))*L.z*2.8*f*f*(max(dot(nl,l),0.)*(em?.30+.70*max(l.y,0.):max(l.y,0.))+(em?.13:.09))/(r2+.8); }
 return vec4(E,w); }
#endif
#if !defined(GI) || GI == 2
vec4 giC(vec3 P,vec3 n){
#if !defined(GI) || defined(ROOMS)
 if(uRm.w>0.){ vec4 r=giR(P,n); if(r.a>0.) return r; }
#endif
 vec3 q=P+n*1.7; vec2 g=(q.xz-uGIl.xz)/uGIs.xz, b=g/(uGIn.xz-1.); float w=smoothstep(0.,.04,min(min(b.x,1.-b.x),min(b.y,1.-b.y))); if(w<=0.) return vec4(0.); float K=uGIn.z*6., u=(g.x+.5)/uGIn.x, z=clamp(g.y,0.,uGIn.z-1.)+.5, l=log2(1.+max(q.y-texture(uGI,vec3(u,.5/uGIn.y,z/K)).a*31.875-.6,0.)/2.5), v=(min(l,uGIn.y-1.)+.5)/uGIn.y; w*=1.-smoothstep(uGIn.y-1.2,uGIn.y-.3,l); if(w<=0.) return vec4(0.); vec3 m=n*n, x=texture(uGI,vec3(u,v,(z+(n.x>0.?0.:uGIn.z))/K)).rgb, y=texture(uGI,vec3(u,v,(z+(n.y>0.?2.:3.)*uGIn.z)/K)).rgb, c=texture(uGI,vec3(u,v,(z+(n.z>0.?4.:5.)*uGIn.z)/K)).rgb; return vec4((x*x*m.x+y*y*m.y+c*c*m.z)*uGIr,w); }
#endif
/* the light in the air of a big building: a net of knots, at each of them what comes from six sides, eight kinds of light. gvN: all of it but the sky, gvS: how much sky */
vec3 gvN=vec3(0.); float gvS=1.;
#if !defined(GI) || GI == 3
vec4 giV(vec3 P,vec3 n){ vec3 g=(P+n*.30-uGIl)/uGIs, e=min(g,uGIn-1.-g); float w=smoothstep(-.4,1.6,min(min(e.x,e.y),e.z)); gvN=vec3(0.); gvS=uSkO; if(w<=0.) return vec4(0.); g=clamp(g,vec3(0.),uGIn-1.)+.5; float K=uGIn.z*12.; vec2 u=g.xy/uGIn.xy; vec3 m=n*n, s=vec3(n.x>0.?0.:2.,n.y>0.?4.:6.,n.z>0.?8.:10.)*uGIn.z+g.z; vec4 a,b,t; t=texture(uGI,vec3(u,s.x/K)); a=t*t*m.x; t=texture(uGI,vec3(u,(s.x+uGIn.z)/K)); b=t*t*m.x; t=texture(uGI,vec3(u,s.y/K)); a+=t*t*m.y; t=texture(uGI,vec3(u,(s.y+uGIn.z)/K)); b+=t*t*m.y; t=texture(uGI,vec3(u,s.z/K)); a+=t*t*m.z; t=texture(uGI,vec3(u,(s.z+uGIn.z)/K)); b+=t*t*m.z;
 gvS=a.z; gvN=uLc[0]*a.x+uLc[1]*a.y+uLc[3]*a.w+uLc[4]*b.x+uLc[5]*b.y+uLc[6]*b.z+uLc[7]*b.w; return vec4(gvN+uLc[2]*a.z+uFil*(.75+.25*n.y),w); }
#endif
#ifdef DOCK
#if DOCK == 2
/* inside an aeroplane (lv/hold.js). uRm: where it is (w below nought: somebody is in it). uRn: which way it lies, the lower edge of the hole its ramp leaves, how red. uRs: what is out there, the lamps at the ramp */
float dkE(vec3 p,vec3 q,vec3 n){ vec3 c=cross(p,q); float l=length(c); return l<1e-5?0.:acos(clamp(dot(p,q),-1.,1.))*dot(c/l,n); }
vec4 dock(vec3 P,vec3 n){ vec3 d=P-uRm.xyz, q=vec3(d.x*uRn.x-d.z*uRn.y,d.y,d.x*uRn.y+d.z*uRn.x), m=vec3(n.x*uRn.x-n.z*uRn.y,n.y,n.x*uRn.y+n.z*uRn.x); if(abs(q.x)>2.1||q.z<-7.8||q.z>10.6||q.y<-2.9||q.y>2.3) return vec4(0.); float w=smoothstep(10.4,8.7,q.z); q.z=min(q.z,9.12); vec3 E=vec3(0.);
 if(uRn.z<1.71){ vec3 a=normalize(vec3(1.45,uRn.z,9.3)-q), b=normalize(vec3(-1.45,uRn.z,9.3)-q), c=normalize(vec3(-1.45,1.72,9.3)-q), e=normalize(vec3(1.45,1.72,9.3)-q); E=uRs[0]*max(0.,-(dkE(a,b,m)+dkE(b,c,m)+dkE(c,e,m)+dkE(e,a,m))*.15915); }
 for(int j=0;j<4;j++){ vec3 L=vec3(0.,1.60,-6.+3.*float(j))-q; float r2=dot(L,L); E+=vec3(1.,.125,.066)*uRn.w*(max(dot(m,L)/sqrt(r2),0.)+.10)/(r2+.42); } for(int j=0;j<2;j++){ vec3 L=vec3(j==0?1.30:-1.30,1.22,5.62)-q; float r2=dot(L,L); E+=uRs[1]*(max(dot(m,L)/sqrt(r2),0.)+.08)/(r2+.14); }
 /* the window of the crew door, and the lamp on a helmet: uRs[3] where, uRg which way, uRl.x how bright */ { vec3 L=vec3(0.,.42,-7.3)-q; float l=length(L); E+=uRs[2]*(max(dot(m,L/l),0.)+.12)/(1.+l*l*.030); if(uRl.x>.001){ L=uRs[3]-q; l=length(L); E+=vec3(1.,.91,.76)*uRl.x*max(dot(m,L/l),0.)*smoothstep(.80,.96,-dot(L/l,uRg))/(l*l+.40); } }
 return vec4((E+uRn.w*vec3(.034,.0046,.0026)+vec3(.0016,.0018,.0022))/max(uSkyK,.05),w); }
#else
/* inside the ship they came out of (lv/well.js). uRm: where the sill of her gate is (w below nought: she is there). uRn: which way she lies, the lower edge of the hole her gate leaves, how much red. uRs: the day out there, her lamps */
float dkE(vec3 p,vec3 q,vec3 n){ vec3 c=cross(p,q); float l=length(c); return l<1e-5?0.:acos(clamp(dot(p,q),-1.,1.))*dot(c/l,n); }
vec4 dock(vec3 P,vec3 n){ vec3 d=P-uRm.xyz, q=vec3(d.x*uRn.x-d.z*uRn.y,d.y,d.x*uRn.y+d.z*uRn.x), m=vec3(n.x*uRn.x-n.z*uRn.y,n.y,n.x*uRn.y+n.z*uRn.x); if(abs(q.x)>8.7||q.z<-3.||q.z>47.||q.y<-1.||q.y>9.3) return vec4(0.); float w=smoothstep(-3.,1.2,q.z); q.z=max(q.z,.25);
 vec3 a=normalize(vec3(-7.75,uRn.z,0.)-q), b=normalize(vec3(7.75,uRn.z,0.)-q), c=normalize(vec3(7.75,8.55,0.)-q), e=normalize(vec3(-7.75,8.55,0.)-q), E=uRs[0]*max(0.,-(dkE(a,b,m)+dkE(b,c,m)+dkE(c,e,m)+dkE(e,a,m))*.15915)+uRs[1]*(m.y>0.?.30+.70*m.y:.30+.16*m.y);
 for(int j=0;j<4;j++){ vec3 L=vec3((j&1)==0?-7.86:7.86,5.2,j<2?2.4:12.8)-q; float r2=dot(L,L); E+=vec3(1.,.050,.022)*uRn.w*(max(dot(m,L)/sqrt(r2),0.)+.10)/(r2+1.6); } return vec4((E+vec3(.008,.010,.013))/max(uSkyK,.05),w); }
#endif
#endif
vec4 giE(vec3 P,vec3 n){
#ifdef DOCK
 if(uRm.w<0.){ vec4 k=dock(P,n); if(k.a>0.) return k; }
#endif
#if !defined(GI) || GI == 3
 if(uGIo.w>2.5) return giV(P,n);
#endif
#if !defined(GI) || GI == 2
 if(uGIo.w>1.5) return giC(P,n);
#endif
#if !defined(GI) || GI == 1
 if(uGIo.w<=0.) return vec4(0.); vec3 q=P-uGIo.xyz, a=abs(q); if(a.x>6.||a.z>4.6||q.y<-.5||q.y>6.4) return vec4(0.); float w=gin(q+n*.10); if(w<=0.) return vec4(0.); vec3 g=clamp((q+n*.20-uGIl)/uGIs,vec3(0.),uGIn-1.)+.5, m=n*n; float K=uGIn.z*6.; vec2 u=g.xy/uGIn.xy; vec3 x=texture(uGI,vec3(u,(g.z+(n.x>0.?0.:uGIn.z))/K)).rgb, y=texture(uGI,vec3(u,(g.z+(n.y>0.?2.:3.)*uGIn.z)/K)).rgb, z=texture(uGI,vec3(u,(g.z+(n.z>0.?4.:5.)*uGIn.z)/K)).rgb; return vec4((x*x*m.x+y*y*m.y+z*z*m.z)*uGIr*2.7,w);
#else
 return vec4(0.);
#endif
 }
float hash12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 hash22(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float vnoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y); }
float h3(vec3 q){ q=fract(q*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n3(vec3 q){ vec3 i=floor(q),f=fract(q); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fb3(vec3 q){ return n3(q)*.55+n3(q*2.3+7.1)*.29+n3(q*5.1+3.7)*.16; }
vec3 envLvl(vec2 uv,float l){ vec2 q=vec2(uv.x+uEnvO,(l+clamp(uv.y,.005,.995))/5.); vec3 c=textureLod(uEnv,q,0.).rgb; return pow(c,vec3(2.4))*uEnvR*uSkyT; }
vec2 dirUv(vec3 d){ return vec2(atan(d.x,-d.z)/(2.*PI)+.5, acos(clamp(d.y,-1.,1.))/PI); }
vec3 skyAt(vec3 d,float lod){ vec2 u=dirUv(d); float x=fract(u.x-.5+uSkyP.y-uSkyP.w); vec3 c=textureLod(uSky,vec2(x,min(u.y/uSkyP.z,.999)),lod).rgb; return pow(c,vec3(2.4))*uSkyP.x*uSkyT; }
vec3 envAt(vec3 d,float r){ vec2 uv=dirUv(d); float l=r<.16?0.:r<.32?(r-.16)/.16:r<.5?1.+(r-.32)/.18:r<.72?2.+(r-.5)/.22:3.+(r-.72)/.28; float f=floor(min(l,3.)); vec3 c=mix(envLvl(uv,f),envLvl(uv,f+1.),clamp(l-f,0.,1.)); if(r<.16&&d.y>0.) c=mix(skyAt(d,r*24.),c,smoothstep(.05,.16,r)); return c; }
vec3 irr(vec3 n){ return max(vec3(0.),uSH[0]*.886227+uSH[1]*1.023328*n.y+uSH[2]*1.023328*n.z+uSH[3]*1.023328*n.x+uSH[4]*.858086*n.x*n.y+uSH[5]*.858086*n.y*n.z+uSH[6]*(.743125*n.z*n.z-.247708)+uSH[7]*.858086*n.x*n.z+uSH[8]*.429043*(n.x*n.x-n.y*n.y)); }
vec3 fogCol(vec3 d){ /* straight down there is no horizon to take the colour from: whoever looked down from the air saw a wedge of light with its point right under him */ float dn_=max(-d.y,0.); d.y=max(d.y,.015); vec3 c=envAt(normalize(vec3(d.x,max(d.y,dn_*.8),d.z)),.42); if(uFogH>0.) c=mix(c,skyAt(normalize(vec3(d.x,.012*length(d.xz),d.z)),5.)*1.11,uFogH*(1.-smoothstep(.12,.7,dn_))); /* far off it takes the colour the sky has where it comes down */ float s=max(dot(d,uSunDir),0.); c=c*.90+uSunCol*(.018*pow(s,8.)+.07*pow(s,90.)); return mix(c,uFogC.rgb,uFogC.a); }
float fogAmt(vec3 a,vec3 b){ float L=length(b-a), ka=uFogP.y*max(a.y-uFogB,0.), kb=uFogP.y*max(b.y-uFogB,0.), d=kb-ka, e=abs(d)<.002?exp(-ka):(exp(-ka)-exp(-kb))/d; return 1.-exp(-(L*uFogP.x*e+max(L-uFogP.w,0.)*uFogP.z)); }
`;
/** is there anything between a lamp and this spot? at, d: where it hangs and which way it looks; t: its tile on the sheet and how wide it looks; z: how its depths are written down, and how many points its tile has */
export const LSHG = /* glsl */`
uniform sampler2DShadow uLsT; uniform sampler2D uBnc; uniform vec4 uLsP,uBnP,uBnQ,uBnR; uniform float uBnT; float ign();
float lsh(vec3 P,vec3 n,vec3 at,vec3 d,vec4 t,vec4 z){ vec3 e=P-at; float dz=dot(e,d); if(dz<.06) return 1.; float tx=2.*t.w*dz/z.z, q_=clamp(-dot(n,e)/max(length(e),.01),.14,1.), sl=min(sqrt(1.-q_*q_)/q_,5.); /* the more the light only brushes a surface, the further from it one has to ask */ e+=n*tx*1.25; dz=dot(e,d); vec3 r=abs(d.y)>.995?vec3(1.,0.,0.):normalize(cross(d,vec3(0.,1.,0.))), q=cross(r,d); vec2 u=vec2(dot(e,r),dot(e,q))/(dz*t.w); if(max(abs(u.x),abs(u.y))>.985) return 1.;
 float D=z.x-z.y/max(dz-tx*(.7+1.1*sl)-.03,.05), a=ign()*6.2831853, s=0.; vec2 k=vec2(t.z,t.z*uLsP.z), c=t.xy+(u*.5+.5)*k, g=vec2(cos(a),sin(a)), lo=t.xy+uLsP.xy*1.5, hi=t.xy+k-uLsP.xy*1.5; for(int i=0;i<LSH;i++){ s+=texture(uLsT,vec3(clamp(c+g*sqrt((float(i)+.5)/float(LSH))*uLsP.xy*2.3,lo,hi),D)); g=vec2(g.x*-.737369-g.y*.675490,g.x*.675490+g.y*-.737369); } return s/float(LSH); }
/* the light that comes up from the ground: the higher something hangs, the wider the stretch of it that it sees */
/* uBnQ: where a house or a ship has a second floor, the height that parts the two, where that floor is, and 2 */
vec3 bnc(vec3 P,vec3 n){ float k=.5-.5*n.y; if(k<.02) return vec3(0.); bool lo=P.y<uBnQ.x; float h=max(P.y-(lo?uBnQ.y:uBnP.w),0.), l=log2(1.+(h*1.1+.4)*uBnT); vec2 u=(P.xz+n.xz*(.5+h*.8)-uBnP.xy)*uBnP.z; if(uBnQ.z>1.5){ float m=exp2(l)/256.; u.y=clamp(u.y,m,1.-m)*.5+(lo?.5:0.); } return textureLod(uBnc,u,l).rgb*k; }
`;
/** what the lamps do to something that hangs in the air at q, seen along v: most of the light goes straight on, so it is bright when the lamp is behind it. lo: what comes from it anyway, n: how narrow the rest is */
export const LAMPV = /* glsl */`
vec3 lampv(vec3 q,vec3 v,float lo,float n){ vec3 s=vec3(0.); vec2 g=(q.xz-uLampP.xy)*uLampP.z; if(g.x<0.||g.y<0.||g.x>=64.||g.y>=64.) return s; ivec2 i=ivec2(g); if(q.y>uLampP.w) i.y+=64;
 for(int k=0;k<2;k++){ vec4 a=texelFetch(uLampG,ivec2(i.x+k*64,i.y),0)*255.; for(int j=0;j<4;j++){ int id=int(a[j]+.5); if(id==0) return s; vec4 p=texelFetch(uLampD,ivec2(0,id),0), h=texelFetch(uLampD,ivec2(1,id),0), u=texelFetch(uLampD,ivec2(2,id),0), b=texelFetch(uLampD,ivec2(3,id),0); vec3 L=p.xyz-q; float d2=dot(L,L), w=d2/(p.w*p.w); if(w>=1.||q.y<b.x||q.y>b.y) continue; L/=sqrt(d2+1e-4); w=1.-w*w; w*=w/(d2+.5); if(h.w>-1.5) w*=smoothstep(h.w,mix(h.w,1.,.45),-dot(L,u.xyz)); s+=h.rgb*w*(lo+(1.-lo)*pow(clamp(.5+.5*dot(v,L),0.,1.),n)); } } return s; }
`;
export const LIGHT = /* glsl */`
#ifdef LSH
${LSHG}
#endif
/* how much of the sun gets to this spot, as far as the surface itself knows (a front whose windows are only painted: lv/boston/city.js) */ float gSun=1.; float gRef=0.;
float ign(){ return fract(52.9829189*fract(dot(gl_FragCoord.xy+uFr*5.588238,vec2(.06711056,.00583715)))); }   /* another grain each frame when frames are averaged */
float shAt(vec3 c,float i,vec2 o,float r){ vec2 q=clamp(c.xy+o*r,.0015,.9985)*.5+vec2(mod(i,2.),floor(i*.5))*.5; return texture(uShadow,vec3(q,c.z)); }
float vmSh(vec3 p,vec3 n){
#ifdef LEAN
 return 1.;
#else
 vec3 q=(uVmM*vec4(p+n*.0016+uSunDir*.0012,1.)).xyz; if(q.x<.01||q.y<.01||q.x>.99||q.y>.99||q.z>=1.) return 1.; float a=ign()*6.2831853,s=0.; vec2 e=vec2(cos(a),sin(a)); for(int k=0;k<8;k++){ s+=texture(uVmT,vec3(q.xy+e*sqrt((float(k)+.5)/8.)*(2.2/1024.),q.z)); e=vec2(e.x*-.737369-e.y*.675490,e.x*.675490+e.y*-.737369); } return s*.125;
#endif
}
/* which shadow map a spot is in: by distance ahead, or through a scope by distance from what the scope looks at */
int csI(vec3 p,float j){ if(uCsmC[0].w>0.){ for(int i=0;i<4;i++) if(distance(p,uCsmC[i].xyz)*j<uCsmFar[i]) return i; return 4; } float d=-(viewMatrix*vec4(p,1.)).z*j; return d<uCsmFar.x?0:d<uCsmFar.y?1:d<uCsmFar.z?2:d>uCsmFar.w?4:3; }
float csm(vec3 p,vec3 n){ if(uShOn<.5) return 1.; if(uVm>1.5){ float v=vmSh(p,n); if(v<=0.||uCsmC[0].w>0.) return max(v,0.); vec3 c=(uCsm[1]*vec4(p+uSunDir*uCsmTex.y*2.,1.)).xyz; float w=0.; for(int k=0;k<4;k++) w+=shAt(c,1.,vec2(float(k&1)*2.-1.,float(k>>1)*2.-1.),1.2/2048.); return v*w*.25; }   /* the hands look at the second map: you are in the first one yourself */ float z=ign(); int i=csI(p,1.+.16*z); if(i>3) return 1.;
  float tx=uCsmTex[i], nl=clamp(dot(n,uSunDir),0.,1.); vec3 q=p+n*tx*(1.1+1.9*(1.-nl))+uSunDir*tx*1.1; vec3 c=(uCsm[i]*vec4(q,1.)).xyz; if(c.z>=1.||c.z<=0.) return 1.;
  float a=z*6.2831853, r=(i==0?3.0:i==1?2.0:1.5)/2048., s=0.; vec2 e=vec2(cos(a),sin(a)); const int N=TAPS; for(int k=0;k<N;k++){ float t=(float(k)+.5)/float(N); s+=shAt(c,float(i),e*sqrt(t),r); e=vec2(e.x*-.737369-e.y*.675490,e.x*.675490+e.y*-.737369); } return s/float(N); }
struct Surf{ vec3 alb,n,em; float rough,metal,ao,spec,trans,wet; };
#ifdef LAMPS
/* fixed lights: which eight matter here is looked up on a grid. Each has a reach, a cone if it wants one, and a floor and ceiling it cannot shine through */
vec3 brdf(vec3 f0,float a,vec3 n,vec3 v,vec3 l,float nl,float nv);
vec3 gLd=vec3(0.), gGn=vec3(0.,1.,0.); float gLw=0.;   /* which way most of the light comes from here, and how much of it there is */
vec3 lamps(Surf s,vec3 P,vec3 V,vec3 dif,vec3 f0,float a,float nv,float wr){ vec3 c=vec3(0.); vec2 g=(P.xz-uLampP.xy)*uLampP.z; if(g.x<0.||g.y<0.||g.x>=64.||g.y>=64.) return c; ivec2 i=ivec2(g); if(P.y>uLampP.w) i.y+=64;
 for(int k=0;k<2;k++){ vec4 q=texelFetch(uLampG,ivec2(i.x+k*64,i.y),0)*255.; for(int j=0;j<4;j++){ int id=int(q[j]+.5); if(id==0) return c; vec4 p=texelFetch(uLampD,ivec2(0,id),0), h=texelFetch(uLampD,ivec2(1,id),0), u=texelFetch(uLampD,ivec2(2,id),0), b=texelFetch(uLampD,ivec2(3,id),0); vec3 L=p.xyz-P; float d2=dot(L,L), w=d2/(p.w*p.w); if(w>=1.||P.y<b.x||P.y>b.y) continue; if(b.z>0.){ vec2 q_=floor(b.zw/4096.), r_=(b.zw-q_*4096.)/16.-128.; q_=q_/16.-128.; if(P.x<q_.x||P.x>r_.x||P.z<q_.y||P.z>r_.y) continue; } L/=sqrt(d2+1e-4); w=1.-w*w; w*=w/(d2+.5); if(h.w>-1.5) w*=smoothstep(h.w,mix(h.w,1.,.45),-dot(L,u.xyz)); { float e_=dot(h.rgb,vec3(.3,.5,.2))*w; gLd+=L*e_; gLw+=e_; } float l=(dot(s.n,L)+wr)/(1.+wr), dk_=max(uLdk,u.w), sh_=1.;
#ifdef LSH
  { vec4 t_=texelFetch(uLampD,ivec2(4,id),0); if(t_.w>0.&&w*max(h.r,h.g)>.0008) sh_=lsh(uVm>.5?P+L*1.1:P,gGn,p.xyz,u.xyz,t_,texelFetch(uLampD,ivec2(5,id),0)); c+=h.rgb*w*.028*(.35+.65*sh_)*dif*s.ao*dk_; if(l<=0.||sh_<=0.) continue; w*=sh_; }
#else
  c+=h.rgb*w*.09*dif*s.ao*dk_; if(l<=0.) continue;
#endif
  c+=h.rgb*w*l*(dif*dk_+brdf(f0,max(a,.05),s.n,V,L,l,nv)*(wr>0.?.3:1.)); } } return c; }
#ifdef DESK
/* the lamp you work by: one that throws real shadows (into the map that otherwise belongs to the hands). uDesk: where, how far; uDeskD: which way, how wide */
vec3 desk(Surf s,vec3 P,vec3 gn,vec3 V,vec3 dif,vec3 f0,float a,float nv){ vec3 L=uDesk.xyz-P; float d2=dot(L,L), r2=uDesk.w*uDesk.w; if(uDesk.w<=0.||d2>=r2) return vec3(0.); float d=sqrt(d2); L/=d; float l=dot(s.n,L), w=1.-d2*d2/(r2*r2); w*=w/(d2+.03)*smoothstep(uDeskD.w,mix(uDeskD.w,1.,.55),-dot(L,uDeskD.xyz)); if(w<=0.||(l<=0.&&s.trans<=0.)) return vec3(0.);
 float sh=1.; vec4 q=uVmM*vec4(P+gn*.0016+L*.0014,1.); q.xyz/=q.w; if(q.x>.004&&q.y>.004&&q.x<.996&&q.y<.996&&q.z<1.){ float z=ign()*6.2831853; vec2 e=vec2(cos(z),sin(z)); sh=0.; for(int k=0;k<12;k++){ sh+=texture(uVmT,vec3(q.xy+e*sqrt((float(k)+.5)/12.)*.0052,q.z)); e=vec2(e.x*-.737369-e.y*.675490,e.x*.675490+e.y*-.737369); } sh/=12.; }
 vec3 c=vec3(0.); if(l>0.) c=l*(dif+brdf(f0,max(a,.012),s.n,V,L,l,nv)); if(s.trans>0.) c+=dif*s.trans*vec3(1.,.42,.26)*smoothstep(-.35,.25,l)*(1.-smoothstep(.0,.5,l))*.9; return uDeskC*w*sh*c; }
#endif
/* the dark that gathers under a thing standing on a floor: 0 clear, 1 right beneath it */
float foot(vec3 P){ vec2 k=abs(P.y-uFootY); if(min(k.x,k.y)>.35) return 0.; vec4 f=textureLod(uRoof,(P.xz-uRoofP.xy)*uRoofP.z,0.); return k.x<k.y?f.g:f.b; }
#endif
#ifdef SSR
vec4 ssr(vec3 P,vec3 R,float rough){ if(uPrevOn<.5||R.y<-.1) return vec4(0.); float t=.35+.5*ign()*.35, pt=0.; vec4 res=vec4(0.);
  for(int k=0;k<22;k++){ vec3 q=P+R*t; vec4 c=uPrevVP*vec4(q,1.); if(c.w<.1) break; vec2 u=c.xy/c.w*.5+.5; if(u.x<0.||u.x>1.||u.y<0.||u.y>1.) break; float sd=textureLod(uPrevD,u,0.).r, z=c.w, dz=z-sd;
    if(dz>0.&&dz<t*.22+.6&&sd<900.){ float a=pt,b=t; for(int j=0;j<4;j++){ float m=(a+b)*.5; vec4 e=uPrevVP*vec4(P+R*m,1.); if(e.w-textureLod(uPrevD,e.xy/e.w*.5+.5,0.).r>0.) b=m; else a=m; } vec4 e=uPrevVP*vec4(P+R*b,1.); u=e.xy/e.w*.5+.5; vec2 w=smoothstep(vec2(0.),vec2(.10),u)*smoothstep(vec2(0.),vec2(.06),1.-u); res=vec4(textureLod(uPrevC,u,clamp(rough*9.*b/(z+b)*2.,0.,4.)).rgb,w.x*w.y); break; }
    pt=t; t=t*1.36+.12; } return res; }
#endif
vec3 envBRDF(vec3 f0,float r,float nv){ vec4 q=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y; vec2 ab=vec2(-1.04,1.04)*a+q.zw; return f0*ab.x+ab.y*clamp(50.*f0.g,0.,1.); }
vec3 brdf(vec3 f0,float a,vec3 n,vec3 v,vec3 l,float nl,float nv){ vec3 h=normalize(v+l); float nh=max(dot(n,h),0.),vh=max(dot(v,h),0.),a2=a*a,k=nh*nh*(a2-1.)+1.; return min(a2/(PI*k*k)*(.5/max(mix(2.*nl*nv,nl+nv,a),1e-3)),40.)*(f0+(1.-f0)*pow(1.-vh,5.)); }
#ifdef TORCH
/* what people carry: a hot spot, a ring round it, and a weak wide skirt */
uniform vec4 uTo[8],uTob; uniform vec3 uToc[4];
float torch(int i,vec3 P,out vec3 L){ vec4 p=uTo[i*2], q=uTo[i*2+1]; L=vec3(0.); if(p.w<=0.) return 0.; L=p.xyz-P; float d2=dot(L,L), d=sqrt(d2); if(d>p.w) return 0.; L/=d; float x=(-dot(L,q.xyz)-q.w)/(1.-q.w); if(x<=0.) return 0.; float x2=x*x; return (.06*smoothstep(0.,.25,x)+.42*x2+.88*x2*x2*x)*smoothstep(p.w,p.w*.82,d)/(d2*.72+1.4); }
#endif
#ifdef LM
uniform highp sampler2DArray uLm; varying vec2 vL;
vec3 lmE(out float sk){ vec4 a=texture(uLm,vec3(vL,0.)), b=texture(uLm,vec3(vL,1.)); a*=a; b*=b; sk=a.z; return uLc[0]*a.x+uLc[1]*a.y+uLc[2]*a.z+uLc[3]*a.w+uLc[4]*b.x+uLc[5]*b.y+uLc[6]*b.z+uLc[7]*b.w+uFil; }
#endif
#ifdef RODS
/* by moonlight there are no colours: what only the moon and the sky shine on is seen with the rods of the eye, and they know light from dark and like blue best. Under a lamp everything has its own again */
vec3 rods(vec3 a){ return mix(a,vec3(dot(a,vec3(.16,.56,.28)))*vec3(.84,1.,1.16),.84); }
#else
#define rods(a) (a)
#endif
#ifdef LEAFY
/* sun inside a plant: look a little further toward the light at each sample; the sooner it clears, the less leaf is in the way */
#ifndef DEEP
#define DEEP .95
#endif
float csmLeaf(vec3 p){ if(uShOn<.5) return 1.; float z=ign(); int i=csI(p,1.+.16*z); if(i>3) return .72; float tx=uCsmTex[i], a=z*6.2831853, r=(i==0?5.:i==1?3.:1.8)/2048., s=0.; vec2 e=vec2(cos(a),sin(a));
  for(int k=0;k<10;k++){ float t=(float(k)+z)/10.; vec3 c=(uCsm[i]*vec4(p+uSunDir*(tx*1.4+.015+DEEP*t*t),1.)).xyz; s+=c.z>=1.||c.z<=0.?1.:shAt(c,float(i),e*sqrt(fract(t*3.7)),r); e=vec2(e.x*-.737369-e.y*.675490,e.x*.675490+e.y*-.737369); } return s*.1; }
vec3 shade(Surf s,vec3 P,vec3 gn){
#ifdef LAMPS
  gGn=gn;
#endif
  vec3 V=normalize(cameraPosition-P); float nl=dot(s.n,uSunDir), sh=csmLeaf(P), nv=clamp(abs(dot(s.n,V)),.05,1.), a=max(s.rough*s.rough,.01), th=s.trans; vec3 thru=s.alb*vec3(1.22,1.30,.46)+vec3(.010,.013,.002)*th, f0=vec3(.04);
  float wrap=clamp((nl+.30)/1.30,0.,1.), back=clamp((.35-nl)/1.35,0.,1.), glow=pow(max(dot(-V,uSunDir),0.),4.);
  vec3 c=s.em+uSunCol*sh*rods(s.alb*wrap*wrap*1.05+thru*th*(back*.62+glow*1.15))/PI; if(nl>0.) c+=uSunCol*sh*nl*brdf(f0,a,s.n,V,uSunDir,nl,nv)*.55*s.spec*2.*smoothstep(.35,.9,s.ao);
  for(int i=0;i<8;i++){ vec4 p=uPL[i*2]; if(p.w<=0.) continue; vec3 L=p.xyz-P; float d2=dot(L,L), w=d2/(p.w*p.w); if(w>=1.) continue; w=1.-w*w; float l=dot(s.n,L)/sqrt(d2+1e-4); c+=uPL[i*2+1].rgb*(w*w/(d2+.35))*(s.alb*clamp((l+.3)/1.3,0.,1.)+thru*th*clamp(.4-l,0.,1.)*.5)/PI; }
#ifdef LAMPS
  c+=lamps(s,P,V,s.alb/PI,f0,a,nv,.5)*(1.-uSeas.w);
#endif
  vec3 sky=irr(s.n)*rods(s.alb)+irr(-s.n)*rods(thru)*th*.55+(irr(vec3(0.,1.,0.))+irr(vec3(0.,-1.,0.)))*.5*rods(s.alb)*.35; float so=clamp(pow(nv+s.ao,exp2(-12.*a-1.))-1.+s.ao,0.,1.);
#ifdef TORCH
  for(int i=0;i<4;i++){ vec3 L; float w=torch(i,P,L); if(w<=0.) continue; float l=dot(s.n,L); c+=uToc[i]*w*(s.alb*clamp((l+.3)/1.3,0.,1.)+thru*th*clamp(.4-l,0.,1.)*.5)/PI; }
#endif
#if !defined(GI) || GI == 3
  if(uGIo.w>2.5){ vec4 gi=giV(P,s.n); sky=mix(sky,gi.rgb*s.alb+giV(P,-s.n).rgb*thru*th*.55,gi.a); so*=mix(1.,clamp(gvS/uSkO,.03,1.),gi.a); }
#endif
#if !defined(GI) || GI == 2
  if(uGIo.w>1.5&&uGIo.w<2.5){ vec4 gi=giC(P,vec3(0.,1.,0.)); if(gi.a>0.) so*=0.<gi.a?mix(1.,clamp(dot(gi.rgb,vec3(.4))/max(dot(irr(vec3(0.,1.,0.)),vec3(.4)),.02),.05,1.),gi.a):1.; sky*=gi.a>0.?mix(1.,clamp(dot(gi.rgb,vec3(.4))/max(dot(irr(vec3(0.,1.,0.)),vec3(.4)),.02),.25,1.15),gi.a):1.; }
#endif
  return c+(sky*s.ao/PI*1.18+envAt(reflect(-V,s.n),s.rough)*envBRDF(f0,s.rough,nv)*so*.55*min(s.spec*2.5,1.))*uSkyK; }
#else
#ifdef CITY
/* what a pane in a street mirrors below the roofs: the other side of the street. R: which way, e: the sky there */
vec3 street(vec3 P,vec3 R,vec3 e,float ro){ float h=max(length(R.xz),.05), D=15.+9.*n3(vec3(P.xz*.02,3.)); vec2 q=R.xz/h; vec3 p=P+vec3(q.x*D,R.y/h*D,q.y*D); float al=dot(p.xz,vec2(-q.y,q.x))+dot(P.xz,vec2(.7,.3)), lot=floor(al/13.), top=P.y*.25+15.+24.*h3(vec3(lot,2.,7.)), sm=.010+ro*.55, grn=smoothstep(5.,12.,dot(p.xz-vec2(69.,9.),vec2(-.782,-.624))); if(grn>.5){ /* across the street are the trees of the Common */ float t=al*.115+P.x*.03, n1=n3(vec3(al*.8,p.y*.8,7.)), n2=n3(vec3(al*2.9,p.y*2.9,4.)), n4=n3(vec3(al*8.5,p.y*8.5,1.)), tp_=P.y*.25+8.+5.*n3(vec3(t,1.,2.))+2.2*n3(vec3(t*4.1,p.y*.5,5.))+1.6*(n2-.5), g_=smoothstep(sm*D*.3+.25,-sm*D*.3-.25,p.y-tp_); vec3 lf=mix(vec3(.40,.165,.035),vec3(.42,.285,.05),n3(vec3(t*1.7,3.,1.))); lf=mix(lf,vec3(.13,.14,.045),smoothstep(.5,.85,n3(vec3(t*1.1,9.,4.))))*(.22+.62*n1+.55*n2+.35*n4); lf=mix(lf*.35,lf,smoothstep(1.5,5.,p.y-P.y*.8)); return mix(e,lf*(irr(vec3(-q.x,.3,-q.y))*1.1)/PI,g_*(1.-.42*smoothstep(.50,.72,n1*.35+n2*.40+n4*.25))); } float u=smoothstep(sm*D*.4,-sm*D*.4,p.y-top); if(u<=0.) return e; vec2 w=vec2(fract(al/3.1),fract(p.y/3.6)); vec2 b=smoothstep(vec2(sm),vec2(-sm),abs(w-.5)-vec2(.22,.26)); vec3 c=mix(vec3(.30,.145,.095),vec3(.47,.44,.38),step(.45,h3(vec3(lot,5.,1.))))*(.8+.4*h3(vec3(lot,9.,1.))); c=mix(c,vec3(.035,.042,.05),b.x*b.y*.9); float sl=max(dot(uSunDir,vec3(-q.x,0.,-q.y)),0.)*smoothstep(-2.,9.,p.y-top*.45); return mix(e,(c*(irr(vec3(-q.x,0.,-q.y))*.75+irr(vec3(0.,1.,0.))*.18)+c*uSunCol*sl/max(uSkyK,.05)*.8)/PI*.8,u); }
#endif
vec3 shade(Surf s,vec3 P,vec3 gn){
#ifdef LAMPS
  gGn=gn;
#endif
  vec3 V=normalize(cameraPosition-P); float nv=clamp(dot(s.n,V),.03,1.), a=max(s.rough*s.rough,.003); vec3 f0=mix(vec3(.08*s.spec),s.alb,s.metal), dif=s.alb*(1.-s.metal)/PI;
  float nl=dot(s.n,uSunDir), sh=1.; vec3 c=s.em;
#ifdef LAMPS
  float ft=gn.y>.7?foot(P):0.; s.ao*=1.-.8*ft;
#endif
  if(nl>0.||s.trans>0.) sh=csm(P,gn)*gSun;
  if(nl>0.) c+=uSunCol*sh*nl*(rods(dif)+brdf(f0,a,s.n,V,uSunDir,nl,nv));
  if(s.trans>0.) c+=uSunCol*sh*dif*s.trans*(.35*max(0.,.5-nl*.5)+1.7*pow(max(dot(-V,uSunDir),0.),5.));
  for(int i=0;i<8;i++){ vec4 p=uPL[i*2]; if(p.w<=0.) continue; vec3 L=p.xyz-P; float d2=dot(L,L), w=d2/(p.w*p.w); if(w>=1.) continue; w=1.-w*w; float l=dot(s.n,L)/sqrt(d2+1e-4); if(l>0.){ L/=sqrt(d2+1e-4); c+=uPL[i*2+1].rgb*(w*w/(d2+.35))*l*(dif+brdf(f0,max(a,.05),s.n,V,L,l,nv)); } }
#ifdef TORCH
  for(int i=0;i<4;i++){ vec3 L; float w=torch(i,P,L); if(w<=0.) continue; float l=dot(s.n,L); if(l>0.) c+=uToc[i]*w*l*(dif+brdf(f0,max(a,.03),s.n,V,L,l,nv)); }
  if(uTob.w>0.){ vec3 L=uTob.xyz-P; float d2=dot(L,L); c+=uToc[0]*uTob.w*dif*(.42+.58*dot(s.n,L)/sqrt(d2+1e-3))/(d2+.55); }
#endif
#ifdef LAMPS
  c+=lamps(s,P,V,dif,f0,a,nv,.06)*(1.-.86*ft)*(1.-uSeas.w);
#if defined(LSH) && !defined(LEAN)
  c+=bnc(P,s.n)*(dif+f0*.25)*s.ao;
#endif
#ifdef DESK
  c+=desk(s,P,gn,V,dif,f0,a,nv);
#endif
#endif
  vec3 R=reflect(-V,s.n); R.y=mix(R.y,abs(R.y),step(.5,s.wet)); float so=clamp(pow(nv+s.ao,exp2(-12.*a-1.))-1.+s.ao,0.,1.); vec3 er=envAt(normalize(R),s.rough);
#ifdef CITY
 if(gRef>0.){ vec3 r_=normalize(R); er=mix(er,street(P,r_,er,s.rough),gRef); /* (and in a street full of dust a pane does not mirror a blue sky) */ er=mix(er,fogCol(r_),gRef*fogAmt(P,P+r_*80.)); }
#endif
#ifdef SSR
  if(s.wet>.12&&s.rough<.5){ vec4 r=ssr(P+s.n*.03,normalize(R),s.rough); er=mix(er,r.rgb/max(uSkyK*1.25,.01),r.a*smoothstep(.5,.25,s.rough)); }
#endif
  vec3 am=irr(s.n); vec4 gi=giE(P,s.n); float out_=1.;
#if !defined(GI) || GI == 3
  if(uGIo.w>2.5){
#ifdef GONE
   float op_=gone_(P+gn*.4).g; gi.a*=1.-op_;
#endif
#ifdef LM
#ifdef RUIN
   if(rFa_>0.) am=mix(am,gi.rgb,gi.a); else /* (what has fallen does not lie where its light was worked out) */
#endif
   { float sk_, k_=1.; am=lmE(sk_); if(gLw>0.){ vec3 d_=normalize(gLd+gn*gLw*.35); k_=clamp((dot(s.n,d_)+.22)/(max(dot(gn,d_),0.)+.22),.25,1.9); k_=mix(1.,k_,.85*clamp(gLw*max(dot(gn,d_),0.)/(dot(am,vec3(.3,.5,.2))+1e-4),0.,1.)); } am*=k_;
#ifdef GONE
    am+=irr(s.n)*op_;
#endif
   }
#else
   am=mix(am,gi.rgb,gi.a);
#endif
   vec4 g_=giV(P,normalize(R));
#ifdef GONE
   g_.a*=1.-op_;
#endif
   out_=g_.a; er=er*mix(1.,clamp(gvS/uSkO,0.,1.),g_.a)+gvN*.33*g_.a;
  }
#endif
#if !defined(GI) || GI == 2
  if(gi.a>0.&&uGIo.w>1.5&&uGIo.w<2.5){ float k=clamp(dot(gi.rgb,vec3(.4))/max(dot(am,vec3(.4)),.02),.03,1.15); am=mix(am,gi.rgb,gi.a);
#ifdef FILL
 am*=1.+1.2*(1.-smoothstep(.08,.60,dot(gi.rgb,vec3(.4))/max(dot(irr(vec3(0.,1.,0.)),vec3(.4)),.02)))*gi.a;
#endif
#ifdef CITY
 k=mix(1.,k,smoothstep(.10,.35,s.rough));
#endif
 er=mix(er,mix(er*k,giE(P,normalize(R)).rgb*.33,smoothstep(.16,.5,s.rough)),gi.a); }
#endif
#if !defined(GI) || GI == 1 || defined(DOCK)
  if(gi.a>0.&&uGIo.w<1.5){ float k=clamp(dot(gi.rgb,vec3(.4))/max(dot(am,vec3(.4)),.02),.015,1.); am=mix(am,gi.rgb,gi.a); vec3 rg=giE(P,normalize(R)).rgb*.36;
#ifdef DESK
 { float y_=dot(er,vec3(.30,.55,.15)); er=mix(er,mix(vec3(y_),er,.18)*mix(vec3(1.),gi.rgb/max(dot(gi.rgb,vec3(.33)),.002),.55),gi.a); }   /* in a room at dusk what shines back is the room, not the sky */
#endif
 er=mix(er,mix(er*k*.5,rg,smoothstep(.10,.38,s.rough)),gi.a); }
#endif
#ifdef TORCH
  dif=mix(rods(dif),dif,out_);
#endif
  /* matt paint that lies flat does not shine blue: what comes back off it is the whole of the sky, with the pale rim of it, and no eye sees that as a colour */ er=mix(er,vec3(dot(er,vec3(.30,.56,.14))),.40*smoothstep(.20,.58,s.rough)*smoothstep(-.1,.5,R.y));
  c+=(am*dif*s.ao+er*envBRDF(f0,s.rough,nv)*so*1.25)*uSkyK; return c; }
#endif
#ifdef ASH
uniform highp sampler2DShadow uFlT; uniform mat4 uFlM; uniform vec4 uFlD, uFlQ[2], uFlA;
/* everything the flash could see is burnt: paint and wood go brown, stone and tar go pale. What stood in front of it keeps its shadow there, long after it has gone itself */
void seared(inout Surf s,vec3 P,vec3 N){
#if !defined(NOFL) && !defined(LEAFY)
 if(uFlD.w<=0.||uVm>.5) return; float l=dot(N,uFlD.xyz); if(l<=.01) return; vec3 q=(uFlM*vec4(P+N*.05+uFlD.xyz*.08,1.)).xyz; float sh=1.; if(q.x>.001&&q.x<.999&&q.y>.001&&q.y<.999&&q.z<1.){ vec2 e=.6*uFlA.zw, a=vec2(q.x,q.y*uFlA.x);
  for(int i=0;i<2;i++){ vec2 u=q.xy*uFlQ[i].xy+uFlQ[i].zw; if(uFlQ[i].x>0.&&min(u.x,u.y)>.004&&max(u.x,u.y)<.996){ a=vec2((u.x+float(i))*.5,uFlA.x+u.y*uFlA.y); q.z=(uFlM*vec4(P+N*.02+uFlD.xyz*.03,1.)).z; e*=1.6; break; } }
  sh=.25*(texture(uFlT,vec3(a+e,q.z))+texture(uFlT,vec3(a-e,q.z))+texture(uFlT,vec3(a+vec2(e.x,-e.y),q.z))+texture(uFlT,vec3(a+vec2(-e.x,e.y),q.z))); }
 float k=uFlD.w*sh*smoothstep(0.,.22,l); if(k<=.004) return; float n=fb3(P*vec3(1.3,.5,1.3)+3.), L=dot(s.alb,vec3(.30,.55,.15)), pale=smoothstep(.17,.33,L), g=dot(s.alb,vec3(.34));
 vec3 ch=mix(vec3(.105,.070,.046),vec3(.040,.030,.023),smoothstep(.38,.66,n+.10*vnoise(P.zy*vec2(7.,1.3))))*(.55+1.1*L), bl=mix(s.alb,vec3(g*1.04,g,g*.94),.55)*(1.9+.9*n)+vec3(.108,.098,.085)*(.6+.8*n);
 s.alb=mix(s.alb,mix(bl,ch,pale),k*(.82+.18*n)); s.rough=mix(s.rough,.94,k*pale); s.spec*=1.-.6*k*pale;
#endif
}
/* what comes down afterwards lies on everything that faces up, thickest where nobody has walked */
/** charred bits lying about: one to a cell, most cells empty */
float bits(vec2 p){ vec2 i=floor(p), f=fract(p)-.5; float h=hash12(i+.7); if(h>.38) return 0.; float a=h*97., c=cos(a), k=sin(a); vec2 q=mat2(c,k,-k,c)*(f-(hash22(i+3.)-.5)*.5); q.x*=1.3+2.2*fract(h*91.); return smoothstep(.17,.12,(length(q)+(vnoise(p*7.)-.5)*.20)*(1.+1.3*fract(h*57.))); }
void ashen(inout Surf s,vec3 P,vec3 N){ if(uAsh<=0.||uVm>.5) return; float up=smoothstep(.25,.85,max(N.y,s.n.y)), n=vnoise(P.xz*.5)*.45+vnoise(P.xz*2.3)*.35+vnoise(P.xz*9.)*.20, k=up*smoothstep(1.-uAsh*1.12,1.5-uAsh*.72,n+.31); float dr=vnoise(P.xz*.13+7.)*.6+vnoise(P.xz*1.1)*.4, sp=smoothstep(.74,.88,vnoise(P.xz*17.+3.)*.7+vnoise(P.xz*43.)*.3)*(.18+.5*smoothstep(.45,.75,dr)), nr=1.-smoothstep(4.,11.,length(P-cameraPosition)), gr=1.; if(nr>0.&&up>0.){ vec2 w=P.xz+vnoise(P.xz*3.)*.03; sp=mix(sp,max(bits(w*9.),bits(w*23.+4.)*.8)*smoothstep(.30,.62,dr+n*.3),nr); gr=1.+nr*((vnoise(P.xz*149.)-.5)*.46+(vnoise(P.xz*67.+9.)-.5)*.12); s.n.xz+=nr*k*(vec2(vnoise(P.xz*131.),vnoise(P.xz*131.+17.))-.5)*.20; } s.alb=mix(s.alb*(1.-.50*uAsh*up),mix(vec3(.105,.102,.100),vec3(.215,.210,.205),dr)*(.72+.56*mix(vnoise(P.xz*31.),vnoise(P.xz*6.3)*.8+.1,nr))*gr,k*.88); s.alb=mix(s.alb,vec3(.017,.016,.015),sp*up*uAsh*.85); s.rough=mix(s.rough,.96,k); s.metal*=1.-k; s.spec*=1.-.7*k; s.trans*=1.-k; s.alb*=1.-.22*uAsh*(1.-k); }
#endif
#ifdef SEAS
/* a year going by: snow on what faces up (x), what grows turning to straw (y) and coming back green (z). By day nobody sees that the lamps are on (w). k: whether this is the kind of thing that does */
void seas(inout Surf s,vec3 P,vec3 N,float k){ if(uVm>.5) return; s.em*=1.-.88*uSeas.w; if(k*(uSeas.y+uSeas.z)>0.){ float q_=(s.alb.g-s.alb.b)/max(s.alb.g,.001), w_=.42*smoothstep(.56,.72,q_), g=smoothstep(.36,.54,q_)*smoothstep(1.55+w_,1.32+w_,s.alb.r/max(s.alb.g,.001))*k, l=dot(s.alb,vec3(.34,.52,.14)); s.alb=mix(s.alb,vec3(1.36,1.04,.60)*l*(.86+.42*vnoise(P.xz*.6)),g*uSeas.y*.92); s.alb=mix(s.alb,vec3(.68,1.13,.33)*min(l,.13+l*.24)*(.85+.3*vnoise(P.xz*1.7)),g*uSeas.z*(1.-uSeas.y)); if(uBlue>0.){ float b_=smoothstep(.43,.56,vnoise(P.xz*.11+3.)*.62+vnoise(P.xz*.63)*.38)*step(.60,hash12(floor(P.xz*11.)+.5)); s.alb=mix(s.alb,vec3(.11,.14,.56)*(.7+.6*vnoise(P.xz*31.)),b_*g*uBlue*.92); } }
 if(uSeas.x>0.){ float in_=uGIo.w>0.?gin(P-uGIo.xyz+N*.06):0., up=smoothstep(.12,.72,max(N.y,s.n.y*.8)), n=vnoise(P.xz*.6)*.5+vnoise(P.xz*2.7)*.3+vnoise(P.xz*11.)*.2, q=up*smoothstep(1.02-uSeas.x*1.3,1.30-uSeas.x*1.05,n+.20)*(1.-in_); s.alb=mix(s.alb,vec3(.76,.80,.86)*(.94+.12*vnoise(P.xz*37.)),q); s.rough=mix(s.rough,.70,q); s.metal*=1.-q; s.spec=mix(s.spec,.35,q); s.trans*=1.-q*.85; s.em*=1.-q; s.ao=mix(s.ao,1.,q*.6); s.n=normalize(mix(s.n,N,q*.55)); } }
#endif
float soft_=0.;   /* how much of this is cloth: it goes dark in the rain, but it does not shine like a raincoat */
#ifdef WET
float low_=0.; /* how low the ground lies here: above nought the rain collects, below it runs off */
vec2 ripples(vec2 p){ vec2 r=vec2(0.); for(int k=0;k<2;k++){ vec2 q=p*(k==0?2.9:4.3)+float(k)*7.3, c=floor(q), f=fract(q)-.5; float h=hash12(c+float(k)*31.), t=fract(uTime*(.8+h*.5)+h*7.); vec2 d=f-(hash22(c)-.5)*.5; float l=length(d), w=sin((l-t*.5)*44.)*exp(-abs(l-t*.5)*20.)*(1.-t); r+=d/max(l,.01)*w; } return r; }
void soak(inout Surf s,vec3 P,vec3 N){ float e=smoothstep(-.45,-.05,P.y-textureLod(uRoof,(P.xz-uRoofP.xy)*uRoofP.z,0.).r)*uWet; if(uVm>.5) e*=.8; if(e<=0.) return; float up=clamp(N.y*.75+.42,0.,1.); e*=up; s.alb*=1.-.42*e*(1.-s.metal); s.rough=mix(s.rough,mix(s.rough*.30+.025,clamp(s.rough*.70,.46,.72),soft_),e); s.spec=mix(s.spec,mix(.6,.36,soft_),e); if(N.y>.75&&uVm<.5){ float d=length(P-cameraPosition), n=vnoise(P.xz*.35)*.6+vnoise(P.xz*1.7)*.4, pud=smoothstep(.48,.62,n+low_)*e; s.rough=mix(s.rough,.05,pud); s.n=normalize(mix(s.n,N,pud*.9)); s.n.xz+=ripples(P.xz)*e*(.10+.22*pud)*(1.-smoothstep(8.,26.,d)); s.wet=max(s.wet,.35+.6*pud*e); } }
#endif
float mg_=0.;   /* which way the grain runs, where a thing knows it: 0 up, .5 along x, 1 along z */
#ifdef MIC
/* The last centimetre of a surface, for when your face is against it: sand and air holes, scratches, chips, grain (tools/grain.py), once as big as it is and once three times as big.
   p: where on the thing, in metres. q: which grain, how deep, how much in colour, how many tiles to the metre (below nought: lying down) */
uniform mediump sampler2DArray uMic;
void micro(inout Surf s,vec3 p,vec3 P,vec4 q){ vec3 a=dFdx(p),b=dFdy(p),A=dFdx(P),B=dFdy(P),f=abs(cross(a,b)); float d=length(P-cameraPosition); if(d>14.||uVm>.5) return; vec2 u,x,y; bool sw=abs(mg_-.5)<.2; if(f.y>max(f.x,f.z)){ u=p.xz; x=a.xz; y=b.xz; } else if(f.x>f.z){ u=p.zy; x=a.zy; y=b.zy; sw=mg_>.8; } else { u=p.xy; x=a.xy; y=b.xy; }
 if(sw||q.w<0.){ u=u.yx; x=x.yx; y=y.yx; q.w=abs(q.w); } vec2 U=u*q.w,X=x*q.w,Y=y*q.w; float k1=1.-smoothstep(1.6,6.,d), k2=1.-smoothstep(5.,14.,d), o=.55+.75*n3(p*1.9+3.); vec4 h=(textureGrad(uMic,vec3(U,q.x),X,Y)-.5)*k1;
#if MIC > 1
 mat2 R=q.x==2.?mat2(.2832,0.,0.,.2832):mat2(.2292,.2106,-.2106,.2292); vec4 g=(textureGrad(uMic,vec3(R*U+.37,q.x),R*X,R*Y)-.5)*k2; g.xy=g.xy*R*(q.x<.5?1.8:.9); h=h*o+g*vec4(1.,1.,.75,.8)*(1.5-o);
#endif
 vec3 t1=cross(B,s.n),t2=cross(s.n,A),t=t1*x.x+t2*y.x,v=t1*x.y+t2*y.y; float iv=inversesqrt(max(max(dot(t,t),dot(v,v)),1e-24)); s.n=normalize(s.n-(t*h.x+v*h.y)*iv*q.y*2.); s.alb*=max(1.+h.z*1.2*q.z,.12); s.rough=clamp(s.rough+h.w*q.z,.04,1.); }
#endif
vec3 nrmap(vec2 xy,vec3 N,vec3 P,vec2 uv,float k){ vec3 dp1=dFdx(P),dp2=dFdy(P); vec2 du1=dFdx(uv),du2=dFdy(uv); vec3 p2=cross(dp2,N),p1=cross(N,dp1); vec3 t=p2*du1.x+p1*du2.x,b=p2*du1.y+p1*du2.y; float iv=inversesqrt(max(max(dot(t,t),dot(b,b)),1e-20)); vec3 m=vec3(xy*2.-1.,0.); m.xy*=k; m.z=sqrt(max(0.05,1.-dot(m.xy,m.xy))); return normalize(t*iv*m.x-b*iv*m.y+N*m.z); }
`;
/* mk: o = { uniforms, vpars, vmod (edits p, n in object space), world (replaces the object->world step: sets w, wn), fpars, surf (fills Surf s), alpha (expression, cut at .5), cover ([how much, expression]: what is finer than a pixel is not cut out but let through in part), side, ssr, defines, blend, raw (fragment main) } */
export const casters = [], mats = [];
/** what a surface is made of, for micro(): which grain, how deep, how strong in colour, tiles to the metre */
export const MICS = { stone: [0, .75, 1, 3.1], brick: [0, 1, 1.2, 3.8], plaster: [0, .45, .55, 2.4], rock: [0, 1.1, 1.3, 1.7], metal: [1, .55, 1, 2.6], coat: [1, .42, .75, 2.2], wood: [2, .7, 1, 2.8], board: [2, .7, 1, -2.8], brush: [2, .34, .30, 3.4], grit: [3, .9, 1, 4.6] };
/* a building that comes apart (ruin.js): which piece of it a corner belongs to moves it, and how much is gone at this spot decides whether it is still there. Boards break off course by course, bricks brick by brick */
const RUINV = `
#ifdef RUIN
attribute vec2 aK; uniform highp sampler2D tK; varying vec3 vR,vRn; varying vec2 vB;
#ifdef CRUMP
uniform highp sampler3D tF; uniform vec3 uF0,uF1; uniform float uCr;
#endif
#endif`, RUINM = `
#ifdef RUIN
#ifdef CRUMP
 { float f_=uCr*smoothstep(.05,.80,texture(tF,(position.xzy-uF0)*uF1).r); if(f_>.001){ /* sheet metal does not rumple like cloth: it stays flat as far as it can and folds sharply in between. Waves with corners instead of round ones, a fold every arm's length, and small ones between them */ vec3 t_=vec3(dot(position,vec3(.90,.32,.64)),dot(position,vec3(-.43,1.05,.49)),dot(position,vec3(.57,-.40,.88)))+vec3(.31,.74,.12), u_=vec3(dot(position,vec3(3.1,1.7,-2.3)),dot(position,vec3(-1.9,3.3,2.2)),dot(position,vec3(2.4,-2.7,2.9))), c_=abs(fract(t_)-.5)*2.-.5, d_=abs(fract(u_)-.5)*2.-.5; w.xyz+=mat3(modelMatrix)*((c_*.36+d_*.05+vec3(0.,-.04,0.)-normalize(vec3(position.x,(position.y-.7)*1.5,position.z*.35)+1e-4)*.13)*f_); } }
#endif
 { int k_=int(aK.x+.5); vec4 q_=texelFetch(tK,ivec2(0,k_),0), d_=texelFetch(tK,ivec2(1,k_),0), c_=texelFetch(tK,ivec2(2,k_),0); vec3 e_=w.xyz-c_.xyz; w.xyz=c_.xyz+d_.xyz+e_+2.*cross(q_.xyz,cross(q_.xyz,e_)+q_.w*e_); wn=wn+2.*cross(q_.xyz,cross(q_.xyz,wn)+q_.w*wn); if(d_.w<.5) w.xyz=vec3(0.,-9999.,0.);
#ifdef PAINTED
 vP.y*=1.-c_.w;
#endif
 vR=position; vRn=normal; vB=vec2(aK.y,d_.w-1.); }
#endif`, RUINF = `
#ifdef RUIN
uniform highp sampler3D tF; uniform vec3 uF0,uF1,uRaw; uniform vec4 uFt,uFq; varying vec3 vR,vRn; varying vec2 vB; float rE_,rS_,rL_,rF_,rD_;
/* what is under the skin of a house where it has come off. uFq.w: 1 the boards it was nailed to, 2 lath and what is left of the plaster, 3 clay, 4 boards with torn felt on them, 0 just itself */
vec3 under_(){ float k=uFq.w; vec3 p=vR, n=vRn; bool fl=abs(n.y)>.72; vec3 t=fl?vec3(1.,0.,0.):normalize(vec3(n.z,0.,-n.x)+vec3(1e-4,0.,0.)); vec2 q=vec2(dot(p,t),fl?p.z:p.y); if(k<.5) return uRaw*(.70+.55*n3(p*17.)); if(k>2.5&&k<3.5) return uRaw*(.50+.85*fb3(p*5.5))*(.78+.44*n3(p*46.));
 if(k>1.5&&k<2.5){ float l=fract(q.y/.044), x=n3(vec3(q.x*4.,floor(q.y/.044),2.)); vec3 a=vec3(.40,.30,.185)*(.62+.6*n3(vec3(q.x*6.,q.y*150.,1.)))*(.8+.4*x), b=vec3(.43,.41,.375)*(.62+.6*n3(p*31.)); return mix(a,b,max(smoothstep(.70,.80,l),smoothstep(.55,.62,fb3(p*3.3)))); }
 float b=q.y/.165,i=floor(b),e=abs(fract(b)-.5),x=q.x+h3(vec3(i,1.,5.))*3.1,g=fb3(vec3(x*1.7+i*7.3,q.y*36.,i)),h=n3(vec3(x*7.,q.y*140.,3.)); vec3 c=mix(vec3(.265,.180,.105),vec3(.52,.395,.25),smoothstep(.22,.78,g))*(.70+.5*h)*(.76+.44*h3(vec3(i,3.,floor(x/2.7)))); c=mix(c,vec3(.70,.54,.335)*(.55+.75*h),rD_*.75); c*=1.-.80*smoothstep(.458,.492,e); c*=1.-.7*smoothstep(.492,.4985,abs(fract(x/2.7)-.5)); c*=1.-.8*smoothstep(.0070,.0032,length(vec2((fract(x/.406)-.5)*.406,(e-.30)*.165)));
 return k>3.5?mix(c,vec3(.042,.041,.040)*(.6+.8*n3(p*23.)),smoothstep(.40,.47,fb3(p*vec3(1.6,2.6,1.6)))*(1.-rD_)):c; }
#ifdef CRUMP
uniform float uCr;
#endif
void cut_(){ rFa_=vB.y; vec4 f=texture(tF,(vR.xzy-uF0)*uF1); float n=n3(vR*vec3(7.,9.,7.)),m; if(uFq.x>0.){ float r=floor(vR.y/uFq.x),u=(vR.x+vR.z)*uFq.y,z=floor((vR.x-vR.z)*.35); m=uFq.z>.5?h3(vec3(floor(u+.5*mod(r,2.)),r,z)*7.13+3.):n3(vec3(u,r*5.3+1.7,z)); m=m*.8+n*.2; } else { /* cubes that stand askew, large ones and small ones: whatever is cut through them has corners */ vec3 v_=vR*uFq.y*1.7,q=mat3(.80,.42,-.43,-.53,.83,-.17,.29,.36,.89)*v_+n*.22,q2=mat3(.36,-.86,.36,.48,.50,.72,-.80,-.09,.59)*v_*1.9+n*.2; m=h3(floor(q)+11.)*.42+h3(floor(q2)+3.7)*.33+n*.25; }
 m-=.5; if(m<0.) m*=.5; /* (a hole has bits out of its edge; what stands on by itself in the middle of it hangs in the air) */ float d=f.r+m*uFt.y; if(vB.y>0.) d=max(d,vB.x*(.40+vB.y*.5)+m*.55); if(d>uFt.x) discard; rD_=smoothstep(uFt.x-.045,uFt.x-.004,d); rE_=max(smoothstep(uFt.x-.085,uFt.x-.02,d)*clamp(max(f.r,vB.y>0.?vB.x:0.)*50.,0.,1.),smoothstep(.10,.34,f.r)*step(.60+.25*(1.-smoothstep(.12,.42,f.r)),n3(vR*vec3(11.,37.,11.)))*uFt.w); rS_=f.b; rF_=f.r; rL_=uFt.z>.5&&vB.y<=0.?texture(tF,((vR+vRn*.32).xzy-uF0)*uF1).g:1.; }
#endif`, RUINC = '\n#ifdef RUIN\ncut_();\n#ifndef DEPTH\n /* a wall between him and what he drives gets out of the way, as leaves do */ if(uLfT.w>0.){ vec3 q_=uLfT.xyz-uCam,e_=vW-uCam; float t_=dot(e_,q_)/dot(q_,q_); if(t_<.97&&max(smoothstep(.74,.96,t_),smoothstep(.40,.95,length(e_-q_*clamp(t_,0.,1.))/uLfT.w))<ign()*.98+.01) discard; }\n#endif\n#endif\n', RUINS = '\n#ifdef RUIN\n#ifdef CRUMP\n { vec3 g_=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(g_,cameraPosition-vW)<0.) g_=-g_; s.n=normalize(mix(s.n,g_,smoothstep(.04,.30,rF_)*.85*uCr)); rE_=max(rE_,smoothstep(.10,.34,rF_)*smoothstep(.50,.60,fb3(vR*8.))*.8*uCr); if(!gl_FrontFacing&&uFt.z<.5){ s.alb=mix(vec3(.085,.080,.074),vec3(.150,.098,.064),smoothstep(.40,.62,fb3(vR*3.1)))*(.6+.7*n3(vR*23.)); s.metal=0.; s.rough=.9; s.spec=.3; } }\n#endif\n if(vB.y>0.){ /* it has lain in its own dust */ float gr=fb3(vR*2.1+7.); s.alb=mix(s.alb,s.alb*vec3(.50,.455,.40)+vec3(.030,.027,.023),smoothstep(.36,.68,gr)*.75*min(1.,vB.y*2.)); } if(rE_>.004) s.alb=mix(s.alb,under_(),rE_*.94); s.alb*=1.-.93*rS_; s.em*=1.-rS_; s.rough=mix(s.rough,.93,max(rE_,rS_)); s.spec*=1.-.6*max(rE_,rS_); s.ao*=.10+.90*rL_; s.em+=s.alb*uSunCol*(.045*rL_*uFt.z);\n#endif\n';
/** Every wall that has gone is two rows: where it began and which way it ran; how long it was, how deep behind it, how high the pavement was, and for how many seconds it has been gone. What hung on it, or stuck out over the street, falls */
const FELL = `\nuniform vec4 uFz[32]; uniform int uFn; vec3 fell(vec3 w){ for(int i=0;i<uFn;i++){ vec4 a=uFz[i*2], b=uFz[i*2+1]; if(b.w<0.) continue; vec2 d=w.xz-a.xy; float u=dot(d,a.zw), s=dot(d,vec2(-a.w,a.z)); if(u>-.4&&u<b.x+.4&&s>-b.y&&s<2.4&&w.y>b.z+2.) w.y-=min(3.6*b.w*b.w,w.y-b.z+.7); } return w; }`;
const hangs = o => Q.fell === true && !o.nofell && !o.defines?.LEAFY, goes = o => Q.fell === 2 && !o.nofell && !o.raw && !o.defines?.LEAFY;
const DEEPV = [0, 1, 2].map(f => `${COMMON}
#ifdef CHUNK
attribute float aK; uniform highp sampler2D tK;
#endif${RUINV}${f === 1 ? FELL : f ? '\nvarying vec3 vW;' : ''}\nvoid main(){ vec4 w; vec3 wn=vec3(0.); mat4 M=modelMatrix;
#ifdef USE_INSTANCING
 M=modelMatrix*instanceMatrix;
#endif
 w=M*vec4(position,1.); w.w=1.;
#ifdef CHUNK
 { int k_=int(aK+.5); vec4 q_=texelFetch(tK,ivec2(0,k_),0), d_=texelFetch(tK,ivec2(1,k_),0), c_=texelFetch(tK,ivec2(2,k_),0); vec3 e_=w.xyz-c_.xyz; w.xyz=c_.xyz+d_.xyz+e_+2.*cross(q_.xyz,cross(q_.xyz,e_)+q_.w*e_); if(d_.w<.5) w.xyz=vec3(0.,-9999.,0.); }
#endif${RUINM}${f === 1 ? '\n if(uFn>0) w.xyz=fell(w.xyz);' : f ? '\n vW=w.xyz;' : ''}
 gl_Position=projectionMatrix*viewMatrix*w; }`), DEEPF = `${COMMON}${RUINF}\nvoid main(){ ${RUINC} gl_FragColor=vec4(1.); }`, DEEPG = `${COMMON}${RUINF}\nvarying vec3 vW; void main(){ ${RUINC}if(gone_(vW).r>.5) discard; gl_FragColor=vec4(1.); }`;
/** what is a surface's own stands between marks in its program (a text that has marks in it already keeps those) */
const mark_ = (t, a, b) => { t = t || ''; return t.includes(`/*${a}*/`) ? t : `/*${a}*/${t}/*${b}*/` };
/** the things a piece of program declares, each by itself: [name, text]. null: too much for this */
function units(t) {
  t = t.replace(/\/\*[\s\S]*?\*\//g, ' ').replace(/\/\/[^\n]*/g, ''); const out = []; let i = 0; const n = t.length; for (; ;) {
    while (i < n && /[\s;]/.test(t[i])) i++; if (i >= n) return out; if (t[i] === '#') { const e = t.indexOf('\n', i), l = t.slice(i, e < 0 ? n : e), m = l.match(/^#define\s+(\w+)/); if (!m) return null; out.push(['#' + m[1], '\n' + l + '\n']); i = e < 0 ? n : e; continue }
    let j = i, d = 0, body = false; for (; j < n; j++) { const c = t[j]; if (c === '{') { if (!d && /\)\s*$/.test(t.slice(i, j))) body = true; d++ } else if (c === '}') { d--; if (!d && body) { j++; break } } else if (c === ';' && !d) { j++; break } } const q = t.slice(i, j).trim(); i = j; if (body) { const m = q.match(/^[\w\s]*?(\w+)\s*\(([^)]*)\)/); if (!m) return null; out.push([m[1] + '(' + m[2].split(',').map(p => p.trim().replace(/\s+\w+(\[\d*\])?$/, '')).join() + ')', q + '\n']); continue }
    const v = q.match(/^(uniform|varying)\s+((?:highp |mediump |lowp )?\w+)\s+([\w\s,]+);$/); if (v) { for (const k of v[3].split(',')) out.push([k.trim(), `${v[1]} ${v[2]} ${k.trim()}; `]); continue } const w = q.match(/^[^=;]*?(\w+)\s*(?:\[[^\]]*\])?\s*(?:=|;|,)/); let e = q, e0; do { e0 = e; e = e.replace(/\([^()]*\)/g, '') } while (e !== e0); if (!w || /^struct/.test(q) || /,/.test(e)) return null; out.push([w[1], q + '\n'])
  }
}
/** the variables a piece of program makes: the ones on its outermost level, and all of them */
function vars(t) {
  t = t.replace(/\/\*[\s\S]*?\*\//g, ' ').replace(/^\s*#.*$/gm, ''); const top = new Set(), all = new Set([...t.matchAll(/\bfor\s*\(\s*\w+\s+(\w+)/g)].map(m => m[1])); let d = 0, p = 0, s = '';
  for (const c of t + ';') { if (c === '(' || c === '[') p++; else if (c === ')' || c === ']') p--; if (p || !/[;{}]/.test(c)) { s += c; continue } const m = s.match(/^\s*(?:const\s+)?(?:(?:high|medium|low)p\s+)?(?:float|u?int|bool|[biu]?vec[234]|mat[234](?:x[234])?|Surf)\s+([\s\S]*)$/); if (m) { let q = 0, w = ''; for (const c of m[1] + ',') { if (/[([]/.test(c)) q++; else if (/[)\]]/.test(c)) q--; if (c !== ',' || q) { w += c; continue } const n = w.match(/^\s*(\w+)/); if (n) { all.add(n[1]); if (!d) top.add(n[1]) } w = '' } } s = ''; if (c === '{') d++; else if (c === '}') d-- } return { top, all }
}
/** what comes after a surface's own text (tail) must not depend on a variable made in it: inside the switch that would be gone again, and something else of the same name may stand outside. Such a surface keeps a program to itself */
const leaks = (own, tail) => { const a = vars(own).top, b = vars(tail).all; return [...new Set([...tail.replace(/\/\*[\s\S]*?\*\//g, ' ').matchAll(/(?:^|[^\w.])([A-Za-z_]\w*)/g)].map(m => m[1]))].filter(n => a.has(n) && !b.has(n)) };
/** Surfaces that differ only in what they look like go into one program, which asks which of them it is (uMk). The light is most of every program, and like this the graphics chip has to learn it once for a dozen of them instead of a dozen times. Call it when they have just been made, before anything is made of them (pieces, ruins, copies) */
export function family(list, most = 12) {
  const sets = new Map(), ms = [...new Set(Array.isArray(list) ? list : Object.values(list))].filter(m => m?.isShaderMaterial && !m.userData.kin && /\/\*<\*\//.test(m.fragmentShader)); for (const m of ms) {
    const f = m.fragmentShader, [A, B, C, D] = ['/*(*/', '/*)*/', '/*<*/', '/*>*/'].map(k => f.indexOf(k)); if (A < 0 || !(A < B && B < C && C < D)) continue; const u = units(f.slice(A + 5, B)); if (!u) continue; const smp = u.filter(q => /^uniform .*sampler/.test(q[1])).map(q => q[0]).sort().join(), key = [f.slice(0, A), f.slice(B, C), f.slice(D), m.vertexShader, JSON.stringify(m.defines), m.side, m.transparent, m.blending, m.depthWrite, m.alphaToCoverage, smp].join('\n~\n'), own = f.slice(C + 5, D).trim(), lk = leaks(own, f.slice(D + 5)); if (lk.length) { if (__DEV__) (globalThis.LEAK ||= []).push(lk.join() + ': ' + own.slice(0, 70)); continue }
    let l = sets.get(key); if (!l) sets.set(key, l = []); let b = l.find(b => (b.own.length < most && b.size < 15000 || b.own.includes(own)) && u.every(([k, t]) => !b.u.has(k) || b.u.get(k) === t)); if (!b) l.push(b = { u: new Map(), own: [], ms: [], size: 0, cut: [f.slice(0, A), f.slice(B + 5, C), f.slice(D + 5)] }); for (const [k, t] of u) b.u.set(k, t); let i = b.own.indexOf(own); if (i < 0) { i = b.own.length; b.own.push(own); b.size += own.length } b.ms.push([m, i])
  }
  let was = 0, now = 0; for (const l of sets.values()) for (const b of l) { was += b.own.length; now++; if (b.own.length < 2) continue; const t = b.cut[0] + '/*(*/uniform int uMk; ' + [...b.u.values()].join('') + '/*)*/' + b.cut[1] + '/*<*/switch(uMk){' + b.own.map((q, i) => `\ncase ${i}: {\n${q}\n} break;`).join('') + '}/*>*/' + b.cut[2]; for (const [m, i] of b.ms) { m.fragmentShader = t; m.uniforms.uMk = { value: i }; m.userData.kin = true; delete m.userData.r_; delete m.userData.rx_ } } if (__DEV__) { (globalThis.KIN ||= []).push([was, now]); globalThis.KEYS = [...sets.entries()].map(([k, l]) => [k, l.map(b => [b.own.length, b.size, b.ms.length, b.own[0].slice(0, 60)])]) } return list
}
/** To be called once, when everything that is built beforehand stands (roots): all its surfaces, the ones that matter most first (rank), and then whatever was made out of them */
export function families(roots, rank = () => 0) {
  if (__DEV__ && /[?&]kin=0/.test(location.search)) { kids = null; return }
  const seen = new Map(); for (const r of roots) r.traverse(o => { for (const m of Array.isArray(o.material) ? o.material : o.material ? [o.material] : []) { let b = m; while (b.userData.from) b = b.userData.from; seen.set(b, Math.max(seen.get(b) || 0, rank(o) || 0)) } }); family([...seen].sort((a, b) => b[1] - a[1]).map(e => e[0]));
  for (const [c, m, redo] of kids) { let b = m; while (b.userData.from) b = b.userData.from; if (!b.userData.kin) continue; delete c.userData.r_; delete c.userData.rx_; redo(); if (b.uniforms.uMk) c.uniforms.uMk = b.uniforms.uMk } for (const [c] of kids) delete c.userData.from; kids = null
}
export function mk(o) {
  const V = `${COMMON}\nvarying vec3 vW, vN; varying vec2 vUv; ${o.vpars || ''}
#ifdef CHUNK
attribute float aK; uniform highp sampler2D tK;
#endif${RUINV}${hangs(o) ? FELL : ''}\nvoid main(){ vec3 p=position, n=normal; vUv=uv; vec4 w; vec3 wn;\n${o.vmod || ''}\n${o.world || `mat4 M=modelMatrix;
#ifdef USE_INSTANCING
 M=modelMatrix*instanceMatrix;
#endif
 w=M*vec4(p,1.); w.w=1.; wn=mat3(M)*n;`}
#ifdef CHUNK
 { int k_=int(aK+.5); vec4 q_=texelFetch(tK,ivec2(0,k_),0), d_=texelFetch(tK,ivec2(1,k_),0), c_=texelFetch(tK,ivec2(2,k_),0); vec3 e_=w.xyz-c_.xyz; w.xyz=c_.xyz+d_.xyz+e_+2.*cross(q_.xyz,cross(q_.xyz,e_)+q_.w*e_); wn=wn+2.*cross(q_.xyz,cross(q_.xyz,wn)+q_.w*wn); if(d_.w<.5) w.xyz=vec3(0.,-9999.,0.); }
#endif${RUINM}${hangs(o) ? '\n if(uFn>0) w.xyz=fell(w.xyz);' : ''}
 vW=w.xyz; vN=wn; gl_Position=projectionMatrix*viewMatrix*w; ${o.vend || ''} }`;
  const side = o.side ?? T.FrontSide, uni = { ...G, ...(o.uniforms || {}) }, defs = { TAPS: Q.taps, ...(Q.gi === undefined ? {} : { GI: Q.gi }), ...(Q.rooms ? { ROOMS: 1 } : {}), /* in the shade of a street whatever moves gets a little more light than is there, or one sees nobody */ ...(Q.gi === 2 && o.fill ? { FILL: 1 } : {}), ...(o.defines || {}) }; if ((o.ssr || (Q.wet && o.puddles)) && Q.ssr) defs.SSR = 1; if (Q.lamps) { defs.LAMPS = 1; if (Q.lsh) defs.LSH = Q.lsh } if (Q.desk) defs.DESK = 1; if (Q.dock) defs.DOCK = +Q.dock; if (Q.torch) defs.TORCH = 1; if (Q.rods) defs.RODS = 1; if (o.lm) defs.LM = 1; if (Q.gone) defs.GONE = 1; if (o.lean) { /* a chip reads sixteen pictures for one surface and no more: what the ground of a whole country can do without (the light in a house, the shadow of his own hands) it does without */ defs.LEAN = 1; defs.GI = 0; delete defs.GONE; delete defs.ROOMS } if (Q.wet) defs.WET = 1; if (Q.ash) defs.ASH = 1; if (Q.seas) defs.SEAS = 1; const mic = o.mic && Q.mic ? (Array.isArray(o.mic) ? o.mic : MICS[o.mic]) : null; if (mic) defs.MIC = Q.mic;
  if (mic) uni.uMc = { value: new T.Vector4(...mic) }; const gv = !o.lean && goes(o) ? 'if(gone_(vW).r>.5) discard; ' : '', F = `${COMMON}${LIGHT}\nvarying vec3 vW, vN; varying vec2 vUv; ${mic ? 'uniform vec4 uMc; ' : ''}${mark_(o.fpars, '(', ')')}${RUINF}\nvoid main(){ ${RUINC}${gv}${o.alpha ? (Q.taa ? `float A_=(${o.alpha}); A_=clamp((A_-.5)/clamp(fwidth(A_),.05,.45)+.5,0.,1.); ${o.cover ? `A_=mix(A_,clamp(${o.cover[1]},0.,1.),${o.cover[0]});` : ''} if(A_<=ign()*.98+.01) discard;` : o.a2c ? `float A_=(${o.alpha}); A_=clamp((A_-.5)/clamp(fwidth(A_),.05,.45)+.5,0.,1.); ${o.cover ? `A_=mix(A_,clamp(${o.cover[1]},0.,1.),${o.cover[0]});` : ''} if(A_<.04) discard;` : `if((${o.alpha})<.5) discard;`) : ''} vec3 N=normalize(vN); ${side === T.DoubleSide ? 'if(!gl_FrontFacing) N=-N;' : ''} Surf s; s.alb=vec3(.5); s.n=N; s.em=vec3(0.); s.rough=.8; s.metal=0.; s.ao=1.; s.spec=.5; s.trans=0.; s.wet=0.; ${mark_(o.surf, '<', '>')}\n${mic ? `micro(s,${o.micp || 'vW'},vW,uMc);` : ''}${Q.wet && !o.dry ? 'soak(s,vW,N);' : ''}${Q.ash && !o.dry ? 'seared(s,vW,N); ashen(s,vW,N);' : ''}${Q.seas && !o.dry ? `seas(s,vW,N,${o.defines?.LEAFY || o.ever ? '0.' : '1.'});` : ''} ${RUINS} s.n=normalize(s.n); { /* stones smaller than a pixel, and every one of them a mirror of its own that is hit in one picture and not in the next: all of them together are one duller surface */ vec3 a_=dFdx(s.n),b_=dFdy(s.n); float k_=min(.5*(dot(a_,a_)+dot(b_,b_)),.18),r_=s.rough*s.rough; s.rough=sqrt(sqrt(min(r_*r_+k_,1.))); } gl_FragColor=vec4(shade(s,vW,N),${o.a2c && !Q.taa ? 'A_' : '1.'}); ${o.fend || ''}${Q.salt ? ` gl_FragColor.r+=${Q.salt}e-9;` : ''} }`;
  const m = new T.ShaderMaterial({ userData: { /* its corners are not where the numbers say */ free: !!(o.world || o.vend) }, uniforms: uni, vertexShader: V, fragmentShader: o.raw ? `${COMMON}${LIGHT}\nvarying vec3 vW, vN; varying vec2 vUv; ${o.fpars || ''}\n${o.raw}` : F, side, defines: defs, transparent: !!o.blend, depthWrite: o.depthWrite ?? !o.blend, blending: o.blend || T.NoBlending });
  m.toneMapped = false; if (o.a2c && !Q.taa) m.alphaToCoverage = true;
  if (o.shadow !== false) { const fl = gv ? 2 : +hangs(o); m.userData.depth = !o.alpha && !o.world && !o.vend && !/\b(?:in)?out\b/.test(o.vpars || '') && !/\b[pw](?:\.\w+)?\s*[-+*\/]?=(?!=)/.test(o.vmod || '') ? new T.ShaderMaterial({ uniforms: uni, vertexShader: DEEPV[fl], fragmentShader: gv ? DEEPG : DEEPF, side: o.shadowSide ?? side, defines: { DEPTH: 1, ...(gv ? { GONE: 1 } : {}) }, blending: T.NoBlending, colorWrite: false }) : new T.ShaderMaterial({ uniforms: uni, vertexShader: V, fragmentShader: `${COMMON}\nvarying vec3 vW, vN; varying vec2 vUv; ${!o.alpha && /Surf /.test(o.fpars || '') ? '' : o.fpars || ''}${RUINF}\nfloat ign(){return .5;}\nvoid main(){ ${RUINC}${gv}${o.alpha ? `if((${o.alpha})<.5) discard;` : ''} gl_FragColor=vec4(1.); }`, side: o.shadowSide ?? side, defines: { ...(o.defines || {}), DEPTH: 1, ...(gv ? { GONE: 1 } : {}) }, blending: T.NoBlending, colorWrite: false }); }
  mats.push(m); return m;
}
/** The same surface with some of its own settings (a burned hull, say). */
export function dup(m, uni) { const c = new T.ShaderMaterial({ uniforms: { ...m.uniforms, ...uni }, vertexShader: m.vertexShader, fragmentShader: m.fragmentShader, side: m.side, defines: { ...m.defines }, blending: m.blending, transparent: m.transparent, depthWrite: m.depthWrite }); c.toneMapped = false; c.userData.depth = m.userData.depth; return made_(c, m, () => { c.vertexShader = m.vertexShader; c.fragmentShader = m.fragmentShader }) }
/** This one was made out of that one, and how its text comes about. When the whole place stands, surfaces are put into families, and then everything that was made out of them is made again */
let kids = []; export const made_ = (c, m, redo) => { if (kids) { c.userData.from = m; kids.push([c, m, redo]) } return c };
/** dust settles on whatever lies face up, and the lights go out (uDst: its colour, and how much of it there is by now) */
const dusty = (f, on) => !on ? f : f.replace('void main(){', 'uniform vec4 uDst;\nvoid main(){').replace('s.n=normalize(s.n); gl_FragColor=', '{ float k_=clamp(uDst.w*smoothstep(.12,.85,s.n.y)*(.35+.7*n3(vW*2.3))*(.7+.5*n3(vW*19.)),0.,.92); s.alb=mix(s.alb,uDst.rgb*(.8+.3*n3(vW*41.)),k_); s.rough=mix(s.rough,.95,k_); s.metal*=1.-k_; s.spec*=1.-.5*k_; s.em*=1.-min(1.,uDst.w*3.); vec3 q_=vW+.05*vec3(n3(vW*6.3),n3(vW*6.3+4.),n3(vW*6.3+8.))+.022*vec3(n3(vW*23.),n3(vW*23.+4.),n3(vW*23.+8.)); float c_=min(abs(fract(dot(q_,vec3(.31,.17,.43))+.42*n3(vW*.8))-.5)/.55,abs(fract(dot(q_,vec3(-.27,.36,.21))+.40*n3(vW*.8+5.))-.5)/.5); s.alb*=1.-.55*min(1.,uDst.w*1.5)*smoothstep(.0105,.0025,c_)*smoothstep(.42,.52,n3(vW*1.1+9.)); } s.n=normalize(s.n); gl_FragColor=').replace('void main(){ ', on.glass ? 'void main(){ if(h3(floor(vW*6.5+1.6*vec3(n3(vW*5.),n3(vW*5.+4.),n3(vW*5.+8.))))<uDst.w*2.4) discard; ' : 'void main(){ ');
/** the same surface on something that comes apart: every piece (attribute aK) is moved by its own rows of the texture tK */
export function chunked(m, tK, dst) { const f = (a, dep) => { const text = () => dep ? a.fragmentShader : dusty(a.fragmentShader.replace('vec3 N=normalize(vN); Surf', 'vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; Surf').replace('vec3 N=normalize(vN);  Surf', 'vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; Surf'), dst), c = new T.ShaderMaterial({ uniforms: { ...a.uniforms, tK, ...(dst ? { uDst: dst } : {}) }, vertexShader: a.vertexShader, fragmentShader: text(), side: T.DoubleSide, defines: { ...a.defines, CHUNK: 1 }, blending: a.blending, transparent: a.transparent, depthWrite: a.depthWrite, colorWrite: a.colorWrite }); c.toneMapped = false; return dep ? c : made_(c, a, () => { c.vertexShader = a.vertexShader; c.fragmentShader = text() }) }; const c = f(m); if (m.userData.depth) c.userData.depth = f(m.userData.depth, 1); return c }
/** the same surface on a building that can be broken: u holds what is gone and where the pieces are (shared by the whole building), v how this material breaks */
export function ruined(m, u, v, x) { const f = (a, dep) => { /* the texts are sixty thousand letters long: rewritten once */ const K_ = x ? 'rx_' : 'r_', text = () => a.userData[K_] ||= { v: (x ? a.vertexShader.replace('attribute vec4 aP;', 'uniform vec4 aP;') : a.vertexShader).replace('attribute vec2 uv2;', 'attribute vec4 aC;').replace('vU2=uv2;', 'vU2=aC.xy;'), f: dep || a.side === T.DoubleSide ? a.fragmentShader : a.fragmentShader.replace(/vec3 N=normalize\(vN\); +Surf/, 'vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; Surf') }, R_ = text(), c = new T.ShaderMaterial({ uniforms: { ...a.uniforms, ...u, ...v }, vertexShader: R_.v, fragmentShader: R_.f, side: T.DoubleSide, defines: { ...a.defines, RUIN: 1, ...(x ? { CRUMP: 1, ...(/vP=aP;/.test(a.vertexShader) ? { PAINTED: 1 } : {}) } : {}) }, blending: a.blending, transparent: a.transparent, depthWrite: a.depthWrite, colorWrite: a.colorWrite }); c.toneMapped = false; if (a.alphaToCoverage) c.alphaToCoverage = true; return dep ? c : made_(c, a, () => { const t = text(); c.vertexShader = t.v; c.fragmentShader = t.f }) }; const c = f(m); if (m.userData.depth) c.userData.depth = f(m.userData.depth, 1); return c }
export function cast(mesh, far = 3) { if (mesh.material.userData.depth) { casters.push(mesh); mesh.userData.cascade = far } return mesh }
export function uncast(mesh) { const i = casters.indexOf(mesh); if (i >= 0) casters.splice(i, 1) }

const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = i / b | 0 } return r };
const V3 = new T.Vector3(), UPV = new T.Vector3(0, 1, 0); const quad = new T.BufferGeometry(); quad.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); quad.setAttribute('uv', new T.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2)); quad.boundingSphere = new T.Sphere(new T.Vector3(), 1e9);
const fsScene = new T.Scene(), fsCam = new T.Camera(), fsMesh = new T.Mesh(quad); fsMesh.frustumCulled = false; fsScene.add(fsMesh);
export const fsMat = (frag, uniforms = {}, o = {}) => new T.ShaderMaterial({ uniforms: { ...(o.g ? G : {}), ...uniforms }, vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `${o.g ? COMMON : ''}\nvarying vec2 vUv;\n${frag}`, depthTest: false, depthWrite: false, blending: o.blend || T.NoBlending, transparent: !!o.blend, defines: o.defines || {}, toneMapped: false });
const RT = (w, h, o = {}) => new T.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, stencilBuffer: false, generateMipmaps: false, colorSpace: T.NoColorSpace, ...o });

export class Pipeline {
  constructor(canvas, opt) {
    const r = this.r = new T.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: /lo\b|dev/.test(location.search) }); /* what the library counts are the textures of both halves of a program together, and holds against them what one half may have: the ground has sixteen and one (its heights, for the corners), and it said so eight times in every picture */ r.capabilities.maxTextures = r.getContext().getParameter(r.getContext().MAX_COMBINED_TEXTURE_IMAGE_UNITS); r.autoClear = false; r.toneMapping = T.NoToneMapping; r.outputColorSpace = T.LinearSRGBColorSpace; r.info.autoReset = false; r.shadowMap.enabled = false; r.debug.checkShaderErrors = /[?&](dev|lo)\b/.test(location.search); this.quick = new Quick(r, G); /* what has been drawn at least once. (shy: whatever has not is left out of the picture for now, instead of holding it up) */ this.hot = this.quick.hot = new WeakSet();
    this.gl = r.getContext(); this.f32 = !!this.gl.getExtension('EXT_color_buffer_float'); this.gl.getExtension('EXT_color_buffer_half_float'); this.gl.getExtension('OES_texture_float_linear'); this.opt = { samples: 4, scale: 1, vol: true, ao: true, bloom: true, dof: true, shadow: 2048, ...opt };
    this.cams = [0, 1, 2, 3].map(() => { const c = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); c.matrixAutoUpdate = false; return c }); this.frame = 0; this.shadowRT = null; this.w = this.h = 0; this.vmDepth = .06;
    this.scene = new T.Scene(); this.vm = new T.Scene(); this.parts = new T.Scene(); /* what is somewhere else in every picture, like rain: it goes on last, or the averaging of pictures would wipe it away */ this.over = new T.Scene(); this.zD = { value: null }; this.fx = { flash: 0, hurt: 0, sat: 1, fade: 0, ads: 0, vcr: 0, blur: 0 }; this.build();
  }
  build() {
    const S = this.opt.shadow; if (this.shadowRT) this.shadowRT.dispose(); const dt = new T.DepthTexture(S * 2, S * 2, T.UnsignedIntType); dt.compareFunction = T.LessEqualCompare; dt.minFilter = dt.magFilter = T.LinearFilter;
    { const d = new T.DepthTexture(1024, 1024, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; const v = new T.WebGLRenderTarget(1024, 1024, { depthTexture: d, depthBuffer: true, format: T.RedFormat, type: T.UnsignedByteType, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); G.uVmT.value = d; this.r.setRenderTarget(v); this.r.state.buffers.depth.setMask(true); this.r.clear(false, true, false); this.vmRT = this.opt.vmsh === false ? null : v }
    this.shadowRT = new T.WebGLRenderTarget(S * 2, S * 2, { depthTexture: dt, depthBuffer: true, format: T.RedFormat, type: T.UnsignedByteType, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); G.uShadow.value = dt;
    const u = v => ({ value: v }), t = () => u(null); this.m = {
      lin: fsMat(`uniform highp sampler2D d; uniform vec2 nf; void main(){ float z=textureLod(d,vUv-.25*vec2(dFdx(vUv.x),dFdy(vUv.y)),0.).r;   // a pixel centre here is a corner there: lean the same way every time, or rows disagree
 float v=nf.x*nf.y/(nf.y-z*(nf.y-nf.x)); gl_FragColor=vec4(z<=.0601?.16/(8.-(z/.06)*7.98):v,0.,0.,1.); }`, { d: t(), nf: u(new T.Vector2()) }),
      ao: fsMat(`uniform highp sampler2D d,raw; uniform vec4 pr,pv; uniform vec3 sd; uniform vec2 px; uniform float fr; uniform int uBn; uniform mat4 uBm[8]; uniform vec4 uBh[8]; vec2 K2;
vec3 vp(vec2 u){ u=(floor(u/px)+.5)*px; float z=textureLod(d,u,0.).r; return vec3((u*2.-1.)*K2*z,-z); }   // read each depth where it was taken, or steep surfaces band
void main(){ bool vm=textureLod(raw,vUv,0.).r<=.0601; K2=vm?pv.xy:pr.xy; vec3 P=vp(vUv); if(-P.z>220.||(!vm&&-P.z<.25)){ gl_FragColor=vec4(1.); return; } vec3 a=vp(vUv+vec2(px.x,0.))-P,b=P-vp(vUv-vec2(px.x,0.)),c=vp(vUv+vec2(0.,px.y))-P,e=P-vp(vUv-vec2(0.,px.y)); vec3 N=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e));
 float n=(5.*mod(floor(gl_FragCoord.x)+2.*floor(gl_FragCoord.y),5.)+mod(2.*floor(gl_FragCoord.x)+floor(gl_FragCoord.y),5.)+.5)/25., R=vm?.045:1.3, rad=min(R/(-P.z*K2.y)*.5,.16), o=0.; const int K=12; for(int i=0;i<K;i++){ float t=(float(i)+n)/float(K), an=float(i)*2.399963+n*6.2831; vec2 q=vUv+vec2(cos(an)*K2.y/K2.x,sin(an))*rad*(t*t*.95+.02); vec3 v=vp(q)-P; float l=dot(v,v); o+=max(0.,dot(v,N)/sqrt(l+(vm?1e-7:1e-4))-(vm?.18:.10))*max(0.,1.-l/(R*R)); } 
 float big=pow(clamp(1.-o/float(K)*2.7,0.,1.),1.4), sm=1., cs=1.;
#ifdef CONTACT
 if(!vm){ float D=-P.z, r2=.22, ra=r2/(D*K2.y)*.5; if(ra>px.y*1.2){ float q2=0.; for(int i=0;i<7;i++){ float t=(float(i)+n)/7., an=float(i)*2.399963+n*6.2831+1.9; vec3 v=vp(vUv+vec2(cos(an)*K2.y/K2.x,sin(an))*min(ra,.10)*(t*.9+.1))-P; float l=dot(v,v); q2+=max(0.,dot(v,N)/sqrt(l+2e-5)-.16)*max(0.,1.-l/(r2*r2)); } sm=mix(pow(clamp(1.-q2/7.*2.6,0.,1.),1.3),1.,smoothstep(14.,34.,D)); }
  if(D<30.&&sd.x<8.&&dot(N,sd)>.02){ float len=.42+.010*D, th=.022+.0045*D; vec3 p0=P+N*(.010+.0030*D); for(int i=0;i<9;i++){ float t=(float(i)+n)/9.; vec3 q=p0+sd*len*t*t; vec2 u=q.xy/(-q.z)/K2*.5+.5; if(u.x<0.||u.y<0.||u.x>1.||u.y>1.) break; float z=textureLod(d,(floor(u/px)+.5)*px,0.).r, dd=-q.z-z; if(dd>th*.35&&dd<.30+.02*D){ cs=mix(.0,.55,t*t); break; } } cs=mix(cs,1.,smoothstep(18.,30.,D)); } }
#endif
 /* what stands here with a roof of steel a foot over the road: a soft box for each (drive/stand.js) */ if(!vm) for(int i=0;i<8;i++){ if(i>=uBn) break; vec3 q=(uBm[i]*vec4(P,1.)).xyz; if(q.y<-1.3||q.y>.9) continue; vec2 e=abs(q.xz)-uBh[i].xy+.32; float s=length(max(e,0.))+min(max(e.x,e.y),0.)-.32; big*=1.-.88*(1.-smoothstep(-.62,.34,s))*(1.-smoothstep(.12,.80,q.y))*smoothstep(-1.2,-.30,q.y); }
 gl_FragColor=vec4(big*sm,cs,0.,1.); }`, { uBn: u(0), uBm: u(Array.from({ length: 8 }, () => new T.Matrix4())), uBh: u(Array.from({ length: 8 }, () => new T.Vector4())), d: t(), raw: t(), sd: u(new T.Vector3(9, 0, 0)), pr: u(new T.Vector4()), pv: u(new T.Vector4()), px: u(new T.Vector2()), fr: u(0) }, { defines: this.opt.contact ? { CONTACT: 1 } : {} }),
      blur: fsMat(`uniform sampler2D s; uniform highp sampler2D d; uniform vec2 dir; void main(){ float z=textureLod(d,vUv,0.).r, y=1./z, a=1./textureLod(d,vUv+dir,0.).r-y, b=y-1./textureLod(d,vUv-dir,0.).r, g=abs(a)<abs(b)?a:b, tl=z<.95?.03+.002*y:.03+.03*y; vec4 c=vec4(0.); float w=0.; for(int i=-RAD;i<=RAD;i++){ vec2 q=vUv+dir*float(i); float e=abs(1./textureLod(d,q,0.).r-y-g*float(i))*z, k=max(1e-3,1.-smoothstep(tl*.5,tl,e)); c+=texture2D(s,q)*k; w+=k; } gl_FragColor=c/w; }`, { s: t(), d: t(), dir: u(new T.Vector2()) }, { defines: { RAD: 2 } }),   // the noise repeats every 5x5 pixels, so five even taps each way cancel it exactly; a flat surface is straight in 1/depth
      vol: fsMat(`uniform highp sampler2D d; uniform mat4 iv; uniform vec4 pr; uniform vec3 cp;
float shv(vec3 p,float z){ int i=z<uCsmFar.y*.8?1:z<uCsmFar.z?2:3; if(uCsmC[0].w>0.){ i=4; for(int k=1;k<4;k++) if(distance(p,uCsmC[k].xyz)<uCsmFar[k]*.95){ i=k; break; } if(i>3) return 1.; } vec3 c=(uCsm[i]*vec4(p,1.)).xyz; if(uCsmC[0].w<.5&&z>uCsmFar.w) return 1.; vec2 q=clamp(c.xy,.002,.998)*.5+vec2(float(i&1),float(i>>1))*.5; return texture(uShadow,vec3(q,c.z)); }
void main(){ float z=textureLod(d,vUv,0.).r; vec3 rd=vec3((vUv*2.-1.)*pr.xy,-1.); vec3 rw=mat3(iv)*rd; float L=min(z,230.), n=(5.*mod(floor(gl_FragCoord.x)+2.*floor(gl_FragCoord.y),5.)+mod(2.*floor(gl_FragCoord.x)+floor(gl_FragCoord.y),5.)+.5)/25.; n=fract(n+uFr*.618034); const int K=STEPS; float mu=dot(normalize(rw),uSunDir); float g=.72, ph=(1.-g*g)/pow(1.+g*g-2.*g*mu,1.5)*.0796, sm=0., tr=1.; float pz=0.; float Lh=0.; const int KH=K/2; if(uRm.w>0.&&cp.y>uRm.y&&cp.y<uRm.y+3.6) Lh=min(L,26.); if(uGIo.w>0.){ vec3 e=cp-uGIo.xyz, hb=vec3(5.8,5.3,4.4); if(abs(e.x)<hb.x&&abs(e.z)<hb.z&&e.y>-.3&&e.y<hb.y){ vec3 q=vec3(((rw.x>0.?hb.x:-hb.x)-e.x)/(abs(rw.x)<1e-4?1e-4:rw.x),((rw.y>0.?hb.y:0.)-e.y)/(abs(rw.y)<1e-4?1e-4:rw.y),((rw.z>0.?hb.z:-hb.z)-e.z)/(abs(rw.z)<1e-4?1e-4:rw.z)); Lh=min(L,max(.01,min(q.x,min(q.y,q.z)))); } }
 for(int i=0;i<K;i++){ float t=(float(i)+n)/float(K); float q=L*t*t; if(Lh>0.) q=i<KH?Lh*(float(i)+n)/float(KH):Lh+(L-Lh)*pow((float(i-KH)+n)/float(K-KH),2.); vec3 p=cp+rw*q; float ds=q-pz; pz=q; float de=uVolP.x*exp(-max(p.y-1.,0.)*uVolP.y)*(.55+.9*n3(p*.045+vec3(uTime*.16,0.,uTime*.07))); if(uGIo.w>0.){ vec3 e=p-uGIo.xyz; if(abs(e.x)<5.8&&abs(e.z)<4.4&&e.y<7.) de+=.026*gin(e)*(.45+1.1*n3(p*1.7+vec3(uTime*.10,uTime*.05,0.))); } if(uRm.w>0.){ vec3 e=p-uRm.xyz; if(e.y>0.&&e.y<3.6){ vec2 a=uRn.zw-abs(vec2(e.x*uRn.x-e.z*uRn.y,e.x*uRn.y+e.z*uRn.x)); if(min(a.x,a.y)>0.) de+=.014*(.35+1.3*n3(p*1.1+vec3(uTime*.10,uTime*.04,0.))); } } sm+=tr*de*ds*shv(p,q); tr*=exp(-de*ds*.6); }
 vec3 glo=vec3(0.); if(uVolP.w>0.){ vec3 dn=normalize(rw); float Lw=min(z,400.)*length(rd); for(int i=0;i<12;i++){ vec4 q=uGlow[i*2]; if(q.w<=0.) continue; vec3 e=cp-q.xyz; float b=dot(dn,e), c=sqrt(max(dot(e,e)-b*b,.05)); glo+=uGlow[i*2+1].rgb*((atan((Lw+b)/c)-atan(b/c))/c)*q.w; } glo*=uVolP.w; }
 gl_FragColor=vec4(uSunCol*(ph+.02)*sm*uVolP.z+glo*(1.-uSeas.w),1.); }`, { d: t(), iv: u(new T.Matrix4()), pr: u(new T.Vector4()), cp: u(new T.Vector3()) }, { g: 1, defines: { STEPS: this.opt.volSteps || 18 } }),
      comp: fsMat(`uniform sampler2D c,ao,vol,part; uniform highp sampler2D d,dh; uniform mat4 iv; uniform vec4 pr; uniform vec3 cp; uniform vec2 nf,hp; uniform float useV,useA,useC;
vec4 up(sampler2D s,float z){ vec2 q=vUv/hp-.5; vec2 f=fract(q), b=(floor(q)+.5)*hp; vec4 r=vec4(0.); float w=0.; for(int i=0;i<4;i++){ vec2 o=vec2(float(i&1),float(i>>1)); vec2 u=b+o*hp; float k=mix(1.-f.x,f.x,o.x)*mix(1.-f.y,f.y,o.y)*(1./(.02+abs(textureLod(dh,u,0.).r-z)/z)); r+=textureLod(s,u,0.)*k; w+=k; } return r/max(w,1e-5); }
void main(){ vec4 c0=textureLod(c,vUv,0.); vec3 col=c0.rgb; float raw=textureLod(d,vUv,0.).r; float z=nf.x*nf.y/(nf.y-raw*(nf.y-nf.x)); bool vm=raw<=.0601; vec3 rw=mat3(iv)*vec3((vUv*2.-1.)*pr.xy,-1.); float dz=vm?.16/(8.-(raw/.06)*7.98):z;
 if(useA>.5&&raw<1.){ vec4 A=up(ao,dz); col*=mix(1.,A.r,vm?.80:.88)*(vm?1.:mix(1.,A.g,useC)); }
 if(!vm){ vec3 P=cp+rw*z; if(raw<1.) col=mix(col,fogCol(normalize(rw))*uSkyK*1.15,fogAmt(cp,P)); }
 if(useV>.5) col+=up(vol,dz).rgb*(vm?0.:1.);
 vec4 p=up(part,dz); float l0=max(col.r,max(col.g,col.b)), re=clamp(c0.a-1.,0.,.9); if(!vm){ re=max(re,clamp(max(p.a*.25,(max(p.r,max(p.g,p.b))-p.a*l0*1.5)/(l0+.4)),0.,.95)); col=col*(1.-p.a)+p.rgb; } gl_FragColor=vec4(min(col,vec3(60.)),re); }`, { c: t(), ao: t(), vol: t(), part: t(), d: t(), dh: t(), iv: u(new T.Matrix4()), pr: u(new T.Vector4()), cp: u(new T.Vector3()), nf: u(new T.Vector2()), hp: u(new T.Vector2()), useV: u(1), useA: u(1), useC: u(0) }, { g: 1 }),
      /* Each frame is taken a fraction of a pixel to one side of the last, and averaged into what has been seen so far of the same spot of the world: edges, leaves, wire, reflections and the grain in the shadows all come out smooth, for a tenth of what four samples a pixel cost. What was there before is only believed as far as it looks like what is around it now */
      taa: fsMat(`uniform sampler2D c,h; uniform highp sampler2D d,pd; uniform vec2 hp; uniform mat4 iv,pv; uniform vec4 pr; uniform vec3 cp; uniform vec2 nf,px,jit; uniform float on,cnt,rn; uniform mat4 gm,rm,rp; uniform vec4 gp;
vec3 T_(vec3 v){ return v/(1.+max(v.r,max(v.g,v.b))); } vec3 U_(vec3 v){ return v/max(1.-max(v.r,max(v.g,v.b)),1.5e-2); } vec3 Y_(vec3 v){ return vec3(dot(v,vec3(.25,.5,.25)),dot(v,vec3(.5,0.,-.5)),dot(v,vec3(-.25,.5,-.25))); } vec3 I_(vec3 v){ float t=v.x-v.z; return vec3(t+v.y,v.x+v.z,t-v.y); }
vec3 was(vec2 u){ vec2 p=u/px, b=floor(p-.5)+.5, f=p-b, w0=f*(-.5+f*(1.-.5*f)), w1=1.+f*f*(-2.5+1.5*f), w2=f*(.5+f*(2.-1.5*f)), w3=f*f*(-.5+.5*f), w=w1+w2, a=(b-1.)*px, z=(b+2.)*px, m=(b+w2/w)*px; vec4 r=vec4(textureLod(h,vec2(m.x,a.y),0.).rgb,1.)*(w.x*w0.y)+vec4(textureLod(h,vec2(a.x,m.y),0.).rgb,1.)*(w0.x*w.y)+vec4(textureLod(h,m,0.).rgb,1.)*(w.x*w.y)+vec4(textureLod(h,vec2(z.x,m.y),0.).rgb,1.)*(w3.x*w.y)+vec4(textureLod(h,vec2(m.x,z.y),0.).rgb,1.)*(w.x*w3.y); return max(r.rgb/r.a,vec3(0.)); }
void main(){ vec4 c0=textureLod(c,vUv,0.); float r0=textureLod(d,vUv,0.).r, rz=r0; bool vm=r0<=.0601; vec2 o=vec2(0.), hu=vUv; float gone=0.;
 if(!vm){ for(int i=0;i<4;i++){ vec2 e=vec2(float(i&1)*2.-1.,float(i>>1)*2.-1.)*px; float q=textureLod(d,vUv+e,0.).r; if(q<rz&&q>.0601){ rz=q; o=e; } } float z=rz>=1.?nf.y*.98:nf.x*nf.y/(nf.y-rz*(nf.y-nf.x)); vec3 W_=cp+mat3(iv)*vec3(((vUv+o)*2.-1.)*pr.xy,-1.)*z; if(rn>.5){ vec3 l_=abs((rm*vec4(W_,1.)).xyz); if(max(l_.x,max(l_.y,l_.z))<1.) W_=(rp*vec4(W_,1.)).xyz; } vec4 q=pv*vec4(W_,1.); hu=q.xy/q.w*.5+.5-o; if(q.w<.01) hu=vec2(-1.); else if(on>.5){ /* what was there in the last picture stood much nearer or much further away than this does: it was somebody running past, a car, your own hand. Nothing of that is mixed in (with what is round it, so that leaves and wire, which are there and not there, keep their past) */ float e_=1e9; for(int i=0;i<5;i++){ vec2 k=i<1?vec2(0.):i<3?vec2(float(i)*2.-3.,0.):vec2(0.,float(i)*2.-7.); e_=min(e_,abs(textureLod(pd,hu+o+k*hp,0.).r-q.w)); } gone=smoothstep(.07,.16,e_/q.w); } }   // and what is in the room with you when the room itself drives along (the bus), with the room
 else { vec4 q=gm*vec4(vec3((vUv*2.-1.)*gp.xy,-1.)*(.16/(8.-(r0/.06)*7.98)),1.); if(q.z<-.01) hu=q.xy/-q.z/gp.zw*.5+.5; }   // what you hold moves with your hands, not with the world
 vec3 m=vec3(0.),s=m,a=m,mn=vec3(1e3),mx=vec3(-1e3); float w=0.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 e=vec2(float(x),float(y)); vec3 v=Y_(T_(textureLod(c,vUv+e*px,0.).rgb)); m+=v; s+=v*v; vec2 k=e+jit; float g=exp(-2.4*dot(k,k)); a+=v*g; w+=g; mn=min(mn,v); mx=max(mx,v); } m/=9.; s=sqrt(max(s/9.-m*m,vec3(0.))); a/=w;
 vec3 col=a; if(on>.5&&hu.x>0.&&hu.y>0.&&hu.x<1.&&hu.y<1.){ float mv=length((hu-vUv)/px), sl=clamp(mv*.12,0.,1.); vec3 H=Y_(T_(was(hu))), e=s*mix(1.45,1.,sl)+.0015, lo=max(m-e,mn), hi=min(m+e,mx), cc=(lo+hi)*.5, ex=(hi-lo)*.5+1e-4, dv=H-cc, un=abs(dv/ex); float mu=max(un.x,max(un.y,un.z)); if(mu>1.) H=cc+dv/mu;
  float al=max(vm?mix(.10,.20,sl):mix(.07,.14,sl),1./(cnt+1.)); col=mix(H,a,mix(al,.96,max(c0.a,gone*.94))); }
 gl_FragColor=vec4(max(U_(I_(col)),vec3(0.)),1.); }`, { c: t(), h: t(), d: t(), iv: u(new T.Matrix4()), pv: u(new T.Matrix4()), pr: u(new T.Vector4()), cp: u(new T.Vector3()), nf: u(new T.Vector2()), px: u(new T.Vector2()), jit: u(new T.Vector2()), on: u(0), cnt: u(0), gm: u(new T.Matrix4()), gp: u(new T.Vector4(1, 1, 1, 1)), rn: u(0), rm: u(new T.Matrix4()), rp: u(new T.Matrix4()), pd: t(), hp: u(new T.Vector2()) }),
      down: fsMat(`uniform sampler2D s; uniform vec2 px; uniform float first; vec3 g(vec2 o){ vec3 c=texture2D(s,vUv+o*px).rgb; if(first>.5) c/=1.+max(c.r,max(c.g,c.b))*.10; return c; } void main(){ vec3 a=g(vec2(0.)),r=a*.125; r+=(g(vec2(-1.,-1.))+g(vec2(1.,-1.))+g(vec2(-1.,1.))+g(vec2(1.,1.)))*.125; r+=(g(vec2(-2.,0.))+g(vec2(2.,0.))+g(vec2(0.,-2.))+g(vec2(0.,2.)))*.0625; r+=(g(vec2(-2.,-2.))+g(vec2(2.,-2.))+g(vec2(-2.,2.))+g(vec2(2.,2.)))*.03125; gl_FragColor=vec4(r,1.); }`, { s: t(), px: u(new T.Vector2()), first: u(0) }),
      upm: fsMat(`uniform sampler2D s; uniform vec2 px; uniform float k; void main(){ vec3 c=texture2D(s,vUv).rgb*4.; c+=(texture2D(s,vUv+vec2(px.x,0.)).rgb+texture2D(s,vUv-vec2(px.x,0.)).rgb+texture2D(s,vUv+vec2(0.,px.y)).rgb+texture2D(s,vUv-vec2(0.,px.y)).rgb)*2.; c+=texture2D(s,vUv+px).rgb+texture2D(s,vUv-px).rgb+texture2D(s,vUv+vec2(px.x,-px.y)).rgb+texture2D(s,vUv+vec2(-px.x,px.y)).rgb; gl_FragColor=vec4(c/16.*k,1.); }`, { s: t(), px: u(new T.Vector2()), k: u(1) }, { blend: T.CustomBlending }),
      soft: fsMat(`uniform sampler2D c; uniform highp sampler2D d; uniform float asp,dofk,supp; void main(){ vec2 q=(vUv-.5)*vec2(asp,1.); float r2=dot(q,q); gl_FragColor=vec4(min(textureLod(c,vUv,0.).rgb,vec3(24.)),max(dofk*smoothstep(.62,.40,textureLod(d,vUv,0.).r)*smoothstep(.02,.10,r2),supp*smoothstep(.05,.5,r2)*.8)); }`, { c: t(), d: t(), asp: u(1), dofk: u(0), supp: u(0) }),   // the picture at half size, and in alpha how far out of focus each spot is
      disc: fsMat(`uniform sampler2D s; uniform float asp; void main(){ vec3 a=vec3(0.); float w=0.; for(int i=0;i<32;i++){ float t=sqrt((float(i)+.5)/32.), an=float(i)*2.399963; vec4 v=textureLod(s,vUv+vec2(cos(an)/asp,sin(an))*t*.0135,0.); float k=clamp((v.a-t)/.12+.5,0.,1.)/max(v.a*v.a,.04); a+=v.rgb*k; w+=k; } gl_FragColor=vec4(a,w)/32.; }`, { s: t(), asp: u(1) }),   // each spot is spread over a disc of its own size
      tone: fsMat(`uniform sampler2D c,b,hz,nb; uniform highp sampler2D d; uniform float exp_,ads,hurt,sat,time,asp,soft,pk; uniform vec2 px,sun; uniform float sunv; uniform vec3 sunc; uniform vec4 scp,scq,nv; uniform float scr;
vec3 aces(vec3 x){ x=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*x,0.,1.); }
void main(){ vec2 q=vUv-.5; float r2=dot(q*vec2(asp,1.),q*vec2(asp,1.)); vec3 col; vec2 ca=q*r2*.0005 /* (not more: with a whole pixel of it a wire against the sky is a string of coloured beads) */, uv=vUv; float sr=0., so=0.; bool gun=false;
 if(scp.w>0.){ vec2 e=(vUv-scp.xy)*vec2(asp,1.); sr=length(e)/scp.z; gun=sr>.99&&sr<scr; so=smoothstep(scr-.006,scr+.002,sr); float m=sr<1.?pow(sr,6.):0.; uv=vUv+(vUv-scp.xy)*m*.045; ca=(vUv-scp.xy)*m*.012; uv+=vec2(sin(vUv.y*61.+time*3.1)+sin(vUv.y*143.-time*4.7+vUv.x*31.),sin(vUv.x*57.+time*2.7+vUv.y*23.))*scq.z*(1.-m); }
 col=vec3(textureLod(c,uv+ca,0.).r,textureLod(c,uv,0.).g,textureLod(c,uv-ca,0.).b);
 #ifdef DOF
 if(soft>.5){ vec4 n=(textureLod(nb,vUv+vec2(-px.x,-px.y),0.)+textureLod(nb,vUv+vec2(px.x,-px.y),0.)+textureLod(nb,vUv+vec2(-px.x,px.y),0.)+textureLod(nb,vUv+px,0.))*.25; if(n.a>.004) col=mix(col,n.rgb/n.a,min(1.,n.a*1.9)); }   // what is out of focus lies over the sharp picture with a soft edge of its own
 #endif
 if(so>0.){ vec3 a=vec3(0.); for(int i=0;i<14;i++){ float t=sqrt((float(i)+.5)/14.), an=float(i)*2.399963; a+=textureLod(b,vUv+vec2(cos(an)/asp,sin(an))*t*.045,0.).rgb; } col=mix(col,a/14.,so*scp.w); }
 vec3 bl=texture2D(b,vUv).rgb; col=mix(col,bl*.45,.07); 
 // light scattered in the lens when the sun is in view
 if(sunv>.01){ vec2 e=(vUv-sun)*vec2(asp,1.); float l=length(e); col+=sunc*sunv*(.10/(1.+l*l*38.)+.045*exp(-abs(e.y)*90.)*exp(-abs(e.x)*3.2)); }
 vec3 raw=col;
 col*=exp_; col=aces(col*1.0); float L=dot(col,vec3(.2126,.7152,.0722)); 
 if(pk>.004){ float n=dot(col,vec3(.05,.52,.43)); col=mix(col,vec3(.80,1.,1.14)*n*1.42,pk*.76*(1.-smoothstep(.11,.40,n*1.35))); /* judged by what an eye sees in the dark, to which red is nearly black: or red leaves glow like embers */ L=dot(col,vec3(.2126,.7152,.0722)); }
 col=mix(col,col*vec3(.90,1.0,1.10),(1.-smoothstep(0.,.42,L))*.55); col=mix(col,col*vec3(1.06,1.0,.92),smoothstep(.35,.95,L)*.55); L=dot(col,vec3(.2126,.7152,.0722)); col=mix(vec3(L),col,1.10*sat); col=mix(col,col*col*(3.-2.*col),.30);
 if(scp.w>0.&&!gun){ vec2 e=(vUv-scp.xy)*vec2(asp,1.)/scp.z, g=e-scq.xy; float in_=1.-smoothstep(.93,.995,sr), pu=1.-smoothstep(.80,1.02,length(g)); col*=mix(1.,mix(in_*pu*scq.w,.26-.12*min(sr-scr,1.),so),scp.w); if(so<.5) col=mix(col,col*vec3(.95,1.,.97),scp.w); } else if(scp.w>0.) col*=mix(1.,smoothstep(1.005,1.07,sr)*smoothstep(scr-.012,scr-.07,sr),scp.w); else col*=1.-r2*.42; col=mix(col,vec3(L*.75,L*.06,L*.04),hurt*smoothstep(.06,.62,r2)*.85);
 /* night vision. nv: how much of it there is (it takes a moment to come up), how far it is turned up, how hard a light is shining into it, and what colour it is: 0 the tube's own, 1 plain grey, which is a camera's */
 if(nv.x>.002){ const vec3 K=vec3(.58,.36,.10); vec2 e=q*vec2(asp,1.); float gl=nv.z, hal=dot(bl,K)*nv.y, v=dot(raw,K)*nv.y; v+=hal*(.12+.9*gl); v/=1.+gl*7.; v=pow(max(v,0.),mix(1.45,1.1,nv.w)); v=v*1.15/(1.+v*.70);
  vec2 g=floor(gl_FragCoord.xy/max(1.,.0014/px.y)); float t1=floor(time*31.); vec3 n3_=fract(vec3(g.xyx+t1*vec3(17.13,31.7,7.9))*vec3(.1031,.1030,.0973)); n3_+=dot(n3_,n3_.yxz+33.33); float n=fract((n3_.x+n3_.y)*n3_.z); v+=(n-.5)*(.020+.10*sqrt(clamp(v,0.,1.)))*(1.-.45*nv.w); v+=step(.99965,n)*.35*(1.-nv.w); v=max(v,0.)+gl*.05;
  vec3 tube=v*mix(mix(vec3(.10,.58,.28),vec3(.17,.92,.42),smoothstep(0.,.45,v)),vec3(.80,1.04,.84),smoothstep(.40,1.15,v))+vec3(.0008,.0052,.0024); tube=mix(tube,vec3(v*.98),nv.w); float D_=length(max(abs(e)-vec2(max(asp*.5-.50,.0),0.),0.)), rim=nv.w>.5?1.-r2*.55:smoothstep(.70,.54,D_)*(1.-.34*smoothstep(.20,.54,D_));
  tube*=rim*(nv.w>.5?1.:.985+.015*sin(vUv.y/px.y*3.1416)); col=mix(col,tube,nv.x); }
 col=pow(max(col,0.),vec3(1./2.2)); gl_FragColor=vec4(col,dot(col,vec3(.299,.587,.114))); }`, { nv: u(new T.Vector4()), c: t(), b: t(), d: t(), hz: t(), exp_: u(1), ads: u(0), hurt: u(0), sat: u(1), pk: u(0), time: u(0), asp: u(1), nb: t(), soft: u(0), px: u(new T.Vector2()), sun: u(new T.Vector2()), sunv: u(0), sunc: u(new T.Vector3(1, .62, .32)), scp: u(new T.Vector4()), scq: u(new T.Vector4()), scr: u(1.4) }, { defines: this.opt.dof ? { DOF: 1 } : {} }),
      out: fsMat(`uniform sampler2D s; uniform vec2 px,opx; uniform float time,fade,vcr,flash,rw,tear;
float l(vec2 o){ return textureLod(s,vUv+o*px,0.).a; } vec3 T_(vec2 u){ return textureLod(s,u,0.).rgb; } float h1(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 fxaa(vec2 uv){ float nw=l(vec2(-1.,-1.)),ne=l(vec2(1.,-1.)),sw=l(vec2(-1.,1.)),se=l(vec2(1.,1.)),m=l(vec2(0.)); float mn=min(m,min(min(nw,ne),min(sw,se))),mx=max(m,max(max(nw,ne),max(sw,se))); if(mx-mn<max(.045,mx*.11)){ vec3 c=T_(uv); vec3 b=(T_(uv+vec2(px.x,0.))+T_(uv-vec2(px.x,0.))+T_(uv+vec2(0.,px.y))+T_(uv-vec2(0.,px.y)))*.25; return clamp(c+(c-b)*.55,0.,1.); }
 vec2 d=vec2(-((nw+ne)-(sw+se)),(nw+sw)-(ne+se)); float r=max((nw+ne+sw+se)*.25*.125,1./128.), k=1./(min(abs(d.x),abs(d.y))+r); d=clamp(d*k,-8.,8.)*px; vec3 A=.5*(T_(uv+d*(1./3.-.5))+T_(uv+d*(2./3.-.5))),B=A*.5+.25*(T_(uv-d*.5)+T_(uv+d*.5)); float lb=dot(B,vec3(.299,.587,.114)); return lb<mn||lb>mx?A:B; }
#ifdef TAA
vec3 crisp(vec2 u){ vec3 e=T_(u),a=T_(u-vec2(0.,px.y)),b=T_(u-vec2(px.x,0.)),d=T_(u+vec2(px.x,0.)),g=T_(u+vec2(0.,px.y)),mn=min(e,min(min(a,b),min(d,g))),mx=max(e,max(max(a,b),max(d,g))); float k=sqrt(clamp(min(mn.g,1.-mx.g)/max(mx.g,1e-3),0.,1.))*-.16; return clamp((e+(a+b+d+g)*k)/(1.+4.*k),0.,1.); }
#define fxaa crisp
#endif
void main(){ vec3 c; vec2 U=vUv; float ds=0.; if(tear>.004){ float L=floor(U.y*210.), q=floor(time*27.), b=floor(U.y*10.+time*6.), on=step(1.-tear*.8,h1(vec2(b,q*.37))); U.x+=tear*on*(h1(vec2(b,q))-.5)*.14+tear*(h1(vec2(L,q))-.5)*.010; float wd=mix(9.,70.,h1(vec2(L*3.1,q))); ds=tear*step(.985,h1(vec2(floor(U.x*wd+h1(vec2(L,q))*9.),L*1.7+q)))*(.25+.55*on)*step(.45,h1(vec2(L*.7,q+3.))); }
 if(rw>.5){ float hb=smoothstep(.020,.004,vUv.y), q=floor(time*30.); U.x+=hb*(.018*sin(vUv.y*620.+time*41.)+.05*(h1(vec2(floor(vUv.y*420.),q))-.5)); float y0=fract(time*.083), tl=smoothstep(.006,0.,abs(vUv.y-y0)); U.x+=tl*(h1(vec2(floor(vUv.y*420.),q))-.5)*.010; ds+=tl*step(.86,h1(vec2(floor(vUv.x*70.),q+floor(vUv.y*420.))))*.10+hb*step(.80,h1(vec2(floor(vUv.x*90.),q+floor(vUv.y*420.))))*.35; }
 if(vcr<.5){ if(tear>.004){ float k=.0012+tear*.0065; c=vec3(T_(U+vec2(k,0.)).r,T_(U).g,T_(U-vec2(k,0.)).b); } else c=fxaa(U); c+=ds; } else { vec2 u=U; float ln=floor(u.y*240.); u.x+=(h1(vec2(ln,floor(time*30.)))-.5)*.0016+.0012*sin(u.y*9.+time*2.); float tr=smoothstep(.965,1.,sin(u.y*2.3-time*.55)); u.x+=tr*(h1(vec2(ln,time))-.5)*.05; vec3 a=vec3(0.),b=vec3(0.); for(int i=-3;i<=3;i++){ float f=float(i); a+=T_(u+vec2(f*.0011,0.))*exp(-f*f*.45); b+=T_(u+vec2(f*.0036+.0035,0.)); } a/=2.62; b/=7.; float Y=dot(a,vec3(.299,.587,.114)); c=vec3(Y)+(b-dot(b,vec3(.299,.587,.114)))*1.25; c*=.93+.07*sin(u.y*240.*6.2831); c+=(h1(gl_FragCoord.xy+time*61.)-.5)*.09+tr*.10*h1(vec2(floor(u.x*160.),ln+time)); c=c*.93+.035; }
 c+=(h1(gl_FragCoord.xy+fract(time)*vec2(311.,173.))-.5)*.014; c=mix(c,vec3(1.,.97,.9),flash); c*=1.-fade; gl_FragColor=vec4(c,1.); }`, { s: t(), px: u(new T.Vector2()), opx: u(new T.Vector2()), time: u(0), fade: u(0), vcr: u(0), flash: u(0), rw: u(0), tear: u(0) }, { defines: Q.taa ? { TAA: 1 } : {} }),
    }; const M = this.m.upm; M.blending = T.CustomBlending; M.blendEquation = T.AddEquation; M.blendSrc = T.OneFactor; M.blendDst = T.OneFactor; this.w = 0;
  }
  resize(cw, ch, dpr) {
    const W = Math.round(cw * dpr), H = Math.round(ch * dpr), k = this.opt.scale, w = Math.max(64, Math.round(W * k)), h = Math.max(64, Math.round(H * k)); if (this.W === W && this.H === H && this.w === w && this.h === h) return; this.W = W; this.H = H; this.w = w; this.h = h; this.r.setPixelRatio(1); this.r.setSize(W, H, false);
    for (const x of [this.main, this.half, this.aoA, this.aoB, this.volA, this.volB, this.part, this.compRT, this.ldr, this.hisA, this.hisB, this.nbA, this.nbB, ...(this.mips || []), ...(this.ups || [])]) if (x) { if (x.depthTexture) x.depthTexture.dispose(); x.dispose() }
    const hw = w >> 1, hh = h >> 1, F = { type: this.f32 ? T.FloatType : T.HalfFloatType, format: T.RedFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter }, R8 = { type: T.UnsignedByteType, format: this.opt.contact ? T.RGFormat : T.RedFormat };
    const dt = new T.DepthTexture(w, h, T.UnsignedIntType); this.main = RT(w, h, { samples: this.opt.samples, depthBuffer: true, depthTexture: dt }); this.half = RT(hw, hh, F); this.aoA = RT(hw, hh, R8); this.aoB = RT(hw, hh, R8); this.volA = RT(hw, hh); this.volB = RT(hw, hh); this.part = RT(hw, hh); this.compRT = RT(w, h); this.ldr = RT(w, h, { type: T.UnsignedByteType }); if (Q.taa) { this.hisA = RT(w, h); this.hisB = RT(w, h) } this.cnt = 0; this.nbA = this.nbB = null;
    this.mips = []; this.ups = []; let a = hw, b = hh; for (let i = 0; i < 6; i++) { this.mips.push(RT(a, b)); a = Math.max(1, a >> 1); b = Math.max(1, b >> 1) } this.prevD = RT(hw, hh, F); this.prevC = RT(hw, hh, { generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); this.have = false;
  }
  pass(mat, target) { const q = this.quick, me = mat.userData.me ||= Object.assign(new T.Mesh(quad, mat), { frustumCulled: false }); this.r.setRenderTarget(target); if (!(target && (target.samples || target.texture.generateMipmaps)) && q.one(me, mat, fsCam)) return; fsScene.children = [me]; q.want = true; q.slot = 0; this.r.render(fsScene, fsCam); q.want = false }
  /** what the camcorder sees (camcorder.js): the middle of the last picture, and where the hands were in the way, what is behind them */
  lensM() { const m = this.m; if (!m.lensm) { m.lensm = fsMat('uniform sampler2D c,a; uniform highp sampler2D d; uniform vec2 crop; uniform float on; void main(){ vec2 u=.5+(vUv-.5)*crop; vec3 v=textureLod(c,u,0.).rgb; if(on>.5&&textureLod(d,u,0.).r<=.0601) v=textureLod(a,vUv,0.).rgb; gl_FragColor=vec4(min(v,vec3(12.)),1.); }', { c: { value: null }, a: { value: null }, d: { value: null }, crop: { value: new T.Vector2() }, on: { value: 0 } }); this.lnA = RT(384, 240); this.lnB = RT(384, 240) } return m.lensm }
  lensT() { this.lensM(); return this.lnB.texture }
  shadows(cam) {
    const S = this.opt.shadow, r = this.r, L = G.uSunDir.value, f = G.uCsmFar.value, tan = Math.tan(cam.fov * Math.PI / 360), diag = Math.hypot(1, tan, tan * cam.aspect), up = new T.Vector3(0, 1, 0), rt = new T.Vector3().crossVectors(up, L).normalize(), u2 = new T.Vector3().crossVectors(L, rt), fwd = new T.Vector3(0, 0, -1).applyQuaternion(cam.quaternion), F = this.focus, pos = F || cam.position; let near = 0.05; if (!!F !== !!this.foc) { this.foc = !!F; this.csmAt = null; if (F) { this.farK = f.clone(); f.set(10, 34, 110, 330) } else f.copy(this.farK) }
    // The nearest map is drawn every frame, the others every second, fourth and eighth, and sooner if the view has swung or jumped since.
    const q = this.quick, fr = this.frame, was = this.csmAt ||= [0, 1, 2, 3].map(() => ({ p: new T.Vector3(0, 1e9, 0), f: new T.Vector3() })), jump = !this.have || this.sweep || was[0].p.y > 1e8 || !F && (was[0].p.distanceTo(pos) > 3 || was[0].f.dot(fwd) < .5), due = this.lite ? [1, fr % 3 === 0, fr % 6 === 1, fr % 12 === 5] : [1, fr % 2 === 0, fr % 4 === 1, fr % 8 === 3], doIt = []; let more = 0;
    for (let i = 0; i < 4; i++) {
      const far = f.getComponent(i), W = was[i], go = i === 0 || jump || (more < 2 && (due[i] || !F && W.f.dot(fwd) < .985 || W.p.distanceTo(pos) > far * .06)); if (!go) { near = far * .8; continue } if (i) more++; W.p.copy(pos); W.f.copy(fwd);
      const sl = i ? 1.04 : 1.02, d1 = far, d0 = near, k = diag * diag; let cz = Math.min(d1, (d0 + d1) * .5 * k), rad = Math.sqrt((d1 - cz) ** 2 + d1 * d1 * (k - 1)) * sl; near = far * .8; if (cz >= d1) rad = d1 * Math.sqrt(k - 1) * sl; if (F) { cz = 0; rad = far * 1.03 } G.uCsmC.value[i].set(pos.x, pos.y, pos.z, F ? 1 : 0); rad = Math.ceil(rad * 8) / 8;
      const c = new T.Vector3().copy(pos).addScaledVector(fwd, cz), tx = rad * 2 / S, x = Math.round(c.dot(rt) / tx) * tx, y = Math.round(c.dot(u2) / tx) * tx, z = c.dot(L), back = 260, front = rad + 60;
      const o = this.cams[i]; o.left = -rad; o.right = rad; o.top = rad; o.bottom = -rad; o.near = 0; o.far = back + rad + front; o.updateProjectionMatrix(); const P = new T.Vector3().addScaledVector(rt, x).addScaledVector(u2, y).addScaledVector(L, z + rad + back); o.matrixWorld.makeBasis(rt, u2, L).setPosition(P); o.matrixWorldInverse.copy(o.matrixWorld).invert(); o.matrixWorldAutoUpdate = false;
      G.uCsm.value[i].makeScale(.5, .5, .5).setPosition(.5, .5, .5).multiply(o.projectionMatrix).multiply(o.matrixWorldInverse); G.uCsmTex.value.setComponent(i, tx); doIt.push(i);
    }
    const all = this.shL ||= [], slow = this.shS ||= []; all.length = 0; for (const m of casters) { if (m.userData.sh !== undefined) { if (!m.userData.sh) continue } else { let v = true; for (let p = m; p; p = p.parent) if (!p.visible) { v = false; break } if (!v) continue } all.push(m) }
    r.setRenderTarget(this.shadowRT); r.state.buffers.depth.setMask(true);
    for (const i of doIt) {
      const vx = (i & 1) * S, vy = (i >> 1) * S; this.shadowRT.viewport.set(vx, vy, S, S); this.shadowRT.scissor.set(vx, vy, S, S); this.shadowRT.scissorTest = true; r.setRenderTarget(this.shadowRT); r.clear(false, true, false); q.begin(this.cams[i]); slow.length = 0;
      for (const m of all) { const u = m.userData, n = u.near?.[i]; if (!(u.cascade >= i) || u.from > i || n <= 0) continue; const k = q.on && q.known(m, u.depthMat || m.material.userData.depth, 1); if (k) q.add(k, n ?? -1); else if (!m.frustumCulled || q.F.intersectsObject(m)) slow.push(m) } q.draw(); this.slowly(slow, this.cams[i], i);
    }
  }
  /** A graphics driver finishes each program the first time something is drawn with it, and that can take most of a second. So everything there is gets drawn once, as a dot, while nobody is looking. */
  /** few: that many at a time, one lot to a frame, for when somebody is already playing */
  /** few: only so many at a time, a picture in between (and at full speed as soon as this.rush says so). only(mesh, shadow): what to begin with; the rest is for the next call. rank(mesh): what matters most comes first */
  async prewarm(cam, vmCam, tell = () => { }, few = 0, only = null, rank = null) {
    settle(this.scene); settle(this.vm); settle(this.parts);                 // everything where it belongs first: whether a thing is mirrored is only known once it is in its place, and a left arm remembered as a right one is drawn inside out
    const r = this.r, gl = this.gl, q = this.quick, done = this.warmed ||= new Set(), S = this.waS ||= Object.assign(new T.Scene(), { matrixWorldAutoUpdate: false }), sig = g => { let k = g.index ? g.index.array.BYTES_PER_ELEMENT : 0; for (const n in g.attributes) { const a = g.attributes[n]; k += n + a.itemSize + (a.normalized ? 'n' : '') + (a.isInterleavedBufferAttribute ? 'i' + a.data.stride : a.array?.constructor.name) } return k };
    const list = (from, dep) => { const l = []; for (const m of from) { const M = dep ? m.userData.depthMat || m.material?.userData?.depth : m.material; if (!M || Array.isArray(M) || !m.geometry) continue; if (only && !only(m, dep)) continue; const k = M.uuid + (m.isInstancedMesh ? 'I' : '') + (dep ? 'd' : '') + sig(m.geometry); if (done.has(k)) continue; done.add(k); l.push([m, M]) } return rank ? l.map(e => [rank(e[0]), e]).sort((a, b) => b[0] - a[0]).map(e => e[1]) : l }, all = root => { const l = []; root.traverse(m => { if (m.isMesh || m.isPoints) l.push(m) }); return l };
    const every = () => [[list(all(this.scene)), this.main, cam, 0], [list(all(this.vm)), this.main, vmCam, 0], [list(casters, 1), this.shadowRT, this.cams[0], 1], [list(all(this.vm), 1), this.shadowRT, this.cams[0], 1], [list(all(this.parts)), this.part, cam, 0], [list(all(this.over)), this.part, cam, 0]].filter(j => j[0].length), jobs = every(); if (!jobs.length) return 0;
    const as = (l, f) => { const keep = l.map(([m, M]) => { const g = m.geometry, k = [m.material, m.visible, m.frustumCulled, m.count, g.instanceCount]; m.material = M; m.visible = true; m.frustumCulled = false; if (m.isInstancedMesh) m.count = 1; else if (g.isInstancedBufferGeometry) g.instanceCount = 1; return k }); S.children = l.map(e => e[0]); try { f() } finally { S.children = []; for (let i = l.length - 1; i >= 0; i--) { const m = l[i][0], k = keep[i]; m.material = k[0]; m.visible = k[1]; m.frustumCulled = k[2]; if (m.isInstancedMesh) m.count = k[3]; else if (m.geometry.isInstancedBufferGeometry) m.geometry.instanceCount = k[4] } } };
    /* All of them are handed over at once, and the browser's other threads write them side by side. But each is only finished when something is drawn with it for the first time, one after the other: so that begins with the first of them while the last are still being written. (Whether one is ready is a question that goes to another process and back: never ask after more than one) */
    const P = r.info.programs, B = few || 8, todo = [], t0 = performance.now(), slow = () => few && !this.rush; let t1 = t0; const nap = async (ms = 0) => { while (few && this.halt) await new Promise(f => setTimeout(f, 30)); if (slow()) await new Promise(f => requestAnimationFrame(() => setTimeout(f, 0))); else await new Promise(f => setTimeout(f, ms)); t1 = performance.now() }, tired = () => performance.now() - t1 > (slow() ? this.pace || 3 : 40);
    const add = jobs => { for (const [l, rt, c, slot] of jobs) for (let i = 0; i < l.length; i += B) todo.push([l.slice(i, i + B), rt, c, slot, 0]) }; add(jobs); if (!few) for (const M of Object.values(this.m)) if (M?.isShaderMaterial) { fsMesh.material = M; r.compile(fsScene, fsCam) }
    /* while something is to be seen only a few are asked for ahead: every picture has to queue up behind them */
    let n = 0, k = 0, b = 0, N = jobs.reduce((a, j) => a + j[0].length, 0); const stops = [], px = new Uint8Array(4), how = () => tell(k / N * .7 + b / todo.length * .3), far = () => !few ? 1e9 : this.rush ? 10 : 3;
    /* somebody is about to look from somewhere else: what can be seen from there comes next, and what has come in since. Resolves as soon as that is there */
    if (few) this.sooner = s => new Promise(f => { settle(this.scene); settle(this.vm); settle(this.parts); const l = every(); N += l.reduce((a, j) => a + j[0].length, 0); add(l); const e = todo.splice(b).map(e => [s.rank(e[0][0][0]) || 0, e]).sort((x, y) => y[0] - x[0]); todo.push(...e.map(e => e[1])); stops.push([b + e.filter(e => s.only(e[1][0][0][0])).length, f]) });
    for (let a = 0; a < todo.length; a++) {
      for (let i = stops.length - 1; i >= 0; i--) if (a >= stops[i][0]) stops.splice(i, 1)[0][1]();
      while (b < todo.length && (b <= a || P.length - n < far())) { const e = todo[b++]; r.setRenderTarget(e[1]); as(e[0], () => r.compile(S, e[2])); r.setRenderTarget(null); e[4] = P.length; if (tired()) { how(); await nap() } } const [s, rt, c, slot, up] = todo[a];
      while (n < up && n < P.length) { if (P[n].isReady()) { n++; continue } if (performance.now() - t0 > 90000) break; how(); await nap(4) }
      const v = rt.viewport.clone(), sc = rt.scissorTest; rt.viewport.set(0, 0, 8, 8); rt.scissorTest = false; r.setRenderTarget(rt); r.state.buffers.depth.setMask(true); q.want = true; q.slot = slot; try { as(s, () => r.render(S, c)) } finally { q.want = false; rt.viewport.copy(v); rt.scissorTest = sc; r.setRenderTarget(null) } gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); for (const e of s) this.hot.add(e[1]); k += s.length; how(); if (tired()) await nap() }
    if (few) { this.sooner = null; for (const q of stops) q[1]() } else this.have = false; return N
  }
  /** the first picture from a new place, whether or not the warming up is still going on */
  async soon(s, cam, vmCam) { if (this.sooner) await this.sooner(s); else await this.prewarm(cam, vmCam, undefined, 0, null, s.rank) }
  /** shadows of whatever is new or has changed shape, by three.js itself */
  slowly(list, cam, i) {
    if (this.quick.shy) list = list.filter(m => this.hot.has(m.userData.depthMat || m.material.userData.depth)); if (!list.length) return; const r = this.r, q = this.quick, S = this.shScene ||= Object.assign(new T.Scene(), { matrixWorldAutoUpdate: false }), keep = list.map(m => [m.material, m.visible, m.count]);
    for (const m of list) { m.material = m.userData.depthMat || m.material.userData.depth; m.visible = true; const n = m.userData.near?.[i]; if (n !== undefined) m.count = n } S.children = list; q.want = true; q.slot = 1; r.render(S, cam); q.want = false; list.forEach((m, j) => { const k = keep[j]; m.material = k[0]; m.visible = k[1]; if (k[2] !== undefined) m.count = k[2] }); S.children = [];
  }
  vmShadow(cam) {
    const r = this.r, L = G.uSunDir.value, o = this.vmCam ||= Object.assign(new T.OrthographicCamera(-.66, .66, .66, -.66, 0, 2.6), { matrixAutoUpdate: false, matrixWorldAutoUpdate: false }), rt = V3.crossVectors(UPV, L).normalize().clone(), u2 = new T.Vector3().crossVectors(L, rt), c = new T.Vector3(0, -.07, -.42).applyQuaternion(cam.quaternion).add(cam.position).addScaledVector(L, 1.3); o.matrixWorld.makeBasis(rt, u2, L).setPosition(c); o.matrixWorldInverse.copy(o.matrixWorld).invert(); G.uVmM.value.makeScale(.5, .5, .5).setPosition(.5, .5, .5).multiply(o.projectionMatrix).multiply(o.matrixWorldInverse);
    const list = []; this.vm.traverseVisible(m => { if (m.isMesh && m.material.userData.depth) list.push(m) }); const q = this.quick, slow = []; r.setRenderTarget(this.vmRT); r.state.buffers.depth.setMask(true); r.clear(false, true, false); q.begin(o); for (const m of list) { const k = q.on && q.known(m, m.material.userData.depth, 1); k ? q.add(k) : slow.push(m) } q.draw(); this.slowly(slow, o, -1);
  }
  /** the lamp over what you are doing: at, toward, how wide (cosine), how far, colour; what is in `root` throws its shadow. Nothing: out */
  desk(root, at, to, cos = .3, far = 3, col = null) { if (!root) { this.dk = null; G.uDesk.value.w = 0; return } const c = this.dkCam ||= new T.PerspectiveCamera(2 * Math.acos(cos) * 180 / Math.PI + 2, 1, .06, far); c.position.copy(at); c.up.set(0, 0, 1); if (Math.abs(to.x - at.x) + Math.abs(to.z - at.z) > .02) c.up.set(0, 1, 0); c.lookAt(to); c.fov = Math.min(150, 2 * Math.acos(cos) * 180 / Math.PI + 2); c.far = far; c.updateProjectionMatrix(); c.updateMatrixWorld(); this.dk = root; G.uDesk.value.set(at.x, at.y, at.z, far); const d = to.clone().sub(at).normalize(); G.uDeskD.value.set(d.x, d.y, d.z, cos); if (col) G.uDeskC.value.set(...col); G.uVmM.value.makeScale(.5, .5, .5).setPosition(.5, .5, .5).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse) }
  /** what a light saw that was there for a second: everything between lo and hi, drawn once from far away in the direction d, and kept. Whoever sets G.uFlD.w then has it burnt into the walls */
  sear(d, lo, hi, W, H, more = [], h2 = 0) {
    const r = this.r, L = d.clone().normalize(), rt = new T.Vector3().crossVectors(UPV, L).normalize(), u2 = new T.Vector3().crossVectors(L, rt), a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9], p = new T.Vector3(), box = (lo, hi, a, b) => { for (let i = 0; i < 8; i++) { p.set(i & 1 ? lo.x : hi.x, i & 2 ? lo.y : hi.y, i & 4 ? lo.z : hi.z); [rt, u2, L].forEach((v, k) => { const q = p.dot(v); a[k] = Math.min(a[k], q); b[k] = Math.max(b[k], q) }) } }; box(lo, hi, a, b);
    const all = H + h2, o = new T.OrthographicCamera(a[0], b[0], b[1], a[1], 0, b[2] - a[2] + 4); o.matrixAutoUpdate = o.matrixWorldAutoUpdate = false; o.updateProjectionMatrix(); o.matrixWorld.makeBasis(rt, u2, L).setPosition(new T.Vector3().addScaledVector(L, b[2] + 2)); o.matrixWorldInverse.copy(o.matrixWorld).invert(); G.uFlM.value.makeScale(.5, .5, .5).setPosition(.5, .5, .5).multiply(o.projectionMatrix).multiply(o.matrixWorldInverse); G.uFlD.value.set(L.x, L.y, L.z, G.uFlD.value.w);
    if (!this.flRT) { const t = new T.DepthTexture(W, all, T.UnsignedShortType); t.compareFunction = T.LessEqualCompare; t.minFilter = t.magFilter = T.LinearFilter; this.flRT = new T.WebGLRenderTarget(W, all, { depthTexture: t, depthBuffer: true, format: T.RedFormat, type: T.UnsignedByteType, minFilter: T.NearestFilter, magFilter: T.NearestFilter }) }
    G.uFlT.value = null; const shy = this.quick.shy; this.quick.shy = false; const R = this.flRT, one = (x, y, w, h) => { settle(this.scene); const list = casters.filter(m => { if (m.isInstancedMesh && !m.count) return false; for (let q = m; q; q = q.parent) if (!q.visible) return false; return !!(m.userData.depthMat || m.material.userData.depth) }), near = list.map(m => m.userData.near); list.forEach(m => { m.userData.near = undefined }); R.viewport.set(x, y, w, h); R.scissor.set(x, y, w, h); R.scissorTest = true; r.setRenderTarget(R); r.state.buffers.depth.setMask(true); r.clear(false, true, false); this.slowly(list, o, -1); list.forEach((m, i) => { m.userData.near = near[i] }) }; one(0, 0, W, H); G.uFlA.value.set(H / all, h2 / all, 1 / W, 1 / all);
    more.slice(0, 2).forEach((m, i) => { const c = [1e9, 1e9, 1e9], e = [-1e9, -1e9, -1e9]; box(m.lo, m.hi, c, e); G.uFlQ.value[i].set((b[0] - a[0]) / (e[0] - c[0]), (b[1] - a[1]) / (e[1] - c[1]), (a[0] - c[0]) / (e[0] - c[0]), (a[1] - c[1]) / (e[1] - c[1])); o.left = c[0]; o.right = e[0]; o.top = e[1]; o.bottom = c[1]; o.updateProjectionMatrix(); m.first?.(); one(i * W / 2, H, W / 2, h2) }); r.setRenderTarget(null); this.quick.shy = shy; G.uFlT.value = R.depthTexture; return true;
  }
  /** A mirror. p: rt (its picture), cam (whoever looks out of it), mesh (the glass itself, which is not in its own picture), hide (what else is not). The world is drawn once more, small, the way it is seen from there */
  pane(p, cam) { const r = this.r, c = p.cam, m = [p.mesh, ...(p.hide || [])], v = m.map(o => o.visible), w = p.show?.() || []; for (const o of m) o.visible = false; for (const o of w) o.visible = true; G.uCam.value.setFromMatrixPosition(c.matrixWorld); G.uRes.value.set(p.rt.width, p.rt.height); r.setRenderTarget(p.rt); r.state.buffers.depth.setMask(true); r.setClearColor(0, 1); r.clear(true, true, false); try { this.quick.render(this.scene, c) } finally { m.forEach((o, i) => { o.visible = v[i] }); for (const o of w) o.visible = false; G.uCam.value.copy(cam.position); G.uRes.value.set(this.w, this.h) } }
  /** and the picture for it */ static picture(w, h) { const d = new T.DepthTexture(w, h, T.UnsignedIntType); return RT(w, h, { depthBuffer: true, depthTexture: d }) }
  deskShadow() {
    const r = this.r, o = this.dkCam; if (!this.dkRT) { const n = this.small ? 1024 : 2048, d = new T.DepthTexture(n, n, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; this.dkRT = new T.WebGLRenderTarget(n, n, { depthTexture: d, depthBuffer: true, format: T.RedFormat, type: T.UnsignedByteType, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); G.uVmT.value = d }
    const list = []; this.dk.traverseVisible(m => { if (m.isMesh && m.material.userData.depth && !m.material.userData.nocast) list.push(m) }); const q = this.quick, slow = []; r.setRenderTarget(this.dkRT); r.state.buffers.depth.setMask(true); r.clear(false, true, false); q.begin(o); for (const m of list) { const k = q.on && q.known(m, m.material.userData.depth, 1); k ? q.add(k) : slow.push(m) } q.draw(); this.slowly(slow, o, -1);
  }
  render(cam, vmCam, time) {
    const { r, m, w, h } = this, nf = [cam.near, cam.far], tan = Math.tan(cam.fov * Math.PI / 360), pr = [tan * cam.aspect, tan, 0, 0], hw = this.half.width, hh = this.half.height; r.info.reset(); G.uRes.value.set(w, h); G.uCam.value.copy(cam.position); cam.updateMatrixWorld(); settle(this.scene); settle(this.vm); if (!this.have) this.cnt = 0; const J = Q.taa && !this.still, jn = this.frame % 8 + 1, jx = J ? halton(jn, 2) - .5 : 0, jy = J ? halton(jn, 3) - .5 : 0; G.uFr.value = J ? this.frame % 64 : 0;
    this.scene.matrixWorldAutoUpdate = this.vm.matrixWorldAutoUpdate = false; if (this.noShadow !== true) { this.shadows(cam); this.shade?.tick(cam); if (this.vm.visible && vmCam && this.vmRT) this.vmShadow(cam); if (this.dk) this.deskShadow() }
    G.uPrevC.value = this.prevC.texture; G.uPrevD.value = this.prevD.texture; G.uPrevOn.value = this.have && Q.ssr ? 1 : 0;
    const eC = cam.projectionMatrix.elements, eV = vmCam?.projectionMatrix.elements, nudge = k => { eC[8] += k * jx * 2 / w; eC[9] += k * jy * 2 / h; if (eV) { eV[8] += k * jx * 2 / w; eV[9] += k * jy * 2 / h } }; if (J) nudge(1);
    if (this.panes) for (const p of this.panes) if (p.on && (this.frame + p.k) % (p.every || 1) === 0) this.pane(p, cam);
    r.setRenderTarget(this.main); r.state.buffers.depth.setMask(true); r.setClearColor(0, 1); r.clear(true, true, false); this.quick.render(this.scene, cam);
    const ln = this.lens && this.vm.visible && !this.opt.samples; if (ln) { const u = this.lensM().uniforms, k = this.lensK || .46; u.crop.value.set(k * 1.6 * h / w, k); u.c.value = this.main.texture; u.a.value = this.lnB.texture; u.on.value = 0; this.pass(m.lensm, this.lnA); r.setRenderTarget(this.main); r.state.buffers.depth.setMask(true) }
    if (this.vm.visible && vmCam) { const gl = this.gl; G.uVm.value = this.vmRT ? 2 : 1; gl.depthRange(0, this.vmDepth); this.quick.render(this.vm, vmCam); gl.depthRange(0, 1); G.uVm.value = 0 }
    const D = this.main.depthTexture; m.lin.uniforms.d.value = D; m.lin.uniforms.nf.value.set(...nf); this.pass(m.lin, this.half);
    const dh = this.half.texture, dir = m.blur.uniforms.dir.value; m.blur.uniforms.d.value = dh;
    if (this.opt.ao) { const a = m.ao.uniforms, B_ = this.stands; a.uBn.value = B_?.n || 0; if (B_?.n) { a.uBm.value = B_.m; a.uBh.value = B_.h } a.d.value = dh; a.raw.value = D; a.pr.value.set(...pr); if (vmCam) { const k = Math.tan(vmCam.fov * Math.PI / 360); a.pv.value.set(k * vmCam.aspect, k, 0, 0) } a.px.value.set(1 / hw, 1 / hh); if (this.opt.contact) a.sd.value.copy(G.uSunDir.value).transformDirection(cam.matrixWorldInverse); this.pass(m.ao, this.aoA); m.blur.uniforms.s.value = this.aoA.texture; dir.set(1 / hw, 0); this.pass(m.blur, this.aoB); m.blur.uniforms.s.value = this.aoB.texture; dir.set(0, 1 / hh); this.pass(m.blur, this.aoA) }
    if (this.opt.vol) { const v = m.vol.uniforms; v.d.value = dh; v.iv.value.copy(cam.matrixWorld); v.pr.value.set(...pr); v.cp.value.copy(cam.position); this.pass(m.vol, this.volA); m.blur.uniforms.s.value = this.volA.texture; dir.set(1 / hw, 0); this.pass(m.blur, this.volB); m.blur.uniforms.s.value = this.volB.texture; dir.set(0, 1 / hh); this.pass(m.blur, this.volA) }
    r.setRenderTarget(this.part); r.setClearColor(0, 0); r.clear(true, false, false); this.dhTex = dh; if (this.onParts) this.onParts(dh, hw, hh); r.render(this.parts, cam); if (J) nudge(-1);
    const c = m.comp.uniforms; c.c.value = this.main.texture; c.ao.value = this.aoA.texture; c.vol.value = this.volA.texture; c.part.value = this.part.texture; c.d.value = D; c.dh.value = dh; c.iv.value.copy(cam.matrixWorld); c.pr.value.set(...pr); c.cp.value.copy(cam.position); c.nf.value.set(...nf); c.hp.value.set(1 / hw, 1 / hh); c.useV.value = +this.opt.vol; c.useA.value = +this.opt.ao; c.useC.value = this.opt.contact ? this.fx.contact ?? .62 : 0; this.pass(m.comp, this.compRT);
    let now = this.compRT; if (Q.taa) { const q = m.taa.uniforms, H = this.hisA; this.hisA = this.hisB; this.hisB = H; now = this.hisA; q.c.value = this.compRT.texture; q.h.value = H.texture; q.d.value = D; q.iv.value.copy(cam.matrixWorld); q.pv.value.copy(this.pvp ||= new T.Matrix4()); q.pr.value.set(...pr); q.cp.value.copy(cam.position); q.nf.value.set(...nf); q.px.value.set(1 / w, 1 / h); q.pd.value = this.prevD.texture; q.hp.value.set(1 / hw, 1 / hh); q.jit.value.set(jx, jy); if (vmCam && this.gun) { const V = this.gv ||= { a: new T.Matrix4(), b: new T.Matrix4(), t: [1, 1] }, k = Math.tan(vmCam.fov * Math.PI / 360); V.b.multiplyMatrices(vmCam.matrixWorldInverse, this.gun.matrixWorld); q.gm.value.copy(V.b).invert().premultiply(V.a); q.gp.value.set(k * vmCam.aspect, k, V.t[0], V.t[1]); V.a.copy(V.b); V.t = [k * vmCam.aspect, k] } q.on.value = this.cnt > 0 ? 1 : 0; q.cnt.value = this.cnt; { const R = this.room; if (R) { const b = R.at.matrixWorld, w = this.roomW ||= b.clone(); q.rp.value.copy(b).invert(); q.rm.value.copy(q.rp.value).premultiply(R.fit); q.rp.value.premultiply(w); w.copy(b) } else this.roomW = null; q.rn.value = R ? 1 : 0 } this.pass(m.taa, now); this.cnt++; this.pvp.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse) }
    if (this.lens) { const u = this.lensM().uniforms, k = this.lensK || .46; u.crop.value.set(k * 1.6 * h / w, k); u.c.value = now.texture; u.a.value = this.lnA.texture; u.d.value = D; u.on.value = ln ? 1 : 0; this.pass(m.lensm, this.lnB) }
    let seen = now; if (this.over.children.some(e => e.visible)) { this.zD.value = D; if (Q.taa) { m.same ||= fsMat('uniform sampler2D s; void main(){ gl_FragColor=vec4(textureLod(s,vUv,0.).rgb,1.); }', { s: { value: null } }); m.same.uniforms.s.value = now.texture; seen = this.compRT; this.pass(m.same, seen) } r.setRenderTarget(seen); r.render(this.over, cam) }
    // blur pyramid: feeds the glow, and next frame's rough reflections
    const N = this.mips.length; let src = seen; for (let i = 0; i < N; i++) { const q = m.down.uniforms; q.s.value = src.texture; q.px.value.set(1 / src.width, 1 / src.height); q.first.value = i ? 0 : 1; this.pass(m.down, this.mips[i]); src = this.mips[i] }
    if (Q.ssr) { if (!m.copy) m.copy = fsMat('uniform sampler2D s; void main(){ gl_FragColor=vec4(min(texture2D(s,vUv).rgb,vec3(12.)),1.); }', { s: { value: null } }), m.copyD = fsMat('uniform highp sampler2D s; void main(){ gl_FragColor=vec4(textureLod(s,vUv,0.).r,0.,0.,1.); }', { s: { value: null } }); m.copy.uniforms.s.value = now.texture; this.pass(m.copy, this.prevC); m.copyD.uniforms.s.value = dh; this.pass(m.copyD, this.prevD); G.uPrevVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse) }
    for (let i = N - 1; i > 0; i--) { const q = m.upm.uniforms; q.s.value = this.mips[i].texture; q.px.value.set(1 / this.mips[i].width, 1 / this.mips[i].height); q.k.value = .85; this.pass(m.upm, this.mips[i - 1]) }
    const o = m.tone.uniforms, fx = this.fx, sp = new T.Vector3().copy(G.uSunDir.value).multiplyScalar(1000).add(cam.position).project(cam), fr = new T.Vector3(0, 0, -1).applyQuaternion(cam.quaternion).dot(G.uSunDir.value); o.c.value = seen.texture; o.b.value = this.mips[0].texture; o.d.value = dh; o.exp_.value = this.exposure || .92; o.hurt.value = fx.hurt; o.sat.value = fx.sat; o.pk.value = fx.dark || 0; o.time.value = time; o.asp.value = w / h; o.px.value.set(1 / w, 1 / h); o.soft.value = 0; if (this.opt.dof && fx.ads + fx.blur > .02) { const k = m.soft.uniforms, A = this.nbA ||= RT(hw, hh), B = this.nbB ||= RT(hw, hh); k.c.value = seen.texture; k.d.value = dh; k.asp.value = m.disc.uniforms.asp.value = w / h; k.dofk.value = fx.ads; k.supp.value = fx.blur; this.pass(m.soft, A); m.disc.uniforms.s.value = A.texture; this.pass(m.disc, B); o.nb.value = B.texture; o.soft.value = 1 } if (fx.scope) { const s = fx.scope; o.scp.value.set(s.x, s.y, s.r, s.a); o.scq.value.set(s.sx, s.sy, s.haze, s.open); o.scr.value = s.k } else o.scp.value.w = 0; if (fx.nv) o.nv.value.set(fx.nv.on, fx.nv.gain, fx.nv.glare, fx.nv.grey || 0); else o.nv.value.x = 0; o.sun.value.set(sp.x * .5 + .5, sp.y * .5 + .5); { /* the moon is not warm, and does not dazzle anybody */ const c = G.uSunCol.value; if (c.b > c.r) o.sunc.value.set(.17, .22, .32); else o.sunc.value.set(1, .62, .32) } const ed = Math.max(Math.abs(sp.x), Math.abs(sp.y)); o.sunv.value = fr > 0 ? Math.max(0, Math.min(1, (1.35 - ed) / .5)) * (fx.sun ?? 1) : 0; this.pass(m.tone, this.ldr);
    const f = m.out.uniforms; f.s.value = this.ldr.texture; f.px.value.set(1 / w, 1 / h); f.time.value = time % 100; f.fade.value = fx.fade; f.vcr.value = fx.vcr; f.flash.value = fx.flash; f.rw.value = fx.rw || 0; f.tear.value = fx.tear || 0; this.pass(m.out, null); this.have = true; this.frame++;
  }
}
