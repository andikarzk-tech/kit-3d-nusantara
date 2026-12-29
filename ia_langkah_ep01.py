import json,re,sys,numpy as np,soundfile as sf,math
SRR=44100;G=json.load(open('naskah/ia_ep01_waktu.json'));D=G['durasi'];n=int(D*SRR)
src=open('ia_audio.py').read();a=src.index("ad={a['no']");b=src.index("f=np.minimum(1,np.minimum(q/.3")
kepala="J=json.load(open('naskah/ia_ep01.json'))\nB=G['baris'];R=np.random.default_rng(5);Bg=np.zeros((n,2));MUSIK,EFEK=.35,.80\nfor x,y in zip(J['adegan_list'],G['adegan']): x['mulai'],x['selesai']=y['mulai'],y['selesai']\n"
defs=src[src.index("def bg(x,t,g_"):src.index("[dlg(x,t) for")]+src[src.index("def band(x,a,b)"):a]
ns=dict(globals());exec(kepala+defs+src[a:b],ns)
band,bg=ns['band'],ns['bg']
# ulangi hanya bunyi langkah lama dgn urutan acak yang sama: rekam saat dipanggil
ns2=dict(globals());kode=kepala+defs+src[a:b].replace("if k=='langkah': langkah(","if k=='langkah': REK.append(Bg.copy()) or langkah(").replace("    e['waktu']=","    if k=='langkah': REK.append(Bg.copy())\n    e['waktu']=");ns2['REK']=[];exec(kode,ns2);S=(ns2['REK'][1]-ns2['REK'][0])*.80
mix,sr=sf.read('/home/claude/simpan/ep_final.wav');mix=np.pad(mix,((0,max(0,n-len(mix))),(0,0)))[:n];print(mix.shape,sr)
# selaraskan & taksir penguatan tiap langkah
seg=slice(0,int(.9*SRR));m=mix[seg].mean(1);s=S[seg].mean(1);best=max(range(-1500,1501,1),key=lambda k:float(np.dot(m[2000:-2000],np.roll(s,k)[2000:-2000])));print('geser',best)
S=np.roll(S,best,axis=0);out=mix.copy()
from scipy.signal import butter,sosfiltfilt
h=butter(4,[150,1700],'band',fs=SRR,output='sos');mf,Sf=sosfiltfilt(h,mix,axis=0),sosfiltfilt(h,S,axis=0)
for j in range(9):
    i=int((1.6*j/9)*SRR)+best;w=slice(max(0,i),i+int(.12*SRR));g=float((mf[w]*Sf[w]).sum()/((Sf[w]**2).sum()+1e-12));g=min(1.05,max(.25,g)) if j>4 else g;out[w]-=S[w]*g;print(j,round(1.6*j/9,2),'penguatan',round(g,2),'sisa/asal dB',round(10*np.log10((sosfiltfilt(h,out,axis=0)[w]**2).sum()/(mf[w]**2).sum()),1))
# langkah baru dari gerak yang sebenarnya
def tapak(J,S_):
    L=math.hypot(J['p1'][0]-J['p0'][0],J['p1'][1]-J['p0'][1]);cy=2*J['langkah']*S_;off=.3-L/cy;o=[];lama=[None]*2
    for t in np.arange(max(0,J['t0']),J['t1'],1/960):
        u=(t-J['t0'])/(J['t1']-J['t0']);a=1/.85;d=L*(a*u if u<.7 else a*.7+a*((u-.7)-(u-.7)**2/.6))
        for k in(0,1):
            z=math.floor(d/cy+off+.5*k+1e-6)
            if lama[k] is not None and z>lama[k]: o.append(float(t))
            lama[k]=z
    return o+[J['t1']-.02]
A=tapak(dict(t0=-.25,t1=2.0,p0=(-.98,1.24),p1=(.22,1.05),langkah=.235),.86);I=tapak(dict(t0=1.0,t1=3.05,p0=(-1.62,1.52),p1=(-.46,1.35),langkah=.235),.98);print('Abel',np.round(A,2),'Ibel',np.round(I,2));r=np.random.default_rng(8);bicara=[(q['mulai'],q['selesai']) for q in G['baris']]
for T,g0,p0 in((A,.125,-.25),(I,.115,-.45)):
    for t in T:
        m_=int(.12*SRR);z=np.arange(m_)/SRR;x=(band(r.normal(size=m_),150,1500)*np.exp(-z*38)+.5*np.sin(2*np.pi*95*z)*np.exp(-z*45))*g0*(.6 if any(a<=t<=b for a,b in bicara) else 1.);i=int(t*SRR);out[i:i+m_,0]+=x*(1-p0)**.5;out[i:i+m_,1]+=x*(1+p0)**.5
sf.write('/home/claude/simpan/ep_final2.wav',np.clip(out,-.98,.98),SRR);k=int(3.3*SRR);print('beda setelah 3,3 dtk',float(np.abs(out[k:]-mix[k:]).max()))
