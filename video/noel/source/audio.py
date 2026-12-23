import numpy as np,wave
from scipy.signal import butter,sosfilt
SR=48000;E=20.0;n=int(E*SR);rng=np.random.default_rng(7);mus=np.zeros((n,2));fx=np.zeros((n,2))
def add(b,x,t,g=1,p=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,n-i)]
    if len(x):b[i:i+len(x)]+=np.stack([x*(1-max(0,p)),x*(1+min(0,p))],1)*g
T=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def bell(m,d=1.6):
    t=T(d);h=f(m);return (np.sin(2*np.pi*h*t)*np.exp(-3.2*t)+.5*np.sin(2*np.pi*h*2*t)*np.exp(-5*t)+.28*np.sin(2*np.pi*h*3*t)*np.exp(-8*t)+.16*np.sin(2*np.pi*h*5.4*t)*np.exp(-14*t))*np.minimum(1,t/.002)
def bala(m,d=.6):
    t=T(d);h=f(m);x=np.sin(2*np.pi*h*t)*np.exp(-7*t)+.42*np.sin(2*np.pi*h*3.93*t)*np.exp(-17*t);return np.tanh(1.7*x)*np.minimum(1,t/.0012)+bp(rng.normal(size=len(t)),1500,5000)*np.exp(-90*t)*.12
def big(m,d=4):
    t=T(d);h=f(m);return sum(a*np.sin(2*np.pi*h*k*t+i)*np.exp(-c*t) for i,(k,a,c) in enumerate([(.5,.5,.7),(1,.8,.9),(1.19,.45,1.2),(1.5,.3,1.5),(2,.5,1.8),(2.74,.25,2.6),(3.76,.15,4)]))*np.minimum(1,t/.003)
def pad(ms,d):
    t=T(d);x=sum(np.sin(2*np.pi*f(m)*(1+e)*t+3*e*np.sin(2*np.pi*5*t))+.35*np.sin(4*np.pi*f(m)*(1-e)*t) for m in ms for e in(-.0025,0,.0025));return x*np.minimum(1,t/.15)*np.minimum(1,np.maximum(0,(d-t)/.3))/len(ms)/3
def bass(m,d=.42):t=T(d);return np.tanh(1.8*np.sin(2*np.pi*f(m)*t)+.4*np.sin(4*np.pi*f(m)*t))*np.minimum(1,t/.008)*np.exp(-3*t)
kick=(lambda t:np.sin(2*np.pi*(46*t+95/30*(1-np.exp(-30*t))))*np.exp(-7*t))(T(.4))
clap=(lambda t:bp(rng.normal(size=len(t)),1000,5000)*np.exp(-24*t))(T(.22))
def sleigh():
    t=T(.16);x=bp(rng.normal(size=len(t)),6000,14000)*np.exp(-26*t)*.5+sum(np.sin(2*np.pi*q*t+i)*np.exp(-22*t) for i,q in enumerate((5230,6410,7350,8120)))*.12;return x
B=.5
# 0-4 s : montee scintillante
add(mus,pad((60,64,67,71),4.2),0,.20);add(mus,pad((55,59,62,65),2.2),2,.16)
arp=[72,76,79,84,79,76,83,79,74,79,83,86,83,79,77,74]
for i in range(16):
    add(mus,bell(arp[i],1.1),i*.25,.08+.004*i,.5*(-1)**i)
    if i>3:add(mus,sleigh(),i*.25,.05+.007*i,.3)
t=T(1.9);add(fx,bp(rng.normal(size=len(t)),800,9000)*(t/1.9)**2.6,2.1,.34)
for k in range(8):add(mus,kick,3+k*.125,.10+.035*k)
# 4-20 s : refrain « Vive le vent / Jingle Bells » (J. Pierpont, 1857, domaine public)
M=[(64,1),(64,1),(64,2),(64,1),(64,1),(64,2),(64,1),(67,1),(60,1.5),(62,.5),(64,4),(65,1),(65,1),(65,1.5),(65,.5),(65,1),(64,1),(64,1),(64,.5),(64,.5),(67,1),(67,1),(65,1),(62,1),(60,4)]
q=4.0
for m,d in M:
    add(mus,bell(m+12,1.7),q,.20);add(mus,bell(m+24,.9),q,.055,.3);add(mus,bala(m+12),q,.10,-.3);q+=d*B
CH=[(48,(60,64,67)),(48,(60,64,67)),(48,(60,64,67)),(48,(60,64,67)),(53,(60,65,69)),(48,(60,64,67)),(43,(59,62,65)),(48,(60,64,67))]
for b,(r0,c) in enumerate(CH):
    t0=4+b*2;add(mus,pad(c,2.15),t0,.24)
    for i in range(16):
        u=t0+i*.125;last=b==7 and i>3
        if i%2==0 and not(b==7 and i>8):add(mus,sleigh(),u,.13 if i%4==0 else .085,.35)
        if last:continue
        if i%4==0:add(mus,kick,u,.50)
        if i in(4,12):add(mus,clap,u,.20)
        if i in(0,3,6,8,11,14):add(mus,bass(r0-12+(12 if i==14 else 0)),u,.27)
        if i%4==2 or i%8==7:add(mus,bala(c[(i//2+b)%3]+12),u,.075,.5)
for k,m in enumerate((72,76,79,84,88)):add(mus,bell(m,2.4),18+k*.09,.09)
# cloches et effets
def boom():t=T(1.3);return np.sin(2*np.pi*(36*t+62/12*(1-np.exp(-12*t))))*np.exp(-3.2*t)
def whoosh(d=.7):t=T(d);x=rng.normal(size=len(t));e=np.sin(np.pi*t/d)**2;return (bp(x,300,1500)*(1-t/d)+bp(x,1200,6000)*t/d)*e
def crack(d=1.3):
    t=T(d);x=np.zeros(len(t))
    for _ in range(70):
        i=int(rng.uniform(.05,d-.05)**1.0*SR);l=int(.006*SR);x[i:i+l]+=rng.normal(size=len(x[i:i+l]))*np.exp(-np.arange(len(x[i:i+l]))/60)*rng.uniform(.3,1)
    return bp(x,1500,9000)*np.exp(-1.7*t)
for t0,g in((4,.55),(5,.22),(6,.22),(8,.8),(8.25,.3),(8.5,.3),(9,.3),(9.5,.28),(10,.28),(10.5,.32),(11,.26),(11.5,.26),(12,.45),(12.5,.2),(13,.2),(14,.2),(15.2,.4),(16.5,.14),(17.5,.14)):
    add(fx,boom(),t0,g*.8,rng.uniform(-.4,.4));add(fx,bp(rng.normal(size=int(.35*SR)),120,900)*np.exp(-14*T(.35)),t0,g*.5);add(fx,crack(),t0+.08,g*.9,rng.uniform(-.6,.6))
for t0 in(8,10,12):add(fx,big(60,3.6),t0,.15)
add(fx,whoosh(.7),3.65,.4);add(fx,whoosh(.7),7.65,.5);add(fx,whoosh(.9),11.75,.45);add(fx,whoosh(.6),15,.45)
# moto du Pere Noel
t=T(3.0);rp=62*np.clip(1.15-.28*t,.45,2)+4*np.sin(9*t);ph=2*np.pi*np.cumsum(rp)/SR;m=sum(np.sin(k*ph+.3*k)/k**.8 for k in range(1,8));m=np.tanh(m)*np.minimum(1,t/.25)*np.clip((2.95-t)/.8,0,1);add(fx,bp(m,60,1400),4.0,.085,-.1)
for d in(0,.17):
    h=T(.13);add(fx,(np.sign(np.sin(2*np.pi*415*h))+np.sign(np.sin(2*np.pi*523*h)))*np.minimum(1,h/.01)*np.minimum(1,(.13-h)/.02)*.5,6.55+d,.045)
for s in(.25,5.0,5.16,5.32,5.48,12.8,13.2,13.36,13.52,13.68,15.3,15.65,15.8,16.05,16.3):
    h=T(.14);add(fx,np.sin(2*np.pi*(500*h+2600*h*h))*np.exp(-28*h),s,.17,.2)
en=np.convolve(np.abs(fx).max(1),np.ones(4800)/4800,'same');x=mus*(1-.32*np.clip(en*7,0,1))[:,None]+fx
# reverberation legere
ir=rng.normal(size=(int(1.4*SR),2))*np.exp(-4.2*T(1.4))[:,None]
from scipy.signal import fftconvolve
wet=np.stack([fftconvolve(bp(mus[:,c],300,7000),ir[:,c])[:n] for c in(0,1)],1);x+=wet*.010
k=int(.5*SR);x[-k:]*=np.linspace(1,0,k)[:,None];x=np.tanh(x*1.1);x/=abs(x).max()*1.1
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
