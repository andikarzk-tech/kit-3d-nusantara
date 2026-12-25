"""Jaka pamit merantau; Ibu menangis; berpelukan. Kunci pose: python pamit.py W H SPP 0 OUT papan"""
import sys,time,os,json
from kit import *;import boy,ibu,world,rset
from gerak import *
W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);FR=sys.argv[4];OUT=sys.argv[5];os.makedirs(OUT,exist_ok=True);FPS=24
sc=reset();world.world();J=boy.Boy();I=ibu.Ibu()
KPL=V((5.6,13.2,-.30))
for nm in('boat','mast','sail'):
    a=bpy.data.objects[nm];o=a.copy();sc.collection.objects.link(o);o.matrix_world=M.Translation(KPL)@M.Rotation(.35,4,'Z')@M.Scale(2.3,4)@M.Translation(V((-1.,-9.2,.26)))
cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.dof.use_dof=True
ar=bpy.data.lights.new('fill','AREA');ar.size=1.8;ar.color=(1,.86,.72);fo=link(bpy.data.objects.new('fill',ar))
# buntalan kain batik bekal merantau, di tanah dekat kaki Jaka
bn=boy.batik(False,1.1,('#5a1f1a','#e8cf9c','#a8552f','#33130f'));BN=blob('buntalan',[('s',(0,0,.105),(.125,.105,.100)),('s',(.02,.01,.17),(.07,.06,.05)),('c',(0,0,.19),(0,0,.235),.026,.022),('c',(0,0,.225),(.085,-.01,.275),.022,.012),('c',(0,0,.225),(-.080,.01,.268),.022,.012)],.007,5,bn,None,1)
vis=lambda n,t:list(SH['S']);PI_=Pemain(I,'ibu',None,vis);PJ=Pemain(J,'jaka',None,vis);AI,AJ=Airmata(I),Airmata(J)
def ibu_dada(): return (V((.030,-.150,.120)),V((.75,.1,-.6)),V((0,1,0)),V((-1,.12,.30)),0)
def papan(i):
    t=1.;world.anim(t);hm=lambda o:o.head.matrix_world.translation.copy()
    for a in(AI,AJ):
        for k in(0,1): a.isi(k,-1)
    BN.location=(.52,-.02,0);BN.rotation_euler=(0,0,.5)
    if i<2:
        for _ in(0,1):
            PJ.berdiri(t,V((.27,-.03,0)),-.62,dict(mata=[(hm(I),1.)],ikut=.42,alis=.3,sedih=1.2,murung=.6,buka=.9),condong=.03)
            PI_.berdiri(t,V((-.27,.06,0)),.95,dict(mata=[(hm(J),1.)],ikut=.72,alis=.45 if i==0 else -.2,sedih=1.1 if i==0 else 2.3,murung=.35 if i==0 else 1.,buka=.86 if i==0 else .60),lengan=(None,ibu_dada()) if i==0 else (None,ibu_dada()),sedu=(0,0) if i==0 else (.8,.35),ph=2)
        if i==1: AI.isi(0,.62);AI.isi(1,.30)
    else:
        q=V((-.135,.03,0));pj=V((.150,-.01,0));yj=-math.pi/2+.10
        for _ in(0,1):
            PI_.berdiri(t,q,math.pi/2-.10,dict(kepala=(.14,-.10,-.42),buka=-.15,alis=.1,sedih=2.,murung=.9),condong=.03,sedu=(.5,.3),lengan=(pegang(V((.255,-.105,.80)),(.2,-1,-.3),(-.9,.35,0),(.55,.35,-.35)),pegang(V((.235,.11,.70)),(.2,1,-.3),(-1,-.2,0),(.6,-.6,-.1))),ph=2)
            PJ.berdiri(t,pj,yj,dict(kepala=(-.02,.10,.98),buka=-.15,alis=0.,sedih=2.),condong=.10,pinggul=.405,sedu=(.9,.4),lengan=(pegang(V((-.115,.175,.66)),(.3,1,-.4),(0,-1,0),(-1,-.1,.1)),pegang(V((-.115,-.150,.64)),(.4,-1,-.4),(0,1,0),(-1,.12,.12))),kaki=((0,-.0),(0,.03)))
        AJ.isi(0,.45);AJ.isi(1,.75);AI.isi(0,.5);AI.isi(1,.8)
    bpy.context.view_layer.update()
    C=[(V((.05,-3.1,1.05)),V((.05,0,.74)),46,3.2,15),(V((.62,-1.28,1.20)),V((-.24,.03,1.16)),52,2.2,8),(V((.25,-3.0,1.00)),V((.06,0,.72)),46,3.2,15),(V((.10,-1.75,1.12)),V((.02,0,1.02)),50,2.4,9)][i]
    for a in sys.argv: 
        if a=='atas': C=(V((.05,-.6,3.2)),V((.05,0,.8)),46,9,15)
        if a=='belakang': C=(V((-1.8,1.6,1.1)),V((.0,0,.8)),46,9,15)
    co.location,tg,cam.lens,cam.dof.aperture_fstop,e=C;co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();cam.dof.focus_distance=(tg-co.location).length-.12;ar.energy=e*2.4
    fo.location=tg+(co.location-tg).normalized()*2.2+V((.7,0,.5));fo.rotation_euler=(tg-fo.location).to_track_quat('-Z','Y').to_euler()
rset.setup(sc,W,H,SPP)
for i in map(int,FR.split(',')): papan(i);sc.render.filepath=f'{OUT}/{i:04d}.png';bpy.ops.render.render(write_still=True)
