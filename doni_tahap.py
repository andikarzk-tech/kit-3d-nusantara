"""papan pilihan Doni: python doni_tahap.py wajah OUT W H SPP [pilihan]"""
import sys,os;from kit import *;import doni,rset
kerja,OUT,W,H,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);os.makedirs(OUT,exist_ok=True)
PAKAI={'1':{},'2':dict(LOGO=True),'3':dict(LOGO=True,PANJANG=True,SEPATU=True)}
JENIS=PAKAI if kerja in('pakaian','dekat','kaki') else {'1':dict(RAMBUT=1),'2':dict(RAMBUT=2),'3':dict(RAMBUT=3),'a':dict(RAMBUT=2,BREWOK=.45),'b':dict(RAMBUT=2,BREWOK=1.),'c':dict(RAMBUT=2,BREWOK=2.2)}
for n in (sys.argv[6] if len(sys.argv)>6 else '123'):
    sc=reset();doni.studio();b=type('D',(doni.Doni,),JENIS[n])()
    cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70;rset.setup(sc,W,H,SPP)
    dekat=n in 'abc'
    for j,yaw in enumerate((-.30,) if dekat else (0.,-.75)):
        doni.diri(b,yaw=yaw);tg=V((0,0,.955 if dekat else 1.065));co.location=tg+V((0,-1.12 if dekat else -1.62,.03));
        if kerja=='pakaian': tg=V((0,0,.66));co.location=(0,-3.05,.78)
        if kerja=='dekat': tg=V((.02,0,.82));co.location=(.1,-1.2,.95)
        if kerja=='kaki': tg=V((0,0,.12));co.location=(.2,-1.2,.5)
        co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{OUT}/{n}{j}.png';bpy.ops.render.render(write_still=True)
