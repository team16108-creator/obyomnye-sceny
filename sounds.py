import numpy as np,wave
sr=48000;N=int(25.12*sr);A=np.zeros(N);r=np.random.default_rng(2)
def add(t,x,v=1.):
    i=int(t*sr);x=x[:max(0,N-i)];A[i:i+len(x)]+=x*v
def T(d):return np.arange(int(d*sr))/sr
def bp(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);return np.fft.irfft(X,len(x))
def nz(d,lo,hi):
    y=bp(r.standard_normal(int(d*sr)),lo,hi);return y/np.abs(y).max()
def thud(f=70,d=.3):
    t=T(d);return np.sin(2*np.pi*(f*t+f*.05*(1-np.exp(-t*30))))*np.exp(-t*16)+.45*nz(d,150,2200)*np.exp(-t*45)
def paper(d=.16):
    t=T(d);return nz(d,1500,9000)*np.sin(np.pi*t/d)**.7*(.5+.5*np.abs(bp(r.standard_normal(len(t)),5,90))/1e-9**0)
def click():t=T(.03);return nz(.03,1500,8000)*np.exp(-t*220)
add(8.32,click(),.5);add(8.44,click(),.3)
add(8.68,thud(62,.4),.75);add(9.02,thud(95,.3),.45)
add(10.0,paper(.5)*.5,.12)
for i in range(64):
    p=paper(.13);add(10.75-.1+2.6*((i+.5)/64)**.85,p/np.abs(p).max(),.07+.05*r.random())
for k in range(24):add(10.6+k*.115,click(),.10)
for t in(13.75,14.88):p=nz(.3,250,2500)*np.sin(np.pi*T(.3)/.3)**2;add(t,p,.12)
add(14.1,thud(110,.22),.45);add(15.1,thud(105,.22),.5)
add(14.56,nz(.22,300,4000)*np.exp(-T(.22)*14),.18);x=nz(.7,900,8000)*np.exp(-T(.7)*4.5);add(15.48,x,.26)
add(16.06,nz(.25,500,6000)*np.sin(np.pi*T(.25)/.25),.16)
t=T(1.8);u=t/1.8;f=np.interp(t,[0,.35,.8,1.05,1.8],[85,150,125,62,52]);ph=np.cumsum(f)/sr;e=(np.mod(ph,1)*2-1)+.6*(np.mod(ph*2.01,1)*2-1)+.35*r.standard_normal(len(t));e=bp(e*(.6+.4*np.sin(2*np.pi*ph*.5)),90,1500);e/=np.abs(e).max();add(16.2,e*np.interp(t,[0,.1,.9,1.1,1.6,1.8],[0,1,.9,.45,.4,0]),.24)
add(17.02,nz(.2,1800,5000)*np.sin(np.pi*T(.2)/.2),.10)
for k in range(18):add(20.2+k*.053,click(),.14)
t=T(.7);add(21.15,(np.sin(2*np.pi*2093*t)+.5*np.sin(2*np.pi*4190*t))*np.exp(-t*7),.09)
add(21.3,thud(210,.12),.22);add(22.27,thud(75,.35),.75);add(22.27,click(),.35);add(23.26,thud(90,.3),.65);add(23.05,nz(.2,400,4000)*np.sin(np.pi*T(.2)/.2),.12)
A=np.clip(A*.55,-1,1);w=wave.open('fx.wav','wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((A*32000).astype('<i2').tobytes());w.close();print(np.abs(A).max())
