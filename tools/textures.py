# Packs textures for the web: base colour (occlusion folded in), and normal.xy + roughness in one 4:4:4 JPEG.
# usage: python3 tools/textures.py    (after tools/pack.mjs)
import cv2, numpy as np, json, os, sys, subprocess
from multiprocessing import Pool
cv2.setNumThreads(1)
T='assets/tex/'; OUT='public/a/t/'; os.makedirs(OUT, exist_ok=True)
J444=[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
J420=[cv2.IMWRITE_JPEG_QUALITY,87]
def j4(s): return J444 if s>512 else [cv2.IMWRITE_JPEG_QUALITY,75]+J444[2:]          # small ones are props: they can take harder squeezing
def j2(s): return J420 if s>512 else [cv2.IMWRITE_JPEG_QUALITY,80]
def rd(f): return cv2.imread(f, cv2.IMREAD_UNCHANGED)
def rs(a,s):
    h,w=a.shape[:2]; k=min(1.0,s/max(h,w)); return a if k>=1 else cv2.resize(a,(max(4,round(w*k)),max(4,round(h*k))),interpolation=cv2.INTER_AREA)
def bleed(a):                       # colour under transparent texels, so mips do not go dark at leaf edges
    m=(a[...,3]>40).astype(np.float32); c=a[...,:3].astype(np.float32); acc=c*m[...,None]; w=m.copy(); out=acc.copy(); ow=w.copy()
    for k in (3,7,15,31,63,127):
        b=cv2.blur(acc,(k,k)); bw=cv2.blur(w,(k,k)); z=ow<=1e-3; out[z]=b[z]; ow[z]=bw[z]
    a=a.copy(); a[...,:3]=np.clip(out/np.maximum(ow,1e-3)[...,None],0,255); return a
def base(src,ao,size,out,alpha=None,ak=.7):
    a=rd(src)
    if a.ndim==2: a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)
    if a.dtype!=np.uint8: a=(a/257).astype(np.uint8)
    has=a.shape[2]==4 and a[...,3].min()<250
    a=rs(a,size)
    if not has and a.shape[2]==4: a=a[...,:3]
    if ao:
        o=rd(ao); o=o[...,2] if o.ndim==3 else o; o=cv2.resize(o,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)/255
        a[...,:3]=np.clip(a[...,:3]*(o[...,None]**ak),0,255)
    if has: cv2.imwrite(OUT+out+'.webp',bleed(a),[cv2.IMWRITE_WEBP_QUALITY,86]); return out+'.webp'
    cv2.imwrite(OUT+out+'.jpg',a,j2(size)); return out+'.jpg'
def nr(src,rm,size,out,rf=1.,ch=1):
    n=rs(rd(src)[...,:3],size); v=n[...,::-1].astype(np.float32)/127.5-1; v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-4)
    r=np.full(n.shape[:2],rf*255,np.float32)
    if rm: o=rd(rm); o=o[...,ch] if o.ndim==3 else o; r=cv2.resize(o,(n.shape[1],n.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)*rf
    o=np.dstack([r,(v[...,1]*.5+.5)*255,(v[...,0]*.5+.5)*255]); cv2.imwrite(OUT+out+'.jpg',np.clip(o+.5,0,255).astype(np.uint8),j4(size)); return out+'.jpg'
def ph(i):                         # a material scan from Poly Haven, the first time it is asked for
    d='work/tex_ph/'; os.makedirs(d,exist_ok=True)
    for k,names in (('d',('Diffuse','diff','Color','col1')),('n',('nor_gl',)),('arm',('arm','AO'))):
        f=f'{d}{i}_{k}.jpg'
        if os.path.exists(f): continue
        j=json.loads(subprocess.run(['curl','-sSL',f'https://api.polyhaven.com/files/{i}'],capture_output=True,check=True).stdout); n=next(q for q in names if q in j); subprocess.run(['curl','-sSL','--fail','-o',f,j[n]['1k']['jpg']['url']],check=True)
    return d+i
def car(src,rm,size,out):          # paint to grey with a mask, so one car can be many colours: _n is [paint, metal, roughness]
    a=rs(rd(src)[...,:3],size).astype(np.float32)/255; mx,mn=a.max(2),a.min(2); s=(mx-mn)/np.maximum(mx,1e-3); st=lambda x,p,q: (lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1)); m=st(s,.22,.45)*st(mx,.015,.05); ref=np.percentile(mx[m>.5],88) if (m>.5).mean()>.05 else 1.
    g=np.clip(mx/ref,0,1.15)[...,None]*.80; c=a*(1-m[...,None])+g*m[...,None]; r=cv2.resize(rd(rm)[...,:3],(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+out+'.jpg',np.clip(c*255,0,255).astype(np.uint8),J420); q=out[:-2]+'_n.jpg'; cv2.imwrite(OUT+q,rs(np.dstack([r[...,1],r[...,0],(m*255).astype(np.uint8)]),512),j4(512)); return out+'.jpg'
def job(j):
    k,d=j
    try:
        if d['kind']=='car': return k,car(d['src'],d['rm'],d['size'],k)
        if d['kind']=='base': return k,base(d['src'],d.get('ao'),d['size'],k)
        return k,nr(d['src'],d.get('rm'),d['size'],k,d.get('rf',1.))
    except Exception as e: return k,'ERR '+str(e)
if __name__=='__main__':
    jobs=json.load(open('work/textures.json'))
    for i,s in {'hessian_230':1024,'green_metal_rust':1024,'rusty_metal_02':512,'wood_planks_grey':1024,'pine_bark':512,'asphalt_02':1024,'concrete_floor_worn_001':512}.items():
        jobs['tile_'+i+'_b']=dict(kind='base',src=T+i+'_d.jpg',ao=T+i+'_arm.jpg',size=s); jobs['tile_'+i+'_n']=dict(kind='nr',src=T+i+'_n.jpg',rm=T+i+'_arm.jpg',size=s)
    for i,s in {'wood_floor_worn':1024,'painted_plaster_wall':512,'floor_tiles_06':512,'curly_teddy_checkered':512}.items(): t=ph(i); jobs['tile_'+i+'_b']=dict(kind='base',src=t+'_d.jpg',ao=t+'_arm.jpg',size=s); jobs['tile_'+i+'_n']=dict(kind='nr',src=t+'_n.jpg',rm=t+'_arm.jpg',size=s)
    with Pool(2) as p: res=dict(p.imap_unordered(job,list(jobs.items()),4))
    print([v for v in res.values() if v.startswith('ERR')]); res.update({k[:-2]+'_n':k[:-2]+'_n.jpg' for k,d in jobs.items() if d['kind']=='car'})
    res['plants_b']='plants_b.webp'; res['plants_n']='plants_n.jpg'       # tools/forge/plants.py
    # ground layers, stacked: dry, wet, ripples, wrack pebbles, dune grass litter
    L=['coast_sand_01','damp_beach_sand','aerial_beach_01','coast_sand_rocks_02','withered_grass']; A=[];N=[];H=[]
    for i in L:
        a=rs(rd(T+i+'_d.jpg'),1024)[...,:3]; n=rs(rd(T+i+'_n.jpg'),1024)[...,::-1].astype(np.float32)/127.5-1; n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-4); m=rs(rd(T+i+'_arm.jpg'),1024)
        h=rs(rd(T+i+'_h.jpg'),1024) if os.path.exists(T+i+'_h.jpg') else cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
        if h.ndim==3: h=h[...,0]
        h=h.astype(np.float32); lo,hi=np.percentile(h,[1,99]); h=np.clip((h-lo)/(hi-lo),0,1)*255
        A.append(a); N.append(np.dstack([m[...,1],(n[...,1]*.5+.5)*255,(n[...,0]*.5+.5)*255])); H.append(np.dstack([np.zeros_like(h),m[...,2],h])); print(i,a.reshape(-1,3).mean(0)[::-1].round())
    for k,s,q in (('ground_a',A,J420),('ground_n',N,J444),('ground_h',H,[cv2.IMWRITE_JPEG_QUALITY,72,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])):
        cv2.imwrite(OUT+k+'.jpg',np.vstack(s).clip(0,255).astype(np.uint8),q); res[k]=k+'.jpg'
    # soldiers
    orm=rd(T+'trooper_orm.png'); nm=rd(T+'trooper_n.png')[...,:3]; orm=cv2.resize(orm,(4096,4096),interpolation=cv2.INTER_LINEAR)
    def skin(sl,size,tag):
        for t in ('cape','texas'):
            if tag=='fp' and t=='texas': continue
            a=rd(T+f'trooper_{t}_d.png')[sl][...,:3]; a=cv2.resize(a,size,interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+f'tr_{t}_{tag}.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,88]); res[f'tr_{t}_{tag}']=f'tr_{t}_{tag}.jpg'
        n=cv2.resize(nm[sl],size,interpolation=cv2.INTER_AREA).astype(np.float32)[...,::-1]/127.5-1; n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-4); o=cv2.resize(orm[sl],size,interpolation=cv2.INTER_AREA)
        cv2.imwrite(OUT+f'tr_n_{tag}.jpg',np.clip(np.dstack([o[...,1],(n[...,1]*.5+.5)*255,(n[...,0]*.5+.5)*255])+.5,0,255).astype(np.uint8),J444); res['tr_n_'+tag]=f'tr_n_{tag}.jpg'
        q=cv2.resize(np.dstack([np.zeros_like(o[...,0]),o[...,2],o[...,0]]),(size[0]//2,size[1]//2),interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+f'tr_o_{tag}.jpg',q,J444); res['tr_o_'+tag]=f'tr_o_{tag}.jpg'   # R metal, G ao
    print('orm channel means (BGR)',orm.reshape(-1,3).mean(0))
    skin(np.s_[:,:],(2048,2048),'w')
    for k in ('at4','pistol','frag','fifty','clacker','quad','m7','holo','glove','sleeve','shingle','roof','clap','brick','shell'):               # painted by tools/forge straight into public/a/t
        for q in 'bn': assert os.path.exists(OUT+f'{k}_{q}.jpg'), k; res[f'{k}_{q}']=f'{k}_{q}.jpg'
    a=rd(T+'lcac_ao.png'); a=a if a.ndim==2 else a[...,0]; cv2.imwrite(OUT+'lcac_ao.jpg',rs(a,2048),[cv2.IMWRITE_JPEG_QUALITY,80]); res['lcac_ao']='lcac_ao.jpg'
    res['gi']='gi.png'                                                     # tools/gi.mjs
    json.dump(res,open('public/a/textures.json','w')); print(len(res),'textures', round(sum(os.path.getsize(OUT+f) for f in os.listdir(OUT))/1e6,1),'MB')
