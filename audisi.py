"""Daftar rekaman tawa CC0 di FSD50K (lisensi per klip dari metadata resmi)."""
import json,os,io,re,zipfile,csv,urllib.request as U
os.makedirs('out',exist_ok=True)
def get(u): return U.urlopen(U.Request(u,headers={'User-Agent':'kit-3d-nusantara'}),timeout=120).read()
Z='https://zenodo.org/api/records/4060432/files/%s/content'
M=zipfile.ZipFile(io.BytesIO(get(Z%'FSD50K.metadata.zip')));G=zipfile.ZipFile(io.BytesIO(get(Z%'FSD50K.ground_truth.zip')))
print(G.namelist(),[n for n in M.namelist() if 'info' in n]);O=[]
for s in('dev','eval'):
    I=json.loads(M.read(next(n for n in M.namelist() if n.endswith(s+'_clips_info_FSD50K.json'))))
    for r in csv.DictReader(io.TextIOWrapper(G.open(next(n for n in G.namelist() if n.endswith(s+'.csv'))))):
        L=r['labels'].split(',')
        if {'Laughter','Giggle','Chuckle_and_chortle'}&set(L):
            q=I[r['fname']]
            if 'publicdomain' in q['license']: O.append(dict(id=r['fname'],set=s,label=L,judul=q['title'],tag=q['tags'],ket=q['description'][:220],oleh=q['uploader'],lis=q['license']))
json.dump(O,open('out/hasil.json','w'),indent=1,ensure_ascii=False);print('JUMLAH',len(O))
