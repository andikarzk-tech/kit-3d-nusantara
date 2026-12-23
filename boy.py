from kit import *
def skinmat():
    m=mat('skin','#b9754a',.48,Subsurface_Weight=.22,Subsurface_Scale=.03,Specular_IOR_Level=.4)
    m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.35,.18)
    t=NT(m);o=t.obj();n=t.noise(o,60.);t.bump(n,.06,.004);return m
def headskin():
    m=skinmat();m.name='headskin';t=NT(m);o=t.obj();c=lin('#b9754a')
    # rona pipi, hidung, telinga (koordinat lokal kepala)
    for p,r,k in(((.115,-.15,-.055),.075,.55),((-.115,-.15,-.055),.075,.55),((0,-.215,-.02),.045,.4),((.2,0,-.01),.06,.4),((-.2,0,-.01),.06,.4)):
        d=t.n('VectorMath',operation='DISTANCE');t.set(d.inputs[0],o);d.inputs[1].default_value=p
        f=t.math('MULTIPLY',t.ramp(t.math('DIVIDE',d.outputs['Value'],r),[(0,1.),(1,0.)],'EASE'),k);c=t.mix(f,c,lin('#c9543a'))
    t.col(c);return m
def di_telinga(p,x0=.150): return (np.abs(p[...,0])>x0)&((((p[...,1]-.014)/.043)**2+((p[...,2]+.008)/.060)**2)<1)
def potong(P):
    """rambut berhenti sebelum menyentuh telinga; yang berakar di telinga dibuang"""
    m=di_telinga(P);k=P.shape[1];f=np.where(m.any(1),m.argmax(1),k);ok=f>1;P,f=P[ok],f[ok];u=np.linspace(0,1,k)[None]*np.where(f<k,(f-1.2)/(k-1),1.)[:,None]*(k-1);i=np.minimum(u.astype(int),k-2);w=(u-i)[...,None];n=np.arange(len(P))[:,None]
    return P[n,i]*(1-w)+P[n,i+1]*w,ok
class Boy:
    duduk=False
    TINGGI=1.;TLX=.193;KEP=1.;KZ=.47;ALISGERAK=.008;MATA=.0092;ALIS=-.007;LEHER=.0455;LZ=.266;SLV=None;LIP='#a4563a'
    FACE=[('k',(.196,.188,.197,.045,.11)),('s',(0,-.190,-.022),(.027,.029,.023))]
    def __init__(s):
        s.root=empty('root');s.root.scale=(s.TINGGI,)*3;s.hip=empty('hip',s.root,(0,0,.44));s.chest=empty('chest',s.hip,(0,0,.06));s.head=empty('head',s.chest,(0,0,.47))
        sk=s.sk=skinmat();hs=headskin()
        s.face=blob('face',s.FACE,.008,7,hs,s.head,1)
        me=s.face.data;s.bvh=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
        s.telinga(hs)
        s.neck=tube('neck',sk,12,s.chest,8);s.face.shape_key_add(name='B');kb=s.face.shape_key_add(name='jaw')
        for v in kb.data:
            c=v.co;w=sm(-.075,-.125,c.z) if c.z<-.075 else 0;w*=sm(.06,-.06,c.y) if c.y<.06 else 0;c.z-=.017*w;c.y+=.003*w
        s.head.scale=(s.KEP,)*3;s.eyes();s.hair();s.mouthinit();s.brow();s.cloth();s.limbs()
    def surf(s,x,z,off=0.):
        h=s.bvh.ray_cast(V((x,-1,z)),V((0,1,0)));return (h[0]+h[1]*off) if h[0] else V((x,-.18,z))
    def telinga(s,m):
        m=m.copy();m.name='kulit_telinga';m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=0.
        for sx in(-1,1):
            X=s.TLX;p=lambda x,y,z:V((sx*(X+x),y,z));rim=[]
            for i in range(15):
                a=math.radians(35+225*i/14);y=.016-.030*math.cos(a);z=-.002+.041*math.sin(a);rim.append(p(.008+.013*sm(-.010,.040,y),y,z))
            pr=[('s',p(-.002,.014,-.004),(.0105,.028,.040),(0,0,-sx*.30))]+[('c',u,v,.0068,.0068) for u,v in zip(rim,rim[1:])]
            ah=[p(.010,.016-.015*math.cos(a),-.006+.022*math.sin(a)) for a in np.radians(np.linspace(75,235,8))];pr+=[('c',u,v,.0042,.0042) for u,v in zip(ah,ah[1:])]
            pr+=[('c',q,p(-.004,.012,-.006),.0060,.0110) for q in rim]+[('c',rim[-1],p(-.006,.002,-.040),.0075,.0105),('c',p(.007,.004,-.049),p(-.010,-.002,-.040),.0110,.0120)]
            # cuping (lobus) menggantung
            pr+=[('s',p(.008,.004,-.049),(.0085,.0125,.0140)),('c',rim[-1],p(.009,.008,-.046),.0068,.0085)]
            s.kuping=blob('telinga',pr,.0024,3,m,s.head)
    def eyes(s):
        m=mat('eye','#ffffff',.25,Coat_Weight=.7,Coat_Roughness=.22);t=NT(m)
        x=t.n('SeparateXYZ',{'Vector':t.n('VectorMath',{0:t.obj()},operation='NORMALIZE').outputs[0]})
        f=t.math('MULTIPLY',x.outputs[1],-1.);ang=t.math('DIVIDE',t.math('ARCCOSINE',f),1.0)
        iris=t.ramp(t.math('ADD',t.math('MULTIPLY',x.outputs[2],-1.1),.45),[(0,'#1d0d06'),(.5,'#5a2c12'),(1,'#b4692c')])
        c=t.ramp(ang,[(0,0.),(.255,0.),(.275,1.),(1,1.)]);c=t.mix(c,lin('#050303'),iris)
        c=t.mix(t.ramp(ang,[(0,0.),(.47,0.),(.52,1.),(1,1.)]),c,lin('#120805'))
        c=t.mix(t.ramp(ang,[(0,0.),(.53,0.),(.57,1.),(1,1.)]),c,lin('#f3ece4'));t.col(c)
        lash=mat('lash','#140b08',.5);glint=mat('glint','#ffffff',.3,Emission_Color=(1,1,1,1),Emission_Strength=1.)
        s.eye=[];s.eyaw=[];s.gl=[];s.up=[];s.lo=[];R=.054;P,F=ico()
        vs,fs=[],[];nu,nv=40,14
        for j in range(nv+1):
            for i in range(nu): a=2*math.pi*i/nu;b=math.pi/2*j/nv;vs.append((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)))
        for j in range(nv):
            for i in range(nu): fs.append([j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i])
        for sx in(-1,1):
            h=s.bvh.ray_cast(V((sx*.074,-1,.010)),V((0,1,0)));nn=h[1].normalized();yw=math.atan2(nn.x,-nn.y);s.eyaw.append(yw)
            c=empty('eyec',s.head,h[0]-nn*(R*.48-s.MATA));s.ec=getattr(s,'ec',[])+[(c,c.location.copy(),nn.copy())];c.rotation_euler=(-math.asin(nn.z)*.6,0,yw);c.scale=(.96,.48,1.08)
            e=mesh('eye',P*R,F,m,c);s.eye.append(e)
            g=mesh('gl',P*.0046+np.array((-.007,-R*.972,.013)),F,glint,c);s.gl.append(g)
            for nm,lst,k in(('up',s.up,1.025),('lo',s.lo,1.035)):
                l=mesh(nm,np.array(vs)*R*k,fs,s.face.data.materials[0],c);q=l.modifiers.new('s','SOLIDIFY');q.thickness=.004;lst.append(l)
            lb=tube('lash2',lash,13,s.lo[-1],3);A2=np.linspace(math.radians(6),math.radians(174),13);settube(lb,[(R*1.050*math.cos(a),R*1.050*math.sin(a),.001) for a in A2],[.0012+.0034*math.sin(math.pi*i/12)**.6 for i in range(13)]);s.lash2=getattr(s,'lash2',[])+[lb]
            la=tube('lash',lash,13,s.up[-1],3);s.lash1=getattr(s,'lash1',[])+[la]
            A=np.linspace(math.radians(188),math.radians(352),13);rr=R*1.045
            settube(la,[(rr*math.cos(a),rr*math.sin(a),-.001) for a in A],[.0012+.0032*math.sin(math.pi*i/12)**.6 for i in range(13)])
    def hair(s):
        m=mat('hair','#1a0f0b',.38,Specular_IOR_Level=.5);cap=mat('cap','#120a08',.8)
        n=26000;u=rng.random(n)*2-1;a=rng.random(n)*2*math.pi;r=np.sqrt(1-u*u);d=np.stack([r*np.cos(a),r*np.sin(a),u],1)
        front=-d[:,1];hl=np.where(front>.25,.70+.04*np.cos(d[:,0]*9),np.where(front>-.2,.12+.48*np.clip((front+.2)/.45,0,1),-.42))
        d=d[(d[:,2]>hl)];base=d*np.array((.199,.191,.196))+np.array((0,0,.02))
        cr=np.array((.03,.09,.23));T=base-cr;T-=(T*d).sum(1,keepdims=True)*d;T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-6
        nc=230;ci=rng.choice(len(d),nc);D2=((base[:,None]-base[ci][None])**2).sum(2);w=ci[D2.argmin(1)]
        L=((.052+.018*rng.random(len(d)))*np.where((-d[:,1]>.3)&(d[:,2]<.8),.72,1.))[:,None]*(1+.2*np.sin(np.arange(len(d))*0+w*1.7))[:,None]
        sd=np.stack([np.sin(w*3.1),np.cos(w*5.3),np.sin(w*7.7)],1)*.26;dirT=T+sd;pts=[]
        for k in range(7):
            v=k/6;p=base+L*(d*(.50*v-.34*v*v)+dirT*(.75*v*v+.2*v));p[:,2]-=.018*v*v
            tip=base[w]+L*(d[w]*(.50*v-.34*v*v)+dirT[w]*(.75*v*v+.2*v));tip[:,2]-=.018*v*v
            pts.append(p*(1-.72*v**1.2)+tip*.72*v**1.2)
        PP,ok=potong(np.stack(pts,1));d=d[ok];R=np.linspace(1,.25,7)[None]*np.full((len(d),1),.0014);strands('hairs',PP,R,m,s.head)
        P,F=ico();q=P.copy();keep=lambda v:v[2]>(.62 if -v[1]>.25 else(.14+.48*max(0,min(1,(-v[1]+.2)/.45)) if -v[1]>-.2 else -.4))
        mesh('cap',P*np.array((.2015,.1935,.1985))+np.array((0,0,.02)),[f for f in F if all(keep(P[i]) and not di_telinga(P[i]*.2+np.array((0,0,.02))) for i in f)],cap,s.head)
        # ikat kepala batik
        b=s.batik=batik();plain=s.plain=mat('ikat','#4a2412',.85,Sheen_Weight=.3);NT(plain).bump(NT(plain).noise(NT(plain).obj(),40.),.4,.01);vs,fs=[],[];N=96
        for i in range(N):
            a=2*math.pi*i/N
            for z,o in((-.021,0),(-.012,.007),(.004,.009),(.014,.006),(.021,0)):
                h=.131-.040*(1+math.sin(a))/2+z+.004*math.sin(a*7);rr=math.sqrt(max(.01,1-((h-.02)/.197)**2));k=1+.0*a
                vs.append((math.cos(a)*(.2*rr+.004+o),math.sin(a)*(.192*rr+.006+o),h))
        for i in range(N):
            for j in range(4): fs.append([i*5+j,((i+1)%N)*5+j,((i+1)%N)*5+j+1,i*5+j+1])
        o=mesh('band',vs,fs,b,s.head)
        def bu(p,v):
            i=v//5;i=N if(i==0 and p//4==N-1) else i;return ((i/N*2*math.pi+math.pi)*.19*21,(-.021,-.012,.004,.014,.021)[v%5]*21+.5)
        setuv(o,bu);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.006
        blob('knot',[('s',(.170,-.09,.127),(.022,.02,.02)),('s',(.209,-.085,.150),(.036,.010,.017),(0,-.75,.15)),('s',(.212,-.078,.100),(.040,.010,.018),(0,.65,.2)),('s',(.231,-.074,.078),(.020,.009,.020),(0,.9,.2))],.004,3,plain,s.head)
    def brow(s):
        m=mat('brow','#1c100b',.7);s.br=[tube('brow',m,7,s.head,4) for _ in(0,1)]
    def setbrow(s,up,ang):
        for sx,o in zip((-1,1),s.br):
            pts=[]
            for i in range(7):
                u=i/6;x=sx*(.036+.082*u);z=.088+up*s.ALISGERAK+.016*math.sin(math.pi*min(1,u*.95+.1))-.012*u+ang*.016*(.5-u)
                pts.append(s.surf(x,z+.004+s.ALIS,.0045))
            settube(o,pts,[.004,.0078,.0085,.008,.007,.0055,.002])
    def mouthinit(s):
        s.mm=[mat('mouthin','#3d0d0c',.6),mat('teeth','#f7f1e6',.25),mat('tongue','#c4504a',.4)]
        s.lipm=mat('lip',s.LIP,.42,Subsurface_Weight=.2,Subsurface_Scale=.02);s.lip=tube('lip',s.lipm,73,s.head,3)
        me=bpy.data.meshes.new('mouth');[me.materials.append(x) for x in s.mm];s.mo=link(bpy.data.objects.new('mouth',me),s.head)
    def setmouth(s,w,op,smile):
        s.face.data.shape_keys.key_blocks['jaw'].value=min(1,op/.03);zc=-.083;N=36
        def edge(u,top):
            x=w*u;c=smile*.020*(u*u)-smile*.006;arch=(1-u*u)
            return x,zc+c+(op*.3*arch**.8 if top else -op*arch**.62)
        out=[edge(-1+2*i/N,True) for i in range(N+1)]+[edge(1-2*i/N,False) for i in range(1,N)]
        P=[s.surf(x,z,.0025) for x,z in out];P.append(P[0])
        settube(s.lip,P,[.0021+(.0011 if i>N else 0) for i in range(len(P))])
        vs,fs,mi=[],[],[];K=30
        for i in range(N*2+1):
            u=-1+i/N;xt,zt=edge(u,True);_,zb=edge(u,False)
            for j in range(K+1): vs.append(s.surf(xt,lerp(zt,zb,j/K),.0012))
        for i in range(N*2):
            for j in range(K):
                u=-1+(i+.5)/N;v=(j+.5)/K;k=0
                if op>.008:
                    if v<.30 and abs(u)<.86:k=1
                    elif v>.62+.3*u*u and abs(u)<.75:k=2
                a=i*(K+1)+j;fs.append([a,a+1,a+K+2,a+K+1]);mi.append(k)
        me=s.mo.data;me.clear_geometry();me.from_pydata(vs,[],fs);me.polygons.foreach_set('material_index',mi);me.shade_smooth();me.update()
    def cloth(s):
        m=mat('lurik','#c9b48c',.85,Sheen_Weight=.3);t=NT(m);o=t.obj();x=t.n('SeparateXYZ',{'Vector':o}).outputs
        nx=t.math('ABSOLUTE',t.n('SeparateXYZ',{'Vector':t.n('TexCoord').outputs['Normal']}).outputs[0]);sd=t.math('GREATER_THAN',nx,.80)
        f=t.math('FRACT',t.math('ADD',t.math('MULTIPLY',t.math('MULTIPLY',x[0],26.),t.math('SUBTRACT',1.,sd)),t.math('MULTIPLY',t.math('MULTIPLY',x[1],26.),sd)));c=t.ramp(f,[(0,'#7a2f22'),(.16,'#d9c08a'),(.5,'#2f4a4a'),(.62,'#d9c08a'),(.86,'#d9c08a'),(.93,'#a8552f')],'CONSTANT')
        c=t.mix(t.math('MULTIPLY',t.noise(o,9.),.35),c,lin('#6b4a30'));t.col(c)
        w=t.noise(t.n('Mapping',{'Vector':o,'Scale':(260,260,420)}).outputs[0],1.,1.);t.bump(t.math('ADD',t.math('MULTIPLY',w,.12),t.noise(o,11.,2.)),.55,.022);s.lurik=m
        m2=mat('lurik2','#c9b48c',.85,Sheen_Weight=.3);t=NT(m2);x=t.n('SeparateXYZ',{'Vector':t.n('TexCoord').outputs['UV']}).outputs;f=t.math('FRACT',t.math('MULTIPLY',x[1],9.))
        c=t.ramp(f,[(0,'#7a2f22'),(.16,'#d9c08a'),(.5,'#2f4a4a'),(.62,'#d9c08a'),(.86,'#d9c08a'),(.93,'#a8552f')],'CONSTANT');t.col(t.mix(t.math('MULTIPLY',t.noise(t.kain(.27,.044),9.),.35),c,lin('#6b4a30')));t.bump(t.noise(t.kain(.27,.044),16.,2.),.5,.02);s.lurik2=m2
        tb=blob('torso',[('s',(0,.005,.0),(.128,.1,.12)),('s',(0,0,.1),(.13,.1,.13)),('s',(0,.005,.2),(.115,.085,.08)),('s',(.105,.008,.2),(.055,.055,.05)),('s',(-.105,.008,.2),(.055,.055,.05)),('s',(0,.01,.255),(.068,.064,.03))],.0085,8,m,s.chest,1)
        dk=mat('trim','#5d241b',.8);r=tube('collar',dk,17,s.chest,3)
        settube(r,[(.0580*math.sin(a),.014-.0565*math.cos(a),.277-.014*math.cos(a)) for a in np.linspace(0,2*math.pi,17)],[.0085]*17)
        bt=mat('button','#3b2415',.3)
        bv=BVHTree.FromPolygons([v.co for v in tb.data.vertices],[p.vertices[:] for p in tb.data.polygons])
        pl=tube('placket',dk,8,s.chest,3);Z=np.linspace(.25,-.02,8);settube(pl,[bv.ray_cast(V((0,-1,z)),V((0,1,0)))[0]+V((0,.002,0)) for z in Z],[.0055]*8)
        P,F=ico()
        for z in(.2,.13,.06):
            q=bv.ray_cast(V((0,-1,z)),V((0,1,0)))[0];mesh('b',P*np.array((.0105,.006,.0105))+np.array(q)+np.array((0,-.004,0)),F,bt,s.chest)
        s.pant=mat('pant','#3a2f3a',.9);NT(s.pant).bump(NT(s.pant).noise(NT(s.pant).n('Mapping',{'Vector':NT(s.pant).n('TexCoord').outputs['UV'],'Scale':(.3,.35,1)}).outputs[0],16.),.5,.02)
        # sarung batik melilit pinggang
        s.sarN=(72,12);n,k=s.sarN;vs=[(0,0,0)]*(n*(k+1));fs=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(k) for i in range(n)]
        s.sar=mesh('sarung',vs,fs,s.batik,s.hip);setuv(s.sar,lambda p,v:((((v%n) if not((v%n)==0 and p%n==n-1) else n)-n/4)/n*2*math.pi*.152*17.8,(v//n)/k*.205*17.8))
        q=s.sar.modifiers.new('s','SOLIDIFY');q.thickness=.007
        q=s.sar.modifiers.new('q','SUBSURF');q.levels=q.render_levels=1
        r=tube('belt',s.plain,25,s.hip,4);settube(r,[(.138*math.cos(a),.004+.112*math.sin(a),.052+.006*math.sin(3*a)) for a in np.linspace(0,2*math.pi,25)],[.0165]*25)
    def setsar(s,sw,swy,kl,kr):
        n,k=s.sarN;co=[]
        for j in range(k+1):
            v=j/k
            for i in range(n):
                a=2*math.pi*i/n;fo=(.009*math.sin(a*9+1)+.006*math.sin(a*14))*v
                rx=.134+.036*v+fo;ry=.108+.032*v+fo
                x=math.cos(a);y=math.sin(a);push=(max(0,-y))*v*v*(kl*max(0,.55-x)+kr*max(0,.55+x));bk=max(0,y)*v*v*(kl+kr)*.35
                co.append((rx*x+sw*v*v,ry*y-push+bk+swy*v*v+.004,.055-.205*v-.018*v*max(0,x)*1.2))
        s.sar.data.vertices.foreach_set('co',np.array(co,'f').ravel());s.sar.data.update()
    def sethead(s,rot):
        s.head.rotation_euler=rot;R=Euler(rot).to_matrix();piv=V((0,.02,-.135));piv=piv*s.KEP;s.head.location=V((0,0,s.KZ))+piv-R@piv
        # leher: ramping di tengah, melebar halus ke bahu dan ke bawah dagu
        b=V((0,.014,s.LZ));t=s.head.location+R@V((0,.005,-.159))*s.KEP;top=s.head.location+R@V((0,.018,-.13))*s.KEP;q=s.LEHER;d=t-b
        U=(0,.10,.24,.42,.60,.78,.91,1.);F=(1.27,1.14,1.05,1.,1.,1.03,1.10,1.21)
        settube(s.neck,[V((0,.010,s.LZ-.05)),b-V((0,.003,.014))]+[b+d*u for u in U]+[t.lerp(top,.35),top],[q*1.30,q*1.34]+[q*f for f in F]+[q*1.20,q*1.1])
    DUDUK=(.128,.078,.23)
    def setsar_duduk(s,lutut,kaki):
        """kain mengikuti pinggang -> paha -> tulang kering. lutut/kaki: titik di ruang badan (root)"""
        mi=s.hip.matrix_local.inverted();K=mi@((lutut[0]+lutut[1])/2);A=mi@((kaki[0]+kaki[1])/2);rx,ry,pj=s.DUDUK
        W=V((0,.004,.055));H=V((0,.012,-.020));P=[W,V((0,.008,.018)),H,H.lerp(K,.35),H.lerp(K,.72),K,K.lerp(A,.3),K.lerp(A,.65),A]
        P=[np.array(tuple(p)) for p in P]
        for _ in range(3): P=[P[0]]+[q for a,b in zip(P,P[1:]) for q in(a*.75+b*.25,a*.25+b*.75)]+[P[-1]]
        P=np.array(P);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n,k=s.sarN;L=min(pj,d[-1]);u=np.linspace(0,L,k+1);C=np.stack([np.interp(u,d,P[:,i]) for i in range(3)],1)
        t=np.gradient(C,axis=0);t[:,0]=0;t/=np.linalg.norm(t,axis=1,keepdims=True);N=np.cross((1,0,0),t);h=np.linspace(0,2*np.pi,n,endpoint=False);z=np.interp(u,[0,.05,.12,.30,.46],[1,1,0,0,0]);w=np.interp(u,[0,.07,.20,.46],[0,1,1,.86])
        RX=.128+(rx-.128)*w+.010*np.sin(np.pi*np.clip(u/.14,0,1));RY=ry+(.106-ry)*z;fo=.0035*np.sin(h*7+1)[None]*w[:,None]
        co=C[:,None]+((RX[:,None]+fo)*np.sign(np.cos(h))*np.abs(np.cos(h))**.9)[...,None]*np.array((1.,0,0))+((RY[:,None]+fo)*np.sign(np.sin(h))*np.abs(np.sin(h))**.85)[...,None]*N[:,None]
        s.sar.data.vertices.foreach_set('co',co.astype('f').ravel());s.sar.data.update()
    def limbs(s):
        sk=s.sk;s.arm=[];s.slv=[];s.leg=[];s.pnt=[];s.hand=[];s.foot=[];s.tekuk=[];s.cuff=[]
        for sx in(-1,1):
            s.arm.append(tube('arm',sk,13,s.chest));s.slv.append(lengan_kain('slv',s.lurik2,9,s.chest));s.leg.append(tube('leg',sk,13,s.root));s.pnt.append(tube('pnt',s.pant,13,s.root))
            nk=mat('kuku','#d99a78',.28,Coat_Weight=.35,Coat_Roughness=.1) if 'kuku' not in bpy.data.materials else bpy.data.materials['kuku']
            # tangan: +Z lokal = arah jari, -Y = telapak, ibu jari ke arah -sx
            def hand(curl,spr,tunjuk=False):
                # jari ramping dengan celah nyata di antaranya; pangkal melebar mengikuti telapak
                pr=[('s',(0,0,.028),(.0285,.0135,.029)),('c',(0,0,.002),(0,0,.020),.0194,.0165),('s',(0,0,.014),(.0225,.0155,.018)),('s',(0,-.003,.040),(.0275,.0115,.014))]
                NL=[]
                for x,l,z0,r in((-.0222,.039,.046,.0066),(-.0076,.046,.0495,.0070),(.0074,.043,.0485,.0069),(.0214,.033,.044,.0060)):
                    x*=sx;b=V((x,0,z0));an=x*spr;f=lambda c:V((math.sin(an),-math.sin(c)*math.cos(an),math.cos(c)*math.cos(an)))
                    c3=(curl*.5,curl*1.25,curl*1.9) if not tunjuk else ((.05,.10,.16) if x*sx<-.015 else (1.42,2.95,3.95));q=b+f(c3[0])*l*.46;w=q+f(c3[1])*l*.31;t=w+f(c3[2])*l*.25
                    pr+=[('c',b-V((0,0,.012)),b,r*1.02,r*1.02),('c',b,q,r*1.02,r),('c',q,w,r,r*.95),('c',w,t,r*.95,r*.84)];NL.append((t,t-w,(0,1,0),r*.84))
                th=V((-sx*.020,-.004,.012));q=th+V((-sx*.019,-.007,.015));w=q+V((-sx*.011,-.005,.016))
                if tunjuk: th=V((-sx*.018,-.006,.012));q=th+V((-sx*.008,-.017,.014));w=q+V((sx*.017,-.007,.009))
                pr+=[('c',th,q,.0112,.0086),('c',q,w,.0086,.0072)];NL.append((w,w-q,(-sx*.35,1,0),.0072))
                h=blob('hand',pr,.0021,3,sk,s.chest);h['kuku']=kuku('kukuT',NL,nk,h).name;return h
            s.hand.append((hand(.62,6.),hand(.14,15.),hand(.1,3.,True)))
            # kaki: lima jari terpisah, ibu jari di sisi dalam
            pr=[telapak(sx),('c',(0,.021,.040),(0,.020,.071),.0232,.0212)]
            NL=[]
            for x,y0,l,q,an in((-.0250,-.060,.034,.0108,-.04),(-.0058,-.062,.036,.0070,.03),(.0092,-.060,.032,.0066,.09),(.0225,-.055,.028,.0062,.17),(.0340,-.047,.024,.0058,.27)):
                f=V((math.sin(an)*sx,-math.cos(an),0));b=V((x*sx,y0,.0145));m1=b+f*l*.55+V((0,0,.0012));e=b+f*l+V((0,0,.0095+q*.25-.0145));pr+=[('c',b,m1,q*.98,q*.95),('c',m1,e,q*.95,q*1.04)];NL.append((e,f+V((0,0,-.25)),(0,0,1),q))
            s.foot.append(blob('foot',pr,.0022,5,sk,s.root));ku=kuku('kukuK',NL,nk,s.foot[-1]);s.tekuk.append([])
            for o in(s.foot[-1],ku):
                o.shape_key_add(name='B');kb=o.shape_key_add(name='jari')
                for v in kb.data:
                    y,z=v.co.y,v.co.z;w=.60*sm(-.046,-.070,y) if y<-.046 else 0.
                    if w: dy,dz=y+.054,z-.012;v.co.y=-.054+dy*math.cos(w)+dz*math.sin(w);v.co.z=.012-dy*math.sin(w)+dz*math.cos(w)
                s.tekuk[-1].append(kb)
    @staticmethod
    def ik(a,c,l1,l2,pole):
        d=c-a;L=min(d.length,(l1+l2)*.999);dn=d.normalized();x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-x*x))
        p=pole-dn*pole.dot(dn);p.normalize();return a+dn*x+p*h,a+dn*L
    @staticmethod
    def path(a,b,c,n):
        o=[]
        for i in range(n):
            u=i/(n-1)*2;o.append(a.lerp(b,u) if u<1 else b.lerp(c,u-1))
        for _ in range(3): o=[o[0]]+[(o[i-1]+o[i]*2+o[i+1])/4 for i in range(1,n-1)]+[o[-1]]
        return o
    def setarm(s,k,target,pole,palm,openh,hd=None):
        sx=(-1,1)[k];a=V((sx*.118,.008,.205));e,w=s.ik(a,V(target),.135,.135,V(pole));p=s.path(a,e,w,13)
        settube(s.arm[k],p,[lerp(.031,.0192,i/11) for i in range(12)]+[.0172])
        q=p[:9] if False else [p[0].lerp(p[0],0)]+p[1:7]
        q=[a+(a-V((0,.008,.2)))*-.25]+[p[0],p[0].lerp(p[1],.8),p[1].lerp(p[2],.6),p[2].lerp(p[3],.4),p[3].lerp(p[4],.2),p[4],p[4].lerp(p[5],.55),p[5].lerp(p[6],.05)];settube(s.slv[k],q[:9],[.020,.0405,.0465,.047,.0465,.046,.0465,.048,.049])
        if s.SLV: settube(s.slv[k],[q[0]]+[p[i] for i in(0,1,3,5,7,9,10,11)],s.SLV)
        d=V(hd).normalized() if hd else (w-p[-3]).normalized();n=V(palm);n=(n-d*n.dot(d)).normalized()
        x=(-n).cross(d).normalized();mt=M((x,-n,d)).transposed().to_4x4();mt.translation=w-d*.004
        for i,h in enumerate(s.hand[k]): h.matrix_local=mt;h.hide_render=i!=int(openh);bpy.data.objects[h['kuku']].hide_render=h.hide_render
        return mt
    def setleg(s,k,foot,pitch,yaw=0.,L=.19):
        sx=(-1,1)[k];hp=s.root.matrix_world.inverted()@s.hip.matrix_world@V((sx*.062,.0,-.02))
        Rm=Euler((pitch,0,yaw)).to_matrix();f=V(foot);ank=f+Rm@V((0,.02,.072));kn,an=s.ik(hp,ank,L,L,V((sx*.12,-1,0)));p=s.path(hp,kn,an,13)
        settube(s.leg[k],p[:12]+[an-Rm@V((0,-.001,.030))],[.045,.044,.043,.041,.0385,.0365,.0355,.0350,.0335,.0300,.0262,.0236,.0225])
        settube(s.pnt[k],p[:9]+[p[9]]*4,[.046,.048,.050,.052,.053,.054,.0545,.0545,.054,.0535,.0535,.0535,.0535])
        mt=Rm.to_4x4();mt.translation=an-Rm@V((0,.02,.072));s.foot[k].matrix_local=mt
        for kb in s.tekuk[k]: kb.value=max(0.,min(1.,pitch/.60))
        return kn-hp
    def lids(s,o,lo=.0,gx=0.,gz=0.,tawa=0.):
        dlm=.0068*max(sm(0,.8,tawa),1-sm(.05,.45,o))  # mata tertutup: kelopak masuk rata dengan wajah
        for i in(0,1):
            c,l0,nn=s.ec[i];c.location=l0-nn*dlm
            s.lo[i].hide_render=True;s.lash2[i].hide_render=tawa<=.02;s.lash1[i].hide_render=tawa>.5  # kelopak bawah tampak seperti kantung mata
            s.gl[i].hide_render=o<.62;s.gl[i].rotation_euler=(-gz,0,gx-s.eyaw[i]*.75)
            s.eye[i].rotation_euler=(-gz,0,gx-s.eyaw[i]*.75)
            s.up[i].rotation_euler=(math.radians(lerp(24,-46,o))*1.0-gz*.35,(-1,1)[i]*.17,0);s.lo[i].rotation_euler=(math.pi+math.radians(lerp(20,52-lo*24,min(1,o*3))),0,0)
            if tawa>.02:  # mata tertawa: kelopak bawah naik sampai membentuk lengkung ke atas
                s.lo[i].hide_render=False;s.lo[i].rotation_euler=(math.pi+math.radians(lerp(60,-40,tawa)),0,0);s.up[i].rotation_euler=(math.radians(lerp(-40,-24,tawa)),0,0);s.gl[i].hide_render=tawa>.45
def telapak(sx):
    """badan kaki dari tumit ke pangkal jari: penampang halus, alas rata, lengkung di sisi dalam"""
    from scipy.interpolate import PchipInterpolator as Pc
    Y=np.array((-.0720,-.0660,-.056,-.044,-.028,-.010,.010,.028,.042,.051,.0555));W=np.array((.022,.0335,.0385,.0375,.0325,.0285,.0268,.0262,.0225,.0140,.0030))
    T=np.array((.0160,.0200,.0240,.0290,.0375,.0480,.0580,.0610,.0520,.0360,.0220));B=np.array((.0060,.0025,.0010,.0008,.0010,.0012,.0008,.0005,.0020,.0075,.0170));X=np.array((-.001,0,.0015,.0015,.001,.0,-.0005,0,0,0,0))
    ys=np.linspace(Y[0],Y[-1],46);w,t,b,xc=[Pc(Y,q)(ys) for q in(W,T,B,X)];N=36;vs=[]
    for y,a,h,l,x0 in zip(ys,w,t,b,xc):
        for i in range(N):
            g=2*math.pi*i/N;c,d=math.cos(g),math.sin(g);m=l+(h-l)*.40
            z=m+(h-m)*abs(d)**1.05 if d>0 else m-(m-l)*abs(d)**.55
            vs.append(((x0+a*math.copysign(abs(c)**(.92 if d>0 else .75),c))*sx,y,z))
    n=len(ys);fs=[[j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i] for j in range(n-1) for i in range(N)]+[list(range(N))[::-1],[(n-1)*N+i for i in range(N)]]
    return ('m',vs,fs if sx>0 else [f[::-1] for f in fs])
def kuku(name,L,m,parent):
    """L: (ujung ruas, arah jari, arah punggung, jari-jari)"""
    P,F=ico();vs=[];fs=[]
    for t,d,n,q in L:
        d=V(d).normalized();n=V(n);n=(n-d*n.dot(d)).normalized();x=d.cross(n);n0=len(vs)*len(P);R=np.array((x,d,n)).T
        S=P.copy();k=np.sign(S[:,:2])*np.abs(S[:,:2])**.75;S[:,:2]=k;S[:,2]-=.35*(k[:,0]**2)  # kotak membulat, melengkung mengikuti jari
        vs.append((S*np.array((q*.66,q*.86,q*.20)))@R.T+np.array(t+n*q*.86+d*q*.02));fs+=[[i+n0 for i in f] for f in F]
    return mesh(name,np.vstack(vs),fs,m,parent)
def batik(uv=True,sc=1.,W=('#4a2412','#e8cf9c','#b9793c','#2a1710')):
    m=mat('batik','#4a2a1a',.8,Sheen_Weight=.25);t=NT(m)
    if uv: x=t.n('SeparateXYZ',{'Vector':t.n('TexCoord').outputs['UV']}).outputs;a,c=x[0],x[1]
    else: x=t.n('SeparateXYZ',{'Vector':t.obj()}).outputs;a,c=t.math('MULTIPLY',x[0],19*sc),t.math('MULTIPLY',x[2],19*sc)
    kn=t.n('Mapping',{'Vector':t.n('TexCoord').outputs['UV'],'Scale':(1/17.8,1/17.8,1)}).outputs[0] if uv else t.obj()
    f=lambda q:t.math('ABSOLUTE',t.math('SUBTRACT',t.math('FRACT',q),.5));ax,ay=f(a),f(c)
    d1=t.math('MULTIPLY',t.math('ADD',ax,ay),.7071);d2=t.math('MULTIPLY',t.math('SUBTRACT',ax,ay),.7071)
    sq=lambda q,k:t.math('POWER',t.math('ABSOLUTE',t.math('DIVIDE',q,k)),2.)
    e=t.math('SQRT',t.math('ADD',sq(t.math('SUBTRACT',d1,.355),.30),sq(d2,.165)))
    col=t.ramp(t.math('MULTIPLY',e,.5),[(0,W[0]),(.12,W[1]),(.40,W[2]),(.46,W[1]),(.50,W[3]),(1,W[3])],'CONSTANT')
    o=t.math('SQRT',t.math('ADD',sq(ax,1.),sq(ay,1.)));col=t.mix(t.ramp(o,[(0,1.),(.045,0.)],'CONSTANT'),col,lin('#d9a45c'))
    cx=t.math('SQRT',t.math('ADD',sq(t.math('SUBTRACT',ax,.5),1.),sq(ay,1.)));col=t.mix(t.ramp(cx,[(0,1.),(.05,0.)],'CONSTANT'),col,lin('#b9793c'))
    t.col(t.mix(t.math('MULTIPLY',t.noise(kn,20.),.25),col,lin('#5a3a22')))
    t.bump(t.noise(kn,14.,2.),.35,.015);return m
def setuv(o,f):
    me=o.data;u=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li,vi in zip(p.loop_indices,p.vertices): u.data[li].uv=f(p.index,vi)
