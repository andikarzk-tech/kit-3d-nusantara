import sys,time,os
from kit import *;import boy,world,rset
W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);FR=sys.argv[4];OUT=sys.argv[5];os.makedirs(OUT,exist_ok=True);FPS=24;OFF=.30
sc=reset();world.world();b=boy.Boy()
cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.dof.use_dof=True;cam.dof.aperture_fstop=2.4
ar=bpy.data.lights.new('fill','AREA');ar.energy=16;ar.size=1.6;ar.color=(1,.86,.72);fo=link(bpy.data.objects.new('fill',ar));fo.location=(.85,-1.6,1.5);fo.rotation_euler=(V((0,0,.85))-fo.location).to_track_quat('-Z','Y').to_euler()
# bentuk mulut: (lebar, buka, senyum)
SH=dict(S=(.052,.003,.80),A=(.047,.027,.42),a=(.045,.018,.45),O=(.026,.021,.05),U=(.021,.013,.0),I=(.050,.009,.70),e=(.040,.011,.40),c=(.043,.006,.45),M=(.043,.0,.35),k=(.042,.009,.40),j=(.034,.008,.25),G=(.058,.024,1.0))
TR=[(0,'S'),(.72,'S'),(.79,'a'),(.86,'A'),(.95,'a'),(1.0,'k'),(1.09,'O'),(1.30,'O'),(1.39,'c'),(1.48,'A'),(1.55,'a'),(1.59,'M'),(1.645,'M'),(1.71,'a'),(1.77,'a'),(1.83,'k'),(1.91,'U'),(1.98,'U'),(2.06,'j'),(2.10,'j'),(2.18,'A'),(2.26,'a'),(2.34,'k'),(2.43,'A'),(2.68,'A'),(2.90,'S'),
 (3.30,'S'),(3.40,'M'),(3.455,'M'),(3.55,'A'),(3.62,'a'),(3.73,'U'),(3.80,'U'),(3.88,'c'),(3.97,'e'),(4.05,'k'),(4.14,'A'),(4.20,'a'),(4.28,'k'),(4.37,'j'),(4.45,'e'),(4.505,'k'),(4.58,'I'),(4.64,'I'),(4.70,'c'),(4.79,'A'),(4.87,'a'),(4.99,'c'),(5.10,'A'),(5.16,'a'),(5.21,'c'),(5.29,'I'),(5.38,'I'),(5.47,'k'),(5.56,'A'),(5.63,'a'),(5.675,'M'),(5.735,'M'),(5.79,'U'),(5.88,'U'),(5.96,'k'),(6.05,'U'),(6.17,'U'),(6.42,'G'),(9,'G')]
def visem(a):
    a+=.025
    for (t0,x),(t1,y) in zip(TR,TR[1:]):
        if t0<=a<t1: u=(a-t0)/(t1-t0);u=u*u*(3-2*u);return [lerp(p,q,u) for p,q in zip(SH[x],SH[y])]
    return SH['G']
# pose lengan: target, siku, telapak, arah jari, terbuka
def R(sx): return (V((sx*.190,-.03,-.045)),V((sx*.5,.7,-.5)),V((-sx,.1,0)),V((sx*.04,-.18,-1)),0)
WV=(V((.262,-.12,.335)),V((.7,.25,-.6)),V((-.1,-1,.1)),V((.12,-.1,1)),1)
CH=(V((.075,-.158,.105)),V((.75,.1,-.6)),V((0,1,0)),V((-1,.12,.22)),1)
OP=(V((.215,-.175,.05)),V((.6,.5,-.6)),V((-.35,-.3,.9)),V((.35,-.85,.35)),1)
SHW=(V((-.262,-.045,.165)),V((-.6,.2,-.8)),V((.15,-.8,.55)),V((-.85,.12,.50)),1)
KR=[(0,R(1)),(.30,R(1)),(.72,WV),(1.55,WV),(2.12,CH),(3.05,CH),(3.62,OP),(4.9,OP),(5.45,R(1)),(9,R(1))]
KL=[(0,R(-1)),(4.75,R(-1)),(5.35,SHW),(6.9,SHW),(9,R(-1))]
def arm(K,t):
    for (t0,x),(t1,y) in zip(K,K[1:]):
        if t0<=t<t1:
            u=sm(t0,t1,t);o=[p.lerp(q,u) for p,q in zip(x[:4],y[:4])];o[0]=o[0]+V((0,-.045,0))*math.sin(math.pi*u)*(x is not y);return o,(x[4] if u<.45 else y[4])
bmp=lambda t,c,w:math.exp(-((t-c)/w)**2)
def pose(t):
    a=t+OFF;br=math.sin(t*2.3);b.root.location=(0,0,0);w=visem(a)
    wsh=.013*math.sin(t*1.05+.6)+.012*sm(4.9,5.4,a)-.006*sm(3.3,3.7,a);lean=sm(3.35,3.75,a)*(1-sm(5.0,5.5,a))
    b.hip.location=(wsh,0,.425+.002*br-.005*bmp(a,.86,.12)-.004*bmp(a,2.2,.12));b.hip.rotation_euler=(.03*lean,-wsh*2.2,-.05*sm(5,5.5,a))
    b.chest.rotation_euler=(.012*br+.075*lean-.03*bmp(a,.95,.25),wsh*3.2,.07*bmp(a,1.0,.5)-.16*sm(4.95,5.5,a)*(1-.45*sm(6.5,7,a)));b.chest.scale=(1+.006*br,1+.012*br,1+.004*br)
    nod=.10*bmp(a,.92,.11)+.10*bmp(a,2.24,.11)+.05*bmp(a,2.5,.14)+.06*bmp(a,3.58,.11)+.09*bmp(a,4.80,.12)+.10*bmp(a,5.58,.11)-.05*bmp(a,6.1,.2)
    lk=bmp(a,5.5,.30)  # melirik sekilas ke arah kampung
    yaw=.05*math.sin(t*1.3)+.03-.42*lk;roll=.09*bmp(a,1.1,.5)-.13*lean+.09*sm(6.1,6.6,a)-.05*sm(1.9,2.3,a)*(1-sm(2.9,3.3,a))
    b.sethead((nod-.04*lean-.02*br,roll-b.chest.rotation_euler[1]-b.hip.rotation_euler[1],yaw-(b.chest.rotation_euler[2]+b.hip.rotation_euler[2])*.85))
    joy=.35+.3*bmp(a,2.55,.4)+.45*sm(6.2,6.6,a);q=lean
    bl=max(bmp(a,c,.05) for c in(.5,1.42,3.1,4.32,5.26,6.55))
    b.lids(max(0,(.95+.13*q+.1*bmp(a,.95,.2)-.10*sm(6.2,6.6,a))*(1-bl)),joy*.7,max(-.3,min(.3,-yaw*.55-.30*lk+.05)),.02-nod*.5)
    b.setbrow(.30+.75*bmp(a,.95,.3)+.85*q+.35*bmp(a,2.3,.3)+.5*bmp(a,5.6,.35)+.3*sm(6.2,6.6,a),.12*q);b.setmouth(*w)
    for k in(0,1): sx=(-1,1)[k];kk=b.setleg(k,(sx*.066,-.03 if k else .02,0),0,sx*.2)
    b.setsar(.006*math.sin(t*1.7)-wsh*.4,.004*math.sin(t*2.1),.035,.035)
    for k,K in((0,KL),(1,KR)):
        (tg,pl,pm,hd),o=arm(K,a)
        if k==1:
            v=sm(.6,.8,a)*(1-sm(1.5,1.75,a));z=math.sin((a-.72)*2*math.pi*2.4)*v;tg=tg+V((.028*z,0,-.006*abs(z)));hd=hd+V((.42*z,0,0))
            tg=tg+V((0,-.008,-.012))*(bmp(a,2.25,.09)+bmp(a,3.6,.09)+bmp(a,4.8,.09))
        b.setarm(k,tg+V((0,0,.003*br)),pl,pm,o,hd)
def frame(f):
    t=f/FPS;pose(t);u=sm(0,6.6,t);co.location=V((.26,-2.02,.93)).lerp(V((.12,-1.62,.965)),u)+V((.005*math.sin(t*1.3),0,.004*math.sin(t*1.9)));tg=V((.0,0,.845)).lerp(V((-.01,0,.885)),u)
    co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=52;bpy.context.view_layer.update();cam.dof.focus_distance=(b.head.matrix_world.translation-co.location).length-.17
rset.setup(sc,W,H,SPP)
if 'cek' in sys.argv:
    bad=[]
    for f in range(168):
        frame(f);dg=bpy.context.evaluated_depsgraph_get()
        for k in(0,1):
            e=b.arm[k].evaluated_get(dg);me=e.to_mesh();v=np.array([x.co for x in me.vertices]);L=(v.max(0)-v.min(0)).max() if len(v) else 0;P=[p.co.to_3d() for p in b.arm[k].data.splines[0].points]
            if L<.12 or not np.isfinite(v).all(): bad.append((f,k,round(float(L),3),len(v),b.arm[k].data.splines[0].points[0].radius))
            e.to_mesh_clear()
    print('BAD',bad);sys.exit()
fs=[int(x) for x in FR.split(',')] if ',' in FR else range(*map(int,FR.split('-')))
for f in fs:
    fn=f'{OUT}/{f:04d}.png'
    if os.path.exists(fn) and '-' in FR: continue
    a=time.time();frame(f);sc.render.filepath=fn+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(fn+'.tmp.png',fn);print('F',f,round(time.time()-a,1),flush=True)
