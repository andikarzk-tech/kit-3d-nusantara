"""Periksa kelengkapan frame + frame rusak, lalu gabung jadi video tanpa suara."""
import cv2,glob,os,subprocess,sys
import numpy as np
d,s,e=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);miss=[i for i in range(s,e) if not os.path.exists(f'{d}/{i:04d}.png')]
if miss: print('FRAME HILANG',miss);sys.exit(1)
F=[cv2.resize(cv2.imread(f'{d}/{i:04d}.png'),(360,640),interpolation=cv2.INTER_AREA).astype('i2') for i in range(s,e)]
R=[(int(((np.minimum(np.abs(F[i]-F[i-1]),np.abs(F[i]-F[i+1])).max(2)-np.abs(F[i-1]-F[i+1]).max(2))>45).sum()),i+s) for i in range(1,len(F)-1)]
print('perlu dicek (piksel, frame):',sorted(R)[-6:])
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-start_number',str(s),'-i',f'{d}/%04d.png','-vf','scale=1080:1920:flags=lanczos,vignette=PI/7,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-movflags','+faststart','video.mp4'],check=True)
