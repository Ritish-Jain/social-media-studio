import numpy as np, wave
from pathlib import Path
R=48000; O=Path(__file__).parent/"src"; rng=np.random.default_rng(3)
def save(n,x,peak=.8):
    m=abs(x).max(); x=x/m*peak if m>0 else x
    with wave.open(str(O/n),"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype("<i2").tobytes())
T=lambda d: np.arange(int(d*R))/R
def band(x,a,b): 
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/R); F[(f<a)|(f>b)]=0; return np.fft.irfft(F,len(x))
def bubbles(d,n,lo=300,hi=1100):
    x=np.zeros(int(d*R)+R)
    for _ in range(n):
        l=.05+.09*rng.random(); t=T(l); f=lo+(hi-lo)*rng.random(); s=int(rng.random()*(d-.1)*R); x[s:s+len(t)]+=np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*38)*rng.random()
    return x[:int(d*R)]
def pour(d): t=T(d); n=band(rng.normal(size=len(t)),500,5000)*.5; return (n/abs(n).max()*.5+bubbles(d,int(60*d)))*np.minimum(1,t*30)*np.minimum(1,(d-t)*8)
save("pour.wav",pour(2.4)); save("pour2.wav",pour(1.8)); save("bubbles.wav",bubbles(3.2,45,180,700)); save("drip.wav",pour(2.2)*.6+bubbles(2.2,20)*.6)
t=T(1.3); f=1500-700*t; save("fall.wav",np.sin(2*np.pi*np.cumsum(f+18*np.sin(2*np.pi*6*t))/R)*np.exp(-t*1.2)*np.minimum(1,t*20))
t=T(.18); save("pop.wav",np.sin(2*np.pi*(260*t+1800*t*t))*np.exp(-t*22))
t=T(.5); save("buzz.wav",np.sign(np.sin(2*np.pi*130*t))*np.minimum(1,(.5-t)*12)*((t<.18)|(t>.24)),.5)
t=T(1.0); save("ding.wav",sum(np.sin(2*np.pi*f*np.maximum(0,t-s))*np.exp(-np.maximum(0,t-s)*6)*(t>s) for f,s in((1046,0),(1568,.1))))
def mar(f,d=.6): t=T(d); return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*30))*np.exp(-t*9)*np.minimum(1,t*400)
bpm=116; b=60/bpm; bars=4; x=np.zeros(int(bars*4*b*R)+R); N=lambda m:440*2**((m-69)/12)
def add(s,y,g): i=int(s*b*R); x[i:i+len(y)]+=y*g
ch=[(60,64,67),(57,60,64),(65,69,72),(55,59,62)]; mel=[76,None,79,76,72,None,74,76, 72,None,76,72,69,None,71,72, 77,None,81,77,72,77,None,76, 74,None,79,74,71,74,79,None]
for k,c in enumerate(ch):
    for q in range(8):
        if q%2: [add(k*4+q/2,mar(N(n),.35),.28) for n in c]
        elif q%4==0: add(k*4+q/2,mar(N(c[0]-12),.9),.9)
        h=band(rng.normal(size=int(.05*R)),5000,12000)*np.exp(-T(.05)*70); add(k*4+q/2,h,.10 if q%2 else .05)
for i,m in enumerate(mel):
    if m: add(i/2,mar(N(m)),.55)
L=int(bars*4*b*R); y=x[:L].copy(); y[:R]+=x[L:L+R]; save("music.wav",y,.7)
