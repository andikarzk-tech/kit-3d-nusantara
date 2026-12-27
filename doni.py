"""Doni (Deutscheasy): pemuda Indonesia, rambut jabrik, brewok tipis, kaos kuning mustard, celana pendek abu, sandal jepit."""
import boy
from kit import *
from boy import Boy,di_telinga
KULIT='#c78c64'
def kulit(nama='skinD'):
    m=mat(nama,KULIT,.48,Subsurface_Weight=.22,Subsurface_Scale=.03,Specular_IOR_Level=.4);m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.35,.18)
    t=NT(m);t.bump(t.noise(t.obj(),60.),.06,.004);return m
def kulit_kepala():
    m=kulit('kepalaD');t=NT(m);o=t.obj();c=lin(KULIT)
    for p,r,k in(((.112,-.15,-.050),.078,.42),((-.112,-.15,-.050),.078,.42),((0,-.215,-.02),.045,.32),((.2,0,-.01),.06,.35),((-.2,0,-.01),.06,.35)):
        d=t.n('VectorMath',operation='DISTANCE');t.set(d.inputs[0],o);d.inputs[1].default_value=p;f=t.math('MULTIPLY',t.ramp(t.math('DIVIDE',d.outputs['Value'],r),[(0,1.),(1,0.)],'EASE'),k);c=t.mix(f,c,lin('#d0583f'))
    # bayangan brewok di rahang
    x=t.n('SeparateXYZ',{'Vector':o}).outputs;z=t.ramp(t.math('ADD',t.math('MULTIPLY',x[2],5.),t.math('ADD',t.math('MULTIPLY',t.math('ABSOLUTE',x[0]),-1.1),.80)),[(0,1.),(.18,1.),(.42,0.),(1,0.)],'EASE');y=t.ramp(t.math('ADD',t.math('MULTIPLY',x[1],4.),.5),[(0,1.),(.55,1.),(.85,0.),(1,0.)],'EASE')
    t.col(t.mix(t.math('MULTIPLY',t.math('MULTIPLY',z,y),.24*min(1.5,KB)),c,lin('#4a2c20')));return m
class Doni(Boy):
    TINGGI=1.03;KEP=1.02;KZ=.474;PINGGUL=.42;RAMBUT=1;BREWOK=1.;LEHER=.052;TLX=.189;ALIS=.001;ALISGERAK=.016;LIP='#a5583f';MATA=.0088
    FACE=[('k',(.192,.187,.203,.030,.085)),('s',(0,-.189,-.020),(.029,.032,.025))]
    def __init__(s):
        global KB;KB=s.BREWOK;lama=boy.headskin,boy.skinmat;boy.headskin,boy.skinmat=kulit_kepala,kulit;super().__init__();boy.headskin,boy.skinmat=lama;s.brewok();s.sandal()
    def telinga(s,m):
        super().telinga(m)
        for q in bpy.data.materials:
            if q.name.startswith('kulit_telinga'): b=q.node_tree.nodes['Principled BSDF'].inputs;b['Specular IOR Level'].default_value=.12;b['Roughness'].default_value=.7
    def hair(s):
        J=s.RAMBUT
        m=mat('rambutD','#17100f',.40,Specular_IOR_Level=.5);cap=mat('capD','#120c0b',.8);r0=np.random.default_rng(5);E=np.array((.199,.193,.201));C=np.array((0,0,.02))
        batas=lambda d:np.interp(-d[:,1],[-1,-.35,-.05,.12,.30,.55,1.],[-.44,-.42,-.10,.16,.42,.54,.53])
        # jambul: arah tiap gumpal diatur sendiri (kiri, kanan, atas, belakang) supaya berantakan tapi rapi dilihat
        if J==2: b0=batas;batas=lambda d:b0(d)-.05*np.clip((-d[:,1]-.3)/.3,0,1)
        g=[];i=0;N={1:230,2:190,3:300}[J]
        while i<N:
            z=1-2*(i+.5)/N;a=i*2.39996;q=math.sqrt(1-z*z);g.append((q*math.cos(a),q*math.sin(a),z));i+=1
        g=np.array(g);g=g[g[:,2]>batas(g)-.01];K=len(g);n=30000;d=r0.normal(size=(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);d=d[d[:,2]>batas(d)]
        w=((d[:,None]-g[None])**2).sum(2).argmin(1);atas=np.clip((g[:,2]-.05)/.7,0,1);depan=np.clip((-g[:,1]-.35)/.5,0,1)
        ar=g*np.array((1.,.9,.75))+np.stack([.30*np.sin(np.arange(K)*2.1),.24*np.cos(np.arange(K)*1.7)+.10,.55*atas+.18+0*atas],1)
        ar[:,2]-=.55*(1-atas)*(g[:,1]>-.35);pn=depan*np.clip((.80-g[:,2])/.22,0,1);ar[:,1]-=.30*depan+.55*pn;ar[:,2]-=1.05*pn;ar[:,0]+=.42*pn*np.sin(np.arange(K)*2.6);
        poni=np.zeros(K)
        if J==2:  # berantakan, poni runcing jatuh ke dahi
            f=np.clip((-g[:,1]-.30)/.4,0,1)*np.clip((.90-g[:,2])/.25,0,1);r1=np.random.default_rng(11).normal(size=(K,3));ar=ar*(1-f)[:,None]+f[:,None]*np.stack([.55*r1[:,0].clip(-1.2,1.2)*.8+g[:,0]*.5,-.62+0*f,-.80+.12*r1[:,1]],1);ar+=(1-f)[:,None]*r1.clip(-1.4,1.4)*np.array((.30,.24,.10));poni=f
        if J==3:  # pendek rapi, disisir naik ke samping
            ar+=np.stack([.55*np.clip(g[:,2],0,1),-.12*depan,.25*depan],1)
        ar/=np.linalg.norm(ar,axis=1,keepdims=True)
        pj=(.050+.075*atas)*(1+.35*np.sin(np.arange(K)*3.7))*(1-.12*depan);pj=pj*{1:1.,2:1.02,3:.66}[J];pj=pj*(1-.30*poni);akar=d*E+C;ga=g*E*.985+C;P=[]
        for k in range(8):
            v=k/7;L=pj[w][:,None]*(.86+.14*np.sin(np.arange(len(d))*1.3))[:,None];p=akar+L*v*(d*(1-v)*.55+ar[w]*(.45+.55*v));t=ga[w]+pj[w][:,None]*v*(g[w]*(1-v)*.55+ar[w]*(.45+.55*v));p[:,2]-=.012*v*v*(1-atas[w]);u=min(1,v**1.15)*.93;P.append(p*(1-u)+t*u)
        P,ok=boy.potong(np.stack(P,1));strands('rambutD',P,np.linspace(1,.35,8)[None]*np.full((len(P),1),.0016),m,s.head)
        V0,F=ico();q=batas(V0)-.005;mesh('capD',V0*np.array((.2005,.1945,.2025))+C,[f for f in F if all(V0[i][2]>q[i] and not di_telinga(V0[i]*.2+C) for i in f)],cap,s.head)
    def brewok(s):
        r=np.random.default_rng(3);P=[]
        while len(P)<int(2600*s.BREWOK):
            x=r.uniform(-.19,.19);z=r.uniform(-.195,-.005);ax=abs(x)
            if z>-.088+max(0,ax-.095)*.75+.012*r.normal(): continue
            if (ax/.070)**2+((z+.086)/.030)**2<1+.15*r.normal(): continue
            h=s.bvh.ray_cast(V((x,-1,z)),V((0,1,0)))
            if not h[0] or h[0].y>.02: continue
            n=h[1];d=(n*.55+V((x*1.2,-.2,-1.))*.6+V(r.normal(size=3)*.25)).normalized();a=h[0]-n*.0008;P.append([tuple(a+d*q) for q in(0,.0018,.0036)])
        strands('brewok',np.array(P),np.tile(np.array((.00050,.00042,.0002))*(.75+.25*s.BREWOK),(len(P),1)),mat('brewokD','#2a1a14',.6),s.head)
    def limbs(s):
        super().limbs()
        for k in(0,1): bpy.data.objects.remove(s.pnt[k]);s.pnt[k]=lengan_kain('celana',s.pant,7,s.root)
    def brow(s): m=mat('alisD','#17100f',.7);s.br=[tube('brow',m,7,s.head,4) for _ in(0,1)]
    def setbrow(s,up,ang):
        super().setbrow(up,ang)
        for o in s.br:
            for p,r in zip(o.data.splines[0].points,(.0055,.0102,.0112,.0106,.0092,.0070,.0026)): p.radius=r
    def cloth(s):
        def kaos(nm,kain=False):
            m=mat(nm,'#dd9410',.86,Sheen_Weight=.35);t=NT(m);o=t.kain(.27,.044) if kain else t.obj();t.col(t.mix(t.math('MULTIPLY',t.noise(o,7.),.22),lin('#e09a12'),lin('#bd780a')))
            w=t.noise(t.n('Mapping',{'Vector':o,'Scale':(300,300,300)}).outputs[0],1.,1.);t.bump(t.math('ADD',t.math('MULTIPLY',w,.10),t.noise(o,9.,2.)),.55,.022);return m
        m=s.kaos=kaos('kaosD');s.lurik2=kaos('lenganD',True);tr=mat('kerahD','#b87608',.85)
        from scipy.interpolate import PchipInterpolator as Pc
        Z=(-.118,-.09,-.03,.04,.11,.17,.215,.245);X=(.146,.147,.138,.128,.130,.134,.122,.092);Y=(.120,.121,.111,.101,.103,.101,.088,.074);pr=[('s',(0,.005,z),(float(Pc(Z,X)(z)),float(Pc(Z,Y)(z)),.040)) for z in np.arange(-.088,.236,.010)]+[('s',(sx*.112,.008,.200),(.050,.054,.050)) for sx in(-1,1)]+[('s',(0,.005,-.098),(.146,.120,.020))]+[('s',(0,.011,.250),(.070,.067,.026))]
        s.torso=blob('torso',pr,.0085,14,m,s.chest,1)
        r=tube('collar',tr,17,s.chest,3);settube(r,[(.0625*math.sin(a),.012-.0610*math.cos(a),.2665-.009*math.cos(a)) for a in np.linspace(0,2*math.pi,17)],[.0085]*17)
        s.pant=mat('celanaD','#7c8188',.9,Sheen_Weight=.2);t=NT(s.pant);t.bump(t.noise(t.obj(),14.,2.),.5,.02)
        blob('pinggul',[('s',(0,.004,-.005),(.122,.096,.060)),('s',(.050,.004,-.035),(.074,.086,.055)),('s',(-.050,.004,-.035),(.074,.086,.055))],.008,6,s.pant,s.hip,1)
    def setsar(s,*a): pass
    def setleg(s,k,foot,pitch,yaw=0.,L=None):
        L=L or (s.hip.location.z-.092)/2*1.012;kn=super().setleg(k,foot,pitch,yaw,L);p=[q.co.to_3d() for q in s.leg[k].data.splines[0].points]
        settube(s.pnt[k],[p[0]+V((0,0,.02))]+p[1:7],[.044,.053,.060,.065,.068,.071,.073]);return kn
    def sandal(s):
        so=mat('solD','#232327',.6);st=mat('taliD','#17171b',.45)
        for k,sx in enumerate((-1,1)):
            f=s.foot[k];bv=BVHTree.FromPolygons([v.co for v in f.data.vertices],[p.vertices[:] for p in f.data.polygons]);Y=np.linspace(-.112,.062,40);from_=[];hw=np.interp(Y,[-.112,-.104,-.09,-.06,-.03,.0,.03,.05,.062],[.004,.024,.037,.045,.041,.035,.034,.026,.004]);cx=np.interp(Y,[-.112,-.06,.062],[-.004,.003,.001])*sx
            ring=[(cx[i]+hw[i],Y[i]) for i in range(40)]+[(cx[i]-hw[i],Y[i]) for i in range(39,-1,-1)];n=len(ring);vs=[(x,y,z) for z in(-.015,.0015) for x,y in ring];fs=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n))[::-1],[n+i for i in range(n)]]
            o=mesh('sol',vs,fs,so,f,False);b=o.modifiers.new('b','BEVEL');b.width=.0035;b.segments=2;b.limit_method='ANGLE'
            top=lambda x,y,d=.0035:V((x,y,(bv.ray_cast(V((x,y,.2)),V((0,0,-1)))[0] or V((0,0,.004))).z+d));g=-.0155*sx
            for e in(-1,1):
                a=[V((g,-.071,.004)),V((g,-.069,.026)),top(g+e*.006,-.056),top(g*.6+e*.018,-.040),V((e*.034+.002*sx,-.022,.030)),V((e*.0385+.002*sx,-.006,.014)),V((e*.036+.002*sx,.004,.0))]
                settube(tube('tali',st,7,f,3),a,[.0048,.0050,.0062,.0066,.0066,.0062,.0055])
def diri(b,t=0.,pos=(0,0,0),yaw=0.,putar=0.,condong=0.,kepala=(0,0,0),mata=(0,0),alis=.25,sedih=0.,buka=.95,senyum=.6,mulut=(.052,.004,.85),lengan=(None,None),kaki=((0,0),(0,0))):
    """pose berdiri Doni"""
    b.root.location=V(pos)+V((0,0,.015*b.TINGGI));b.root.rotation_euler=(0,0,yaw);b.hip.location=(0,0,b.PINGGUL);b.hip.rotation_euler=(0,0,0);b.chest.location=(0,0,.06);b.chest.rotation_euler=(condong,0,putar);b.sethead(kepala);b.lids(buka,senyum,*mata);b.setbrow(alis,sedih);b.setmouth(*mulut);bpy.context.view_layer.update()
    for k in(0,1): sx=(-1,1)[k];b.setleg(k,V((sx*.066+kaki[k][0],kaki[k][1],0)),0,sx*.16)
    for k in(0,1): sx=(-1,1)[k];b.setarm(k,*(lengan[k] or (V((sx*.190,-.030,-.045)),V((sx*.5,.7,-.5)),V((-sx,.1,0)),0,V((sx*.04,-.18,-1)))))
def studio(warna='#fbe6b0'):
    """latar krem kuning tanpa sudut + lampu lembut"""
    m=mat('latar',warna,.95);n=40;X=6.;P=[(1.6,0)]+[];pr=[(-6.,0.)]+[(1.6+1.2*math.sin(a),1.2-1.2*math.cos(a)) for a in np.linspace(0,math.pi/2,14)]+[(2.8,7.)];vs=[(x,y,z) for y,z in pr for x in(-X,X)];mesh('latar',vs,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(len(pr)-1)],m)
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=lin('#fff6e6');w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for p,e,s,c in(((-1.9,-2.6,2.9),62,1.5,'#fff6ea'),((2.3,-1.7,1.6),15,2.2,'#ffe6c8'),((1.3,1.1,2.6),60,.9,'#fff8ec')):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;l.color=lin(c)[:3];o=link(bpy.data.objects.new('a',l));o.location=p;o.rotation_euler=(V((0,0,.75))-V(p)).to_track_quat('-Z','Y').to_euler()
