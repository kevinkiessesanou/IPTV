import numpy as np,wave
from scipy.signal import butter,sosfilt
SR=48000;E=43.0;n=int(E*SR);rng=np.random.default_rng(1);mus=np.zeros((n,2));fx=np.zeros((n,2))
def add(b,x,t,g=1,p=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:n-i]
    if len(x)>0:b[i:i+len(x)]+=np.stack([x*(1-max(0,p)),x*(1+min(0,p))],1)*g
T=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
kick=(lambda t:np.sin(2*np.pi*(45*t+90/28*(1-np.exp(-28*t))))*np.exp(-7*t))(T(.45))
hat=(lambda t:bp(rng.normal(size=len(t)),7000,15000)*np.exp(-60*t))(T(.08))
clap=(lambda t:bp(rng.normal(size=len(t)),900,4500)*np.exp(-22*t))(T(.25))
def pluck(m,d=.5):t=T(d);return sum(np.sin(2*np.pi*f(m)*k*t+.3*k)/k**1.6*np.exp(-(5+3*k)*t) for k in range(1,6))
def bala(m,d=.6):
    t=T(d);h=f(m);x=np.sin(2*np.pi*h*t)*np.exp(-7*t)+.42*np.sin(2*np.pi*h*3.93*t)*np.exp(-17*t)+.16*np.sin(2*np.pi*h*9.2*t)*np.exp(-40*t);return np.tanh(1.7*x)*np.minimum(1,t/.0012)+bp(rng.normal(size=len(t)),1500,5000)*np.exp(-90*t)*.12
shk=(lambda t:bp(rng.normal(size=len(t)),4500,11000)*np.sin(np.pi*np.minimum(1,t/.07))*np.exp(-28*t))(T(.12))
MEL=[[69,None,72,74,None,76,None,74,72,None,69,None,67,69,None,None],[65,None,69,72,None,74,None,72,69,None,67,None,65,67,None,None],[72,None,76,79,None,81,None,79,76,None,74,None,72,74,None,76],[67,None,71,74,None,76,74,None,71,None,69,None,67,None,71,None]]
def pad(ms,d):
    t=T(d);x=sum(np.sin(2*np.pi*f(m)*(1+e)*t)+.3*np.sin(4*np.pi*f(m)*(1-e)*t) for m in ms for e in(-.002,.002));return x*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.3)/len(ms)/2
def bass(m,d):t=T(d);return np.tanh(1.8*np.sin(2*np.pi*f(m)*t)+.4*np.sin(4*np.pi*f(m)*t))*np.minimum(1,t/.01)*np.exp(-2.5*t)
B=60/112;CH=[(57,60,64,67),(53,57,60,64),(60,64,67,71),(55,59,62,67)];bar=0;t=0
while t<E-1:
    c=CH[bar%4];quiet=t<6.0 or 31.9<t<33.9;add(mus,pad(c,4*B+.2),t,.16)
    for i in range(16):
        q=t+i*B/4
        if i%2==0 or i%8==3:add(mus,bala(c[(i*3//2)%4]),q,.075,.55*(-1)**i)
        if MEL[bar%4][i] and t>1:add(mus,bala(MEL[bar%4][i]+(12 if (bar//4)%2 else 0)),q,.13 if not quiet else .1,-.2)
        if t>3.5:add(mus,shk,q,.05 if i%4 else .09,-.45)
        if not quiet:
            if i%4==0:add(mus,kick,q,.55)
            if i%4==2:add(mus,hat,q,.16,.3)
            if i in(4,12):add(mus,clap,q,.22)
            if i in(0,3,6,10,14):add(mus,bass(c[0]-24,.3),q,.3)
    t+=4*B;bar+=1
def whoosh(d=.7):t=T(d);x=rng.normal(size=len(t));e=np.sin(np.pi*t/d)**2;return (bp(x,300,1500)*(1-t/d)+bp(x,1200,6000)*t/d)*e
def boom():t=T(1.2);return np.sin(2*np.pi*(38*t+60/12*(1-np.exp(-12*t))))*np.exp(-3.5*t)
def pop():t=T(.14);return np.sin(2*np.pi*(500*t+2600*t*t))*np.exp(-28*t)
def ding(m):t=T(1.4);return (np.sin(2*np.pi*f(m)*t)+.4*np.sin(2*np.pi*f(m)*2.76*t)*np.exp(-6*t))*np.exp(-3*t)
add(fx,boom(),0,.7);add(fx,whoosh(2.1),4.1,.6);add(fx,whoosh(1.2),7.8,.3);add(fx,whoosh(1.6),32.9,.55)
for s in(6.4,9.7,12.0,19.1,22.2,26.2):add(fx,whoosh(.45),s-.1,.4,-.4);add(fx,pop(),s+.22,.35)
for s in(.2,.6,4.7,4.9,5.1,6.1,9.4,12.1,15.7,18.8,23.5,35,35.3,35.6,35.8,36.0,36.2,37.9,38.3,38.7):add(fx,pop(),s,.24,.3)
for s in(9.7,19.1):add(fx,ding(81),s+.25,.14);add(fx,ding(76),s+.4,.14)
for k,m in enumerate((72,76,79,84)):add(fx,ding(m),26.6+k*.09,.17);add(fx,ding(m),38.8+k*.08,.12)
add(fx,whoosh(.8),27.6,.4);add(fx,boom(),27.8,.65);add(fx,boom(),37.5,.6);add(fx,whoosh(.7),37.2,.5)
# moteur discret pendant le trajet + ambiance de rue
t=np.arange(n)/SR;dr=np.clip((t-6.4)/1.5,0,1)*np.clip((27-t)/1.2,0,1);rpm=46+9*np.sin(.7*t)+6*np.sin(1.9*t+1);ph=2*np.pi*np.cumsum(rpm)/SR;eng=sum(np.sin(k*ph)/k for k in(1,2,3,4,6))*.05*dr;amb=sosfilt(butter(2,[250,1400],'band',fs=SR,output='sos'),rng.normal(size=n))*.02*np.clip((37.4-t)/1,0,1);amb2=np.stack([eng+amb,eng+np.roll(amb,900)],1)
en=np.convolve(np.abs(fx).max(1),np.ones(4800)/4800,'same');x=mus*(1-.45*np.clip(en*8,0,1))[:,None]+fx+amb2
k=int(.6*SR);x[-k:]*=np.linspace(1,0,k)[:,None];x=np.tanh(x*1.1);x/=abs(x).max()*1.1
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
