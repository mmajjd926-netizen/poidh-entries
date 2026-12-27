"""Original backing track, synthesised here from sine/noise only. 120 BPM, 14.5 s, 48 kHz stereo."""
import numpy as np, wave
SR=48000; D=14.5; N=int(SR*D); B=.5
rng=np.random.default_rng(7); mix=np.zeros((N+SR*2,2))
def add(x,t,g=1,pan=0.):
    i=int(t*SR); x=x[:len(mix)-i]
    mix[i:i+len(x),0]+=x*g*(1-max(pan,0)); mix[i:i+len(x),1]+=x*g*(1+min(pan,0))
def T(d): return np.arange(int(SR*d))/SR
def kick():
    t=T(.32); return np.sin(2*np.pi*(48*t+ (150-48)/28*(1-np.exp(-28*t))))*np.exp(-9*t)
def hp(x,a=.86):
    y=np.zeros_like(x); y[1:]=x[1:]-a*x[:-1]; return y
def clap():
    t=T(.2); e=sum(np.where(t>=d,np.exp(-60*(t-d)),0) for d in(0,.011,.022))+np.exp(-22*t)*.6
    return hp(rng.standard_normal(len(t)))*e*.32
def hat(op=False):
    t=T(.16 if op else .05); return hp(hp(rng.standard_normal(len(t))))*np.exp(-(22 if op else 80)*t)*.16
def note(m): return 440*2**((m-69)/12)
def pluck(m,d=.45):
    t=T(d); f=note(m); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-9*t)+.2*np.sin(6*np.pi*f*t)*np.exp(-16*t))*np.exp(-7*t)*(1-np.exp(-400*t))
def bass(m,d):
    t=T(d); f=note(m); return np.tanh(1.8*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)))*(1-np.exp(-200*t))*np.minimum(1,(d-t)*40)
# Am F C G, one chord per second; first 1.5 s is drums and riser, full groove from 2.0
ch=[(45,(57,60,64,69)),(41,(57,60,65,69)),(48,(55,60,64,67)),(43,(55,59,62,67))]
for b in range(29):
    t=b*B
    if t>=D-.05: break
    intro=t<1.5
    if t<1.5 or t>=2: add(kick(),t,.85)
    if b%2 and t>=2: add(clap(),t,.8)
    for k in range(2):
        if t>=2 or k: add(hat(k==1 and b%4==3),t+k*B/2,.8,.25)
    if t>=2:
        r,c=ch[int((t-2)//1)%4]
        add(bass(r-12+12*(r<43),.2),t,.30); add(bass(r-12+12*(r<43),.17),t+.25,.24)
        for k,s in enumerate((0,2,1,3)):
            if (b*4+k)%8 in(0,3,4,6,7): add(pluck(c[s]+12),t+k*.125,.17,(-.4,.4)[k%2])
# riser into the rewind and an impact on 2.0
t=T(.5); add(hp(rng.standard_normal(len(t)))*(t/.5)**2*.25,1.5); add(kick(),2.0,.4)
# last hit rings out
for m in(57,64,69,72): add(pluck(m,1.2),13.5,.2)
x=mix[:N]; fo=int(.25*SR); x[-fo:]*=np.linspace(1,0,fo)[:,None]
x=np.tanh(x*1.1); x/=abs(x).max()/.89
w=wave.open("music.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
