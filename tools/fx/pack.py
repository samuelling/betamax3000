# Packs simulated frames into 8x8 sheets: <n>_l.jpg = light from right, left, top;  <n>_a.jpg = opacity, light from behind, heat.
import numpy as np, cv2, sys, json
O='/home/claude/betamax/web/public/a/t/'; S=192; meta={}
w=np.ones((256,256),np.float32); r=np.arange(256)/255.; e=np.clip(np.minimum(r,1-r)/.07,0,1); e=e*e*(3-2*e); w*=e[None,:]; top=np.clip(r/.12,0,1); w*=(top*top*(3-2*top))[:,None]
for m in ('fireball','burst','dirt','splash','puff','flame','plume'):
    a=np.fromfile(f'/home/claude/w/fx/{m}.f32',np.float32).reshape(64,256,256,7); q=np.percentile(a[...,6][a[...,6]>1e-3],99.5) if a[...,6].max()>1e-2 else 1.; W=w*(np.clip((1-r)/.10,0,1)[:,None] if m=='puff' else 1)
    L=np.zeros((S*8,S*8,3),np.uint8); A=L.copy()
    for f in range(64):
        x=a[f]; al=x[...,5]; c=x[...,:5]/np.maximum(al,1e-3)[...,None]; k=np.clip(al*20,0,1)[...,None]
        # carry light values outward past the edge so filtering never picks up black
        cc=c*k; kk=k[...,0].copy(); 
        for s in (5,11,25,61): b=cv2.blur(cc,(s,s)); bw=cv2.blur(kk,(s,s)); z=kk<.5; cc[z]=(b/np.maximum(bw,1e-4)[...,None])[z]; kk[z]=(bw[z]>1e-4)
        h=np.sqrt(np.clip(x[...,6]/q,0,1))*W; al=al*W; y0,x0=(f//8)*S,(f%8)*S; rs=lambda v:np.clip(cv2.resize(v,(S,S),interpolation=cv2.INTER_AREA)*255+.5,0,255)
        L[y0:y0+S,x0:x0+S]=np.dstack([rs(cc[...,2]),rs(cc[...,1]),rs(cc[...,0])]); A[y0:y0+S,x0:x0+S]=np.dstack([rs(h),rs(cc[...,4]),rs(al)])
    J=[cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444,cv2.IMWRITE_JPEG_QUALITY]; cv2.imwrite(O+f'fx_{m}_l.jpg',L,J+[84]); cv2.imwrite(O+f'fx_{m}_a.jpg',A,J+[86]); meta[m]=float(q); print(m,q)
