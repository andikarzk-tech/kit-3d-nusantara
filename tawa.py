"""Tawa dari rekaman manusia asli (CC0). Nada hanya diubah dgn memutar lebih cepat/lambat: tidak disintesis ulang, jadi tetap alami."""
import numpy as np,soundfile as sf,os
from scipy.signal import resample_poly,butter,sosfiltfilt
SR=44100;D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tawa')
def ambil(no,a,b,f=1.,g=1.,masuk=.012,keluar=.12):
    x,sr=sf.read(f'{D}/{no}.flac');x=x[int(a*sr):int(b*sr)];p=int(round(1000*SR/sr/f));x=resample_poly(x,p,1000)
    x=sosfiltfilt(butter(2,110,'hp',fs=SR,output='sos'),x);n=len(x);k=int(masuk*SR);x[:k]*=np.linspace(0,1,k);k=int(keluar*SR);x[-k:]*=np.linspace(1,0,k)**1.5
    v=np.abs(x);return g*x/np.sqrt((x[v>.05*v.max()]**2).mean())*.13
def rangkai(L):
    """L: [[nomor,mulai,selesai,laju,kuat,jeda]] ; jeda negatif = bertumpuk"""
    A=np.zeros(0)
    for q in L:
        x=ambil(*q[:5]);i=max(0,len(A)+int((q[5] if len(q)>5 else 0)*SR));B=np.zeros(max(len(A),i+len(x)));B[:len(A)]+=A;B[i:i+len(x)]+=x;A=B
    return A
