"""Gerak Doni 3D dari garis waktu Deutscheasy.
python doni_gerak.py garis.json W H SPP awal-akhir OUT [langkah]"""
import sys,os,json,math,bisect;from kit import *;from mathutils import Euler;import doni,rset,latar_de
G=json.load(open(sys.argv[1]));W,H,SPP=map(int,sys.argv[2:5]);A,Z=map(int,sys.argv[5].split('-'));OUT=sys.argv[6];LK=int(sys.argv[7]) if len(sys.argv)>7 else 1;FPS=G['fps'];os.makedirs(OUT,exist_ok=True)
L=G['baris'];rn=np.random.default_rng(G.get('no',0)+3)
mul=lambda x:max(0.,min(1.,x))
def ease(x): x=mul(x);return x*x*x*(x*(6*x-15)+10)
def pegas(x):
    if x<=0: return 0.
    if x>=1.6: return 1.
    return 1-math.exp(-5.6*x)*(math.cos(5.2*x)+.55*math.sin(5.2*x))
# ---------- susun akting: daftar (waktu mulai, pose, arah badan)
GANTI=dict(jelas='jelas2',jelas2='jelas',aha='jelas',semangat='jelas',pinggang='jelas')
P=[(-9.,'santai',0.)];yw=[.10,-.10,.05,-.06,.12]
for i,l in enumerate(L):
    a,z,ps=l['a'],l['z'],l['pose'];y=yw[i%5]
    if l['jenis']=='u':
        de=next(k[0] for k in l['kata'] if k[3]=='de');P+=[(a-.10,'tunjuk',y),(de-.12,'jelas2',0.),(l['ucap']+.02,'dengar',.10),(z-.62,'jempol',.05)];continue
    if l.get('salah'): P+=[(a-.10,'jelas',y),(l['bicara_z']-.12,'salah',0.)];continue
    P.append((a-.10,ps,y))
    if l['jenis']=='z': P.append((a+(z-a)*.55,'lambai' if ps!='lambai' else 'jempol2',-.06))
    elif l.get('bicara_z',z)-a>2.7 and ps in GANTI: P.append((a+(l['bicara_z']-a)*.52,GANTI[ps],-y*.6))
T0=[p[0] for p in P]
# ---------- jalur suara per frame
N=G['frame'];E=np.zeros(N+40);VW=dict(A=(.050,.026,.45),E=(.056,.014,.70),O=(.028,.025,.05),U=(.022,.015,.0),M=(.043,.0015,.45));MU=np.zeros((N+40,3));BC=np.zeros(N+40)
for l in L:
    f0=round(l['a']*FPS)
    for j,(b,v) in enumerate(l['mulut']):
        if f0+j<len(E): E[f0+j]=b;w,o,s=VW[v];MU[f0+j]=(w*(.80+.20*b),.0015+o*b**.75,s);BC[f0+j]=1.
kr=lambda x,k:np.convolve(np.pad(x,len(k)//2,'edge'),k,'valid')
BC=kr(BC,np.ones(5)/5);isi=MU[:,0]>0
for q in range(3):
    MU[:,q]=np.interp(np.arange(len(E)),np.flatnonzero(isi),MU[isi,q]) if isi.any() else 0
MU[:,0]=kr(MU[:,0],[.25,.5,.25]);MU[:,1]=kr(MU[:,1],[.18,.64,.18]);MU[:,2]=kr(MU[:,2],[.25,.5,.25])
AK=kr(E,np.hanning(13)/np.hanning(13).sum())
KATA=[k for l in L for k in l['kata']];KT=[k[0] for k in KATA]
def tekan(t):
    """anggukan kecil di tiap kata panjang"""
    s=0.
    for k in KATA[max(0,bisect.bisect(KT,t)-4):bisect.bisect(KT,t)+1]:
        if len(k[2])>4: u=(t-k[0]-.02)/.34;s+=math.sin(math.pi*u)**2 if 0<u<1 else 0
    return min(1.,s)
KD=[1.1]
while KD[-1]<G['durasi']: KD.append(KD[-1]+rn.uniform(1.9,3.6))
KD+=[p[0]+.05 for p in P[1:]][::2];KD=sorted(KD);KD=[k for i,k in enumerate(KD) if i==0 or k-KD[i-1]>.7]
def kedip(t):
    for k in KD:
        u=(t-k)/.21
        if 0<u<1: return math.sin(math.pi*u)**.7
    return 0.
def basis(palm,hd): d=V(hd).normalized();n=V(palm);n=(n-d*n.dot(d)).normalized();x=(-n).cross(d).normalized();return M((x,-n,d)).transposed().to_quaternion()
def keadaan(n,yaw):
    a,c,kp,al,sd,bk,sy,mt,ml=doni.POSE[n];R=[]
    for k,q in((0,a),(1,c)): p,s,pl,b,h=doni.lengan(q,k);R.append((V(p),V(s).normalized(),basis(pl,h),b))
    return dict(w=np.array([*kp,al,sd,bk,sy,*mt,*ml,yaw],float),l=R)
S={(n,y):keadaan(n,y) for _,n,y in P}
def campur(p,q,u,t):
    kb=ease(u/.42);R=[]
    for k in(0,1):
        a,b=p['l'][k],q['l'][k];v=u-(.05 if k==0 else .02);s=pegas(v/.62);e=mul(s);jr=(b[0]-a[0]).length;x=a[0].lerp(b[0],s) if s<=1 else b[0]+(b[0]-a[0])*(s-1)*.6
        x=x+V(((-1,1)[k]*.22,-.20,0))*jr*math.sin(math.pi*e)*.55;R.append((x,a[1].lerp(b[1],e),a[2].slerp(b[2],ease(v/.40)),b[3] if v>.15 else a[3]))
    return dict(w=p['w']+(q['w']-p['w'])*kb,l=R)
def cam_h(i): j=L[i]['jenis'];return 2.42 if j in 'hz' else (2.00,2.18,1.90)[i%3]
def bingkai(b,co,f):
    t=f/FPS;i=max(0,bisect.bisect_right(T0,t)-1);s=S[P[max(0,i-2)][1:]] if i>1 else S[P[0][1:]]
    for j in range(max(1,i-1),i+1): s=campur(s,S[P[j][1:]],t-P[j][0],t)
    w=[float(x) for x in s['w']];n=P[i][1];u=t-P[i][0];ak=float(AK[f]);tk=float(tekan(t));ba=float(BC[f]);g=math.sin
    kp=[w[0]+.075*tk*ba+.018*g(t*1.7),w[1]+.030*g(t*1.15+1)+.03*ba*g(t*3.1),w[2]+.045*g(t*.83)+.05*ba*g(t*2.2+.6)]
    mx,mz=w[7],w[8]
    if n in('tunjuk','aha','jelas','dengar'): q=1-ease((u-.85)/.3);mx*=q;mz*=q
    if n in('bingung','mikir'): mx+=.06*g(t*1.9)
    if n=='salah': kp[2]+=.20*g(u*11)*math.exp(-u*1.1)
    rm=np.array(w[9:12]);sp=MU[f].copy();sp[2]=.45*sp[2]+.55*rm[2];m=rm*(1-ba)+sp*ba
    if n=='dengar' and ba<.2: m[1]*=.4
    lg=[]
    for k in(0,1):
        p,pl,R,h=s['l'][k];p=p.copy();sx=(-1,1)[k];nm=doni.POSE[n][k];r=ease((u-.18)/.25)
        if nm in('jelas','jempol','tunjuk'): p+=V((sx*.010*g(t*2.6+k),-.014*tk*ba,.022*tk*ba+.010*g(t*2.1+k*1.7)))
        if nm=='lambai': p.x+=.020*g(t*10)*r;R=Euler((0,.42*g(t*10)*r,0)).to_quaternion()@R
        if nm=='silang': p.x+=.022*g(u*11)*r;R=Euler((0,.30*g(u*11)*r,0)).to_quaternion()@R
        if nm=='garuk': p+=V((.010*g(t*15),0,.012*g(t*15+1)))*r
        if nm=='kepal': p.z+=.028*g(u*9)*math.exp(-u*.8)*r
        if nm=='pipi': p+=V((sx*.005*g(t*17),0,0))*r
        p.z+=.004*g(t*2.1);X=R.to_matrix();lg.append((tuple(p),tuple(pl),tuple(-X.col[1]),h,tuple(X.col[2])))
    # ancang-ancang dan lompatan kecil
    dz=0.;jz=0.
    if i>0 and u<.6: dz=-.020*math.sin(math.pi*mul(u/.26))+.007*math.sin(math.pi*mul((u-.24)/.34))
    if n in('kaget','jempol2','semangat') and .10<u<.46: jz=.060*math.sin(math.pi*(u-.10)/.36)
    if n=='dengar': kp[1]+=.02*g(t*3)
    doni.diri(b,t,pos=(0,0,jz),yaw=w[12]*.7,putar=w[12]*.5+.03*ba*g(t*2.4),condong=.012*g(t*2.1)+.035*tk*ba+(.05 if n=='dengar' else 0)*ease(u/.4),miring=.018*g(t*1.05),pinggul=(.010*g(t*1.05),dz-.004*(1+g(t*2.1))),
        kepala=tuple(kp),mata=(mx,mz),alis=w[3]+.55*tk*ba,sedih=w[4],buka=w[5]*(1-kedip(t)),senyum=w[6],mulut=tuple(float(x) for x in m),lengan=lg)
    # kamera
    j=max(0,bisect.bisect_right([l['a'] for l in L],t)-1);h=cam_h(max(0,j-1));h+=(cam_h(j)-h)*ease((t-L[j]['a']+.08)/.5);h*=1-.022*ease((t-L[j]['a'])/3.);d=h/2/math.tan(math.atan(18/70));z=1.30-.045*h
    latar_de.kamera(co,G.get('latar','kelas'),d);co.location=(-.045*h,-d,z+.05);co.rotation_euler=(V((-.045*h,0,z))-co.location).to_track_quat('-Z','Y').to_euler()
if __name__=='__main__':

    sc=reset();LT=G.get('latar','kelas');latar_de.LATAR[LT]();b=doni.Doni();cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70;rset.setup(sc,W,H,SPP)
    import time
    for f in range(A,min(Z,N),LK): t0=time.time();bingkai(b,co,f);sc.render.filepath=f'{OUT}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-t0,1),flush=True)
