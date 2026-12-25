"""Perpustakaan gerak: dipakai semua karakter. Satuan jarak = dunia (meter); z & putar = badan."""
from kit import *
def ayun_kaki(s,cyc,off,k):
    """posisi telapak sepanjang jalan (dunia), tinggi & putar (badan). f=0 tumit mendarat, .6 ujung jari menolak."""
    ph=s/cyc+off+(.5 if k else 0);n=math.floor(ph+1e-6);f=max(0.,ph-n);tgh=lambda n:(n-off-(.5 if k else 0)+.3)*cyc
    if f<.6: y=tgh(n);z=0.;p=lerp(-.34,0,sm(0,.12,f)) if f<.12 else .58*sm(.36,.6,f)**1.3
    else: u=(f-.6)/.4;y=lerp(tgh(n),tgh(n+1),sm(0,1,u));z=.046*math.sin(math.pi*u);p=lerp(.58,-.34,sm(0,.85,u))
    return y,z,p
class Pemain:
    def __init__(s,o,nama,jejak,visem): s.o=o;s.n=nama;s.jejak=jejak;s.visem=visem;s.tahan={}
    def jalan(s,t,g,wajah,gaya=1.,lengan=(None,None)):
        """g: v (m/dtk), langkah (m), off (fase). wajah: dict mata,ikut,alis,sedih,senyum,buka,kedip,nod,roll. lengan[k]: None=mengayun, atau fungsi(t)->pose"""
        b=s.o;S=b.TINGGI;d=g['v']*t;cyc=2*g['langkah'];ph=(d/cyc+g['off'])*2*math.pi;br=math.sin(t*2.2)
        x,y=s.jejak(d);x2,y2=s.jejak(d+.05);yaw=math.atan2(x2-x,-(y2-y));c,sn=math.cos,math.sin
        b.root.location=(x,y,0);b.root.rotation_euler=(0,0,yaw)
        b.hip.location=(-.015*gaya*sn(ph-.3),0,.4135-.011*c(2*(ph-.5)));b.hip.rotation_euler=(-.03,.045*gaya*sn(ph),.12*gaya*c(ph))
        b.chest.rotation_euler=(.045+.012*c(2*ph),-.045*gaya*sn(ph),-.21*gaya*c(ph));b.chest.scale=(1+.005*br,1+.010*br,1+.003*br)
        b.sethead((0,0,0));bpy.context.view_layer.update();h=b.head.matrix_world.translation.copy();a=p=0.
        for q,w in wajah['mata']: e=(q-h).normalized();a+=w*math.atan2(e.x,-e.y);p+=w*math.asin(e.z)
        tors=b.hip.rotation_euler[2]+b.chest.rotation_euler[2];a=max(-1.0,min(1.0,a-yaw));p=max(-.32,min(.32,p));ha=a*wajah.get('ikut',.66)
        b.sethead((-p*.62+wajah.get('nod',0)-.04+.014*c(2*ph+.8),wajah.get('roll',0),ha-tors*.88))
        bl=max([math.exp(-((t-q)/.05)**2) for q in wajah.get('kedip',())]+[0.]);b.lids(max(0,wajah.get('buka',.92)*(1-bl)),wajah.get('senyum',.3),max(-.3,min(.3,a-ha)),max(-.16,min(.24,p*.4)))
        b.setbrow(wajah.get('alis',.2),wajah.get('sedih',0.));b.setmouth(*s.visem(s.n,t));bpy.context.view_layer.update()
        inv=b.root.matrix_world.inverted();kk=[];lt=[]
        for k in(0,1):
            sx=(-1,1)[k];df,z,pt=ayun_kaki(d,cyc,g['off'],k);fx,fy=s.jejak(df);fx2,fy2=s.jejak(df+.05);a2=math.atan2(fx2-fx,-(fy2-fy));sd=sx*g.get('lebar',.050)*S
            piv=.056 if pt>0 else -.052;f=V((fx+sd*c(a2),fy+sd*sn(a2),0));m=inv@f
            mj=V((sn(a2-yaw),-c(a2-yaw),0));m=m+mj*(piv*(1-c(pt)));m.z=z+abs(piv*sn(pt))
            lt.append(b.setleg(k,m,pt,(a2-yaw)+sx*.10,.1805));kk.append(m.y)
        s.kaki=kk
        if hasattr(b,'setsar_jalan'): b.setsar_jalan(.006*sn(ph-.6),kk)
        else: b.setsar(.011*sn(ph-.7),0,*[max(.0,(-q.y-.040)*1.12) for q in lt])
        sw=c(ph-.25)
        for k in(0,1):
            sx=(-1,1)[k];q=sx*sw*gaya
            if lengan[k]: tg,pl,pm,hd,o=lengan[k](t,b)
            else: tg,pl,pm,hd,o=V((sx*.187,-.030-.120*q,-.045+.022*abs(q)+.040*max(0,q))),V((sx*.5,.8,-.2)),V((-sx,.1,0)),None,0
            b.setarm(k,tg,pl,pm,o,hd)
def ke_dada(b,p): return b.chest.matrix_world.inverted()@p
def arah_dada(b,v): return (b.chest.matrix_world.to_3x3().inverted()@V(v)).normalized()
def gandeng(titik,naik,sx):
    """tangan memegang titik dunia bersama; naik=True untuk yang lebih pendek (tangan dari bawah)"""
    def f(t,b):
        p=titik(t);S=b.TINGGI
        if naik: return ke_dada(b,p+V((.010,.0,-.040))),V((sx*.8,.7,-.6)),arah_dada(b,(-1,.0,.1)),arah_dada(b,(-.18,-.25,1)),0
        return ke_dada(b,p+V((-.008,.004,.046))),V((sx*.6,.9,-.1)),arah_dada(b,(1,.0,.1)),arah_dada(b,(.14,-.22,-1)),0
    return f
def lacak(baris,siapa):
    T=[(0.,'S')]
    for b in baris:
        if b['siapa'].split('_')[0]!=siapa: continue
        for t,k in [[b['mulai']-.08,'S']]+b['mulut']+[[b['selesai']+.03,'S']]:
            if t>T[-1][0]+.004: T.append((t,k))
    return T+[(99,'S')]
SH=dict(S=(.050,.003,.62),A=(.047,.027,.36),a=(.045,.018,.40),O=(.026,.021,.05),U=(.021,.013,.0),I=(.050,.009,.60),e=(.040,.011,.34),c=(.043,.006,.38),M=(.043,.0,.32),k=(.042,.009,.34),j=(.034,.008,.22),T=(.060,.031,.95),t=(.057,.017,1.),G=(.055,.009,1.))
def pembaca_mulut(baris,nama):
    TM={n:lacak(baris,n) for n in nama}
    def f(w,t):
        a=t+.025;T=TM[w]
        for (t0,x),(t1,y) in zip(T,T[1:]):
            if t0<=a<t1: d=t1-t0;u=sm(0,1,(a-t0)/max(.001,d)) if d<=.30 else sm(1-.30/d,1,(a-t0)/d);return [lerp(p,q,u) for p,q in zip(SH[x],SH[y])]
        return list(SH['S'])
    return f

def denyut(t,awal,akhir,hz=4.6,isi=None):
    """(kuat 0..1, ayunan 0..1) tawa: naik cepat, reda pelan"""
    e=sm(awal-.10,awal+.18,t)*(1-sm(akhir-.15,akhir+.95,t))
    if isi: i=(t-awal)*50;j=int(i);return e,(lerp(isi[j],isi[min(j+1,len(isi)-1)],i-j) if 0<=j<len(isi) else 0.)
    return e,abs(math.sin((t-awal)*math.pi*hz))
def duduk(s,t,pos,yaw,kaki,wajah,lengan=(None,None),condong=0.,tawa=(0.,0.),miring=0.,ph=0.):
    """duduk di anak tangga. pos: titik dudukan (dunia); kaki[k]: (x,y,z) telapak di ruang badan"""
    b=s.o;b.duduk=True;br=math.sin(t*2.1+ph);e,d=tawa
    b.root.location=pos;b.root.rotation_euler=(0,0,yaw);b.hip.location=(.004*math.sin(t*.9+ph),0,.098);b.hip.rotation_euler=(-.04,0,0)
    b.chest.rotation_euler=(.05+condong+.012*br-.10*e+.075*e*d,miring+.02*math.sin(t*.8+ph)+.03*e*math.sin(t*5),.03*math.sin(t*.7+ph));b.chest.location=(0,0,.06+.006*e*d);b.chest.scale=(1+.005*br+.012*e*d,1+.011*br+.018*e*d,1+.004*br)
    b.sethead((0,0,0));bpy.context.view_layer.update();h=b.head.matrix_world.translation.copy();a=p=0.
    for q,w in wajah['mata']: u=(q-h).normalized();a+=w*math.atan2(u.x,-u.y);p+=w*math.asin(u.z)
    a=max(-1.05,min(1.05,a-yaw));p=max(-.34,min(.34,p));ha=a*wajah.get('ikut',.66)
    b.sethead((-p*.62+wajah.get('nod',0)-b.chest.rotation_euler[0]*.55-.16*e+.085*e*d,wajah.get('roll',0)-miring*.7,ha-b.chest.rotation_euler[2]*.8))
    bl=max([math.exp(-((t-q)/.05)**2) for q in wajah.get('kedip',())]+[0.])*(1-e);b.lids(max(0,wajah.get('buka',.92)*(1-bl)),wajah.get('senyum',.3),max(-.3,min(.3,a-ha)),max(-.16,min(.24,p*.4)),tawa=sm(.25,.8,e))
    b.setbrow(wajah.get('alis',.2)+.45*e,wajah.get('sedih',0.));m=s.visem(s.n,t);g=(.057,.012+.010*d,1.);b.setmouth(*[max(q,lerp(q,z,e*.75)) if i<2 else lerp(q,z,e) for i,(q,z) in enumerate(zip(m,g))]);bpy.context.view_layer.update()
    hip=b.hip.matrix_local;lt=[]
    for k in(0,1):
        sx=(-1,1)[k];kn=b.setleg(k,kaki[k],0,sx*.14,.19);lt.append(kn+hip@V((sx*.062,0,-.02)))
    s.lutut=lt;b.setsar_duduk(lt,[V(kaki[k])+V((0,.02,.085)) for k in(0,1)])
    for k in(0,1):
        tg,pl,pm,hd,o=(lengan[k] or pangkuan(s,k))(t,b);b.setarm(k,tg+V((0,0,.010*e*d)),pl,pm,o,hd)
Pemain.duduk=duduk
def pangkuan(s,k,maju=.35):
    """tangan bertumpu di atas paha dekat lutut"""
    sx=(-1,1)[k]
    def f(t,b):
        w=b.root.matrix_world@(s.lutut[k].lerp(b.hip.matrix_local@V((sx*.062,0,-.02)),maju)+V((-sx*.004,.030,.088)));return ke_dada(b,w),V((sx*.30,.95,-.55)),arah_dada(b,(0,-.12,-1)),arah_dada(b,(-sx*.22,-1,-.16)),0
    return f
def urut(K):
    """rangkaian pose lengan: [(waktu, pose atau fungsi(t,b)->pose)]"""
    def f(t,b):
        g=lambda x:x(t,b) if callable(x) else x
        for (t0,x),(t1,y) in zip(K,K[1:]):
            if t0<=t<t1:
                if x is y: return g(x)
                u=sm(t0,t1,t);x,y=g(x),g(y);o=[p.lerp(q,u) for p,q in zip(x[:4],y[:4])];o[0]=o[0]+V((0,-.045,.01))*math.sin(math.pi*u);return (*o,x[4] if u<.45 else y[4])
        return g(K[-1][1])
    return f
class Airmata:
    """aliran tipis + butir air mata yang menuruni pipi. isi(k,u): k sisi, u 0..1 = posisi butir (<0 sembunyi)"""
    def __init__(s,b):
        m=mat('airmata','#ffffff',.03,Transmission_Weight=1.,IOR=1.25,Coat_Weight=1.,Coat_Roughness=.02,Emission_Color=(.8,.93,1,1),Emission_Strength=.16);s.b=b;P,F=ico();s.bt=[mesh('butir',P,F,m,b.head) for _ in(0,1)];s.al=[tube('alir',m,10,b.head,4) for _ in(0,1)]
    def titik(s,k,u): sx=(-1,1)[k];return s.b.surf(sx*(.076+.008*math.sin(u*2.4)+.002*math.sin(u*8)),lerp(-.044,-.142,u),-.0004)
    def isi(s,k,u,basah=1.):
        o,a=s.bt[k],s.al[k];o.hide_render=a.hide_render=u<0
        if u<0: return
        q=min(1,u);p=s.titik(k,q);g=sm(0,.12,u)*(1-sm(1.,1.15,u));o.location=p;o.scale=(.0098*g+1e-5,.0066*g+1e-5,.0135*g+1e-5);settube(a,[s.titik(k,q*i/9) for i in range(10)],[(.0009+.0042*(i/9)**2.6)*basah*g+1e-5 for i in range(10)])
def berdiri(s,t,pos,yaw,wajah,lengan=(None,None),pinggul=.425,condong=0.,miring=0.,putar=0.,kaki=((0,0),(0,0)),sedu=(0.,0.),ph=0.,mulut=None):
    """berdiri di tempat (pamit, memeluk, menangis). kaki[k]: (geser x,geser y). sedu: (kuat,ayunan) tangis"""
    b=s.o;b.duduk=False;br=math.sin(t*2.1+ph);e,d=sedu;w=.004*math.sin(t*.9+ph)
    b.root.location=pos;b.root.rotation_euler=(0,0,yaw);b.hip.location=(w,0,pinggul+.001*br);b.hip.rotation_euler=(condong*.25,0,0)
    b.chest.rotation_euler=(condong+.012*br+.05*e*d,miring,putar);b.chest.location=(0,0,.06+.007*e*d);b.chest.scale=(1+.005*br+.008*e*d,1+.011*br+.012*e*d,1+.004*br)
    b.sethead((0,0,0));bpy.context.view_layer.update()
    if 'kepala' in wajah: b.sethead(tuple(V(wajah['kepala'])+V((.05*e*d,0,0))));gx=gz=0.
    else:
        h=b.head.matrix_world.translation.copy();a=p=0.
        for q,wt in wajah['mata']: u=(q-h).normalized();a+=wt*math.atan2(u.x,-u.y);p+=wt*math.asin(u.z)
        a=(a-yaw+math.pi)%(2*math.pi)-math.pi;a=max(-1.05,min(1.05,a));p=max(-.34,min(.34,p));ha=a*wajah.get('ikut',.7);gx=max(-.3,min(.3,a-ha));gz=max(-.16,min(.24,p*.4))
        b.sethead((-p*.62+wajah.get('nod',0)-condong*.8+.05*e*d,wajah.get('roll',0)-miring*.7,ha-putar))
    bl=max([math.exp(-((t-q)/.05)**2) for q in wajah.get('kedip',())]+[0.]);b.lids(max(0,wajah.get('buka',.92)*(1-bl)),wajah.get('senyum',.2),gx,gz)
    b.setbrow(wajah.get('alis',.2),wajah.get('sedih',0.));m=s.visem(s.n,t);g=(.044,.004+.012*d,-1.15);r=wajah.get('murung',0.);m=[m[0],m[1],lerp(m[2],-.75,r)];b.setmouth(*[lerp(q,z,e) for q,z in zip(m,g)]);bpy.context.view_layer.update();lt=[]
    for k in(0,1): sx=(-1,1)[k];lt.append(b.setleg(k,V((sx*.060+kaki[k][0],kaki[k][1],0)),0,sx*.14,.1805 if pinggul<.42 else .169))
    b.setsar(.003*math.sin(t*1.3),.003*math.sin(t*1.9),*[max(0,(-q.y-.03)*1.1) for q in lt])
    for k in(0,1):
        sx=(-1,1)[k];tg,pl,pm,hd,o=lengan[k](t,b) if callable(lengan[k]) else lengan[k] or (V((sx*.185,-.035,-.045)),V((sx*.5,.7,-.5)),V((-sx,.1,0)),V((sx*.04,-.18,-1)),0);b.setarm(k,tg+V((0,0,.006*e*d)),pl,pm,o,hd)
Pemain.berdiri=berdiri
def pegang(p,siku,telapak,jari,o=0):
    """tangan ke titik dunia (memeluk, mengusap)"""
    return lambda t,b:(ke_dada(b,p(t) if callable(p) else p),arah_dada(b,siku),arah_dada(b,telapak),arah_dada(b,jari),o)
