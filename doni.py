"""Doni (Deutscheasy): pemuda Indonesia, rambut jabrik, brewok tipis, kaos kuning mustard, celana pendek abu, sandal jepit."""
import boy
from kit import *
from boy import Boy,di_telinga,kuku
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
    TINGGI=1.03;KEP=1.02;KZ=.474;PINGGUL=.42;RAMBUT=3;BREWOK=.26;LOGO=True;PANJANG=True;SEPATU=True;LEHER=.052;TLX=.189;ALIS=.001;ALISGERAK=.016;LIP='#a5583f';MATA=.0088
    FACE=[('k',(.192,.187,.203,.030,.085)),('s',(0,-.189,-.020),(.029,.032,.025))]
    def __init__(s):
        global KB;KB=s.BREWOK;lama=boy.headskin,boy.skinmat;boy.headskin,boy.skinmat=kulit_kepala,kulit;super().__init__();boy.headskin,boy.skinmat=lama;s.brewok();s.sandal()
    def surf(s,x,z,off=0.):
        # permukaan wajah saat rahang turun, supaya bagian dalam mulut tidak tertutup dagu
        a=super().surf(x,z,off);kb=s.face.data.shape_keys
        if not kb or z>-.05: return a
        if not hasattr(s,'bvh2'): q=kb.key_blocks['jaw'].data;s.bvh2=BVHTree.FromPolygons([v.co for v in q],[p.vertices[:] for p in s.face.data.polygons])
        h=s.bvh2.ray_cast(V((x,-1,z)),V((0,1,0)))
        if not h[0]: return a
        v=kb.key_blocks['jaw'].value;b=h[0]+h[1]*off;y=min(a.y,a.y+(b.y-a.y)*min(1.,v*1.15));return V((a.x,y-.0006*v,a.z))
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
        B=bmesh.new();bmesh.ops.create_icosphere(B,subdivisions=5,radius=1);B.verts.ensure_lookup_table();V0=np.array([v.co for v in B.verts]);F=[[v.index for v in f.verts] for f in B.faces];B.free()
        q=V0[:,2]-batas(V0);mesh('capD',V0*np.array((.2005,.1950,.2060))+C,[f for f in F if q[f].mean()>-.012 and not di_telinga(V0[f].mean(0)*.2+C)],cap,s.head)
    def brewok(s):
        r=np.random.default_rng(3);P=[]
        while len(P)<int(2600*s.BREWOK):
            x=r.uniform(-.19,.19);z=r.uniform(-.195,-.005);ax=abs(x)
            if z>-.088+max(0,ax-.095)*.75+.012*r.normal(): continue
            if (ax/.070)**2+((z+.086)/.030)**2<1+.15*r.normal(): continue
            h=s.bvh.ray_cast(V((x,-1,z)),V((0,1,0)))
            if not h[0] or h[0].y>.02: continue
            n=h[1];d=(n*.55+V((x*1.2,-.2,-1.))*.6+V(r.normal(size=3)*.25)).normalized();a=h[0]-n*.0008;P.append([tuple(a+d*q) for q in(0,.0018,.0036)])
        s.bp=np.array(P);z,y=s.bp[:,0,2],s.bp[:,0,1];h=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1));s.bw=(np.where(z<-.075,h(-.075,-.125,z),0)*np.where(y<.06,h(.06,-.06,y),1))[:,None]
        s.bo=strands('brewok',np.array(P),np.tile(np.array((.00050,.00042,.0002))*(.75+.25*s.BREWOK),(len(P),1)),mat('brewokD','#2a1a14',.6),s.head)
    def limbs(s):
        super().limbs()
        for k in(0,1): bpy.data.objects.remove(s.pnt[k]);s.pnt[k]=lengan_kain('celana',s.pant,7,s.root);s.hand[k]=s.hand[k]+(s.tangan((-1,1)[k],False),s.tangan((-1,1)[k],True))
    def tangan(s,sx,jempol):
        """tangan mengepal (3) dan jempol (4); sumbu sama dengan tangan lain di kit"""
        pr=[('s',(0,0,.028),(.0285,.0145,.029)),('c',(0,0,.002),(0,0,.020),.0194,.0165),('s',(0,0,.014),(.0225,.0155,.018)),('s',(0,-.004,.042),(.0285,.0135,.015))];NL=[]
        for x,l,z0,r in((-.0222,.039,.046,.0070),(-.0076,.046,.0495,.0074),(.0074,.043,.0485,.0073),(.0214,.033,.044,.0064)):
            b=V((x*sx,0,z0));f=lambda c:V((0,-math.sin(c),math.cos(c)));q=b+f(1.42)*l*.46;w=q+f(2.95)*l*.31;t=w+f(3.95)*l*.25
            pr+=[('c',b-V((0,0,.012)),b,r,r),('c',b,q,r,r),('c',q,w,r,r*.95),('c',w,t,r*.95,r*.84)];NL.append((t,t-w,(0,1,0),r*.84))
        if jempol: th=V((-sx*.016,-.006,.018));q=V((-sx*.041,-.008,.024));w=V((-sx*.064,-.004,.021));n=(0,.3,1)
        else: th=V((-sx*.018,-.006,.012));q=th+V((-sx*.008,-.019,.014));w=q+V((sx*.019,-.007,.009));n=(0,-1,.2)
        pr+=[('c',th,q,.0118,.0092),('c',q,w,.0092,.0080)];NL.append((w,w-q,n,.0080))
        h=blob('tangan',pr,.0021,3,s.sk,s.chest);h['kuku']=kuku('kukuT',NL,bpy.data.materials['kuku'],h).name;return h
    def setmouth(s,w,op,smile):
        super().setmouth(w,op,smile);v=min(1,op/.03);p=s.bp.copy();p[:,:,2]-=.017*v*s.bw;p[:,:,1]+=.003*v*s.bw;s.bo.data.attributes['position'].data.foreach_set('vector',p.astype('f').ravel());s.bo.data.update_tag()
    def brow(s): m=mat('alisD','#17100f',.7);s.br=[tube('brow',m,7,s.head,4) for _ in(0,1)]
    def setbrow(s,up,ang):
        super().setbrow(up,ang)
        for o in s.br:
            for p,r in zip(o.data.splines[0].points,(.0055,.0102,.0112,.0106,.0092,.0070,.0026)): p.radius=r
    def cloth(s):
        def kaos(nm,kain=False):
            m=mat(nm,'#dd9410',.86,Sheen_Weight=.35);t=NT(m);o=t.kain(.27,.044) if kain else t.obj();t.col(t.mix(t.math('MULTIPLY',t.noise(o,7.),.22),lin('#e09a12'),lin('#bd780a')))
            w=t.noise(t.n('Mapping',{'Vector':o,'Scale':(300,300,300)}).outputs[0],1.,1.);t.bump(t.math('ADD',t.math('MULTIPLY',w,.10),t.noise(o,9.,2.)),.55,.022);return m
        m=s.kaos=kaos('kaosD');s.lurik2=kaos('lenganD',True);tr=mat('kerahD','#cd880c',.88,Sheen_Weight=.3)
        from scipy.interpolate import PchipInterpolator as Pc
        Z=(-.118,-.09,-.03,.04,.11,.17,.215,.245);X=(.146,.147,.138,.128,.130,.134,.122,.092);Y=(.120,.121,.111,.101,.103,.101,.088,.074);pr=[('s',(0,.005,z),(float(Pc(Z,X)(z)),float(Pc(Z,Y)(z)),.040)) for z in np.arange(-.088,.236,.010)]+[('s',(sx*.112,.008,.200),(.050,.054,.050)) for sx in(-1,1)]+[('s',(0,.005,-.098),(.146,.120,.020))]+[('s',(0,.011,.250),(.070,.067,.026))]
        s.torso=blob('torso',pr,.0085,14,m,s.chest,1)
        bv=BVHTree.FromPolygons([v.co for v in s.torso.data.vertices],[p.vertices[:] for p in s.torso.data.polygons]);K=[]
        for g in np.linspace(0,2*math.pi,25):
            x,y=.0625*math.sin(g),.012-.0600*math.cos(g);h=bv.ray_cast(V((x,y,.5)),V((0,0,-1)))[0];K.append((x,y,(h.z if h else .262)-.0035))
        z=np.array([k[2] for k in K[:-1]]);z=np.real(np.fft.ifft(np.fft.fft(z)*(np.abs(np.fft.fftfreq(24)*24)<3.5)));K=[(k[0],k[1],float(z[i%24])) for i,k in enumerate(K)]
        settube(tube('collar',tr,25,s.chest,4),K,[.0098]*25)
        if s.LOGO:  # garis bendera Jerman kecil di dada kiri
            for i,h in enumerate(('#17171b','#c8202a','#ffc61a','#fff6e0')):
                n=9;vs=[]
                for q in range(n):
                    for w in(0,1): x=(.040+.044*q/(n-1)) if i<3 else (.0375+.049*q/(n-1));zz=(.158-.0115*(i+w)) if i<3 else (.1605-.0395*w);p=bv.ray_cast(V((x,-1,zz)),V((0,1,0)));vs.append(p[0]+p[1]*(.0018 if i<3 else .0010))
                mesh('logo',vs,[[2*q,2*q+1,2*q+3,2*q+2] for q in range(n-1)],mat('logo'+h,h,.7),s.chest)
        s.pant=mat('celanaD','#3f4a5c' if s.PANJANG else '#7c8188',.9,Sheen_Weight=.2);t=NT(s.pant);t.bump(t.noise(t.obj(),14.,2.),.5,.02)
        blob('pinggul',[('s',(0,.004,-.005),(.122,.096,.060)),('s',(.050,.004,-.035),(.074,.086,.055)),('s',(-.050,.004,-.035),(.074,.086,.055))],.008,6,s.pant,s.hip,1)
    def setarm(s,k,*a):
        m=super().setarm(k,*a);A=s.arm[k].data.splines[0].points;p=[q.co.to_3d() for q in A];o=p[0]
        for q in A: q.radius*=1.07
        settube(s.slv[k],[o+(o-V((0,.008,.2)))*-.25,o,o.lerp(p[1],.8),p[1].lerp(p[2],.6),p[2].lerp(p[3],.4),p[3].lerp(p[4],.2),p[4],p[4].lerp(p[5],.55),p[5].lerp(p[6],.05)],[.020,.0405,.0465,.0465,.0455,.0445,.0435,.0430,.0428]);return m
    def setsar(s,*a): pass
    def setleg(s,k,foot,pitch,yaw=0.,L=None):
        L=L or (s.PINGGUL-.092)/2*1.012;kn=super().setleg(k,foot,pitch,yaw,L);p=[q.co.to_3d() for q in s.leg[k].data.splines[0].points]
        settube(s.pnt[k],[p[0]+V((0,0,.02))]+p[1:7],[.044,.053,.060,.065,.068,.071,.073]) if not s.PANJANG else settube(s.pnt[k],[p[0]+V((0,0,.02)),p[1],p[3],p[5],p[7],p[9],p[10].lerp(p[11],.8)],[.044,.054,.060,.059,.056,.053,.052]);return kn
    def sandal(s):
        if s.SEPATU: return s.sepatu()
        so=mat('solD','#232327',.6);st=mat('taliD','#17171b',.45)
        for k,sx in enumerate((-1,1)):
            f=s.foot[k];bv=BVHTree.FromPolygons([v.co for v in f.data.vertices],[p.vertices[:] for p in f.data.polygons]);Y=np.linspace(-.112,.062,40);from_=[];hw=np.interp(Y,[-.112,-.104,-.09,-.06,-.03,.0,.03,.05,.062],[.004,.024,.037,.045,.041,.035,.034,.026,.004]);cx=np.interp(Y,[-.112,-.06,.062],[-.004,.003,.001])*sx
            ring=[(cx[i]+hw[i],Y[i]) for i in range(40)]+[(cx[i]-hw[i],Y[i]) for i in range(39,-1,-1)];n=len(ring);vs=[(x,y,z) for z in(-.015,.0015) for x,y in ring];fs=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n))[::-1],[n+i for i in range(n)]]
            o=mesh('sol',vs,fs,so,f,False);b=o.modifiers.new('b','BEVEL');b.width=.0035;b.segments=2;b.limit_method='ANGLE'
            top=lambda x,y,d=.0035:V((x,y,(bv.ray_cast(V((x,y,.2)),V((0,0,-1)))[0] or V((0,0,.004))).z+d));g=-.0155*sx
            for e in(-1,1):
                a=[V((g,-.071,.004)),V((g,-.069,.026)),top(g+e*.006,-.056),top(g*.6+e*.018,-.040),V((e*.034+.002*sx,-.022,.030)),V((e*.0385+.002*sx,-.006,.014)),V((e*.036+.002*sx,.004,.0))]
                settube(tube('tali',st,7,f,3),a,[.0048,.0050,.0062,.0066,.0066,.0062,.0055])
def _sepatu(s):
    ka=mat('sepatuD','#f2efe8',.6);so=mat('solputih','#fbfaf5',.55);ta=mat('taliputih','#d9d4c8',.7)
    for k,sx in enumerate((-1,1)):
        f=s.foot[k];f.hide_render=True
        for o in f.children: o.hide_render=True
        for o in bpy.data.objects:
            if o.name.startswith('kukuK') and o.parent==f: o.hide_render=True
        b=blob('sepatu',[('s',(.003*sx,-.078,.026),(.046,.042,.029)),('s',(.002*sx,-.045,.032),(.044,.046,.034)),('s',(0,-.012,.038),(.038,.044,.040)),('s',(0,.022,.040),(.035,.040,.042)),('s',(0,.040,.034),(.032,.026,.036)),('c',(0,.018,.052),(0,.019,.082),.033,.031)],.005,6,ka,f,1)
        Y=np.linspace(-.124,.070,40);hw=np.interp(Y,[-.124,-.114,-.098,-.06,-.02,.02,.05,.064,.070],[.006,.030,.045,.050,.043,.040,.035,.020,.005]);cx=np.interp(Y,[-.12,0,.07],[.004,0,0])*sx;ring=[(cx[i]+hw[i],Y[i]) for i in range(40)]+[(cx[i]-hw[i],Y[i]) for i in range(39,-1,-1)];n=len(ring)
        o=mesh('solp',[(x,y,z) for z in(-.015,.010) for x,y in ring],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n))[::-1],[n+i for i in range(n)]],so,f,False);q=o.modifiers.new('b','BEVEL');q.width=.005;q.segments=3;q.limit_method='ANGLE'
        bv=BVHTree.FromPolygons([v.co for v in b.data.vertices],[p.vertices[:] for p in b.data.polygons]);top=lambda x,y,d=.002:(lambda h:(h if h else V((x,y,.05)))+V((0,0,d)))(bv.ray_cast(V((x,y,.3)),V((0,0,-1)))[0])
        for y in(-.060,-.046,-.032): settube(tube('tl',ta,7,f,3),[top(x,y) for x in np.linspace(-.021,.021,7)],[.0036]*7)
Doni.sepatu=_sepatu
def diri(b,t=0.,pos=(0,0,0),yaw=0.,putar=0.,condong=0.,kepala=(0,0,0),mata=(0,0),alis=.25,sedih=0.,buka=.95,senyum=.6,mulut=(.052,.004,.85),lengan=(None,None),kaki=((0,0),(0,0)),pinggul=(0,0),miring=0.):
    """pose berdiri Doni"""
    b.root.location=V(pos)+V((0,0,.015*b.TINGGI));b.root.rotation_euler=(0,0,yaw);b.hip.location=(pinggul[0],0,b.PINGGUL+pinggul[1]);b.hip.rotation_euler=(0,0,0);b.chest.location=(0,0,.06);b.chest.rotation_euler=(condong,miring,putar);b.sethead(kepala);b.lids(buka,senyum,*mata);b.setbrow(alis,sedih);b.setmouth(*mulut);bpy.context.view_layer.update()
    for k in(0,1): sx=(-1,1)[k];b.setleg(k,V((sx*.066+kaki[k][0],kaki[k][1],0)),0,sx*.16)
    for k in(0,1): sx=(-1,1)[k];b.setarm(k,*(lengan[k] or (V((sx*.190,-.030,-.045)),V((sx*.5,.7,-.5)),V((-sx,.1,0)),0,V((sx*.04,-.18,-1)))))
def studio(warna='#fbe6b0'):
    """latar krem kuning tanpa sudut + lampu lembut"""
    m=mat('latar',warna,.95);n=40;X=6.;P=[(1.6,0)]+[];pr=[(-6.,0.)]+[(1.6+1.2*math.sin(a),1.2-1.2*math.cos(a)) for a in np.linspace(0,math.pi/2,14)]+[(2.8,7.)];vs=[(x,y,z) for y,z in pr for x in(-X,X)];mesh('latar',vs,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(len(pr)-1)],m)
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=lin('#fff6e6');w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for p,e,s,c in(((-1.9,-2.6,2.9),62,1.5,'#fff6ea'),((2.3,-1.7,1.6),15,2.2,'#ffe6c8'),((1.3,1.1,2.6),60,.9,'#fff8ec')):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;l.color=lin(c)[:3];o=link(bpy.data.objects.new('a',l));o.location=p;o.rotation_euler=(V((0,0,.75))-V(p)).to_track_quat('-Z','Y').to_euler()

# ---------- lengan: (pergelangan di ruang dada, arah siku, telapak, bentuk 0 rileks 1 buka 2 tunjuk 3 kepal 4 jempol, arah jari); ditulis untuk sisi kanan layar, sisi kiri dicermin
LENGAN={
 'turun':((.190,-.030,-.045),(.5,.7,-.5),(-1,.1,0),0,(.04,-.18,-1)),
 'jelas':((.262,-.165,.105),(.5,.5,-1),(-.25,-.35,1),1,(.62,-.55,.30)),
 'tunjuk':((.300,-.060,.300),(.9,.3,-.6),(-.1,-1,0),2,(.12,-.06,1)),
 'garuk':((.236,-.085,.380),(1,.3,-.4),(-.8,.1,-.6),0,(-.50,.02,.86)),
 'dagu':((.070,-.232,.246),(.85,.1,-1),(.1,1,.1),3,(-.34,.06,.93)),
 'sangga':((.000,-.175,.050),(1,.2,-.3),(0,1,-.1),0,(-1,-.10,.10)),
 'jempol':((.232,-.195,.150),(.6,.6,-1),(-.85,.5,0),4,(-.50,-.85,.06)),
 'lambai':((.318,-.050,.310),(.9,.3,-.6),(-.05,-1,0),1,(.22,0,1)),
 'pipi':((.222,-.150,.262),(.9,.2,-.8),(-.85,.25,.1),1,(-.10,.03,1)),
 'pinggang':((.196,-.020,.000),(1,.55,.05),(-.5,.75,-.1),3,(-.45,-.60,-.65)),
 'telinga':((.272,.000,.335),(1,.3,-.5),(-.45,-1,0),1,(-.12,-.02,1)),
 'kepal':((.285,-.085,.300),(.9,.3,-.6),(-.9,-.35,0),3,(-.05,-.02,1)),
 'silang':((.185,-.225,.160),(.8,.4,-1),(-.12,-1,.05),1,(-.10,-.05,1)),
}
def lengan(n,k):
    p,s,t,b,h=LENGAN[n];m=lambda v:(v[0]*(-1,1)[k],v[1],v[2]);return m(p),m(s),m(t),b,m(h)
# pose mengajar: lengan kiri & kanan layar, kepala (angguk, miring, toleh), alis, sedih, buka mata, senyum mata, lirik, mulut (lebar, buka, senyum)
POSE={
 'santai':('turun','turun',(0,.03,.04),.25,0,.95,.6,(0,0),(.052,.004,.85)),
 'jelas':('turun','jelas',(0,.07,.08),.45,0,.97,.6,(0,0),(.050,.020,.80)),
 'jelas2':('jelas','jelas',(-.03,-.05,0),.55,.1,.97,.5,(0,0),(.046,.020,.55)),
 'tunjuk':('turun','tunjuk',(-.10,.08,.16),.50,-.2,.97,.6,(.10,.12),(.052,.017,.90)),
 'bingung':('turun','garuk',(.02,-.17,-.10),.55,1.6,.95,.0,(.16,.16),(.034,.004,-.55)),
 'mikir':('sangga','dagu',(.05,-.10,-.06),.30,-.9,.78,.0,(.18,.16),(.030,.004,-.10)),
 'aha':('turun','tunjuk',(-.08,.12,.06),1.5,0,1.08,.6,(0,.05),(.055,.024,1.)),
 'jempol':('turun','jempol',(.02,.10,.08),.6,0,.93,.8,(0,0),(.056,.013,1.)),
 'jempol2':('jempol','jempol',(0,.02,0),1.0,0,.98,.9,(0,0),(.058,.022,1.)),
 'lambai':('turun','lambai',(-.02,.12,.08),1.0,0,.98,.8,(0,0),(.057,.022,1.)),
 'kaget':('pipi','pipi',(-.05,0,0),2.0,.5,1.12,0,(0,0),(.028,.027,.0)),
 'pinggang':('pinggang','pinggang',(-.05,.05,.06),.20,-.7,.88,.6,(0,0),(.054,.006,.95)),
 'dengar':('turun','telinga',(.02,.20,-.16),.70,0,.97,.6,(-.08,0),(.050,.008,.80)),
 'semangat':('pinggang','kepal',(-.05,.06,0),.9,-.3,1.02,.8,(0,0),(.057,.026,1.)),
 'salah':('silang','silang',(.03,0,0),-.35,-1.2,.86,0,(0,0),(.040,.004,-.45)),
}
def pose(b,n,**k):
    a,c,kp,al,sd,bk,sy,mt,ml=POSE[n];diri(b,kepala=kp,alis=al,sedih=sd,buka=bk,senyum=sy,mata=mt,mulut=ml,lengan=(lengan(a,0),lengan(c,1)),**k)
