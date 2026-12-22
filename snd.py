import numpy as np,wave
sr=44100;D=8.;n=int(sr*D);t=np.arange(n)/sr;r=np.random.default_rng(3)
def band(x,a,b):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);F*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2);y=np.fft.irfft(F,len(x));return y/abs(y).max()
L=np.zeros(n);R=np.zeros(n)
def add(x,at,g,pan=0.):
    i=int(at*sr);x=x[:max(0,n-i)];L[i:i+len(x)]+=x*g*(1-pan)**.5;R[i:i+len(x)]+=x*g*(1+pan)**.5
w=band(r.normal(size=n),180,1400)*(.35+.3*np.sin(2*np.pi*t/5.5-1)**2);add(w,0,.10,-.2);add(np.roll(w,9000),0,.09,.3)
def bird(f,m,k):
    o=[]
    for i in range(k): q=np.arange(int(.075*sr))/sr;o+= [np.sin(2*np.pi*(f*q+m*np.sin(np.pi*q/.075)*.02))*np.sin(np.pi*q/.075)**2,np.zeros(int(.045*sr))]
    return np.concatenate(o)
for a,f,k,p in((.3,3100,4,-.6),(2.0,2600,3,.6),(3.7,3500,5,-.5),(5.8,2900,4,.5)): add(bird(f,60,k),a,.035,p)
T0=2.75;Dd=1.89;v=Dd/(T0-.35);tt=np.linspace(0,3,30001);uu=np.clip((tt-(T0-.7))/.7,0,1);dd=np.where(tt<T0-.7,v*tt,v*(T0-.7)+v*.7*(uu-uu*uu/2))
hits=[(float(np.interp((m-(.5 if k else 0)-.15)*.6,dd,tt)),k) for k in(0,1) for m in range(0,5) if 0<=(m-(.5 if k else 0)-.15)*.6<Dd-.01]+[(T0-.04,1)]
print(sorted(hits))
for a,k in hits:
    q=np.arange(int(.13*sr))/sr;x=band(r.normal(size=len(q)),150,1800)*np.exp(-q*38)+.7*np.sin(2*np.pi*85*q)*np.exp(-q*45);add(x,a,.16,-.1+.2*k)
# melodi gamelan pelog sederhana, asli
def gong(f,d,g=1):
    q=np.arange(int(d*sr))/sr;return g*sum(a*np.sin(2*np.pi*f*m*q+m)*np.exp(-q*(1.5+k*1.6)) for k,(m,a) in enumerate(((1,1),(2.01,.45),(2.76,.3),(5.4,.12))))*(1-np.exp(-q*400))
P=[293.7,311.1,349.2,415.3,440.,466.2,523.3]
for a,i,o in((0,0,1),(.6,2,1),(1.2,4,1),(1.8,2,1),(2.4,0,1),(3.0,6,1),(3.6,4,1),(4.2,3,1),(4.7,4,2),(4.85,6,2),(5.0,2,4),(5.4,4,2),(6.0,6,2),(6.6,4,2),(7.0,2,2)): add(gong(P[i]*o,2.2),a,.055,(i-3)*.12)
for a in(0,2.4,4.8): add(gong(98 if a!=2.4 else 110,3.),a,.12)
# kepak halus
q=np.arange(int(1.*sr))/sr;fl=band(r.normal(size=len(q)),700,4000)*np.clip(np.sin(2*np.pi*8.5*q),0,1)**2*np.sin(np.pi*q)
add(fl,3.7,.035,.4);add(fl,6.35,.045,.4)
S=np.stack([L,R],1);e=np.minimum(1,np.minimum(t/.15,(D-t)/.6))[:,None];S*=e;S=np.tanh(S/abs(S).max()*1.3)*.75
with wave.open('s.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((S*32767).astype('<i2').tobytes())
