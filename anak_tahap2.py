"""tahap 2, pilihan rambut: python anak_tahap2.py OUT SKALA SPP"""
import sys,os;from kit import *;import doni,anak,rset
OUT,K,SPP=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]);os.makedirs(OUT,exist_ok=True);mana=sys.argv[4] if len(sys.argv)>4 else 'I1,I2,A1,A2,kaki'
for n in mana.split(','):
    sc=reset();doni.studio('#d9ecf2');cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70
    if n in('kaki','badan'):
        rset.setup(sc,int(900*K),int((560 if n=='kaki' else 1000)*K),SPP);i,a=anak.Ibel(),anak.Abel();anak.berdua(i,a,jarak=.17 if n=='kaki' else .255);tg,l=(V((0,-.03,.09)),(.12,-1.35,.62)) if n=='kaki' else (V((0,0,.60)),(0,-2.95,.72));S=[(n,None)]
    else:
        rset.setup(sc,int(700*K),int(760*K),SPP);b=type('X',(anak.Ibel if n[0]=='I' else anak.Abel,),dict(GAYA=int(n[1])))();S=[(n+'d',-.22),(n+'s',-1.05)];z=.83 if n[0]=='I' else .76;tg,l=V((.02,0,z)),(0,-1.62,z+.05)
    co.location=l;co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
    for nm,yaw in S:
        if yaw is not None: ib=n[0]=='I';doni.diri(b,yaw=yaw,kepala=(-.01,.03 if ib else -.05,.04),alis=.4,buka=.86,senyum=.3,mulut=(.040,.004,.8) if ib else (.054,.017,1.),lengan=(anak.KANAN(-1),anak.KANAN(1)))
        sc.render.filepath=f'{OUT}/{nm}.png';bpy.ops.render.render(write_still=True)
