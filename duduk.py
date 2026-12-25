"""Ibu dan Jaka duduk di tangga rumah panggung, bercanda lalu tertawa."""
import sys,time,os,json
from kit import *;import boy,ibu,world,rset
from gerak import *
W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);FR=sys.argv[4];OUT=sys.argv[5];os.makedirs(OUT,exist_ok=True);FPS=24
DLG=json.load(open('out/dialog.json'));BR=DLG['baris'];sc=reset();world.world();J=boy.Boy();I=ibu.Ibu()
cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.dof.use_dof=True
ar=bpy.data.lights.new('fill','AREA');ar.size=1.8;ar.color=(1,.86,.72);fo=link(bpy.data.objects.new('fill',ar))
CX=-2.15;Z0=float(world.hgt(np.array(CX),np.array(4.3)));anak=lambda i:(2.55-.17*i,Z0+.95-.16-i*.19+.0225)
o=bpy.data.objects['steps'];o.matrix_world=M.Translation(V((CX,0,0)))@M.Diagonal((1.62,1,1,1))@M.Translation(V((-CX,0,0)))
ins=bpy.data.materials['inside'].node_tree.nodes['Principled BSDF'];ins.inputs['Base Color'].default_value=lin('#5a3319');ins.inputs['Emission Strength'].default_value=.16
vis=pembaca_mulut(BR,('ibu','jaka'));PI_=Pemain(I,'ibu',None,vis);PJ=Pemain(J,'jaka',None,vis);END=DLG['frame']/FPS
y2,z2=anak(2);y3,z3=anak(3);y4,z4=anak(4);SI=V((CX-.235,y2-.065,z2));SJ=V((CX+.215,y2-.045,z2));YI,YJ=.20,-.24
KI=[((-.066 if k==0 else .060),-(SI.y-(y4+.030))/I.TINGGI-(.012 if k else 0),(z4-z2)/I.TINGGI) for k in(0,1)];KJ=[((-.070 if k==0 else .074),-(SJ.y-(y3-.030))+(.015 if k else 0),z3-z2) for k in(0,1)]
bmp=lambda t,c,w:math.exp(-((t-c)/w)**2);kata=lambda i,k:next((t for t,q in BR[i]['kata'] if q.lower()==k.lower()),BR[i]['mulai'])
C1=BR[1]['mulai']-.22;C2=BR[2]['mulai']-.25;C3=BR[3]['mulai']-.10;tKe=kata(0,'kepiting');tMe=kata(0,'mengejar');tMa=kata(1,'mana');tAt=kata(2,'atas');tPo=kata(2,'pohon');TI,TJ=BR[3]['mulai'],BR[4]['mulai'];EI,EJ=BR[3]['selesai'],BR[4]['selesai'];TE=EI
# Jaka: capit kepiting, lalu menunjuk ke atas; Ibu: menutup mulut saat tertawa (tangan kiri), tangan lain di paha
def capit(sx):
    def f(t,b): q=.5+.5*math.sin((t-tKe)*2*math.pi*2.6);return V((sx*(.175-.018*q),-.165+.02*math.sin(t*9),.215+.012*q)),V((sx*.9,.2,-.7)),V((-sx*.55,-.8,.1)),V((sx*(.10-.45*q),-.22,1)),1 if q>.5 else 2
    return f
ATAS=(V((.195,-.120,.420)),V((.8,.3,-.4)),V((-.2,-1,.2)),V((.28,-.18,1)),2)
TUTUP=(V((.060,-.215,.300)),V((.75,.1,-.65)),V((-.15,1,.10)),V((-.52,.10,.85)),0)
PERUT=(V((.070,-.175,.045)),V((.8,.2,-.4)),V((0,1,-.05)),V((-1,-.02,.05)),0)
kj=pangkuan(PJ,1);kj0=pangkuan(PJ,0);ki=pangkuan(PI_,1)
LJ0=urut([(-1,kj0),(tKe-.35,kj0),(tKe+.02,capit(-1)),(BR[0]['selesai'],capit(-1)),(BR[0]['selesai']+.45,kj0),(99,kj0)])
LJ1=urut([(-1,kj),(tKe-.35,kj),(tKe+.02,capit(1)),(BR[0]['selesai'],capit(1)),(BR[0]['selesai']+.45,kj),(tAt-.30,kj),(tAt+.12,ATAS),(BR[2]['selesai']+.10,ATAS),(TJ-.02 if TJ-.02>BR[2]['selesai']+.2 else BR[2]['selesai']+.6,PERUT),(99,PERUT)])
LI1=urut([(-1,ki),(TI-.05,ki),(TI+.34,TUTUP),(TE-.30,TUTUP),(TE+.35,ki),(99,ki)])
def pose(t):
    world.anim(t);im=I.head.matrix_world.translation.copy();jm=J.head.matrix_world.translation.copy();dpn=V((-1.6,-3,1.1));tI=denyut(t,TI,EI-.55,isi=BR[3].get('guncang'));tJ=denyut(t,TJ,EJ-.15,isi=BR[4].get('guncang'))
    a=.92*sm(.1,.5,t);PI_.duduk(t,SI,YI,KI,dict(mata=[(jm,a),(dpn,1-a)],nod=.05*bmp(t,tMe+.2,.15)+.06*bmp(t,tMa+.1,.13),alis=.28+.45*bmp(t,tMe+.1,.4)+.5*bmp(t,tMa,.4),senyum=.5,roll=-.05+.08*sm(C1,C1+.5,t)*(1-tI[0]),kedip=(.3,tMe+.45,C1+.35,tAt+.1)),lengan=(None,LI1),condong=.03+.05*sm(tKe,tKe+.4,t),tawa=tI,miring=.05*tI[0],ph=2.)
    b=.93*(1-.75*bmp(t,tPo,.30));up=V((-1.5,1.3,3.4));u=.60*sm(tAt-.15,tAt+.15,t)*(1-sm(BR[2]['selesai']-.15,BR[2]['selesai']+.25,t))
    PJ.duduk(t,SJ,YJ,KJ,dict(mata=[(im,.93*(1-u)),(dpn,.07*(1-u)),(up,u)],nod=.07*bmp(t,tKe+.1,.11)+.07*bmp(t,tMe+.15,.12)-.04*bmp(t,tAt+.1,.2),alis=.35+.75*sm(tKe-.1,tKe+.1,t)*(1-sm(C1,C1+.4,t))+.6*sm(tAt-.2,tAt,t)*(1-tJ[0]),senyum=.5,buka=.98,roll=.05*math.sin(t*1.1),kedip=(.5,BR[0]['selesai']+.2,C2+.12)),lengan=(LJ0,LJ1),condong=.05+.09*sm(tKe-.1,tKe+.3,t)*(1-sm(C1,C1+.5,t))-.10*tJ[0],tawa=tJ,miring=-.05*tJ[0],ph=.5)
def frame(f):
    t=f/FPS;pose(t);pose(t);bpy.context.view_layer.update();g=V((.004*math.sin(t*1.3),0,.004*math.sin(t*1.9)));hi=I.head.matrix_world.translation;hj=J.head.matrix_world.translation;T0=V((CX,y2-.10,.78))
    if t<C1: u=t/C1;c=V((CX+lerp(1.45,1.05,u),y2-lerp(2.65,2.45,u),1.18));tg=T0+V((.03,0,0));ln=46;fs_=2.8
    elif t<C2: u=(t-C1)/(C2-C1);c=V((SI.x+.22,SI.y-1.62+.10*u,1.28));tg=V((SI.x-.02,SI.y,1.10));ln=54;fs_=2.4
    elif t<C3: u=(t-C2)/(C3-C2);c=V((SJ.x+.02,SJ.y-1.55,1.0));tg=V((SJ.x+.09,SJ.y,1.06));ln=48;fs_=2.4
    else: u=(t-C3)/(END-C3);c=V((CX+lerp(-.20,.10,u),y2-lerp(2.15,2.45,u),1.12));tg=T0+V((0,0,lerp(.12,.04,u)));ln=48;fs_=2.8
    if 'samping' in sys.argv: c=V((CX+2.2,y2-.35,.85));tg=V((CX,y2-.15,.62));ln=50;fs_=6
    if 'depan' in sys.argv: c=V((CX,y2-2.4,.9));tg=V((CX,y2,.55));ln=50;fs_=6
    co.location=c+g;co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=ln;cam.dof.aperture_fstop=fs_;cam.dof.focus_distance=(V((tg.x,y2-.12,tg.z))-co.location).length-.10
    ar.energy=26;q=tg;fo.location=q+(co.location-q).normalized()*2.0+V((.5,0,.5));fo.rotation_euler=(q-fo.location).to_track_quat('-Z','Y').to_euler()
rset.setup(sc,W,H,SPP)
fs=[int(x) for x in FR.split(',')] if ',' in FR else range(*map(int,FR.split('-')))
for f in fs:
    fn=f'{OUT}/{f:04d}.png'
    if os.path.exists(fn) and '-' in FR: continue
    a=time.time();frame(f);sc.render.filepath=fn+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(fn+'.tmp.png',fn);print('F',f,round(time.time()-a,1),flush=True)
