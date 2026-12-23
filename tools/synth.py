# The deck's own noises, made from scratch: python3 tools/synth.py  -> sounds/*.mp3
import numpy as np, subprocess, wave, os
SR=44100; rng=np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def bp(x,f0,f1,q=2.2):
    y=np.zeros_like(x); lo=ba=0.0; f=np.geomspace(f0,f1,len(x)); k=2*np.sin(np.pi*np.minimum(f,9000)/SR); d=1/q
    for i in range(len(x)):
        lo+=k[i]*ba; hi=x[i]-lo-d*ba; ba+=k[i]*hi; y[i]=ba
    return y
def lp(x,fc):
    a=1-np.exp(-2*np.pi*fc/SR); y=np.zeros_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def save(n,l,r=None,g=.89):
    r=l if r is None else r; m=max(np.abs(l).max(),np.abs(r).max()); x=np.stack([l,r],1)/m*g; p=f'/tmp/{n}.wav'
    with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-b:a','128k',f'sounds/{n}.mp3'],check=True)
# through the air and into somebody: rises, bends, stops dead
d=.95; T=t(d); u=T/d; n=rng.standard_normal(len(T)); e=u**2.6*(1-np.clip((u-.965)/.035,0,1)); L=bp(n,170,3300)*e; R=bp(np.roll(n,900),150,3000)*e; f=70+190*u**2; s=np.sin(2*np.pi*np.cumsum(f)/SR)*e*.9; c=np.zeros_like(T); i=int(.965*len(T)); k=t(.03); c[i:i+len(k)]=(np.exp(-k*160)*np.sin(2*np.pi*88*k)*2.2)[:len(c)-i]; save('whoosh',L*1.3+s+c,R*1.3+s+c)
# a round coming home into the magazine: a breath drawn in, then brass and spring
T=t(.30); a=int(.075*SR); x=np.zeros_like(T); q=rng.standard_normal(a); q=q-lp(q,2600); x[:a]+=q*(np.arange(a)/a)**2.4*.55; k=T[:len(T)-a]; cl=sum(v*np.exp(-k*w)*np.sin(2*np.pi*f*k+p) for f,v,w,p in [(3160,.9,75,0),(4720,.6,95,1),(6480,.4,130,2),(2090,.55,60,.4),(178,1.5,46,0),(96,1.1,38,0)]); x[a:]+=cl; x[a:a+130]+=rng.standard_normal(130)*np.exp(-np.arange(130)/40)*1.1; save('catch',x,np.roll(x,14))
# somebody has looked up: two strings a half step apart, bowed hard and choked
T=t(.85); v=1+.004*np.sin(2*np.pi*6.1*T); x=np.zeros_like(T); y=np.zeros_like(T)
for f,g in [(622.25,1),(659.3,.95),(311.1,.5),(1318.5,.22)]:
    for h in range(1,9): x+=g/h**1.15*np.sin(2*np.pi*np.cumsum(f*h*v)/SR+h*1.7); y+=g/h**1.15*np.sin(2*np.pi*np.cumsum(f*1.003*h*v)/SR+h*.6)
e=np.minimum(T/.012,1)*np.exp(-np.maximum(T-.10,0)*6.5); b=bp(rng.standard_normal(len(T)),1900,1500,3)*.6; save('notice',(lp(x,5200)+b)*e,(lp(y,5200)+b)*e,.7)
# the capstan lets go
T=t(.62); u=T/.62; f=520*np.exp(-u*3.4)+26; ph=2*np.pi*np.cumsum(f)/SR; x=(np.sign(np.sin(ph))*.22+np.sin(ph)*.6+np.sin(ph*2.01)*.25)*np.exp(-u*1.7); m=bp(rng.standard_normal(len(T)),2600,130,1.6)*np.exp(-u*2.2)*.9; k=np.exp(-T*70)*np.sin(2*np.pi*120*T)*1.4; save('tape_stop',lp(x,2600)+m+k,lp(np.roll(x,40),2600)+m+k,.8)
# and takes up the slack
T=t(.75); u=T/.75; f=60+560*(1-np.exp(-u*4)); ph=2*np.pi*np.cumsum(f)/SR; x=(np.sin(ph)*.5+np.sign(np.sin(ph*.5))*.12)*np.minimum(1,u*3)*np.exp(-np.maximum(u-.5,0)*5); m=bp(rng.standard_normal(len(T)),180,3400,1.4)*np.minimum(1,u*4)*np.exp(-np.maximum(u-.35,0)*4.5); k=np.exp(-T*60)*np.sin(2*np.pi*140*T)*1.2; save('tape_go',lp(x,3200)+m+k,lp(np.roll(x,31),3200)+m+k,.8)
print('made', [f for f in ['whoosh','catch','notice','tape_stop','tape_go']])
