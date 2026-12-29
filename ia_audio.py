"""Naskah -> out/ep.wav (dialog+efek+musik) dan garis waktu. python ia_audio.py naskah/ia_ep01.json"""
import json,sys,subprocess,warnings;warnings.filterwarnings('ignore')
from anak_suara import *;import suara as SU
J=json.load(open(sys.argv[1]));SRR=44100;VAR=sys.argv[2] if len(sys.argv)>2 else '1';T=0.;B=[];X=[]
for a in J['adegan_list']:
    a['mulai']=T;T+=a.get('awal',.7)
    for i,(w,q,l) in enumerate(a['dialog']):
        x,sr=alami(q,*ALAMI[VAR][w],l) if VAR else anak(q,*SUARA[w],l);L=len(x)/sr;P,_=SU.selaras(x,q);B.append(dict(adegan=a['no'],siapa=w,teks=q,mulai=round(T,3),selesai=round(T+L,3),mulut=[(round(T+c,3),k) for c,k in SU.mulut(P,L,x)]));X.append((T,x));T+=L+(a.get('jeda',[.35]*9)+[.35]*9)[i]
    T+=a.get('akhir',.4);T=round(T*24)/24;a['selesai']=T
D=T;n=int(D*SRR);R=np.random.default_rng(5);A=np.zeros(n);Bg=np.zeros((n,2));MUSIK,EFEK=J.get('musik',.35),J.get('kuat_efek',.80);put=lambda Y,x,t,g=1.,pan=0.:None
def dlg(x,t): i=int(t*SRR);A[i:i+len(x)]+=x[:n-i]
def bg(x,t,g_,pan=0.):
    i=int(t*SRR)
    if i<n: x=x[:n-i];Bg[i:i+len(x),0]+=x*g_*(1-pan)**.5;Bg[i:i+len(x),1]+=x*g_*(1+pan)**.5
[dlg(x,t) for t,x in X]
def band(x,a,b): F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SRR);F*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2);y=np.fft.irfft(F,len(x));return y/abs(y).max()
def lonceng(f,d=1.6,k=3.): q=np.arange(int(d*SRR))/SRR;return sum(a*np.sin(2*np.pi*f*m*q)*np.exp(-q*k*(1+j*.8)) for j,(m,a) in enumerate(((1,1),(2.0,.35),(3.01,.18),(5.4,.06))))*(1-np.exp(-q*600))
def nada(m): return 440*2**((m-69)/12)
ad={a['no']:a for a in J['adegan_list']};mulai,akhir=0.,D
# musik kotak musik lembut (asli): Do mayor lalu La minor di hutan
AK={0:(60,64,67,72),1:(57,60,64,69),2:(53,57,60,65),3:(55,59,62,67)}
t=0.;i=0;h=ad[4]['mulai'];M_=(0,2,1,3,2,1)
while t<D-1.5:
    c=(0,1,2,3)[(i//8)%4] if t<h else (1,2,0,3)[(i//8)%4];bg(lonceng(nada(AK[c][M_[i%6]]+12),1.8),t,.055 if i%4 else .075,.35*np.sin(i));
    if i%8==0: q=np.arange(int(2.6*SRR))/SRR;[bg(np.sin(2*np.pi*nada(z)*q)*np.minimum(1,q/.5)*np.clip((2.6-q)/1.,0,1),t,.022) for z in AK[c][:3]]
    t+=.32;i+=1
Bg*=MUSIK
# suasana: jangkrik sore, angin malam
q=np.arange(n)/SRR;jk=np.sin(2*np.pi*4300*q)*(np.sin(2*np.pi*31*q)>0)*np.clip(np.sin(2*np.pi*.9*q),0,1)**.5;Bg+=(jk*.008*(q<h))[:,None]+(jk*.004*(q>=h))[:,None];Bg+=(band(R.normal(size=n),150,900)*(.03+.02*np.sin(q*.8)))[:,None]
LATAR=Bg.copy();Bg[:]=0
def desir(d,a,b,naik=True): m=int(d*SRR);z=np.linspace(0,1,m);return band(R.normal(size=m),a,b)*(z**2 if naik else (1-z)**2)
def kilau(t,k=9,d=.07,g_=.05,naik=True): [bg(lonceng(nada(84+(0,4,7,12,16,19,24,28,31,36)[j if naik else k-1-j]),1.1,5),t+j*d,g_,.5*np.sin(j*2)) for j in range(k)]
def langkah(t0,t1,n_,g_):
    for j in range(n_): m=int(.12*SRR);z=np.arange(m)/SRR;bg(band(R.normal(size=m),150,1700)*np.exp(-z*38),t0+(t1-t0)*j/n_,g_,-.4+.5*j/n_)
for e in J['efek']:
    tt=ad[e['adegan']]['mulai']+e['t'] if 't' in e else next(b for b in B if b['adegan']==e['adegan'] and b['siapa']==e['siapa'])[e['pada']]+e.get('geser',0);k=e['jenis']
    if k=='langkah': langkah(tt,tt+e['lama'],e['n'],.10)
    if k=='kilau': kilau(tt,naik=e.get('naik',True))
    if k=='cahaya': bg(desir(1.6,300,3000),tt,.16);kilau(tt+.5,10,.09,.06)
    if k=='tutup': m=int(.4*SRR);z=np.arange(m)/SRR;bg(np.sin(2*np.pi*75*z)*np.exp(-z*14)+.5*band(R.normal(size=m),200,1500)*np.exp(-z*30),tt,.42)
    if k=='pecah': kilau(tt,10,.035,.07,False);bg(desir(.5,2500,9000,False),tt,.12)
    if k=='terbang': bg(desir(.9,600,4000),tt,.09)
    e['waktu']=round(tt,3)
Bg=Bg*EFEK+LATAR;f=np.minimum(1,np.minimum(q/.3,(D-q)/1.2))[:,None];Bg*=f;import os;os.makedirs('out',exist_ok=True);sf.write('out/dlg.wav',A/max(1,np.abs(A).max()/.95),SRR);sf.write('out/bg.wav',Bg/max(1,np.abs(Bg).max()/.9),SRR);print('musik+suasana',round(20*np.log10(np.sqrt((LATAR**2).mean())+1e-9),1),'dB')
subprocess.run(['ffmpeg','-y','-v','error','-i','out/dlg.wav','-i','out/bg.wav','-filter_complex','[0:a]highpass=f=120,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2,aresample=44100,asplit[a][k];[1:a]volume=1.0[b];[b][k]sidechaincompress=threshold=0.05:ratio=4:attack=25:release=380[d];[a][d]amix=2:normalize=0,alimiter=limit=0.88[o]','-map','[o]','out/ep.wav'],check=True)
G=dict(judul=J['judul'],fps=24,durasi=D,frame=int(round(D*24)),adegan=[{k:a[k] for k in('no','tempat','mulai','selesai')} for a in J['adegan_list']],baris=B,efek=J['efek']);json.dump(G,open(f'out/waktu{VAR}.json' if VAR else sys.argv[1].replace('.json','_waktu.json'),'w'),ensure_ascii=False);print(D,G['frame'],[(a['no'],round(a['mulai'],2),round(a['selesai'],2)) for a in G['adegan']]);[print(b['adegan'],b['siapa'],b['mulai'],b['selesai'],b['teks']) for b in B];print(J['efek'])
