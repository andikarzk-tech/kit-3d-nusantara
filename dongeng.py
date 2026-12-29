"""Dunia Negeri Dongeng untuk Ibel & Abel. Tokoh berdiri di sekitar titik nol menghadap -y (kamera)."""
from kit import *
from latar_de import bahan,dunia,area
R=np.random.default_rng(12);PINTU={};KEP=[];KEP_L=[]
def cahaya(nm,h,k): return mat(nm,h,.5,Emission_Color=lin(h),Emission_Strength=k)
def matahari(d,e,h,ang=3):
    l=bpy.data.lights.new('sun','SUN');l.energy=e;l.color=lin(h)[:3];l.angle=math.radians(ang);o=link(bpy.data.objects.new('sun',l));o.rotation_euler=(-V(d)).to_track_quat('-Z','Y').to_euler();return o
def titik(p,e,h,r=.08):
    l=bpy.data.lights.new('p','POINT');l.energy=e;l.color=lin(h)[:3];l.shadow_soft_size=r;o=link(bpy.data.objects.new('p',l));o.location=p;return o
def langit(stops,k=1.,awan=None,bintang=0.):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;t=NT.__new__(NT);t.t=w.node_tree;t.b=None;bg=t.t.nodes['Background'];g=t.n('TexCoord').outputs['Generated'];x=t.n('SeparateXYZ',{'Vector':g}).outputs;c=t.ramp(x[2],stops)
    if awan: cl=t.noise(t.n('Mapping',{'Vector':g,'Scale':(2.2,2.2,7.)}).outputs[0],1.7,7.);f=t.math('MULTIPLY',t.ramp(cl,[(.50,0.),(.68,1.)],'EASE'),t.ramp(x[2],[(.0,.2),(.12,1.),(.7,1.),(.9,0.)]));c=t.mix(t.math('MULTIPLY',f,.8),c,lin(awan))
    if bintang: d=t.n('TexVoronoi',{'Vector':g,'Scale':70.}).outputs[0];c=t.mix(t.math('MULTIPLY',t.ramp(d,[(0,1.),(.045,1.),(.075,0.)]),t.ramp(x[2],[(.05,0.),(.3,1.)])),c,lin('#fff3cf'),'ADD')
    t.set(bg.inputs[0],c);bg.inputs[1].default_value=k
def putar(nm,pr,m,N=48,lk=(0,0,0),ind=None,gel=None):
    """bentuk bubut dari profil (jari-jari, tinggi)"""
    vs=[];
    for r,h in pr:
        for i in range(N): a=2*math.pi*i/N;q=r*(1+(gel(a,h) if gel else 0));vs.append((lk[0]+q*math.cos(a),lk[1]+q*math.sin(a),lk[2]+h))
    return mesh(nm,vs,[[j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i] for j in range(len(pr)-1) for i in range(N)],m,ind)
jalan=lambda y:.30*np.sin(y*.62)*np.clip(y/2,0,1)
def tanah(hg,h1,h2,j1,j2,rumput,n=70000,tinggi=1.,lebar=.55,batas=(-6,6,-2.2,9)):
    x0,x1,y0,y1=batas;n1=200;X,Y=np.meshgrid(np.linspace(x0-3,x1+3,n1),np.linspace(y0-1.5,y1+3,n1));Z=hg(X,Y);G=lambda x,y:np.clip((np.abs(x-jalan(y))-lebar+.09*np.sin(y*5+x*3))/.16,0,1)
    m=mat('tanah',h1,.95);t=NT(m);o=t.obj();nn=t.noise(o,3.,6.);at=t.n('Attribute',attribute_name='rumput').outputs['Fac'];t.col(t.mix(at,t.ramp(nn,[(.3,j1),(.7,j2)]),t.ramp(nn,[(.3,h1),(.7,h2)])));t.bump(t.noise(o,34.,5.),.5,.02)
    g=mesh('tanah',np.stack([X.ravel(),Y.ravel(),Z.ravel()],1),[[j*n1+i,j*n1+i+1,(j+1)*n1+i+1,(j+1)*n1+i] for j in range(n1-1) for i in range(n1-1)],m);a=g.data.attributes.new('rumput','FLOAT','POINT');a.data.foreach_set('value',G(X,Y).ravel().astype('f'))
    x=R.uniform(x0,x1,n);y=y0+R.random(n)**1.35*(y1-y0);k=R.random(n)<G(x,y);x,y=x[k],y[k];n=len(x);h=(.05+.07*R.random(n))*(1+.45*np.sin(x*4)*np.cos(y*3))*tinggi*np.clip(.45+np.hypot(x,y)*.6,.45,1);an=R.random(n)*6.28
    b=np.stack([x,y,hg(x,y)-.005],1);d=np.stack([np.cos(an),np.sin(an),0*an],1)*(h*.65)[:,None];P=np.stack([b+d*(u*u)+np.array((0,0,1))*(h*u*(1-.25*u))[:,None] for u in(0,.35,.7,1)],1);gm=mat('helai',rumput[1],.6);t=NT(gm);hi=t.n('HairInfo') if hasattr(bpy.types,'ShaderNodeHairInfo') else None
    if hi: t.col(t.ramp(hi.outputs['Intercept'],[(0,rumput[0]),(1,rumput[1])]))
    strands('rumput',P,np.array([.0042,.0038,.0028,.0007])[None]*np.ones((n,1)),gm);return g
def daun(C,m,n,u=.085,rapat=.92):
    """gumpalan daun: C=[(pusat, jari-jari)]"""
    vs=[];fs=[]
    for c,r in C:
        k=int(n*(np.mean(r)**2));d=R.normal(size=(k,3));d/=np.linalg.norm(d,axis=1,keepdims=True);p=np.array(c)+d*np.array(r)*(rapat+.16*R.random((k,1)));e=R.normal(size=(k,3))*.55+d*.7+np.array((0,0,-.35));e/=np.linalg.norm(e,axis=1,keepdims=True);s=np.cross(e,d+R.normal(size=(k,3))*.4);s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9;l=(u*(.7+.6*R.random(k)))[:,None];q=np.stack([p,p+e*l*.5+s*l*.32,p+e*l,p+e*l*.5-s*l*.32],1);b=len(vs)*1;vs.append(q.reshape(-1,3));o=sum(len(v) for v in vs[:-1]);fs+=[[o+4*i,o+4*i+1,o+4*i+2,o+4*i+3] for i in range(k)]
        P,F=ico();o=sum(len(v) for v in vs);vs.append(P*np.array(r)*.93+np.array(c));fs+=[[i+o for i in f] for f in F]
    return mesh('daun',np.vstack(vs),fs,m)
def pohon_pintu(x,y,z,s=1.,kulit=('#5b3c26','#96683f'),h=('#4c7a2a','#9dbb47'),pintu='#d9743a',sinar='#ffd27a',k=6.,akar=7,tajuk=None):
    """pohon tua dengan pintu kecil bercahaya: ciri khas serial"""
    m=mat('kulit',kulit[0],.85);t=NT(m);o=t.obj();n=t.noise(t.n('Mapping',{'Vector':o,'Scale':(7,7,1.6)}).outputs[0],1.6,6.);t.col(t.ramp(n,[(.35,kulit[0]),(.68,kulit[1])]));t.bump(n,.9,.05)
    pr=[('c',(0,0,0),(0,0,.9),.52,.40),('c',(0,0,.9),(.05,0,2.2),.40,.33),('c',(.04,0,1.9),(-.75,.1,3.0),.24,.13),('c',(.04,0,1.9),(.85,.05,2.9),.24,.13),('c',(.04,0,2.1),(.1,.1,3.3),.28,.15)]
    for i in range(akar):
        a=i/akar*2*math.pi+.45
        if abs(math.atan2(math.sin(a+math.pi/2),math.cos(a+math.pi/2)))<.42: a+=.45
        d=V((math.cos(a),math.sin(a),0));pr+=[('c',d*.30+V((0,0,.50)),d*.62+V((0,0,.14)),.20,.13),('c',d*.62+V((0,0,.14)),d*1.05+V((.08*math.sin(i*3),.0,-.03)),.13,.05)]
    I=empty('pohon',None,(x,y,z));I.scale=(s,)*3;blob('batang',pr,.028,7,m,I,1)
    # pintu lengkung, kusen, cahaya
    A=[(.215*math.cos(a),.44+.215*math.sin(a)) for a in np.linspace(0,math.pi,17)];kon=[(.215,.02)]+A+[(-.215,.02)];Y=-.535
    p=mat('pintu',pintu,.55);t=NT(p);xx=t.n('SeparateXYZ',{'Vector':t.obj()}).outputs[0];t.col(t.mix(t.ramp(t.math('FRACT',t.math('MULTIPLY',xx,11.)),[(0,1.),(.07,0.),(1,0.)]),lin(pintu),lin('#5a2a14')))
    c=cahaya('sinar',sinar,k);n=len(kon);o=mesh('cahaya',[(a*1.20,Y+.03,b*1.05+.0) for a,b in kon],[list(range(n))],c,I,False)
    o=mesh('pintu',[(a*.90-.0,Y-.015-.0,b*.955) for a,b in kon],[list(range(n))],p,I,False);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.05
    ks=wood_('kusen','#4a2c18','#7a4c2a');settube(tube('kusen',ks,n,I,4),[(a*1.24,Y-.02,b*1.07) for a,b in kon],[.034]*n);P,F=ico();em=mat('gagang','#e8b84a',.25,Metallic=1.);mesh('gagang',P*.026+np.array((.12,Y-.085,.30)),F,em,I)
    putar('jendela',[(.0,0),(.062,0),(.062,.02)],c,24,(0,0,0),I).matrix_local=M.Translation((0,Y-.045,.47))@Euler((math.pi/2,0,0)).to_matrix().to_4x4()
    lp=titik((x,y-.95*s,z+.35*s),k*2.2*s*s,sinar,.15);E=empty('engsel',I,(-.195,Y-.015,0))
    for q in I.children:
        if q.name.split('.')[0] in('pintu','gagang','jendela'): q.parent=E;q.matrix_parent_inverse=M.Translation((.195,-(Y-.015),0))
    PINTU.update(engsel=E,lampu=lp,daya=lp.data.energy,sinar=c.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],k=k,pohon=I)
    dm=mat('daunp',h[0],.55);t=NT(dm);t.col(t.ramp(t.noise(t.obj(),2.6,4.),[(.3,h[0]),(.7,h[1])]));T=tajuk or [((-.85,.1,3.2),(.80,.75,.55)),((.95,.05,3.15),(.80,.75,.55)),((.05,.1,3.75),(1.05,.9,.70)),((-.35,-.45,3.35),(.65,.5,.42)),((.45,-.45,3.40),(.65,.5,.42))];daun([((x+a*s,y+b*s,z+c*s),tuple(q*s for q in r)) for (a,b,c),r in T],dm,4200/s,.12*s);return I
def wood_(n,a,b): m=mat(n,a,.75);t=NT(m);q=t.noise(t.n('Mapping',{'Vector':t.obj(),'Scale':(5,5,26)}).outputs[0],2.,5.);t.col(t.ramp(q,[(.3,a),(.7,b)]));t.bump(q,.5,.015);return m
def jamur(x,y,z,h,r,w,k=.0,titikp='#fff4dc',miring=0.):
    I=empty('jamur',None,(x,y,z));I.rotation_euler=(0,miring,0);st=mat('tangkai','#f3e3c8',.7,Subsurface_Weight=.2,Subsurface_Scale=.05);putar('tangkai',[(r*.34,-.03),(r*.30,h*.10),(r*.21,h*.4),(r*.19,h*.8),(r*.24,h+.02)],st,32,(0,0,0),I)
    c=mat('topi',w,.45,Subsurface_Weight=.15,Subsurface_Scale=.05,Emission_Color=lin(w),Emission_Strength=k);H=r*.78;T=[(r*math.sin(a),h+H*math.cos(a)) for a in np.linspace(.02,math.pi/2,16)]+[(r*1.02,h-.03*r),(r*.97,h-.07*r)];putar('topi',T,c,56,(0,0,0),I)
    b=mat('bilah','#ffe9c9',.8,Emission_Color=lin(w),Emission_Strength=k*2.5);putar('bilah',[(r*.97,h-.07*r),(r*.6,h+.02*r),(r*.2,h+.05*r)],b,72,(0,0,0),I,lambda a,q:.012*math.sin(a*36))
    P,F=ico();tp=mat('bintik',titikp,.6,Emission_Color=lin(titikp),Emission_Strength=k*1.2);vs=[];fs=[]
    for i in range(15):
        a=i*2.399;e=.16+1.15*math.sqrt(i/15);n=V((math.sin(e)*math.cos(a),math.sin(e)*math.sin(a),math.cos(e)));q=np.array(V((0,0,1)).rotation_difference(n).to_matrix());u=r*(.13-.045*(i%3)/2);vs.append((P*np.array((u,u,u*.28)))@q.T+np.array((r*n.x,r*n.y,h+H*n.z)));fs+=[[j+i*len(P) for j in f] for f in F]
    mesh('bintik',np.vstack(vs),fs,tp,I)
    if k: titik((x,y-.25*r,z+h-.10),k*9*r,w,.1)
def bunga(L,hg,W,s=1.):
    P,F=ico();ms=[mat('kelopak%d'%i,c,.6) for i,c in enumerate(W)];ti=mat('putik','#ffd24a',.6);tk=mat('tgk','#4f7d33',.7)
    for i,(x,y) in enumerate(L):
        z=float(hg(np.array(x),np.array(y)));h=(.13+.07*R.random())*s;u=.027*s;q=np.vstack([P*np.array((u*.8,u*.8,u*.35))+np.array((x+u*1.05*math.cos(j*1.257+.3),y-.006,z+h+u*1.05*math.sin(j*1.257+.3))) for j in range(5)]);mesh('bunga',q,[[v+j*len(P) for v in f] for j in range(5) for f in F],ms[i%len(ms)]);mesh('putik',P*u*.55+np.array((x,y-.016*s,z+h)),F,ti);settube(tube('tgk',tk,3),[(x,y,z),(x+.004,y,z+h*.5),(x,y,z+h)],[.0045*s]*3)
def awan(C,m,nm='awan',vx=.06): return blob(nm,[('s',c,r) for c,r in C],vx,5,m,None,1)
def gumpalan(x,y,z,s,seed):
    r=np.random.default_rng(seed);return [((x+s*a,y+s*.3*r.uniform(-1,1),z+s*(.10+.10*r.random())*(1-abs(a))),(s*(.30+.16*(1-abs(a))),s*.32,s*(.17+.20*(1-abs(a))*r.uniform(.6,1)))) for a in np.linspace(-1,1,7)]
def kunang(n,k,h,bt):
    P,F=ico();a=np.stack([R.uniform(*bt[0],n),R.uniform(*bt[1],n),R.uniform(*bt[2],n)],1);u=R.uniform(.006,.014,n);mesh('kunang',np.vstack([P*q+c for q,c in zip(u,a)]),[[v+i*len(P) for v in f] for i in range(n) for f in F],cahaya('kunang',h,k))
def di_jalan(n,x0,x1,y0,y1,mn=.75):
    L=[]
    while len(L)<n:
        x,y=R.uniform(x0,x1),R.uniform(y0,y1)
        if abs(x-jalan(y))>mn: L.append((x,y))
    return L
def bukit(L):
    for i,(y,h,c,f,p) in enumerate(L):
        xs=np.linspace(-60,60,240);z=h*(.5+.32*np.sin(xs*f+p)+.18*np.sin(xs*f*2.7+p*2)+.04*np.sin(xs*f*9));n=len(xs);mesh('bukit',[(a,y,-3) for a in xs]+[(a,y+3,b) for a,b in zip(xs,z)],[[j,j+1,n+j+1,n+j] for j in range(n-1)],mat('bukit%d'%i,c,1.,Emission_Color=lin(c),Emission_Strength=.45))
# ================= 1. Hutan Jamur Bercahaya =================
def hutan(px=1.22,py=3.7,s=1.):
    langit([(0,'#3f7f94'),(.12,'#2f5f8a'),(.35,'#2a3a74'),(1,'#171b46')],.55,None,1.);hg=lambda x,y:.05*np.sin(x*1.1+1)*np.cos(y*.8)*np.clip((np.abs(x-jalan(y))-.5)/1.2,0,1)+np.clip(np.abs(x)-2.6,0,6)*.10
    tanah(hg,'#1f4a3c','#3b7150','#5a5470','#8a7f9c',('#1d4a3a','#5fae72'))
    pohon_pintu(px,py,.10 if px==1.22 else 0.,s,('#4a3550','#86608a'),('#256a62','#62b79a'),'#e0673a','#ffc765',9.)
    for a in((-1.30,1.75,1.15,.50,'#ff5f8f',.9,.04),(-1.9,3.4,2.15,.80,'#3fc6c4',.9,-.05),(2.35,2.9,1.5,.55,'#ffa13d',.8,-.05),(2.8,4.6,2.6,.95,'#9a6bff',.8,.03),(-.98,.72,.34,.17,'#ffa13d',.9,.08),(-1.16,.86,.20,.11,'#ffa13d',.9,-.1),(1.02,.95,.42,.20,'#3fc6c4',1.,-.06),(1.22,.80,.24,.13,'#3fc6c4',1.,.1),(-3.2,5.4,3.,1.1,'#ff5f8f',.5,.02)):
        x,y,h,r,w,k,mi=a
        if px!=1.22 and x in(1.02,1.22): continue
        jamur(x,y,float(hg(np.array(x),np.array(y))),h,r,w,k,miring=mi)
    g=[mat('siluet%d'%i,c,1.,Emission_Color=lin(c),Emission_Strength=.35) for i,c in enumerate(('#2d5b78','#3d7690'))]
    for i in range(26): y=7+(i%2)*3.;x=-8+i*.64+.2*math.sin(i*5);o=tube('btg',g[i%2],5);w=.16+.10*abs(math.sin(i*2.3));settube(o,[(x,y,-.3),(x+.1*math.sin(i),y,1.5),(x+.25*math.sin(i),y,3.5),(x+.3*math.sin(i*2),y,6),(x+.4*math.sin(i),y,9)],[w*1.5,w,w*.9,w*.8,w*.7])
    bunga(di_jalan(26,-2,2,-.3,3.),hg,('#8fe3ff','#ffd0f0','#c9b4ff'));kunang(70,14.,'#ffe58a',((-2,2),(-.4,5),(.2,2.9)))
    matahari((-.5,-.6,.8),.9,'#9fc4ff',12);area((-1.6,-2.4,2.6),62,1.6,'#e9e4ff');area((1.9,-1.5,1.4),26,1.4,'#ffcf9a');area((.3,1.6,2.4),44,.9,'#8fe0ff')
# ================= 2. Negeri Awan =================
def negeri_awan():
    langit([(0,'#ffd3d9'),(.10,'#ffbccd'),(.28,'#9cc4f2'),(.6,'#5fa2e6'),(1,'#3f82d2')],.72,'#ffffff');hg=lambda x,y:.04*np.sin(x*1.2+1)*np.cos(y*.8)-np.clip(np.hypot(x*.95,(y-1.4)*.62)-2.35,0,9)*1.5
    tanah(hg,'#7fbf6a','#a9d884','#dcb98f','#efd3ab',('#5fae5c','#c4e88c'),60000,.85,.5,(-2.8,2.8,-2.,4.4))
    pohon_pintu(-1.15,2.9,-.02,.78,('#a8745a','#e0ad86'),('#e56f9e','#ffb9d0'),'#4f8fd8','#fff0a8',5.)
    am=mat('awan','#ffffff',.95,Subsurface_Weight=.35,Subsurface_Scale=.3,Emission_Color=lin('#ffe9f0'),Emission_Strength=.05);C=[]
    for i,(x,y,z,s) in enumerate(((-2.4,3.4,-.35,1.3),(2.5,3.0,-.40,1.3),(0,5.6,-.55,2.),(-3.8,6.5,.2,1.7),(4.2,7.2,.5,1.9),(-1.9,-.3,-.28,.62),(1.95,-.2,-.30,.62))): awan(gumpalan(x,y,z,s,i),am,'awan',.05*max(1,s))
    for i,(x,y,z,s) in enumerate(((-4.5,16,6.6,2.4),(5.,18,8.3,2.6),(1.,24,10.8,2.6),(-7,20,2.2,3.4),(7,22,2.0,3.6),(0,20,-.2,4.6))): awan(gumpalan(x,y,z,s,i+20),am,'awan',.16)
    # kastil di pulau terapung
    kx,ky,kz=2.0,11.5,3.0;bt=mat('dinding','#f6dcc8',.8);at=mat('atap','#e8618c',.6);a2=mat('atap2','#5f8fe0',.6);jd=cahaya('jendela','#ffd98a',2.);ru=mat('rumputp','#9ad07a',.9);tb=mat('tebing','#b98a78',.95);NT(tb).bump(NT(tb).noise(NT(tb).obj(),3.,5.),1.,.2)
    putar('tebing',[(2.15,0),(1.9,-.45),(1.3,-1.1),(.75,-1.7),(.2,-2.3),(0,-2.5)],tb,40,(kx,ky,kz),None,lambda a,h:.10*math.sin(a*5+h*2)+.06*math.sin(a*11));putar('atasp',[(0,.10),(1.6,.08),(2.12,.02),(2.2,-.08),(2.1,-.16)],ru,40,(kx,ky,kz),None,lambda a,h:.10*math.sin(a*5+h*2)+.06*math.sin(a*11));kz+=.05
    for x,y,r,h,q,m in((0,0,.62,1.7,1.25,at),(-.85,-.2,.36,1.35,.95,a2),(.88,-.15,.36,1.15,.95,a2),(-.42,-.6,.24,.85,.70,at),(.45,-.62,.24,.85,.70,at),(.28,.3,.30,2.6,1.05,a2)):
        putar('menara',[(r,0),(r*.96,h),(r*1.10,h+.02),(r*1.10,h+.14),(r*.9,h+.14)],bt,36,(kx+x,ky+y,kz));putar('atap',[(r*1.28,h+.10),(r*.8,h+.10+q*.36),(r*.32,h+.10+q*.74),(.0,h+.10+q)],m,36,(kx+x,ky+y,kz));P,F=ico();mesh('puncak',P*.05+np.array((kx+x,ky+y,kz+h+.12+q)),F,jd)
        for zz in np.arange(.45,h-.1,.55): mesh('jd',P*np.array((r*.17,.03,r*.30))+np.array((kx+x,ky+y-r*.985,kz+zz)),F,jd)
    mesh('gerbang',ico()[0]*np.array((.17,.04,.32))+np.array((kx,ky-.63,kz+.18)),ico()[1],mat('gerbang','#8a5a3c',.7))
    # pelangi
    W=('#f2726f','#f9a45c','#fbe07a','#8fd694','#79b8f2','#b493e6');N=80
    for i,c in enumerate(W): vs=[((r)*math.cos(a)-1.2,15.,(r)*math.sin(a)-.6) for a in np.linspace(.0,math.pi,N) for r in(6.6-i*.26,6.6-(i+1)*.26)];mesh('pelangi',vs,[[2*j,2*j+1,2*j+3,2*j+2] for j in range(N-1)],mat('pl%d'%i,c,1.,Emission_Color=lin(c),Emission_Strength=.40,Alpha=.80))
    bunga(di_jalan(34,-1.9,1.9,-.6,3.2,.62),hg,('#ff8fb8','#fff6ea','#ffc45c','#a88cf0'));matahari((-.6,-.7,.75),2.6,'#fff0d8',4);matahari((.7,.7,.5),1.3,'#ffd6e4',8);area((0,-2.6,1.3),12,1.8,'#fff0ea')
# ================= 3. Nusantara Ajaib =================
def nusantara():
    langit([(0,'#ffe0b0'),(.10,'#ffd2a0'),(.25,'#c9dfe0'),(.6,'#6fb4d8'),(1,'#4a8fc8')],.95,'#fff4e2');hg=lambda x,y:.05*np.sin(x*.9+1)*np.cos(y*.7)*np.clip((np.abs(x-jalan(y))-.45)/1.5,0,1)+np.clip(np.abs(x)-3.,0,6)*.05
    tanah(hg,'#4a7028','#7f9a3c','#a07a4c','#d3aa76',('#3f661f','#a3bf48'),75000)
    pohon_pintu(-1.28,3.6,0,.95,('#5a4330','#94765a'),('#3f7030','#93b248'),'#2f8a86','#ffd27a',6.,9)
    kl=mat('akarg','#8a6e50',.9)  # akar gantung beringin
    for i in range(26): x=-1.28+R.uniform(-1.5,1.5);y=3.2+R.uniform(-.5,.6);z=2.75+R.uniform(-.1,.4);l=R.uniform(.5,1.5);settube(tube('ag',kl,4,None,2),[(x,y,z),(x+.02,y,z-l*.4),(x-.02,y,z-l*.8),(x,y,z-l)],[.012,.010,.008,.004])
    # gapura candi terbelah
    sm_=mat('batuc','#8d8378',.92);t=NT(sm_);o=t.obj();q=t.noise(o,5.,6.);c=t.ramp(q,[(.3,'#6d645c'),(.7,'#b0a496')]);zz=t.n('SeparateXYZ',{'Vector':t.n('TexCoord').outputs['Normal']}).outputs[2];t.col(t.mix(t.math('MULTIPLY',t.ramp(t.math('ADD',zz,t.math('MULTIPLY',q,.6)),[(.5,0.),(1.,1.)]),.8),c,lin('#6f8a3c')));t.bump(t.noise(o,22.,4.),.6,.02)
    gx,gy=float(jalan(4.6))+.55,4.9;B=[]
    for sx in(-1,1):
        z=0
        for i,(w,h,d) in enumerate(((.92,.22,.80),(.80,.16,.70),(.62,.80,.55),(.74,.10,.64),(.84,.12,.72),(.60,.34,.52),(.70,.10,.60),(.44,.30,.42),(.52,.08,.48),(.30,.26,.32),(.36,.07,.36),(.17,.22,.20),(.08,.16,.10))): B.append(((gx+sx*(.52+w/2),gy,z+h/2),(w,d,h)));z+=h
        for e in(-1,1): B.append(((gx+sx*(.52+.31+e*.16),gy-.29,.80),(.05,.05,.55)))
        B.append(((gx+sx*(.52+.31),gy-.29,1.10),(.40,.05,.05)))
    boxes('gapura',B,sm_,None,.016);boxes('tangga',[((gx,gy-.3-i*.22,.10-i*.045),(1.15,.24,.10)) for i in range(2)],sm_,None,.012);titik((gx,gy+.4,1.1),30,'#ffcf7a',.3)
    # sawah berteras & gunung
    for i in range(9): z=.12+i*.30;y=8.5+i*1.15;xs=np.linspace(-14,14,90);e=y+.8*np.sin(xs*.35+i*.7)+.3*np.sin(xs*.9+i);n=len(xs);c=('#a9c94e','#c3dc62')[i%2];mesh('teras',[(a,b,z) for a,b in zip(xs,e)]+[(a,b+2.6,z) for a,b in zip(xs,e)],[[j,j+1,n+j+1,n+j] for j in range(n-1)],mat('tr%d'%i,c,.9));mesh('tepi',[(a,b,z-.42) for a,b in zip(xs,e)]+[(a,b,z) for a,b in zip(xs,e)],[[j,j+1,n+j+1,n+j] for j in range(n-1)],mat('tp%d'%i,('#5f8a34','#86ad3e')[i%2],.95))
    bukit([(60,9,'#8fb4a8',.07,1.)]);gm=mat('gunung','#5f879f',1.,Emission_Color=lin('#6f97ad'),Emission_Strength=.28);putar('gunung',[(26,-2),(17,4),(10,10),(5,16),(2.4,20),(1.8,20.4),(0,19.6)],gm,80,(6,80,0),None,lambda a,h:.05*math.sin(a*9)+.03*math.sin(a*17+h))
    awan(gumpalan(5,70,21,6.,5),mat('asap','#fff6ea',1.,Emission_Color=lin('#fff0de'),Emission_Strength=.4),'asap',.5)
    import world;tr=wood_('btgk','#6b5644','#a08a70');lf=(mat('dk','#4f8a2c',.5),mat('tdk','#9aa04a',.6));NT(lf[0]).col(NT(lf[0]).ramp(NT(lf[0]).noise(NT(lf[0]).obj(),2.5),[(.3,'#3f7424'),(.7,'#93ab3f')]))
    for q in((2.75,6.6,3.6,-.5,1),(-.5,8.2,4.6,.5,2),(3.9,8.4,4.6,-.4,3)): world.palm(*q,tr,lf)
    # lentera terbang & bunga raksasa
    le=cahaya('lentera','#ffb14a',3.2);kr=mat('rangka','#8c3b26',.6)
    for x,y,z,s in((-.95,1.7,2.05,.15),(1.05,2.2,2.35,.17),(1.55,1.3,1.55,.13),(.15,3.4,2.75,.17),(2.1,4.4,3.1,.2),(-2.3,2.6,2.4,.17),(.75,6,3.4,.2)): putar('len',[(s*.45,-s),(s*.85,-s*.55),(s,0),(s*.85,s*.55),(s*.45,s)],le,20,(x,y,z));[putar('rk',[(s*.5,a*s-.012),(s*.52,a*s),(s*.5,a*s+.012),(0,a*s+.012)],kr,20,(x,y,z)) for a in(-1,1)];settube(tube('tl',kr,3,None,2),[(x,y,z-s),(x+.01,y,z-s*1.5),(x,y,z-s*2.1)],[.008,.016,.004]);titik((x,y-.05,z-s*1.4),1.6,'#ffb14a',.08)
    P,F=ico();bw=mat('raksasa','#e2493c',.6);NT(bw).col(NT(bw).ramp(NT(bw).n('TexVoronoi',{'Vector':NT(bw).obj(),'Scale':16.}).outputs[0],[(0,'#ffe0c0'),(.22,'#ffd0a8'),(.30,'#e2493c'),(1,'#cf3a35')]));pt=mat('tengah','#8f2a24',.8)
    for x,y,s in((1.18,.75,.21),(-1.25,1.05,.18)):
        z=float(hg(np.array(x),np.array(y)));mesh('rk',np.vstack([(P*np.array((s*.55,s*.42,s*.10)))@np.array(Euler((0,-.32,j*1.257)).to_matrix()).T+np.array((x+s*.72*math.cos(j*1.257),y+s*.72*math.sin(j*1.257),z+s*.24)) for j in range(5)]),[[v+j*len(P) for v in f] for j in range(5) for f in F],bw);putar('cw',[(s*.30,.0),(s*.42,s*.25),(s*.36,s*.42),(s*.26,s*.40),(s*.2,s*.2),(0,s*.15)],pt,32,(x,y,z+.02))
    bunga(di_jalan(36,-2.2,2.2,-.4,4.2,.70),hg,('#fff6e8','#ffcf3f','#f08a5a','#f3a6c0'));kunang(26,7.,'#fff0b0',((-1.8,1.8),(0,4),(.4,2.6)))
    matahari((-.62,-.55,.62),3.4,'#ffdca6',3);matahari((.75,.75,.45),2.0,'#ffc98a',5);area((0,-2.6,1.3),14,1.8,'#ffe6cc')
# ================= halaman rumah (awal cerita) =================
def halaman(px=.75,py=2.6,s=.9,k=6.):
    import world
    langit([(0,'#ffc48a'),(.10,'#ffb98e'),(.28,'#d9b3c6'),(.6,'#7f9fd0'),(1,'#5577b5')],.8,'#ffe6cf');hg=lambda x,y:.04*np.sin(x*.9+1)*np.cos(y*.7)*np.clip((np.abs(x-jalan(y))-.45)/1.5,0,1)
    tanah(hg,'#4a7028','#7f9a3c','#a07a4c','#d3aa76',('#3f661f','#a3bf48'),70000);pohon_pintu(px,py,0,s,('#5a4330','#94765a'),('#3f7030','#93b248'),'#d9743a','#ffd27a',k)
    world.house(-2.5,6.2);tr=wood_('btgk','#6b5644','#a08a70');lf=(mat('dk','#4f8a2c',.5),mat('tdk','#9aa04a',.6));[world.palm(*q,tr,lf) for q in((2.9,7.6,3.8,-.5,1),(-4.4,8.5,4.4,.6,2),(3.6,10.5,4.8,-.4,3))]
    bm=wood_('pagar','#b89a4e','#d8c077')
    for i in range(24): x=-5+i*.42;settube(tube('pg',bm,3),[(x,9.2,-.05),(x,9.2,.4),(x,9.2,.8)],[.03]*3)
    for z in(.3,.62): settube(tube('pg',bm,3),[(-5.2,9.15,z),(0,9.15,z),(5.2,9.15,z)],[.022]*3)
    bukit([(40,7,'#b79aa8',.07,1.),(28,3.6,'#86965f',.11,3.)]);bunga(di_jalan(34,-2.2,2.2,-.4,4.,.70),hg,('#fff6e8','#ffcf3f','#f08a5a','#f3a6c0'))
    matahari((-.75,-.45,.42),3.0,'#ffb877',4);matahari((.75,.75,.45),1.6,'#ffc0a0',6);area((0,-2.6,1.3),20,1.8,'#ffe6cc')
def kunci(p,s=1.,rot=0.,k=1.2):
    m=mat('emask','#ffc83d',.25,Metallic=.6,Emission_Color=lin('#ffb52e'),Emission_Strength=k);I=empty('kunci',None,p);I.rotation_euler=(0,rot,0);I.scale=(s,)*3
    settube(tube('kn',m,17,I,4),[(.034*math.cos(a),0,.034*math.sin(a)+.075) for a in np.linspace(0,2*math.pi,17)],[.0085]*17);settube(tube('kn',m,3,I,4),[(0,0,.042),(0,0,-.02),(0,0,-.085)],[.0085]*3)
    for z in(-.078,-.052): settube(tube('kn',m,3,I,3),[(0,0,z),(.018,0,z),(.032,0,z)],[.0075]*3)
    return I
def keping(L,s=.035):
    """tujuh keping kunci bercahaya"""
    m=mat('keping','#ffd45a',.2,Metallic=.3,Emission_Color=lin('#ffbe3b'),Emission_Strength=2.6)
    for i,p in enumerate(L):
        n=5;a=np.linspace(0,2*np.pi,n,endpoint=False)+i;q=[(s*(1.25 if j%2 else .75)*math.cos(b),0,s*(1.35 if j%2 else .8)*math.sin(b)) for j,b in enumerate(a)];o=mesh('kp',q,[list(range(n))],m,None,False);KEP.append(o);o.location=p;o.rotation_euler=(.3*math.sin(i*2),i*.9,.5*math.cos(i));w=o.modifiers.new('s','SOLIDIFY');w.thickness=.016;w.offset=0;b=o.modifiers.new('b','BEVEL');b.width=.004;KEP_L.append(titik((p[0],p[1]-.06,p[2]),.7,'#ffc65a',.05))
def kikan(p,s=1.,terang=.5,yaw=0.,sedih=1.):
    """Kikan si kunang-kunang kecil; terang 0..3"""
    I=empty('kikan',None,p);I.scale=(s,)*3;I.rotation_euler=(.12,0,yaw);P,F=ico();bd=mat('kkbadan','#5b3f7a',.55);kp=mat('kkkepala','#8a63b0',.5);pt=mat('kkputih','#ffffff',.2);hi=mat('kkhitam','#120a14',.2);ek=mat('kkekor','#ffe27a',.4,Emission_Color=lin('#ffd84f'),Emission_Strength=terang*2);sy=mat('kksayap','#cfe9ff',.2,Alpha=.55,Emission_Color=lin('#a8d4ff'),Emission_Strength=.25);pp=mat('kkpipi','#ff8fb0',.7)
    blob('kb',[('s',(0,.01,-.01),(.050,.046,.058))],.006,3,bd,I,1);mesh('ke',P*np.array((.052,.050,.060))+np.array((0,.045,-.075)),F,ek,I);blob('kk',[('s',(0,-.01,.085),(.078,.070,.068))],.007,4,kp,I,1)
    for sx in(-1,1):
        mesh('km',P*np.array((.027,.014,.032))+np.array((sx*.033,-.068,.092)),F,pt,I);mesh('kh',P*np.array((.016,.008,.020))+np.array((sx*.031,-.080,.088)),F,hi,I);mesh('kc',P*np.array((.005,.003,.006))+np.array((sx*.031-.005,-.088,.097)),F,pt,I);mesh('kq',P*np.array((.012,.005,.008))+np.array((sx*.057,-.058,.066)),F,pp,I)
        settube(tube('ks',hi,4,I,3),[(sx*.025,-.03,.145),(sx*.036,-.04,.175),(sx*.052,-.05,.190),(sx*.062,-.055,.182)],[.004,.0035,.0035,.008]);settube(tube('kal',hi,3,I,2),[(sx*.018,-.080,.131+.008*sedih),(sx*.034,-.076,.133),(sx*.050,-.068,.130-.008*sedih)],[.0035]*3)
        a=np.linspace(0,2*np.pi,20,endpoint=False);w=mesh('sy',[(sx*(.060+.055*math.cos(b)),.040,.035+.030*math.sin(b)+.028*math.cos(b)) for b in a],[list(range(20))],sy,I,False)
    settube(tube('kmu',hi,5,I,2),[(x,-.079,.060-sedih*(x/.016)**2*.007) for x in(-.016,-.008,0,.008,.016)],[.0026]*5);I['lampu']=titik((p[0],p[1]-.02,p[2]-.12*s),terang*1.6,'#ffd84f',.06).name;return I
DUNIA={'0':halaman,'1':hutan,'2':negeri_awan,'3':nusantara}
