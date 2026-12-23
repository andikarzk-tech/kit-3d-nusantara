"""Audisi tawa: beberapa cara menulis tawa, diukur jumlah denyut 'ha' dan panjangnya."""
import os,json,numpy as np,soundfile as sf
from supertonic import TTS
os.makedirs('out',exist_ok=True);t=TTS();R=[]
C=["<laugh>","<laugh> <laugh>","Ha ha ha! <laugh>","Hahaha!","<laugh> Hahaha!","Haha, <laugh>"]
for v in('F5','M3'):
    st=t.get_voice_style(voice_name=v)
    for i,x in enumerate(C):
        for sd in(0,1):
            w,_=t.synthesize(x,voice_style=st,lang='id',total_steps=16,speed=.95);f=f'out/tawa_{v}_{i}_{sd}.wav';t.save_audio(w,f);a,sr=sf.read(f);n=sr//50
            e=np.array([np.sqrt((a[k:k+n]**2).mean()) for k in range(0,len(a)-n,n)]);e/=e.max()+1e-9;k=[j for j in range(1,len(e)-1) if e[j]>.25 and e[j]>=e[j-1] and e[j]>e[j+1] and e[j]>1.25*min(e[max(0,j-5):j+6])]
            R.append(dict(suara=v,teks=x,sd=sd,detik=round(len(a)/sr,2),bersuara=round(float((e>.1).mean()*len(a)/sr),2),denyut=len(k)));print(R[-1],flush=True)
json.dump(R,open('out/hasil.json','w'),indent=1)
