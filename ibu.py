from kit import *
from boy import *
class Ibu(Boy):
    TINGGI=1.30;KEP=.80;KZ=.452;LEHER=.80;LIP='#a8443a';SLV=[.034,.044,.0445,.041,.037,.034,.032,.033,.034]
    FACE=[('s',(0,0,.02),(.194,.187,.196)),('s',(0,-.03,-.07),(.152,.145,.125)),('s',(.082,-.095,-.058),(.072,.072,.068)),('s',(-.082,-.095,-.058),(.072,.072,.068)),('s',(0,-.105,-.142),(.052,.056,.045)),('s',(.076,-.055,-.098),(.078,.088,.066)),('s',(-.076,-.055,-.098),(.078,.088,.066)),('s',(.045,-.098,-.112),(.062,.066,.056)),('s',(-.045,-.098,-.112),(.062,.066,.056)),
      ('s',(0,-.190,-.022),(.022,.028,.021)),('s',(.016,-.180,-.027),(.013,.014,.012)),('s',(-.016,-.180,-.027),(.013,.014,.012)),('s',(.194,.012,-.012),(.018,.032,.046),(0,.25,-.35)),('s',(-.194,.012,-.012),(.018,.032,.046),(0,-.25,.35))]
    def hair(s):
        m=mat('hairI','#1b110d',.36,Specular_IOR_Level=.5);cap=mat('capI','#120a08',.8);gold=mat('gold','#d9a441',.28,Metallic=1.)
        n=34000;u=rng.random(n)*2-1;a=rng.random(n)*2*math.pi;q=np.sqrt(1-u*u);d=np.stack([q*np.cos(a),q*np.sin(a),u],1);fr=-d[:,1]
        def line(fr,x): return np.where(fr>.25,.60-.10*np.abs(x)*(fr>.25)+.03*(1-np.clip(np.abs(x)*4,0,1)),np.where(fr>-.12,.08+.50*np.clip((fr+.12)/.37,0,1),-.50))
        d=d[d[:,2]>line(fr,d[:,0])];B=np.array((0,.93,.36));B/=np.linalg.norm(B);E=np.array((.1965,.1895,.1985));C=np.array((0,0,.02));om=np.arccos(np.clip(d@B,-1,1));k=om>.12;d,om=d[k],om[k];L=np.minimum(om,.95)[:,None]
        T=B-d*(d@B)[:,None];T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;h=.002+.006*rng.random(len(d));P=[]
        for i in range(8):
            v=i/7;g=d*np.cos(L*v)+T*np.sin(L*v);P.append(g*E*(1+(h*np.sin(math.pi*min(1,v*1.0+.05))/.19+.012*np.sin(d[:,0]*24+om*2)*.35)[:,None])+C)
        strands('hairI',np.stack(P,1),np.linspace(1,.55,8)[None]*np.full((len(d),1),.0013),m,s.head)
        V0,F=ico();lp=lambda v:v[2]>float(line(np.array(-v[1]),np.array(v[0])))+.03
        mesh('capI',V0*np.array((.1955,.1885,.1975))+C,[f for f in F if all(lp(V0[i]) for i in f)],cap,s.head)
        # sanggul: untaian melingkar pada elipsoid
        bc=np.array((0,.205,.075));br=np.array((.088,.062,.080));mesh('sg',V0*br*.97+bc,F,cap,s.head);N=6500;lat=rng.uniform(-1.25,1.25,N);ph=rng.random(N)*6.283;ln=.9+.7*rng.random(N);P=[]
        for i in range(9):
            v=i/8;b=ph+ln*v;l=lat+.35*np.sin(b*1.+lat*2)*.5;y=np.sin(l);c=np.cos(l);w=1.+.035*np.sin(lat*9+b*1.5)+.012*np.sin(math.pi*v)
            P.append(np.stack([c*np.cos(b),y,c*np.sin(b)],1)*br*w[:,None]+bc)
        strands('sgh',np.stack(P,1),np.full((N,9),.0013),m,s.head)
        o=tube('pin',gold,3,s.head,3);settube(o,[(-.105,.20,.125),(0,.205,.15),(.112,.19,.165)],[.004,.004,.004]);mesh('pb',V0*.013+np.array((.118,.188,.168)),F,gold,s.head)
        for x in(-1,1): mesh('ant',V0*np.array((.009,.009,.012))+np.array((x*.200,-.004,-.066)),F,gold,s.head)
        s.batik=batik(W=('#3a2416','#e6cfa0','#8a5a2e','#40281a'));s.plain=mat('stagen','#7d2f35',.7,Sheen_Weight=.4);NT(s.plain).bump(NT(s.plain).noise(NT(s.plain).obj(),40.),.4,.01)
    def cloth(s):
        def kebaya(nm):
            m=mat(nm,'#2f7f78',.62,Sheen_Weight=.35);t=NT(m);o=t.obj();v=t.n('TexVoronoi',{'Vector':t.n('Mapping',{'Vector':o,'Scale':(24,24,24)}).outputs[0],'Scale':1.});v.inputs['Randomness'].default_value=.55;d=v.outputs[0]
            vs=t.n('VectorMath',operation='SUBTRACT');t.set(vs.inputs[0],t.n('Mapping',{'Vector':o,'Scale':(24,24,24)}).outputs[0]);t.set(vs.inputs[1],v.outputs['Position']);q=t.n('SeparateXYZ',{'Vector':vs.outputs[0]}).outputs
            pet=t.math('ADD',1.,t.math('MULTIPLY',t.math('COSINE',t.math('MULTIPLY',t.math('ARCTAN2',q[2],q[0]),5.)),.34));d2=t.math('DIVIDE',d,pet)
            c=t.ramp(d2,[(0,'#f2d27a'),(.09,'#f6c9b8'),(.20,'#e58d84'),(.29,'#c9655f'),(.32,'#2c7a74'),(1,'#26706b')],'CONSTANT');t.bump(t.math('ADD',t.noise(o,13.,2.),t.math('MULTIPLY',d,-.25)),.45,.018);return m,t,c
        m,t,c=kebaya('kebaya');x=t.n('SeparateXYZ',{'Vector':t.obj()}).outputs
        lim=t.math('MULTIPLY',t.math('SUBTRACT',x[2],.150),.56);inV=t.math('MULTIPLY',t.math('LESS_THAN',t.math('ABSOLUTE',x[0]),lim),t.math('LESS_THAN',x[1],0.));t.col(t.mix(inV,c,lin('#b9754a')))
        m2,t2,c2=kebaya('kebaya2');t2.col(c2);s.lurik2=m2
        tb=blob('torsoI',[('s',(0,.005,-.005),(.112,.092,.10)),('s',(0,.0,.07),(.112,.092,.10)),('s',(.045,-.035,.125),(.066,.062,.06)),('s',(-.045,-.035,.125),(.066,.062,.06)),('s',(0,.005,.20),(.108,.078,.072)),('s',(.103,.008,.2),(.047,.048,.045)),('s',(-.103,.008,.2),(.047,.048,.045)),('s',(0,.012,.25),(.058,.055,.03)),('s',(0,.005,-.07),(.128,.104,.05))],.008,10,m,s.chest,1)
        bv=BVHTree.FromPolygons([v.co for v in tb.data.vertices],[p.vertices[:] for p in tb.data.polygons]);tr=mat('brokat','#e3b659',.45,Sheen_Weight=.3);V0,F=ico()
        def hit(x,z):
            for g in range(20):
                h=bv.ray_cast(V((x,-1,z-g*.003)),V((0,1,0)))[0]
                if h: return h
            return V((x,-.06,z))
        for sx in(-1,1):
            o=tube('trim',tr,9,s.chest,3);Z=np.linspace(.258,.150,9);settube(o,[hit(sx*max(0,(z-.150)*.56),z)+V((0,-.001,0)) for z in Z],[.0062]*9)
        o=tube('trim2',tr,7,s.chest,3);settube(o,[hit(0,z)+V((0,-.001,0)) for z in np.linspace(.150,-.07,7)],[.0055]*7)
        gold=bpy.data.materials['gold']
        for z in(.135,.085,.035): mesh('bros',V0*np.array((.011,.006,.011))+np.array(hit(0,z))+np.array((0,-.005,0)),F,gold,s.chest)
        s.pant=mat('pantI','#40281a',.9);s.sarN=(96,22);n,k=s.sarN;fs=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(k) for i in range(n)]
        s.sar=mesh('jarik',[(0,0,0)]*(n*(k+1)),fs,s.batik,s.hip);setuv(s.sar,lambda p,v:((((v%n) if not((v%n)==0 and p%n==n-1) else n)-n/4)/n*2*math.pi*.135*17.8,(v//n)/k*.43*17.8))
        q=s.sar.modifiers.new('s','SOLIDIFY');q.thickness=.006
        o=tube('stagen',s.plain,25,s.hip,4);settube(o,[(.121*math.cos(a),.004+.100*math.sin(a),.048) for a in np.linspace(0,2*math.pi,25)],[.013]*25)
    def limbs(s):
        super().limbs()
        for o in s.pnt: o.hide_render=True
    def setsar(s,sw,swy,kl=0,kr=0):
        n,k=s.sarN;co=[]
        for j in range(k+1):
            v=j/k;rx=lerp(.124,.142,sm(0,.28,v))-.030*sm(.28,1,v);ry=lerp(.103,.122,sm(0,.28,v))-.020*sm(.28,1,v)
            for i in range(n):
                a=2*math.pi*i/n;x,y=math.cos(a),math.sin(a);w=math.exp(-((x-.25)/.22)**2)*max(0,-y);fo=.0065*math.sin(x*62)*w*sm(.02,.3,v)+.004*math.sin(a*5+1)*v
                co.append(((rx+fo)*x+sw*v*v,(ry+fo*1.4)*y+swy*v*v+.004,.050-.425*v))
        s.sar.data.vertices.foreach_set('co',np.array(co,'f').ravel());s.sar.data.update()
    def setleg(s,k,foot,pitch,yaw=0.):
        super().setleg(k,foot,pitch,yaw);p=s.leg[k].data.splines[0].points;a=p[0].co.to_3d();b=s.foot[k].matrix_local@V((0,.02,.072));a.x*=.6;settube(s.leg[k],[a.lerp(b,i/12) for i in range(13)],[.030]*8+[.028,.027,.0265,.0265,.0265])
