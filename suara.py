"""Naskah (json) -> out/suara.wav + out/dialog.json (waktu kata & bentuk mulut). Tanpa rekaman manusia.
python suara.py naskah/jaka_salam.json"""
import sys,os,re,json,ctypes,numpy as np,soundfile as sf
SR=44100
# suara: model bawaan, nada target (Hz, None=asli), geser formant
PEMAIN={'jaka':('M3',187,1.13),'jaka_b':('F1',None,1.0),'jaka_c':('M1',187,1.13),'ibu':('F5',None,1.0),'ibu_b':('F3',None,1.0)}
def olah(x,sr,nada,form):
    if sr!=SR:
        import parselmouth;x=parselmouth.Sound(x,sr).resample(SR).values[0]
    if nada:
        import pyworld as pw
        x=np.ascontiguousarray(x,'f8');f0,t=pw.harvest(x,SR,f0_floor=60,f0_ceil=450,frame_period=5);f0=pw.stonemask(x,f0,t,SR);sp=pw.cheaptrick(x,f0,t,SR);ap=pw.d4c(x,f0,t,SR)
        k=nada/np.exp(np.median(np.log(f0[f0>0])));n=sp.shape[1];s=np.arange(n)/form;w=lambda S:np.ascontiguousarray([np.interp(s,np.arange(n),r) for r in S])
        x=pw.synthesize(f0*k,np.exp(w(np.log(sp+1e-16))),w(ap),SR,5.)
    v=np.abs(x)>.012*np.abs(x).max();i=np.flatnonzero(v);x=x[max(0,i[0]-900):i[-1]+2500];f=np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/600)
    return x*f/np.sqrt((x[np.abs(x)>.02*np.abs(x).max()]**2).mean())*.13
# ---------- penyelaras: espeak-ng (suara acuan dgn waktu fonem) + DTW ----------
class _Id(ctypes.Union): _fields_=[('number',ctypes.c_int),('name',ctypes.c_char_p),('string',ctypes.c_char*8)]
class _Ev(ctypes.Structure): _fields_=[('type',ctypes.c_int),('uid',ctypes.c_uint),('text_position',ctypes.c_int),('length',ctypes.c_int),('audio_position',ctypes.c_int),('sample',ctypes.c_int),('user',ctypes.c_void_p),('id',_Id)]
_L=None
def acuan(teks):
    global _L
    import espeakng_loader as E
    if _L is None:
        _L=ctypes.CDLL(E.get_library_path());_L.sr=_L.espeak_Initialize(2,0,str(E.get_data_path()).encode(),3)
        assert _L.sr>0 and _L.espeak_SetVoiceByName(b'id')==0;_L.espeak_SetParameter(1,140,0)
    A=[];P=[];W=[]
    def cb(w,n,e):
        if w and n>0: A.append(np.ctypeslib.as_array(w,(n,)).copy())
        i=0
        while e[i].type:
            if e[i].type==7: P.append((e[i].audio_position/1000,e[i].id.string.decode('utf8','ignore')))
            if e[i].type==1: W.append((e[i].audio_position/1000,e[i].text_position))
            i+=1
        return 0
    C=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.POINTER(_Ev))(cb);_L.espeak_SetSynthCallback(C)
    b=teks.encode();_L.espeak_Synth(b,len(b)+1,0,1,0,1,None,None);_L.espeak_Synchronize();return np.concatenate(A)/32768.,_L.sr,P,W
def fitur(x,sr):
    import parselmouth
    s=parselmouth.Sound(np.asarray(x,'f8'),sr).resample(16000);m=s.to_mfcc(12,.025,.01);F=m.to_array().T;e=F[:,:1];F=F[:,1:]
    F=(F-F.mean(0))/(F.std(0)+1e-6);e=np.clip((e-np.percentile(e,95))/(np.std(e)+1e-6),-3,0);return np.hstack([F,e*2.2]),m.xs()
def dtw(A,B):
    D=np.sqrt(((A[:,None]-B[None])**2).sum(2));n,m=D.shape;C=np.full((n+1,m+1),1e18);C[0,0]=0
    for i in range(1,n+1):
        for j in range(1,m+1): C[i,j]=D[i-1,j-1]+min(C[i-1,j-1],C[i-1,j]+.35*D[i-1,j-1],C[i,j-1]+.35*D[i-1,j-1])
    i,j=n,m;p=[]
    while i and j:
        p.append((i-1,j-1));k=int(np.argmin([C[i-1,j-1],C[i-1,j]+.35*D[i-1,j-1],C[i,j-1]+.35*D[i-1,j-1]]));i,j=(i-1,j-1) if k==0 else (i-1,j) if k==1 else (i,j-1)
    return np.array(p[::-1])
def selaras(x,teks):
    r,sr,P,W=acuan(teks);A,ta=fitur(r,sr);B,tb=fitur(x,SR);p=dtw(A,B);u=np.unique(p[:,0]);q=np.array([tb[p[p[:,0]==k,1]].mean() for k in u])
    f=lambda t:float(np.interp(t,ta[u],q));return [(f(t)+.03,s) for t,s in P],[(f(t),re.match(r'[\w-]+',teks[c-1:]).group(0)) for t,c in W if re.match(r'[\w-]+',teks[c-1:])]
VOK={'a':'A','ɑ':'A','ɐ':'A','ə':'e','e':'e','ɛ':'e','i':'I','ɪ':'I','o':'O','ɔ':'O','u':'U','ʊ':'U'}
KON={'m':'M','p':'M','b':'M','w':'U','f':'k','v':'k','j':'k','k':'k','g':'k','ɡ':'k','ŋ':'k','h':'a','ʔ':'k','r':'k','ɾ':'k','ʃ':'j','t͡':'j','d͡':'j'}
def mulut(P,akhir,x):
    """fonem -> kunci (waktu, bentuk); vokal pendek/pelan dibuka lebih kecil"""
    o=[];amp=lambda a,b:float(np.sqrt((x[int(a*SR):max(int(a*SR)+200,int(b*SR))]**2).mean()))
    Q=[(t,re.sub(r'[ˈˌː_:|]','',s)) for t,s in P];full=max([amp(t,t+.08) for t,s in Q if s and s[0] in VOK] or [1])
    for (t,s),(t1,_) in zip(Q,Q[1:]+[(akhir,'')]):
        if t1-t<.012: continue
        if not s: o.append((t+min(.06,(t1-t)/2),'S'));continue
        d=t1-t;v=VOK.get(s[0])
        if v:
            if v=='A' and (amp(t,t1)<.45*full or d<.05): v='a'
            dif=len(s)>1 and s[-1] in VOK and VOK[s[-1]]!=v.upper()
            o.append((t+d*(.25 if dif else .38),v))
            if dif: o.append((t+d*.85,VOK[s[-1]]))
            elif d>.13: o.append((t+d*.80,v))
        elif s[0] in KON and KON[s[0]]=='M': o+= [(t+d*.15,'M'),(t+d*.80,'M')]
        else: o.append((t+d*.5,'j' if s[:2] in('tʃ','dʒ','t͡','d͡') else KON.get(s[0],'c')))
    return o
def mulut_tawa(x):
    """tawa tidak punya kata: mulut mengikuti denyut suaranya"""
    n=SR//50;e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);e=np.convolve(np.pad(e,1,'edge'),[.25,.5,.25],'valid');e/=e.max()+1e-9;o=[(0.,'S')]
    for j in range(1,len(e)-1):
        if e[j]>.22 and e[j]>=e[j-1] and e[j]>e[j+1]: o.append((j/50,'T'))
        elif e[j]<=e[j-1] and e[j]<e[j+1]: o.append((j/50,'t' if e[j]>.05 else 'G'))
    return [q for i,q in enumerate(o) if i==0 or q[0]-o[i-1][0]>.03]
def rapat(x,maks=.09):
    """buang jeda sunyi panjang di dalam tawa"""
    n=SR//100;e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);q=e<.06*e.max();o=[];r=0
    for i,d in enumerate(q):
        r=r+1 if d else 0
        if r<=maks*100: o.append(x[i*n:(i+1)*n])
    return np.concatenate(o)
def sambung(B):
    """semburan tawa -> satu tawa panjang yang mereda"""
    A=np.zeros(0);h=int(.05*SR)
    for i,x in enumerate(B):
        x=rapat(x)*(1,.92,.74,.55)[min(i,3)];f=np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/900);A=np.r_[A,np.zeros(h if i else 0),x*f]
    return A
def denyut(x):
    """keras-lembutnya tawa tiap 1/50 detik (0..1), untuk guncangan bahu"""
    n=SR//50;e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);e=np.convolve(np.pad(e,2,'edge'),[.1,.25,.3,.25,.1],'valid');return [round(float(v),3) for v in np.minimum(1,e/np.percentile(e,97))]
nir=lambda b:b.get('tawa') or b.get('tangis')  # suara tanpa kata
def main(fn):
    J=json.load(open(fn));os.makedirs('out',exist_ok=True)
    from supertonic import TTS
    T=TTS();t=J.get('jeda_awal',.5);A=np.zeros(0);D=dict(J,baris=[]);bag=[]
    for b in J['baris']:
        v,nada,form=PEMAIN[b['siapa']];buat=lambda q:T.synthesize(q,voice_style=T.get_voice_style(voice_name=v),lang='id',total_steps=16,speed=b.get('laju',.86))[0];bg=[]
        if 'susul' in b: t=D['baris'][-1]['mulai']+b['susul']  # mulai sekian detik setelah awal baris sebelumnya
        if 'rekaman' in b: import tawa;x=tawa.rangkai(b['rekaman'])*b.get('kuat',1.)  # tawa manusia asli (CC0)
        for q in [] if 'rekaman' in b else(b['teks'] if isinstance(b['teks'],list) else [b['teks']]): T.save_audio(buat(q),'out/_.wav');x,sr=sf.read('out/_.wav');bg.append(olah(x,sr,nada,form))
        x=x if 'rekaman' in b else sambung(bg) if nir(b) else bg[0];L=len(x)/SR;P,W=([],[]) if nir(b) else selaras(x,b['teks']);ml=mulut_tawa(x) if nir(b) else mulut(P,L,x)
        D['baris'].append(dict(b,mulai=round(t,3),selesai=round(t+L,3),kata=[(round(t+a,3),k) for a,k in W],mulut=[(round(t+a,3),k) for a,k in ml]));bag.append((t,x));t+=L+b.get('jeda',.45)
    D['durasi']=round(max(max(q['selesai'] for q in D['baris'])+J.get('jeda_akhir',.8),J.get('durasi_min',0)),2);D['frame']=int(D['durasi']*24);A=np.zeros(int(D['durasi']*SR)+1)
    for a,x in bag: i=int(a*SR);A[i:i+len(x)]+=x[:len(A)-i]
    sf.write('out/suara.wav',A/max(1,np.abs(A).max()/.95),SR);[d.update(guncang=denyut(x)) for d,(a,x) in zip(D['baris'],bag) if nir(d)];json.dump(D,open('out/dialog.json','w'),ensure_ascii=False,indent=1);os.path.exists('out/_.wav') and os.remove('out/_.wav');print(json.dumps(D,ensure_ascii=False))
if __name__=='__main__': main(sys.argv[1])
