"""Ibel (kakak, gaun merah muda, rambut sebahu) dan Abel (adik, kuncir atas, celana garis): dua tokoh utama serial Negeri Dongeng."""
import boy,doni
from kit import *
from boy import Boy,di_telinga
from doni import Doni
KULIT='#c98e67'
def kulit(nama='skinA'):
    m=mat(nama,KULIT,.50,Subsurface_Weight=.25,Subsurface_Scale=.03,Specular_IOR_Level=.35);m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.35,.18)
    t=NT(m);t.bump(t.noise(t.obj(),60.),.04,.003);return m
def kulit_kepala():
    m=kulit('kepalaA');t=NT(m);o=t.obj();c=lin(KULIT)
    for p,r,k in(((.112,-.15,-.055),.080,.50),((-.112,-.15,-.055),.080,.50),((0,-.205,-.02),.040,.30),((.2,0,-.01),.06,.35),((-.2,0,-.01),.06,.35)):
        d=t.n('VectorMath',operation='DISTANCE');t.set(d.inputs[0],o);d.inputs[1].default_value=p;f=t.math('MULTIPLY',t.ramp(t.math('DIVIDE',d.outputs['Value'],r),[(0,1.),(1,0.)],'EASE'),k);c=t.mix(f,c,lin('#dc6a55'))
    t.col(c);return m
E=np.array((.199,.192,.199));C=np.array((0,0,.02))
AZ=np.radians(np.array((0,12,28,45,60,74,88,100,180.)));GZ=np.array((.70,.69,.64,.53,.38,.21,.03,-.42,-.52))
garis=lambda d:np.interp(np.arctan2(np.abs(d[:,0]),-d[:,1]),AZ,GZ)
def akar(n,r):
    d=r.normal(size=(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);return d[d[:,2]>garis(d)]
def gumpal(P,nc,r,kuat=.6,mulai=.25):
    """untaian merapat ke untaian pemandu supaya rambut membentuk helai besar yang rapi"""
    ci=r.choice(len(P),nc,replace=False);a=P[:,[0,P.shape[1]//2]].reshape(len(P),-1);w=np.concatenate([((x[:,None]-a[ci][None])**2).sum(2).argmin(1) for x in np.array_split(a,20)]);k=P.shape[1]
    u=np.clip((np.linspace(0,1,k)-mulai)/(1-mulai),0,1)[None,:,None]*kuat;return P*(1-u)+P[ci][w]*u
class Anak(Doni):
    BREWOK=0;LEHER=.044;TLX=.186;ALIS=-.004;ALISGERAK=.018;LIP='#b85f55';MATA=.0092;MB=1.06;IRIS=1.42;AKAR=.026;WARNA_RAMBUT='#1b1210'
    PROP={'A':1.04,'B':1.18,'C':1.32}
    FACE=[('k',(.196,.187,.192,.058,.085)),('s',(0,-.190,-.026),(.024,.025,.019))]
    def __init__(s,prop='B'):
        s.KEP=s.PROP[prop]*s.KEPK;s.KZ=.290+.178*s.KEP;lama=boy.headskin,boy.skinmat;boy.headskin,boy.skinmat=kulit_kepala,kulit;Boy.__init__(s);boy.headskin,boy.skinmat=lama;s.alas()
    def eyes(s):
        super().eyes()
        # iris besar dan cokelat tua, seperti mata anak kecil
        b=s.eye[0].data.materials[0].node_tree.nodes['Principled BSDF'].inputs;b['Coat Weight'].default_value=.25;b['Coat Roughness'].default_value=.05;b['Specular IOR Level'].default_value=.2
        for nd in s.eye[0].data.materials[0].node_tree.nodes:
            if nd.type=='VALTORGB':
                e=nd.color_ramp.elements;p=[x.position for x in e]
                if len(e)==3:
                    for x,h in zip(e,('#0d0503','#2e1409','#7a4120')): x.color=lin(h)
                elif len(e)==4:
                    for q in(2,1): e[q].position=p[q]*s.IRIS
        for c,l,n in s.ec: c.scale=(.96*s.MB,.48*s.MB,1.08*s.MB)
        A=np.linspace(math.radians(188),math.radians(352),13);rr=.054*1.05
        for sx,la in zip((-1,1),s.lash1):
            B=A if sx>0 else A[::-1];settube(la,[(rr*math.cos(a)*(1+.10*(i/12)**6),rr*math.sin(a)*(1+.10*(i/12)**6),-.001+.012*(i/12)**5) for i,a in enumerate(B)],[.0014+.0044*(i/12)**.8*(1-(i/12)**9) for i in range(13)])
    def brow(s): m=mat('alisA','#2a1a14',.75);s.br=[tube('brow',m,7,s.head,4) for _ in(0,1)]
    def setbrow(s,up,ang):
        Boy.setbrow(s,up,ang)
        for o in s.br:
            for p,r in zip(o.data.splines[0].points,(.0024,.0052,.0062,.0060,.0052,.0038,.0014)): p.radius=r
    def setmouth(s,w,op,smile): Boy.setmouth(s,w,op,smile)
    def lids(s,o,lo=.0,gx=0.,gz=0.,tawa=0.):
        super().lids(o,lo,gx,gz,tawa)
        t=tawa>.5  # mata tertawa: bola mata disembunyikan, diganti garis lengkung di wajah
        if not hasattr(s,'arc'):
            m=mat('garismata','#140b08',.5);s.arc=[]
            for sx in(-1,1):
                o=tube('arc',m,13,s.head,4);s.arc.append(o);P=[]
                for q in np.linspace(-1,1,13): P.append(s.surf(sx*.076+q*.043,-.012+.036*(1-abs(q)**2.2),.0015))
                settube(o,P,[.0022+.0048*math.sin(math.pi*k/12)**.6 for k in range(13)])
        for o in s.arc: o.hide_render=not t
        for k in(0,1):
            for o in(s.eye[k],s.up[k]): o.hide_render=t
            if t:
                for o in(s.lo[k],s.lash1[k],s.lash2[k],s.gl[k]): o.hide_render=True
    def topi(s,cap,k=.0):
        B=bmesh.new();bmesh.ops.create_icosphere(B,subdivisions=5,radius=1);B.verts.ensure_lookup_table();V0=np.array([v.co for v in B.verts]);F=[[v.index for v in f.verts] for f in B.faces];B.free()
        q=V0[:,2]-garis(V0);mesh('capA',V0*(E+.0012+.0035*np.clip((q[:,None]-.08)/.30,0,1))+C,[f for f in F if q[f].mean()>.012+k and not di_telinga(V0[f].mean(0)*.2+C)],cap,s.head)
    def poni(s,m,L,r):
        """poni: tiap helai (x akar, x ujung, z ujung, banyak untaian, lebar akar, lengkung) mengerucut ke satu ujung"""
        P=[]
        for x0,x1,z1,n,w,lk in L:
            for _ in range(n):
                e=r.uniform(-1,1);a=x0+e*w;b=x1+e*w*.10;zt=z1+abs(e)*.012+r.uniform(0,.010);z0=min(.170,float(garis(np.array([[a/.199,-math.sqrt(max(.05,1-(a/.199)**2)),0]]))[0])*.199+s.AKAR+r.uniform(-.005,.003));an=r.uniform(.2,1.);q=[]
                for i in range(12):
                    v=i/11;x=lerp(a,b,v)+lk*math.sin(math.pi*v)+e*w*.35*math.sin(math.pi*v);z=lerp(z0,zt,v**1.05);h=s.surf(x,z,.0020+an*.013*math.sin(math.pi*min(1,v*.80+.06))*(1-.40*v));q.append(tuple(h))
                P.append(q)
        P=np.array(P);strands('poni',P,np.linspace(1,.30,12)[None]*np.full((len(P),1),.00125),m,s.head)
    def ekor(s,m,b0,B,titik,r,N=5200,tebal=.040):
        """kuncir berbentuk tetes air mengikuti kurva; b0 pangkal, B arah ikat, titik = 3 geseran kendali Bezier"""
        p0=np.array(b0);p1,p2,p3=[p0+np.array(t) for t in titik];v=np.linspace(0,1,14)[:,None];c=p0*(1-v)**3+3*p1*v*(1-v)**2+3*p2*v*v*(1-v)+p3*v**3;t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)
        a=np.cross(t,(0,1,0));a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(t,a);x=v[:,0];rd=np.interp(x,[0,.10,.35,.65,.88,1],[.016,.024,tebal,tebal*.86,tebal*.42,.005])
        f=r.random(N)*2*np.pi;q=np.sqrt(r.random(N))*(1+.10*np.sin(f*7));pj=r.uniform(.80,1.03,N);P=[]
        for k in range(14):
            u=np.clip(x[k]*pj,0,1)*13;i=np.minimum(u.astype(int),12);w=(u-i)[:,None];g=lambda A:A[i]*(1-w)+A[i+1]*w;R=(g(rd[:,None])[:,0]*q);fk=f+.55*u/13;P.append(g(c)+(np.cos(fk)*R)[:,None]*g(a)+(np.sin(fk)*R)[:,None]*g(b))
        P=gumpal(np.stack(P,1),50,r,.40,.2);strands('kuncir',P,np.linspace(1,.45,14)[None]*np.full((N,1),.0014),m,s.head)
        ik=mat('ikat','#ee4f8e',.7,Sheen_Weight=.5);y=np.linspace(0,2*np.pi,25);settube(tube('ikat',ik,25,s.head,4),[tuple(c[1]*.7+c[0]*.3+math.cos(h)*a[0]*.0225+math.sin(h)*b[0]*.0225) for h in y],[.0088+.0014*math.sin(9*h) for h in y])
    def jepit(s,p,n,h='#f3487f',u=1.):
        """pita kecil di rambut: pusat p, arah hadap n"""
        n=V(n).normalized();x=V((0,0,1)).cross(n).normalized();z=n.cross(x);R=M((x,z,n)).transposed();e=R.to_euler();f=lambda a:tuple(V(p)+R@(V(a)*u));m=mat('jepit',h,.55,Sheen_Weight=.4)
        pr=[('s',f((0,0,.006)),(.0085*u,.0095*u,.0085*u),tuple(e))]
        for k in(-1,1): pr+=[('s',f((k*.027,.004+q,.004)),(.021*u,.0088*u,.0075*u),tuple((R@Euler((0,0,k*t)).to_matrix()).to_euler())) for q,t in((.006,.42),(-.004,-.18))]+[('c',f((k*.004,-.006,.001)),f((k*.017,-.032,.000)),.0038*u,.0062*u)]
        blob('jepit',pr,.0026,4,m,s.head,1)
    def bahan(s,nm,h,h2,kain=False,L=.27,rad=.044):
        m=mat(nm,h,.86,Sheen_Weight=.35);t=NT(m);o=t.kain(L,rad) if kain else t.obj();t.col(t.mix(t.math('MULTIPLY',t.noise(o,7.),.30),lin(h),lin(h2)));w=t.noise(t.n('Mapping',{'Vector':o,'Scale':(300,300,300)}).outputs[0],1.,1.);t.bump(t.math('ADD',t.math('MULTIPLY',w,.10),t.noise(o,9.,2.)),.45,.018);return m
    def badan(s,m,kerah,lebar=1.):
        from scipy.interpolate import PchipInterpolator as Pc
        Z=(-.118,-.09,-.03,.04,.11,.17,.215,.245);X=np.array((.136,.139,.137,.129,.124,.122,.110,.084))*lebar;Y=np.array((.116,.120,.118,.108,.100,.095,.084,.070))*lebar
        pr=[('s',(0,.005,z),(float(Pc(Z,X)(z)),float(Pc(Z,Y)(z)),.040)) for z in np.arange(-.088,.236,.010)]+[('s',(sx*.104,.008,.200),(.046,.050,.046)) for sx in(-1,1)]+[('s',(0,.005,-.098),(.136,.115,.020))]+[('s',(0,.011,.250),(.064,.062,.026))]
        s.torso=blob('torso',pr,.0085,14,m,s.chest,1);bv=s.tbv=BVHTree.FromPolygons([v.co for v in s.torso.data.vertices],[p.vertices[:] for p in s.torso.data.polygons]);K=[]
        for g in np.linspace(0,2*math.pi,25):
            x,y=.0585*math.sin(g),.012-.0565*math.cos(g);h=bv.ray_cast(V((x,y,.5)),V((0,0,-1)))[0];K.append((x,y,(h.z if h else .262)-.0030))
        z=np.array([k[2] for k in K[:-1]]);z=np.real(np.fft.ifft(np.fft.fft(z)*(np.abs(np.fft.fftfreq(24)*24)<3.5)));settube(tube('collar',kerah,25,s.chest,4),[(k[0],k[1],float(z[i%24])) for i,k in enumerate(K)],[.0072]*25)
    def anting(s):
        g=mat('emas','#e0aa45',.25,Metallic=1.);P,F=ico()
        for x in(-1,1): mesh('ant',P*.0072+np.array((x*(s.TLX+.013),-.004,-.052)),F,g,s.head)
class Ibel(Anak):
    TINGGI=.98;KEPK=1.;PINGGUL=.385;PANJANG=False;GAYA=2;AKAR=.012
    def hair(s):
        r=np.random.default_rng(4);m=mat('rambutA',s.WARNA_RAMBUT,.36,Specular_IOR_Level=.5);cap=mat('capA','#130c0a',.8);d=akar(30000,r);n=len(d);h=.004+.017*r.random(n)**1.2;sisi=np.sign(d[:,0]-.22+.05*np.sin(d[:,1]*9));sisi[sisi==0]=1
        p=d*E+C;dr=np.zeros((n,3));ujung=-.232+.030*r.uniform(-1,1,size=n)*r.random(n)-.02*np.clip(d[:,1],0,1);T=[p.copy()];ds=.012;hidup=np.ones(n,bool);N=np.full(n,1)
        for i in range(52):
            q=(p-C)/E;R=np.linalg.norm(q,axis=1);nn=q/R[:,None];az=np.degrees(np.arctan2(np.abs(p[:,0]),-p[:,1]));dep=np.clip((118-az)/35,0,1);at=np.clip((nn[:,2]-.45)/.4,0,1)
            g=np.stack([sisi*(1.5*at+.35*dep),1.35*dep+.25*at,-1.+0*at],1);kep=p[:,2]>-.075
            gt=g-nn*(g*nn).sum(1,keepdims=True);gt/=np.linalg.norm(gt,axis=1,keepdims=True)+1e-9;gb=np.stack([-.10*p[:,0]/.2,-.16*(p[:,1]>.10)+.35*(p[:,1]<.075),-np.ones(n)],1);gb/=np.linalg.norm(gb,axis=1,keepdims=True)
            to=np.where(kep[:,None],gt,gb);dr=to if i==0 else .62*dr+.38*to;dr/=np.linalg.norm(dr,axis=1,keepdims=True)+1e-9;p2=p+dr*ds
            q=(p2-C)/E;R=np.linalg.norm(q,axis=1);tg=1+h*min(1,(i+1)/15)/.19*1.1+.012;k2=(p2[:,2]>-.075);f=np.where(k2|(R<tg),tg/R,1.);p2=np.where((p2[:,2]>-.12)[:,None],q*f[:,None]*E+C,p2)
            p=np.where(hidup[:,None],p2,p);N+=hidup;hidup&=p[:,2]>ujung;T.append(p.copy())
        T=np.stack(T,1);K=12;u=np.linspace(0,1,K)[None]*(N-1)[:,None];i=np.minimum(u.astype(int),T.shape[1]-2);w=(u-i)[...,None];a=np.arange(n)[:,None];P=T[a,i]*(1-w)+T[a,i+1]*w
        P,ok=boy.potong(gumpal(P,300,r,.42,.40));strands('rambutI',P,np.linspace(1,.45,K)[None]*np.full((len(P),1),.0015),m,s.head);s.topi(cap)
        s.poni(m,[(.062,.118,.098,240,.030,.004),(.100,.158,.040,230,.024,.006),(.020,.070,.118,190,.026,.002),(-.030,-.092,.104,250,.032,-.004),(-.078,-.140,.066,240,.028,-.006),(-.112,-.170,.012,170,.016,-.004),(.128,.172,-.005,150,.014,.004)],r);s.anting()
        if s.GAYA==2: s.jepit((-.140,-.118,.128),(-.66,-.60,.45),u=1.45)
    def cloth(s):
        W,W2='#e2206f','#b81257';m=s.gaun=s.bahan('gaun',W,W2);s.lurik2=s.bahan('lenganI',W,W2,True);s.badan(m,s.bahan('kerahI','#cf1a63',W2));s.pant=mat('dalamI','#f6d9e4',.9)
        blob('pinggul',[('s',(0,.004,-.005),(.112,.090,.056)),('s',(.046,.004,-.035),(.066,.080,.050)),('s',(-.046,.004,-.035),(.066,.080,.050))],.008,6,s.pant,s.hip,1)
        s.rok=[]
        for nama in range(3):
            n,k=192,16;o=mesh('rok',[(0,0,0)]*(n*(k+1)),[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(k) for i in range(n)],m,s.hip);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.005;q.offset=-1;s.rok.append(o)
        s.setrok()
    # susunan gaun: badan longgar dari dada, lalu dua lapis renda di bawah
    def setrok(s,sw=0.,swy=0.,kl=0.,kr=0.):
        n,k=192,16;a=np.linspace(0,2*np.pi,n,endpoint=False);Zt=.205;Zb=-.150;pf=lambda z:np.clip((Zt-z)/(Zt-Zb),0,1)
        dasar=lambda z:(.1255+.058*pf(z)**1.15,.1010+.062*pf(z)**1.15)
        for o,(z0,z1,lp,am,fr,kr0) in zip(s.rok,((Zt,-.080,.0,.0042,15,0.),(-.040,-.112,.007,.0062,30,.004),(-.092,-.160,.011,.0075,34,.004))):
            v=np.linspace(0,1,k+1)[:,None];z=z0+(z1-z0)*v;rx,ry=dasar(z);g=np.sin(a*fr+1.3*np.sin(a*3))[None]+.45*np.sin(a*(fr*.43)+2.)[None];lip=lp+kr0*np.exp(-(v/.07)**2)+.010*(v if lp else v*.2);b=am*g*(.35+.65*v)
            u=pf(z);x=(rx+lip+b)*np.cos(a);y=(ry+lip+b)*np.sin(a)+.005;x=x+sw*u*u;y=y+swy*u*u-np.clip(-np.sin(a),0,1)*u*u*(kl*np.clip(.55-np.cos(a),0,1)+kr*np.clip(.55+np.cos(a),0,1));zz=z+.004*g*v
            o.data.vertices.foreach_set('co',np.stack([x,y,np.broadcast_to(zz,x.shape)],2).astype('f').ravel());o.data.update()
    def setarm(s,k,*a):
        mt=Boy.setarm(s,k,*a);p=[q.co.to_3d() for q in s.arm[k].data.splines[0].points];o=p[0]
        settube(s.slv[k],[o+(o-V((0,.008,.2)))*-.25,o,o.lerp(p[1],.8),p[1].lerp(p[2],.5),p[2],p[2].lerp(p[3],.35),p[2].lerp(p[3],.7)],[.020,.0400,.0465,.0490,.0510,.0535,.0560]);return mt
    def setleg(s,k,*a,**q): r=super().setleg(k,*a,**q);s.pnt[k].hide_render=True;return r
    def alas(s):
        """sandal karet tertutup: depan menutup jari, berlubang, tumit terbuka dengan tali"""
        ka=mat('klog','#f4c4c1',.55,Subsurface_Weight=.1,Subsurface_Scale=.01);so=mat('klogsol','#eeb3b1',.6);lu=mat('lubang','#7c4a48',.9);P,F=ico()
        for k,sx in enumerate((-1,1)):
            f=s.foot[k];pr=[('s',(.003*sx,-.078,.024),(.049,.046,.031)),('s',(.002*sx,-.052,.030),(.047,.044,.036)),('s',(0,-.030,.034),(.042,.030,.036))]
            for e in(-1,1): pr+=[('c',(e*.041,-.040,.018),(e*.036,.020,.014),.0085,.0075),('c',(e*.036,.020,.014),(e*.022,.056,.014),.0075,.0075)]
            pr+=[('c',(-.022,.056,.014),(.022,.056,.014),.0075,.0075)];b=blob('klog',pr,.0042,5,ka,f,1)
            Y=np.linspace(-.126,.070,40);hw=np.interp(Y,[-.126,-.116,-.100,-.06,-.02,.02,.05,.064,.070],[.006,.031,.047,.052,.046,.041,.036,.021,.005]);cx=np.interp(Y,[-.12,0,.07],[.004,0,0])*sx;ring=[(cx[i]+hw[i],Y[i]) for i in range(40)]+[(cx[i]-hw[i],Y[i]) for i in range(39,-1,-1)];n=len(ring)
            o=mesh('klogsol',[(x,y,z) for z in(-.015,.008) for x,y in ring],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n))[::-1],[n+i for i in range(n)]],so,f,False);q=o.modifiers.new('b','BEVEL');q.width=.005;q.segments=3;q.limit_method='ANGLE'
            settube(tube('klogtali',ka,9,f,4),[(.040*math.cos(a),-.022+.092*max(0,math.sin(a))**.8,.040+.010*math.sin(a)) for a in np.linspace(0,math.pi,9)],[.0062]*9)
            bv=BVHTree.FromPolygons([v.co for v in b.data.vertices],[p.vertices[:] for p in b.data.polygons])
            for x,y,u in((-.020,-.088,1),(.004,-.096,1),(.026,-.084,1),(-.014,-.062,1.1),(.014,-.060,1.1)):
                h,nn=bv.ray_cast(V((x*sx,y,.3)),V((0,0,-1)))[:2]
                if h: R=np.array(nn.to_track_quat('Z','Y').to_matrix());mesh('lubang',(P*np.array((.0062*u,.0074*u,.0012)))@R.T+np.array(h),F,lu,f)
class Abel(Anak):
    TINGGI=.86;KEPK=1.06;PINGGUL=.350;GAYA=2;PANJANG=True;MB=1.00;FACE=[('k',(.196,.187,.192,.066,.095)),('s',(0,-.190,-.028),(.024,.024,.018))]
    def hair(s):
        r=np.random.default_rng(8);m=mat('rambutB',s.WARNA_RAMBUT,.36,Specular_IOR_Level=.5);cap=mat('capA','#130c0a',.8);d=akar(27000,r);dua=s.GAYA==2
        nb=lambda v:np.array(v)/np.linalg.norm(v);Bs=[nb((-.80,.30,.52)),nb((.80,.30,.52))] if dua else [nb((0,.30,.95))];B=np.where(d[:,:1]<.01*np.sin(d[:,1:2]*14),Bs[0],Bs[-1])
        om=np.arccos(np.clip((d*B).sum(1),-1,1));k=om>.10;d,om,B=d[k],om[k],B[k];T=B-d*(d*B).sum(1,keepdims=True);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;h=.002+.006*r.random(len(d));tep=np.clip((d[:,2]-garis(d))/.16,0,1);bel=np.clip(np.abs(d[:,0])/.12,0,1) if dua else 1.;P=[]
        for i in range(10):
            v=i/9;L=(om*v)[:,None];g=d*np.cos(L)+T*np.sin(L);P.append(g*E*(1+(h*math.sin(math.pi*min(1,v+.05))/.19+.030*np.sqrt(tep)*(.35+.65*bel)*math.sin(math.pi*min(1,v*.9+.12))+.010*np.sin(np.arctan2(d[:,0],d[:,1])*22)*(1-v*.5))[:,None])+C)
        P,ok=boy.potong(np.stack(P,1));strands('rambutB',P,np.linspace(1,.7,10)[None]*np.full((len(P),1),.0014),m,s.head);s.topi(cap)
        for q in Bs:
            b0=q*E*1.02+C;sx=math.copysign(1,q[0]) if dua else 1
            s.ekor(m,b0,q,[(sx*.050,.005,.050),(sx*.115,.0,-.010),(sx*.085,-.005,-.165)] if dua else [(.010,.030,.085),(.120,.050,.125),(.165,.045,-.045)],r,tebal=.036 if dua else .042)
        s.poni(m,[(.012,.020,.094,230,.024,.002),(.052,.066,.086,230,.024,.003),(-.030,-.030,.090,230,.024,-.002),(-.068,-.082,.082,230,.022,-.003),(.092,.120,.066,200,.020,.004),(-.104,-.130,.060,190,.018,-.004),(.128,.166,.006,120,.012,.004),(-.132,-.168,.002,120,.012,-.004)],r);s.anting()
    def cloth(s):
        W,W2='#f8e3e4','#ecc9cf';s.lurik2=s.bahan('lenganB',W,W2,True);s.badan(s.bahan('kaosB',W,W2),s.bahan('kerahB','#f3cfd6',W2))
        # pita kecil di dada
        pt=mat('pita','#ee7fa6',.6);q=lambda x,z:s.tbv.ray_cast(V((x,-1,z)),V((0,1,0)))[0]+V((0,-.002,0));X,Z=0.,.120
        for sx in(-1,1):
            settube(tube('pita',pt,7,s.chest,3),[q(X+sx*a,Z+b) for a,b in((0,0),(.012,.011),(.024,.012),(.027,.002),(.020,-.007),(.010,-.004),(0,0))],[.0022]*7);settube(tube('pita',pt,4,s.chest,3),[q(X+sx*a,Z+b) for a,b in((0,0),(.006,-.010),(.010,-.018),(.015,-.026))],[.0022]*4)
        def garisk(nm,uv):
            m=mat(nm,'#f7ebe6',.9,Sheen_Weight=.25);t=NT(m)
            if uv: a=t.math('MULTIPLY',t.n('SeparateXYZ',{'Vector':t.n('TexCoord').outputs['UV']}).outputs[1],22.);o=t.kain(.3,.06)
            else: o=t.obj();a=t.math('MULTIPLY',t.n('SeparateXYZ',{'Vector':o}).outputs[0],58.)
            t.col(t.ramp(t.math('FRACT',a),[(0,'#f9eee9'),(.62,'#cf8f94'),(.90,'#f9eee9')],'CONSTANT'));t.bump(t.noise(o,14.,2.),.5,.018);return m
        s.pant=garisk('celanaB',True);blob('pinggul',[('s',(0,.004,-.005),(.120,.096,.060)),('s',(.050,.004,-.035),(.072,.086,.055)),('s',(-.050,.004,-.035),(.072,.086,.055))],.008,6,garisk('pinggulB',False),s.hip,1)
    def alas(s):
        s.SEPATU=False;s.sandal();h={'sol':'#ee7da5','tali':'#f28db2'}
        for o in bpy.data.objects:
            if o.parent in s.foot and o.name.split('.')[0] in h: o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=lin(h[o.name.split('.')[0]])
KANAN=lambda sx:(V((sx*.215,-.030,-.035)),V((sx*.5,.7,-.5)),V((-sx,.1,0)),0,V((sx*.10,-.18,-1)))
def berdua(i,a,jarak=.235,yaw=0.):
    doni.diri(i,pos=(-jarak,0,0),yaw=yaw+.10,kepala=(0,.04,.06),alis=.35,senyum=.25,buka=.86,mulut=(.040,.004,.75),lengan=(KANAN(-1),KANAN(1)))
    doni.diri(a,pos=(jarak*.95,-.03,0),yaw=yaw-.10,kepala=(-.02,-.10,-.06),alis=.55,buka=.84,senyum=.45,mulut=(.054,.017,1.),lengan=(KANAN(-1),KANAN(1)))
