"""Mesin gerak Ibel & Abel: aktor (pose kunci, jalan/lari, bicara, kedip) dan pembantu kamera."""
from kit import *;import doni,anak,anak_pose as ap,bisect
from gerak import ayun_kaki,SH,lacak
mul=lambda x:max(0.,min(1.,x))
def ease(x): x=mul(x);return x*x*x*(x*(6*x-15)+10)
def pegas(x): return 0. if x<=0 else 1. if x>=1.6 else 1-math.exp(-5.6*x)*(math.cos(5.2*x)+.55*math.sin(5.2*x))
bmp=lambda t,c,w:math.exp(-((t-c)/w)**2)
g=math.sin
ap.LEN.update(gandengT=((.205,-.075,.000),(.4,.7,-.6),(-.6,.3,.3),0,(.42,-.10,-.9)),gandengP=((.232,-.070,.085),(.5,.7,-.5),(-.6,.3,.3),0,(.42,-.10,-.9)),
 raih=((.170,-.215,.090),(.5,.5,-1),(-.3,.9,-.4),0,(.45,-.75,.2)),kepal=((.250,-.150,.270),(.9,.3,-.8),(-.9,-.3,.1),3,(-.05,-.05,1)),pundak=((.255,-.120,.150),(.9,.6,-.6),(0,.3,-1),1,(.8,-.6,.05)))
def basis(palm,hd): d=V(hd).normalized();n=V(palm);n=(n-d*n.dot(d)).normalized();x=(-n).cross(d).normalized();return M((x,-n,d)).transposed().to_quaternion()
def lengan(n,k): p,s,pl,b,h=ap.G(n,k);return (V(p),V(s).normalized(),basis(pl,h),b)
def campur_l(a,b,u,k):
    v=u-(.05 if k==0 else .02);s=pegas(v/.62);e=mul(s);jr=(b[0]-a[0]).length;x=a[0].lerp(b[0],s) if s<=1 else b[0]+(b[0]-a[0])*(s-1)*.6
    return (x+V(((-1,1)[k]*.22,-.20,0))*jr*g(math.pi*e)*.55,a[1].lerp(b[1],e),a[2].slerp(b[2],ease(v/.40)),b[3] if v>.15 else a[3])
class Aktor:
    """K: [dict(t,e,l,r,pos,yaw,kp,mata,cd,lama)] ; nilai yang tidak ditulis mengikuti kunci sebelumnya"""
    def __init__(s,b,nama,K,baris,jalan=None,benih=1):
        s.b=b;s.n=nama;s.J=jalan;s.TM=lacak(baris,nama);s.br=[q for q in baris if q['siapa']==nama];s.K=[];p=dict(e='senang',l='turun',r='turun',pos=(0,0),yaw=0.,kp=(0,0,0),mata=None,cd=0.,lama=.42,mulut=None)
        for k in K: q=dict(p,**k);s.K.append(q);p=dict(q,lama=.42)
        s.T=[k['t'] for k in s.K];s.L=[(lengan(k['l'],0),lengan(k['r'],1)) for k in s.K];s.W=[]
        for k in s.K: _,kp,al,sd,bk,sy,mt,ml=ap.WAJAH[k['e']];mt=k['mata'] or mt[:2];ml=k['mulut'] or ml;s.W.append(np.array([*(np.array(kp)*.5+np.array(k['kp'])),al,sd,bk,sy,*mt,*ml,k['cd']],float))
        r=np.random.default_rng(benih);s.kd=[K[0]['t']+r.uniform(.3,1.4)]
        while s.kd[-1]<K[0]['t']+20: s.kd.append(s.kd[-1]+r.uniform(1.7,3.4))
        s.ph=benih*1.7
        if jalan:  # langkah disusun mundur dari titik berhenti: kedua kaki tepat di bawah badan saat sampai
            J=jalan;dx,dy=J['p1'][0]-J['p0'][0],J['p1'][1]-J['p0'][1];J['cy']=2*J['langkah']*b.TINGGI;J['off']=.3-math.hypot(dx,dy)/J['cy'];J['arah']=math.atan2(dx,-dy)
            for k in s.K:
                if k['t']<J['t1']-.05: k['yaw']=J['arah'];k['pos']=J['p1']
    def visem(s,t):
        a=t+.025
        for (t0,x),(t1,y) in zip(s.TM,s.TM[1:]):
            if t0<=a<t1: d=t1-t0;u=sm(0,1,(a-t0)/max(.001,d)) if d<=.30 else sm(1-.30/d,1,(a-t0)/d);return [lerp(p,q,u) for p,q in zip(SH[x],SH[y])]
        return list(SH['S'])
    def bicara(s,t): return max([sm(q['mulai']-.10,q['mulai']+.02,t)*(1-sm(q['selesai']-.02,q['selesai']+.14,t)) for q in s.br] or [0.])
    def frame(s,t):
        b=s.b;i=max(0,bisect.bisect_right(s.T,t)-1);w=s.W[max(0,i-2)];L=s.L[max(0,i-2)]
        for j in range(max(1,i-1),i+1): u=t-s.T[j];w=w+(s.W[j]-w)*ease(u/.40);L=tuple(campur_l(L[k],s.L[j][k],u,k) if s.L[j][k] is not L[k] else L[k] for k in(0,1))
        k=s.K[i];q=s.K[max(0,i-1)];uu=mul((t-k['t'])/k['lama']) if i else 1.;e=ease(uu);x,y=[lerp(a,c,e) for a,c in zip(q['pos'],k['pos'])];yaw=lerp(q['yaw'],k['yaw'],e);pindah=i and(abs(q['yaw']-k['yaw'])>.25 or V((*q['pos'],0))!=V((*k['pos'],0)))
        ba=s.bicara(t);vis=s.visem(t);bk=vis[1]/.03;P=s.ph;br=g(t*2.1+P);S=b.TINGGI;J=s.J;lari=0.
        if J and t<J['t1']:
            u=mul((t-J['t0'])/(J['t1']-J['t0']));a=1/.85;D=(V((*J['p1'],0))-V((*J['p0'],0)));Lg=D.length;dr=D.normalized();d=Lg*(a*u if u<.7 else a*.7+a*((u-.7)-(u-.7)**2/.6));p=V((*J['p0'],0))+dr*d;x,y=p.x,p.y;yaw=J['arah'];lari=1-sm(.80,1.,u);cy=J['cy'];ph=(d/cy+J['off'])*2*math.pi
        dz=0.
        if i and t-k['t']<.6: dz=-.016*g(math.pi*mul((t-k['t'])/.26))+.006*g(math.pi*mul((t-k['t']-.24)/.34))
        lompat=sum(q_[1]*g(math.pi*mul((t-q_[0])/.36)) for q_ in s.K[0].get('lompat',()))
        b.root.location=(x,y,(.015+lompat)*S);b.root.rotation_euler=(0,0,yaw)
        b.hip.location=(.006*g(t*1.05+P)*(1-lari)-(.013*g(ph-.3)*lari if lari else 0),0,b.PINGGUL+dz*(1-lari)-.004*(1+br)*(1-lari)-((.014+.010*math.cos(2*(ph-.5)))*lari if lari else 0));b.hip.rotation_euler=(-.03*lari,.045*g(ph)*lari if lari else 0,.12*math.cos(ph)*lari if lari else 0)
        b.chest.location=(0,0,.06);cd=float(w[12]);b.chest.rotation_euler=(cd+.012*br+.03*bk*ba+(.07+.012*math.cos(2*ph) if lari else 0)*lari,.016*g(t*1.05+P)-(.045*g(ph)*lari if lari else 0),.03*ba*g(t*2.4+P)-(.21*math.cos(ph)*lari if lari else 0));b.chest.scale=(1+.005*br,1+.010*br,1+.003*br)
        kp=(w[0]+.018*g(t*1.7+P)-.045*bk*ba-cd*.6-.05*lari,w[1]+.022*g(t*1.15+P)+.03*ba*g(t*3.1),w[2]+.035*g(t*.83+P)+.05*ba*g(t*2.2+P)+(.09*math.cos(ph)*lari if lari else 0));b.sethead(tuple(float(z) for z in kp))
        kd=max([g(math.pi*(t-c)/.21)**.7 for c in s.kd if 0<t-c<.21] or [0.]);b.lids(float(w[5])*(1-kd),float(w[6]),float(w[7]),float(w[8]));b.setbrow(float(w[3])+.45*bk*ba,float(w[4]))
        rm=w[9:12];sp=np.array([vis[0],vis[1],.4*vis[2]+.6*rm[2]]);b.setmouth(*[float(z) for z in rm*(1-ba)+sp*ba]);bpy.context.view_layer.update();inv=b.root.matrix_world.inverted();kaki=[]
        for m in(0,1):
            sx=(-1,1)[m];st=V((sx*.066,0,0));pt=0.;yk=sx*.16
            if pindah and uu<1: st.z=.035*g(math.pi*mul((uu-.40*m)/.6));pt=.25*st.z/.035
            if J and t<J['t1']:
                yy,z,pt=ayun_kaki(d,cy,J['off'],m);z*=1.15*lari;pt*=lari;piv=.066 if pt>0 else -.050  # berputar di bola kaki / tumit supaya telapak tidak menggeser
                f=inv@(V((*J['p0'],0))+dr*yy+V((-dr.y,dr.x,0))*sx*.060*S+V((0,0,b.root.location.z)));st=V((lerp(f.x,sx*.066,1-lari),f.y-piv*(1-math.cos(pt)),z+abs(piv*g(pt))));yk=sx*lerp(.16,.10,lari)
            st.z-=lompat*.55;lt=b.setleg(m,st,pt+(.5 if lompat>.02 else 0),yk,(b.PINGGUL-.092)/2*lerp(1.012,1.16,min(1,lari*3)));kaki.append(lt.y if lari else st.y)
        for m in(0,1):
            p,pl,R,h=L[m];p=p.copy();sx=(-1,1)[m];nm=s.K[i]['lr'[m]]
            if lari:  # tangan berlawanan dengan kaki di sisi yang sama
                q=sx*math.cos(ph-.25);A=(V((sx*.188,-.040-.125*q,-.030+.022*abs(q)+.050*max(0,q))),V((sx*.5,.8,-.2)).normalized(),basis((-sx,.1,0),(sx*.05,-.22-.75*q,-1)));e_=min(1,lari*1.6);p=p.lerp(A[0],e_);pl=pl.lerp(A[1],e_);R=R.slerp(A[2],e_);h=0 if e_>.3 else h
            if nm in('tunjuk','sorak','pipi','kepal'): p+=V((sx*.008*g(t*3+m),0,.010*bk*ba+.006*g(t*2.4+m)))
            if nm=='sorak': p.x+=.012*g(t*9+m)
            if nm=='dekap': p.x+=.0022*g(t*27+m)
            p.z+=.004*g(t*2.1+P);X=R.to_matrix();b.setarm(m,tuple(p),tuple(pl),tuple(-X.col[1]),h,tuple(X.col[2]))
        if hasattr(b,'setrok'): b.setrok(.008*g(t*1.3)+(.02*g(ph)*lari if lari else 0),.006*lari,*[max(0,(-q-.03)*.9)*lari for q in kaki])
def kamera(co,p,tg,ln,fs=5.,fok=None):
    t=bpy.context.scene;p=V(p);tg=V(tg);co.location=p;co.rotation_euler=(tg-p).to_track_quat('-Z','Y').to_euler();c=co.data;c.lens=ln;c.dof.use_dof=True;c.dof.aperture_fstop=fs;c.dof.focus_distance=(V(fok or tg)-p).length
def pintu(o,daya=1.):
    """o 0 tertutup .. 1 terbuka"""
    import dongeng as d;P=d.PINTU;P['engsel'].rotation_euler=(0,0,-1.95*o);P['lampu'].data.energy=P['daya']*daya;P['sinar'].default_value=P['k']*daya
