import sherpa_onnx as s,numpy as np,soundfile as sf,sys,warnings,json;warnings.filterwarnings('ignore')
import pyworld as pw,parselmouth
D='/home/claude/suara/model/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/';p=lambda n:D+n
T=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(*[p(n+'.int8.onnx') for n in('duration_predictor','text_encoder','vector_estimator','vocoder')],p('tts.json'),p('unicode_indexer.bin'),p('voice.bin')),num_threads=2)))
def ucap(q,sid,laju):
    g=s.GenerationConfig();g.sid=sid;g.speed=laju;g.num_steps=16;g.extra={'lang':'id'};a=T.generate(q,g);return np.array(a.samples,'f8'),a.sample_rate

def anak(q,sid,nada,form,laju):
    """suara anak: resample menggeser resonansi, lalu nada diangkat ke sasaran"""
    x,sr=ucap(q,sid,laju/form);x=np.interp(np.arange(0,len(x)-1,form),np.arange(len(x)),x);x=np.ascontiguousarray(x)
    f0,t=pw.harvest(x,sr,f0_floor=80,f0_ceil=700,frame_period=5);f0=pw.stonemask(x,f0,t,sr);sp=pw.cheaptrick(x,f0,t,sr);ap=pw.d4c(x,f0,t,sr);m=np.exp(np.median(np.log(f0[f0>0])))
    g=np.where(f0>0,nada*np.exp(1.12*np.log(np.maximum(f0,1)/m)),0);x=pw.synthesize(g,sp,ap,sr,5.)
    v=np.flatnonzero(np.abs(x)>.012*np.abs(x).max());x=x[max(0,v[0]-900):v[-1]+2500];n=len(x);x=x*np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/600);return x/np.sqrt((x[np.abs(x)>.03*np.abs(x).max()]**2).mean())*.12,sr
SUARA={'ibel':(3,275,1.13),'abel':(0,325,1.22)}  # dikunci: A
def alami(q,sid,k,laju,langkah=32):
    """suara anak tanpa vocoder: nada dan resonansi digeser bersama, model bicara lebih pelan supaya tempo tetap"""
    from scipy.signal import resample_poly;from fractions import Fraction
    g=s.GenerationConfig();g.sid=sid;g.speed=laju/k;g.num_steps=langkah;g.extra={'lang':'id'};a=T.generate(q,g);x=np.array(a.samples,'f8');f=Fraction(k).limit_denominator(40);x=resample_poly(x,f.denominator,f.numerator);v=np.flatnonzero(np.abs(x)>.012*np.abs(x).max());x=x[max(0,v[0]-900):v[-1]+3500];n=len(x);x=x*np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/600);return x/np.sqrt((x[np.abs(x)>.03*np.abs(x).max()]**2).mean())*.12,a.sample_rate
# dikunci untuk serial: '1'
ALAMI={'1':{'ibel':(3,1.22),'abel':(3,1.42)},'2':{'ibel':(1,1.35),'abel':(0,1.55)}}
PILIH={'A':((3,275,1.13),(0,325,1.22)),'B':((0,270,1.15),(3,335,1.24)),'C':((4,265,1.14),(2,320,1.22))}
DIALOG=[(0,'Abel, lihat! Ada pintu bercahaya di balik pohon itu.',.98,.30),(1,'Wah! Pintunya kecil sekali, Kak. Kita masuk, ya?',.95,.35),(0,'Pegang tanganku. Satu, dua, tiga!',.95,.45),(1,'Hore! Kita sampai di negeri dongeng!',.98,.4)]
if __name__=='__main__':
    import subprocess
    W='sherpa-onnx-whisper-small/small-';R=s.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',language='id',num_threads=2)
    for k,v in PILIH.items():
        A=[np.zeros(13000)]
        for w,q,l,j in DIALOG:
            x,sr=anak(q,*v[w],l);f0,_=pw.harvest(x,sr,f0_floor=80,f0_ceil=900);st=R.create_stream();st.accept_waveform(sr,x.astype('f4'));R.decode_stream(st);print(k,w,round(len(x)/sr,2),round(float(np.median(f0[f0>0]))),st.result.text);A+=[x,np.zeros(int(j*sr))]
        x=np.concatenate(A);sf.write('t.wav',x/max(1,np.abs(x).max()/.95),sr);subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-af','highpass=f=120,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5','-ar','44100','-b:a','192k',f'/home/claude/ibel-abel-suara-{k}.mp3'],check=True)
