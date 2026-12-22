import subprocess,numpy as np,soundfile as sf,pyworld as pw,parselmouth
from parselmouth.praat import call
import sys;SRC=sys.argv[1];OFF=.30;D=7.;sr=44100
subprocess.run(['ffmpeg','-y','-v','error','-i',SRC,'-ac','1','-ar',str(sr),'-af','highpass=f=70,afftdn=nr=10:nf=-50','v44.wav'],check=True)
x,_=sf.read('v44.wav');x=x.astype('f8')
f0,t=pw.harvest(x,sr,f0_floor=60,f0_ceil=300,frame_period=5);f0=pw.stonemask(x,f0,t,sr);sp=pw.cheaptrick(x,f0,t,sr);ap=pw.d4c(x,f0,t,sr)
med=np.exp(np.median(np.log(f0[f0>0])))
def conv(target,rng,form):
    g=np.where(f0>0,target*np.exp(rng*np.log(np.maximum(f0,1)/med)),0);n=sp.shape[1];src=np.arange(n)/form
    w=lambda S:np.stack([np.interp(src,np.arange(n),r) for r in S]).copy(order='C')
    y=pw.synthesize(g,np.exp(w(np.log(sp+1e-16))),w(ap),sr,5.);return y/abs(y).max()*.85
def fin(y,name):
    y=y[int(OFF*sr):int((OFF+D)*sr)];y=np.pad(y,(0,int(D*sr)-len(y)));sf.write('tmp.wav',y,sr)
    subprocess.run(['ffmpeg','-y','-v','error','-i','tmp.wav','-af','equalizer=f=3200:t=q:w=1:g=2.5,equalizer=f=250:t=q:w=1:g=-2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,aecho=0.9:0.25:18|31:0.10|0.06,loudnorm=I=-16:TP=-2',"-ar",str(sr),'-ac','2',name],check=True)
fin(conv(250,1.25,1.24),'anak.wav');fin(conv(185,1.2,1.13),'remaja.wav')
for n in('anak','remaja'):
    s=parselmouth.Sound(n+'.wav').convert_to_mono();p=s.to_pitch(.01,75,600).selected_array['frequency'];v=p[p>0];print(n,'f0',round(float(np.median(v))),'rentang',np.percentile(v,[5,95]).round(),'durasi',s.duration)
# latar: pakai bagian ambien + gamelan pelan
