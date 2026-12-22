import numpy as np, cv2, sys
def load(m): a=np.fromfile(f'/home/claude/w/fx/{m}.f32',np.float32); return a.reshape(-1,256,256,7)
fire=np.array([[0,0,0],[.25,.02,0],[1.1,.18,.02],[2.2,.7,.1],[3.2,1.7,.5],[4,3,1.6]],np.float32)
def comp(a,alb,bg=(.62,.50,.42)):       # sun from the right and behind, sky from above
    sun=np.float32([1.9,1.25,.75]); sky=np.float32([.30,.36,.48]); A=a[...,5:6]
    L=(a[...,0:1]*.62+a[...,4:5]*.55)*sun+(a[...,2:3]*.7+a[...,3:4]*.1+.25*A)*sky; h=np.clip(a[...,6]*2.6,0,4.99); i=h.astype(int); f=(h-i)[...,None]; F=fire[i]*(1-f)+fire[np.minimum(i+1,5)]*f
    c=L*np.float32(alb)+F; return c+np.float32(bg)*(1-A)
def sheet(m,alb,fr=(0,2,4,7,11,16,22,30,40,52)):
    a=load(m); r=[np.clip(comp(a[f],alb)/(1+comp(a[f],alb)*.35),0,1)**(1/2.2)*255 for f in fr]; r=[x[...,::-1].astype(np.uint8) for x in r]; h=len(r)//2; return np.vstack([np.hstack(r[:h]),np.hstack(r[h:])])
D=dict(fireball=(.13,.12,.11),burst=(.42,.36,.27),dirt=(.38,.32,.24),splash=(.85,.88,.9),puff=(.6,.58,.55),flame=(.1,.1,.1),plume=(.12,.11,.1))
cv2.imwrite('/tmp/fx.jpg',np.vstack([sheet(m,D[m]) for m in sys.argv[1:]]),[cv2.IMWRITE_JPEG_QUALITY,85])
