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
SH=dict(S=(.050,.003,.62),A=(.047,.027,.36),a=(.045,.018,.40),O=(.026,.021,.05),U=(.021,.013,.0),I=(.050,.009,.60),e=(.040,.011,.34),c=(.043,.006,.38),M=(.043,.0,.32),k=(.042,.009,.34),j=(.034,.008,.22))
def pembaca_mulut(baris,nama):
    TM={n:lacak(baris,n) for n in nama}
    def f(w,t):
        a=t+.025;T=TM[w]
        for (t0,x),(t1,y) in zip(T,T[1:]):
            if t0<=a<t1: d=t1-t0;u=sm(0,1,(a-t0)/max(.001,d)) if d<=.30 else sm(1-.30/d,1,(a-t0)/d);return [lerp(p,q,u) for p,q in zip(SH[x],SH[y])]
        return list(SH['S'])
    return f
