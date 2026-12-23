"""Adegan dua orang: Ibu memanggil Jaka di tepi pantai. Kamera berpindah mengikuti yang bicara."""
import sys,time,os,json
from kit import *;import boy,ibu,world,rset
W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);FR=sys.argv[4];OUT=sys.argv[5];os.makedirs(OUT,exist_ok=True);FPS=24
DLG=json.load(open('out/dialog.json'));BR=DLG['baris'];sc=reset();world.world();J=boy.Boy();I=ibu.Ibu()
# kapal besar di kejauhan (kanan), inilah yang ditunjuk Jaka
KPL=V((8.3,14.2,-.30))
for nm in('boat','mast','sail'):
    a=bpy.data.objects[nm];o=a.copy();sc.collection.objects.link(o);o.matrix_world=M.Translation(KPL)@M.Rotation(.35,4,'Z')@M.Scale(2.3,4)@M.Translation(V((-1.,-9.2,.26)))
cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.dof.use_dof=True
ar=bpy.data.lights.new('fill','AREA');ar.size=1.8;ar.color=(1,.86,.72);fo=link(bpy.data.objects.new('fill',ar))
SH=dict(S=(.050,.003,.62),A=(.047,.027,.36),a=(.045,.018,.40),O=(.026,.021,.05),U=(.021,.013,.0),I=(.050,.009,.60),e=(.040,.011,.34),c=(.043,.006,.38),M=(.043,.0,.32),k=(.042,.009,.34),j=(.034,.008,.22))
def track(siapa):
    T=[(0.,'S')]
    for b in BR:
        if b['siapa'].split('_')[0]!=siapa: continue
        for t,k in [[b['mulai']-.08,'S']]+b['mulut']+[[b['selesai']+.03,'S']]:
            if t>T[-1][0]+.004: T.append((t,k))
    return T+[(99,'S')]
TM={'jaka':track('jaka'),'ibu':track('ibu')}
def visem(w,t):
    a=t+.025;T=TM[w]
    for (t0,x),(t1,y) in zip(T,T[1:]):
        if t0<=a<t1: u=(a-t0)/max(.001,min(t1-t0,.30));u=min(1,u);u=u*u*(3-2*u) if t1-t0<=.30 else sm(1-.30/(t1-t0),1,(a-t0)/(t1-t0));return [lerp(p,q,u) for p,q in zip(SH[x],SH[y])]
    return list(SH['S'])
kata=lambda i,k:next((t for t,q in BR[i]['kata'] if q.lower()==k.lower()),BR[i]['mulai'])
bmp=lambda t,c,w:math.exp(-((t-c)/w)**2)
C1=BR[1]['mulai']-.30;C2=BR[2]['mulai']-.32;C3=BR[2]['selesai']+.42;END=DLG['frame']/FPS
tJk=kata(0,'Jaka');tAy=kata(0,'Ayo');tSb=kata(1,'Sebentar');tAk=kata(1,'Aku');tLh=kata(1,'lihat');tKp=kata(1,'kapal');tK2=kata(2,'Kapal');tJa=kata(2,'jauh')
PI_,PJ=V((-.36,.10,0)),V((.34,0,0));KAPAL=V((1.,9.2,.9))
class Lakon:
    def __init__(s,o,pos,nama): s.o=o;s.pos=pos;s.n=nama
    def badan(s,t,yaw,kaki,lean=0.,sway=.012,nod=0.,roll=0.,mata=None,ikut=.62,alis=.2,sedih=0.,senyum=.3,buka=.92,kedip=(),chest=0.,ph=0.):
        b=s.o;br=math.sin(t*2.2+ph);b.root.location=s.pos;b.root.rotation_euler=(0,0,yaw);w=sway*math.sin(t*1.0+ph)
        b.hip.location=(w,0,.425+.002*br);b.hip.rotation_euler=(.02*lean,-w*2.2,0);b.chest.rotation_euler=(.012*br+lean,w*3,chest);b.chest.scale=(1+.005*br,1+.011*br,1+.004*br)
        b.sethead((0,0,0));bpy.context.view_layer.update();h=b.head.matrix_world.translation;y=p=0.
        for q,wt in mata: d=(q-h).normalized();y+=wt*math.atan2(d.x,-d.y);p+=wt*math.asin(d.z)  # campur sudut, bukan titik: menoleh selalu halus
        y-=yaw+chest
        y=max(-1.05,min(1.05,y));p=max(-.30,min(.30,p));hy=y*ikut;b.sethead((-p*.6+nod-.02*br,roll,hy));bl=max([bmp(t,c,.05) for c in kedip]+[0.])
        b.lids(max(0,buka*(1-bl)),senyum,max(-.30,min(.30,(y-hy))),max(-.16,min(.25,p*.4-nod*.4)));b.setbrow(alis,sedih);m=visem(s.n,t);b.setmouth(*m)
        s.lutut=[]
        for k in(0,1):
            sx=(-1,1)[k];th,z=kaki[k];g=V((sx*.066,.02*(-1 if k else 1),0));q=M.Rotation(th-yaw,3,'Z')@g;q.z=z;s.lutut.append(max(.004,(-b.setleg(k,q,0,(th-yaw)+sx*.18,.1690).y-.02)*1.15))
def campur(K,t):
    for (t0,x),(t1,y) in zip(K,K[1:]):
        if t0<=t<t1: u=sm(t0,t1,t);o=[p.lerp(q,u) for p,q in zip(x[:4],y[:4])];o[0]=o[0]+(V((0,-.04,0))*math.sin(math.pi*u) if x is not y else V((0,0,0)));return o,(x[4] if u<.45 else y[4])
    return list(K[-1][1][:4]),K[-1][1][4]
RS=lambda sx:(V((sx*.185,-.035,-.045)),V((sx*.5,.7,-.5)),V((-sx,.1,0)),V((sx*.04,-.18,-1)),0)
# Jaka: tangan 'sebentar', lalu menunjuk kapal
ST=(V((-.175,-.215,.215)),V((-.6,.4,-.7)),V((-.1,-1,.1)),V((-.05,-.15,1)),1);SP=(V((.185,-.120,.075)),V((.6,.5,-.6)),V((-.6,.1,-.7)),V((.35,-.75,.45)),2)
TJ=(V((.372,.052,.250)),V((.15,-.10,-1)),V((0,-.35,-1)),V((.95,.24,.10)),2);TJ2=(V((.360,.048,.238)),)+TJ[1:]
KJL=[(-1,RS(-1)),(tSb-.22,RS(-1)),(tSb+.18,ST),(tAk+.02,ST),(tAk+.5,RS(-1)),(99,RS(-1))];tIt=kata(1,'itu');KJR=[(-1,RS(1)),(tAk+.02,RS(1)),(tLh-.02,SP),(tKp+.04,TJ),(tKp+.20,TJ2),(C2-.1,TJ2),(C2+.5,RS(1)),(99,RS(1))]
# Ibu: melambai mengajak pulang (telapak ke bawah), lalu tangan di dada
AJ=(V((.17,-.225,.13)),V((.6,.4,-.6)),V((0,-.25,-1)),V((.25,-1,.10)),1);DA=(V((.055,-.150,.125)),V((.75,.1,-.6)),V((0,1,0)),V((-1,.12,.25)),1);DP=(V((-.045,-.150,.03)),V((-.7,.4,-.5)),V((0,1,-.1)),V((1,-.1,-.12)),0)
KIR=[(-1,RS(1)),(tJk-.35,RS(1)),(tJk+.15,AJ),(BR[0]['selesai']+.15,AJ),(BR[0]['selesai']+.7,RS(1)),(tK2-.25,RS(1)),(tK2+.35,DA),(99,DA)];KIL=[(-1,DP),(99,DP)]
def pose(t):
    world.anim(t)
    # --- Jaka: menatap laut, menoleh saat dipanggil, lalu memutar badan
    t0=tJk+.28;Y0,Y1=1.05,-.50;yw=lerp(Y0,Y1,sm(t0+.05,t0+.80,t));f=lambda a,b:(lerp(Y0,Y1,sm(a,b,t)),.045*math.sin(math.pi*max(0,min(1,(t-a)/(b-a)))))
    kaki=[f(t0,t0+.42),f(t0+.38,t0+.82)]
    akhir=sm(C3-.30,C3+.5,t);t1=tAk+.02;h=lambda a,b:(sm(a,b,t),.040*math.sin(math.pi*max(0,min(1,(t-a)/(b-a)))));kk=[h(t1+.22,t1+.62),h(t1,t1+.38)]
    yw=lerp(yw,.08,sm(t1,t1+.62,t));kaki=[(lerp(a,.08,u),z+zz) for (a,z),(u,zz) in zip(kaki,kk)]
    yw=lerp(yw,.75,sm(C3-.45,C3+.05,t));kaki=[(lerp(a,.75,sm(C3-.45,C3+.05,t)),z) for a,z in kaki]
    im=I.head.matrix_world.translation.copy();jm=J.head.matrix_world.translation.copy();JA=V((2.6,3.6,1.15))
    lih=sm(tJk+.10,tJk+.95,t);kp=.64*sm(tAk-.30,tLh+.10,t)*(1-sm(tIt-.02,tIt+.50,t));tj=sm(tLh,tKp+.04,t);m=[(JA,(1-lih)*(1-kp)*(1-akhir)+akhir),(im,lih*(1-kp)*(1-akhir)),(KPL+V((0,0,1.6)),lih*kp*(1-akhir))]
    nod=.08*bmp(t,tSb+.12,.12)+.07*bmp(t,tAk+.05,.11)+.08*bmp(t,tKp+.08,.12);won=sm(tJk+.05,tJk+.25,t)*(1-sm(tJk+.8,tJk+1.3,t))
    JK.badan(t,yw,kaki,lean=-.02*bmp(t,tLh-.05,.14)+.02*tj,nod=nod,roll=.07*sm(tSb-.1,tSb+.2,t)*(1-kp)*(1-.5*tj),mata=m,alis=.25+.7*won+.65*kp+.3*bmp(t,tSb+.1,.3)+.25*sm(tJa,tJa+.4,t),sedih=.25*sm(tJa,tJa+.5,t),senyum=.35+.3*kp,buka=.95+.12*won+.08*kp,kedip=(tJk+.34,C1+.9,BR[1]['selesai']-.12,C3+.7),chest=-.06*bmp(t,tLh-.02,.14)+.12*tj*(1-akhir),ph=.7)
    for k,K in((0,KJL),(1,KJR)):
        (tg,pl,pm,hd),o=campur(K,t)
        if k==1: q=bmp(t,tKp+.36,.08)+bmp(t,tIt+.10,.09);tg=tg+V((.010*q,.004*q,.007*q))
        J.setarm(k,tg,pl,pm,o,hd)
    J.setsar(.008*math.sin(t*1.7),.006*math.sin(t*2.1)+.012*math.sin((t-t0)*7)*bmp(t,t0+.7,.4),*JK.lutut)
    # --- Ibu
    far=sm(tK2-.55,tK2-.10,t)*(1-sm(tJa+.35,tJa+.8,t));fw=max(far,akhir)*.92;mm=[(jm,1-fw),(V((2.4,-.5,1.42)),fw*(1-akhir)),(V((2.6,2.2,1.5)),fw*akhir)]
    nd=.07*bmp(t,tJk+.10,.12)+.07*bmp(t,tAy+.10,.12)+.06*bmp(t,kata(0,'pulang')+.15,.13)-.03*far+.07*bmp(t,tJa+.12,.16);sd=sm(tK2-.4,tK2+.3,t)
    IB.badan(t,.62,[(.62,0),(.62,0)],lean=.035*(1-sd),sway=.009,nod=nd,roll=.05*math.sin(t*.8)-.07*sd,mata=mm,alis=.30+.35*bmp(t,tJk+.1,.3)+.35*sd,sedih=.15+.55*sd,senyum=.55*(1-sd)+.1,buka=.90-.05*sd,kedip=(.35,tAy-.10,C1-.1,tK2-.42,tJa-.12,C3+.3),ph=2.1)
    for k,K in((0,KIL),(1,KIR)):
        (tg,pl,pm,hd),o=campur(K,t)
        if k==1: v=sm(tAy-.15,tAy+.05,t)*(1-sm(BR[0]['selesai']-.05,BR[0]['selesai']+.15,t));z=math.sin((t-tAy)*2*math.pi*2.3)*v;hd=hd+V((0,.15*z,.55*z-.25*v));tg=tg+V((0,0,.012*z))
        I.setarm(k,tg,pl,pm,o,hd)
    I.setsar(.004*math.sin(t*1.3),.003*math.sin(t*1.9))
JK=Lakon(J,PJ,'jaka');IB=Lakon(I,PI_,'ibu')
def frame(f):
    t=f/FPS;pose(t);pose(t);bpy.context.view_layer.update();g=V((.005*math.sin(t*1.3),0,.004*math.sin(t*1.9)))
    if t<C1: u=t/C1;a,b=V((.10,-3.35,1.02)),V((.04,-3.02,1.02));tg=V((-.02,0,.80));fk,ln,fs=None,50,3.2
    elif t<C2: u=(t-C1)/(C2-C1);a,b=V((-.52,-1.62,1.03)),V((-.30,-1.80,1.03));kq=sm(tLh-.35,tKp+.1,t);tg=PJ+V((.045+.085*kq,0,.875));fk,ln,fs=J,52,2.4
    elif t<C3: u=(t-C2)/(C3-C2);a,b=V((.62,-1.80,1.24)),V((.50,-1.58,1.25));tg=PI_+V((.03,0,1.145));fk,ln,fs=I,55,2.4
    else: u=(t-C3)/max(.1,END-C3);a,b=V((-.55,-3.0,1.15)),V((-.62,-3.25,1.22));tg=V((.10,.2,.86));fk,ln,fs=None,48,3.2
    co.location=a.lerp(b,u)+g;co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=ln;cam.dof.aperture_fstop=fs
    p=fk.head.matrix_world.translation if fk else (I.head.matrix_world.translation+J.head.matrix_world.translation)/2;cam.dof.focus_distance=(p-co.location).length-.15
    q=p if fk else V((0,0,.95));ar.energy=17 if fk else 42;fo.location=q+(co.location-q).normalized()*(1.7 if fk else 2.5)+V((.7,0,.5));fo.rotation_euler=(q-fo.location).to_track_quat('-Z','Y').to_euler()
rset.setup(sc,W,H,SPP)
if 'cek' in sys.argv:  # kecepatan putar kepala, derajat per frame
    P={}
    for f in range(DLG['frame']):
        frame(f)
        for n,o in(('jaka',J),('ibu',I)): P.setdefault(n,[]).append(o.head.matrix_world.to_3x3().normalized()@V((0,-1,0)))
    for n,q in P.items(): v=[(round(math.degrees(a.angle(b)),1),i+1) for i,(a,b) in enumerate(zip(q,q[1:]))];print('putar',n,sorted(v)[-5:])
    sys.exit()
fs=[int(x) for x in FR.split(',')] if ',' in FR else range(*map(int,FR.split('-')))
for f in fs:
    fn=f'{OUT}/{f:04d}.png'
    if os.path.exists(fn) and '-' in FR: continue
    a=time.time();frame(f);sc.render.filepath=fn+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(fn+'.tmp.png',fn);print('F',f,round(time.time()-a,1),flush=True)
