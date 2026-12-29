import json,sys,subprocess,warnings;warnings.filterwarnings('ignore')
from anak_suara import *
J=json.load(open('naskah/ia_ep01.json'));W='sherpa-onnx-whisper-small/small-';Rk=s.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',language='id',num_threads=2)
A=[];t=0;sr=44100
def diam(d):
    global t;A.append(np.zeros(int(d*sr)));t+=d
for a in J['adegan_list']:
    a['mulai']=round(t,2);diam({1:1.0,3:.8,4:1.6,5:1.6,6:.8,7:1.6}.get(a['no'],.7))
    for i,(w,q,l) in enumerate(a['dialog']):
        x,sr=anak(q,*SUARA[w],l);st=Rk.create_stream();st.accept_waveform(sr,np.r_[np.zeros(9000),x,np.zeros(22000)].astype('f4'));Rk.decode_stream(st);print('T',a['no'],w,round(t,1),round(len(x)/sr,1),'|',st.result.text);A.append(x);t+=len(x)/sr;diam(.35)
    diam({3:1.6,5:.8,7:1.4}.get(a['no'],.4));a['selesai']=round(t,2)
print('T total',round(t,1),[(a['no'],a['mulai'],a['selesai']) for a in J['adegan_list']])
x=np.concatenate(A);sf.write('t.wav',x/max(1,np.abs(x).max()/.95),sr);subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-af','highpass=f=120,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5','-ar','44100','-b:a','192k','out/ibel-abel-ep1-dialog.mp3'],check=True)
