"""tahap 3, papan ekspresi & pose: python anak_pose.py OUT SKALA SPP [nama,nama]"""
import sys,os;from kit import *;import doni,anak,rset
from doni import diri
from anak import KANAN
LEN={ # pergelangan, arah siku, telapak, bentuk tangan, arah jari (sisi kanan layar)
 'pipi':((.158,-.226,.222),(.9,.2,-.9),(-.45,1,.1),1,(.10,.10,1)),'dagu':((.072,-.236,.236),(.85,.1,-1),(.1,1,.1),3,(-.34,.06,.93)),
 'dekap':((.062,-.222,.190),(.9,.2,-1),(-.3,1,.1),3,(-.25,.05,.95)),
 'sorak':((.300,-.040,.372),(.9,.2,-.3),(-.1,-1,0),1,(.35,0,1)),'depan':((.150,-.190,.110),(.5,.9,-1),(-1,0,0),3,(-.1,-.8,.6)),'belakang':((.215,.105,.015),(.6,1,.2),(-1,0,0),3,(0,.1,-1)),
 'tunjuk':((.305,-.120,.250),(.6,.3,-1),(0,-.2,-1),2,(.95,-.35,.22))}
def G(n,k):
    if n=='turun': return KANAN((-1,1)[k])
    if n in LEN: p,s,t,b,h=LEN[n];m=lambda v:V((v[0]*(-1,1)[k],v[1],v[2]));return m(p),m(s),m(t),b,m(h)
    return doni.lengan(n,k)
def kaki(b,L): [b.setleg(k,V(f),p,(-1,1)[k]*.10) for k,(f,p) in enumerate(L)]
# (lengan kiri layar, kanan layar, kepala, alis, sedih, buka, senyum mata, lirik, mulut)
WAJAH={
 'senang':(('turun','turun'),(-.02,.06,.04),.7,0,.92,.75,(0,0),(.056,.018,1.)),
 'penasaran':(('turun','dagu'),(.02,-.14,.06),.9,-.2,1.0,.1,(.12,.10),(.034,.006,.35)),
 'kaget':(('pipi','pipi'),(-.05,0,0),1.7,.4,1.12,0,(0,0),(.028,.027,.0)),
 'takut':(('dekap','dekap'),(.10,.10,-.10),.25,2.6,1.02,0,(-.16,.04),(.034,.012,-1.)),
 'sedih':(('turun','turun'),(.12,.08,0),.2,1.9,.70,0,(0,-.12),(.036,.004,-.9)),
 'tertawa':(('turun','lambai'),(-.08,.08,.04),.9,0,.95,1.,(0,0,1.),(.060,.030,1.)),
}
def set_(b,n,yaw,pos,**k):
    (l,r),kp,al,sd,bk,sy,mt,ml=WAJAH[n];diri(b,pos=pos,yaw=yaw,kepala=kp,alis=al,sedih=sd,buka=bk,senyum=sy,mata=mt,mulut=ml,lengan=(G(l,0),G(r,1)),**k)
def aksi(i,a,n):
    i.setrok()
    if n=='gandeng':
        set_(i,'senang',.10,(-.215,0,0));set_(a,'senang',-.10,(.205,0,0));bpy.context.view_layer.update()
        i.setarm(1,V((.205,-.075,.000)),V((.4,.7,-.6)),V((-.6,.3,.3)),0,V((.42,-.10,-.9)));a.setarm(0,V((-.232,-.070,.085)),V((-.5,.7,-.5)),V((.6,.3,.3)),0,V((-.42,-.10,-.9)))
    if n=='tunjuk':
        set_(i,'penasaran',.25,(.13,0,0));i.setarm(1,*G('tunjuk',1));i.sethead((-.03,-.05,.22));set_(a,'kaget',.30,(-.33,.03,0));a.lids(1.1,0,.15,.08)
    if n=='lari':
        for b,x,m,s in((i,-.27,'senang',1),(a,.30,'tertawa',-1)):
            set_(b,m,.85,(x,0,.045),condong=.16,putar=.18*s);b.lids(.95,.5,0,0);b.sethead((-.12,.03,-.30));bpy.context.view_layer.update();d,k=(1,0) if s>0 else (0,1);u=b.PINGGUL/.385
            b.setleg(d,V(((-1,1)[d]*.055,-.170*u,.085)),-.25,0);b.setleg(k,V(((-1,1)[k]*.055,.185*u,.125)),1.05,0);b.setarm(k,*G('depan',k));b.setarm(d,*G('belakang',d))
        i.setrok(swy=.035,kr=.05)
    if n=='lompat':
        for b,x,z,m in((i,-.29,.13,'tertawa'),(a,.30,.19,'senang')):
            set_(b,m,.10 if x<0 else -.10,(x,0,z));bpy.context.view_layer.update();b.setmouth(.060,.030,1.);u=b.PINGGUL/.385;kaki(b,[((-.085,.085*u,.045),.75),((.090,-.01,.055),.35)]);b.setarm(0,*G('sorak',0));b.setarm(1,*G('sorak',1))
        i.setrok(swy=.01,kl=.02)
if __name__=='__main__':
    OUT,K,SPP=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]);os.makedirs(OUT,exist_ok=True);sc=reset();doni.studio('#d9ecf2');i,a=anak.Ibel(),anak.Abel()
    cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70
    for n in (sys.argv[4].split(',') if len(sys.argv)>4 else [*WAJAH,'gandeng','tunjuk','lari','lompat']):
        w=n in WAJAH;rset.setup(sc,int((760 if w else 760)*K),int((560 if w else 800)*K),SPP)
        if w: set_(i,n,.12,(-.285,0,0));set_(a,n,-.12,(.285,-.03,.0))
        else: aksi(i,a,n)
        tg,co.location=(V((0,0,.80)),(0,-1.95,.86)) if w else (V((0,0,.63)),(0,-3.0,.75));co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True)
