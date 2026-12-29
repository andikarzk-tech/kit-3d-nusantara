"""Rakit video: frame + judul + bersambung + suara. python ia_rakit.py video_bisu.mp4 frame.txt waktu.json out/ep.wav HASIL.mp4"""
import sys,json,math,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
vid,ft,wk,wav,out=sys.argv[1:6];G=json.load(open(wk));N=G['frame'];W,H=1080,1920;FR=[int(x) for x in open(ft).read().split()]
import glob,subprocess as sp
def fon(n,w='Bold'): return ImageFont.truetype(f'/usr/share/fonts/truetype/google-fonts/Poppins-{w}.ttf',n)
def teks(L,skala=1.):
    """L: (teks, ukuran, warna, y, tebal garis, warna garis) -> RGBA penuh"""
    o=Image.new('RGBA',(W,H));d=ImageDraw.Draw(o);by=Image.new('RGBA',(W,H));b=ImageDraw.Draw(by)
    for t,n,c,y,s,g in L: b.text((W/2,y+8),t,font=fon(n),fill=(90,30,60,110),anchor='mm',stroke_width=s,stroke_fill=(90,30,60,110))
    o.alpha_composite(by.filter(ImageFilter.GaussianBlur(9)))
    for t,n,c,y,s,g in L: d.text((W/2,y),t,font=fon(n),fill=c,anchor='mm',stroke_width=s,stroke_fill=g)
    return o
yy,xx=np.mgrid[0:H,0:W];rr=np.hypot((xx-W/2)/W,(yy-H*.46)/H);v=np.clip(rr/.75,0,1)[...,None];BGD=(np.array([255,251,236])*(1-v)+np.array([255,206,120])*v).astype('f4')
JD=teks([('Ibel & Abel',164,'#e2206f',800,14,'white'),('Pintu Negeri Dongeng',78,'#7a3fa0',960,9,'white'),('Episode 1',58,'#d9743a',1080,7,'white')])
BS=teks([('Bersambung...',118,'#ffd45a',1560,10,'#5a2a7a'),('Kunang-Kunang yang Padam',60,'white',1680,7,'#5a2a7a')])
r=np.random.default_rng(4);BT=[(r.uniform(60,W-60),r.uniform(200,H-200),r.uniform(5,16),r.uniform(0,6.28)) for _ in range(46)]
def pop(u): return 1-math.exp(-5.6*u)*math.cos(6.5*u) if u>0 else 0.
def tempel(a,im,k,al):
    if al<=0: return a
    w,h=max(2,int(W*k)),max(2,int(H*k));q=im.resize((w,h),Image.BICUBIC);o=Image.new('RGBA',(W,H));o.paste(q,((W-w)//2,(H-h)//2));q=np.asarray(o,'f4');m=q[...,3:]/255*al;return a*(1-m)+q[...,:3]*m
def judul(t,t0):
    a=BGD.copy();u=t-t0
    for x,y,s,f in BT:
        z=s*(.55+.45*math.sin(t*5+f));y=(y-60*u)%H;cv2.ellipse(a,(int(x),int(y)),(max(1,int(z*1.6)),max(1,int(z*.28))),0,0,360,(255,255,255),-1,cv2.LINE_AA);cv2.ellipse(a,(int(x),int(y)),(max(1,int(z*.28)),max(1,int(z*1.6))),0,0,360,(255,255,255),-1,cv2.LINE_AA)
    return tempel(a,JD,pop((u-.10)/.8)*(1+.02*u),min(1,max(0,(u-.10)/.15)))
A3=next(a for a in G['adegan'] if a['no']==3)['selesai'];T0=A3-2.05;TB=G['durasi']-2.0
C=cv2.VideoCapture(vid);B={}
P=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',wav,'-map','0:v','-map','1:a','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
ada=set(FR);akhir=None
for f in range(N):
    t=f/24;a=None
    if f in ada:
        k,q=C.read();akhir=cv2.cvtColor(cv2.resize(q,(W,H),interpolation=cv2.INTER_LANCZOS4),cv2.COLOR_BGR2RGB).astype('f4')
    a=akhir
    if T0-.35<t<A3-1e-6: m=min(1,max(0,(t-T0+.35)/.45));a=a*(1-m)+judul(t,T0)*m
    if A3<=t<A3+.25: m=1-(t-A3)/.25;a=a*(1-m)+BGD*m
    if t>TB: a=a*(1-.35*min(1,(t-TB)/.5));a=tempel(a,BS,.9+.1*pop((t-TB)/.8),min(1,(t-TB)/.3))
    P.stdin.write(np.clip(a,0,255).astype('u1').tobytes())
P.stdin.close();P.wait();print('selesai',N)
