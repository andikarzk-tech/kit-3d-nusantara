"""Latar Deutscheasy: studio(cerah), kelas, kota. Doni berdiri di titik nol menghadap -y."""
from kit import *;import random
def bahan(n,h,r=.8,no=0.,sk=8.,**k):
    m=mat(n,h,r,**k)
    if no: t=NT(m);t.col(t.mix(t.math('MULTIPLY',t.noise(t.obj(),sk),no),lin(h),tuple(c*.55 for c in lin(h)[:3])+(1,)))
    return m
def kotak(c,u,m,rz=0.,bv=.012,ind=None):
    x,y,z=[q/2 for q in u];vs=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)];o=mesh('ktk',vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,ind,False);o.location=c;o.rotation_euler=(0,0,rz)
    if bv: b=o.modifiers.new('b','BEVEL');b.width=min(bv,min(u)*.3);b.segments=2
    return o
def bola(c,r,m,ind=None,sk=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=c);o=bpy.context.object;o.scale=sk;o.data.materials.append(m);bpy.ops.object.shade_smooth();o.parent=ind;return o
def silinder(c,r,h,m,rot=(0,0,0),bv=.01,n=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=c,rotation=rot);o=bpy.context.object;o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=bv;b.segments=3;b.limit_method='ANGLE'
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return o
def cincin(c,r,q,m,rot=(math.pi/2,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=q,major_segments=64,minor_segments=20,location=c,rotation=rot);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def dunia(h,k):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin(h);b.inputs[1].default_value=k
def area(p,e,s,c,ke=(0,0,.75)):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;l.color=lin(c)[:3];o=link(bpy.data.objects.new('a',l));o.location=p;o.rotation_euler=(V(ke)-V(p)).to_track_quat('-Z','Y').to_euler();return o
def lampu_doni(k=1.): area((-1.7,-2.6,2.4),66*k,1.5,'#ffeedb');area((2.2,-1.9,1.5),14*k,2.,'#ffe8cf');area((1.2,1.0,2.7),52*k,.8,'#fff8ec')
def studio():
    dunia('#dff1f7',.55);m=bahan('lt','#4fa9c4',.95);X=7.;pr=[(-6.,-.09)]+[(1.9+1.1*math.sin(a),1.01-1.1*math.cos(a)) for a in np.linspace(0,math.pi/2,14)]+[(3.,8.)]
    mesh('lt',[(x,y,z) for y,z in pr for x in(-X,X)],[[2*i,2*i+1,2*i+3,2*i+2] for i in range(len(pr)-1)],m)
    putih=bahan('pt','#fbf3df',.6);kn=bahan('kn','#f2b01e',.5);mr=bahan('mr','#d8452f',.5);ht=bahan('ht','#26262b',.5)
    silinder((0,0,-.045),.62,.09,putih,bv=.02);silinder((0,1.55,.98),.86,.08,putih,(math.pi/2,0,0),.02);cincin((0,1.52,.98),.98,.022,kn)
    bola((-.78,.75,.10),.17,mr);bola((.86,.85,.02),.10,kn);cincin((.80,1.15,.28),.17,.05,ht,(1.2,.3,.5));bola((.74,1.35,2.15),.12,mr);bola((-.80,1.35,2.42),.16,kn);kotak((-.70,1.1,.06),(.22,.22,.22),kn,.5,.03)
    lampu_doni(1.)
def kelas():
    dunia('#fff3df',.50);dd=bahan('dd','#8fc7bd',.9,.12,3.);kayu=bahan('ky','#b57a45',.6,.35,(6.));tua=bahan('kt','#7c4e2b',.6,.3,6.);putih=bahan('pt','#f7f0e2',.7)
    for i in range(-14,15): kotak((i*.20,0,-.02),(.196,7,.04),bahan(f'l{i%4}',('#c08a55','#b87f4b','#c69361','#b07743')[i%4],.45,.25,5.),0,.003)
    kotak((0,2.1,2.),(8,.1,5),dd,0,0);kotak((0,2.03,.07),(8,.05,.16),putih);kotak((0,2.03,.62),(8,.04,.05),putih)
    pp=mat('papan','#25493e',.9);t=NT(pp);t.col(t.mix(t.math('MULTIPLY',t.noise(t.obj(),2.5,4.),.35),lin('#25493e'),lin('#4b7466')));kotak((-.13,2.02,2.03),(1.62,.03,1.12),pp,0,0)
    for c,u in(((-.13,2.0,2.62),(1.76,.07,.07)),((-.13,2.0,1.44),(1.76,.07,.07)),((-.975,2.0,2.03),(.07,.07,1.2)),((.715,2.0,2.03),(.07,.07,1.2)),((-.13,1.94,1.42),(1.66,.14,.03))): kotak(c,u,kayu)
    for i,h in enumerate(('#ffffff','#f6d04d','#ef8d7b')): silinder((-.45+i*.13,1.92,1.445),.011,.09,bahan('kp'+str(i),h,.9),(0,math.pi/2,0),.002,16)
    # rak buku kiri dan kanan
    r=random.Random(4);W=('#d8452f','#f2b01e','#2f6fa8','#3a8f6a','#8a4f9e','#e07a3f','#f3e7cf','#26262b')
    for sx in(-1,1):
        x0=sx*.98
        for z in(.0,.36,.72): kotak((x0,1.80,z+.02),(.78,.30,.035),kayu)
        for e in(-1,1): kotak((x0+e*.385,1.80,.37),(.035,.30,.74),kayu)
        for z in(.04,.40):
            x=x0-.34
            while x<x0+.30:
                w=r.uniform(.030,.058);h=r.uniform(.20,.29);kotak((x+w/2,1.76+r.uniform(0,.03),z+h/2),(w*.93,.19,h),bahan('bk'+str(r.randrange(8)),W[r.randrange(8)],.7),0,.004);x+=w+(r.random()<.12)*.03
    bola((-.90,1.74,1.00),.150,bahan('laut','#3b86bd',.35));cincin((-.90,1.74,1.00),.172,.010,tua,(1.2,.4,0));silinder((-.90,1.74,.79),.075,.03,tua);silinder((-.90,1.74,.83),.015,.06,tua)
    silinder((.92,1.74,.82),.085,.17,bahan('pot','#d8693f',.8),bv=.012);g=bahan('daun','#3f8f4c',.6)
    for i in range(16):
        a=i*2.4;q=.10+.09*r.random();o=bola((.92+q*math.cos(a)*.8,1.74+q*math.sin(a)*.6,1.0+.13*r.random()+.02*(i%5)),.075,g,None,(.55,.18,1.3));o.rotation_euler=(.9*math.sin(a),.9*math.cos(a),a)
    # bendera segitiga
    for i in range(13):
        x=-1.5+i*.25;z=2.98-.10*math.cos((x)*1.1);mesh('bd',[(x-.085,1.9,z),(x+.085,1.9,z),(x,1.9,z-.17)],[(0,1,2)],bahan('b'+str(i%3),('#26262b','#d5302b','#f4c02a')[i%3],.8),None,False)
    lampu_doni(.95);area((-2.6,.4,2.6),70,1.1,'#ffe9c4',(.4,2.,1.2))
def rumah(x,y,w,h,g,cat,rz=0.,seed=1):
    r=random.Random(seed);I=link(bpy.data.objects.new('rm',None));I.location=(x,y,0);I.rotation_euler=(0,0,rz);dd=bahan('cat'+cat,cat,.95,.12,3.);by=bahan('balok','#4e3020',.8,.3,8.);kc=mat('kaca','#5f8fae',.12);pt=bahan('kus','#f5efe0',.6);gt=bahan('genteng','#b4492f',.8,.35,14.);bt=bahan('batu','#a79c8e',.95,.3,7.);D=.6
    b=w/2;mesh('dd',[(-b,0,0),(b,0,0),(b,0,h),(0,0,h+g),(-b,0,h),(-b,D,0),(b,D,0),(b,D,h),(0,D,h+g),(-b,D,h)],[(0,1,2,3,4),(1,6,7,2),(0,4,9,5),(5,9,8,7,6)],dd,I,False);kotak((0,-.015,.09),(w+.03,.05,.18),bt,0,.01,I)
    def balok(a,c,t=.055): a,c=V((a[0],-.018,a[1])),V((c[0],-.018,c[1]));o=kotak((a+c)/2,((c-a).length+t*.6,.045,t),by,0,.006,I);o.rotation_euler=(0,-math.atan2((c-a).z,(c-a).x),0)
    lt=(.95,.95+(h-.95)*.5,h) if h>2 else (.95,h)
    for z in lt: balok((-b,z),(b,z),.065)
    n=4;X=[-b+.03+i*(w-.06)/n for i in range(n+1)]
    for x1 in X: balok((x1,.18),(x1,h))
    for z0,z1 in zip(lt[:-1],lt[1:]): balok((X[0],z0),(X[1],z1),.045);balok((X[4],z0),(X[3],z1),.045)
    for s in(-1,1): balok((s*b,h),(0,h+g),.06);balok((s*b*.5,h),(s*b*.5,h+g*.5),.05);balok((s*b*.5,h),(0,h+g*.55),.045)
    balok((0,h),(0,h+g),.05)
    for s in(-1,1):
        L=math.hypot(b,g);a=math.atan2(g,b);o=kotak((s*(b/2+.03),D/2-.03,h+g/2+.03),(L+.16,D+.22,.055),gt,0,.01,I);o.rotation_euler=(0,s*a,0)
    def jendela(cx,cz,q=.24,v=.33,bunga=True,daun=True):
        kotak((cx,-.02,cz),(q,.03,v),kc,0,0,I)
        for dx in(-q/2,0,q/2): kotak((cx+dx,-.04,cz),(.022,.03,v),pt,0,.004,I)
        for dz in(-v/2,.03,v/2): kotak((cx,-.04,cz+dz),(q+.02,.03,.022),pt,0,.004,I)
        if daun:
            dn=bahan('dn'+str(seed%3),('#3f7f63','#b0432f','#3b6a94')[seed%3],.7)
            for s in(-1,1): kotak((cx+s*(q/2+.062),-.035,cz),(.10,.025,v+.02),dn,0,.006,I)
        if bunga:
            kotak((cx,-.10,cz-v/2-.045),(q+.06,.09,.06),by,0,.008,I)
            for i in range(9): bola((cx-q/2+i*q/8,-.11+.02*(i%2),cz-v/2+.012+.018*(i%3)),.028,bahan('bg'+str(i%3),('#e2402f','#f48fae','#3f8f4c')[i%3],.8),I)
    for z0,z1 in zip(lt[:-1],lt[1:]):
        for cx in(X[1]+X[2])/2,(X[2]+X[3])/2: jendela(cx,(z0+z1)/2+.02,min(.24,w/n*.60),.32,True,False)
    jendela(0,h+g*.28,.16,.20,False,False);pd=bahan('pintu'+str(seed%2),('#2f5d50','#7a3324')[seed%2],.6)
    kotak((-w*.24,-.03,.47),(.34,.05,.78),pd,0,.01,I);kotak((-w*.24,-.045,.87),(.40,.05,.05),by,0,.006,I);bola((-w*.24+.11,-.07,.46),.017,bahan('kng','#e3b23c',.3,Metallic=1.),I);jendela(w*.24,.55,.36,.42,True,True)
def kota():
    dunia('#6fb7ef',1.0);j=bahan('jl','#a89a88',.95)
    kotak((0,2,-.05),(14,16,.1),j,0,0);r=random.Random(2);bm=[bahan('bt'+str(i),h,.9) for i,h in enumerate(('#a39585','#b3a694','#968877','#bcae9b'))];vs=[[] for _ in bm];fs=[[] for _ in bm]
    for a in range(-22,23):
        for b in range(-12,34):
            k=r.randrange(4);x=a*.105+(b%2)*.052+r.uniform(-.006,.006);y=b*.098;w,d=.046,.043;z=.004+r.uniform(0,.006);q=len(vs[k]);vs[k]+=[(x-w,y-d,0),(x+w,y-d,0),(x+w,y+d,0),(x-w,y+d,0),(x-w*.8,y-d*.8,z),(x+w*.8,y-d*.8,z),(x+w*.8,y+d*.8,z),(x-w*.8,y+d*.8,z)];fs[k]+=[(q+4,q+5,q+6,q+7),(q,q+1,q+5,q+4),(q+1,q+2,q+6,q+5),(q+2,q+3,q+7,q+6),(q+3,q,q+4,q+7)]
    for k in range(4): mesh('batu',vs[k],fs[k],bm[k],None,False)
    rumah(-1.02,2.9,1.36,2.05,.95,'#f3e3c0',.10,1);rumah(.52,3.15,1.40,2.35,.95,'#e9b99a',0,2);rumah(1.98,2.9,1.36,1.95,.95,'#c5d9dd',-.12,3);rumah(-2.45,2.7,1.36,2.2,.9,'#e8cf93',.2,5)
    bs=bahan('besi','#22262b',.45);X,Y=.86,1.75;silinder((X,Y,.95),.022,1.9,bs,bv=.003,n=20);silinder((X,Y,.06),.06,.12,bs,n=20);km=mat('nyala','#ffe3a3',.4,Emission_Strength=1.2);km.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=lin('#ffd98a');kotak((X,Y,2.02),(.13,.13,.20),km,0,.01);kotak((X,Y,2.14),(.18,.18,.035),bs);kotak((X,Y,1.91),(.15,.15,.02),bs)
    pt=bahan('pot','#b9603a',.8);g=bahan('daun','#3f8a48',.7);
    silinder((-.86,1.55,.11),.12,.22,pt,bv=.015)
    for i in range(26): a=i*2.4;q=.15*math.sqrt(r.random());bola((-.86+q*math.cos(a),1.55+q*math.sin(a),.30+.16*r.random()),.062,g if i%4 else bahan('mr2','#e2402f',.8))
    s=bpy.data.lights.new('s','SUN');s.energy=3.4;s.angle=.12;s.color=lin('#ffe2b4')[:3];o=link(bpy.data.objects.new('s',s));o.rotation_euler=(math.radians(48),0,math.radians(-34));area((-1.5,-2.7,2.0),62,1.6,'#ffeed6');area((1.2,1.0,2.7),34,.8,'#fff8ec')
LATAR=dict(studio=studio,kelas=kelas,kota=kota)
def kamera(co,nama,jarak):
    c=co.data
    if nama!='studio': c.dof.use_dof=True;c.dof.focus_distance=jarak-.12;c.dof.aperture_fstop={'kelas':1.0,'kota':.75}[nama]
