"""Audisi suara: semua suara bawaan membaca dialog, lalu dicek dengan pengenal ucapan."""
import os,re,json,sys,numpy as np,soundfile as sf
from supertonic import TTS
from difflib import SequenceMatcher
JAKA=["Sebentar, Bu. Aku mau lihat kapal itu.","Halo, namaku Jaka. Mau dengar cerita dari kampungku?"]
IBU=["Jaka, sudah sore. Ayo pulang, Nak.","Kapal itu akan pergi jauh sekali."]
os.makedirs('out',exist_ok=True);t=TTS();R=[]
from faster_whisper import WhisperModel
W=WhisperModel('small',device='cpu',compute_type='int8')
import parselmouth
n=lambda s:re.sub(r'[^a-z ]','',s.lower()).split()
for v in [f'{g}{i}' for g in 'MF' for i in range(1,6)]:
    st=t.get_voice_style(voice_name=v)
    for tag,L in(('jaka',JAKA),)+((('ibu',IBU),) if v[0]=='F' else ()):
        for k,x in enumerate(L):
            w,d=t.synthesize(x,voice_style=st,lang='id',total_steps=12,speed=1.0);f=f'out/{v}_{tag}{k+1}.wav';t.save_audio(w,f)
            s=' '.join(q.text for q in W.transcribe(parselmouth.Sound(f).convert_to_mono().resample(16000).values[0].astype('float32'),language='id')[0]);a,sr=sf.read(f);p=parselmouth.Sound(f).to_pitch(.01,70,500).selected_array['frequency'];p=p[p>0]
            R.append(dict(suara=v,teks=x,terdengar=s.strip(),cocok=round(SequenceMatcher(None,''.join(n(x)),''.join(n(s))).ratio(),3),nada=round(float(np.median(p))),rentang=round(float(np.percentile(p,90)/np.percentile(p,10)),2),detik=round(len(a)/sr,2)));print(R[-1],flush=True)
json.dump(R,open('out/hasil.json','w'),ensure_ascii=False,indent=1)
