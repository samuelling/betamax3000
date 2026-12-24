"""The ring of a steel plate: usage: python3 tools/steel.py -> sounds/ding_*.mp3"""
import numpy as np, subprocess
from scipy.signal import butter, sosfilt
SR=44100; rs=np.random.default_rng(3)
def ding(f0, n, T=2.2, seed=0):
    r=np.random.default_rng(seed); t=np.arange(int(T*SR))/SR; x=np.zeros_like(t)
    # free steel plate: modes, each split in two because no plate is perfectly round, so it beats a little
    for k,(m,a,d) in enumerate([(1,1,.62),(1.73,.55,.50),(2.33,.62,.42),(3.07,.35,.33),(3.91,.42,.27),(4.11,.24,.25),(5.40,.22,.18),(6.30,.20,.15),(7.9,.14,.11),(9.6,.10,.08)]):
        for s in (-1,1):
            f=f0*m*(1+s*r.uniform(.0008,.0030)); x+=a*.5*np.sin(2*np.pi*f*t+r.uniform(0,6.28))*np.exp(-t/(d*r.uniform(.85,1.15)))
    c=np.exp(-t/.0035)*r.normal(0,1,len(t)); c=sosfilt(butter(2,[1500,9000],'band',fs=SR,output='sos'),c); c2=np.exp(-t/.02)*r.normal(0,1,len(t)); c2=sosfilt(butter(2,[300,2200],'band',fs=SR,output='sos'),c2)
    x=x/np.abs(x).max()+1.6*c/np.abs(c).max()*.55+.35*c2/np.abs(c2).max(); x*=np.minimum(1,t/.0006); x*=np.minimum(1,(T-t)/.25); x=np.tanh(x*1.2); x=x/np.abs(x).max()*.86
    raw=(x*32767).astype('<i2').tobytes(); subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-b:a','112k',n],input=raw,check=True)
ding(1130,'sounds/ding_0.mp3',seed=1); ding(1180,'sounds/ding_1.mp3',seed=2); ding(1090,'sounds/ding_2.mp3',seed=5)
