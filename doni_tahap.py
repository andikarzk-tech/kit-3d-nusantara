"""papan pilihan Doni: python doni_tahap.py proporsi OUT W H SPP [pilihan] """
import sys,os;from kit import *;import doni,rset
kerja,OUT,W,H,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);PIL=sys.argv[6] if len(sys.argv)>6 else 'ABC';os.makedirs(OUT,exist_ok=True)
JENIS=dict(A=dict(KEP=1.02,KZ=.474,PINGGUL=.42),B=dict(KEP=.86,KZ=.446,PINGGUL=.47),C=dict(KEP=.72,KZ=.420,PINGGUL=.545))
for n in PIL:
    sc=reset();doni.studio();D=type('D',(doni.Doni,),JENIS[n]);tg=JENIS[n];t=tg['PINGGUL']+.06+tg['KZ']+.30*tg['KEP'];D.TINGGI=1.30/t;b=D()
    cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70;rset.setup(sc,W,H,SPP)
    for j,yaw in enumerate((0.,-.75) if kerja=='proporsi' else (0.,)):
        doni.diri(b,yaw=yaw);z=.66;co.location=(0,-3.05,z+.12);co.rotation_euler=(V((0,0,z))-co.location).to_track_quat('-Z','Y').to_euler()
        if kerja=='wajah': co.location=(.0,-1.5,1.02);co.rotation_euler=(V((0,0,1.0))-co.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{OUT}/{n}{j}.png';bpy.ops.render.render(write_still=True)
