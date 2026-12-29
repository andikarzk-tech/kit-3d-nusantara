"""Gerak Episode 1. python ia_ep01_gerak.py waktu.json W H SPP awal-akhir|f,f,f OUT [langkah]"""
import sys,os,json,time
from kit import *;import anak,rset,dongeng as d
from ia_mesin import *
G=json.load(open(sys.argv[1]));W,H,SPP=map(int,sys.argv[2:5]);FR=sys.argv[5];OUT=sys.argv[6];LK=int(sys.argv[7]) if len(sys.argv)>7 else 1;os.makedirs(OUT,exist_ok=True);BR=G['baris'];AD={a['no']:a for a in G['adegan']}
q=lambda no,s:next(b for b in BR if b['adegan']==no and b['siapa']==s)
M=lambda no,s:q(no,s)['mulai'];Z=lambda no,s:q(no,s)['selesai'];S0=lambda n:AD[n]['mulai'];S1=lambda n:AD[n]['selesai']
def siap(n):
    """bangun set, aktor, dan fungsi frame(t) untuk satu adegan"""
    sc=reset();d.KEP.clear();d.KEP_L.clear();d.PINTU.clear();a0,z0=S0(n),S1(n)
    if n==1: d.halaman(.95,2.7,.9,9.)
    elif n==2: d.halaman(0,1.25,.95,7.)
    elif n==3: d.halaman(.46,1.95,1.45,9.)
    elif n==5: d.hutan(1.05,1.75,.85)
    else: d.hutan()
    I,A=anak.Ibel(),anak.Abel();cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.clip_end=400;rset.setup(sc,W,H,SPP);kn=[o for o in bpy.data.objects if o.name.startswith('kunang')];ak=lambda b,nm,K,j=None,s=1:Aktor(b,nm,K,BR,j,s)
    if n==1:
        t0=a0-.25;a=ak(A,'abel',[dict(t=a0,e='senang',yaw=.9,pos=(.22,1.05)),dict(t=a0+1.98,e='senang',r='tunjuk',yaw=.55,kp=(-.05,0,.25),lompat=[]),dict(t=Z(1,'abel')+.05,e='senang',r='turun',yaw=.15,kp=(0,.05,-.5)),dict(t=M(1,'ibel')+.75,e='penasaran',r='turun',yaw=1.2,kp=(0,0,.1))],dict(t0=t0,t1=a0+2.0,p0=(-.98,1.24),p1=(.22,1.05),langkah=.235),1);a.K[0]['lompat']=[(M(1,'abel')+1.42,.070),(M(1,'abel')+1.80,.055)]
        i=ak(I,'ibel',[dict(t=a0,e='kaget',l='turun',r='turun',yaw=.7,pos=(-.46,1.35)),dict(t=M(1,'ibel')-.15,e='kaget',l='turun',r='turun',yaw=.55,kp=(0,0,.1)),dict(t=M(1,'ibel')+.70,e='penasaran',l='turun',r='raih',yaw=.65)],dict(t0=a0+1.0,t1=a0+3.05,p0=(-1.62,1.52),p1=(-.46,1.35),langkah=.235),2)
        def ex(t): e=ease((t-a0)/(z0-a0));pintu(0,1.+.22*g(t*3.1)+.1*g(t*7));kamera(co,(lerp(-.30,.02,e),lerp(-2.75,-2.15,e),lerp(.88,.80,e)),(lerp(.10,.22,e),1.,lerp(.95,.88,e)),36,5.,(0,1.1,.7))
    if n==2:
        a=ak(A,'abel',[dict(t=a0,e='kaget',yaw=-1.10,pos=(.45,.40),kp=(0,.02,-.05)),dict(t=a0+1.9,e='penasaran',l='turun',r='turun',yaw=-1.05,kp=(.05,0,-.05)),dict(t=M(2,'abel')-.12,e='senang',l='raih',r='turun',yaw=-1.0,kp=(.08,0,.10)),dict(t=Z(2,'abel')+.02,e='senang',l='turun',yaw=-.9,kp=(0,.05,-.30))],s=3)
        i=ak(I,'ibel',[dict(t=a0,e='penasaran',l='turun',r='turun',yaw=1.05,pos=(-.42,.42),kp=(.10,0,.05)),dict(t=M(2,'ibel')+.9,e='penasaran',r='dagu',yaw=.85,kp=(0,.05,.10)),dict(t=M(2,'abel')+.2,e='kaget',l='turun',r='turun',yaw=1.0,kp=(.12,0,.05)),dict(t=Z(2,'abel')+.05,e='senang',yaw=.9,kp=(0,0,.10))],s=4);ky=d.kunci((.12*.78,.33,.285),.62,0.,1.2);E=bpy.data.materials['emask'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];kx=M(2,'abel')+.35
        def ex(t): e=ease((t-a0)/(z0-a0));pintu(0,1+.12*g(t*3));ky.rotation_euler=(0,.06*g(t*2.4),0);E.default_value=1.2+3.*bmp(t,kx,.35)+.5*bmp(t,kx+.8,.3);kamera(co,(0,lerp(-2.12,-1.84,e),.80),(lerp(0,.03,e),.6,lerp(.68,.62,e)),38,5.,(0,.45,.6))
    if n==3:
        bk=Z(3,'ibel');P=math.pi
        i=ak(I,'ibel',[dict(t=a0,e='senang',l='turun',r='turun',yaw=P-.75,pos=(-.46,.30),kp=(0,.02,-.05)),dict(t=a0+.35,e='senang',l='gandengT',r='turun',yaw=P-.75,kp=(.05,0,-.25)),dict(t=M(3,'ibel')+1.25,e='senang',yaw=P-.05,kp=(-.03,0,0)),dict(t=bk+.45,e='kaget',l='gandengT',r='turun',yaw=P-.05,kp=(-.05,0,0))],s=5)
        a=ak(A,'abel',[dict(t=a0,e='senang',l='turun',r='turun',yaw=P+.55,pos=(-.04,.30),kp=(-.03,0,.1)),dict(t=a0+.45,e='senang',l='turun',r='gandengP',yaw=P+.45,kp=(-.05,0,.15)),dict(t=M(3,'ibel')+1.35,e='senang',yaw=P+.05,kp=(-.03,0,0)),dict(t=bk+.45,e='kaget',l='turun',r='gandengP',yaw=P+.05,kp=(-.05,0,0))],s=6)
        ky=d.kunci((0,0,0),.62,0.,1.2);ky.parent=d.PINTU['engsel'];ky.location=(.195+.12,-.075,.27)
        def ex(t): o=ease((t-bk-.25)/1.3);e=ease((t-a0)/(z0-a0));u=max(0,t-bk-.25);pintu(o,1+.12*g(t*3)+9.*o+(u*3.2)**2*.6);sc.view_settings.exposure=.30+min(4.,(max(0,u-1.0)*2.3)**1.6);kamera(co,(lerp(-.06,.06,e),lerp(-2.35,-1.75,ease((t-bk)/3.)),.95),(.04,.6,lerp(.80,.74,e)),36,5.,(0,.4,.7))
    if n==4:
        a=ak(A,'abel',[dict(t=a0,e='kaget',l='turun',r='turun',yaw=-.15,pos=(.26,.0),kp=(-.16,.05,.30),mata=(.10,.12)),dict(t=a0+.75,e='kaget',l='turun',r='turun',yaw=-.30,kp=(-.20,0,-.35),mata=(-.10,.14)),dict(t=M(4,'abel')-.12,e='senang',l='sorak',r='sorak',yaw=-.30,kp=(-.16,.05,-.15)),dict(t=Z(4,'abel')+.05,e='senang',l='turun',r='turun',yaw=-.35,kp=(-.05,0,-.35)),dict(t=M(4,'ibel')+1.0,e='senang',l='kepal',r='kepal',yaw=-.15,kp=(-.04,.06,-.1))],s=7);a.K[0]['lompat']=[(M(4,'abel')+.05,.06),(M(4,'ibel')+1.15,.055),(M(4,'ibel')+1.55,.05)]
        i=ak(I,'ibel',[dict(t=a0,e='kaget',l='turun',r='turun',yaw=.05,pos=(-.24,.08),kp=(-.16,0,-.30),mata=(-.10,.14)),dict(t=a0+.9,e='kaget',l='turun',r='turun',yaw=.12,kp=(-.18,0,.25),mata=(.10,.12)),dict(t=M(4,'ibel')-.12,e='senang',r='turun',yaw=.50,kp=(.05,0,.15)),dict(t=M(4,'ibel')+.95,e='senang',l='pundak',r='pundak',yaw=.10,kp=(-.05,.04,0))],s=8)
        def ex(t): e=ease((t-a0)/(z0-a0)*1.15);sc.view_settings.exposure=.30+3.2*max(0,1-(t-a0)/.55)**2;kamera(co,(lerp(.10,-.04,e),lerp(-1.75,-2.60,e),lerp(.78,.52,e)),(0,0,lerp(.82,1.00,e)),32,5.,(0,0,.8))
    if n==5:
        tp=a0+.45;pc=Z(5,'abel')+.25;tb=Z(5,'ibel')+.15
        a=ak(A,'abel',[dict(t=a0,e='senang',l='turun',r='turun',yaw=.15,pos=(-.31,.0),kp=(-.05,0,0)),dict(t=tp+.05,e='kaget',yaw=.75,kp=(-.02,0,.1)),dict(t=M(5,'abel')+.25,e='takut',l='turun',r='tunjuk',yaw=.75),dict(t=pc,e='kaget',l='pipi',r='pipi',yaw=.6,kp=(-.10,0,.05)),dict(t=tb,e='takut',l='dekap',r='dekap',yaw=.45,kp=(-.16,0,.1))],s=9)
        i=ak(I,'ibel',[dict(t=a0,e='senang',l='turun',r='turun',yaw=.05,pos=(.10,.24),kp=(-.05,0,.1)),dict(t=tp+.12,e='kaget',l='turun',r='turun',yaw=.80,kp=(0,0,.05)),dict(t=pc,e='kaget',l='turun',r='pundak',yaw=.60,kp=(-.14,0,.05)),dict(t=M(5,'ibel')+.5,e='takut',l='turun',r='raih',yaw=.50,kp=(-.14,0,.05)),dict(t=tb,e='sedih',l='turun',r='turun',yaw=.40,kp=(-.20,0,.05))],s=10)
        U=[V((.32+.50*math.cos(v),.12+.10*(k%3-1),1.02+.48*math.sin(v))) for k,v in enumerate(np.linspace(-.5,3.4,7))];Pk=V((1.05+.12*.8,1.75-.62*.85,.30*.85));d.keping([tuple(Pk)]*7,.042);ky=d.kunci(tuple(Pk),.60,0.,1.5);R0=[o.rotation_euler.copy() for o in d.KEP]
        def ex(t):
            o=1-ease((t-a0-.12)/(tp-a0-.12));pintu(o*.9,1+3*o-.45*(1-o));sc.view_settings.exposure=.30+.5*bmp(t,pc,.10);v=t-pc;gx=mul((t-tp)/(pc-tp));ky.location=Pk+V((.006*g(t*40)*gx,0,0));[setattr(c,'hide_render',v>0 or t<tp-.02) for c in ky.children]
            for k,(o_,l_) in enumerate(zip(d.KEP,d.KEP_L)):
                e=1-math.exp(-3.2*max(0,v-.03*k));p=Pk.lerp(U[k],e)+V((0,-.35*g(math.pi*mul(e)),.05*g(t*2+k*1.3)*e));w=max(0,t-tb-.05*k);p+=V(((-1)**k*.5*w,.3*w,2.2*w*w));o_.location=p;l_.location=p+V((0,-.06,0));o_.rotation_euler=(R0[k].x+v*1.3,R0[k].y+v*(1+.2*k),R0[k].z);o_.hide_render=v<0;l_.data.energy=.7 if v>0 else 0
            e=ease((t-a0)/(z0-a0));kamera(co,(lerp(.02,.10,e),lerp(-2.45,-2.75,e),.90),(.20,.4,lerp(.82,.94,e)),36,5.,(.05,.1,.8))
    if n==6:
        c=q(6,'ibel');k2=c['mulai']+(c['selesai']-c['mulai'])*.50
        a=ak(A,'abel',[dict(t=a0,e='takut',l='dekap',r='dekap',yaw=-.15,pos=(.25,.02),kp=(.02,0,.1)),dict(t=M(6,'abel')-.10,e='takut',yaw=-.55,kp=(-.08,0,-.10)),dict(t=c['mulai']+1.0,e='sedih',yaw=-.55,kp=(-.14,0,-.10),mulut=(.040,.004,-.35)),dict(t=k2+.5,e='penasaran',l='dekap',r='dekap',yaw=-.55,kp=(-.10,0,-.12),mulut=(.042,.004,.55)),dict(t=c['selesai']-.05,e='senang',l='dekap',r='dekap',yaw=-.50,kp=(0,0,-.10))],s=11)
        i=ak(I,'ibel',[dict(t=a0,e='takut',l='turun',r='turun',yaw=.20,pos=(-.235,.0),kp=(-.10,0,.0)),dict(t=M(6,'abel')+.35,e='sedih',l='turun',r='turun',yaw=.60,kp=(.02,0,.12),mulut=(.042,.004,.1)),dict(t=c['mulai']-.10,e='senang',r='raih',yaw=.62,kp=(.12,.04,.12),cd=.05),dict(t=k2,e='senang',r='raih',l='kepal',yaw=.55,kp=(.05,0,.10),cd=0.)],s=12)
        def ex(t): e=ease((t-a0)/(z0-a0));pintu(0,.55);kamera(co,(lerp(-.05,.05,e),lerp(-2.1,-1.72,e),.82),(.03,0,lerp(.80,.82,e)),40,4.,(0,-.05,.85))
    if n==7:
        a=ak(A,'abel',[dict(t=a0,e='senang',l='turun',r='turun',yaw=.0,pos=(-.36,.05),kp=(-.05,0,-.2)),dict(t=a0+.95,e='penasaran',l='turun',r='turun',yaw=.60,kp=(-.08,0,.15)),dict(t=M(7,'abel')-.10,e='kaget',l='turun',r='tunjuk',yaw=.62,kp=(-.02,0,.10)),dict(t=Z(7,'abel')+.1,e='sedih',r='turun',yaw=.60,kp=(-.12,0,.10)),dict(t=Z(7,'ibel')-.1,e='senang',l='kepal',r='kepal',yaw=.50,kp=(-.03,0,.10))],s=13);a.K[0]['lompat']=[(Z(7,'ibel')+.15,.06)]
        i=ak(I,'ibel',[dict(t=a0,e='senang',l='turun',r='turun',yaw=-.1,pos=(-.03,.42),kp=(0,0,-.2)),dict(t=a0+1.35,e='penasaran',l='turun',r='turun',yaw=.62,kp=(-.05,0,.10)),dict(t=Z(7,'abel')-.5,e='sedih',yaw=.60,kp=(-.06,0,.10)),dict(t=M(7,'ibel')-.10,e='senang',r='kepal',yaw=.55,kp=(-.02,0,.05))],s=14)
        kk=d.kikan((.34,-.18,.80),1.2,.45,-.45,1.);lp=bpy.data.objects[kk['lampu']];ek=bpy.data.materials['kkekor'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];sy=[o for o in kk.children if o.name.startswith('sy')]
        def ex(t):
            u=ease((t-a0-.1)/2.2);p=V((1.15,.55,1.62)).lerp(V((.36,-.18,.86)),u)+V((.10*g(math.pi*u*2)*(1-u),0,.018*g(t*5.)+.03*g(t*1.7)-.05*ease((t-Z(7,'abel'))/1.)));ked=.55+.35*g(t*2.6)*g(t*7.1)+.25*(g(t*19)>.86);ked*=1-.45*ease((t-M(7,'abel'))/2.5);ek.default_value=.25+1.6*max(0,ked);lp.data.energy=1.5*max(.05,ked);lp.location=p+V((0,-.03,-.13));kk.location=p;kk.rotation_euler=(.10+.08*g(t*2.2),.10*g(t*1.9),-.45-.35*(1-u))
            for o in sy: o.rotation_euler=(0,(1 if o.data.vertices[0].co.x>0 else -1)*(.45*g(t*46)),0)
            pintu(0,.55);e=ease((t-a0)/(z0-a0));kamera(co,(lerp(.10,.04,e),lerp(-2.55,-2.15,e),.84),(lerp(.05,.03,e),0,lerp(.86,.80,e)),38,5.,(.1,0,.8))
    def frame(t):
        for o in kn: o.location=(.05*g(t*.7),.03*g(t*.5),.05*g(t*.9+1))
        i.frame(t);a.frame(t);ex(t)
    return sc,frame
fs=[int(x) for x in FR.split(',')] if ',' in FR else list(range(*map(int,FR.split('-'))))[::LK] if '-' in FR else [int(FR)];kini=None
for f in fs:
    t=f/G['fps'];n=next((a['no'] for a in G['adegan'] if t<a['selesai']-1e-6),7);w=time.time()
    if n!=kini: sc,frame=siap(n);kini=n;frame(t);bpy.context.view_layer.update()
    frame(t);bpy.context.view_layer.update();sc.render.filepath=f'{OUT}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('F',f,n,round(time.time()-w,1),flush=True)
