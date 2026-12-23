import numpy as np,wave,json
sr=44100;D=json.load(open('out/dialog.json'))['durasi'];n=int(sr*D);t=np.arange(n)/sr;r=np.random.default_rng(3)
def band(x,a,b):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);F*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2);y=np.fft.irfft(F,len(x));return y/abs(y).max()
L=np.zeros(n);R=np.zeros(n)
def add(x,at,g,pan=0.):
    if at>=D: return
    i=int(at*sr);x=x[:max(0,n-i)];L[i:i+len(x)]+=x*g*(1-pan)**.5;R[i:i+len(x)]+=x*g*(1+pan)**.5
w=band(r.normal(size=n),180,1400)*(.35+.3*np.sin(2*np.pi*t/5.5-1)**2);add(w,0,.10,-.2);add(np.roll(w,9000),0,.09,.3)
def bird(f,m,k):
    o=[]
    for i in range(k): q=np.arange(int(.075*sr))/sr;o+= [np.sin(2*np.pi*(f*q+m*np.sin(np.pi*q/.075)*.02))*np.sin(np.pi*q/.075)**2,np.zeros(int(.045*sr))]
    return np.concatenate(o)
for a,f,k,p in[(a+z*7.7,f,k,p) for z in range(int(D//7.7)+1) for a,f,k,p in((.3,3100,4,-.6),(2.0,2600,3,.6),(3.7,3500,5,-.5),(5.8,2900,4,.5))]: add(bird(f,60,k),a,.035,p)
# melodi gamelan pelog sederhana, asli
def gong(f,d,g=1):
    q=np.arange(int(d*sr))/sr;return g*sum(a*np.sin(2*np.pi*f*m*q+m)*np.exp(-q*(1.5+k*1.6)) for k,(m,a) in enumerate(((1,1),(2.01,.45),(2.76,.3),(5.4,.12))))*(1-np.exp(-q*400))
P=[293.7,311.1,349.2,415.3,440.,466.2,523.3]
for a,i,o in[(a+z*7.2,i,o) for z in range(int(D//7.2)+1) for a,i,o in((0,0,1),(.7,2,1),(1.4,4,1),(2.1,2,1),(3.0,0,1),(3.7,3,1),(4.4,4,1),(5.1,2,1),(5.8,4,1),(6.05,6,1),(6.3,4,2))]: add(gong(P[i]*o,2.2),a,.055,(i-3)*.12)
for a in[x for x in np.arange(0,D-1,3.6)]: add(gong(98 if a!=2.4 else 110,3.),a,.12)
# bunyi langkah dari data naskah
for g in json.load(open('out/dialog.json')).get('langkah',[]):
    cy=2*g['langkah']
    for k in(0,1):
        for m in range(0,200):
            a=(m-g['off']-(.5 if k else 0))*cy/g['v']
            if 0<=a<D-.2:
                q=np.arange(int(.13*sr))/sr;x=band(r.normal(size=len(q)),150,1700)*np.exp(-q*38)+.6*np.sin(2*np.pi*g.get('nada',85)*q)*np.exp(-q*45);add(x,a,g.get('keras',.13),g.get('pan',0))
S=np.stack([L,R],1);e=np.minimum(1,np.minimum(t/.15,(D-t)/.6))[:,None];S*=e;S=np.tanh(S/abs(S).max()*1.3)*.75
with wave.open('out/bg.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((S*32767).astype('<i2').tobytes())
