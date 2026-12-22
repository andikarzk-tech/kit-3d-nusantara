from kit import *
PALM=[];SEA=[];GR=[None,None]
def wood(name,a,b,sc=(3,3,30)):
    m=mat(name,a,.75);t=NT(m);o=t.obj();n=t.noise(t.n('Mapping',{'Vector':o,'Scale':sc}).outputs[0],2.,5.)
    t.col(t.ramp(n,[(.3,a),(.7,b)]));t.bump(n,.6,.02);return m
def hgt(x,y):
    r=np.sqrt(x*x+(y-1)**2);return .05*np.sin(x*.9+1)*np.cos(y*.7)*np.clip((np.abs(x-pathx(y))-.45)/1.5,0,1)-np.clip((y-7.5)/3,0,1)*.55+np.clip(np.abs(x)-3.5,0,6)*.05
def pathx(y): return .22*np.sin(y*.55)*np.clip(y/2,0,1)
def palm(x,y,H,lean,seed,tr,lf):
    r=np.random.default_rng(seed);z0=float(hgt(np.array(x),np.array(y)))-.05;o=tube('trunk',tr,16)
    P=[V((x+lean*(u**1.8),y+.1*math.sin(u*3),z0+H*u)) for u in np.linspace(0,1,16)];settube(o,P,[lerp(.15,.085,u)*(1.25 if i==0 else 1) for i,u in enumerate(np.linspace(0,1,16))])
    top=P[-1];vs,fs=[],[];pv=empty('palmtop',None,top);PALM.append((pv,seed))
    for k in range(17):
        a=k*2.399+r.random()*.3;el=lerp(1.15,-.25,k/16);L=1.75+.35*r.random();dr=V((math.cos(a),math.sin(a),0));p=top.copy();pts=[p.copy()];e=el
        for i in range(22): p=p+(dr*math.cos(e)+V((0,0,math.sin(e))))*L/22;e-=.075+.02*r.random();pts.append(p.copy())
        side=dr.cross(V((0,0,1)))
        for i in range(2,22):
            u=i/22;ll=.46*math.sin(math.pi*min(1,u*.8+.18))**.8;f=(pts[i+1]-pts[i-1]).normalized();up=side.cross(f)
            for sg in(-1,1):
                for h in(0,.5):
                    b=pts[i].lerp(pts[i+1] if i<21 else pts[i],h);d=(side*sg+f*.65-up*(-.12)+V((0,0,-.22-.25*r.random()))).normalized();w=f*.017;n=len(vs);md=b+d*ll*.5
                    vs+=[b-w,b+w,md+w*1.1+V((0,0,.01)),md-w*1.1+V((0,0,.01)),b+d*ll+V((0,0,-.08))];fs+=[[n,n+1,n+2,n+3],[n+3,n+2,n+4]]
        s=tube('st',lf[1],12,pv);s.matrix_parent_inverse=M.Translation(-top);settube(s,pts[::2][:12],np.linspace(.02,.005,12))
    fo=mesh('fronds',vs,fs,lf[0],pv);fo.matrix_parent_inverse=M.Translation(-top);P,F=ico();c=mat('coco','#7c8a35',.45)
    for i in range(6): a=i*1.05;mesh('coco',P*np.array((.085,.085,.1))+np.array(top)+np.array((.14*math.cos(a),.14*math.sin(a),-.13)),F,c)
def thatch(name,A,B,C,D,m,n=9000):
    """A,B = bubungan, C,D = tepi bawah"""
    A,B,C,D=[np.array(q,float) for q in(A,B,C,D)];u=rng.random(n);v=rng.random(n)**.9;v=np.floor(v*9)/9+rng.random(n)*.05
    s=lambda u,v:(A*(1-u[:,None])+B*u[:,None])*(1-v[:,None])+(C*(1-u[:,None])+D*u[:,None])*v[:,None]
    nr=np.cross(B-A,C-A);nr/=np.linalg.norm(nr);nr*=np.sign(nr[2]);p0=s(u,v);dn=(C-A)*.17;P=[]
    j=rng.normal(size=(n,3))*.018
    for k in range(4): w=k/3;P.append(p0+dn*w*(.8+.5*rng.random((n,1))*0+.2*u[:,None])+nr*(.03+.035*w)+j*w)
    P=np.stack(P,1);strands(name,P,np.linspace(.008,.004,4)[None]*np.ones((n,1)),m)
    vs=[tuple(q) for q in(A,B,D,C)];mesh(name+'b',vs,[[0,1,2,3]],m,None,False)
def house(cx,cy):
    w1=wood('w1','#6d4426','#9a683d');w2=wood('w2','#4a2d1a','#6d4426');z=float(hgt(np.array(cx),np.array(cy)));fl=.95
    W,D,H=2.5,2.0,1.45;it=[];T=lambda x,y,q:(cx+x,cy+y,z+q)
    for x in(-W/2,0,W/2):
        for y in(-D/2-.55,D/2): it.append((T(x,y,(fl+H)/2-.05 if y<0 else fl/2),(.11,.11,fl+H if y<0 else fl)))
    boxes('posts',it,w2);boxes('floor',[(T(0,-.28,fl),(W+.25,D+.75,.09))],w2)
    boxes('wall',[(T(-W/2+.06+i*.125,-D/2,fl+H/2),(.118,.05,H)) for i in range(20) if not(8<=i<=12)and not 15<=i<=17]+[(T(-W/2+.06+i*.125,-D/2,fl+.3),(.118,.05,.6)) for i in(15,16,17)]+[(T(-W/2+.06+i*.125,-D/2,fl+H-.17),(.118,.05,.34)) for i in(15,16,17)]
      +[(T(W/2,-D/2+.06+i*.125,fl+H/2),(.05,.118,H)) for i in range(16)]+[(T(-W/2,-D/2+.06+i*.125,fl+H/2),(.05,.118,H)) for i in range(16)],w1)
    inn=mat('inside','#ffb45e',1.,Emission_Color=lin('#ff9a3c'),Emission_Strength=1.2);boxes('in',[(T(0,-D/2+.3,fl+H/2),(W-.2,.02,H))],inn)
    fr=[(T(-.31+q,-D/2-.04,fl+.6),(.06,.05,1.2)) for q in(0,.62)]+[(T(0,-D/2-.04,fl+1.2),(.7,.05,.07))]+[(T(.81,-D/2-.04,fl+q),(.46,.05,.05)) for q in(.6,1.12)]+[(T(.63+q*.12,-D/2-.03,fl+.86),(.03,.03,.5)) for q in range(4)]
    boxes('frame',fr,w2);boxes('rail',[(T(x,-D/2-.6,fl+.42),(W*.31,.05,.05)) for x in(-.87,.87)]+[(T(sx*(.5+i*.15),-D/2-.6,fl+.22),(.035,.035,.42)) for i in range(6) for sx in(-1,1)],w1)
    boxes('steps',[(T(0,-D/2-.75-i*.17,fl-.16-i*.19),(.72,.17,.045)) for i in range(5)]+[(T(q,-D/2-1.12,fl/2-.02),(.05,.055,1.3),(math.radians(-42),0,0)) for q in(-.36,.36)],w1)
    th=mat('thatch','#8d6c3f',.9);t=NT(th);i=t.n('HairInfo') if False else None;t.col(t.ramp(t.noise(t.obj(),9.),[(.3,'#5f4526'),(.7,'#b08a52')]))
    R=T(-W/2-.4,.0,fl+H+1.15);S=T(W/2+.4,0,fl+H+1.15);thatch('roof1',R,S,T(-W/2-.5,-D/2-.95,fl+H-.08),T(W/2+.5,-D/2-.95,fl+H-.08),th,15000);thatch('roof2',R,S,T(-W/2-.5,D/2+.5,fl+H-.05),T(W/2+.5,D/2+.5,fl+H-.05),th,3000)
    o=tube('ridge',th,4);settube(o,[V(R),V(R).lerp(V(S),.3),V(R).lerp(V(S),.7),V(S)],[.09]*4)
    mesh('gable',[R,T(-W/2-.05,-D/2-.1,fl+H),T(-W/2-.05,D/2,fl+H),S,T(W/2+.05,-D/2-.1,fl+H),T(W/2+.05,D/2,fl+H)],[[0,1,2],[3,4,5]],w1,None,False)
def jar(x,y,s,m):
    pr=[(0,.0),(.12,.0),(.19,.09),(.215,.2),(.185,.32),(.12,.385),(.115,.41),(.145,.43),(.14,.445),(.11,.43),(.1,.38)];N=36;vs=[];z=float(hgt(np.array(x),np.array(y)))
    for r,h in pr:
        for i in range(N): a=2*math.pi*i/N;vs.append((x+s*r*math.cos(a),y+s*r*math.sin(a),z+s*h))
    mesh('jar',vs,[[j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i] for j in range(len(pr)-1) for i in range(N)],m)
def world():
    sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;t=NT.__new__(NT);t.t=nt;t.b=None;bg=nt.nodes['Background']
    g=t.n('TexCoord').outputs['Generated'];x=t.n('SeparateXYZ',{'Vector':g}).outputs
    c=t.ramp(x[2],[(0,'#ffe3b8'),(.06,'#ffd9ab'),(.2,'#b9d8e6'),(.55,'#5fa3d6'),(1,'#3d7fc0')])
    cl=t.noise(t.n('Mapping',{'Vector':g,'Scale':(2.2,2.2,6.5)}).outputs[0],1.6,7.);f=t.math('MULTIPLY',t.ramp(cl,[(.5,0.),(.68,1.)],'EASE'),t.ramp(x[2],[(.03,0.),(.12,1.),(.7,1.),(.9,0.)]))
    t.set(bg.inputs[0],t.mix(t.math('MULTIPLY',f,.85),c,lin('#fff4e4')));bg.inputs[1].default_value=.95
    def sun(d,e,col,ang):
        l=bpy.data.lights.new('sun','SUN');l.energy=e;l.color=lin(col)[:3];l.angle=math.radians(ang);o=link(bpy.data.objects.new('sun',l));o.rotation_euler=(-V(d)).to_track_quat('-Z','Y').to_euler()
    sun((-.62,-.52,.62),3.6,'#ffdca6',3);sun((.75,.75,.45),2.3,'#ffc98a',5)
    # tanah
    n=170;X,Y=np.meshgrid(np.linspace(-9,9,n),np.linspace(-4,14,n));Z=hgt(X,Y)+.006*np.sin(X*23)*np.sin(Y*19)
    gm=mat('ground','#8a6a43',.95);t=NT(gm);o=t.obj();nn=t.noise(o,3.,6.);xx=t.n('SeparateXYZ',{'Vector':o}).outputs
    at=t.n('Attribute',attribute_name='grass').outputs['Fac'];soil=t.ramp(nn,[(.3,'#a07a4c'),(.7,'#cfa673')]);gr=t.ramp(nn,[(.3,'#4a6a26'),(.7,'#7b9038')])
    sand=t.ramp(xx[1],[(0,0.),(1,1.)]);t.col(t.mix(at,soil,gr));t.bump(t.noise(o,38.,5.),.5,.02)
    go=mesh('ground',np.stack([X.ravel(),Y.ravel(),Z.ravel()],1),[[j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] for j in range(n-1) for i in range(n-1)],gm)
    G=lambda x,y:np.clip((np.abs(x-pathx(y))-.42+.09*np.sin(y*5+x*3))/.18,0,1)*np.clip((7.2-y+.4*np.sin(x*2))/.5,0,1)
    a=go.data.attributes.new('grass','FLOAT','POINT');a.data.foreach_set('value',G(X,Y).ravel().astype('f'))
    N=120000;x=rng.uniform(-5,5,N);y=2.6-4.6+rng.random(N)**1.3*9.5;k=rng.random(N)<G(x,y);x,y=x[k],y[k]
    x=x+.0;N=len(x);h=(.05+.07*rng.random(N))*(1+.5*np.sin(x*4)*np.cos(y*3));an=rng.random(N)*6.28;b=np.stack([x,y,hgt(x,y)-.005],1);d=np.stack([np.cos(an),np.sin(an),0*an],1)*(h*.65)[:,None];P=np.stack([b+d*(u*u)+np.array((0,0,1))*(h*u*(1-.25*u))[:,None] for u in(0,.35,.7,1)],1)
    gm=mat('gblade','#6f9436',.6);t=NT(gm);hi=t.n('HairInfo') if hasattr(bpy.types,'ShaderNodeHairInfo') else None
    if hi: t.col(t.mix(hi.outputs['Random'],t.ramp(hi.outputs['Intercept'],[(0,'#38561b'),(1,'#86a63c')]),t.ramp(hi.outputs['Intercept'],[(0,'#4c5f1e'),(1,'#c2b04c')])))
    GR[1]=P.copy();GR[0]=strands('grass',P,np.array([.0036,.0033,.0024,.0006])[None]*np.ones((N,1)),gm)
    # bunga
    fl=[mat('f%d'%i,c,.6) for i,c in enumerate(('#fff6e8','#ffcf3f','#e8553f'))];Pi,F=ico()
    for i in range(46):
        a=rng.uniform(-3,3);yy=rng.uniform(-.8,5.5)
        if abs(a-pathx(yy))<.62: continue
        z=float(hgt(np.array(a),np.array(yy)))+.12+.05*rng.random();c=fl[i%3];q=[]
        vs=np.vstack([Pi*np.array((.017,.017,.006))+np.array((a+.02*math.cos(j*1.257),yy-.004+.012*math.sin(j*1.257),z+.02*math.sin(j*1.257))) for j in range(5)]);mesh('fl',vs,[[v+j*len(Pi) for v in f] for j in range(5) for f in F],c);mesh('fc',Pi*.009+np.array((a,yy-.012,z)),F,fl[1] if i%3!=1 else fl[2])
    # laut
    sm_=mat('sea','#2f97a0',.12,Specular_IOR_Level=.6);t=NT(sm_);o=t.obj();yy=t.n('SeparateXYZ',{'Vector':o}).outputs[1];t.col(t.ramp(t.math('DIVIDE',yy,60.),[(.13,'#bfeadb'),(.17,'#55c2bb'),(.4,'#2a8fa8'),(1,'#5fa9bd')]))
    mp=t.n('Mapping',{'Vector':o,'Scale':(1.2,3.5,1)});SEA.append(mp);nz=t.n('TexNoise',{'Vector':mp.outputs[0],'Scale':2.,'Detail':4.},noise_dimensions='4D');SEA.append(nz);wv=nz.outputs[0];t.bump(wv,.35,.08);mesh('sea',[(-60,8,-.3),(60,8,-.3),(60,130,-.3),(-60,130,-.3)],[[0,1,2,3]],sm_)
    # bukit berkabut
    for j,(yy,h,c) in enumerate(((70,9,'#8fb7bd'),(48,5.2,'#6fa08f'))):
        xs=np.linspace(-60,60,200);pf=h*(.45+.35*np.sin(xs*.07+j*2)+.18*np.sin(xs*.19+j)+.05*np.sin(xs*.9));pf=np.maximum(pf*(1 if j==0 else np.clip(np.abs(xs-4)/22,0,1)),-.4)
        hm=mat('hill%d'%j,c,1.,Emission_Color=lin(c),Emission_Strength=.35);n=len(xs);mesh('hill',[(a,yy,-.4) for a in xs]+[(a,yy+4,b) for a,b in zip(xs,pf)],[[i,i+1,n+i+1,n+i] for i in range(n-1)],hm)
    tr=wood('trunk','#6b5644','#a08a70',(2,2,22));lf=(mat('leaf','#5f8f2e',.45,Transmission_Weight=0.),mat('stem','#9aa04a',.6))
    t=NT(lf[0]);t.col(t.ramp(t.noise(t.obj(),2.5),[(.3,'#3f7424'),(.7,'#93ab3f')]))
    palm(1.75,4.6,3.5,-.55,1,tr,lf);palm(2.75,5.9,4.3,.5,2,tr,lf);palm(-4.2,7,4.4,.7,3,tr,lf);palm(4.4,3.4,3.7,-.3,4,tr,lf)
    house(-2.15,4.3);cm=mat('clay','#a4572f',.65);NT(cm).bump(NT(cm).noise(NT(cm).obj(),18.),.3,.02);jar(-.72,2.25,1.05,cm);jar(-1.12,2.05,.75,cm)
    bm=wood('bamboo','#b89a4e','#d8c077',(4,4,8))
    for i in range(7):
        x=.95+i*.36;y=2.7+.05*i;z=float(hgt(np.array(x),np.array(y)));o=tube('bp',bm,3);settube(o,[(x,y,z-.05),(x+.01,y,z+.35),(x,y,z+.62+.04*math.sin(i*3))],[.026]*3)
    for q in(.24,.48): o=tube('br',bm,3);settube(o,[(.8,2.66,q),(2,2.8,q+.02),(3.25,2.98,q+.03)],[.02]*3)
    # perahu
    hb=wood('hull','#8c3b26','#b5532f',(8,2,8));vs=[];n=24
    for i in range(n+1):
        u=i/n*2-1;wd=.42*(1-abs(u)**2.4)+.015;sh=.32+.42*abs(u)**3
        for k in range(9): a=math.pi*k/8;vs.append((1.0+u*1.75,9.2+wd*math.cos(a),-.22+sh-(sh+.02)*math.sin(a)**.7*(1-.5*abs(u)**4)))
    o=mesh('boat',vs,[[i*9+k,i*9+k+1,(i+1)*9+k+1,(i+1)*9+k] for i in range(n) for k in range(8)],hb);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.04
    s=mat('sail','#f1dfb8',.9);mp=tube('mast',bm,3);settube(mp,[(1,9.2,-.2),(1,9.2,1),(1,9.2,2.5)],[.035]*3)
    vs=[(1.02+u*1.15*(1-v*.9)-.1*v,9.2-.28*math.sin(math.pi*u)*math.sin(math.pi*(v*.8+.1)),.45+v*1.95+.25*u) for v in np.linspace(0,1,10) for u in np.linspace(0,1,10)];mesh('sail',vs,[[j*10+i,j*10+i+1,j*10+i+11,j*10+i+10] for j in range(9) for i in range(9)],s)

def anim(t):
    """angin di rumput & daun, ombak di laut"""
    g=lambda x,y:.6*math.sin(t*1.7-x*1.1-y*.6)+.4*math.sin(t*2.9-x*2.3+y)+.35*math.sin(t*.7)
    P=GR[1];x,y=P[:,0,0],P[:,0,1];w=.55*np.sin(t*2.1-x*2.2-y*1.3)+.3*np.sin(t*4.3-x*5.1+y*3)+.4*np.sin(t*.8)+.15;h=(P[:,-1,2]-P[:,0,2]);Q=P.copy()
    for k,u in enumerate((0,.12,.5,1.)): Q[:,k,0]+=w*h*.30*u;Q[:,k,2]-=np.abs(w)*h*.05*u
    c=GR[0].data;c.attributes['position'].data.foreach_set('vector',Q.astype('f').ravel());c.update_tag()
    for o,sd in PALM: a=sd*1.7;o.rotation_euler=(.018*math.sin(t*1.3+a),.034*math.sin(t*1.05+a)+.012*math.sin(t*2.7+a),.03*math.sin(t*.9+a))
    SEA[0].inputs['Location'].default_value=(t*.10,-t*.32,0);SEA[1].inputs['W'].default_value=t*.25
