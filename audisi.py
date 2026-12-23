"""Unduh calon rekaman tawa CC0 (FSD50K), ukur kejernihan, nada, denyut, dan nilai kesannya dgn CLAP."""
import json,os,io,urllib.request as U,numpy as np,soundfile as sf,parselmouth,torch
from transformers import ClapModel,ClapProcessor
os.makedirs('out',exist_ok=True)
IBU='238638 235097 235098 235099 235100 235101 235102 235103 235104 241492 241493 241494 241497 241498 241499 241500 241512 241516 241518 241519 241520 241535 241536 241537 241539 241543 241495 241525 242688 242904 397673 319346 319347 319365 433921 402395 382998 119450 351168 351174 343934 343935 343940 343941 343942 343944 343945 343946 343947 343884 344001 344043 344044 235165 235166 235167 235168 278107 335581 93775 242610 241528'.split()
JAKA='191898 190627 166141 154504 154507 154508 154509 154510 154580 154529 389640 119459 203719 274153 259514 193673 345022 345023 262426 336534 244526 383237 152728 165291 345519 267159 401214 189460 108928 367680'.split()
print('muat');M=ClapModel.from_pretrained('laion/clap-htsat-unfused').eval();C=ClapProcessor.from_pretrained('laion/clap-htsat-unfused')
P={'tulus':'a person laughing happily and genuinely, warm natural laughter','wanita':'a woman laughing','pria':'a young man laughing','anak':'a boy laughing','palsu':'a fake forced sarcastic laugh','jahat':'an evil villain laugh','ucap':'a person talking','bising':'background noise and hiss','robot':'a robotic synthetic voice'}
R=[]
for peran,ids in(('ibu',IBU),('jaka',JAKA)):
    for i in ids:
        d=None
        for s in('dev','eval'):
            try: d=U.urlopen(U.Request(f'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{s}/{i}.wav',headers={'User-Agent':'kit'}),timeout=60).read();break
            except Exception as e: er=e
        if d is None: print(i,'GAGAL',er);continue
        x,sr=sf.read(io.BytesIO(d));x=x.mean(1) if x.ndim>1 else x
        if len(x)/sr>14 or np.abs(x).max()<1e-3: continue
        open(f'out/{peran}_{i}.wav','wb').write(d);n=sr//100;e=np.array([np.sqrt((x[k:k+n]**2).mean()) for k in range(0,len(x)-n,n)])+1e-7;db=20*np.log10(e/e.max());a=np.flatnonzero(db>-30)
        f=parselmouth.Sound(x,sr).to_pitch(None,75,900).selected_array['frequency'];f=f[f>0];es=np.convolve(e,np.ones(3)/3,'same');k=[j for j in range(3,len(es)-3) if es[j]==es[j-3:j+4].max() and es[j]>.15*es.max()]
        y=parselmouth.Sound(x,sr).resample(48000).values[0].astype('f')
        with torch.no_grad(): o=M(**C(text=list(P.values()),audio=[y],sampling_rate=48000,return_tensors='pt',padding=True)).logits_per_audio[0].numpy()
        R.append(dict(peran=peran,id=i,detik=round(len(x)/sr,2),isi=round((a[-1]-a[0])/100,2),lantai=round(float(np.percentile(db,5)),0),nada=int(np.median(f)) if len(f) else 0,denyut=len(k),jepit=round(float((np.abs(x)>.985*np.abs(x).max()).mean()*1e4),1),**{q:round(float(v),1) for q,v in zip(P,o)}));print(R[-1],flush=True)
json.dump(R,open('out/hasil.json','w'),indent=1)
