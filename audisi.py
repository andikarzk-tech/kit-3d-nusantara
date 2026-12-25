"""Cari, unduh, dan ukur rekaman tangis/isak/hela napas manusia CC0 (FSD50K)."""
import json,os,io,re,zipfile,csv,urllib.request as U,numpy as np,soundfile as sf,parselmouth,torch
from transformers import ClapModel,ClapProcessor
os.makedirs('out',exist_ok=True)
def get(u): return U.urlopen(U.Request(u,headers={'User-Agent':'kit-3d-nusantara'}),timeout=120).read()
Z='https://zenodo.org/api/records/4060432/files/%s/content'
Mz=zipfile.ZipFile(io.BytesIO(get(Z%'FSD50K.metadata.zip')));G=zipfile.ZipFile(io.BytesIO(get(Z%'FSD50K.ground_truth.zip')))
bad=re.compile('baby|infant|newborn|toddler|crowd|zombie|monster|ghost|creepy|evil|animal|puppy|dog|cat|horror|scary|sex|orgasm|moan',re.I);kena=re.compile(r'\b(cry|crying|sob|sobbing|sobs|weep|weeping|sniff|sniffle|sniffles|sniffling|whimper|tears|llanto|llorar|llorando)\b',re.I);O=[]
for s in('dev','eval'):
    I=json.loads(Mz.read(next(n for n in Mz.namelist() if n.endswith(s+'_clips_info_FSD50K.json'))))
    for r in csv.DictReader(io.TextIOWrapper(G.open(next(n for n in G.namelist() if n.endswith(s+'.csv'))))):
        q=I[r['fname']];tx=q['title']+' '+' '.join(q['tags'])+' '+q['description']
        if 'publicdomain' in q['license'] and ('Crying_and_sobbing' in r['labels'] or ('Human_voice' in r['labels'] or 'Respiratory_sounds' in r['labels']) and kena.search(tx)) and not bad.search(q['title']+' '+' '.join(q['tags'])): O.append((s,r['fname'],r['labels'],q))
print('CALON',len(O),flush=True)
M=ClapModel.from_pretrained('laion/clap-htsat-unfused').eval();C=ClapProcessor.from_pretrained('laion/clap-htsat-unfused')
P={'tulus':'a person sobbing and crying sadly, genuine emotional weeping','wanita':'a woman crying','pria':'a young man crying','isak':'sniffling and quiet sobbing','palsu':'a fake exaggerated comical cry','jerit':'screaming','tawa':'a person laughing','ucap':'a person talking','bising':'background noise and hiss'};R=[]
for s,i,l,q in O:
    try: d=get(f'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{s}/{i}.wav')
    except Exception as e: print(i,'GAGAL',e);continue
    x,sr=sf.read(io.BytesIO(d));x=x.mean(1) if x.ndim>1 else x
    if np.abs(x).max()<1e-3: continue
    open(f'out/{i}.wav','wb').write(d);n=sr//100;e=np.array([np.sqrt((x[k:k+n]**2).mean()) for k in range(0,max(1,len(x)-n),n)])+1e-7;db=20*np.log10(e/e.max())
    f=parselmouth.Sound(x,sr).to_pitch(None,75,900).selected_array['frequency'];f=f[f>0];y=parselmouth.Sound(x[:sr*10],sr).resample(48000).values[0].astype('f')
    with torch.no_grad(): o=M(**C(text=list(P.values()),audio=[y],sampling_rate=48000,return_tensors='pt',padding=True)).logits_per_audio[0].numpy()
    R.append(dict(id=i,detik=round(len(x)/sr,2),lantai=round(float(np.percentile(db,5))),nada=int(np.median(f)) if len(f) else 0,jepit=round(float((np.abs(x)>.985*np.abs(x).max()).mean()*1e4),1),**{k:round(float(v),1) for k,v in zip(P,o)},judul=q['title'],oleh=q['uploader'],tag=','.join(q['tags'])[:80],ket=q['description'][:130].replace('\n',' ')))
json.dump(R,open('out/hasil.json','w'),indent=1,ensure_ascii=False)
