"""Cari rekaman tawa manusia berlisensi CC0 di FSD50K (Freesound): saring lisensi, unduh, ukur."""
import json,os,io,re,sys,urllib.request as U,urllib.parse as Q
os.makedirs('out',exist_ok=True)
def get(u):
    return U.urlopen(U.Request(u,headers={'User-Agent':'kit-3d-nusantara'}),timeout=60).read()
R='Fhrozen/FSD50k'
fl=[];n=f'https://huggingface.co/api/datasets/{R}/tree/main?recursive=false'
for p in('','/metadata','/labels','/clips'):
    try: t=json.loads(get(f'https://huggingface.co/api/datasets/{R}/tree/main{p}'));print(p,[(q['path'],q.get('size')) for q in t][:30],flush=True)
    except Exception as e: print(p,'GAGAL',e,flush=True)
for h in('https://zenodo.org/api/records/4060432','https://freesound.org/','https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=laugh+filetype:audio&srnamespace=6&srlimit=50&format=json'):
    try: d=get(h);print(h,len(d),d[:3000] if 'commons' in h else [(f['key'],f['size']) for f in json.loads(d)['files']] if 'zenodo' in h else 'ok',flush=True)
    except Exception as e: print(h,'GAGAL',e,flush=True)
json.dump({},open('out/hasil.json','w'))
