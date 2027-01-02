"""Makes an oil painting out of a picture of the game: what hangs in the house (src/painting.js).
   python3 tools/paint.py picture.png x0 y0 x1 y1 public/a/h/pt_name.webp    (the piece to take; 403 x 643 has the shape of the frame)
   Patches of one colour (a filter after Kuwahara: every spot takes the colour of its calmest neighbourhood), strokes that follow the edges, a canvas under it, darker towards the frame."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
def kuwahara(im, r=5, q=8, n=8):
    # generalized: eight soft sectors, each pixel takes the colour of the calmest ones round it
    H,W,_=im.shape; yy,xx=np.mgrid[-r:r+1,-r:r+1]; d=np.hypot(xx,yy); a=np.arctan2(yy,xx); g=np.exp(-d**2/(2*(r*.5)**2))*(d<=r+.3)
    num=np.zeros_like(im); den=np.zeros((H,W,1))
    for k in range(n):
        c=2*np.pi*k/n; da=np.abs((a-c+np.pi)%(2*np.pi)-np.pi); w=g*np.clip(1-da/(2*np.pi/n*.9),0,1); w[r,r]=g[r,r]/n; w/=w.sum()
        m=np.stack([nd.convolve(im[...,i],w,mode='nearest') for i in range(3)],-1); s=np.stack([nd.convolve(im[...,i]**2,w,mode='nearest') for i in range(3)],-1)-m**2
        v=np.sqrt(np.clip(s.sum(-1,keepdims=True),0,None)); o=1/(1+(255*v/ q)**4); num+=m*o; den+=o
    return num/den
def strokes(im, L=14, seed=3):
    g=nd.gaussian_filter(im.mean(-1),1.2); gx=nd.sobel(g,1); gy=nd.sobel(g,0); s=4.5; E=nd.gaussian_filter(gx*gx,s); F=nd.gaussian_filter(gx*gy,s); G=nd.gaussian_filter(gy*gy,s)
    th=.5*np.arctan2(2*F,E-G)+np.pi/2; c=np.sqrt((E-G)**2+4*F*F)/(E+G+1e-6); th=np.where(c<.12,.35+.5*nd.gaussian_filter(np.random.default_rng(seed).normal(size=g.shape),26)*26,th)
    vx,vy=np.cos(th),np.sin(th); rng=np.random.default_rng(seed); n=nd.gaussian_filter(rng.random(g.shape),.9); H,W=g.shape; yy,xx=np.mgrid[0:H,0:W].astype(float); acc=n.copy(); k=1
    for sg in (1,-1):
        x,y=xx.copy(),yy.copy()
        for i in range(L):
            X=np.clip(np.rint(x).astype(int),0,W-1); Y=np.clip(np.rint(y).astype(int),0,H-1); x=x+sg*vx[Y,X]; y=y+sg*vy[Y,X]; acc+=nd.map_coordinates(n,[y,x],order=1,mode='nearest'); k+=1
    acc/=k; acc=(acc-acc.mean())/acc.std(); return np.clip(acc,-2.5,2.5)
def paint(src, box, out, warm=(1.03,1.0,.90), sat=1.25, size=(384,612), con=1.08):
    im=Image.open(src).convert('RGB').crop(box); im=im.resize((size[0]*3//2,size[1]*3//2),Image.LANCZOS); a=(np.asarray(im)/255.)
    a=kuwahara(a,7,7); a=kuwahara(a,4,9); st=strokes(a)
    l=a.mean(-1,keepdims=True); a=l+(a-l)*sat; a=(a-.5)*con+.49; a*=np.array(warm); a=a*(1+.045*st[...,None])
    # laid on in two thicknesses, and a canvas under it
    H,W=l.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; wv=.5+.25*(np.sin(xx*2*np.pi/3.1)+np.sin(yy*2*np.pi/3.1)); a*=(.985+.03*wv[...,None])
    d=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy)); a*=(1-.28*np.exp(-d/26.))[...,None]
    o=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).resize(size,Image.LANCZOS); o.save(out,quality=84,method=6); return o
if __name__ == '__main__': paint(sys.argv[1], tuple(map(int, sys.argv[2:6])), sys.argv[6])
