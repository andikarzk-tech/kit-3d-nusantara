"""Ibu dan Jaka berjalan bergandengan di jalan kampung. Kamera: depan, samping, kaki, depan dekat."""
import sys,time,os,json
from kit import *;import boy,ibu,world,rset
from gerak import *
W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);FR=sys.argv[4];OUT=sys.argv[5];os.makedirs(OUT,exist_ok=True);FPS=24
DLG=json.load(open('out/dialog.json'));BR=DLG['baris'];G={g['siapa']:g for g in DLG['langkah']};sc=reset();world.world();J=boy.Boy();I=ibu.Ibu()
cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.dof.use_dof=True
ar=bpy.data.lights.new('fill','AREA');ar.size=1.8;ar.color=(1,.86,.72);fo=link(bpy.data.objects.new('fill',ar))
Y0=6.1;vis=pembaca_mulut(BR,('ibu','jaka'))
def jejak(off):
    def f(d): y=Y0-d;x=.22*math.sin(y*.55)*sm(0,2.4,y);return x+off,y
    return f
PI_=Pemain(I,'ibu',jejak(-.235),vis);PJ=Pemain(J,'jaka',jejak(.225),vis);V_=G['ibu']['v'];END=DLG['frame']/FPS
C1=BR[0]['selesai']+.30;C3=BR[1]['mulai']-.35;C2=C1+(C3-C1)*.56;bmp=lambda t,c,w:math.exp(-((t-c)/w)**2)
kata=lambda i,k:next((t for t,q in BR[i]['kata'] if q.lower()==k.lower()),BR[i]['mulai'])
tKi=kata(0,'kita');tPu=kata(0,'pulang');tBe=kata(1,'Besok');tPa=kata(1,'pantai');tBu=kata(1,'Bu')
def titik(t):
    x,y=jejak(.045)(V_*t);cy=2*G['ibu']['langkah'];return V((x,y-.045-.040*math.cos((V_*t/cy+G['ibu']['off'])*2*math.pi+2.9),.585+.006*math.cos(4*math.pi*V_*t/cy)))
def pose(t):
    world.anim(t);im=I.head.matrix_world.translation.copy();jm=J.head.matrix_world.translation.copy();x,y=jejak(0)(V_*t);dpn=V((x,y-6,1.0))
    a=sm(.45,.85,t)*(1-sm(BR[0]['selesai']+.2,BR[0]['selesai']+.8,t))*.85+sm(tBe-.05,tBe+.45,t)*.9
    PI_.jalan(t,G['ibu'],dict(mata=[(jm,a),(dpn+V((0,0,.3)),1-a)],nod=.06*bmp(t,tKi+.1,.12)+.06*bmp(t,tPu+.12,.13)+.06*bmp(t,tBu+.45,.16),alis=.28+.35*bmp(t,BR[0]['mulai']+.1,.3)+.3*bmp(t,tPa,.5),senyum=.5+.3*sm(tBu,tBu+.4,t),kedip=(.4,C1-.2,C2+.5,tBe+.35,tBu+.55)),gaya=.62,lengan=(None,gandeng(titik,False,1)))
    b=sm(BR[0]['mulai']+.15,BR[0]['mulai']+.6,t)*(1-sm(BR[0]['selesai']+.1,BR[0]['selesai']+.6,t))*.85+sm(BR[1]['mulai']-.45,BR[1]['mulai']-.02,t)*.88
    PJ.jalan(t,G['jaka'],dict(mata=[(im,b),(dpn,1-b)],nod=.07*bmp(t,tBe+.1,.11)+.08*bmp(t,tPa+.1,.12)-.05*bmp(t,tBu+.1,.2),alis=.3+.5*bmp(t,tPa,.4)+.8*sm(tBu-.3,tBu,t),sedih=.15*sm(tBu-.3,tBu,t),senyum=.45,buka=.96,kedip=(BR[0]['mulai']+.35,C1+.8,C3+.1,tPa+.4)),gaya=1.,lengan=(gandeng(titik,True,-1),None))
def frame(f):
    t=f/FPS
    for o in sc.objects:
        if o.name.split('.')[0] in('bp','br'): o.hide_render=(C1<=t<C3) or 'kaki' in sys.argv
    pose(t);pose(t);bpy.context.view_layer.update();x,y=jejak(0)(V_*t);g=V((.005*math.sin(t*1.3),0,.004*math.sin(t*1.9)));fs_=2.8
    if t<C1: u=t/C1;c=V((x*.5+.30,y-lerp(3.75,3.25,u),1.0));tg=V((x,y,.76));ln=50
    elif t<C2: u=(t-C1)/(C2-C1);c=V((x+2.55,y-lerp(1.75,1.35,u),.92));tg=V((x,y-.02,.74));ln=48
    elif t<C3: u=(t-C2)/(C3-C2);c=V((x+1.25,y-lerp(1.05,.85,u),.30));tg=V((x+.03,y-.03,.17));ln=50;fs_=3.5
    else: u=(t-C3)/(END-C3);c=V((x+.14,y-lerp(2.85,2.55,u),1.05));tg=V((x+.02,y,.95));ln=52
    if 'kaki' in sys.argv: c=V((x+1.9,y-.15,.28));tg=V((x,y,.24));ln=62;fs_=8
    co.location=c+g;co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=ln;cam.dof.aperture_fstop=fs_;cam.dof.focus_distance=(V((x,y,tg.z))-co.location).length-.12
    q=V((x,y,.9 if tg.z>.4 else .2));ar.energy=30 if tg.z>.4 else 12;fo.location=q+(co.location-q).normalized()*2.1+V((.4,0,.5));fo.rotation_euler=(q-fo.location).to_track_quat('-Z','Y').to_euler()
rset.setup(sc,W,H,SPP)
if 'cek' in sys.argv:
    R={}
    for f in range(DLG['frame']):
        t=f/FPS;frame(f)
        for P in(PI_,PJ):
            gg=G[P.n];b=P.o
            for k in(0,1):
                ph=V_*t/(2*gg['langkah'])+gg['off']+(.5 if k else 0);fz=ph%1;w=b.root.matrix_world@(b.foot[k].matrix_local@V((0,-.02,0)));kb=b.tekuk[k][0];zs=min((b.foot[k].matrix_local@v.co.lerp(q.co,kb.value)).z for v,q in list(zip(b.foot[k].data.vertices,kb.data))[::40])
                if .14<fz<.34: R.setdefault((P.n,k,math.floor(ph)),[]).append(w.xy.copy())
                R.setdefault((P.n,'z'),[]).append(zs)
        R.setdefault('tangan',[]).append((J.chest.matrix_world@J.hand[0][0].matrix_local.translation-titik(t)).length);R.setdefault('tanganI',[]).append((I.chest.matrix_world@I.hand[1][0].matrix_local.translation-titik(t)).length)
    # motif: seberapa jauh titik kain berputar mengelilingi lengan (derajat) terhadap arah luar badan
    for P in(PI_,PJ):
        for k in(0,1):
            Z=[]
            for f in range(0,DLG['frame'],2):
                pose(f/FPS);o=P.o.slv[k];n,seg,ring=o['kain'];v=[o.data.vertices[8*seg+i].co for i in range(seg)];c=sum(v,V())/seg;e=(v[0]-c).normalized();ax=(sum([o.data.vertices[9*seg+i].co for i in range(seg)],V())/seg-c).normalized();rf=(ax.cross(V((0,1,0))) if abs(ax.y)<.8 else ax.cross(V((1,0,0)))).normalized();Z.append(math.degrees(math.atan2(e.dot(ax.cross(rf)),e.dot(rf))))
            Z=np.unwrap(np.radians(Z));print('putaran motif lengan',P.n,k,'derajat maks',round(math.degrees(Z.max()-Z.min()),1))
    for n in('ibu','jaka'):
        g_=[max((a-b).length for a in q for b in q)*1000 for k,q in R.items() if isinstance(k,tuple) and k[0]==n and k[1]!='z' and len(q)>1];print('geser telapak',n,'maks mm',round(max(g_),1),'| telapak terendah mm',round(min(R[(n,'z')])*1000,1))
    print('jarak pergelangan ke titik gandeng Jaka',round(min(R['tangan']),3),round(max(R['tangan']),3),'Ibu',round(min(R['tanganI']),3),round(max(R['tanganI']),3));print('potongan',[round(q*24) for q in(C1,C2,C3,END)]);sys.exit()
fs=[int(x) for x in FR.split(',')] if ',' in FR else range(*map(int,FR.split('-')))
for f in fs:
    fn=f'{OUT}/{f:04d}.png'
    if os.path.exists(fn) and '-' in FR: continue
    a=time.time();frame(f);sc.render.filepath=fn+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(fn+'.tmp.png',fn);print('F',f,round(time.time()-a,1),flush=True)
