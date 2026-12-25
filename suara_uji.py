# dialog tiruan (tanpa model suara) hanya untuk menguji adegan di sini
import json,sys,suara as S,re
N=json.load(open('naskah/'+sys.argv[1]+'.json'));t=N['jeda_awal'];B=[]
for b in N['baris']:
    if b.get('tawa'):
        import tawa;x=tawa.rangkai(b['rekaman']);L=len(x)/S.SR;t=B[-1]['mulai']+b['susul'] if 'susul' in b else t;B.append(dict(b,mulai=t,selesai=t+L,kata=[],guncang=S.denyut(x),mulut=[(t+a,k) for a,k in S.mulut_tawa(x)]));t+=L+b.get('jeda',.45);continue
    r,sr,P,W=S.acuan(b['teks']);L=len(r)/sr;import parselmouth;x=parselmouth.Sound(r,sr).resample(S.SR).values[0];K=[(a,re.match(r'[\w-]+',b['teks'][c-1:]).group(0)) for a,c in W if re.match(r'[\w-]+',b['teks'][c-1:])]
    B.append(dict(b,mulai=t,selesai=t+L,kata=[(t+a,k) for a,k in K],mulut=[(t+a,k) for a,k in S.mulut(P,L,x)]));t+=L+b.get('jeda',.45)
d=max(q['selesai'] for q in B)+N['jeda_akhir'];json.dump(dict(N,baris=B,durasi=d,frame=int(d*24)),open('out/dialog.json','w'));print(round(d,2),int(d*24))
