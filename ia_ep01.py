"""papan cerita Episode 1: python ia_ep01.py OUT W H SPP [1234567]"""
import sys,os;from kit import *;import anak,anak_pose as ap,rset,dongeng as d
from anak_pose import set_,G
OUT,W,H,SPP=sys.argv[1],*map(int,sys.argv[2:5]);os.makedirs(OUT,exist_ok=True)
def lari(b,m,x,y,yaw,s): 
    set_(b,m,yaw,(x,y,.045),condong=.16,putar=.18*s);bpy.context.view_layer.update();k0,k1=(1,0) if s>0 else (0,1);u=b.PINGGUL/.385;b.setleg(k0,V(((-1,1)[k0]*.055,-.170*u,.085)),-.25,0);b.setleg(k1,V(((-1,1)[k1]*.055,.185*u,.125)),1.05,0);b.setarm(k1,*G('depan',k1));b.setarm(k0,*G('belakang',k0))
def pose(n,i,a):
    """-> (kamera, sasaran, lensa)"""
    if n==1: lari(a,'senang',.10,.35,1.0,-1);a.setmouth(.058,.030,1.);a.sethead((-.06,.04,.05));lari(i,'kaget',-.50,1.35,.75,1);i.setrok(swy=.035,kr=.05);return (-.15,-2.7,.85),(.22,1.,.92),36
    if n in(2,3):
        if n==2:
            set_(i,'penasaran',1.05,(-.40,.42,0));i.sethead((.05,-.06,.12));set_(a,'kaget',-1.10,(.44,.40,0));a.sethead((-.02,.05,-.05));d.kunci((.12*.8,.33,.285),.62,0.);return (0,-1.75,.80),(0,.6,.66),38
        ap.aksi(i,a,'gandeng');[setattr(b.root,'location',V((x,.05,0))) or setattr(b.root,'rotation_euler',(0,0,r)) for b,x,r in((i,-.215,math.pi-.0),(a,.205,math.pi+.0))];bpy.context.view_layer.update();return (0,-2.35,.92),(0,.6,.80),36
    if n==4:
        set_(a,'senang',-.35,(.30,.0,0));a.setmouth(.050,.034,.6);a.sethead((-.22,.05,.10));[a.setarm(k,*G('sorak',k)) for k in(0,1)];set_(i,'kaget',.25,(-.27,.1,0));i.setmouth(.056,.020,1.);i.sethead((-.12,-.05,-.12));i.setarm(0,*G('turun',0));i.setarm(1,*G('turun',1));return (0,-2.7,.50),(0,0,1.02),32
    if n==5:
        set_(a,'kaget',.75,(-.36,.34,0));set_(i,'kaget',.60,(.04,.0,0));i.setarm(0,*G('turun',0));i.sethead((-.16,.0,.05));a.sethead((-.12,0,.1));R=[(.32+.62*math.cos(t)*.8,.25-.1*k%3*.1,1.02+.48*math.sin(t)) for k,t in enumerate(np.linspace(-.5,3.4,7))];d.keping(R,.042);return (.10,-2.75,.90),(.24,.4,.88),36
    if n==6:
        set_(a,'takut',-.55,(.20,.02,0));set_(i,'senang',.62,(-.19,.0,0));i.sethead((.10,.02,.12));i.setmouth(.044,.010,.8);i.setarm(1,V((.170,-.215,.090)),V((.5,.5,-1)),V((-.3,.9,-.4)),0,V((.45,-.75,.2)));a.sethead((-.06,-.04,-.06));return (.04,-1.9,.80),(.05,0,.80),40
    if n==7:
        set_(a,'penasaran',.62,(-.36,.05,0));a.setarm(1,*G('tunjuk',1));a.setarm(0,*G('turun',0));set_(i,'senang',.62,(-.04,.42,0));i.sethead((-.02,0,.05));i.setmouth(.05,.016,.7);d.kikan((.34,-.18,.80),1.25,.45,-.45,1.);return (.02,-2.25,.82),(.02,0,.80),38
for n in map(int,sys.argv[5] if len(sys.argv)>5 else '1234567'):
    sc=reset()
    if n==1: d.halaman(.95,2.7,.9,9.)
    elif n in(2,3): d.halaman(0,1.25 if n==2 else 2.0,.95 if n==2 else 1.45,7. if n==2 else 16.)
    elif n==5: d.hutan(1.05,1.75,.85)
    else: d.hutan()
    i,a=anak.Ibel(),anak.Abel();cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;rset.setup(sc,W,H,SPP);cam.clip_end=400
    k,tg,cam.lens=pose(n,i,a);co.location=k;co.rotation_euler=(V(tg)-V(k)).to_track_quat('-Z','Y').to_euler();cam.dof.use_dof=True;cam.dof.focus_distance=(V(tg)-V(k)).length*(.98 if n not in(1,) else .85);cam.dof.aperture_fstop=5.
    sc.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True)
