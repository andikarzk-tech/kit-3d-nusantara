"""Audisi suara: naskah lengkap -> mp3 (tanpa gambar). Pakai: python audisi.py naskah1 naskah2 ..."""
import sys,subprocess,re,shutil,os
A=re.search(r'^A="(.*)"$',open('join.py').read(),re.M).group(1).replace('[2:a]','[y]').replace('[1:a]','[0:a]').replace('[y]','[1:a]')
os.makedirs('mp3',exist_ok=True)
for n in sys.argv[1:]:
    subprocess.run([sys.executable,'suara.py',f'naskah/{n}.json'],check=True);subprocess.run([sys.executable,'bg.py'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i','out/suara.wav','-i','out/bg.wav','-filter_complex',A,'-map','[o]','-b:a','192k',f'mp3/{n}.mp3'],check=True);shutil.copy('out/dialog.json',f'mp3/{n}.json')
