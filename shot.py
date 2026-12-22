import sys,time,os
from kit import *;import boy,world
W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);FR=sys.argv[4];OUT=sys.argv[5];os.makedirs(OUT,exist_ok=True)
FPS=24;DUR=8.
sc=reset();world.world();b=boy.Boy()
# kupu-kupu
bf=empty('bf');bw=[];wm=mat('wing','#f08a1d',.5);t=NT(wm);o=t.obj();d=t.n('VectorMath',{0:o},operation='LENGTH').outputs['Value'];bf.scale=(1.3,)*3;x=t.n('SeparateXYZ',{'Vector':o}).outputs
an=t.math('ARCTAN2',x[1],t.math('ABSOLUTE',x[0]));vn=t.ramp(t.math('ABSOLUTE',t.math('SUBTRACT',t.math('FRACT',t.math('MULTIPLY',an,2.6)),.5)),[(0,1.),(.07,1.),(.1,0.)])
base=t.ramp(t.math('MULTIPLY',d,16.),[(0,'#1c0d08'),(.12,'#d85a00'),(.5,'#e87400'),(.6,'#c94700'),(.66,'#120806'),(1,'#120806')])
dot=t.n('TexVoronoi',{'Vector':o,'Scale':150.}).outputs[0];rim=t.ramp(t.math('MULTIPLY',d,16.),[(0,0.),(.66,0.),(.68,1.)])
t.col(t.mix(t.math('MULTIPLY',rim,t.ramp(dot,[(0,1.),(.25,1.),(.3,0.)])),t.mix(vn,base,lin('#1a0b06')),lin('#fff1d8')));t.b.inputs['Specular IOR Level'].default_value=.1;t.b.inputs['Roughness'].default_value=.9
for sx in(-1,1):
    w=empty('w',bf);bw.append(w);vs=[(0,0,0)];
    for a in np.linspace(-1.25,1.35,26): r=.050*(1-.25*math.exp(-((a+.12)/.12)**2))*(1+.16*math.sin(a));vs.append((sx*r*math.cos(a),-r*math.sin(a),0))
    mesh('wing',vs,[[0,i,i+1] for i in range(1,26)],wm,w)
bd=tube('bd',mat('bb','#1a0e0a',.6),4,bf);settube(bd,[(0,-.024,0),(0,-.01,0),(0,.01,0),(0,.026,0)],[.003,.0045,.004,.002])
SIDE='side' in sys.argv;cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.dof.use_dof=True;cam.dof.aperture_fstop=2.2
ar=bpy.data.lights.new('fill','AREA');ar.energy=16;ar.size=1.6;ar.color=(1,.86,.72);fo=link(bpy.data.objects.new('fill',ar))
STEP=.30;D=1.89;T0=2.75
def dist(t):  # jarak tempuh, melambat halus
    v=D/(T0-.35);
    if t<T0-.7: return v*t
    u=min(1,(t-(T0-.7))/.7);return v*(T0-.7)+v*.7*(u-u*u/2)
D=dist(9)
def footw(t,k):
    """posisi telapak (jarak dunia), tinggi, putar. Kontak di f=0, menapak s.d. f=.6, lalu mengayun."""
    s=dist(t);cyc=2*STEP;ph=s/cyc+(.5 if k else 0)+.15;n=math.floor(ph+1e-6);f=max(0,ph-n);ctr=lambda n:(n-(.5 if k else 0)-.15+.3)*cyc
    if f<.6: y=ctr(n);z=0;p=lerp(-.38,0,sm(0,.11,f)) if f<.11 else .62*sm(.36,.6,f)**1.3
    else: u=(f-.6)/.4;y=lerp(ctr(n),ctr(n+1),sm(0,1,u));z=.05*math.sin(math.pi*u);p=lerp(.62,-.38,sm(0,.85,u))
    # putar di tumit saat mendarat, di pangkal jari saat menolak
    piv=.058 if p>0 else -.055;y+=piv*(1-math.cos(p));z+=abs(piv*math.sin(p))
    e=1-sm(T0-.34,T0-.02,t)
    if f>.6: z*=e
    return y,z,p*e
hprev=None
def pose(t):
    s=dist(t);go=1-sm(T0-.55,T0+.05,t);ph=s/(2*STEP)*2*math.pi+.94;br=math.sin(t*2.4)
    b.root.location=(0,D-s,0)
    st=sm(3.5,4.35,t)-sm(6.75,7.4,t)      # tangan terangkat untuk kupu-kupu
    land=sm(4.55,4.75,t)*(1-sm(6.3,6.5,t));squ=math.exp(-((t-4.8)/.16)**2);joy=sm(4.9,5.3,t)
    ant=math.exp(-((t-3.4)/.14)**2);won=sm(2.7,3.05,t)*(1-sm(4.9,5.2,t))
    b.hip.location=(-.017*math.sin(ph-.3)*go+.012*(1-go),0,lerp(.425,.414,go)-.013*math.cos(2*(ph-.5))*go-.02*math.exp(-((t-T0)/.16)**2)*.6+.002*br-.008*ant)
    b.hip.rotation_euler=(-.05*go,.05*math.sin(ph)*go+.035*(1-go),.13*math.sin(ph+1.57)*go)
    b.chest.rotation_euler=(.06*go+.02*won*0-.03*ant+.012*br-.03*st,-.05*math.sin(ph)*go-.05*(1-go)-.03*st,-.24*math.sin(ph+1.57)*go+.10*st)
    b.chest.scale=(1+.006*br,1+.012*br,1+.004*br)
    # arah pandang
    look=sm(2.35,2.75,t)*(1-sm(6.75,7.1,t));bp=bfly(t);cp=campos(t)
    bpy.context.view_layer.update()
    hw=b.head.matrix_world.translation;inv=(b.root.matrix_world.to_3x3()).inverted()
    dv=(bp-hw).normalized().lerp((cp-hw).normalized(),1-look) if t>2 else V((.05,-1,.02)).lerp((bp-hw).normalized(),look)
    yaw=math.atan2(dv.x,-dv.y);pit=math.asin(max(-1,min(1,dv.z/dv.length)))
    lag=max(0,sm(2.45,2.95,t)) if t<4 else 1
    b.sethead((-pit*.6*lag+.03*math.cos(2*ph)*go-.05*br*.2+.05*joy*math.sin(t*9)*math.exp(-(t-5.1)**2*3),.10*st-.12*sm(6.9,7.3,t)-b.chest.rotation_euler[1]-b.hip.rotation_euler[1],yaw*.62*lag+.0*go-(b.chest.rotation_euler[2]+b.hip.rotation_euler[2])*.8))
    bl=max([math.exp(-((t-q)/.055)**2) for q in(.7,2.4,4.45,6.85)])
    op=.90+.20*won-.03*joy;b.lids(max(0,op*(1-bl)),joy*.8,max(-.3,min(.3,yaw*.42)),max(-.16,min(.3,pit*.45)))
    b.setbrow(.15+.95*won+.45*joy+.4*squ,.35*won)
    gr=sm(6.95,7.25,t);o_=.003+.017*won+.022*joy+.008*gr;b.setmouth(lerp(.044,.027,won)+.018*joy+.004*gr,o_,.75*(1-won)+.35*joy)
    # kaki
    kd=[]
    for k in(0,1):
        sx=(-1,1)[k];y,z,p=footw(t,k);u=sm(T0-.35,T0+.1,t);ys=s+(.03 if k else -.02);z+=.03*math.sin(math.pi*u) if k==(0) else 0
        kd.append(b.setleg(k,(sx*.060,-(y-s),z),p,sx*.16))
    b.setsar(.012*math.sin(ph-.7)*go,.0,max(0,-kd[0].y-.03)*1.5,max(0,-kd[1].y-.03)*1.5)
    # lengan
    sw=math.sin(ph+1.57)
    for k in(0,1):
        sx=(-1,1)[k];q=sx*math.cos(ph-.25)*go
        rest=V((sx*(.185+.006*br),-.03-.135*q,-.045+.022*abs(q)+.045*max(0,q)))
        if k==1:
            up=V((.235,-.19,.215+.010*math.sin(t*3)-.012*squ));tg=rest.lerp(up,st)+V((.05,-.02,0))*math.sin(math.pi*st)
            mt=b.setarm(1,tg,(.5,.6-.3*st,-.75),V((-1,.1,0)).lerp(V((-.25,.25,-1)) if False else V((-.25,.45,.9)),st),st>.45,None if st<.05 else V((0,0,-1)).lerp(V((-.38,-.42,.62)),min(1,st*1.1)))
        else: b.setarm(0,rest+V((-.0,-.03,.05))*won,(-.5,.8,-.2),(1,.1,0),False)
    return st
def tipw():
    bpy.context.view_layer.update();return b.chest.matrix_world@(b.hand[1][1].matrix_local@V((-.008,.0,.098)))+V((0,-.012,.038))
def fly(t): return V((.68-.10*t+.05*math.sin(t*2.3),-.25+.05*math.cos(t*1.7),1.12+.045*math.sin(t*5.2)+.03*math.sin(t*3.1)))
PERCH=V((.17,-.27,.80))
def bfly(t):
    a=V((1.5,-.5,1.45)).lerp(fly(t),sm(1.3,3.0,t));u=sm(3.9,4.68,t);a=a.lerp(PERCH,u)+V((.09,0,.03))*math.sin(math.pi*u);return a.lerp(V((.62,-.35,1.75)),sm(6.35,7.7,t)**1.2)
def campos(t):
    u=sm(2.2,4.9,t);p=V((.28,D-dist(t)-2.75,.80)).lerp(V((.13,-1.72,.93)),u);return p+V((.006*math.sin(t*1.3),0,.005*math.sin(t*1.9)))
def frame(f):
    global PERCH
    t=f/FPS
    pose(5.5);PERCH=tipw()
    pose(t);on=sm(4.55,4.7,t)*(1-sm(6.32,6.4,t));p=bfly(t).lerp(tipw(),on);bf.location=p
    fl=(-.35-.6*math.sin(t*2*math.pi*8.5))*(1-on)+on*(-.30-.28*math.sin(t*4))
    bf.rotation_euler=(lerp(.95,1.0,on)+.15*math.sin(t*4)*(1-on),0,lerp(.9*math.sin(t*1.1)*.6,.25,on));bw[0].rotation_euler=(0,fl,0);bw[1].rotation_euler=(0,-fl,0)
    co.location=campos(t);u=sm(2.2,4.9,t);tg=V((0,D-dist(t),.63)).lerp(V((.045,0,.865)),u);co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=lerp(50,55,u);cam.dof.focus_distance=(b.head.matrix_world.translation-co.location).length-.17
    fo.location=co.location+V((.7,.3,.6));fo.rotation_euler=(V((0,D-dist(t),.85))-fo.location).to_track_quat('-Z','Y').to_euler()
_f=frame
def frame(f):
    _f(f)
    if SIDE: co.location=(3.2,D-dist(f/FPS),.62);co.rotation_euler=(math.pi/2,0,math.pi/2);cam.lens=62;cam.dof.use_dof=False
sc.render.engine='CYCLES';c=sc.cycles;c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='ACCURATE';c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=2;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
sc.render.use_persistent_data=True;sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.use_motion_blur=False
sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
sc.view_settings.exposure=.15
sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=10
c.use_light_tree=False;c.max_bounces=4
if 'cek' in sys.argv:
    # ukur geser telapak saat menapak + fase tangan-kaki
    pts={0:[],1:[]};cor=[]
    for q in range(0,72):
        t=q/FPS;pose(t);bpy.context.view_layer.update()
        for k in(0,1):
            ph=dist(t)/(2*STEP)+(.5 if k else 0)+.15;f=ph%1;w=b.root.matrix_world@b.foot[k].matrix_local@V((0,-.03,0));pts[k].append((t,f,w.y,w.z,math.floor(ph)))
        F=[b.foot[k].matrix_local.translation.y for k in(0,1)];H=[(b.root.matrix_world.inverted()@b.chest.matrix_world@b.hand[k][0].matrix_local).translation.y for k in(0,1)];cor.append((F[0]-F[1],H[0]-H[1]))
    for k in pts:
        g={}
        for t,f,y,z,n in pts[k]:
            if .12<f<.36: g.setdefault(n,[]).append(y)
        print('geser kaki',k,'mm:',[round((max(v)-min(v))*1000,1) for v in g.values() if len(v)>1],'z min mm',round(min(x[3] for x in pts[k])*1000,1))
    c=np.array(cor[:52]);print('korelasi tangan-kaki sisi sama (harus negatif):',round(np.corrcoef(c.T)[0,1],2));sys.exit()
fs=[int(x) for x in FR.split(',')] if ',' in FR or FR.isdigit() else range(*map(int,FR.split('-')))
for f in fs:
    fn=f'{OUT}/{f:04d}.png'
    if os.path.exists(fn) and '-' in FR: continue
    a=time.time();frame(f);print('pose',round(time.time()-a,1));sc.render.filepath=fn+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(fn+'.tmp.png',fn);print('F',f,round(time.time()-a,1),flush=True)
