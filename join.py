"""Periksa kelengkapan frame + frame rusak, lalu gabung jadi video bersuara."""
import cv2,glob,os,subprocess,sys
import numpy as np
d,s,e=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);miss=[i for i in range(s,e) if not os.path.exists(f'{d}/{i:04d}.png')]
if miss: print('FRAME HILANG',miss);sys.exit(1)
F=[cv2.resize(cv2.imread(f'{d}/{i:04d}.png'),(360,640),interpolation=cv2.INTER_AREA).astype('i2') for i in range(s,e)]
R=[(int(((np.minimum(np.abs(F[i]-F[i-1]),np.abs(F[i]-F[i+1])).max(2)-np.abs(F[i-1]-F[i+1]).max(2))>45).sum()),i+s) for i in range(1,len(F)-1)]
print('perlu dicek (piksel, frame):',sorted(R)[-6:])
V='scale=1080:1920:flags=lanczos,vignette=PI/9,format=yuv420p'
A="[2:a]volume=0.30[b];[1:a]equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,loudnorm=I=-16:TP=-2,aresample=44100,asplit[a][k];[b][k]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=350[d];[a][d]amix=2:normalize=0,alimiter=limit=0.85[o]"
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-start_number',str(s),'-i',f'{d}/%04d.png','-i','out/suara.wav','-i','out/bg.wav','-filter_complex',A,'-map','0:v','-map','[o]','-vf',V,'-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-b:a','192k','-t',str((e-s)/24),'-movflags','+faststart','video.mp4'],check=True)
